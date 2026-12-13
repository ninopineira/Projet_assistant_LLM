from sortedcontainers import SortedKeyList


def mots_par_longueur(mots, lmin, lmax):
    if lmin > lmax:
        return []
    skl = SortedKeyList(mots, key=lambda m: (len(m), m))
    return list(skl.irange_key((lmin,), (lmax + 1,), inclusive=(True, False)))
