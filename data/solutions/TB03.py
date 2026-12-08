from sortedcontainers import SortedDict


def cles_strictement_entre(d, a, b):
    sd = SortedDict(d)
    return list(sd.irange(a, b, inclusive=(False, False)))
