"""Jugement humain de l'exactitude (lot 4) : remplit le champ `exacte` de resultats/generation.jsonl.

Pour chaque réponse pas encore jugée : affiche la question, la réponse attendue (data/questions.jsonl),
la réponse du modèle et les passages fournis, puis demande o (exacte) / n (fausse) / s (passer) / q (quitter).
Le fichier est réécrit après chaque note : on peut s'arrêter et reprendre plus tard.
Les réponses sont présentées dans un ordre mélangé (graine fixe), toutes configurations confondues,
pour ne pas juger une configuration en connaissant l'autre.

    python scripts/noter_generation.py                 # jusqu'à 20 jugées par config (défaut)
    python scripts/noter_generation.py --par-config 43 # tout juger
"""
import argparse
import json
import os
import random
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
from verifdoc.corpus import ecrire_jsonl, lire_jsonl  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fichier", default=os.path.join(RACINE, "resultats", "generation.jsonl"))
    ap.add_argument("--par-config", type=int, default=20)
    ap.add_argument("--aveugle", action="store_true", help="ne pas afficher le nom de la config")
    a = ap.parse_args()
    qs = {q["id"]: q for q in lire_jsonl(os.path.join(RACINE, "data", "questions.jsonl"))}
    lignes = lire_jsonl(a.fichier)
    ordre = list(range(len(lignes)))
    random.Random(0).shuffle(ordre)
    for i in ordre:
        r = lignes[i]
        jugees = sum(1 for x in lignes if x["config"] == r["config"] and x.get("exacte") is not None)
        if r.get("exacte") is not None or jugees >= a.par_config:
            continue
        q = qs[r["qid"]]
        print("\n" + "=" * 80)
        print(f"{r['qid']} ({q.get('type')})" + ("" if a.aveugle else f"   config : {r['config']}")
              + f"   déjà jugées pour cette config : {jugees}")
        print(f"QUESTION : {q['question']}")
        print(f"ATTENDU  : {q.get('reponse_attendue')}")
        print("-" * 80)
        print(r["reponse"])
        if r.get("code"):
            print("--- code ---\n" + r["code"])
        if r.get("passages_fournis"):
            print("--- passages fournis : " + ", ".join(p["id"] for p in r["passages_fournis"]))
        print(f"(refus détecté : {r.get('refus')})")
        while True:
            c = input("exacte ? [o/n/s/q] ").strip().lower()
            if c in ("o", "n", "s", "q"):
                break
        if c == "q":
            break
        if c == "s":
            continue
        r["exacte"] = c == "o"
        ecrire_jsonl(a.fichier, lignes)
    for conf in sorted({x["config"] for x in lignes}):
        v = [x["exacte"] for x in lignes if x["config"] == conf and x.get("exacte") is not None]
        print(f"{conf} : {len(v)} jugées, {sum(v)} exactes")


if __name__ == "__main__":
    main()
