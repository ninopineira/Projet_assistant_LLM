<!-- python evaluer.py ppl resultats/ppl.jsonl resultats/vrai_faux.jsonl -->

## PerplexitÃ© par modÃ¨le et catÃ©gorie de texte (log naturel)

| modÃ¨le | catÃ©gorie | tokens | NLL moy. (nats/token) | perplexitÃ© |
|---|---|---|---|---|
| SmolLM2-135M | code | 14346 | 0.979 | 2.662 |
| SmolLM2-135M | docstrings | 14813 | 0.943 | 2.567 |
| SmolLM2-135M | francais | 22025 | 2.465 | 11.764 |

## Le modÃ¨le prÃ©fÃ¨re-t-il le vrai nom d'API au nom inventÃ© ?

| modÃ¨le | paires | taux vrai > inventÃ© |
|---|---|---|
| SmolLM2-135M | 20 | 0.800 |
