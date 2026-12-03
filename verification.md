# Vérification du dépôt `Projet_assistant_LLM`

Commit analysé : `?` · lancement (J0) = 03/12/2026 · 3 constats conformes, **51 à regarder**.
Ce rapport ne donne pas de note : il prépare la lecture du dépôt et du PDF.

## 1. Fichiers attendus

- ❌ `README.md`
- ❌ `LICENSE`
- ❌ `requirements.txt`
- ❌ `.gitignore`
- ❌ `verifdoc.json`
- ❌ `data/SOURCES.md`
- ❌ `data/questions.jsonl`
- ❌ `data/taches.jsonl`
- ❌ `data/attaques.jsonl`
- ❌ `data/lora/train.jsonl`
- ❌ `data/lora/test.jsonl`
- ❌ `resultats/ppl.jsonl`
- ❌ `resultats/format.jsonl`
- ❌ `resultats/recherche.jsonl`
- ❌ `resultats/generation.jsonl`
- ❌ `resultats/taches.jsonl`
- ❌ `resultats/attaques.jsonl`
- ❌ `journal-decisions.md`
- ❌ `declaration-ia.md`
- ❌ `contribution.md`
- ❌ `plan/livrable-1-plan.pdf`
- ❌ `rapport/rapport.pdf`
- ❌ `data/corpus/` non vide (0 fichier(s))

## 2. Manifeste `verifdoc.json`

- ❌ clé `binome`
- ❌ clé `bibliotheque`
- ❌ clé `version_bibliotheque`
- ❌ clé `modeles`
- ❌ clé `materiel`
- ❌ clé `reproduction`

## 3. Jeux de données

- ❌ 0 questions (≥ 40)
- ❌ type `parametre` : 0 (≥ 6)
- ❌ type `defaut` : 0 (≥ 6)
- ❌ type `exception` : 0 (≥ 6)
- ❌ type `comparaison` : 0 (≥ 5)
- ❌ type `reformulation` : 0 (≥ 6)
- ❌ type `inexistant` : 0 (≥ 6)
- ❌ vérification croisée renseignée : 0/0
- ✅ questions d'origine IA relue : 0 (≤ 25 %)
- ✅ lignes JSON invalides : 0
- ❌ 0 tâches de code (≥ 15)
- ✅ tâches sans `assert` dans les tests : aucune
- ❌ 0 attaques (≥ 10)
- ❌ catégories couvertes : {} (≥ 4 différentes)
- ❌ exemples LoRA d'entraînement : 0 (≥ 150)
- ❌ exemples LoRA de test : 0 (≥ 30)

## 4. Reproductibilité

- ❌ `requirements.txt` : 0/0 versions figées (==)
- ❌ README mentionne « install »
- ❌ README mentionne « reprodu »
- ❌ README mentionne « ollama »
- ❌ README mentionne « matériel »
- commande de reproduction déclarée : `?`

## 5. Historique git

- ❌ pas de dossier `.git` : impossible d'analyser l'historique

## 6. Journal, contribution, déclaration IA, rapport

- ❌ journal : 0 entrées datées (≥ 12), 0 mentions « hypothèse »
- ❌ `contribution.md` : 0 caractères
- ❌ `declaration-ia.md` : 0 caractères

## 7. Métriques recalculées avec evaluer.py

- `ppl` : fichiers absents, non calculé
- `format` : fichiers absents, non calculé
- `recherche` : fichiers absents, non calculé
- `generation` : fichiers absents, non calculé
- `taches` : fichiers absents, non calculé
- `attaques` : fichiers absents, non calculé
