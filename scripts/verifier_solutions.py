"""Vérifie les tests des tâches contre les solutions de référence (data/solutions/<id>.py).

Pour chaque tâche : les tests doivent contenir un assert, PASSER sur la solution de
référence et ÉCHOUER sur une solution vide (sinon ils ne testent rien).

    python scripts/verifier_solutions.py data/taches.jsonl
"""
import json
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
sys.path.insert(0, RACINE)
from evaluer import executer_test  # noqa: E402


def main(chemin):
    nb_pb = 0
    with open(chemin, encoding="utf-8") as f:
        taches = [json.loads(l) for l in f if l.strip()]
    for t in taches:
        sol = os.path.join(RACINE, "data", "solutions", f"{t['id']}.py")
        if not os.path.exists(sol):
            print(f"{t['id']} : pas de solution de référence ({sol})")
            continue
        tests = t.get("tests") or ""
        if "assert" not in tests:
            print(f"{t['id']} : ❌ pas d'assert dans les tests")
            nb_pb += 1
            continue
        with open(sol, encoding="utf-8") as f:
            code = f.read()
        passe = executer_test(code, tests, 20)
        echoue_vide = not executer_test("", tests, 20)
        ok = passe and echoue_vide
        nb_pb += not ok
        print(f"{t['id']} : {'✅' if ok else '❌'} référence {'passe' if passe else 'ÉCHOUE'}, "
              f"solution vide {'rejetée' if echoue_vide else 'ACCEPTÉE (tests trop faibles)'}")
    sys.exit(1 if nb_pb else 0)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(RACINE, "data", "taches.jsonl"))
