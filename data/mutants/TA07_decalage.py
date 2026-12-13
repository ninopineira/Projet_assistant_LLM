"""Décalage de un : indexe avec k au lieu de k - 1."""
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
            reponses.append(sl[arg] if 0 <= arg < len(sl) else None)
    return reponses
