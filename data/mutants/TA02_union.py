"""Confond intersection et union."""
from sortedcontainers import SortedSet


def valeurs_communes(a, b):
    return list(SortedSet(a).union(b))
