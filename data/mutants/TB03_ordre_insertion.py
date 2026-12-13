"""Filtre sans trier : ordre d'insertion du dict. Ne meurt que si un test passe un dict ordinaire inséré dans le désordre."""
def cles_strictement_entre(d, a, b):
    return [k for k in d if a < k < b]
