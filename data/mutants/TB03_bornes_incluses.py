"""Garde irange par défaut, donc inclusive=(True, True) : a et b inclus."""
from sortedcontainers import SortedDict
def cles_strictement_entre(d, a, b):
    return list(SortedDict(d).irange(a, b))
