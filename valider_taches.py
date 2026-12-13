"""Valide la sévérité des tests des tâches de code (lot 1, VerifDoc).

Pour chaque tâche de data/taches.jsonl :
  1. vérifie les champs (au moins 4 assert, difficulté, symboles présents dans le corpus) ;
  2. exécute les tests sur la solution de référence data/solutions/<id>.py :
     TOUS les assert doivent passer ;
  3. exécute les tests sur chaque solution volontairement fausse
     data/mutants/<id>_*.py : chacune doit faire échouer AU MOINS un assert
     (mutant « tué »). Un mutant « survivant » signale un test trop permissif.

Usage :
  python valider_taches.py data/taches.jsonl
  python valider_taches.py data/taches.jsonl --ids TB04 TB05 --corpus data/corpus/*.jsonl

Code de sortie : 0 si toutes les références passent et aucun mutant ne survit, 1 sinon.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import tempfile

# Exécuté dans un processus Python séparé : charge le code, puis lance
# chaque ligne de `tests` une à une et note le résultat de chaque assert.
RUNNER = r'''
import json, sys, traceback
data = json.load(sys.stdin)
ns = {"__name__": "__tache__"}
out = {"chargement": None, "lignes": []}
try:
    exec(compile(data["code"], "<solution>", "exec"), ns)
except BaseException as e:
    out["chargement"] = f"{type(e).__name__}: {e}"
    print(json.dumps(out)); sys.exit(0)
for ligne in data["tests"].split("\n"):
    if not ligne.strip():
        continue
    try:
        exec(compile(ligne, "<test>", "exec"), ns)
        statut, detail = "ok", ""
    except AssertionError as e:
        statut, detail = "echec", str(e)
    except BaseException as e:
        statut, detail = "erreur", f"{type(e).__name__}: {e}"
    out["lignes"].append({"ligne": ligne, "statut": statut, "detail": detail[:200]})
print(json.dumps(out))
'''


def executer(code, tests, timeout):
    """Renvoie le dict produit par RUNNER, ou un dict décrivant un timeout/crash."""
    with tempfile.TemporaryDirectory() as tmp:  # cwd neutre : aucun fichier local importé par erreur
        try:
            p = subprocess.run([sys.executable, "-c", RUNNER], cwd=tmp,
                               input=json.dumps({"code": code, "tests": tests}),
                               capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"chargement": None, "lignes": [], "timeout": True}
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        return {"chargement": f"processus planté : {p.stderr.strip()[-300:]}", "lignes": []}


def echoue(res):
    return bool(res.get("timeout") or res["chargement"]
                or any(l["statut"] != "ok" for l in res["lignes"]))


def premiere_ligne_doc(chemin):
    import ast
    try:
        doc = ast.get_docstring(ast.parse(open(chemin, encoding="utf-8").read()))
    except SyntaxError:
        return "(fichier illisible)"
    return (doc or "").strip().splitlines()[0] if doc else "(pas de description)"


def charger_symboles(fichiers):
    ids = set()
    for f in fichiers:
        with open(f, encoding="utf-8") as fh:
            for l in fh:
                if l.strip():
                    ids.add(json.loads(l)["id"])
    return ids


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("taches")
    ap.add_argument("--solutions", default="data/solutions")
    ap.add_argument("--mutants", default="data/mutants")
    ap.add_argument("--corpus", nargs="*", default=None,
                    help="fichiers JSONL du corpus, pour vérifier symboles_utiles "
                         "(défaut : data/corpus/*.jsonl)")
    ap.add_argument("--ids", nargs="*", help="ne valider que ces tâches")
    ap.add_argument("--timeout", type=float, default=10.0)
    ap.add_argument("--json", help="écrire aussi le rapport détaillé dans ce fichier")
    a = ap.parse_args()

    corpus = a.corpus if a.corpus is not None else glob.glob("data/corpus/*.jsonl")
    if not corpus:
        print("! aucun fichier de corpus trouvé : vérification des symboles sautée")
    symboles = charger_symboles(corpus) if corpus else None

    taches = [json.loads(l) for l in open(a.taches, encoding="utf-8") if l.strip()]
    if a.ids:
        taches = [t for t in taches if t["id"] in a.ids]

    rapport, ok_global = [], True
    tot_tues = tot_mut = 0
    for t in taches:
        tid, tests = t["id"], t.get("tests", "")
        print(f"\n=== {tid} ({t.get('difficulte', '?')}) ===")
        avert = []
        n_assert = sum(1 for l in tests.split("\n") if l.strip().startswith("assert"))
        if n_assert < 4:
            avert.append(f"{n_assert} assert (attendu : au moins 4)")
        if t.get("difficulte") not in ("facile", "moyen", "difficile"):
            avert.append(f"difficulte invalide : {t.get('difficulte')!r}")
        if symboles is not None:
            for s in t.get("symboles_utiles", []):
                if s not in symboles:
                    avert.append(f"symbole absent du corpus : {s}")
        if not t.get("verifie_par"):
            avert.append("verifie_par vide")
        for w in avert:
            print(f"  ! {w}")

        entree = {"id": tid, "avertissements": avert, "reference": None, "mutants": []}

        ref = os.path.join(a.solutions, f"{tid}.py")
        if not os.path.exists(ref):
            print(f"  REFERENCE MANQUANTE : {ref}")
            ok_global = False
        else:
            r = executer(open(ref, encoding="utf-8").read(), tests, a.timeout)
            entree["reference"] = r
            if echoue(r):
                ok_global = False
                print("  REFERENCE ECHOUE  <- un assert est faux, ou la référence l'est")
                if r.get("timeout"):
                    print("    timeout")
                if r["chargement"]:
                    print(f"    chargement : {r['chargement']}")
                for l in r["lignes"]:
                    if l["statut"] != "ok":
                        print(f"    [{l['statut']}] {l['ligne']}  {l['detail']}")
            else:
                print(f"  référence : {len(r['lignes'])} lignes OK")

        muts = sorted(glob.glob(os.path.join(a.mutants, f"{tid}_*.py")))
        if not muts:
            print("  (aucun mutant)")
        for m in muts:
            nom = os.path.basename(m)[len(tid) + 1:-3]
            r = executer(open(m, encoding="utf-8").read(), tests, a.timeout)
            tue = echoue(r)
            tueurs = [l["ligne"] for l in r["lignes"] if l["statut"] != "ok"]
            if r.get("timeout"):
                tueurs = ["(timeout)"]
            elif r["chargement"]:
                tueurs = [f"(chargement : {r['chargement']})"]
            tot_mut += 1
            tot_tues += tue
            ok_global &= tue
            entree["mutants"].append({"nom": nom, "tue": tue, "tue_par": tueurs})
            if tue:
                print(f"  tué       {nom:28s} par : {tueurs[0][:70]}")
            else:
                print(f"  SURVIVANT {nom:28s} -> {premiere_ligne_doc(m)}")
        rapport.append(entree)

    print(f"\nMutants tués : {tot_tues}/{tot_mut}")
    print("RESULTAT :", "OK" if ok_global else "A CORRIGER")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(rapport, fh, ensure_ascii=False, indent=1)
    sys.exit(0 if ok_global else 1)


if __name__ == "__main__":
    main()
