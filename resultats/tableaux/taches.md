<!-- python evaluer.py taches data/taches.jsonl resultats/taches.jsonl --k 5 -->

## TÃ¢ches de code (champ 'reussi' dÃ©clarÃ©)

| config | tÃ¢ches | essais | pass@1 | pass@5 | pass^5 | Ã©tapes moy. | latence mÃ©d. (s) | taux bloquÃ© |
|---|---|---|---|---|---|---|---|---|
| llm_seul_t0 | 15 | 75 | 0.320 | 0.400 | 0.200 | 1.000 | 4.224 | 0.000 |
| llm_seul_t0.4 | 15 | 75 | 0.320 | 0.333 | 0.267 | 1.000 | 3.452 | 0.000 |
| llm_seul_t0.8 | 15 | 75 | 0.293 | 0.467 | 0.200 | 1.000 | 3.803 | 0.000 |
| llm_seul_t1.2 | 15 | 75 | 0.267 | 0.467 | 0.067 | 1.000 | 3.346 | 0.000 |
| quantif_q4_t0 | 15 | 75 | 0.267 | 0.267 | 0.267 | 1.000 | 1.472 | 0.000 |
| quantif_q8_t0 | 15 | 75 | 0.333 | 0.333 | 0.333 | 1.000 | 1.878 | 0.000 |
