"""Parcourt de gauche à droite : compte les plus petits situés avant, pas après."""
from sortedcontainers import SortedList


def plus_petits_a_droite(valeurs):
    vus = SortedList()
    resultat = []
    for v in valeurs:
        resultat.append(vus.bisect_left(v))
        vus.add(v)
    return resultat
