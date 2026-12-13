"""Utilise un SortedSet : les doublons ne sont pas comptés."""
from sortedcontainers import SortedSet


def traiter(operations):
    ss = SortedSet()
    reponses = []
    for op, arg in operations:
        if op == 'ajout':
            ss.add(arg)
        elif op == 'retrait':
            ss.discard(arg)
        elif op == 'kieme':
            reponses.append(ss[arg - 1] if 1 <= arg <= len(ss) else None)
    return reponses
