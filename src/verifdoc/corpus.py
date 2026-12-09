"""Lecture des fichiers du dépôt (corpus, questions, tâches)."""
import glob
import json
import os

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def lire_jsonl(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def ecrire_jsonl(chemin, lignes):
    os.makedirs(os.path.dirname(chemin) or ".", exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")


def charger_corpus(dossier=None):
    """Tous les symboles de data/corpus/*.jsonl (extraction du kit + méthodes d'instance)."""
    dossier = dossier or os.path.join(RACINE, "data", "corpus")
    symboles = []
    for c in sorted(glob.glob(os.path.join(dossier, "*.jsonl"))):
        symboles += lire_jsonl(c)
    return symboles
