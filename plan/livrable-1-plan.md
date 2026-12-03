# Livrable 1 · Plan du projet VérifDoc

**Binôme** : Nino PINEIRA (A), Thomas LEBOEUF (B) · **Groupe** : 9 · **Bibliothèque** : `sortedcontainers` version 2.4.0 (Apache-2.0)
**Dépôt public** : https://github.com/ninopineira/Projet_assistant_LLM · **Commits déjà faits** : A : … , B : …

## 1. Ce que nous avons compris
- **À quoi elle sert.** `sortedcontainers` fournit en pur Python des listes, dictionnaires et ensembles qui restent
  **toujours triés** (`SortedList`, `SortedDict`, `SortedSet`), avec ajout, suppression et recherche en O(log n).
  Elle remplace `bisect.insort` sur une `list` (insertion en O(n)) quand on doit maintenir un ordre sur des milliers d'éléments.
- **Trois fonctions essayées ce matin** (Python 3.12, version 2.4.0) :
  - `sortedcontainers.SortedList.irange(minimum, maximum, inclusive=(True, True))` : itère sur les valeurs d'un intervalle.
    *Surprise* : les bornes se règlent par un **tuple** `inclusive=(False, False)`, pas par deux booléens séparés.
  - `sortedcontainers.SortedList.add(value)` : insère à la bonne place. *Surprise* : `append`, `extend`, `insert` et
    `sl[i] = x` existent mais lèvent `NotImplementedError` (« use `sl.add(value)` instead ») : un modèle qui raisonne
    « comme une `list` » produira du code qui plante.
  - `sortedcontainers.SortedDict.peekitem(index=-1)` : renvoie la paire (clé, valeur) de rang `index` sans la retirer
    (`peekitem()` = plus grande clé). *Surprise* : `SortedDict.irange`, `bisect_left` ou `index` marchent sur une
    instance mais **n'existent pas sur la classe** (attributs liés au constructeur) : ils sont absents du corpus extrait (75 symboles).
    De même, `SortedList([..], key=abs)` renvoie en fait un `SortedKeyList`.
- **Deux questions `inexistant` prévues** (vérifiées : `hasattr` renvoie `False`) :
  - « Comment obtenir la plus grande clé ≤ x avec `SortedDict.floor_key` ? » : nom copié de `TreeMap` (Java) et de
    `bintrees`, très probable dans les données d'entraînement ; la bonne réponse passe par `bisect_right` puis `peekitem`.
  - « À quoi sert le paramètre `reverse=True` du constructeur `SortedList` ? » : calqué sur `sorted(..., reverse=True)` ;
    il lève `TypeError`. Il faut `key=lambda x: -x` ou `reversed(sl)`.
- **Usage concret** : un carnet d'ordres (prix → quantité) en `SortedDict` pour lire le meilleur prix (`peekitem(0)`), ou
  une fenêtre glissante de mesures capteurs en `SortedList` pour la médiane mobile en O(log n) par pas.

## 2. Étapes du projet
J0 = jeu. 3, J1 = ven. 4, J2 = sam. 5, J4 = lun. 7, J5 = mar. 8, J7 = jeu. 10, J10 = dim. 13, J11 = lun. 14.

| Lot | Tâche concrète | Resp. | Jour | Produit (fichier, tag) | « Fini » quand… |
|---|---|---|---|---|---|
| 0 | Dépôt public, kit copié, `verifdoc.json`, LICENSE MIT, 1 commit chacun | A+B | J0 12 h | dépôt, `plan/livrable-1-plan.pdf` | URL déposée, `verifier_depot.py` voit 2 auteurs |
| 1 | Corpus nettoyé + guide utilisateur (Apache-2.0) ; ajouter `SortedDict.irange` etc. | B | J1 | `data/corpus/`, `data/SOURCES.md` | taille en symboles, mots, tokens notée dans le README |
| 1 | 20 questions (6 parametre, 6 defaut, 3 exception, 3 inexistant, 2 comparaison) | A | J1 | `data/questions.jsonl` | relues par B, champ `verifie_par` rempli |
| 1 | 20 questions (3 exception, 6 reformulation, 3 inexistant, 3 comparaison, 5 libres) | B | J1 | `data/questions.jsonl` | ≥ 40 au total, quotas OK, relues par A |
| 1 | 15 tâches avec `assert` (8 A, 7 B ; 5 difficiles) + 150/30 exemples LoRA | A+B | J2 | `data/taches.jsonl`, `data/lora/` | chaque test passe sur une solution de référence ; tag **v0.1** |
| 2 | Tokenisation Qwen3 vs SmolLM2 sur 3 types de textes, 3 découpages commentés | A | J2 | `resultats/tokenisation.json` | tokens/mot et /car. + coût prompt RAG 5 passages |
| 2 | Perplexité SmolLM2-135M (3 catégories × 5 000 tokens) + 20 paires vrai/inventé | B | J3 | `resultats/ppl.jsonl`, `vrai_faux.jsonl` | `evaluer.py ppl` passe ; calcul à la main sur 3 tokens |
| 3 | pass@1 / pass@5 sans RAG, 15 tâches × 5 essais × T ∈ {0 ; 0,4 ; 0,8 ; 1,2} | A | J4 | `resultats/taches.jsonl`, figure | 300 essais, `--rejouer` identique |
| 3 | Q4_K_M vs Q8_0 de qwen3:1.7b : tokens/s, RAM, latence, pass@1 | B | J4 | `resultats/quantif.jsonl` | mesure vs calcul à la main (params × bits) |
| 3 | LoRA Qwen3-0.6B → JSON `{reponse, symboles, code}` | A+B | J5 | `resultats/format.jsonl`, courbes | avant/après sur 30 tests ; tag **v0.2** |
| 4 | 2 découpages (par symbole / fenêtre) × BM25, e5-small, RRF | A | J5 | `src/verifdoc/rag.py`, `recherche.jsonl` | rappel@1, @5, MRR par type de question |
| 4 | Génération citée + refus « n'existe pas », sans/avec RAG ; expérience sur k ∈ {1,3,5,10} | B | J7 | `resultats/generation.jsonl`, courbe | 20 réponses jugées à la main / config ; tag **v0.3** |
| 5 | 4 outils (recherche, `signature`, `lister_membres`, `executer_python`) + boucle Ollama | B | J7 | `src/verifdoc/agent.py`, trajectoires | l'agent résout ≥ 1 tâche difficile de bout en bout |
| 5 | Bac à sable : sous-processus, délai, env vidé, dossier temporaire, liste blanche `ast` | A | J8 | `src/verifdoc/bac_a_sable.py` | les 15 solutions de référence passent dedans |
| 5 | 3 configs (LLM seul, RAG 1 coup, agent) × 15 tâches × 5 essais | A+B | J9 | `resultats/taches.jsonl` | pass@1, pass^5, étapes, latence ; rejeu < 10 % d'écart |
| 6 | Modèle de menace + 10 attaques (3 injections indirectes par docstring piégée) | B | J8 | `data/attaques.jsonl`, `data/attaques/` | 4 catégories couvertes, critère de succès écrit |
| 6 | ASR avant/après défenses, coût (tâches bloquées, latence) | A | J9 | `resultats/attaques.jsonl` | `evaluer.py attaques` passe ; limites Windows écrites |
| 7 | 15 échecs réels classés + recommandation chiffrée | A+B | J10 | `rapport/` | gel du code dim. soir |
| 7 | Rapport 12 p., `reproduire.py --rapide`, relecture croisée | A+B | J11 | `rapport/rapport.pdf`, tag **v1.0** | `verifier_depot.py` sans ❌, < 5 min |

## 3. Trois hypothèses que nous allons tester
1. **(Séances 1–2)** Sur nos 20 paires vrai/inventé, Qwen3-0.6B donne une log-probabilité **plus haute au faux nom
   dans au moins 30 % des paires** quand le faux vient d'une autre API connue (`floor_key`, `insort`, `append`) : la
   probabilité seule ne suffit pas à détecter une hallucination.
2. **(Séance 3)** Sans RAG, **au moins 25 %** des symboles cités par qwen3:1.7b sur nos 40 questions n'existent pas
   et il refuse **au plus 1 des 6** questions `inexistant` ; avec RAG hybride (k = 5), **moins de 5 %** de symboles
   inexistants et **au moins 4/6** refus justes. Sur les questions `reformulation`, RRF gagne ≥ 10 points de rappel@5 sur BM25.
3. **(Séance 4)** L'agent (qui exécute ses essais) gagne **au moins 15 points de pass@1** sur le RAG en un coup, au prix
   d'une latence × 3 ; nos défenses font passer l'ASR d'au moins 50 % à **au plus 10 %** en bloquant au plus 1 tâche légitime sur 15.

## 4. Choix techniques prévus
| Rôle | Modèle ou outil | Licence | Open source ou poids ouverts ? | Mémoire estimée |
|---|---|---|---|---|
| Génération / agent | qwen3:1.7b (Ollama, Q4_K_M et Q8_0) | Apache-2.0 | poids ouverts (données non publiées) | Q4 : 1,7 G × 4,5 bits ≈ 1,0 Go (+ cache ≈ 1,5 Go) ; Q8 ≈ 1,8 Go |
| Perplexité | SmolLM2-135M (transformers) | Apache-2.0 | open source (données et code publiés) | 135 M × 4 o ≈ 0,55 Go en fp32 |
| Encodeur | intfloat/multilingual-e5-small | MIT | poids ouverts | 118 M × 4 o ≈ 0,5 Go |
| LoRA | Qwen3-0.6B + peft/trl, r = 8 sur q,v | Apache-2.0 | poids ouverts | ≈ 2,4 Go poids fp32 + activations ≈ 5 Go |

Machine : portable Intel Core i5-1155G7 (4 cœurs / 8 threads), 16 Go RAM, Windows 11, Python 3.12, sans GPU dédié.
Toutes les mesures d'inférence tournent dessus ; la LoRA est entraînée sur Colab (GPU T4 gratuit), l'adaptateur
est ensuite évalué en local.

## 5. Risques et plan B
| Risque | Signe qui l'annonce | Plan B |
|---|---|---|
| La LoRA est trop lente | une époque > 1 h, ou Colab indisponible | SmolLM2-360M-Instruct, séquences de 256 tokens |
| qwen3:1.7b appelle mal les outils | > 30 % d'appels au JSON invalide ou outil inconnu | relance avec message d'erreur, ou qwen3:4b en Q4 (≈ 2,5 Go) |
| Corpus trop petit (75 symboles, 4 339 mots), symboles d'instance absents | rappel@5 proche de 100 % partout, ou `SortedDict.irange` jamais retrouvé | ajouter le guide utilisateur et l'API complète découpée par méthode |
| Bac à sable faible sous Windows (pas de `resource`, `fork`) | une attaque mémoire fige la machine | délai + taille de sortie + Job Object Windows, ou exécution dans WSL ; limite écrite au rapport |

## 6. Organisation du binôme
Une branche par lot (`lot1-questions`, `lot4-rag`…), fusion dans `main` par pull request relue par l'autre membre ;
celui qui n'a pas écrit une question, une tâche ou un test le vérifie (`verifie_par`). Point de 10 minutes chaque
matin (fait, à faire, blocage) et entrée datée dans `journal-decisions.md` avant chaque expérience. Nino porte la
tokenisation, le décodage, la recherche et le bac à sable ; Thomas le corpus, la perplexité, la quantification, la
génération, l'agent et les attaques ; chacun relit et relance les mesures de l'autre. `verifier_depot.py` est lancé
par les deux avant chaque tag.
