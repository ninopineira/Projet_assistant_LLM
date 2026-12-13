<!-- python evaluer.py recherche data/questions.jsonl resultats/recherche.jsonl -->

## Recherche (questions avec preuve)

| config | n | rappel@1 | rappel@5 | rappel@10 | MRR |
|---|---|---|---|---|---|
| bm25_fenetre | 37 | 0.486 | 0.676 | 0.730 | 0.568 |
| bm25_symbole | 37 | 0.541 | 0.730 | 0.730 | 0.601 |
| dense_fenetre | 37 | 0.324 | 0.703 | 0.838 | 0.494 |
| dense_symbole | 37 | 0.568 | 0.784 | 0.838 | 0.650 |
| hybride_fenetre | 37 | 0.541 | 0.811 | 0.811 | 0.649 |
| hybride_symbole | 37 | 0.595 | 0.784 | 0.811 | 0.657 |

## Rappel@5 par type de question

| config | comparaison | defaut | exception | parametre | reformulation |
|---|---|---|---|---|---|
| bm25_fenetre | 0.857 | 0.857 | 0.667 | 0.875 | 0.000 |
| bm25_symbole | 1.000 | 0.857 | 0.778 | 0.875 | 0.000 |
| dense_fenetre | 0.714 | 1.000 | 1.000 | 0.625 | 0.000 |
| dense_symbole | 1.000 | 1.000 | 1.000 | 0.750 | 0.000 |
| hybride_fenetre | 1.000 | 1.000 | 1.000 | 0.875 | 0.000 |
| hybride_symbole | 1.000 | 1.000 | 0.889 | 0.875 | 0.000 |
