from sortedcontainers import SortedDict


def cle_plancher(sd, x):
    i = sd.bisect_right(x)
    if i == 0:
        return None
    return sd.peekitem(i - 1)[0]
