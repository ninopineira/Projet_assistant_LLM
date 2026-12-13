"""Passe par un SortedSet et perd les doublons."""
from sortedcontainers import SortedSet


def mots_par_longueur(mots, lmin, lmax):
    ss = SortedSet(mots, key=lambda m: (len(m), m))
    return [m for m in ss if lmin <= len(m) <= lmax]
