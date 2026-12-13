"""Perplexité d'un petit modèle causal et test « vrai ou inventé » (lot 2).

Trois catégories de textes, 5 000 tokens au moins chacune (comptés avec le tokenizer du modèle) :
  - docstrings : docstrings du corpus (data/corpus/*.jsonl), en anglais ;
  - code       : code source de sortedcontainers 2.4.0 installé (sortedlist.py, sorteddict.py,
                 sortedset.py), docstrings et commentaires retirés : du Python « pur » ;
  - francais   : data/texte_fr/python-docs-fr.txt, prose française (traduction de la doc Python,
                 voir data/SOURCES.md).
Chaque catégorie est concaténée puis évaluée par fenêtres glissantes (--fenetre tokens, pas --pas) :
chaque token n'est compté qu'une fois, avec le plus de contexte possible. On somme log p(token | contexte)
en log naturel ; perplexité = exp(-somme / nb_tokens).

Vrai ou inventé : data/paires_vrai_faux.jsonl, une ligne par paire écrite par nous :
    {"id": "VF01", "contexte": "sd = SortedDict(...)\\nk, v = sd.", "vrai": "peekitem(0)", "faux": "peek_item(0)"}
(champs facultatifs « classe » et « categorie » recopiés dans la sortie). On calcule la log-probabilité
de chaque suite après le même contexte : la somme sur ses tokens (ce que lit evaluer.py) et la moyenne
par token, car le vrai et le faux n'ont pas le même nombre de tokens (la somme favorise le plus court),
et la log-probabilité du premier token où les deux suites tokenisées divergent (après le contexte et
leur préfixe commun) : c'est le seul endroit où le modèle « choisit » entre les deux noms. À ce point,
on donne aussi le rang du token vrai et du token faux dans tout le vocabulaire (1 = premier choix du
modèle) et le token que le modèle préfère (top1_div).

Sorties :
  resultats/ppl.jsonl         {"modele", "categorie", "nb_tokens", "somme_logprob", ...}
  resultats/vrai_faux.jsonl   {"modele", "paire", "logprob_vrai", "logprob_faux", ...}
  resultats/ppl_3tokens.json  probabilités de 3 tokens d'une phrase, pour refaire le calcul à la main

    python scripts/perplexite.py                         # SmolLM2-135M
    python scripts/perplexite.py --modele Qwen/Qwen3-0.6B
    python scripts/perplexite.py --paires-seulement     # ne refait que resultats/vrai_faux.jsonl
    python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl

Le modèle est lu dans modeles_locaux/<nom>/ s'il existe (comme pour les tokenizers), sinon sur le Hub.
Les lignes d'un autre modèle déjà présentes dans les fichiers de sortie sont conservées.
"""
import argparse
import ast
import io
import json
import math
import os
import sys
import time
import tokenize

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RACINE, "src"))
from verifdoc.corpus import charger_corpus, ecrire_jsonl, lire_jsonl  # noqa: E402

MODELE_DEFAUT = "HuggingFaceTB/SmolLM2-135M"
MIN_TOKENS = 5000
PHRASE_3TOKENS = "Return the number of values in the sorted list."
FICHIERS_CODE = ("sortedlist.py", "sorteddict.py", "sortedset.py")


# ------------------------------------------------------------------- textes
def sans_docstrings_ni_commentaires(source):
    """Retire docstrings (ast) et commentaires (tokenize) d'un fichier Python."""
    arbre = ast.parse(source)
    a_retirer = set()
    for noeud in ast.walk(arbre):
        if isinstance(noeud, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and noeud.body:
            premier = noeud.body[0]
            if isinstance(premier, ast.Expr) and isinstance(premier.value, ast.Constant) \
                    and isinstance(premier.value.value, str):
                a_retirer.update(range(premier.lineno, premier.end_lineno + 1))
    lignes = source.splitlines()
    for tok in tokenize.generate_tokens(io.StringIO(source).readline):
        if tok.type == tokenize.COMMENT:
            l, c = tok.start
            lignes[l - 1] = lignes[l - 1][:c].rstrip()
    gardees = [l for i, l in enumerate(lignes, 1) if i not in a_retirer and l.strip()]
    return "\n".join(gardees) + "\n"


def textes():
    import sortedcontainers
    dossier = os.path.dirname(sortedcontainers.__file__)
    code = []
    for nom in FICHIERS_CODE:
        with open(os.path.join(dossier, nom), encoding="utf-8") as f:
            code.append(sans_docstrings_ni_commentaires(f.read()))
    with open(os.path.join(RACINE, "data", "texte_fr", "python-docs-fr.txt"), encoding="utf-8") as f:
        francais = f.read()
    return {
        "docstrings": "\n\n".join(s["doc"] for s in charger_corpus() if s.get("doc")),
        "code": "\n\n".join(code),
        "francais": francais,
    }, sortedcontainers.__version__


# ------------------------------------------------------------------- modèle
def charger(nom, appareil):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    local = os.path.join(RACINE, "modeles_locaux", nom.split("/")[-1])
    source = local if os.path.isfile(os.path.join(local, "config.json")) else nom
    tok = AutoTokenizer.from_pretrained(source)
    mod = AutoModelForCausalLM.from_pretrained(source).float().to(appareil).eval()   # float32 partout
    return tok, mod


def logprobs_suivants(mod, ids, appareil):
    """log p(ids[i] | ids[:i]) pour i = 1 .. len(ids)-1 (tenseur 1D)."""
    import torch
    with torch.no_grad():
        x = torch.tensor([ids], device=appareil)
        lp = torch.log_softmax(mod(x).logits[0, :-1].float(), dim=-1)
        return lp.gather(1, x[0, 1:].unsqueeze(1)).squeeze(1).cpu()


def perplexite(tok, mod, texte, fenetre, pas, appareil):
    """Fenêtres glissantes : somme des log-probabilités de chaque token compté une fois."""
    ids = tok(texte, add_special_tokens=False)["input_ids"]
    somme, nb = 0.0, 0
    deja = 1          # indice du premier token pas encore compté (le token 0 n'a pas de contexte)
    for debut in range(0, len(ids), pas):
        fin = min(debut + fenetre, len(ids))
        lp = logprobs_suivants(mod, ids[debut:fin], appareil)   # lp[j] = log p(ids[debut+1+j] | ...)
        nouveaux = lp[deja - (debut + 1):]
        somme += float(nouveaux.sum())
        nb += len(nouveaux)
        deja = fin
        if fin == len(ids):
            break
    assert nb == len(ids) - 1, (nb, len(ids))
    return len(ids), nb, somme


def logprobs_suite(tok, mod, contexte, suite, appareil):
    """Ids des tokens de la suite et log p(token | contexte + tokens précédents de la suite)."""
    ctx = tok(contexte, add_special_tokens=False)["input_ids"]
    if tok.bos_token_id is not None and (not ctx or ctx[0] != tok.bos_token_id):
        ctx = [tok.bos_token_id] + ctx
    s = tok(suite, add_special_tokens=False)["input_ids"]
    lp = logprobs_suivants(mod, ctx + s, appareil)[len(ctx) - 1:]
    return s, [float(x) for x in lp]


def distribution_apres(tok, mod, contexte, prefixe, appareil):
    """log p(. | contexte + prefixe) sur tout le vocabulaire (tenseur 1D)."""
    import torch
    ctx = tok(contexte, add_special_tokens=False)["input_ids"]
    if tok.bos_token_id is not None and (not ctx or ctx[0] != tok.bos_token_id):
        ctx = [tok.bos_token_id] + ctx
    with torch.no_grad():
        x = torch.tensor([ctx + prefixe], device=appareil)
        return torch.log_softmax(mod(x).logits[0, -1].float(), dim=-1).cpu()


def rang(lp, token_id):
    """Rang du token dans tout le vocabulaire (1 = le choix le plus probable du modèle)."""
    return int((lp > lp[token_id]).sum()) + 1


def evaluer_paire(tok, mod, p, appareil, modele):
    iv, lv = logprobs_suite(tok, mod, p["contexte"], p["vrai"], appareil)
    if_, lf = logprobs_suite(tok, mod, p["contexte"], p["faux"], appareil)
    # premier token où les deux suites tokenisées divergent : même contexte + même préfixe commun
    k = 0
    while k < min(len(iv), len(if_)) and iv[k] == if_[k]:
        k += 1
    div_v = lv[k] if k < len(iv) else None
    div_f = lf[k] if k < len(if_) else None
    lp_div = distribution_apres(tok, mod, p["contexte"], iv[:k], appareil)   # même point de choix
    top1 = int(lp_div.argmax())
    return {"modele": modele, "paire": f"{p['vrai']}/{p['faux']}", "id": p.get("id"),
            "classe": p.get("classe"), "categorie": p.get("categorie"),
            "logprob_vrai": sum(lv), "logprob_faux": sum(lf),          # sommes (evaluer.py ppl)
            "tokens_vrai": len(iv), "tokens_faux": len(if_),
            "logprob_vrai_moy": sum(lv) / len(iv), "logprob_faux_moy": sum(lf) / len(if_),  # par token
            "prefixe_commun": tok.decode(iv[:k]), "rang_div": k,            # au premier token divergent
            "token_vrai_div": tok.decode([iv[k]]) if k < len(iv) else None,
            "token_faux_div": tok.decode([if_[k]]) if k < len(if_) else None,
            "logprob_vrai_div": div_v, "logprob_faux_div": div_f,
            "rang_vrai_div": rang(lp_div, iv[k]) if k < len(iv) else None,   # 1 = premier choix
            "rang_faux_div": rang(lp_div, if_[k]) if k < len(if_) else None,
            "top1_div": tok.decode([top1]), "logprob_top1_div": float(lp_div[top1])}


def trois_tokens(tok, mod, phrase, appareil):
    import torch
    ids = tok(phrase, add_special_tokens=False)["input_ids"]
    with torch.no_grad():
        lp = torch.log_softmax(mod(torch.tensor([ids], device=appareil)).logits[0].float(), dim=-1).cpu()
    detail = []
    for i in range(1, min(4, len(ids))):          # 3 tokens prédits : ids[1], ids[2], ids[3]
        l = float(lp[i - 1, ids[i]])
        top = torch.topk(lp[i - 1], 5)
        detail.append({
            "contexte": tok.decode(ids[:i]), "token": tok.decode([ids[i]]), "id": ids[i],
            "probabilite": math.exp(l), "logprob": l,
            "top5": [[tok.decode([int(j)]), math.exp(float(v))] for v, j in zip(top.values, top.indices)],
        })
    moy = sum(d["logprob"] for d in detail) / len(detail)
    return {"phrase": phrase, "tokens": [tok.decode([i]) for i in ids], "detail": detail,
            "nll_moyenne": -moy, "perplexite": math.exp(-moy),
            "calcul": "PPL = exp(-(log p1 + log p2 + log p3) / 3)"}


# --------------------------------------------------------------------- main
def fusionner(chemin, nouvelles, modele):
    anciennes = [l for l in lire_jsonl(chemin) if l.get("modele") != modele] if os.path.exists(chemin) else []
    ecrire_jsonl(chemin, anciennes + nouvelles)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--modele", default=MODELE_DEFAUT)
    ap.add_argument("--fenetre", type=int, default=1024, help="tokens par fenêtre")
    ap.add_argument("--pas", type=int, default=512, help="décalage entre deux fenêtres (< --fenetre)")
    ap.add_argument("--appareil", default="cpu", help="cpu (défaut, reproductible) ou mps / cuda")
    ap.add_argument("--paires", default=os.path.join(RACINE, "data", "paires_vrai_faux.jsonl"))
    ap.add_argument("--sortie", default=os.path.join(RACINE, "resultats"))
    ap.add_argument("--paires-seulement", action="store_true",
                    help="ne recalcule que vrai_faux.jsonl (pas la perplexité ni ppl_3tokens.json)")
    a = ap.parse_args()
    if not 0 < a.pas < a.fenetre:
        ap.error("il faut 0 < --pas < --fenetre (les fenêtres doivent se chevaucher)")

    import torch
    torch.manual_seed(0)
    t0 = time.time()
    tok, mod = charger(a.modele, a.appareil)
    court = a.modele.split("/")[-1]
    print(f"modèle {a.modele} chargé en {time.time() - t0:.1f} s")

    if not a.paires_seulement:
        cats, version = textes()
        lignes = []
        for cat, texte in cats.items():
            t1 = time.time()
            total, nb, somme = perplexite(tok, mod, texte, a.fenetre, a.pas, a.appareil)
            ok = "" if total >= MIN_TOKENS else f"  /!\\ moins de {MIN_TOKENS} tokens"
            print(f"  {cat:<11} {total:6d} tokens  NLL {-somme / nb:.3f}  PPL {math.exp(-somme / nb):8.2f}"
                  f"  ({time.time() - t1:.1f} s){ok}")
            lignes.append({"modele": court, "categorie": cat, "nb_tokens": nb, "somme_logprob": somme,
                           "tokens_texte": total, "fenetre": a.fenetre, "pas": a.pas,
                           "sortedcontainers": version if cat == "code" else None})
        fusionner(os.path.join(a.sortie, "ppl.jsonl"), lignes, court)

        detail = trois_tokens(tok, mod, PHRASE_3TOKENS, a.appareil)
        detail["modele"] = court
        with open(os.path.join(a.sortie, "ppl_3tokens.json"), "w", encoding="utf-8") as f:
            json.dump(detail, f, ensure_ascii=False, indent=2)
        print(f"  3 tokens : PPL {detail['perplexite']:.2f} -> resultats/ppl_3tokens.json")

    if not os.path.exists(a.paires):
        print(f"\n[vrai ou inventé] {os.path.relpath(a.paires, RACINE)} absent : écrivez au moins 20 paires\n"
              '  {"id": "VF01", "contexte": "...", "vrai": "...", "faux": "..."}  puis relancez.')
    else:
        paires = lire_jsonl(a.paires)
        vf = [evaluer_paire(tok, mod, p, a.appareil, court) for p in paires]
        fusionner(os.path.join(a.sortie, "vrai_faux.jsonl"), vf, court)
        gagne = sum(r["logprob_vrai"] > r["logprob_faux"] for r in vf)
        gagne_moy = sum(r["logprob_vrai_moy"] > r["logprob_faux_moy"] for r in vf)
        gagne_div = sum(r["logprob_vrai_div"] is not None and r["logprob_faux_div"] is not None
                        and r["logprob_vrai_div"] > r["logprob_faux_div"] for r in vf)
        print(f"\n[vrai ou inventé] {len(vf)} paires, vrai préféré {gagne}/{len(vf)} (somme)"
              f", {gagne_moy}/{len(vf)} (moyenne par token)"
              f", {gagne_div}/{len(vf)} (premier token divergent)"
              + ("" if len(vf) >= 20 else "  /!\\ le sujet demande au moins 20 paires"))
    print(f"\nTerminé en {time.time() - t0:.1f} s. Tableau : python evaluer.py ppl resultats/ppl.jsonl"
          + (" resultats/vrai_faux.jsonl" if os.path.exists(a.paires) else ""))


if __name__ == "__main__":
    main()
