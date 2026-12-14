"""Expérience de paramètre (lot 4) : taille des fenêtres du découpage `fenetre`.

Le découpage par fenêtre de 60 mots est battu par le découpage par symbole en rappel@1 (voir
resultats/tableaux/recherche.md). Hypothèse : des fenêtres trop courtes séparent l'en-tête utile
du texte qui contient la preuve ; des fenêtres trop longues diluent le score. On fait varier la
taille (30, 60, 120, 200 mots, chevauchement = un tiers de la taille) pour BM25, dense et hybride
RRF, sans LLM. Une ligne par (taille, recherche, question) dans resultats/parametre_fenetre.jsonl,
avec le rang du premier passage pertinent (null si absent des 10 premiers) ; la courbe est tracée
par scripts/reproduire.py --rapide (resultats/figures/parametre_fenetre.png).

    PYTHONPATH=src python scripts/parametre_fenetre.py
"""
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
sys.path.insert(0, RACINE)

from evaluer import est_pertinent  # noqa: E402
from verifdoc import rag  # noqa: E402
from verifdoc.corpus import charger_corpus, ecrire_jsonl, lire_jsonl  # noqa: E402

TAILLES = [30, 60, 120, 200]
K = 10


def main():
    questions = [q for q in lire_jsonl(os.path.join(RACINE, "data", "questions.jsonl")) if q.get("preuves")]
    symboles = charger_corpus()
    lignes = []
    for taille in TAILLES:
        rag.TAILLE, rag.CHEVAUCHEMENT = taille, taille // 3
        passages = rag.decouper(symboles, "fenetre")
        for nom, cls in rag.RECHERCHES.items():
            r = cls(passages)
            for q in questions:
                trouves = r.chercher(q["question"], K)
                rangs = [i for i, p in enumerate(trouves, 1) if any(est_pertinent(p, pr) for pr in q["preuves"])]
                lignes.append({"taille": taille, "chevauchement": taille // 3, "recherche": nom,
                               "nb_passages": len(passages), "qid": q["id"], "type": q.get("type"),
                               "rang": rangs[0] if rangs else None})
            v = [l for l in lignes if l["taille"] == taille and l["recherche"] == nom]
            r5 = sum(1 for l in v if l["rang"] and l["rang"] <= 5) / len(v)
            print(f"taille {taille:3d} ({len(passages)} passages) {nom:8s} rappel@5 = {r5:.3f}")
    ecrire_jsonl(os.path.join(RACINE, "resultats", "parametre_fenetre.jsonl"), lignes)


if __name__ == "__main__":
    main()
