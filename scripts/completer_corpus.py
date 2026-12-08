"""Complète le corpus avec les méthodes « d'instance » de SortedDict et SortedSet.

Dans sortedcontainers 2.4.0, SortedDict.__init__ et SortedSet.__init__ attachent à
l'instance des méthodes de leur SortedList interne (self.irange = _list.irange, ...).
Elles n'existent donc pas sur la classe et outils/extraire_doc.py ne les voit pas.
Ce script les ajoute, avec la docstring de la méthode SortedList (ou SortedKeyList)
d'origine précédée d'une phrase qui dit d'où elle vient.

    python scripts/completer_corpus.py data/corpus/sortedcontainers_instance.jsonl
"""
import argparse
import inspect
import json
from importlib.metadata import version

from sortedcontainers import SortedDict, SortedKeyList, SortedList, SortedSet

# méthodes de SortedList exposées sur l'instance (voir SortedDict.__init__ / SortedSet.__init__)
TOUJOURS = ["bisect_left", "bisect_right", "bisect", "index", "irange", "islice"]
# exposées seulement si le conteneur a été créé avec une fonction clé
AVEC_CLE = ["bisect_key_left", "bisect_key_right", "bisect_key", "irange_key"]

SUR_QUOI = {"SortedDict": "the sorted keys of the dict", "SortedSet": "the sorted values of the set"}


def signature_sans_self(f):
    sig = inspect.signature(f)
    params = list(sig.parameters.values())[1:]
    return str(sig.replace(parameters=params))


def entree(classe, nom, source_cls):
    f = getattr(source_cls, nom)
    vrai_nom = f.__name__  # bisect -> bisect_right, bisect_key -> bisect_key_right
    cond = "" if source_cls is SortedList else f" Only available when the {classe} was created with a key function."
    alias = f" `{classe}.{nom}` is an alias of `{classe}.{vrai_nom}`." if vrai_nom != nom else ""
    entete = (f"{classe}.{nom} is bound on each {classe} instance in __init__ "
              f"(it is the method `{source_cls.__name__}.{vrai_nom}` of the internal sorted list) "
              f"and applies to {SUR_QUOI[classe]}. It is not an attribute of the class itself.{cond}{alias}\n\n")
    return {"id": f"sortedcontainers.{classe}.{nom}", "type": "methode", "module": "sortedcontainers",
            "signature": signature_sans_self(f), "doc": entete + (inspect.getdoc(f) or ""),
            "version": version("sortedcontainers"),
            "origine": f"sortedcontainers.{source_cls.__name__}.{vrai_nom} (attribut d'instance, ajout manuel)"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sortie")
    a = ap.parse_args()
    lignes = []
    for classe, cls in (("SortedDict", SortedDict), ("SortedSet", SortedSet)):
        inst = cls(abs) if cls is SortedDict else cls(key=abs)
        for nom in TOUJOURS + AVEC_CLE:
            assert hasattr(inst, nom) and nom not in vars(cls), (classe, nom)  # bien un attribut d'instance
            lignes.append(entree(classe, nom, SortedList if nom in TOUJOURS else SortedKeyList))
    with open(a.sortie, "w", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
    print(f"{len(lignes)} symboles écrits dans {a.sortie}")


if __name__ == "__main__":
    main()
