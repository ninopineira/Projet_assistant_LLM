"""Exclut a mais inclut b : inclusive=(False, True)."""
from sortedcontainers import SortedDict
def cles_strictement_entre(d, a, b):
    return list(SortedDict(d).irange(a, b, inclusive=(False, True)))
