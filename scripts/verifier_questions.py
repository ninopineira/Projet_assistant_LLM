"""Contrôles automatiques des questions, avant la vérification croisée à la main.

Pour chaque question : chaque preuve désigne un symbole du corpus et son extrait `contient` figure
bien dans la docstring (même normalisation que evaluer.py) ; chaque symbole attendu existe (import,
ou attribut d'instance présent dans le corpus) ; une question `inexistant` n'a pas de preuve.
Affiche aussi le nombre de questions par type et par origine, face aux quotas du sujet.

    python scripts/verifier_questions.py data/questions.jsonl
"""
import collections
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
sys.path.insert(0, os.path.join(RACINE, "src"))
from evaluer import norm, symbole_existe  # noqa: E402
from verifdoc.corpus import charger_corpus, lire_jsonl  # noqa: E402

QUOTAS = {"parametre": 6, "defaut": 6, "exception": 6, "reformulation": 6, "inexistant": 6, "comparaison": 5}


def main(chemin):
    corpus = {s["id"]: s for s in charger_corpus()}
    qs = lire_jsonl(chemin)
    nb_pb = 0
    for q in qs:
        pb = []
        if q.get("type") == "inexistant" and q.get("preuves"):
            pb.append("type inexistant mais preuves non vides")
        for p in q.get("preuves", []):
            s = corpus.get(p.get("symbole"))
            if s is None:
                pb.append(f"preuve hors corpus : {p.get('symbole')}")
            elif "contient" in p and norm(p["contient"]) not in norm(f"{s['id']}{s.get('signature') or ''}\n{s['doc']}"):
                pb.append(f"extrait absent de {p['symbole']} : {p['contient']!r}")
        for s in q.get("symboles_attendus", []):
            if not symbole_existe(s) and s not in corpus:
                pb.append(f"symbole attendu inexistant : {s}")
        if not q.get("verifie_par"):
            pb.append("verifie_par vide")
        nb_pb += bool(pb)
        print(f"{q['id']} ({q.get('type')}) : {'✅' if not pb else '❌ ' + ' ; '.join(pb)}")
    types = collections.Counter(q.get("type") for q in qs)
    origines = collections.Counter(q.get("origine") for q in qs)
    print(f"\n{len(qs)} questions (≥ 40)")
    for t, m in QUOTAS.items():
        print(f"  {t:14} {types.get(t, 0):3} (≥ {m}) {'✅' if types.get(t, 0) >= m else '❌'}")
    ia = origines.get("ia_relue", 0)
    print(f"  origine ia_relue : {ia}/{len(qs)} = {ia / len(qs):.0%} (≤ 25 %) {'✅' if ia <= len(qs) / 4 else '❌'}")
    sys.exit(1 if nb_pb else 0)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(RACINE, "data", "questions.jsonl"))
