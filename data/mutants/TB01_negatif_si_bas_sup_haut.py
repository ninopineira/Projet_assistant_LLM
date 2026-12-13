"""Oublie le cas bas > haut : la différence d'indices peut devenir négative."""
from sortedcontainers import SortedList
def compter_dans_intervalle(valeurs, bas, haut):
    sl = SortedList(valeurs)
    return sl.bisect_right(haut) - sl.bisect_left(bas)
