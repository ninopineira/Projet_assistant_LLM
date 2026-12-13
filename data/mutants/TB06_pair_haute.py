"""k pair : renvoie la valeur centrale haute au lieu de la moyenne des deux."""
from sortedcontainers import SortedList
def medianes_glissantes(valeurs, k):
    if k <= 0 or k > len(valeurs):
        return []
    sl = SortedList(valeurs[:k]); res = [sl[k // 2]]
    for i in range(k, len(valeurs)):
        sl.remove(valeurs[i - k]); sl.add(valeurs[i]); res.append(sl[k // 2])
    return res
