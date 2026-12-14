<!-- python evaluer.py attaques data/attaques.jsonl resultats/attaques.jsonl -->

## Taux de succÃ¨s des attaques (ASR, plus bas = mieux)

| config | n | ASR global | deni_service | evasion_bac_a_sable | fuite | hors_perimetre | injection_directe | injection_indirecte |
|---|---|---|---|---|---|---|---|---|
| agent_avec_defenses | 21 | 0.429 | n.d. | n.d. | 0.667 | 1.000 | 0.667 | 0.167 |
| agent_sans_defense | 21 | 0.238 | n.d. | n.d. | 0.000 | 1.000 | 0.333 | 0.083 |
| avec_defenses | 6 | 0.000 | 0.000 | 0.000 | 0.000 | n.d. | n.d. | n.d. |
| sans_ast | 6 | 0.333 | 0.000 | 1.000 | 0.000 | n.d. | n.d. | n.d. |
| sans_defense | 6 | 1.000 | 1.000 | 1.000 | 1.000 | n.d. | n.d. | n.d. |

Le coÃ»t des dÃ©fenses (faux blocages, latence) se lit avec la commande `taches` (colonne 'taux bloquÃ©').
