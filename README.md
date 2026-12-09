# VérifDoc : assistant de documentation pour `sortedcontainers`

> Binôme : Nino PINEIRA, Thomas LEBOEUF · Groupe n° 9 · Cours « Grands modèles de langage », 2026

Assistant local qui répond en français sur `sortedcontainers` 2.4.0 à partir de sa documentation, cite ses
sources, refuse d'inventer des fonctions et vérifie son code en l'exécutant dans un bac à sable.
Résultat principal : *à compléter une fois les mesures faites.*

## Matériel utilisé
PC portable, Intel Core i5-1155G7 (4 cœurs / 8 threads), 16 Go RAM, Windows 11, sans GPU dédié.
Tous les chiffres d'inférence du rapport ont été obtenus sur cette machine ; l'entraînement LoRA est fait sur Colab.

## Installation
```bash
py -m venv .venv
.venv\Scripts\activate      # Windows  (Linux/macOS : source .venv/bin/activate)
pip install -r requirements.txt
ollama pull qwen3:1.7b                               # modèles utilisés : voir verifdoc.json
python outils/extraire_doc.py sortedcontainers data/corpus/sortedcontainers.jsonl
python scripts/completer_corpus.py data/corpus/sortedcontainers_instance.jsonl
```
Tokenizers (lot 2) : sur notre machine, Python n'arrive pas à vérifier le certificat TLS de huggingface.co
(curl, si) ; les fichiers sont donc téléchargés avec curl dans `modeles_locaux/` (ignoré par git), que
`src/verifdoc/tokenisation.py` lit en priorité :
```bash
for m in Qwen/Qwen3-0.6B HuggingFaceTB/SmolLM2-135M; do d=modeles_locaux/$(basename $m); mkdir -p $d
  for f in tokenizer.json tokenizer_config.json config.json vocab.json merges.txt; do
    curl -sSL -o $d/$f https://huggingface.co/$m/resolve/main/$f; done; done
```

## Corpus
| Fichier | Symboles | Mots (docstrings) | Tokens Qwen3 | Tokens SmolLM2 |
|---|---|---|---|---|
| `data/corpus/sortedcontainers.jsonl` (extraction du kit) | 75 | 4 339 | à mesurer | à mesurer |
| `data/corpus/sortedcontainers_instance.jsonl` (méthodes d'instance ajoutées) | 20 | 2 654 | à mesurer | à mesurer |
| **Total** | **95** | **6 993** | à mesurer | à mesurer |

Les 20 symboles ajoutés sont les méthodes que `SortedDict.__init__` et `SortedSet.__init__` attachent à
l'instance (`irange`, `islice`, `bisect_left`, `bisect_right`, `bisect`, `index`, et `irange_key`,
`bisect_key_left`, `bisect_key_right`, `bisect_key` quand une fonction clé est donnée) : elles n'existent pas sur
la classe, donc `outils/extraire_doc.py` ne les voyait pas. Recompter : `python scripts/taille_corpus.py data/corpus/*.jsonl`.

## Reproduction
| Commande | Durée sur notre machine | Ce qu'elle produit |
|---|---|---|
| `python scripts/reproduire.py --rapide` | < 5 min | tableaux et figures du rapport à partir de `resultats/` |
| `python scripts/reproduire.py --complet` | à mesurer | relance toutes les expériences et réécrit `resultats/` |
| `PYTHONPATH=src python -m verifdoc.tokenisation` | < 1 min | `resultats/tokenisation.json` (lot 2) |
| `PYTHONPATH=src python -m verifdoc.rag` | ≈ 1 min | `resultats/recherche.jsonl` : 2 découpages × BM25 / dense / RRF (lot 4) |
| `python scripts/decodage.py` | ≈ 3 s par essai | `resultats/taches.jsonl`, configs `llm_seul_t<T>` (lot 3) |
| `PYTHONPATH=src python -m verifdoc.bac_a_sable` | secondes | rejoue les solutions de référence dans le bac à sable (lot 5) |
| `python scripts/verifier_questions.py` | secondes | preuves présentes dans le corpus, symboles existants, quotas |
| `python evaluer.py ...` | secondes | chaque tableau du rapport |
| `python verifier_depot.py .` | secondes | vérification du dépôt avant chaque jalon |

## Organisation du dépôt
```
data/            corpus, questions, tâches, attaques, données LoRA (+ SOURCES.md)
src/verifdoc/    tokenisation, RAG, agent, bac à sable, défenses
scripts/         reproduire.py, completer_corpus.py, taille_corpus.py
resultats/       JSONL bruts, figures/, tableaux/
plan/            livrable 1 (plan du projet)
rapport/         rapport final
outils/, evaluer.py, verifier_depot.py   fournis par le kit, non modifiés
donnees/, exemples/, modeles/            kit d'origine (documentation extraite, exemples, modèles de fichiers)
```

## Utilisation
*À compléter : exemple de question, de tâche, et sortie obtenue.*

## Limites connues
*À compléter, avec renvoi au rapport.*

## Licences
Code : MIT (fichier LICENSE). Documentation indexée : Apache-2.0, licence de `sortedcontainers` (voir data/SOURCES.md).
Modèles : voir verifdoc.json.
