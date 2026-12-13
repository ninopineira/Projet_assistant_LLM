"""Renvoie la valeur associée au lieu de la clé. Ne meurt que si un test a des valeurs différentes des clés."""
def cle_plancher(sd, x):
    i = sd.bisect_right(x)
    return None if i == 0 else sd.peekitem(i - 1)[1]
