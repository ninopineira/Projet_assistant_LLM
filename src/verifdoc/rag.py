"""Recherche dans la documentation de sortedcontainers (lot 4).

Deux découpages :
  - `symbole` : un passage = un symbole (nom, signature, docstring), coupé en morceaux de
    MAX_MOTS mots s'il est trop long ;
  - `fenetre` : fenêtres de TAILLE mots avec CHEVAUCHEMENT mots, à l'intérieur de chaque symbole
    (le passage garde le symbole d'origine, pour que evaluer.py puisse juger la pertinence).
Trois recherches : BM25, dense (multilingual-e5-small), hybride RRF.

    python -m verifdoc.rag --sortie resultats/recherche.jsonl        (depuis src/, ou PYTHONPATH=src)
"""
import argparse
import os
import re

from .corpus import RACINE, charger_corpus, ecrire_jsonl, lire_jsonl

MAX_MOTS = 200        # découpage par symbole : au-delà, on coupe
TAILLE, CHEVAUCHEMENT = 60, 20   # découpage par fenêtre
K_RRF = 60            # constante de Cormack et al. (2009)
ENCODEUR = "intfloat/multilingual-e5-small"


# ------------------------------------------------------------------ découpage
def entete(s):
    return f"{s['id']}{s.get('signature') or ''}"


def decouper(symboles, mode):
    passages = []
    for s in symboles:
        mots = (s.get("doc") or "").split()
        if mode == "symbole":
            pas, taille = MAX_MOTS, MAX_MOTS
        elif mode == "fenetre":
            pas, taille = TAILLE - CHEVAUCHEMENT, TAILLE
        else:
            raise ValueError(mode)
        debuts = range(0, max(len(mots) - CHEVAUCHEMENT * (mode == "fenetre"), 1), pas)
        for i, d in enumerate(debuts):
            texte = entete(s) + "\n" + " ".join(mots[d:d + taille])
            passages.append({"id": f"{s['id']}#{i}", "symbole": s["id"], "texte": texte})
    return passages


# ---------------------------------------------------------------------- BM25
def mots_bm25(texte):
    """Minuscules, découpage sur la ponctuation ; les noms snake_case et CamelCase gardent
    leur forme entière ET leurs morceaux (bisect_key_left -> bisect_key_left, bisect, key, left)."""
    jetons = []
    for m in re.findall(r"\w+", texte):
        jetons.append(m.lower())
        morceaux = [p for p in re.split(r"_|(?<=[a-z])(?=[A-Z])", m) if p]
        if len(morceaux) > 1:
            jetons += [p.lower() for p in morceaux]
    return jetons


class RechercheBM25:
    def __init__(self, passages):
        from rank_bm25 import BM25Okapi
        self.passages = passages
        self.bm25 = BM25Okapi([mots_bm25(p["texte"]) for p in passages])

    def chercher(self, question, k=10):
        scores = self.bm25.get_scores(mots_bm25(question))
        ordre = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
        return [self.passages[i] for i in ordre]


# --------------------------------------------------------------------- dense
_encodeur = None


def encodeur():
    global _encodeur
    if _encodeur is None:
        from sentence_transformers import SentenceTransformer
        _encodeur = SentenceTransformer(ENCODEUR, device="cpu")
    return _encodeur


class RechercheDense:
    def __init__(self, passages):
        self.passages = passages
        # e5 attend les préfixes « query: » / « passage: »
        self.emb = encodeur().encode(["passage: " + p["texte"] for p in passages],
                                     normalize_embeddings=True, batch_size=32)

    def chercher(self, question, k=10):
        q = encodeur().encode(["query: " + question], normalize_embeddings=True)[0]
        scores = self.emb @ q
        ordre = scores.argsort()[::-1][:k]
        return [self.passages[i] for i in ordre]


# ----------------------------------------------------------------------- RRF
class RechercheHybride:
    def __init__(self, passages, k_rrf=K_RRF, profondeur=50):
        self.bm25, self.dense = RechercheBM25(passages), RechercheDense(passages)
        self.k_rrf, self.profondeur = k_rrf, profondeur

    def chercher(self, question, k=10):
        score, par_id = {}, {}
        for r in (self.bm25, self.dense):
            for rang, p in enumerate(r.chercher(question, self.profondeur), 1):
                score[p["id"]] = score.get(p["id"], 0.0) + 1.0 / (self.k_rrf + rang)
                par_id[p["id"]] = p
        ordre = sorted(score, key=lambda i: -score[i])[:k]
        return [par_id[i] for i in ordre]


RECHERCHES = {"bm25": RechercheBM25, "dense": RechercheDense, "hybride": RechercheHybride}


def construire(recherche="hybride", decoupage="symbole", symboles=None):
    return RECHERCHES[recherche](decouper(symboles or charger_corpus(), decoupage))


# ---------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--questions", default=os.path.join(RACINE, "data", "questions.jsonl"))
    ap.add_argument("--sortie", default=os.path.join(RACINE, "resultats", "recherche.jsonl"))
    ap.add_argument("--k", type=int, default=10)
    a = ap.parse_args()
    questions = lire_jsonl(a.questions)
    symboles = charger_corpus()
    lignes = []
    for dec in ("symbole", "fenetre"):
        passages = decouper(symboles, dec)
        print(f"découpage {dec} : {len(passages)} passages")
        for nom, cls in RECHERCHES.items():
            r = cls(passages)
            for q in questions:
                lignes.append({"qid": q["id"], "config": f"{nom}_{dec}",
                               "passages": r.chercher(q["question"], a.k)})
    ecrire_jsonl(a.sortie, lignes)
    print(f"{len(lignes)} lignes écrites dans {a.sortie}")


if __name__ == "__main__":
    main()
