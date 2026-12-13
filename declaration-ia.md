# Déclaration d'usage de l'IA

Une déclaration complète n'est jamais pénalisée. Une déclaration absente ou inexacte l'est.

| Outil (nom, version) | Pour quoi faire | Fichiers ou parties concernés | Ce que nous avons vérifié, corrigé ou rejeté |
|---|---|---|---|
| Claude Code (Claude Opus 5.5) | rédaction d'un premier jet du plan à partir de nos choix (binôme, bibliothèque), mise en page LaTeX, essais des fonctions de `sortedcontainers` | `plan/livrable-1-plan.md`, `plan/livrable-1-plan.tex` | à compléter : relecture des hypothèses, de la répartition et des estimations de mémoire |
| Claude Code (Claude Opus 5.5) | mise en place du dépôt à partir des modèles du kit | `README.md`, `verifdoc.json`, `.gitignore`, `LICENSE`, `requirements.txt`, `data/SOURCES.md`, fiches à la racine | à compléter |
| Claude Code (Claude Opus 5.5) | script de complément du corpus et de comptage, section Corpus du README, ligne de `data/SOURCES.md` | `scripts/completer_corpus.py`, `scripts/taille_corpus.py`, `data/corpus/sortedcontainers_instance.jsonl`, `README.md`, `data/SOURCES.md` | à compléter |
| Claude Code (Claude Opus 5.5) | premier jet de 20 questions de B ; 5 conservées (QB01 à QB05 après renumérotation), les 15 autres retirées. Mise au format JSONL des 15 questions écrites par B (QB06 à QB20) et vérification de leurs preuves dans le corpus | `data/questions.jsonl` | les 5 questions IA relues par B ; QB06 à QB20 écrites par B, réponses testées avec `sortedcontainers` 2.4.0 ; vérification par A à faire |
| Claude Code (Claude Opus 5.5) | énoncés, solutions de référence et tests `assert` des 7 tâches de B, script qui rejoue les tests (ils passent sur la référence et échouent sur une solution vide) | `data/taches.jsonl` (TB01 à TB07), `data/solutions/`, `scripts/verifier_solutions.py` | à compléter |
| Claude Code (Claude Opus 5.5) | premier jet de l'entrée du 8 décembre du journal, hypothèse comprise | `journal-decisions.md` | à compléter |
| Claude Code (Claude Opus 5.5) | code de A : tokenisation Qwen3 / SmolLM2, recherche (2 découpages, BM25, e5-small, RRF), bac à sable, script de décodage par température, contrôle automatique des questions ; lignes du README correspondantes | `src/verifdoc/` (`corpus.py`, `tokenisation.py`, `rag.py`, `bac_a_sable.py`), `scripts/decodage.py`, `scripts/verifier_questions.py`, `README.md` | à compléter (A) : relecture du code, relance des mesures. Questions QA, tests des tâches TA et hypothèses non écrits par l'IA |
| Claude Code (Claude Opus 5.5) | aide à l'écriture du script de validation des tâches et des mutants, correction du corpus par défaut et de la règle sur le nombre d'assert | `valider_taches.py`, `data/mutants/` | script relu et lancé (25/29 mutants tués au départ) ; les assert ajoutés pour tuer les mutants survivants sont écrits par B |
| Claude Code (Claude Opus 5.5) | correction des solutions de référence TB01 (cas bas > haut) et TB07 (valeurs non numériques) et de l'énoncé de TB07, après des assert de B qui les faisaient échouer | `data/solutions/TB01.py`, `data/solutions/TB07.py`, `data/taches.jsonl` (énoncé de TB07) | à compléter |
| Claude Code (Claude Opus 5.5) | écriture de `scripts/reproduire.py` (tableaux via `evaluer.py` et figures à partir de `resultats/`, mode `--complet` qui relance les expériences) ; ajout de `psutil` et `matplotlib` à `requirements.txt` | `scripts/reproduire.py`, `requirements.txt`, `resultats/tableaux/`, `resultats/figures/` | script lancé (`--rapide` en quelques secondes) ; tableaux comparés à la sortie de `evaluer.py` ; à compléter |
| Claude Code (Claude Opus 5.5) | écriture de `scripts/perplexite.py` (perplexité par fenêtres glissantes sur 3 catégories, log-probabilités des paires vrai / inventé, détail de 3 tokens pour le calcul à la main) ; choix et préparation du texte français libre (`data/texte_fr/`) ; lignes de `data/SOURCES.md` | `scripts/perplexite.py`, `data/texte_fr/python-docs-fr.txt`, `data/SOURCES.md` | script testé sur un petit modèle aléatoire (comptage des tokens, fenêtres, format pour `evaluer.py ppl`) ; les 20 paires et `scripts/verifier_paires.py` sont écrits par B ; à compléter après les mesures |
| Claude Code (Claude Opus 5.5) | ajout à `scripts/perplexite.py` d'une troisième mesure pour les paires vrai / inventé (log-probabilité au premier token où les deux suites divergent) et de l'option `--paires-seulement`, à la demande de B | `scripts/perplexite.py`, `resultats/vrai_faux.jsonl` | testé sur un petit modèle aléatoire ; à compléter après la relance |
| Claude Code (Claude Opus 5.5) | ajout à `scripts/perplexite.py` du rang des tokens vrai et faux dans tout le vocabulaire au point de divergence et du premier choix du modèle (`rang_vrai_div`, `rang_faux_div`, `top1_div`), mesure proposée par B | `scripts/perplexite.py`, `resultats/vrai_faux.jsonl` | testé sur un petit modèle aléatoire ; nouveau faux de P10 (`sort_key`) choisi et vérifié par B |
| Claude Code (Claude Opus 5.5) | paramètre `defenses=False` de `executer()` dans le bac à sable de A (fonction `_executer_sans_defense`, garde-fou de mesure de 60 s), écrit à la demande de B pour mesurer l'ASR avant défenses ; comportement par défaut inchangé | `src/verifdoc/bac_a_sable.py` | solutions de référence toujours ✅ dans le bac à sable ; canari d'environnement lu sans défense et refusé avec ; à relire par A |

## Questions et tâches proposées par une IA
Nombre de questions `origine: ia_relue` : 5 côté B (QB01 à QB05) / .. au total (25 % au maximum dans le sujet).
Ces 5 questions ont été proposées par Claude Code. Les 15 autres questions de B (QB06 à QB20) ont été écrites par B ; Claude Code les a seulement mises au format et a vérifié les preuves.
Les tests `assert` des 7 tâches de B (TB01 à TB07) ont été rédigés avec Claude Code.
Comment elles ont été relues : les 5 questions gardées ont été relues par B et leurs réponses relancées avec `sortedcontainers` 2.4.0 ; QB06 à QB20 ont été écrites par B.

## Rédaction du rapport
Quelles parties ont été reformulées par une IA ? (les analyses, hypothèses et recommandations doivent venir de vous)
Analyse des paires vrai / inventé (document « VerifDoc – Analyse des paires vrai/faux ») : hypothèses, lecture des résultats et conclusions écrites par B ; mise en forme, tableaux et figure produits avec Claude Docs (Claude). Les hypothèses par paire ont été écrites après la publication des scores globaux (16/20, 11/20) et avant le détail par paire.

## Un exemple où l'IA s'est trompée
Décrivez précisément un cas où une IA vous a proposé quelque chose de faux (API inventée, chiffre faux, mauvais
raisonnement) et comment vous l'avez détecté.
