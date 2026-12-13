"""Oublie les doublons : utilise une SortedList au lieu d'un SortedSet."""
from sortedcontainers import SortedList


def k_ieme_distinct(valeurs, k):
    sl = SortedList(valeurs)
    return sl[k - 1] if 1 <= k <= len(sl) else None
