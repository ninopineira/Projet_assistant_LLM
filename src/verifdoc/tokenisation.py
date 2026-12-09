"""Tokenisation : Qwen3 contre SmolLM2 sur trois types de textes (lot 2).

Types de textes :
  - doc_anglais  : docstrings du corpus (data/corpus/*.jsonl) ;
  - questions_fr : questions de data/questions.jsonl ;
  - code_python  : solutions de référence (data/solutions/*.py).
Mesures : tokens/mot et tokens/caractère, découpage de quelques exemples, coût en tokens
d'un prompt RAG à 5 passages (découpage par symbole, recherche hybride) rapporté à la fenêtre
de contexte du modèle.

Les tokenizers sont lus dans modeles_locaux/<nom>/ s'il existe (téléchargés avec curl, voir README),
sinon sur le Hub.

    python -m verifdoc.tokenisation --sortie resultats/tokenisation.json   (PYTHONPATH=src)
"""
import argparse
import glob
import json
import os
import statistics

from .corpus import RACINE, charger_corpus, lire_jsonl

TOKENIZERS = {"qwen3": "Qwen/Qwen3-0.6B", "smollm2": "HuggingFaceTB/SmolLM2-135M"}
# fenêtre de contexte du modèle de génération réellement utilisé (qwen3:1.7b via Ollama)
CONTEXTE_OLLAMA_DEFAUT = 4096   # num_ctx par défaut d'Ollama : c'est ce qui limite en pratique

EXEMPLES = [
    "sl.bisect_key_left(value)",
    "SortedKeyList",
    "irange(minimum=None, maximum=None, inclusive=(True, True), reverse=False)",
    "Quelle exception est levée par popitem() sur un SortedDict vide ?",
    "Runtime complexity: `O(log(n))` -- approximate.",
    "    for v in flux:\n        sl.add(v)",
]

GABARIT_RAG = (
    "Tu es un assistant de documentation pour la bibliothèque Python sortedcontainers 2.4.0. "
    "Réponds en français uniquement à partir des sources ci-dessous et cite chaque affirmation "
    "avec l'identifiant de la source entre crochets, par exemple [sortedcontainers.SortedList.add#0]. "
    "Si les sources ne contiennent pas la réponse, dis que la fonction ou l'option n'existe pas "
    "dans la documentation.\n\nSources :\n{sources}\n\nQuestion : {question}\nRéponse :"
)


def charger_tokenizer(nom_hub):
    from transformers import AutoTokenizer
    local = os.path.join(RACINE, "modeles_locaux", nom_hub.split("/")[-1])
    return AutoTokenizer.from_pretrained(local if os.path.isdir(local) else nom_hub)


def contexte_max(nom_hub):
    local = os.path.join(RACINE, "modeles_locaux", nom_hub.split("/")[-1], "config.json")
    if os.path.exists(local):
        with open(local, encoding="utf-8") as f:
            return json.load(f).get("max_position_embeddings")
    from transformers import AutoConfig
    return AutoConfig.from_pretrained(nom_hub).max_position_embeddings


def textes_par_type():
    code = []
    for c in sorted(glob.glob(os.path.join(RACINE, "data", "solutions", "*.py"))):
        with open(c, encoding="utf-8") as f:
            code.append(f.read())
    return {
        "doc_anglais": [s["doc"] for s in charger_corpus() if s.get("doc")],
        "questions_fr": [q["question"] for q in lire_jsonl(os.path.join(RACINE, "data", "questions.jsonl"))],
        "code_python": code,
    }


def ntok(tok, texte):
    return len(tok.encode(texte, add_special_tokens=False))


def prompts_rag(k=5):
    from .rag import construire
    r = construire("hybride", "symbole")
    out = []
    for q in lire_jsonl(os.path.join(RACINE, "data", "questions.jsonl")):
        passages = r.chercher(q["question"], k)
        sources = "\n\n".join(f"[{p['id']}] {p['texte']}" for p in passages)
        out.append(GABARIT_RAG.format(sources=sources, question=q["question"]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sortie", default=os.path.join(RACINE, "resultats", "tokenisation.json"))
    a = ap.parse_args()
    textes = textes_par_type()
    prompts = prompts_rag()
    res = {"tokenizers": TOKENIZERS, "par_type": {}, "exemples": {}, "prompt_rag": {}}
    for court, nom in TOKENIZERS.items():
        tok = charger_tokenizer(nom)
        res["par_type"][court] = {}
        for typ, tt in textes.items():
            n = sum(ntok(tok, t) for t in tt)
            mots = sum(len(t.split()) for t in tt)
            car = sum(len(t) for t in tt)
            res["par_type"][court][typ] = {"textes": len(tt), "mots": mots, "caracteres": car, "tokens": n,
                                           "tokens_par_mot": round(n / mots, 3),
                                           "tokens_par_caractere": round(n / car, 4)}
        res["exemples"][court] = {e: tok.tokenize(e) for e in EXEMPLES}
        longueurs = [ntok(tok, p) for p in prompts]
        ctx = contexte_max(nom)
        res["prompt_rag"][court] = {
            "k": 5, "nb_prompts": len(longueurs), "tokens_median": statistics.median(longueurs),
            "tokens_max": max(longueurs), "contexte_modele": ctx,
            "part_contexte_median": round(statistics.median(longueurs) / ctx, 4),
            "part_num_ctx_ollama_median": round(statistics.median(longueurs) / CONTEXTE_OLLAMA_DEFAUT, 4)
            if court == "qwen3" else None,
        }
    os.makedirs(os.path.dirname(a.sortie), exist_ok=True)
    with open(a.sortie, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    for court in TOKENIZERS:
        print(f"\n## {court}")
        print("| type | mots | tokens | tokens/mot | tokens/car. |\n|---|---|---|---|---|")
        for typ, d in res["par_type"][court].items():
            print(f"| {typ} | {d['mots']} | {d['tokens']} | {d['tokens_par_mot']} | {d['tokens_par_caractere']} |")
        print("prompt RAG k=5 :", res["prompt_rag"][court])
    print(f"\nécrit : {a.sortie}")


if __name__ == "__main__":
    main()
