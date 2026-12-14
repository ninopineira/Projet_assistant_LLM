# Fiche de contribution

Chaque membre remplit SA partie, seul, et la signe (nom + date). Elle doit être cohérente avec l'historique git.

## Membre A : Nino PINEIRA
- Lots dont j'étais responsable : lot 0 (dépôt, manifeste, plan du livrable 1) ; lot 2 (tokenisation) ; lot 3
  (décodage par température, données et entraînement LoRA) ; lot 4 (découpages, BM25 / dense / RRF, expérience sur
  la taille des fenêtres) ; lot 5 (bac à sable) ; lot 7 (premier jet du rapport, `reproduire.py`). Partagés avec B :
  lot 1 (questions et tâches) et lot 7 (rapport).
- Fichiers et fonctions que j'ai écrits (chemins), avec l'aide de Claude Code, déclarée ligne par ligne dans
  `declaration-ia.md` : `src/verifdoc/corpus.py`, `src/verifdoc/tokenisation.py`, `src/verifdoc/rag.py`
  (`decouper`, `RechercheBM25`, `RechercheDense`, `RechercheHybride`), `src/verifdoc/bac_a_sable.py` (`executer`,
  analyse `ast`, surveillance mémoire), `scripts/decodage.py`, `scripts/verifier_questions.py`,
  `scripts/generer_lora.py`, `scripts/lora.py`, `scripts/generation_json.py`, `scripts/parametre_fenetre.py`,
  modifications de `scripts/reproduire.py` et de `scripts/taille_corpus.py` ; `plan/livrable-1-plan.tex` ;
  `rapport/rapport.tex` (sections 1 à 6 et 9, mise en page) ; `README.md`, `verifdoc.json`.
- Questions et tâches que j'ai rédigées (identifiants) / que j'ai vérifiées : rédigées : QA01 à QA23 (dont 14
  proposées par Claude Code et relues, `ia_relue` : QA01-QA06, QA08, QA09, QA13, QA16-QA20) ; tâches TA01 à TA08,
  avec leurs tests, leurs solutions de référence (`data/solutions/TA*.py`) et 26 mutants (`data/mutants/TA*`).
  Vérifiées : les 20 questions de B (QB01 à QB20, champ `verifie_par`).
- Une décision du journal que j'ai portée, et pourquoi : Le choix des modèles car j'ai déjà travaillé sur des projets utilisants des modèles locaux donc je savais déjà ou chercher et comment les manipuler.
- Une chose que je referais autrement : Le journal n'a pas été tenu au fil de l'eau, et 12 entrées ont été reconstituées le 14/12.
- Part estimée du travail total : 50 %

## Membre B : Thomas LEBOEUF
- Lots dont j'étais responsable :
- Fichiers et fonctions que j'ai écrits (chemins) :
- Questions et tâches que j'ai rédigées (identifiants) / que j'ai vérifiées :
- Une décision du journal que j'ai portée, et pourquoi :
- Une chose que je referais autrement :
- Part estimée du travail total : .. %

Signé : A 14/12/2026, B (date). Les deux membres approuvent la répartition ci-dessus.
