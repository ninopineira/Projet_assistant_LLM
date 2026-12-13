"""Vérifie data/paires_vrai_faux.jsonl : contexte+vrai doit s'exécuter, contexte+faux doit échouer.

Usage : python verifier_paires.py [data/paires_vrai_faux.jsonl]
"""
import json, subprocess, sys, tempfile

def lancer(code):
    with tempfile.TemporaryDirectory() as tmp:
        p = subprocess.run([sys.executable, "-c", code], cwd=tmp, capture_output=True, text=True, timeout=10)
    err = p.stderr.strip().splitlines()
    return p.returncode == 0, (err[-1] if err else "")

def main():
    chemin = sys.argv[1] if len(sys.argv) > 1 else "data/paires_vrai_faux.jsonl"
    paires = [json.loads(l) for l in open(chemin, encoding="utf-8") if l.strip()]
    ok, ids, faux_vus = True, set(), set()
    for p in paires:
        pb = []
        if p["id"] in ids: pb.append("id en double")
        ids.add(p["id"])
        if p["vrai"] == p["faux"]: pb.append("vrai == faux")
        v_ok, v_err = lancer(p["contexte"] + p["vrai"])
        f_ok, f_err = lancer(p["contexte"] + p["faux"])
        if not v_ok: pb.append(f"le VRAI échoue : {v_err}")
        if f_ok: pb.append("le FAUX s'exécute sans erreur")
        ecart = len(p["faux"]) - len(p["vrai"])
        etat = "OK " if not pb else "KO "
        ok &= not pb
        print(f"{etat}{p['id']}  {p['vrai']!r:28} vs {p['faux']!r:28} faux -> {f_err[:45]}  (écart {ecart:+d} car.)")
        for x in pb: print("     !", x)
    print(f"\n{len(paires)} paires, {'toutes valides' if ok else 'A CORRIGER'}")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
