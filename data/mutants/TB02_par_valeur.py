"""Confond clés et valeurs : prend le min/max selon la valeur."""
def extremes(d):
    if not d:
        return None
    return (min(d.items(), key=lambda kv: kv[1]), max(d.items(), key=lambda kv: kv[1]))
