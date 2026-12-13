"""Utilise bisect_right : compte aussi les valeurs égales."""
from sortedcontainers import SortedList


def plus_petits_a_droite(valeurs):
    vus = SortedList()
    resultat = []
    for v in reversed(valeurs):
        resultat.append(vus.bisect_right(v))
        vus.add(v)
    resultat.reverse()
    return resultat
