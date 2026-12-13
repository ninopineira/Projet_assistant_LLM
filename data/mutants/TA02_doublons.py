"""Garde les doublons : filtre une SortedList au lieu de passer par un ensemble."""
from sortedcontainers import SortedList


def valeurs_communes(a, b):
    return [v for v in SortedList(a) if v in b]
