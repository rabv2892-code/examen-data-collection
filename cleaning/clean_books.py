"""Nettoyage des livres : textes du site vers types exploitables."""

import re
from datetime import datetime

import pandas as pd

NOTES = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
}


def vers_nombre(valeur):
    if valeur is None or (isinstance(valeur, float) and pd.isna(valeur)):
        return None
    texte = str(valeur).replace("\xa0", " ").replace("\u202f", " ")
    texte = texte.replace("£", "").replace("€", "").strip()
    if texte.lower() in {"", "n/a", "na", "none", "-"}:
        return None
    texte = texte.replace(" ", "")
    if texte.count(",") == 1 and "." not in texte:
        texte = texte.replace(",", ".")
    else:
        texte = texte.replace(",", "")
    correspondance = re.search(r"-?\d+(?:\.\d+)?", texte)
    if not correspondance:
        return None
    return float(correspondance.group())


def vers_note(valeur):
    texte = str(valeur).strip().lower()
    for mot, note in NOTES.items():
        if re.search(rf"\b{mot}\b", texte):
            return note
    if texte.isdigit() and 1 <= int(texte) <= 5:
        return int(texte)
    return None


def vers_disponibilite(valeur):
    texte = " ".join(str(valeur).split()).lower()
    if "out of stock" in texte or "rupture" in texte:
        return "Rupture de stock"
    if "in stock" in texte or "en stock" in texte:
        return "En stock"
    return " ".join(str(valeur).split())


def vers_nombre_produits(valeur):
    """« 1000 results - showing 1 to 20 » devient 20, le nombre affiché sur la page."""
    texte = str(valeur)
    correspondance = re.search(r"showing\s+(\d+)\s+to\s+(\d+)", texte, flags=re.I)
    if correspondance:
        debut = int(correspondance.group(1))
        fin = int(correspondance.group(2))
        return fin - debut + 1
    nombre = vers_nombre(valeur)
    if nombre is None:
        return None
    return int(nombre)


def nettoyer_livres(lignes):
    brut = pd.DataFrame(lignes)
    if brut.empty:
        return brut

    propre = pd.DataFrame()
    propre["titre"] = brut["titre"].fillna("").map(lambda v: " ".join(str(v).split()))
    propre["prix"] = brut["prix"].map(vers_nombre)
    propre["disponibilite"] = brut["disponibilite"].map(vers_disponibilite)
    propre["nombre_produits"] = brut["nombre_produits"].map(vers_nombre_produits)
    propre["note"] = brut["note"].map(vers_note)
    propre["nombre_reviews"] = brut["nombre_reviews"].map(
        lambda v: None if vers_nombre(v) is None else int(vers_nombre(v))
    )
    propre["description"] = brut["description"].fillna("").map(
        lambda v: " ".join(str(v).split())
    )
    propre["type_produit"] = brut["type_produit"].fillna("").map(
        lambda v: " ".join(str(v).split())
    )
    propre["tax"] = brut["tax"].map(vers_nombre)
    propre["url"] = brut["url"]
    propre["page"] = brut["page"].astype(int)
    propre["date_collecte"] = datetime.now().isoformat(timespec="seconds")

    propre = propre[propre["titre"] != ""].copy()
    propre = propre.drop_duplicates(subset=["url"]).reset_index(drop=True)
    return propre
