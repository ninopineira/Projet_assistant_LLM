"""Trie seulement par longueur : à longueur égale, l'ordre d'entrée est conservé au lieu de l'ordre alphabétique."""
from sortedcontainers import SortedKeyList


def mots_par_longueur(mots, lmin, lmax):
    if lmin > lmax:
        return []
    skl = SortedKeyList(mots, key=len)
    return list(skl.irange_key(lmin, lmax))
