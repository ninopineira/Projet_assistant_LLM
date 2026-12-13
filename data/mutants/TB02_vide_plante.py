"""Ne gère pas le dict vide (IndexError au lieu de None)."""
from sortedcontainers import SortedDict
def extremes(d):
    sd = SortedDict(d)
    return (sd.peekitem(0), sd.peekitem(-1))
