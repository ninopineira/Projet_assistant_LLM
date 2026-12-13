"""Renvoie un SortedList ordinaire : trié en ordre CROISSANT."""
from sortedcontainers import SortedList
def liste_decroissante(valeurs):
    return SortedList(valeurs)
