"""Nettoyage des annonces auto : séparation du titre et conversion des nombres."""

import re
from datetime import datetime

import pandas as pd

from cleaning.clean_books import vers_nombre

# Marques dont le nom contient plusieurs mots, fréquentes sur ce site.
MARQUES_COMPOSEES = [
    "Mercedes-Benz",
    "Land Rover",
    "Alfa Romeo",
    "Aston Martin",
    "Rolls-Royce",
    "Great Wall",
    "SsangYong",
    "Ssang Yong",
    "Range Rover",
    "DS Automobiles",
]


def _normaliser_tirets(texte):
    return (
        str(texte)
        .replace("\u2012", "-")
        .replace("\u2013", "-")
        .replace("\u2014", "-")
        .replace("\u2011", "-")
    )


def separer_titre(titre):
    """« 2008 Peugeot 307 » -> année 2008, marque Peugeot, modèle 307.

    Si l'année n'est pas dans le titre, elle reste vide et la marque
    est tout de même extraite.
    """
    texte = " ".join(_normaliser_tirets(titre).replace("\xa0", " ").split())
    correspondance = re.match(r"^((?:19|20)\d{2})\s+(.+)$", texte)
    if correspondance:
        annee = int(correspondance.group(1))
        reste = correspondance.group(2).strip()
    else:
        annee = None
        reste = texte
    if not reste:
        return None, None, None
    reste_min = reste.lower()
    for marque in sorted(MARQUES_COMPOSEES, key=len, reverse=True):
        if reste_min.startswith(marque.lower()):
            modele = reste[len(marque) :].strip(" -")
            return annee, marque, modele
    morceaux = reste.split(" ", 1)
    marque = morceaux[0]
    modele = morceaux[1] if len(morceaux) > 1 else ""
    return annee, marque, modele


def vers_boite(valeur):
    texte = " ".join(str(valeur).split()).lower()
    if "auto" in texte:
        return "Automatique"
    if "manu" in texte:
        return "Manuelle"
    if texte in {"", "n/a", "na", "none"}:
        return None
    return " ".join(str(valeur).split())


def vers_kilometrage(valeur):
    nombre = vers_nombre(str(valeur).replace("km", "").replace("KM", "").replace("Km", ""))
    if nombre is None:
        return None
    return int(nombre)


def vers_annee(valeur):
    nombre = vers_nombre(valeur)
    if nombre is None:
        return None
    annee = int(nombre)
    if 1950 <= annee <= 2035:
        return annee
    return None


def nettoyer_annonces(lignes):
    brut = pd.DataFrame(lignes)
    if brut.empty:
        return brut

    separe = brut["titre"].map(separer_titre)
    annee_titre = separe.map(lambda t: t[0])
    if "annee" in brut.columns:
        annee = brut["annee"].map(vers_annee)
        annee = annee.where(annee.notna(), annee_titre)
    else:
        annee = annee_titre
    propre = pd.DataFrame()
    propre["marque"] = separe.map(lambda t: t[1])
    propre["modele"] = separe.map(lambda t: t[2])
    propre["annee"] = annee
    propre["prix"] = brut["prix"].map(vers_nombre)
    propre["kilometrage"] = brut["kilometrage"].map(vers_kilometrage)
    propre["boite_vitesses"] = brut["boite_vitesses"].map(vers_boite)
    propre["region"] = brut["region"].fillna("").map(lambda v: " ".join(str(v).split()))
    propre["titre"] = brut["titre"].fillna("").map(lambda v: " ".join(str(v).split()))
    propre["url"] = brut["url"]
    propre["page"] = brut["page"].astype(int)
    propre["date_collecte"] = datetime.now().isoformat(timespec="seconds")

    propre = propre[propre["marque"].notna() & (propre["marque"] != "")].copy()
    propre = propre.drop_duplicates(subset=["url"]).reset_index(drop=True)
    return propre
