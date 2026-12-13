<!-- python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl -->

## Perplexité par modèle et catégorie de texte (log naturel)

| modèle | catégorie | tokens | NLL moy. (nats/token) | perplexité |
|---|---|---|---|---|
| SmolLM2-135M | code | 14346 | 0.979 | 2.662 |
| SmolLM2-135M | docstrings | 14813 | 0.943 | 2.567 |
| SmolLM2-135M | francais | 22025 | 2.465 | 11.764 |

## Le modèle préfère-t-il le vrai nom d'API au nom inventé ?

| modèle | paires | taux vrai > inventé |
|---|---|---|
| SmolLM2-135M | 20 | 0.800 |
