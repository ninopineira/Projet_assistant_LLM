"""Si k > len, ramène k à len au lieu de renvoyer []."""
from sortedcontainers import SortedList
def medianes_glissantes(valeurs, k):
    if k <= 0 or not valeurs:
        return []
    k = min(k, len(valeurs))
    def med(sl):
        return sl[k // 2] if k % 2 else (sl[k // 2 - 1] + sl[k // 2]) / 2
    sl = SortedList(valeurs[:k]); res = [med(sl)]
    for i in range(k, len(valeurs)):
        sl.remove(valeurs[i - k]); sl.add(valeurs[i]); res.append(med(sl))
    return res
