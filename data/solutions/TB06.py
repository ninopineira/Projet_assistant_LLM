from sortedcontainers import SortedList


def medianes_glissantes(valeurs, k):
    if k <= 0 or k > len(valeurs):
        return []
    fenetre = SortedList(valeurs[:k])
    res = []
    for i in range(k, len(valeurs) + 1):
        m = k // 2
        res.append(fenetre[m] if k % 2 else (fenetre[m - 1] + fenetre[m]) / 2)
        if i < len(valeurs):
            fenetre.remove(valeurs[i - k])
            fenetre.add(valeurs[i])
    return res
