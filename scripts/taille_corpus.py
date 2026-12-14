"""Taille du corpus : symboles, mots et tokens des docstrings (champ `doc`).

Les tokens sont comptés avec les tokenizers de Qwen3 et de SmolLM2 si transformers est installé.

    python scripts/taille_corpus.py data/corpus/*.jsonl
"""
import json
import os
import sys


def main(chemins):
    textes = []
    for c in chemins:
        with open(c, encoding="utf-8") as f:
            for l in f:
                if l.strip():
                    d = json.loads(l)
                    textes.append(d["doc"])
    mots = sum(len(t.split()) for t in textes)
    print(f"symboles : {len(textes)}")
    print(f"mots     : {mots}")
    try:
        from transformers import AutoTokenizer
        for modele in ("Qwen/Qwen3-0.6B", "HuggingFaceTB/SmolLM2-135M"):
            # comme src/verifdoc/tokenisation.py : copie locale (curl, voir README) en priorité
            local = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                 "modeles_locaux", modele.split("/")[-1])
            tok = AutoTokenizer.from_pretrained(local if os.path.isdir(local) else modele)
            n = sum(len(tok.encode(t, add_special_tokens=False)) for t in textes)
            print(f"tokens   : {n} ({modele})")
    except Exception as e:  # pas de transformers ou pas de réseau
        print(f"tokens   : non calculés ({type(e).__name__})")


if __name__ == "__main__":
    main(sys.argv[1:])
