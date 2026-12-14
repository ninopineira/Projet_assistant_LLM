# VérifDoc : assistant de documentation pour `sortedcontainers`

> Binôme : Nino PINEIRA, Thomas LEBOEUF · Groupe n° 9 · Cours « Grands modèles de langage », 2026

Assistant local qui répond en français sur `sortedcontainers` 2.4.0 à partir de sa documentation, cite ses
sources, refuse d'inventer des fonctions et vérifie son code en l'exécutant dans un bac à sable.
Résultat principal : avec la recherche hybride (BM25 + e5-small, RRF), qwen3:1.7b passe de 1 à 10 réponses exactes
sur 20 (jugées à la main), avec 94 % de citations valides et 3 s de latence médiane sur CPU ; pour écrire du code,
aucune configuration ne dépasse 0,33 de pass@1, et l'agent à outils (0,20) ne fait pas mieux que le LLM seul (0,25).
Détails : `rapport/rapport.pdf`.

## Matériel utilisé
- PC portable de A : Intel Core i5-1155G7 (4 cœurs / 8 threads), 16 Go RAM, Windows 11, sans GPU dédié.
  Les autres mesures, dont la recherche et le décodage (`llm_seul`).
- MacBook Air de B : Apple M2, 8 Go RAM, macOS : génération citée, RAG en un coup, agent, attaques (bac à sable et via l'agent), perplexité
  et quantification.
- Colab (GPU T4) : entraînement et évaluation de la LoRA.

Les latences ne sont donc comparables qu'entre configurations lancées sur la même machine (voir le §7 du rapport, n° 11).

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
| `data/corpus/sortedcontainers.jsonl` (extraction du kit) | 75 | 4 339 | 8 133 | 9 656 |
| `data/corpus/sortedcontainers_instance.jsonl` (méthodes d'instance ajoutées) | 20 | 2 654 | 4 316 | 4 970 |
| **Total** | **95** | **6 993** | **12 449** | **14 626** |

Les 20 symboles ajoutés sont les méthodes que `SortedDict.__init__` et `SortedSet.__init__` attachent à
l'instance (`irange`, `islice`, `bisect_left`, `bisect_right`, `bisect`, `index`, et `irange_key`,
`bisect_key_left`, `bisect_key_right`, `bisect_key` quand une fonction clé est donnée) : elles n'existent pas sur
la classe, donc `outils/extraire_doc.py` ne les voyait pas. Recompter : `python scripts/taille_corpus.py data/corpus/*.jsonl`.

## Reproduction
| Commande | Durée sur notre machine | Ce qu'elle produit |
|---|---|---|
| `python scripts/reproduire.py --rapide` | < 5 min | tableaux et figures du rapport à partir de `resultats/` |
| `python scripts/reproduire.py --complet` | ≈ 2 h (somme des latences enregistrées dans `resultats/`) | relance les expériences et réécrit `resultats/` (sauf la LoRA, sur GPU : `scripts/lora.py`) |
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
Ollama doit tourner avec `qwen3:1.7b`. Sur une machine où Python refuse le certificat de huggingface.co, ajouter
`HF_HUB_OFFLINE=1` (l'encodeur e5 doit alors être déjà dans le cache) ; pour `pip`, `--use-feature=truststore`.

**Une question, sans et avec RAG** (dans un fichier à part, pour ne pas toucher `resultats/`) :
```bash
PYTHONPATH=src python scripts/generation.py --questions QB01 --sortie essai_generation.jsonl
```
> *Quelle exception est levée par popitem() sur un SortedDict vide ?*
> sans RAG : « N'EXISTE PAS : La méthode `popitem()` ne lève pas d'exception sur un `SortedDict` vide. » (faux)
> avec RAG : « Par popitem() sur un SortedDict vide, une :exc:`KeyError` est levée [sortedcontainers.SortedDict.popitem#0]. » (juste, citée)

**Une tâche de code, avec l'agent** (code jugé par les tests cachés ; la trajectoire est écrite dans
`resultats/trajectoires/agent_t0/`, à ne pas committer) :
```bash
PYTHONPATH=src python scripts/taches_configs.py --configs agent --taches TB01 --essais 1 --temperature 0 --sortie essai_taches.jsonl
```

**Rejouer et vérifier les résultats déclarés** : `python evaluer.py taches data/taches.jsonl resultats/taches.jsonl --rejouer --k 5`
(0 désaccord sur 675 essais).

## Limites connues
Voir les sections 6, 7 et 8 du rapport.
- Les questions reformulées sans nom d'API ne sont pas retrouvées (rappel@5 nul sur les 6 questions `reformulation`).
- L'agent n'appelle jamais `rechercher`, `signature` ni `lister_membres` ; il n'exécute son code que sur relance.
- Les défenses dans le prompt n'arrêtent pas les attaques qui passent par le modèle (ASR 0,43 avec défenses).
- Sous Windows, la limite mémoire du bac à sable est une surveillance par sondage (`psutil`), sans isolation réseau
  au niveau du système : seule l'analyse `ast` bloque `socket` ou `urllib`.
- `evaluer.py` compte comme inventées les méthodes d'instance de `SortedDict` et `SortedSet` (`bisect`, `irange`...).
- 19 questions sur 43 (44 %) sont d'origine IA relue, au-dessus du plafond de 25 %.
- La quantification a été mesurée sur le Mac de B, le reste sur le PC décrit plus haut.

## Licences
Code : MIT (fichier LICENSE). Documentation indexée : Apache-2.0, licence de `sortedcontainers` (voir data/SOURCES.md).
Modèles : voir verifdoc.json.
