"""Résultat correct, mais retire la clé minimale de d (effet de bord)."""
def extremes(d):
    if not d:
        return None
    kmin = min(d)
    vmin = d.pop(kmin)
    if not d:
        return ((kmin, vmin), (kmin, vmin))
    kmax = max(d)
    return ((kmin, vmin), (kmax, d[kmax]))
