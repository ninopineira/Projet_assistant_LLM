"""Passe par un SortedSet : les doublons ne sont comptés qu'une fois."""
from sortedcontainers import SortedSet
def compter_dans_intervalle(valeurs, bas, haut):
    ss = SortedSet(valeurs)
    return max(0, ss.bisect_right(haut) - ss.bisect_left(bas))
