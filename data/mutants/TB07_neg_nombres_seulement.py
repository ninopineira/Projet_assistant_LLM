"""key=lambda x: -x : correct sur des nombres, plante sur des chaînes. Ne meurt que si un test utilise des valeurs non numériques."""
from sortedcontainers import SortedKeyList
def liste_decroissante(valeurs):
    return SortedKeyList(valeurs, key=lambda x: -x)
