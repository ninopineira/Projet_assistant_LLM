<!-- python evaluer.py generation data/questions.jsonl resultats/generation.jsonl --bib sortedcontainers -->

## GÃ©nÃ©ration (bibliothÃ¨que : sortedcontainers)

| config | n | citations valides | symboles existants | nb symboles | refus justes | faux refus | exactitude (humaine) | latence mÃ©d. (s) | p95 (s) |
|---|---|---|---|---|---|---|---|---|---|
| rag | 43 | 1.000 | 0.752 | 121 | 0.500 | 0.054 | non jugÃ© | 15.219 | 24.433 |
| sans_rag | 43 | 0.000 | 0.909 | 11 | 0.167 | 0.000 | non jugÃ© | 6.333 | 8.947 |

## Symboles inventÃ©s (API qui n'existe pas)

| config | qid | symbole |
|---|---|---|
| rag | QB04 | sortedcontainers.SortedDict.irange |
| rag | QB06 | sortedcontainers.SortedDict.irange |
| rag | QB06 | sortedcontainers.SortedDict.irange_key |
| rag | QB06 | sortedcontainers.SortedSet.irange |
| rag | QB06 | sortedcontainers.SortedSet.irange_key |
| rag | QB08 | sortedcontainers.SortedDict.irange_key |
| rag | QB08 | sortedcontainers.SortedSet.irange_key |
| rag | QB11 | sortedcontainers.SortedDict.bisect_left |
| rag | QB11 | sortedcontainers.SortedDict.bisect_right |
| rag | QB11 | sortedcontainers.SortedSet.bisect |
| rag | QB11 | sortedcontainers.SortedSet.bisect_left |
| rag | QB11 | sortedcontainers.SortedSet.bisect_right |
| rag | QB16 | sortedcontainers.SortedDict.index |
| rag | QB17 | sortedcontainers.SortedSet.bisect |
| rag | QB17 | sortedcontainers.SortedSet.irange |
| rag | QB20 | sortedcontainers.SortedDict.bisect |
| rag | QB20 | sortedcontainers.SortedDict.bisect_right |
| rag | QB20 | sortedcontainers.SortedSet.bisect |
| rag | QB20 | sortedcontainers.SortedSet.bisect_right |
| rag | QA01 | sortedcontainers.SortedDict.irange |
| rag | QA01 | sortedcontainers.SortedSet.irange |
| rag | QA01 | sortedcontainers.SortedSet.irange_key |
| rag | QA03 | sortedcontainers.SortedDict.islice |
| rag | QA03 | sortedcontainers.SortedSet.islice |
| rag | QA16 | sortedcontainers.SortedDict.bisect |
| rag | QA16 | sortedcontainers.SortedDict.bisect_right |
| rag | QA16 | sortedcontainers.SortedSet.bisect |
| rag | QA16 | sortedcontainers.SortedSet.bisect_right |
| rag | QA19 | sortedcontainers.SortedDict.index |
| rag | QA22 | sortedcontainers.SortedList.sort_key |
| sans_rag | QA05 | sortedcontainers.SortedKeyList.iterate |
