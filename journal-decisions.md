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
