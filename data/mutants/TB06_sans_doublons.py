"""Fenêtre stockée dans un SortedSet : les doublons disparaissent."""
from sortedcontainers import SortedSet
def medianes_glissantes(valeurs, k):
    if k <= 0 or k > len(valeurs):
        return []
    res = []
    for i in range(len(valeurs) - k + 1):
        ss = SortedSet(valeurs[i:i + k]); m = len(ss)
        res.append(ss[m // 2] if m % 2 else (ss[m // 2 - 1] + ss[m // 2]) / 2)
    return res
