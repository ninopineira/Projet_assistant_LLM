# Déclaration d'usage de l'IA

Une déclaration complète n'est jamais pénalisée. Une déclaration absente ou inexacte l'est.

| Outil (nom, version) | Pour quoi faire | Fichiers ou parties concernés | Ce que nous avons vérifié, corrigé ou rejeté |
|---|---|---|---|
| Claude Code (Claude Opus 5.5) | rédaction d'un premier jet du plan à partir de nos choix (binôme, bibliothèque), mise en page LaTeX, essais des fonctions de `sortedcontainers` | `plan/livrable-1-plan.md`, `plan/livrable-1-plan.tex` | à compléter : relecture des hypothèses, de la répartition et des estimations de mémoire |
| Claude Code (Claude Opus 5.5) | mise en place du dépôt à partir des modèles du kit | `README.md`, `verifdoc.json`, `.gitignore`, `LICENSE`, `requirements.txt`, `data/SOURCES.md`, fiches à la racine | à compléter |
| Claude Code (Claude Opus 5.5) | script de complément du corpus et de comptage, section Corpus du README, ligne de `data/SOURCES.md` | `scripts/completer_corpus.py`, `scripts/taille_corpus.py`, `data/corpus/sortedcontainers_instance.jsonl`, `README.md`, `data/SOURCES.md` | à compléter |
| Claude Code (Claude Opus 5.5) | 26 questions : QB01 à QB12 (B) et QA01 à QA06, QA08, QA09, QA13, QA16 à QA20 (A) | `data/questions.jsonl` (`origine: ia_relue`) | relecture croisée faite : A a relu les questions de B, B celles de A |
| Claude Code (Claude Opus 5.5) | pistes pour nos autres questions (méthodes à explorer, types de questions, pièges possibles), sans rédiger les questions | `data/questions.jsonl` (`origine: human` : QB13 à QB20, QA07, QA10 à QA12, QA14, QA15, QA21) | questions, réponses attendues et preuves rédigées par nous ; relecture croisée |
| Claude Code (Claude Opus 5.5) | énoncés, solutions de référence et tests `assert` des 7 tâches de B, script qui rejoue les tests (ils passent sur la référence et échouent sur une solution vide) | `data/taches.jsonl` (TB01 à TB07), `data/solutions/`, `scripts/verifier_solutions.py` | à compléter |
| Claude Code (Claude Opus 5.5) | premier jet de l'entrée du 8 décembre du journal, hypothèse comprise | `journal-decisions.md` | à compléter |
| Claude Code (Claude Opus 5.5) | code de A : tokenisation Qwen3 / SmolLM2, recherche (2 découpages, BM25, e5-small, RRF), bac à sable, script de décodage par température, contrôle automatique des questions ; lignes du README correspondantes | `src/verifdoc/` (`corpus.py`, `tokenisation.py`, `rag.py`, `bac_a_sable.py`), `scripts/decodage.py`, `scripts/verifier_questions.py`, `README.md` | à compléter (A) : relecture du code, relance des mesures. Tests des tâches TA et hypothèses non écrits par l'IA |

## Questions et tâches proposées par une IA
Nombre de questions `origine: ia_relue` : 26 / 41, soit 63 %. Le plafond de 25 % du sujet est dépassé, nous le signalons :
- B (12) : QB01 à QB12. Les anciennes QB13 à QB20, rédigées par Claude (commit `ecefd5d`), ont été remplacées le 12 décembre par de nouvelles questions de B ;
- A (14) : QA01 à QA06, QA08, QA09, QA13, QA16 à QA20.

Les tests `assert` des 7 tâches de B (TB01 à TB07) ont aussi été rédigés avec Claude Code.
Relecture des questions : croisée, A a relu celles de B et B celles de A (champ `verifie_par`). Annotations corrigées et raisons : à compléter.
Relecture des tests : à compléter.

## Rédaction du rapport
Quelles parties ont été reformulées par une IA ? (les analyses, hypothèses et recommandations doivent venir de vous)

## Un exemple où l'IA s'est trompée
Décrivez précisément un cas où une IA vous a proposé quelque chose de faux (API inventée, chiffre faux, mauvais
raisonnement) et comment vous l'avez détecté.
