"""Quantification (lot 3) : qwen3:1.7b en Q4_K_M contre Q8_0, via Ollama.

Pour chaque modèle : les tâches de data/taches.jsonl × --essais essais à température 0 (graine = numéro
d'essai), avec le même prompt, la même extraction de code et le même jugement dans le bac à sable que
scripts/decodage.py (repris tel quel, sans le modifier). Avant les essais, un appel de chauffe charge le
modèle (non compté) ; après, on lit la mémoire occupée dans /api/ps d'Ollama, puis on décharge le modèle
pour que l'autre soit mesuré seul.

Sorties :
  resultats/taches.jsonl   lignes ajoutées, configs quantif_q4_t0 et quantif_q8_t0 (même schéma que
                           decodage.py, plus eval_duration_s et tokens_s) -> python evaluer.py taches ...
  resultats/quantif.jsonl  une ligne par modèle : modele, quantification, tokens_s_median,
                           latence_median_s, latence_p95_s, memoire_ollama_mo, memoire_vram_mo, pass1, ...
Le calcul à la main de la mémoire (paramètres × bits par poids) est à faire dans le rapport.

    ollama pull qwen3:1.7b          # Q4_K_M
    ollama pull qwen3:1.7b-q8_0     # Q8_0
    python scripts/quantif.py
    python evaluer.py taches data/taches.jsonl resultats/taches.jsonl --rejouer --k 5

Comme decodage.py, le script reprend là où il s'est arrêté : les essais déjà présents dans
resultats/taches.jsonl ne sont pas relancés (mais ils comptent dans resultats/quantif.jsonl).
"""
import argparse
import json
import os
import statistics
import sys
import time
import urllib.request

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
sys.path.insert(0, os.path.join(RACINE, "scripts"))
from decodage import SYSTEME, extraire_code  # noqa: E402  (prompt et extraction de Nino, inchangés)
from verifdoc.bac_a_sable import executer  # noqa: E402
from verifdoc.corpus import ecrire_jsonl, lire_jsonl  # noqa: E402

MODELES = [  # (tag Ollama, quantification, nom de config)
    ("qwen3:1.7b", "Q4_K_M", "quantif_q4_t0"),
    ("qwen3:1.7b-q8_0", "Q8_0", "quantif_q8_t0"),
]
HOTE = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")
if not HOTE.startswith("http"):
    HOTE = "http://" + HOTE


def api_ps():
    with urllib.request.urlopen(HOTE.rstrip("/") + "/api/ps", timeout=10) as r:
        return json.load(r).get("models", [])


def modeles_installes(client):
    noms = set()
    for m in client.list().get("models", []):
        nom = m.get("model") or m.get("name")
        noms.add(nom)
        if nom and nom.endswith(":latest"):
            noms.add(nom[: -len(":latest")])
    return noms


def quantile(v, q):
    v = sorted(v)
    if not v:
        return None
    i = (len(v) - 1) * q
    b = int(i)
    return v[b] + (v[min(b + 1, len(v) - 1)] - v[b]) * (i - b)


def appel(client, modele, enonce, essai):
    return client.chat(model=modele, think=False,
                       messages=[{"role": "system", "content": SYSTEME},
                                 {"role": "user", "content": enonce}],
                       options={"temperature": 0.0, "seed": essai, "num_predict": 1024})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--essais", type=int, default=5)
    ap.add_argument("--taches", nargs="*", help="identifiants (défaut : toutes)")
    ap.add_argument("--sortie-taches", default=os.path.join(RACINE, "resultats", "taches.jsonl"))
    ap.add_argument("--sortie", default=os.path.join(RACINE, "resultats", "quantif.jsonl"))
    a = ap.parse_args()

    import ollama
    client = ollama.Client(host=HOTE)
    try:
        installes = modeles_installes(client)
    except Exception as e:  # Ollama absent ou arrêté
        sys.exit(f"Ollama ne répond pas sur {HOTE} ({e}). Lancez l'application Ollama ou `ollama serve`.")
    manquants = [m for m, _, _ in MODELES if m not in installes]
    if manquants:
        sys.exit("Modèle(s) absent(s) : " + ", ".join(manquants) + "\nÀ lancer : "
                 + " ; ".join(f"ollama pull {m}" for m in manquants))

    taches = [t for t in lire_jsonl(os.path.join(RACINE, "data", "taches.jsonl"))
              if not a.taches or t["id"] in a.taches]
    existantes = lire_jsonl(a.sortie_taches) if os.path.exists(a.sortie_taches) else []
    deja = {(r["tid"], r["config"], r["essai"]) for r in existantes}
    bilan = []

    for modele, quantif, config in MODELES:
        print(f"\n== {modele} ({quantif}) -> config {config}")
        t0 = time.perf_counter()
        appel(client, modele, taches[0]["enonce"], 0)          # chauffe : charge le modèle, non comptée
        print(f"  chargement + chauffe : {time.perf_counter() - t0:.1f} s")
        with open(a.sortie_taches, "a", encoding="utf-8") as f:
            for t in taches:
                for essai in range(a.essais):
                    if (t["id"], config, essai) in deja:
                        continue
                    debut = time.perf_counter()
                    rep = appel(client, modele, t["enonce"], essai)
                    latence = time.perf_counter() - debut
                    code = extraire_code(rep["message"]["content"])
                    r = executer(code, t["tests"], delai=20, verifier_ast=False)
                    n_tok, duree_ns = rep.get("eval_count"), rep.get("eval_duration")
                    ligne = {"tid": t["id"], "config": config, "essai": essai, "code": code,
                             "reussi": r["ok"], "etapes": 1, "latence_s": round(latence, 3), "bloque": False,
                             "modele": modele, "quantification": quantif, "temperature": 0.0, "seed": essai,
                             "tokens_sortie": n_tok,
                             "eval_duration_s": round(duree_ns / 1e9, 3) if duree_ns else None,
                             "tokens_s": round(n_tok / (duree_ns / 1e9), 2) if n_tok and duree_ns else None}
                    f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
                    f.flush()
                    existantes.append(ligne)
                    print(f"  {t['id']} essai {essai} : {'✅' if r['ok'] else '❌'} ({latence:.1f} s, "
                          f"{ligne['tokens_s'] or '?'} tok/s)")

        # mémoire occupée par le modèle chargé, puis déchargement pour mesurer l'autre seul
        charge = [m for m in api_ps() if (m.get("model") or m.get("name")) in (modele, modele + ":latest")]
        taille = charge[0].get("size") if charge else None
        vram = charge[0].get("size_vram") if charge else None
        client.generate(model=modele, prompt="", keep_alive=0)

        lignes = [r for r in existantes if r["config"] == config and (not a.taches or r["tid"] in a.taches)]
        par_tache = {}
        for r in lignes:
            par_tache.setdefault(r["tid"], []).append(bool(r["reussi"]))
        lat = [r["latence_s"] for r in lignes]
        debit = [r["tokens_s"] for r in lignes if r.get("tokens_s")]
        bilan.append({
            "modele": modele, "quantification": quantif, "config": config,
            "taches": len(par_tache), "essais": len(lignes),
            "pass1": round(statistics.mean(sum(v) / len(v) for v in par_tache.values()), 4) if par_tache else None,
            "tokens_s_median": round(statistics.median(debit), 2) if debit else None,
            "latence_median_s": round(statistics.median(lat), 3) if lat else None,
            "latence_p95_s": round(quantile(lat, 0.95), 3) if lat else None,
            "memoire_ollama_mo": round(taille / 2**20, 1) if taille else None,
            "memoire_vram_mo": round(vram / 2**20, 1) if vram else None,
            "contexte": "num_predict 1024, température 0, think=False",
        })
        print(f"  pass@1 {bilan[-1]['pass1']}  débit médian {bilan[-1]['tokens_s_median']} tok/s  "
              f"latence médiane {bilan[-1]['latence_median_s']} s  mémoire {bilan[-1]['memoire_ollama_mo']} Mo")

    ecrire_jsonl(a.sortie, bilan)
    print(f"\n-> {os.path.relpath(a.sortie, RACINE)}\n   python evaluer.py taches data/taches.jsonl "
          f"{os.path.relpath(a.sortie_taches, RACINE)} --rejouer --k 5")


if __name__ == "__main__":
    main()
