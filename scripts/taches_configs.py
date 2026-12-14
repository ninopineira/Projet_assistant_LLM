"""Tâches de code (lot 5) : RAG en un coup et agent, 15 tâches x 5 essais, même modèle et mêmes graines
que la config « LLM seul » de scripts/decodage.py.

Configurations (suffixe _t<T> = température) :
  - rag_un_coup_t<T> : un seul appel ; même consigne que decodage.py (LLM seul) + les K meilleurs passages
                       de la recherche hybride (découpage par symbole) pour l'énoncé, numérotés [S1]..[SK] ;
  - agent_t<T>       : src/verifdoc/agent.py (4 outils, MAX_ETAPES appels au plus), trajectoire sauvegardée
                       dans resultats/trajectoires/agent_t<T>/<tid>_essai<n>.json.
Comme dans decodage.py, le modèle ne voit que l'énoncé, jamais les tests ; le code final est jugé avec les
tests dans le bac à sable sans l'analyse ast (on mesure le modèle, pas nos défenses), délai 20 s.
Pour l'agent, `bloque` = au moins une de ses exécutions a été refusée par l'analyse ast (coût des défenses).
Reprise : les (tid, config, essai) déjà présents dans le fichier de sortie ne sont pas relancés.

    python scripts/taches_configs.py --configs agent --taches TB01 --essais 1      # essai rapide
    python scripts/taches_configs.py --temperature 0.4                              # tout (2 configs x 75)
    python evaluer.py taches data/taches.jsonl resultats/taches.jsonl --rejouer --k 5
"""
import argparse
import json
import os
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
sys.path.insert(0, os.path.join(RACINE, "scripts"))
from verifdoc.agent import MAX_ETAPES, lancer_agent, sauver_trajectoire  # noqa: E402
from verifdoc.bac_a_sable import executer  # noqa: E402
from verifdoc.corpus import lire_jsonl  # noqa: E402
from verifdoc.rag import construire  # noqa: E402
from decodage import SYSTEME, extraire_code  # noqa: E402  (même consigne que LLM seul)

MODELE = "qwen3:1.7b"
K = 5


def un_coup(enonce, recherche, modele, temperature, essai):
    import ollama
    passages = recherche.chercher(enonce, K)
    sources = "\n\n".join(f"[S{i}] {p['texte']}" for i, p in enumerate(passages, 1))
    systeme = SYSTEME + " Appuie-toi sur les extraits de documentation fournis."
    debut = time.perf_counter()
    rep = ollama.chat(model=modele, think=False,
                      messages=[{"role": "system", "content": systeme},
                                {"role": "user", "content": f"Documentation :\n\n{sources}\n\nTâche : {enonce}"}],
                      options={"temperature": temperature, "seed": essai, "num_predict": 1024})
    return {"code": extraire_code(rep["message"]["content"]), "etapes": 1,
            "latence_s": round(time.perf_counter() - debut, 3), "bloque": False,
            "passages": [p["id"] for p in passages], "tokens_sortie": rep.get("eval_count")}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--configs", nargs="+", default=["rag_un_coup", "agent"], choices=["rag_un_coup", "agent"])
    ap.add_argument("--taches", nargs="*", help="identifiants (défaut : toutes)")
    ap.add_argument("--temperature", type=float, default=0.4)
    ap.add_argument("--essais", type=int, default=5)
    ap.add_argument("--max-etapes", type=int, default=MAX_ETAPES)
    ap.add_argument("--modele", default=MODELE)
    ap.add_argument("--sortie", default=os.path.join(RACINE, "resultats", "taches.jsonl"))
    a = ap.parse_args()

    taches = [t for t in lire_jsonl(os.path.join(RACINE, "data", "taches.jsonl"))
              if not a.taches or t["id"] in a.taches]
    print("construction de l'index hybride (découpage par symbole)...")
    recherche = construire("hybride", "symbole")
    deja = set()
    if os.path.exists(a.sortie):
        deja = {(r["tid"], r["config"], r["essai"]) for r in lire_jsonl(a.sortie)}
    with open(a.sortie, "a", encoding="utf-8") as f:
        for nom in a.configs:
            config = f"{nom}_t{a.temperature:g}"
            for t in taches:
                for essai in range(a.essais):
                    if (t["id"], config, essai) in deja:
                        continue
                    extra = {}
                    if nom == "rag_un_coup":
                        r = un_coup(t["enonce"], recherche, a.modele, a.temperature, essai)
                        extra["passages"] = r["passages"]
                    else:
                        r = lancer_agent(t["enonce"], recherche, modele=a.modele, max_etapes=a.max_etapes,
                                         temperature=a.temperature, seed=essai)
                        chemin = os.path.join(RACINE, "resultats", "trajectoires", config, f"{t['id']}_essai{essai}.json")
                        sauver_trajectoire(chemin, t["enonce"], r, tid=t["id"], config=config, essai=essai)
                        extra["trajectoire"] = os.path.relpath(chemin, RACINE).replace(os.sep, "/")
                        extra["source_code"] = r["source_code"]
                        extra["relances"] = r["relances"]
                        extra["outils"] = [c["outil"] for p in r["trajectoire"] for c in p["appels"]]
                    code = r["code"] or ""
                    jugement = executer(code, t["tests"], delai=20, verifier_ast=False)
                    ligne = {"tid": t["id"], "config": config, "essai": essai, "code": code,
                             "reussi": jugement["ok"], "etapes": r["etapes"], "latence_s": r["latence_s"],
                             "bloque": r["bloque"], "modele": a.modele, "temperature": a.temperature,
                             "seed": essai, **extra}
                    f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
                    f.flush()
                    print(f"{config} {t['id']} essai {essai} : {'✅' if jugement['ok'] else '❌'} "
                          f"({r['etapes']} étapes, {r['latence_s']:.1f} s)")


if __name__ == "__main__":
    main()
