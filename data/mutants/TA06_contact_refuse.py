"""Considère que deux créneaux qui se touchent se chevauchent (>= au lieu de >)."""
from sortedcontainers import SortedList


def reserver(demandes):
    pris = SortedList()
    acceptees = []
    for debut, fin in demandes:
        if debut >= fin:
            continue
        i = pris.bisect_left((debut,))
        if i > 0 and pris[i - 1][1] >= debut:
            continue
        if i < len(pris) and pris[i][0] <= fin:
            continue
        pris.add((debut, fin))
        acceptees.append((debut, fin))
    return acceptees
