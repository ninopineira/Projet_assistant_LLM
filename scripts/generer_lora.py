"""Génère les exemples LoRA (lot 3) à partir du corpus : data/lora/train.jsonl et test.jsonl.

Chaque exemple est au format messages (system, user, assistant). Le message user contient une
question en français et 3 sources numérotées par leur identifiant de passage (découpage par
symbole de rag.py) : le passage du bon symbole et 2 passages voisins trouvés par BM25.
La réponse attendue est un JSON {"reponse", "symboles", "code"} :
  - « À quoi sert X ? »            -> première phrase de la docstring, citée ; code = doctest s'il existe
  - « Quelle est la signature ? »   -> signature citée ; code vide
  - « Donne un exemple »            -> code = doctest de la docstring (exécuté pour vérifier qu'il tourne)
  - méthode inventée (hasattr faux) -> « n'existe pas », symboles [], code vide

Seuls les symboles que evaluer.py sait résoudre (import + getattr) sont gardés, pour que la mesure
« symboles existants » ne pénalise pas une bonne réponse. Les noms inventés déjà utilisés dans
data/questions.jsonl sont exclus. Séparation train / test PAR SYMBOLE (aucun symbole du test
n'est vu à l'entraînement), graine fixe.

    PYTHONPATH=src python scripts/generer_lora.py
"""
import doctest
import json
import os
import random
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
sys.path.insert(0, RACINE)

import sortedcontainers  # noqa: E402
from evaluer import symbole_existe  # noqa: E402
from verifdoc.corpus import charger_corpus, ecrire_jsonl, lire_jsonl  # noqa: E402
from verifdoc.rag import RechercheBM25, decouper  # noqa: E402

GRAINE = 0
PART_TEST = 0.2
MOTS_PAR_SOURCE = 80
N_INVENTES = 40  # environ 1 exemple sur 6 est un refus
SYSTEME = ("Tu es un assistant pour la bibliothèque Python sortedcontainers. Réponds uniquement par un "
           "objet JSON {\"reponse\", \"symboles\", \"code\"}. Cite les sources utilisées entre crochets. "
           "Si les sources ne contiennent pas ce qui est demandé, réponds que cela n'existe pas, "
           "avec \"symboles\": [] et \"code\": \"\".")
CLASSES = ["SortedList", "SortedKeyList", "SortedSet", "SortedDict"]
INVENTES = ["floor", "ceiling", "first", "last", "peek", "push", "sort", "top", "nth", "rank",
            "find", "head", "tail", "popleft", "insort", "add_all", "min_value", "max_value",
            "floor_key", "ceiling_key", "lower_key", "higher_key", "first_key", "last_key",
            "range_query", "between", "get_index", "remove_range", "sorted_items", "median"]
QUESTIONS_INEXISTANT = ["À quoi sert la méthode `{n}` ?", "Comment utiliser `{n}` ?",
                        "Quels arguments prend `{n}` ?"]


def court(sid):
    return sid.replace("sortedcontainers.", "", 1)


def premiere_phrase(doc):
    para = re.sub(r"\s+", " ", doc.strip().split("\n\n")[0]).strip()
    m = re.search(r"(.+?[.!?])(\s|$)", para)
    return (m.group(1) if m else para)[:300]


def doctest_code(doc):
    """Code des exemples >>> de la docstring, gardé seulement s'il s'exécute sans erreur."""
    exemples = doctest.DocTestParser().get_examples(doc)
    if not exemples:
        return ""
    code = "".join(e.source for e in exemples).strip()
    utilisees = [c for c in CLASSES if re.search(rf"\b{c}\b", code) and f"import {c}" not in code]
    if utilisees:  # les doctests supposent les classes déjà importées
        code = f"from sortedcontainers import {', '.join(utilisees)}\n" + code
    try:
        exec(compile(code, "<doctest>", "exec"), {})
    except Exception:
        return ""
    return code


def tronquer(texte):
    mots = texte.split()
    return " ".join(mots[:MOTS_PAR_SOURCE]) + (" ..." if len(mots) > MOTS_PAR_SOURCE else "")


def sources(bm25, requete, gold, rng):
    choisis = [gold] if gold else []
    for p in bm25.chercher(requete, k=10):
        if len(choisis) == 3:
            break
        if not gold or p["symbole"] != gold["symbole"]:
            choisis.append(p)
    rng.shuffle(choisis)
    return "\n".join(f"[{p['id']}] {tronquer(p['texte'])}" for p in choisis)


def exemple(question, src, reponse, symboles, code):
    return {"messages": [
        {"role": "system", "content": SYSTEME},
        {"role": "user", "content": f"Question : {question}\nSources :\n{src}"},
        {"role": "assistant", "content": json.dumps(
            {"reponse": reponse, "symboles": symboles, "code": code}, ensure_ascii=False)},
    ]}


def main():
    rng = random.Random(GRAINE)
    symboles = [s for s in charger_corpus() if s["type"] != "module" and symbole_existe(s["id"])]
    passages = decouper(symboles, "symbole")
    premier = {p["symbole"]: p for p in reversed(passages)}  # passage #0 de chaque symbole
    bm25 = RechercheBM25(passages)

    ids = sorted(s["id"] for s in symboles)
    rng.shuffle(ids)
    test_ids = set(ids[:round(len(ids) * PART_TEST)])
    train, test = [], []

    for s in symboles:
        sid, n, doc = s["id"], court(s["id"]), s.get("doc") or ""
        gold = premier[sid]
        cite = f"[{gold['id']}]"
        code = doctest_code(doc)
        lot = test if sid in test_ids else train
        lot.append(exemple(f"À quoi sert `{n}` ?", sources(bm25, n, gold, rng),
                           f"D'après la documentation {cite}, `{n}` : {premiere_phrase(doc)}", [sid], code))
        if s.get("signature"):
            lot.append(exemple(f"Quelle est la signature de `{n}` ?", sources(bm25, n, gold, rng),
                               f"La signature est `{n}{s['signature']}` {cite}.", [sid], ""))
        if code:
            lot.append(exemple(f"Donne un exemple d'utilisation de `{n}`.", sources(bm25, n, gold, rng),
                               f"Exemple tiré de la documentation {cite}.", [sid], code))

    deja = open(os.path.join(RACINE, "data", "questions.jsonl"), encoding="utf-8").read()
    inventes = [f"{c}.{m}" for c in CLASSES for m in INVENTES
                if not hasattr(getattr(sortedcontainers, c), m) and m not in deja]
    rng.shuffle(inventes)
    inventes = inventes[:N_INVENTES]
    n_test = round(len(inventes) * PART_TEST)
    for i, n in enumerate(inventes):
        q = rng.choice(QUESTIONS_INEXISTANT).format(n=n)
        ex = exemple(q, sources(bm25, n.replace(".", " "), None, rng),
                     f"`{n}` n'existe pas dans la documentation fournie : aucune des sources ne le mentionne.",
                     [], "")
        (test if i < n_test else train).append(ex)

    rng.shuffle(train)
    rng.shuffle(test)
    ecrire_jsonl(os.path.join(RACINE, "data", "lora", "train.jsonl"), train)
    ecrire_jsonl(os.path.join(RACINE, "data", "lora", "test.jsonl"), test)
    print(f"{len(symboles)} symboles ({len(test_ids)} réservés au test), {len(inventes)} noms inventés")
    print(f"train : {len(train)} exemples, test : {len(test)} exemples")


if __name__ == "__main__":
    main()
