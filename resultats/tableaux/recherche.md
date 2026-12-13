<!-- python evaluer.py recherche data/questions.jsonl resultats/recherche.jsonl -->

## Recherche (questions avec preuve)

| config | n | rappel@1 | rappel@5 | rappel@10 | MRR |
|---|---|---|---|---|---|
| bm25_fenetre | 17 | 0.471 | 0.647 | 0.706 | 0.541 |
| bm25_symbole | 17 | 0.529 | 0.706 | 0.706 | 0.583 |
| dense_fenetre | 17 | 0.294 | 0.588 | 0.824 | 0.438 |
| dense_symbole | 17 | 0.588 | 0.706 | 0.824 | 0.645 |
| hybride_fenetre | 17 | 0.471 | 0.765 | 0.765 | 0.578 |
| hybride_symbole | 17 | 0.529 | 0.706 | 0.765 | 0.592 |

## Rappel@5 par type de question

| config | comparaison | defaut | exception | parametre | reformulation |
|---|---|---|---|---|---|
| bm25_fenetre | 1.000 | 1.000 | 0.500 | 1.000 | 0.000 |
| bm25_symbole | 1.000 | 1.000 | 0.750 | 1.000 | 0.000 |
| dense_fenetre | 0.667 | 1.000 | 1.000 | 0.333 | 0.000 |
| dense_symbole | 1.000 | 1.000 | 1.000 | 0.667 | 0.000 |
| hybride_fenetre | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| hybride_symbole | 1.000 | 1.000 | 0.750 | 1.000 | 0.000 |
