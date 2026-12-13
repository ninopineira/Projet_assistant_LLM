"""Oublie le cas où x dépasse toutes les valeurs : IndexError."""
from sortedcontainers import SortedList


def plus_proche(valeurs, x):
    sl = SortedList(valeurs)
    if not sl:
        return None
    i = sl.bisect_left(x)
    if i == 0:
        return sl[0]
    avant, apres = sl[i - 1], sl[i]
    return avant if x - avant <= apres - x else apres
