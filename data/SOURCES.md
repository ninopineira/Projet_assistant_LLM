# Sources du corpus

| Fichier | Origine | Licence |
|---|---|---|
| `corpus/sortedcontainers.jsonl` | docstrings et signatures de `sortedcontainers` 2.4.0, extraites le 2 décembre 2026 avec `outils/extraire_doc.py` (fourni dans le kit, `donnees/corpus/`) | Apache-2.0 |
| `corpus/sortedcontainers_instance.jsonl` | docstrings de `SortedList` / `SortedKeyList` 2.4.0 pour les 20 méthodes que `SortedDict` et `SortedSet` attachent à l'instance (`irange`, `bisect_left`, `index`...), générées le 8 décembre 2026 avec `scripts/completer_corpus.py` | Apache-2.0 |
| `texte_fr/python-docs-fr.txt` | prose française pour la perplexité (lot 2) : paragraphes traduits (`msgstr`) de `faq/general.po`, `tutorial/appetite.po`, `tutorial/floatingpoint.po` et `faq/design.po` du dépôt python/python-docs-fr (branche 3.13), récupérés le 13 décembre 2026 ; balisage reStructuredText retiré, paragraphes de moins de 8 mots écartés ; 10 151 mots | traduction de la documentation Python : contributions sous CC0 1.0 (voir le README de python-docs-fr), documentation sous licence PSF |
| code source de `sortedcontainers` 2.4.0 (lu à l'exécution par `scripts/perplexite.py`, non copié) | catégorie « code » de la perplexité : `sortedlist.py`, `sorteddict.py`, `sortedset.py` du paquet installé, docstrings et commentaires retirés | Apache-2.0 |
| `paires_vrai_faux.jsonl` | 20 paires « vrai nom d'API / nom inventé » écrites par B le 13 décembre 2026, vérifiées avec `scripts/verifier_paires.py` (le vrai s'exécute, le faux échoue) | MIT (notre travail) |
