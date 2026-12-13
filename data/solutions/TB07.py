from sortedcontainers import SortedKeyList


class _Inverse:
    """Clé qui inverse l'ordre de n'importe quelle valeur comparable (nombres, chaînes...)."""
    __slots__ = ("v",)

    def __init__(self, v):
        self.v = v

    def __lt__(self, autre):
        return autre.v < self.v

    def __eq__(self, autre):
        return self.v == autre.v


def liste_decroissante(valeurs):
    return SortedKeyList(valeurs, key=_Inverse)
