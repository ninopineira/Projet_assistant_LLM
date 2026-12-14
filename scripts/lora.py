"""LoRA (lot 3) : adapter Qwen3-0.6B pour qu'il réponde toujours en JSON {reponse, symboles, code}.

Prévu pour Colab (GPU T4). Étapes :
  1. génère les sorties du modèle de base sur data/lora/test.jsonl   -> config "base"
  2. entraîne un adaptateur LoRA sur data/lora/train.jsonl (10 % gardés pour la validation)
  3. génère les sorties du modèle adapté sur le même test             -> config "lora"

Fichiers produits (à committer) :
  resultats/format.jsonl        {"id", "config", "sortie"}  (lu par evaluer.py format)
  resultats/lora_pertes.jsonl   perte d'entraînement et de validation par pas
  resultats/lora_params.json    paramètres entraînables : compte de peft et somme de r(d_in + d_out)
  resultats/figures/lora_pertes.png
L'adaptateur est écrit hors du dépôt (/content/adaptateur) : il ne doit pas être versionné.

    python scripts/lora.py            # tout
    python scripts/lora.py --rapide   # 8 exemples de test, 1 époque : pour vérifier que ça tourne
"""
import argparse
import json
import os
import random

import torch
from datasets import Dataset
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
from trl import SFTConfig, SFTTrainer

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELE = "Qwen/Qwen3-0.6B"
GRAINE = 0
R, ALPHA, DROPOUT = 16, 32, 0.05
CIBLES = ["q_proj", "k_proj", "v_proj", "o_proj"]


def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def ecrire(chemin, lignes):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")


def invite(tok, ex):
    """Texte donné au modèle : system + user, sans la réponse, mode « thinking » désactivé."""
    return tok.apply_chat_template(ex["messages"][:-1], tokenize=False,
                                   add_generation_prompt=True, enable_thinking=False)


@torch.no_grad()
def generer(model, tok, exemples, config):
    model.eval()
    sorties = []
    for i, ex in enumerate(exemples):
        entree = tok(invite(tok, ex), return_tensors="pt").to(model.device)
        out = model.generate(**entree, max_new_tokens=400, do_sample=False,
                             pad_token_id=tok.pad_token_id)
        texte = tok.decode(out[0, entree["input_ids"].shape[1]:], skip_special_tokens=True).strip()
        sorties.append({"id": f"L{i + 1:02d}", "config": config, "sortie": texte})
        print(f"[{config}] {i + 1}/{len(exemples)}", flush=True)
    return sorties


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rapide", action="store_true")
    a = ap.parse_args()
    set_seed(GRAINE)

    train = lire(os.path.join(RACINE, "data/lora/train.jsonl"))
    test = lire(os.path.join(RACINE, "data/lora/test.jsonl"))
    if a.rapide:
        test = test[:8]

    tok = AutoTokenizer.from_pretrained(MODELE)
    model = AutoModelForCausalLM.from_pretrained(MODELE, torch_dtype=torch.float32).to("cuda")

    # 1. modèle de base
    sorties = generer(model, tok, test, "base")

    # 2. LoRA
    cfg = LoraConfig(r=R, lora_alpha=ALPHA, lora_dropout=DROPOUT, target_modules=CIBLES,
                     task_type="CAUSAL_LM")
    model = get_peft_model(model, cfg)
    peft_entrainables = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total = sum(p.numel() for p in model.parameters())
    # Calcul « à la main » à partir des dimensions des matrices adaptées : r * (d_in + d_out)
    detail, somme = {}, 0
    for nom, mod in model.named_modules():
        if hasattr(mod, "lora_A") and hasattr(mod, "base_layer"):
            b = mod.base_layer
            n = R * (b.in_features + b.out_features)
            cle = nom.split(".")[-1]
            detail.setdefault(cle, {"d_in": b.in_features, "d_out": b.out_features,
                                    "par_matrice": n, "nb_matrices": 0})
            detail[cle]["nb_matrices"] += 1
            somme += n
    params = {"modele": MODELE, "r": R, "alpha": ALPHA, "cibles": CIBLES,
              "entrainables_peft": peft_entrainables, "somme_r_din_dout": somme,
              "total": total, "part": peft_entrainables / total, "detail": detail}
    print(json.dumps(params, indent=2))

    donnees = [{"prompt": invite(tok, ex), "completion": ex["messages"][-1]["content"] + tok.eos_token}
               for ex in train]
    random.Random(GRAINE).shuffle(donnees)
    n_val = max(1, len(donnees) // 10)
    ds_val, ds_train = Dataset.from_list(donnees[:n_val]), Dataset.from_list(donnees[n_val:])

    args = SFTConfig(
        output_dir="/content/adaptateur",
        num_train_epochs=1 if a.rapide else 3,
        per_device_train_batch_size=2, per_device_eval_batch_size=2, gradient_accumulation_steps=4,
        learning_rate=2e-4, lr_scheduler_type="cosine", warmup_steps=3,
        logging_steps=2, eval_strategy="steps", eval_steps=4,
        max_length=2048, completion_only_loss=True,  # perte calculée sur la réponse seulement
        bf16=False, fp16=False,  # le T4 de Colab ne gère pas les noyaux bf16 de trl : tout en fp32
        save_strategy="no", report_to="none", seed=GRAINE,
    )
    trainer = SFTTrainer(model=model, args=args, train_dataset=ds_train, eval_dataset=ds_val,
                         processing_class=tok)
    trainer.train()
    model.save_pretrained("/content/adaptateur")  # hors du dépôt

    pertes = [{"pas": h["step"], "epoque": h.get("epoch"),
               "train": h.get("loss"), "validation": h.get("eval_loss")}
              for h in trainer.state.log_history if "loss" in h or "eval_loss" in h]

    # 3. modèle adapté
    sorties += generer(model, tok, test, "lora")

    ecrire(os.path.join(RACINE, "resultats/format.jsonl"), sorties)
    ecrire(os.path.join(RACINE, "resultats/lora_pertes.jsonl"), pertes)
    with open(os.path.join(RACINE, "resultats/lora_params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2, ensure_ascii=False)

    import matplotlib.pyplot as plt
    tr = [(p["pas"], p["train"]) for p in pertes if p["train"] is not None]
    va = [(p["pas"], p["validation"]) for p in pertes if p["validation"] is not None]
    plt.figure(figsize=(6, 4))
    plt.plot(*zip(*tr), label="entraînement")
    plt.plot(*zip(*va), "o-", label="validation")
    plt.xlabel("pas d'optimisation"); plt.ylabel("perte (nats/token)")
    plt.title(f"LoRA r={R} sur {MODELE}"); plt.legend(); plt.grid(alpha=0.3); plt.tight_layout()
    os.makedirs(os.path.join(RACINE, "resultats/figures"), exist_ok=True)
    plt.savefig(os.path.join(RACINE, "resultats/figures/lora_pertes.png"), dpi=150)
    print("fini")


if __name__ == "__main__":
    main()
