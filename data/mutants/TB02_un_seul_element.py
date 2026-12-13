"""Utilise popitem deux fois sur une copie : plante si d n'a qu'une clé."""
from sortedcontainers import SortedDict
def extremes(d):
    if not d:
        return None
    sd = SortedDict(d)
    return (sd.popitem(0), sd.popitem(-1))
