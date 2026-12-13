"""Oublie de retirer l'ancienne entrée : un joueur mis à jour apparaît plusieurs fois."""
from sortedcontainers import SortedList


def top_k_apres_maj(scores, mises_a_jour, k):
    courant = dict(scores)
    sl = SortedList((-score, joueur) for joueur, score in courant.items())
    for joueur, score in mises_a_jour:
        courant[joueur] = score
        sl.add((-score, joueur))
    if k <= 0:
        return []
    return [joueur for _, joueur in sl.islice(0, k)]
