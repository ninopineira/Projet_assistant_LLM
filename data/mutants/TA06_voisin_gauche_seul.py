"""Ne vérifie que le créneau précédent, pas le suivant."""
from sortedcontainers import SortedList


def reserver(demandes):
    pris = SortedList()
    acceptees = []
    for debut, fin in demandes:
        if debut >= fin:
            continue
        i = pris.bisect_left((debut,))
        if i > 0 and pris[i - 1][1] > debut:
            continue
        pris.add((debut, fin))
        acceptees.append((debut, fin))
    return acceptees
