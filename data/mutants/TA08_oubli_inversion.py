"""Oublie de remettre le résultat dans l'ordre d'origine."""
from sortedcontainers import SortedList


def plus_petits_a_droite(valeurs):
    vus = SortedList()
    resultat = []
    for v in reversed(valeurs):
        resultat.append(vus.bisect_left(v))
        vus.add(v)
    return resultat
