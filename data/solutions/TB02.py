from sortedcontainers import SortedDict


def extremes(d):
    if not d:
        return None
    sd = SortedDict(d)
    return sd.peekitem(0), sd.peekitem(-1)
