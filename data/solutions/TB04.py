from sortedcontainers import SortedList


def k_plus_grands(flux, k):
    if k <= 0:
        return []
    sl = SortedList()
    for v in flux:
        sl.add(v)
        if len(sl) > k:
            sl.pop(0)
    return list(reversed(sl))
