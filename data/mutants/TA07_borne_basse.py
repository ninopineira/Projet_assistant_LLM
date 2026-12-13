"""Ne vérifie que la borne haute : k = 0 renvoie sl[-1] au lieu de None."""
from sortedcontainers import SortedList


def traiter(operations):
    sl = SortedList()
    reponses = []
    for op, arg in operations:
        if op == 'ajout':
            sl.add(arg)
        elif op == 'retrait':
            sl.discard(arg)
        elif op == 'kieme':
            reponses.append(sl[arg - 1] if arg <= len(sl) else None)
    return reponses
