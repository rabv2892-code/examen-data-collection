"""Chemins, adresses des sources et liens des formulaires."""

import json
import os
from pathlib import Path

RACINE = Path(__file__).resolve().parent
DOSSIER_DATA = RACINE / "data"
DOSSIER_BRUT = DOSSIER_DATA / "brut"
DOSSIER_NETTOYE = DOSSIER_DATA / "nettoye"
DOSSIER_WEBSCRAPER = DOSSIER_DATA / "webscraper"
CHEMIN_BASE = DOSSIER_DATA / "collecte.db"
CHEMIN_LIENS = DOSSIER_DATA / "liens_formulaires.json"

URL_LIVRES = "https://books.toscrape.com/catalogue/page-{page}.html"
URL_ANNONCES = "https://www.gaaraas.com/fr/users/dakar-auto?page={page}"

# Le sujet demande 100 pages. Le site s'arrête avant s'il n'y en a pas autant.
PAGES_ANNONCES_MAX = 100

FICHIER_XLSFORM = RACINE / "forms" / "evaluation_application_web.xlsx"


def assurer_dossiers():
    for dossier in (DOSSIER_DATA, DOSSIER_BRUT, DOSSIER_NETTOYE, DOSSIER_WEBSCRAPER):
        dossier.mkdir(parents=True, exist_ok=True)


def _lire_fichier_liens():
    if not CHEMIN_LIENS.exists():
        return {}
    try:
        return json.loads(CHEMIN_LIENS.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def enregistrer_liens(kobo="", google=""):
    assurer_dossiers()
    actuel = _lire_fichier_liens()
    if kobo is not None:
        actuel["KOBO_FORM_URL"] = kobo.strip()
    if google is not None:
        actuel["GOOGLE_FORM_URL"] = google.strip()
    CHEMIN_LIENS.write_text(
        json.dumps(actuel, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def lien_formulaire(cle):
    """Priorité : variable d'environnement, puis fichier local, puis vide."""
    valeur = os.getenv(cle, "").strip()
    if valeur:
        return valeur
    return _lire_fichier_liens().get(cle, "").strip()
