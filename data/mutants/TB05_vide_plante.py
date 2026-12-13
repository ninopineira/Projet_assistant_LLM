"""Correct sauf sur un SortedDict vide (IndexError)."""
def cle_plancher(sd, x):
    if sd.peekitem(0)[0] > x:
        return None
    return sd.peekitem(sd.bisect_right(x) - 1)[0]
