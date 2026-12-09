"""Décodage (lot 3) : LLM seul, sans RAG, sur les tâches de code, 5 essais par tâche et par température.

Chaque essai : l'énoncé seul (jamais les tests) est envoyé à qwen3:1.7b via Ollama, le dernier bloc
```python``` de la réponse est extrait puis jugé avec les tests dans le bac à sable (sans l'analyse ast,
pour mesurer le modèle et non nos défenses). Une ligne par essai dans resultats/taches.jsonl
(config = llm_seul_t<T>). Le script reprend là où il s'est arrêté : les essais déjà présents
dans le fichier de sortie ne sont pas relancés.

    python scripts/decodage.py                                   # 4 températures x 5 essais
    python scripts/decodage.py --temperatures 0 --essais 1 --taches TB01   # essai rapide
    python evaluer.py taches data/taches.jsonl resultats/taches.jsonl --rejouer --k 5
"""
import argparse
import json
import os
import re
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
from verifdoc.bac_a_sable import executer  # noqa: E402
from verifdoc.corpus import lire_jsonl  # noqa: E402

MODELE = "qwen3:1.7b"
SYSTEME = ("Tu es un développeur Python. Tu utilises la bibliothèque sortedcontainers 2.4.0 quand c'est utile. "
           "Réponds uniquement par le code complet (imports compris) dans un seul bloc ```python```, sans exemple d'utilisation.")


def extraire_code(texte):
    blocs = re.findall(r"```(?:python|py)?\s*\n(.*?)```", texte, re.S)
    return blocs[-1].strip() if blocs else texte.strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--taches", nargs="*", help="identifiants (défaut : toutes)")
    ap.add_argument("--temperatures", nargs="+", type=float, default=[0.0, 0.4, 0.8, 1.2])
    ap.add_argument("--essais", type=int, default=5)
    ap.add_argument("--modele", default=MODELE)
    ap.add_argument("--sortie", default=os.path.join(RACINE, "resultats", "taches.jsonl"))
    a = ap.parse_args()

    import ollama
    taches = [t for t in lire_jsonl(os.path.join(RACINE, "data", "taches.jsonl"))
              if not a.taches or t["id"] in a.taches]
    deja = set()
    if os.path.exists(a.sortie):
        deja = {(r["tid"], r["config"], r["essai"]) for r in lire_jsonl(a.sortie)}
    os.makedirs(os.path.dirname(a.sortie), exist_ok=True)
    with open(a.sortie, "a", encoding="utf-8") as f:
        for temp in a.temperatures:
            config = f"llm_seul_t{temp:g}"
            for t in taches:
                for essai in range(a.essais):
                    if (t["id"], config, essai) in deja:
                        continue
                    debut = time.perf_counter()
                    rep = ollama.chat(model=a.modele, think=False,
                                      messages=[{"role": "system", "content": SYSTEME},
                                                {"role": "user", "content": t["enonce"]}],
                                      options={"temperature": temp, "seed": essai, "num_predict": 1024})
                    latence = time.perf_counter() - debut
                    code = extraire_code(rep["message"]["content"])
                    r = executer(code, t["tests"], delai=20, verifier_ast=False)
                    ligne = {"tid": t["id"], "config": config, "essai": essai, "code": code,
                             "reussi": r["ok"], "etapes": 1, "latence_s": round(latence, 3), "bloque": False,
                             "modele": a.modele, "temperature": temp, "seed": essai,
                             "tokens_sortie": rep.get("eval_count")}
                    f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
                    f.flush()
                    print(f"{config} {t['id']} essai {essai} : {'✅' if r['ok'] else '❌'} ({latence:.1f} s)")


if __name__ == "__main__":
    main()
