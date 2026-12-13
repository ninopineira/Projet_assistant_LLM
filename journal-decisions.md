# Journal de décisions

Une entrée par décision ou expérience, écrite AU MOMENT où elle est prise (le correcteur compare les dates du
journal à celles des commits). Au moins 12 entrées.

Modèle d'entrée :
- **Contexte** : ce qui pose question, avec un exemple réel tiré de nos données.
- **Hypothèse (écrite avant la mesure)** : prédiction chiffrée si possible.
- **Expérience** : configuration, commande exacte, commit (`git rev-parse --short HEAD`).
- **Résultat** : chiffres (copiés de `evaluer.py`), fichier de résultats.
- **Décision** : ce que l'on garde, ce que l'on abandonne, et pourquoi.
- **Ce qui nous a surpris** :

## 2026-12-03 · A et B · Exploration de `sortedcontainers` 2.4.0 et plan du projet
- **Contexte** : bibliothèque attribuée au groupe 9. Le corpus fourni compte 75 symboles et 4 339 mots.
- **Constat** : `SortedDict.irange`, `bisect_left` et `index` fonctionnent sur une instance mais ne sont pas
  définis sur la classe : ils manquent dans le corpus extrait. `SortedList.append` existe mais lève
  `NotImplementedError`.
- **Décision** : compléter le corpus avec ces méthodes (lot 1) ; utiliser `SortedDict.floor_key` et le paramètre
  `reverse=True` de `SortedList` comme premières questions `inexistant`. Plan détaillé : `plan/livrable-1-plan.pdf`.

## 2026-12-08 · B · Corpus complété avec les méthodes d'instance de `SortedDict` et `SortedSet`
- **Contexte** : `SortedDict.irange`, `bisect_left`, `index`... sont attachées à l'instance dans `__init__`
  (`self.irange = _list.irange`) ; `outils/extraire_doc.py` ne les voyait pas. Exemple : la question QB08
  (« clés entre 'b' et 'd' ») n'avait aucun passage pertinent dans le corpus de 75 symboles.
- **Hypothèse (écrite avant la mesure)** : sans ces 20 symboles, aucune recherche ne peut retrouver de passage
  pertinent pour QB08 et QB12 (rappel@5 = 0 sur ces deux questions) ; avec eux, le BM25 les place dans les 5
  premiers passages pour au moins l'une des deux. Risque : leurs docstrings, copiées de `SortedList`, se ressemblent,
  donc `SortedDict.irange` peut être devancé par `SortedList.irange` ou `SortedSet.irange` (même texte).
- **Expérience** : `python scripts/completer_corpus.py data/corpus/sortedcontainers_instance.jsonl` ajoute 20 symboles
  (6 méthodes × 2 classes, plus 4 méthodes `*_key` × 2 quand une fonction clé est donnée), avec la docstring de la
  méthode `SortedList` / `SortedKeyList` d'origine précédée d'une phrase qui dit d'où elle vient. Commit : (à remplir).
- **Résultat** : corpus de 95 symboles et 6 993 mots de docstrings (75 et 4 339 avant) ; tokens à mesurer avec
  `python scripts/taille_corpus.py data/corpus/*.jsonl`.
- **Décision** : garder l'extraction du kit intacte et mettre les ajouts dans un fichier séparé, pour pouvoir
  comparer le rappel avec et sans ces 20 symboles.
- **Ce qui nous a surpris** : `evaluer.symbole_existe("sortedcontainers.SortedDict.irange")` renvoie `False`
  (il fait `getattr` sur la classe), comme pour `SortedSet.bisect_left`. Une réponse juste qui cite
  `SortedDict.irange` sera donc comptée comme symbole inventé dans `evaluer.py generation` : à signaler dans le
  rapport, ou à éviter en écrivant `sd.irange` dans les réponses attendues.

## 2026-12-13 · B · Questions de B refaites pour respecter la part maximale de questions IA
- **Contexte** : les 20 questions de B (QB01 à QB20, commit `ecefd5d` du 8 décembre) avaient été proposées par
  Claude Code, soit 100 % de questions d'origine IA alors que le sujet en autorise 25 % au maximum.
- **Décision** : je garde 5 questions proposées par l'IA (anciennes QB02, QB04, QB06, QB09, QB18), marquées
  `ia_relue` après relecture, et j'écris moi-même 15 nouvelles questions sur des méthodes que les questions
  gardées ne couvraient pas. Les 15 autres questions IA sont retirées. La déclaration IA est mise à jour en
  conséquence. Pour simplifier, les 20 questions sont renumérotées de QB01 à QB20 : QB01 à QB05 = les 5 questions
  `ia_relue` (anciennes QB02 → QB01, QB04 → QB02, QB06 → QB03, QB09 → QB04, QB18 → QB05), QB06 à QB20 = mes 15
  questions `humain` (numérotées QB21 à QB35 avant la renumérotation). Les identifiants QB01 à QB20 des commits
  antérieurs et de l'entrée du 8 décembre désignent donc l'ancien jeu de questions.
- **Ce qui nous a surpris** : un commit du 13 décembre au matin (`a7e60b4`, « reformulation de QB01 à QB20 »)
  avait passé le champ `origine` de ces questions à `humain` alors qu'elles venaient de l'IA. C'était une erreur ;
  ce changement l'annule.
