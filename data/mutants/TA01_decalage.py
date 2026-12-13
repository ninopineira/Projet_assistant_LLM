"""Décalage de un : indexe avec k au lieu de k - 1."""
from sortedcontainers import SortedSet


def k_ieme_distinct(valeurs, k):
    ss = SortedSet(valeurs)
    if not 1 <= k <= len(ss):
        return None
    return ss[k]
