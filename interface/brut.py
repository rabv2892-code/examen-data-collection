"""Téléchargement des données brutes de l'extension Web Scraper."""

from pathlib import Path

import pandas as pd
import streamlit as st

from config import DOSSIER_BRUT, DOSSIER_WEBSCRAPER, RACINE, assurer_dossiers
from interface.style import injecter_style

injecter_style()
assurer_dossiers()

st.title("Données brutes")
st.markdown(
    "Ces fichiers ne sont pas nettoyés : les prix, les notes et les titres "
    "restent tels que le site les affiche. "
    "Ils correspondent à l'export de l'extension Chrome **Web Scraper**."
)

FICHIERS = {
    "Livres": DOSSIER_WEBSCRAPER / "livres_webscraper.csv",
    "Annonces auto": DOSSIER_WEBSCRAPER / "annonces_webscraper.csv",
}
SECOURS = {
    "Livres": DOSSIER_BRUT / "livres_brutes.csv",
    "Annonces auto": DOSSIER_BRUT / "annonces_brutes.csv",
}


def charger_tableau(nom):
    principal = FICHIERS[nom]
    if principal.exists() and principal.stat().st_size > 0:
        return pd.read_csv(principal), principal, "Export Web Scraper"
    secours = SECOURS[nom]
    if secours.exists() and secours.stat().st_size > 0:
        return pd.read_csv(secours), secours, "Textes bruts Selenium, en attente de l'export Web Scraper"
    return pd.DataFrame(), None, ""


nom = st.radio("Source", list(FICHIERS), horizontal=True)
fichier_importe = st.file_uploader(
    "Importer le CSV exporté par Web Scraper",
    type=["csv"],
    help="Dans l'extension : Sitemap > Export data as CSV.",
)

if fichier_importe is not None:
    destination = FICHIERS[nom]
    destination.write_bytes(fichier_importe.getvalue())
    st.success(f"Fichier enregistré : {destination.name}")

df, chemin, origine = charger_tableau(nom)
if df.empty:
    st.info("Aucun fichier brut pour cette source.")
else:
    st.caption(f"{origine} — {len(df)} lignes — {chemin.name}")
    st.dataframe(df.head(50), width="stretch", hide_index=True)
    st.download_button(
        "Télécharger les données brutes (non nettoyées)",
        data=chemin.read_bytes(),
        file_name=chemin.name,
        mime="text/csv",
        type="primary",
    )

with st.expander("Comment obtenir l'export Web Scraper"):
    st.markdown(
        """
        1. Installer l'extension Chrome [Web Scraper](https://www.webscraper.io/).
        2. Ouvrir les outils de développement, onglet **Web Scraper**.
        3. **Create new sitemap**, puis **Import sitemap** et choisir le fichier JSON :
           `webscraper/books_sitemap.json` ou `webscraper/gaaraas_sitemap.json`.
        4. Lancer **Scrape** sur toutes les pages. Ne pas modifier les textes.
        5. **Export data as CSV**, puis importer ce CSV ci-dessus.
        """
    )
    for chemin_json in sorted((RACINE / "webscraper").glob("*.json")):
        st.download_button(
            f"Télécharger {chemin_json.name}",
            data=chemin_json.read_bytes(),
            file_name=chemin_json.name,
            mime="application/json",
            key=chemin_json.name,
        )
