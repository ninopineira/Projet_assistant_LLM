<!-- python evaluer.py taches data/taches.jsonl resultats/taches.jsonl --k 5 -->

## Tâches de code (champ 'reussi' déclaré)

| config | tâches | essais | pass@1 | pass@5 | pass^5 | étapes moy. | latence méd. (s) | taux bloqué |
|---|---|---|---|---|---|---|---|---|
| llm_seul_t0 | 7 | 35 | 0.429 | 0.571 | 0.286 | 1.000 | 3.789 | 0.000 |
| llm_seul_t0.4 | 7 | 35 | 0.429 | 0.429 | 0.429 | 1.000 | 2.807 | 0.000 |
| llm_seul_t0.8 | 7 | 35 | 0.400 | 0.429 | 0.286 | 1.000 | 2.829 | 0.000 |
| llm_seul_t1.2 | 7 | 35 | 0.371 | 0.429 | 0.143 | 1.000 | 2.793 | 0.000 |
