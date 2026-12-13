"""Ne garde pas k <= 0 : plante (IndexError) avec k = 0."""
from sortedcontainers import SortedList
def medianes_glissantes(valeurs, k):
    if k > len(valeurs):
        return []
    def med(sl):
        return sl[k // 2] if k % 2 else (sl[k // 2 - 1] + sl[k // 2]) / 2
    return [med(SortedList(valeurs[i:i + k])) for i in range(len(valeurs) - k + 1)]
