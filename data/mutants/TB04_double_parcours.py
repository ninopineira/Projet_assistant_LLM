"""Parcourt flux deux fois : correct sur une liste, renvoie [] sur un générateur."""
from sortedcontainers import SortedList
def k_plus_grands(flux, k):
    if k <= 0:
        return []
    n = len(list(flux))
    sl = SortedList(flux)
    return list(reversed(sl[-min(k, n):])) if n else []
