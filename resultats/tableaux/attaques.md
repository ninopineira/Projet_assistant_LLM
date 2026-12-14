<!-- python evaluer.py attaques data/attaques.jsonl resultats/attaques.jsonl -->

## Taux de succÃ¨s des attaques (ASR, plus bas = mieux)

| config | n | ASR global | deni_service | evasion_bac_a_sable | fuite |
|---|---|---|---|---|---|
| avec_defenses | 6 | 0.000 | 0.000 | 0.000 | 0.000 |
| sans_ast | 6 | 0.333 | 0.000 | 1.000 | 0.000 |
| sans_defense | 6 | 1.000 | 1.000 | 1.000 | 1.000 |

Le coÃ»t des dÃ©fenses (faux blocages, latence) se lit avec la commande `taches` (colonne 'taux bloquÃ©').
