"""Exclut la borne haute (bisect_left sur haut) : bas <= v < haut."""
from sortedcontainers import SortedList
def compter_dans_intervalle(valeurs, bas, haut):
    sl = SortedList(valeurs)
    return max(0, sl.bisect_left(haut) - sl.bisect_left(bas))
