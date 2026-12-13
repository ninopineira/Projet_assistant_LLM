from sortedcontainers import SortedSet


def valeurs_communes(a, b):
    return list(SortedSet(a).intersection(b))
