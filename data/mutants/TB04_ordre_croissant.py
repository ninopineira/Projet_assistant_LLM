"""Bonnes valeurs, mais de la plus petite à la plus grande."""
from sortedcontainers import SortedList
def k_plus_grands(flux, k):
    if k <= 0:
        return []
    sl = SortedList(flux)
    return list(sl[-k:])
