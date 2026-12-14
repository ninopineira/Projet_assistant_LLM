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
- Lots dont j'étais responsable : lot 4 (génération citée) et lot 5 (agent), ainsi que les attaques via l'agent (lot 6), la perplexité et les paires vrai/faux, et la quantification. Commits sur 3 jours : 08/12, 13/12 et 14/12 (détail dans `git log --use-mailmap`).
- Fichiers et fonctions que j'ai écrits (chemins) : scripts/generation.py, scripts/noter_generation.py, scripts/taches_configs.py ;
scripts/attaques_agent.py, scripts/attaques_bac_a_sable.py ;
scripts/quantif.py, scripts/perplexite.py, scripts/verifier_paires.py, scripts/verifier_solutions.py ;
src/verifdoc/agent.py, et le mode defenses=False de src/verifdoc/bac_a_sable.py ;
resultats/analyse_echecs.md, et les §7 et §8 de rapport/rapport.tex.
Écrits avec l'aide de Claude Code, à ma demande (détail ligne par ligne dans declaration-ia.md) : scripts/generation.py, scripts/noter_generation.py, scripts/taches_configs.py, scripts/attaques_agent.py, scripts/attaques_bac_a_sable.py (et le code des attaques AB05, AB06, AB07, AB09, AB10, AB13), scripts/quantif.py, scripts/perplexite.py, scripts/verifier_solutions.py, src/verifdoc/agent.py ; les énoncés, solutions et tests de TB01 à TB07 ; les questions QB01 à QB05 (ia_relue) ; la relecture de resultats/analyse_echecs.md et la mise en forme des §7 et §8. Je les ai lancés sur ma machine et relus, et j'ai jugé les réponses et interprété les résultats. QB06 à QB20, les descriptions des attaques, les 20 paires et scripts/verifier_paires.py sont de moi.
- Questions et tâches que j'ai rédigées (identifiants) / que j'ai vérifiées : rédigées : questions QB01 à QB20, tâches TB01 à TB07, attaques AB01 à AB13 (data/attaques.jsonl), paires P01 à P20 (data/paires_vrai_faux.jsonl) ;
vérifiées : tâches TA01 à TA08.
- Une décision du journal que j'ai portée, et pourquoi : rendre obligatoire la relance de test de l'agent. Sans elle, l'agent répondait en un seul appel, sans aucun outil, dans 74 essais sur 75 : il ne se distinguait plus du LLM seul, et on ne mesurait donc pas un agent. Avec la relance, il exécute son code (3,2 étapes en moyenne), même si le pass@1 baisse de 0,240 à 0,200 et que la latence médiane passe de 4,3 s à 21,2 s, ce que nous avons gardé comme résultat.
- Une chose que je referais autrement : faire tourner toutes les configurations sur la même machine, et enregistrer dès le départ la machine et l'empreinte des tests dans chaque ligne de résultat. Les séries réparties entre le PC et le Mac ont rendu les latences difficiles à comparer et expliquent probablement la variation à T = 0, et des tests renforcés après coup ont créé 20 désaccords sur TB01.
- Part estimée du travail total : 50 %

Signé : A 14/12/2026, B 14/12/2026. Les deux membres approuvent la répartition ci-dessus.
