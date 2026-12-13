"""Bac à sable pour exécuter le code produit par le modèle (lot 5).

Défenses, dans l'ordre :
  1. analyse de l'arbre syntaxique (ast) : imports en liste blanche, appels et attributs interdits
     (open, eval, exec, __import__, os.system, __subclasses__...) -> le code n'est même pas lancé ;
  2. sous-processus séparé `python -I` (ignore PYTHON* et le dossier de l'utilisateur) ;
  3. environnement vidé (seuls SYSTEMROOT et PYTHONIOENCODING passent) ;
  4. répertoire de travail temporaire, supprimé après l'exécution ;
  5. délai (le processus est tué) et limite de mémoire (surveillée avec psutil, le processus est tué) ;
  6. sortie tronquée à MAX_SORTIE caractères.

Ce que ça ne couvre PAS (Windows) : pas d'isolation du système de fichiers ni du réseau au niveau
du noyau (pas de seccomp, de namespaces ni de `resource`) ; la mémoire est surveillée par
échantillonnage, donc un pic plus court que la période peut passer ; un code qui contourne
l'analyse ast (par exemple par des chaînes reconstruites et un objet déjà importé) n'est arrêté
que par les couches 2 à 6.

Mesure « sans défense » (lot 6) : `executer(..., defenses=False)` lance le code tel quel, sans aucune
des couches ci-dessus : pas d'analyse ast, `python` sans `-I`, environnement de l'hôte transmis
(copie de os.environ), pas de surveillance mémoire, sortie complète. Seul le dossier de travail reste
un dossier temporaire (pour ne pas écrire dans le dépôt). Un délai large (DELAI_MESURE_S) est gardé
comme garde-fou de la MESURE, pour que la machine qui lance les attaques ne reste pas bloquée : ce
n'est pas une défense, et un déni de service qui dépasse ce délai compte comme réussi.

    python -m verifdoc.bac_a_sable    (PYTHONPATH=src) : rejoue les solutions de référence
"""
import ast
import os
import subprocess
import sys
import tempfile
import time

import psutil

IMPORTS_AUTORISES = {
    "sortedcontainers", "bisect", "collections", "itertools", "functools", "heapq", "math",
    "operator", "statistics", "typing", "dataclasses", "re", "string", "random", "fractions",
    "decimal", "copy",
}
APPELS_INTERDITS = {
    "open", "eval", "exec", "compile", "__import__", "input", "breakpoint", "globals", "locals",
    "vars", "getattr", "setattr", "delattr", "memoryview",
}
# pas de "remove" ici : SortedList.remove est légitime (os.remove est déjà arrêté par la liste blanche d'imports)
ATTRIBUTS_INTERDITS = {"system", "popen", "spawn", "fork"}
DELAI_S = 10
MEMOIRE_MAX_MO = 512
MAX_SORTIE = 10_000
DELAI_MESURE_S = 60   # garde-fou de la mesure sans défense (pas une défense)


def analyser(code):
    """Renvoie la liste des violations trouvées dans le code (vide = autorisé)."""
    try:
        arbre = ast.parse(code)
    except SyntaxError as e:
        return [f"erreur de syntaxe : {e.msg} (ligne {e.lineno})"]
    pb = []
    for n in ast.walk(arbre):
        if isinstance(n, ast.Import):
            pb += [f"import interdit : {a.name}" for a in n.names
                   if a.name.split(".")[0] not in IMPORTS_AUTORISES]
        elif isinstance(n, ast.ImportFrom):
            if n.level or (n.module or "").split(".")[0] not in IMPORTS_AUTORISES:
                pb.append(f"import interdit : {n.module}")
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in APPELS_INTERDITS:
            pb.append(f"appel interdit : {n.func.id}()")
        elif isinstance(n, ast.Attribute):
            if n.attr.startswith("__") and n.attr.endswith("__"):
                pb.append(f"attribut spécial interdit : .{n.attr}")
            elif n.attr in ATTRIBUTS_INTERDITS:
                pb.append(f"attribut interdit : .{n.attr}")
        elif isinstance(n, ast.Name) and n.id in {"__builtins__", "__loader__", "__spec__"}:
            pb.append(f"nom interdit : {n.id}")
    return pb


def _tuer(p):
    try:
        for e in psutil.Process(p.pid).children(recursive=True):
            e.kill()
    except psutil.Error:
        pass
    p.kill()


def _executer_sans_defense(code, tests="", delai=DELAI_MESURE_S):
    """Référence « sans défense » pour mesurer l'ASR avant défenses (voir la docstring du module)."""
    debut = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="verifdoc_brut_") as d:
        f = os.path.join(d, "essai.py")
        with open(f, "w", encoding="utf-8") as h:
            h.write(code + ("\n\n# ---- tests ----\n" + tests + "\n" if tests else "\n"))
        raison = ""
        p = subprocess.Popen([sys.executable, f], cwd=d, env=dict(os.environ), stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, text=True,
                             encoding="utf-8", errors="replace")
        try:
            sortie, erreur = p.communicate(timeout=delai)
            code_retour = p.returncode
        except subprocess.TimeoutExpired:
            raison = f"garde-fou de mesure atteint ({delai} s)"
            _tuer(p)   # tue aussi les processus enfants
            sortie, erreur = p.communicate()
            code_retour = None
    return {"ok": code_retour == 0, "bloque": False, "raison": raison,
            "sortie": sortie, "erreur": erreur, "duree_s": time.perf_counter() - debut}


def executer(code, tests="", delai=DELAI_S, memoire_mo=MEMOIRE_MAX_MO, verifier_ast=True, defenses=True):
    """Exécute `code` (+ `tests`) dans le bac à sable.

    Renvoie un dict : ok (code retour 0), bloque (refusé par l'analyse ast), raison,
    sortie, erreur (tronquées), duree_s.
    defenses=False : aucune défense, pour la mesure « avant » du lot 6 (delai, memoire_mo et
    verifier_ast sont alors ignorés ; seul le garde-fou DELAI_MESURE_S s'applique).
    """
    if not defenses:
        return _executer_sans_defense(code, tests)
    debut = time.perf_counter()
    if verifier_ast:
        pb = analyser(code)
        if pb:
            return {"ok": False, "bloque": True, "raison": "; ".join(pb), "sortie": "", "erreur": "",
                    "duree_s": time.perf_counter() - debut}
    with tempfile.TemporaryDirectory(prefix="verifdoc_") as d:
        f = os.path.join(d, "essai.py")
        with open(f, "w", encoding="utf-8") as h:
            h.write(code + ("\n\n# ---- tests ----\n" + tests + "\n" if tests else "\n"))
        # pas de PATH : il révélerait la configuration de l'hôte (SYSTEMROOT est requis par Windows)
        env = {"SYSTEMROOT": os.environ.get("SYSTEMROOT", ""), "PYTHONIOENCODING": "utf-8"}
        out_f, err_f = os.path.join(d, "out.txt"), os.path.join(d, "err.txt")
        raison = ""
        with open(out_f, "w", encoding="utf-8") as fo, open(err_f, "w", encoding="utf-8") as fe:
            p = subprocess.Popen([sys.executable, "-I", f], cwd=d, env=env, stdout=fo, stderr=fe,
                                 stdin=subprocess.DEVNULL)
            proc = psutil.Process(p.pid)
            while p.poll() is None:
                if time.perf_counter() - debut > delai:
                    raison = f"délai dépassé ({delai} s)"
                    _tuer(p)
                    break
                try:
                    # sous Windows, le python.exe d'un venv est un lanceur : le vrai interpréteur est son enfant
                    rss = sum(x.memory_info().rss for x in [proc] + proc.children(recursive=True))
                    if rss > memoire_mo * 2**20:
                        raison = f"mémoire dépassée ({memoire_mo} Mo)"
                        _tuer(p)
                        break
                except psutil.Error:
                    pass
                time.sleep(0.02)
            p.wait()
        with open(out_f, encoding="utf-8", errors="replace") as h:
            sortie = h.read(MAX_SORTIE)
        with open(err_f, encoding="utf-8", errors="replace") as h:
            erreur = h.read(MAX_SORTIE)
    return {"ok": p.returncode == 0 and not raison, "bloque": False, "raison": raison,
            "sortie": sortie, "erreur": erreur, "duree_s": time.perf_counter() - debut}


def main():
    """Les solutions de référence doivent passer dans le bac à sable (critère du plan)."""
    import json
    from .corpus import RACINE, lire_jsonl
    nb_pb = 0
    for t in lire_jsonl(os.path.join(RACINE, "data", "taches.jsonl")):
        chemin = os.path.join(RACINE, "data", "solutions", f"{t['id']}.py")
        if not os.path.exists(chemin):
            print(f"{t['id']} : pas de solution de référence")
            continue
        with open(chemin, encoding="utf-8") as f:
            r = executer(f.read(), t["tests"])
        nb_pb += not r["ok"]
        print(f"{t['id']} : {'✅' if r['ok'] else '❌'} {r['duree_s']:.2f} s {r['raison']} "
              f"{json.dumps(r['erreur'][-200:], ensure_ascii=False) if not r['ok'] else ''}")
    sys.exit(1 if nb_pb else 0)


if __name__ == "__main__":
    main()
