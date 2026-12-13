"""Ne vérifie que la borne haute : k = 0 renvoie ss[-1] au lieu de None."""
from sortedcontainers import SortedSet


def k_ieme_distinct(valeurs, k):
    ss = SortedSet(valeurs)
    if k > len(ss):
        return None
    return ss[k - 1]
