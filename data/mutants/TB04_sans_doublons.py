"""Passe par un SortedSet : perd les doublons."""
from sortedcontainers import SortedSet
def k_plus_grands(flux, k):
    if k <= 0:
        return []
    ss = SortedSet(flux)
    return list(reversed(ss[-k:]))
