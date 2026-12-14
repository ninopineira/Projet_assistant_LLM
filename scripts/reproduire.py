"""Reproduction des tableaux et figures du rapport.

    python scripts/reproduire.py --rapide     # < 5 min : relit resultats/ et régénère tableaux et figures
    python scripts/reproduire.py --complet    # relance d'abord les expériences (modèles, Ollama), puis --rapide

--rapide n'appelle aucun modèle et n'utilise pas le réseau : il lit seulement les fichiers de resultats/
(et data/ pour les questions et les tâches), lance les commandes de evaluer.py sur ceux qui existent et
écrit :
  - resultats/tableaux/*.md   un tableau Markdown par commande de evaluer.py (+ tokenisation.md / .csv)
  - resultats/figures/*.png   figures du rapport (si matplotlib est installé)
Un fichier absent est signalé et sauté, sans arrêter le script.
"""
import argparse
import csv
import json
import os
import subprocess
import sys
import time
from collections import defaultdict

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RACINE, "resultats")
TABLEAUX = os.path.join(RES, "tableaux")
FIGURES = os.path.join(RES, "figures")
sys.path.insert(0, RACINE)
import evaluer  # noqa: E402  (fourni par le kit, bibliothèque standard seulement)


def chemin(*morceaux):
    return os.path.join(RACINE, *morceaux)


def existe(rel):
    return os.path.exists(chemin(rel))


def bibliotheque():
    try:
        with open(chemin("verifdoc.json"), encoding="utf-8") as f:
            return json.load(f).get("bibliotheque", "sortedcontainers")
    except (OSError, ValueError):
        return "sortedcontainers"


def manquants(fichiers):
    return [f for f in fichiers if not existe(f)]


# ------------------------------------------------------------ tableaux evaluer.py
def tableaux_evaluer():
    bib = bibliotheque()
    commandes = [
        ("recherche", ["recherche", "data/questions.jsonl", "resultats/recherche.jsonl"],
         ["data/questions.jsonl", "resultats/recherche.jsonl"]),
        ("generation", ["generation", "data/questions.jsonl", "resultats/generation.jsonl", "--bib", bib],
         ["data/questions.jsonl", "resultats/generation.jsonl"]),
        ("taches", ["taches", "data/taches.jsonl", "resultats/taches.jsonl", "--k", "5"],
         ["data/taches.jsonl", "resultats/taches.jsonl"]),
        ("format", ["format", "resultats/format.jsonl", "--bib", bib], ["resultats/format.jsonl"]),
        ("ppl", ["ppl", "resultats/ppl.jsonl"] + (["resultats/vrai_faux.jsonl"] if existe("resultats/vrai_faux.jsonl") else []),
         ["resultats/ppl.jsonl"]),
        ("attaques", ["attaques", "data/attaques.jsonl", "resultats/attaques.jsonl"],
         ["data/attaques.jsonl", "resultats/attaques.jsonl"]),
    ]
    for nom, args, entrees in commandes:
        absents = manquants(entrees)
        if absents:
            print(f"  [sauté] {nom} : absent(s) {', '.join(absents)}")
            continue
        p = subprocess.run([sys.executable, "evaluer.py"] + args, cwd=RACINE,
                           capture_output=True, text=True, timeout=240)
        if p.returncode != 0:
            print(f"  [erreur] evaluer.py {nom} : {p.stderr.strip().splitlines()[-1:]}")
            continue
        sortie = os.path.join(TABLEAUX, f"{nom}.md")
        with open(sortie, "w", encoding="utf-8") as f:
            f.write(f"<!-- python evaluer.py {' '.join(args)} -->\n\n{p.stdout}")
        print(f"  [ok] {os.path.relpath(sortie, RACINE)}")


# ------------------------------------------------------------------ tokenisation
def tableau_tokenisation():
    src = chemin("resultats", "tokenisation.json")
    if not os.path.exists(src):
        print("  [sauté] tokenisation : resultats/tokenisation.json absent")
        return None
    with open(src, encoding="utf-8") as f:
        d = json.load(f)
    lignes = []
    for tok, types in d.get("par_type", {}).items():
        for typ, v in types.items():
            lignes.append([tok, typ, v.get("textes"), v.get("mots"), v.get("tokens"),
                           v.get("tokens_par_mot"), v.get("tokens_par_caractere")])
    entetes = ["tokenizer", "type de texte", "textes", "mots", "tokens", "tokens/mot", "tokens/caractère"]
    with open(os.path.join(TABLEAUX, "tokenisation.md"), "w", encoding="utf-8") as f:
        f.write("## Tokenisation (resultats/tokenisation.json)\n\n" + evaluer.tableau(entetes, lignes) + "\n")
    with open(os.path.join(TABLEAUX, "tokenisation.csv"), "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([entetes] + lignes)
    print("  [ok] resultats/tableaux/tokenisation.md et .csv")
    return d


# ----------------------------------------------------------------------- figures
def rappel5_par_config():
    qs = {q["id"]: q for q in evaluer.lire_jsonl(chemin("data", "questions.jsonl"))}
    par = defaultdict(list)
    for r in evaluer.lire_jsonl(chemin("resultats", "recherche.jsonl")):
        q = qs.get(r["qid"])
        if not q or not q.get("preuves"):
            continue
        rangs = [i for i, p in enumerate(r["passages"], 1)
                 if any(evaluer.est_pertinent(p, pr) for pr in q["preuves"])]
        par[r["config"]].append(1.0 if rangs and rangs[0] <= 5 else 0.0)
    return {c: sum(v) / len(v) for c, v in sorted(par.items()) if v}


def pass_par_temperature(k=5):
    par = defaultdict(lambda: defaultdict(list))
    temp = {}
    for r in evaluer.lire_jsonl(chemin("resultats", "taches.jsonl")):
        par[r["config"]][r["tid"]].append(bool(r.get("reussi")))
        if r.get("temperature") is not None and r["config"].startswith("llm_seul_"):  # LLM seul uniquement
            temp[r["config"]] = float(r["temperature"])
    points = []
    for conf, d in par.items():
        if conf not in temp:
            continue
        p1 = [sum(e) / len(e) for e in d.values()]
        pk = [evaluer.pass_at_k(len(e), sum(e), k) for e in d.values()]
        points.append((temp[conf], sum(p1) / len(p1), sum(pk) / len(pk)))
    return sorted(points)


def rappel5_par_taille():
    """{recherche: [(taille de fenêtre, rappel@5), ...]} à partir de resultats/parametre_fenetre.jsonl."""
    par = defaultdict(lambda: defaultdict(list))
    for r in evaluer.lire_jsonl(chemin("resultats", "parametre_fenetre.jsonl")):
        par[r["recherche"]][r["taille"]].append(1.0 if r["rang"] and r["rang"] <= 5 else 0.0)
    return {rech: sorted((t, sum(v) / len(v)) for t, v in d.items()) for rech, d in sorted(par.items())}


def figures(tokenisation):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  [sauté] figures : matplotlib non installé (pip install -r requirements.txt)")
        return

    if tokenisation:
        par_type = tokenisation.get("par_type", {})
        toks = list(par_type)
        types = sorted({t for v in par_type.values() for t in v})
        fig, ax = plt.subplots(figsize=(6, 3.5))
        larg = 0.8 / max(len(toks), 1)
        for i, tok in enumerate(toks):
            xs = [j + i * larg for j in range(len(types))]
            ax.bar(xs, [par_type[tok].get(t, {}).get("tokens_par_mot", 0) for t in types], larg, label=tok)
        ax.set_xticks([j + larg * (len(toks) - 1) / 2 for j in range(len(types))])
        ax.set_xticklabels(types)
        ax.set_ylabel("tokens par mot")
        ax.set_title("Coût de tokenisation par type de texte")
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(FIGURES, "tokenisation.png"), dpi=150)
        plt.close(fig)
        print("  [ok] resultats/figures/tokenisation.png")

    if existe("resultats/recherche.jsonl") and existe("data/questions.jsonl"):
        r5 = rappel5_par_config()
        if r5:
            fig, ax = plt.subplots(figsize=(6, 3.5))
            ax.barh(list(r5), list(r5.values()))
            ax.set_xlim(0, 1)
            ax.set_xlabel("rappel@5")
            ax.set_title("Recherche : rappel@5 par configuration")
            fig.tight_layout()
            fig.savefig(os.path.join(FIGURES, "recherche_rappel5.png"), dpi=150)
            plt.close(fig)
            print("  [ok] resultats/figures/recherche_rappel5.png")
        else:
            print("  [sauté] figure recherche : aucune question avec preuve")
    else:
        print("  [sauté] figure recherche : resultats/recherche.jsonl ou data/questions.jsonl absent")

    if existe("resultats/taches.jsonl"):
        pts = pass_par_temperature()
        if pts:
            fig, ax = plt.subplots(figsize=(6, 3.5))
            ax.plot([p[0] for p in pts], [p[1] for p in pts], "o-", label="pass@1")
            ax.plot([p[0] for p in pts], [p[2] for p in pts], "s--", label="pass@5")
            ax.set_ylim(0, 1)
            ax.set_xlabel("température")
            ax.set_ylabel("taux de réussite")
            ax.set_title("Tâches de code, LLM seul : effet de la température")
            ax.legend()
            fig.tight_layout()
            fig.savefig(os.path.join(FIGURES, "taches_temperature.png"), dpi=150)
            plt.close(fig)
            print("  [ok] resultats/figures/taches_temperature.png")
        else:
            print("  [sauté] figure tâches : aucune ligne avec température")
    else:
        print("  [sauté] figure tâches : resultats/taches.jsonl absent")

    if existe("resultats/parametre_fenetre.jsonl"):
        fig, ax = plt.subplots(figsize=(6, 3.5))
        for rech, pts in rappel5_par_taille().items():
            ax.plot([p[0] for p in pts], [p[1] for p in pts], "o-", label=rech)
        ax.set_ylim(0, 1)
        ax.set_xlabel("taille de fenêtre (mots, chevauchement = 1/3)")
        ax.set_ylabel("rappel@5")
        ax.set_title("Recherche : effet de la taille des fenêtres")
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(FIGURES, "parametre_fenetre.png"), dpi=150)
        plt.close(fig)
        print("  [ok] resultats/figures/parametre_fenetre.png")
    else:
        print("  [sauté] figure taille de fenêtre : resultats/parametre_fenetre.jsonl absent")


# ---------------------------------------------------------------------- complet
def experiences():
    env = dict(os.environ, PYTHONPATH=os.path.join(RACINE, "src"))
    etapes = [
        [sys.executable, "-m", "verifdoc.tokenisation"],
        [sys.executable, "-m", "verifdoc.rag"],
        [sys.executable, "scripts/parametre_fenetre.py"],
        [sys.executable, "scripts/decodage.py"],
        [sys.executable, "scripts/generation.py"],
        [sys.executable, "scripts/perplexite.py"],
    ]
    for cmd in etapes:
        print("$ " + " ".join(cmd[1:]))
        p = subprocess.run(cmd, cwd=RACINE, env=env)
        if p.returncode != 0:
            print(f"  [erreur] code {p.returncode}, on continue avec les résultats existants")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--rapide", action="store_true", help="tableaux et figures à partir de resultats/ (< 5 min)")
    g.add_argument("--complet", action="store_true", help="relance les expériences puis fait --rapide")
    a = ap.parse_args()
    t0 = time.time()
    os.makedirs(TABLEAUX, exist_ok=True)
    os.makedirs(FIGURES, exist_ok=True)
    if a.complet:
        print("== Expériences")
        experiences()
    print("== Tableaux (evaluer.py)")
    tableaux_evaluer()
    print("== Tokenisation")
    tok = tableau_tokenisation()
    print("== Figures")
    figures(tok)
    print(f"Terminé en {time.time() - t0:.1f} s.")


if __name__ == "__main__":
    main()
