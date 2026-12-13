"""Renvoie (max, min) au lieu de (min, max)."""
from sortedcontainers import SortedDict
def extremes(d):
    if not d:
        return None
    sd = SortedDict(d)
    return (sd.peekitem(-1), sd.peekitem(0))
