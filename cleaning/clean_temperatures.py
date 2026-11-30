"""Nettoyage des bulletins de températures : une ligne par station, mois et année."""

import unicodedata
from datetime import datetime

import pandas as pd

MOIS = {
    1: "Janvier",
    2: "Février",
    3: "Mars",
    4: "Avril",
    5: "Mai",
    6: "Juin",
    7: "Juillet",
    8: "Août",
    9: "Septembre",
    10: "Octobre",
    11: "Novembre",
    12: "Décembre",
}

# Graphies différentes d'une même station selon les bulletins.
STATIONS = {
    "bambey": "Bambey",
    "bombey": "Bambey",
    "banbey": "Bambey",
    "kedougou": "Kédougou",
    "linguere": "Linguère",
    "stlouis": "Saint-Louis",
    "saint louis": "Saint-Louis",
    "saint-louis": "Saint-Louis",
    "tamba": "Tambacounda",
    "tambacounda": "Tambacounda",
    "thies": "Thiès",
    "ranerou": "Ranérou",
    "velingara": "Vélingara",
    "ziguinchor": "Ziguinchor",
    "kaolack": "Kaolack",
    "koungheul": "Koungheul",
    "kolda": "Kolda",
    "matam": "Matam",
    "mbour": "Mbour",
    "nioro": "Nioro",
    "podor": "Podor",
    "dakar": "Dakar",
    "diass": "Diass",
    "diourbel": "Diourbel",
    "fatick": "Fatick",
    "goudiry": "Goudiry",
    "bakel": "Bakel",
    "cap": "Cap",
    "louga": "Louga",
    "simenti": "Simenti",
}


def _sans_accent(texte):
    decompose = unicodedata.normalize("NFD", str(texte))
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn")


def vers_station(valeur):
    cle = _sans_accent(valeur).lower().strip()
    cle = " ".join(cle.split())
    return STATIONS.get(cle, " ".join(str(valeur).split()))


def vers_temperature(valeur):
    if valeur is None or (isinstance(valeur, float) and pd.isna(valeur)):
        return None
    texte = str(valeur).strip().replace(",", ".")
    if texte.upper() in {"", "NP", "N/A", "NA", "NONE", "-"}:
        return None
    try:
        return float(texte)
    except ValueError:
        return None


def nettoyer_temperatures(lignes):
    brut = pd.DataFrame(lignes)
    if brut.empty:
        return brut

    propre = pd.DataFrame()
    propre["station"] = brut["station"].map(vers_station)
    propre["annee"] = brut["annee"].astype(int)
    propre["mois"] = brut["mois"].astype(int)
    propre["mois_nom"] = propre["mois"].map(MOIS)
    propre["tmax_max"] = brut["tmax_max"].map(vers_temperature)
    propre["tmax_min"] = brut["tmax_min"].map(vers_temperature)
    propre["tmin_max"] = brut["tmin_max"].map(vers_temperature)
    propre["tmin_min"] = brut["tmin_min"].map(vers_temperature)
    propre["date_collecte"] = datetime.now().isoformat(timespec="seconds")

    propre = propre[propre["station"] != ""].copy()
    propre = propre.drop_duplicates(subset=["station", "annee", "mois"]).reset_index(drop=True)
    propre = propre.sort_values(["annee", "mois", "station"]).reset_index(drop=True)
    return propre
