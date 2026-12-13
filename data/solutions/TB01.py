from sortedcontainers import SortedList


def compter_dans_intervalle(valeurs, bas, haut):
    sl = SortedList(valeurs)
    if bas > haut:
        return 0
    return sl.bisect_right(haut) - sl.bisect_left(bas)
