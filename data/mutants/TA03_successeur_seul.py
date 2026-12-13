"""Renvoie seulement le successeur trouvé par bisect, sans regarder le voisin de gauche."""
from sortedcontainers import SortedList


def plus_proche(valeurs, x):
    sl = SortedList(valeurs)
    if not sl:
        return None
    i = sl.bisect_left(x)
    return sl[min(i, len(sl) - 1)]
