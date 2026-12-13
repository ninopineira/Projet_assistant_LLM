from sortedcontainers import SortedList


def top_k_apres_maj(scores, mises_a_jour, k):
    courant = dict(scores)
    sl = SortedList((-score, joueur) for joueur, score in courant.items())
    for joueur, score in mises_a_jour:
        if joueur in courant:
            sl.remove((-courant[joueur], joueur))
        courant[joueur] = score
        sl.add((-score, joueur))
    if k <= 0:
        return []
    return [joueur for _, joueur in sl.islice(0, k)]
