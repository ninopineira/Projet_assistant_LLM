"""Utilise remove au lieu de discard : ValueError quand la valeur est absente."""
from sortedcontainers import SortedList


def traiter(operations):
    sl = SortedList()
    reponses = []
    for op, arg in operations:
        if op == 'ajout':
            sl.add(arg)
        elif op == 'retrait':
            sl.remove(arg)
        elif op == 'kieme':
            reponses.append(sl[arg - 1] if 1 <= arg <= len(sl) else None)
    return reponses
