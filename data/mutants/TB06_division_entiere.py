"""k pair : moyenne par division entière (//) au lieu de /."""
from sortedcontainers import SortedList
def medianes_glissantes(valeurs, k):
    if k <= 0 or k > len(valeurs):
        return []
    def med(sl):
        return sl[k // 2] if k % 2 else (sl[k // 2 - 1] + sl[k // 2]) // 2
    sl = SortedList(valeurs[:k]); res = [med(sl)]
    for i in range(k, len(valeurs)):
        sl.remove(valeurs[i - k]); sl.add(valeurs[i]); res.append(med(sl))
    return res
