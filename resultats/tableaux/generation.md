<!-- python evaluer.py generation data/questions.jsonl resultats/generation.jsonl --bib sortedcontainers -->

## GÃ©nÃ©ration (bibliothÃ¨que : sortedcontainers)

| config | n | citations valides | symboles existants | nb symboles | refus justes | faux refus | exactitude (humaine) | latence mÃ©d. (s) | p95 (s) |
|---|---|---|---|---|---|---|---|---|---|
| rag_hybride_symbole | 43 | 0.940 | 0.758 | 66 | 1.000 | 0.162 | 0.500 (20 jugÃ©es) | 3.082 | 5.662 |
| sans_rag | 43 | n.d. | 0.815 | 27 | 1.000 | 0.946 | 0.050 (20 jugÃ©es) | 1.401 | 2.560 |

## Symboles inventÃ©s (API qui n'existe pas)

| config | qid | symbole |
|---|---|---|
| rag_hybride_symbole | QB17 | sortedcontainers.SortedSet.bisect |
| rag_hybride_symbole | QB08 | sortedcontainers.SortedDict.irange_key |
| rag_hybride_symbole | QB08 | sortedcontainers.SortedSet.irange_key |
| rag_hybride_symbole | QB11 | sortedcontainers.SortedSet.bisect_left |
| rag_hybride_symbole | QB18 | sortedcontainers.SortedDict.bisect |
| rag_hybride_symbole | QB20 | sortedcontainers.SortedDict.bisect |
| rag_hybride_symbole | QB20 | sortedcontainers.SortedDict.bisect_right |
| rag_hybride_symbole | QB20 | sortedcontainers.SortedSet.bisect |
| rag_hybride_symbole | QB20 | sortedcontainers.SortedSet.bisect_right |
| rag_hybride_symbole | QA16 | sortedcontainers.SortedDict.bisect |
| rag_hybride_symbole | QA16 | sortedcontainers.SortedDict.bisect_right |
| rag_hybride_symbole | QA16 | sortedcontainers.SortedSet.bisect |
| rag_hybride_symbole | QA16 | sortedcontainers.SortedSet.bisect_right |
| rag_hybride_symbole | QA18 | sortedcontainers.SortedDict.peekfirst |
| rag_hybride_symbole | QA22 | sortedcontainers.SortedList.key_func |
| rag_hybride_symbole | QA22 | sortedcontainers.SortedList.sort_values |
| sans_rag | QB04 | sortedcontainers.nested_sorted_list.count_less_than |
| sans_rag | QB18 | sortedcontainers.SortedDict.floor_item |
| sans_rag | QA18 | sortedcontainers.SortedDict.peekfirst |
| sans_rag | QA20 | sortedcontainers.SortedList.add_all |
| sans_rag | QA11 | sortedcontainers.SortedList.nested_insert |
