from sortedcontainers import SortedKeyList


def liste_decroissante(valeurs):
    return SortedKeyList(valeurs, key=lambda x: -x)
