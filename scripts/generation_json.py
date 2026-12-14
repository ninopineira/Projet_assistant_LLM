"""Génération (lot 4) : qwen3:1.7b répond aux questions, sans RAG et avec RAG.

  - sans_rag : la question seule ;
  - rag      : la question + les K premiers passages de la recherche hybride par symbole
               (lus dans resultats/recherche.jsonl, config hybride_symbole), numérotés [1] à [K] ;
               le modèle doit citer ces numéros et répondre « n'existe pas » si les sources ne
               contiennent pas la réponse. Les numéros cités sont ensuite remplacés par l'identifiant
               du passage (ce que evaluer.py vérifie) ; un numéro hors de 1..K reste tel quel et
               compte donc comme citation invalide. La réponse d'origine est gardée (reponse_brute).
La réponse est demandée en JSON {"reponse", "code", "refus"} (sortie structurée d'Ollama).
Une ligne par question et par config dans resultats/generation.jsonl, au format de
evaluer.py generation. Le script reprend là où il s'est arrêté.

Jugement humain : le script écrit resultats/jugement_generation.csv (une ligne par réponse,
colonne `exacte` vide). On la remplit à la main (1 = exacte, 0 = fausse, vide = non jugée), puis
    python scripts/generation_json.py --jugements
recopie les jugements dans resultats/generation.jsonl (sans relancer le modèle).

    python scripts/generation_json.py --questions QB01 QB02      # essai rapide
    python scripts/generation_json.py                            # 43 questions x 2 configs
    python evaluer.py generation data/questions.jsonl resultats/generation.jsonl --bib sortedcontainers
"""
import argparse
import csv
import json
import os
import re
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
from verifdoc.corpus import ecrire_jsonl, lire_jsonl  # noqa: E402

MODELE = "qwen3:1.7b"
K = 5
RECHERCHE = "hybride_symbole"
SORTIE = os.path.join(RACINE, "resultats", "generation_json.jsonl")
JUGEMENT = os.path.join(RACINE, "resultats", "jugement_generation.csv")
# Le booléen "refus" du modèle est peu fiable (vrai sur des réponses correctes) : un refus n'est
# compté que si le modèle le déclare ET que le texte le dit. La valeur brute est gardée (refus_modele).
TEXTE_REFUS = re.compile(r"n'existe pas|n’existe pas|pas disponible|n'est pas (?:présente?|disponible|documentée?)"
                         r"|ne contien(?:t|nent) pas|aucune? (?:méthode|fonction|paramètre|information)", re.I)

SCHEMA = {"type": "object",
          "properties": {"reponse": {"type": "string"}, "code": {"type": "string"},
                         "sources": {"type": "array", "items": {"type": "integer"}},
                         "refus": {"type": "boolean"}},
          "required": ["reponse", "code", "sources", "refus"]}
CONSIGNE_JSON = ("Réponds en français, uniquement par un objet JSON {\"reponse\": texte, \"code\": exemple Python "
                 "ou \"\", \"sources\": liste des numéros des sources utilisées ([] sans sources), \"refus\": true si ce qui est demandé n'existe pas dans sortedcontainers, sinon false}. "
                 "Écris les noms complets des API (par exemple sortedcontainers.SortedList.add).")
SYSTEME = {
    "sans_rag": "Tu es un assistant pour la bibliothèque Python sortedcontainers 2.4.0. " + CONSIGNE_JSON,
    "rag": ("Tu es un assistant pour la bibliothèque Python sortedcontainers 2.4.0. Réponds UNIQUEMENT à partir "
            "des sources fournies, numérotées [1] à [5]. Cite les sources utilisées : leur numéro entre "
            "crochets dans le texte, par exemple « ... lève KeyError [2]. », et la liste de ces numéros dans "
            "\"sources\". Si les sources ne "
            "contiennent pas ce qui est demandé, dis que cela n'existe pas dans la documentation et mets "
            "\"refus\": true. " + CONSIGNE_JSON),
}


def invite(question, passages):
    if not passages:
        return f"Question : {question}"
    sources = "\n\n".join(f"[{i}] {p['texte']}" for i, p in enumerate(passages, 1))
    return f"Question : {question}\n\nSources :\n{sources}"


def numeros_vers_ids(texte, passages):
    """[2] -> [id du 2e passage] ; [1, 3] -> [id1, id3] ; les autres crochets sont laissés tels quels."""
    def remplacer(m):
        parties = [x.strip() for x in m.group(1).split(",")]
        if not all(x.isdigit() for x in parties):
            return m.group(0)
        return "[" + ", ".join(passages[int(x) - 1]["id"] if 1 <= int(x) <= len(passages) else x
                               for x in parties) + "]"
    return re.sub(r"\[([^\[\]]+)\]", remplacer, texte)


def generer(a):
    import ollama
    questions = [q for q in lire_jsonl(os.path.join(RACINE, "data", "questions.jsonl"))
                 if not a.questions or q["id"] in a.questions]
    recherche = {r["qid"]: r["passages"] for r in lire_jsonl(os.path.join(RACINE, "resultats", "recherche.jsonl"))
                 if r["config"] == RECHERCHE}
    deja = {(r["qid"], r["config"]) for r in lire_jsonl(SORTIE)} if os.path.exists(SORTIE) else set()
    with open(SORTIE, "a", encoding="utf-8") as f:
        for config in ("sans_rag", "rag"):
            for q in questions:
                if (q["id"], config) in deja:
                    continue
                passages = recherche[q["id"]][:K] if config == "rag" else []
                debut = time.perf_counter()
                rep = ollama.chat(model=MODELE, think=False, format=SCHEMA,
                                  messages=[{"role": "system", "content": SYSTEME[config]},
                                            {"role": "user", "content": invite(q["question"], passages)}],
                                  options={"temperature": 0, "seed": 0, "num_predict": 512})
                latence = time.perf_counter() - debut
                brut = rep["message"]["content"]
                try:
                    obj = json.loads(brut)
                except json.JSONDecodeError:  # réponse coupée par num_predict : on garde le texte brut
                    obj = {"reponse": brut, "code": "", "refus": False}
                brute = str(obj.get("reponse", ""))
                nums = [n for n in obj.get("sources") or [] if isinstance(n, int)]
                if config == "rag" and nums and not re.search(r"\[\d+(?:,\s*\d+)*\]", brute):
                    # numéros donnés seulement dans le champ "sources" : on les ajoute en fin de réponse
                    brute += " [" + ", ".join(map(str, nums)) + "]"
                ligne = {"qid": q["id"], "config": config, "reponse": numeros_vers_ids(brute, passages),
                         "reponse_brute": brute,
                         "code": str(obj.get("code") or ""),
                         "refus": bool(obj.get("refus")) and bool(TEXTE_REFUS.search(brute)),
                         "refus_modele": bool(obj.get("refus")),
                         "passages_fournis": [{"id": p["id"]} for p in passages],
                         "exacte": None, "latence_s": round(latence, 3), "modele": MODELE,
                         "k": K if config == "rag" else 0, "tokens_sortie": rep.get("eval_count")}
                f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
                f.flush()
                print(f"{config} {q['id']} ({latence:.1f} s) refus={ligne['refus']} : {ligne['reponse'][:90]}")


def ecrire_fiche_jugement():
    """Crée ou complète le CSV de jugement sans écraser les jugements déjà saisis."""
    qs = {q["id"]: q for q in lire_jsonl(os.path.join(RACINE, "data", "questions.jsonl"))}
    juges = {}
    if os.path.exists(JUGEMENT):
        with open(JUGEMENT, encoding="utf-8-sig", newline="") as f:
            juges = {(l["qid"], l["config"]): l for l in csv.DictReader(f, delimiter=";")}
    champs = ["qid", "config", "exacte", "type", "question", "reponse_attendue", "reponse", "code", "refus"]
    with open(JUGEMENT, "w", encoding="utf-8-sig", newline="") as f:  # utf-8-sig : Excel lit les accents
        w = csv.DictWriter(f, fieldnames=champs, delimiter=";")
        w.writeheader()
        for r in sorted(lire_jsonl(SORTIE), key=lambda r: (r["qid"], r["config"])):
            q = qs[r["qid"]]
            ancien = juges.get((r["qid"], r["config"]), {})
            w.writerow({"qid": r["qid"], "config": r["config"], "exacte": ancien.get("exacte", ""),
                        "type": q.get("type"), "question": q["question"],
                        "reponse_attendue": q.get("reponse_attendue", ""), "reponse": r["reponse"],
                        "code": r["code"], "refus": r["refus"]})
    print(f"fiche de jugement : {JUGEMENT}")


def importer_jugements():
    with open(JUGEMENT, encoding="utf-8-sig", newline="") as f:
        juges = {(l["qid"], l["config"]): l["exacte"].strip() for l in csv.DictReader(f, delimiter=";")}
    lignes = lire_jsonl(SORTIE)
    n = 0
    for r in lignes:
        v = juges.get((r["qid"], r["config"]), "")
        r["exacte"] = None if v == "" else v in ("1", "oui", "o", "true", "vrai")
        n += r["exacte"] is not None
    ecrire_jsonl(SORTIE, lignes)
    print(f"{n} jugements recopiés dans {SORTIE}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--questions", nargs="*", help="identifiants (défaut : toutes)")
    ap.add_argument("--jugements", action="store_true", help="recopie le CSV de jugement, sans générer")
    a = ap.parse_args()
    if a.jugements:
        importer_jugements()
    else:
        generer(a)
        ecrire_fiche_jugement()


if __name__ == "__main__":
    main()
