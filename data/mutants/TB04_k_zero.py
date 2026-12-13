"""Utilise sl[-k:] : avec k = 0, -0 vaut 0 et renvoie TOUTES les valeurs ; k < 0 donne aussi n'importe quoi."""
from sortedcontainers import SortedList
def k_plus_grands(flux, k):
    sl = SortedList(flux)
    return list(reversed(sl[-k:]))
