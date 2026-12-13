"""bisect_left au lieu de bisect_right : si x est une clé, renvoie la clé précédente."""
def cle_plancher(sd, x):
    i = sd.bisect_left(x)
    return None if i == 0 else sd.peekitem(i - 1)[0]
