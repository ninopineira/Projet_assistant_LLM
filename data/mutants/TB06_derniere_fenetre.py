"""Décalage d'indice : oublie la dernière fenêtre (len - k fenêtres au lieu de len - k + 1)."""
from sortedcontainers import SortedList
def medianes_glissantes(valeurs, k):
    if k <= 0 or k > len(valeurs):
        return []
    def med(sl):
        return sl[k // 2] if k % 2 else (sl[k // 2 - 1] + sl[k // 2]) / 2
    res = []
    for i in range(len(valeurs) - k):
        res.append(med(SortedList(valeurs[i:i + k])))
    return res
