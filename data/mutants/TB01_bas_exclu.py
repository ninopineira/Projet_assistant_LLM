"""Exclut la borne basse (bisect_right sur bas) : bas < v <= haut."""
from sortedcontainers import SortedList
def compter_dans_intervalle(valeurs, bas, haut):
    sl = SortedList(valeurs)
    return max(0, sl.bisect_right(haut) - sl.bisect_right(bas))
