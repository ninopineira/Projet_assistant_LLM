"""Renvoie le SortedSet lui-même au lieu d'une list."""
from sortedcontainers import SortedSet


def valeurs_communes(a, b):
    return SortedSet(a).intersection(b)
