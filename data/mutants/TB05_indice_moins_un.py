"""Oublie le cas i == 0 : peekitem(-1) renvoie la PLUS GRANDE clé quand x est sous toutes les clés."""
def cle_plancher(sd, x):
    if not sd:
        return None
    return sd.peekitem(sd.bisect_right(x) - 1)[0]
