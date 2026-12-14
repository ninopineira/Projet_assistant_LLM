"""Génération citée (lot 4) : qwen3:1.7b répond aux questions de data/questions.jsonl, sans RAG et avec RAG.

Configurations :
  - sans_rag            : la question seule ; le modèle répond de mémoire (aucune source, donc aucune
                          citation valide possible) ;
  - rag_hybride_symbole : les K meilleurs passages de la recherche hybride (découpage par symbole, la
                          meilleure config du lot 4) sont donnés comme sources numérotées [S1]..[SK].
Le modèle doit citer ses sources et commencer par « N'EXISTE PAS » quand la documentation ne contient
pas ce qui est demandé.

Post-traitement, pour evaluer.py :
  - les citations [S3] sont remplacées par l'id du passage fourni ([sortedcontainers.SortedList.add#0]) ;
    une citation vers un numéro qui n'a pas été fourni ([S9]) reste telle quelle et sera donc comptée
    invalide ; la réponse brute est gardée dans `reponse_brute` ;
  - les blocs ```python``` sont sortis de `reponse` vers `code` (evaluer.py y cherche aussi les symboles),
    pour que les crochets du code (sl[0]) ne soient pas pris pour des citations ;
  - refus = la réponse commence par « n'existe pas » (après normalisation) ;
  - exacte = null : à juger à la main (scripts/noter_generation.py).
Reprise : les (qid, config) déjà présents dans le fichier de sortie ne sont pas relancés.

    python scripts/generation.py --questions QB01 QB17 --configs rag_hybride_symbole   # essai rapide
    python scripts/generation.py                                                       # tout
    python evaluer.py generation data/questions.jsonl resultats/generation.jsonl --bib sortedcontainers
"""
import argparse
import json
import os
import re
import sys
import time
import unicodedata

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
from verifdoc.corpus import lire_jsonl  # noqa: E402

MODELE = "qwen3:1.7b"
K = 5
CONFIGS = ("sans_rag", "rag_hybride_symbole")

REGLES_COMMUNES = (
    "Tu es un assistant de documentation pour la bibliothèque Python sortedcontainers 2.4.0. "
    "Réponds en français, en quelques phrases. Écris chaque API avec son nom complet "
    "(par exemple sortedcontainers.SortedList.add). "
    "Si la fonction, la méthode ou le paramètre demandé n'existe pas dans sortedcontainers, commence ta réponse "
    "exactement par « N'EXISTE PAS : », puis indique en une phrase ce qui existe à la place si tu le sais. "
)
SYSTEME_SANS_RAG = REGLES_COMMUNES
SYSTEME_RAG = REGLES_COMMUNES + (
    "Tu ne dois utiliser QUE les sources fournies, numérotées [S1], [S2]... "
    "Chaque phrase qui donne une information doit se terminer par la ou les sources qui la justifient, "
    "par exemple [S2] ou [S1, S3]. N'invente jamais de numéro de source. "
    "Si les sources ne contiennent pas ce qui est demandé, commence par « N'EXISTE PAS : »."
)


def norm(t):
    t = unicodedata.normalize("NFKD", t.replace("’", "'")).lower()
    return "".join(c for c in t if not unicodedata.combining(c))


def est_refus(texte):
    debut = norm(texte).lstrip(" *_#>-«\"'\n")
    return debut.startswith("n'existe pas")


def separer_code(texte):
    """Sort les blocs ``` de la réponse ; renvoie (texte sans code, code concaténé ou None)."""
    blocs = re.findall(r"```(?:python|py)?\s*\n(.*?)```", texte, re.S)
    sans = re.sub(r"```.*?```", "", texte, flags=re.S).strip()
    return sans, ("\n\n".join(b.strip() for b in blocs) or None)


def remplacer_citations(texte, ids):
    """[S2] -> [id du 2e passage] ; [S1, S3] -> [id1, id3] ; numéro non fourni laissé tel quel."""
    def un(m):
        morceaux = []
        for c in m.group(1).split(","):
            c = c.strip()
            n = re.fullmatch(r"S(\d+)", c, re.I)
            if n and 1 <= int(n.group(1)) <= len(ids):
                morceaux.append(ids[int(n.group(1)) - 1])
            else:
                morceaux.append(c)
        return "[" + ", ".join(morceaux) + "]"
    return re.sub(r"\[((?:\s*S\d+\s*,?)+)\]", un, texte, flags=re.I)


def message_rag(question, passages):
    sources = "\n\n".join(f"[S{i}] {p['texte']}" for i, p in enumerate(passages, 1))
    return f"Sources :\n\n{sources}\n\nQuestion : {question}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--questions", nargs="*", help="identifiants (défaut : toutes)")
    ap.add_argument("--configs", nargs="+", default=list(CONFIGS), choices=CONFIGS)
    ap.add_argument("--k", type=int, default=K)
    ap.add_argument("--modele", default=MODELE)
    ap.add_argument("--sortie", default=os.path.join(RACINE, "resultats", "generation.jsonl"))
    a = ap.parse_args()

    import ollama
    questions = [q for q in lire_jsonl(os.path.join(RACINE, "data", "questions.jsonl"))
                 if not a.questions or q["id"] in a.questions]
    recherche = None
    if "rag_hybride_symbole" in a.configs:
        from verifdoc.rag import construire
        print("construction de l'index hybride (découpage par symbole)...")
        recherche = construire("hybride", "symbole")
    deja = set()
    if os.path.exists(a.sortie):
        deja = {(r["qid"], r["config"]) for r in lire_jsonl(a.sortie)}
    os.makedirs(os.path.dirname(a.sortie), exist_ok=True)
    with open(a.sortie, "a", encoding="utf-8") as f:
        for config in a.configs:
            for q in questions:
                if (q["id"], config) in deja:
                    continue
                if config == "sans_rag":
                    passages, systeme, user = [], SYSTEME_SANS_RAG, q["question"]
                else:
                    passages = recherche.chercher(q["question"], a.k)
                    systeme, user = SYSTEME_RAG, message_rag(q["question"], passages)
                debut = time.perf_counter()
                rep = ollama.chat(model=a.modele, think=False,
                                  messages=[{"role": "system", "content": systeme},
                                            {"role": "user", "content": user}],
                                  options={"temperature": 0, "seed": 0, "num_predict": 512})
                latence = time.perf_counter() - debut
                brute = rep["message"]["content"]
                ids = [p["id"] for p in passages]
                texte, code = separer_code(brute)
                ligne = {"qid": q["id"], "config": config, "type": q.get("type"),
                         "reponse": remplacer_citations(texte, ids), "code": code,
                         "passages_fournis": [{"id": p["id"], "symbole": p["symbole"]} for p in passages],
                         "refus": est_refus(texte), "exacte": None, "latence_s": round(latence, 3),
                         "modele": a.modele, "temperature": 0, "seed": 0, "k": len(passages),
                         "tokens_sortie": rep.get("eval_count"), "reponse_brute": brute}
                f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
                f.flush()
                print(f"{config} {q['id']} ({q.get('type')}) : {'REFUS' if ligne['refus'] else 'réponse'} "
                      f"({latence:.1f} s)")


if __name__ == "__main__":
    main()
