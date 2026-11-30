"""Scraping multi-pages depuis l'application."""

import pandas as pd
import streamlit as st

from cleaning.clean_autos import nettoyer_annonces
from cleaning.clean_books import nettoyer_livres
from config import DOSSIER_BRUT, DOSSIER_NETTOYE, assurer_dossiers
from database.db import ajouter_annonces, ajouter_livres
from interface.style import COLONNES_ANNONCES_SUJET, COLONNES_LIVRES_SUJET, injecter_style
from scraping.scrape_books import scraper_livres
from scraping.scrape_gaaraas import scraper_annonces

injecter_style()
assurer_dossiers()

st.title("Scraping")
st.markdown(
    "Le navigateur est piloté par Selenium. "
    "Choisissez une source et un nombre de pages : les textes bruts sont affichés, "
    "puis les lignes nettoyées sont ajoutées à la base."
)

source = st.radio(
    "Source",
    ["Livres (Books to Scrape)", "Annonces auto (Gaaraas)"],
    horizontal=True,
)
est_livres = source.startswith("Livres")
plafond = 50 if est_livres else 100
nb_pages = st.slider("Nombre de pages", min_value=1, max_value=plafond, value=1)
headless = st.checkbox("Navigateur invisible", value=True)

st.caption(
    "Le catalogue de livres compte 50 pages et chaque livre a une page de détail : "
    "prévoyez environ une minute pour deux pages. "
    "La collecte complète se lance aussi avec `python run_collecte.py`."
)

if st.button("Lancer le scraping", type="primary"):
    barre = st.progress(0, text="Ouverture du navigateur...")

    def avancer(page, total_lignes):
        fraction = min(page / nb_pages, 1.0)
        barre.progress(fraction, text=f"Page {page}/{nb_pages} — {total_lignes} lignes lues")

    try:
        if est_livres:
            brut = scraper_livres(nb_pages=nb_pages, headless=headless, progress=avancer)
            df_brut = pd.DataFrame(brut)
            df_propre = nettoyer_livres(brut)
            if not df_propre.empty:
                ajouter_livres(df_propre)
                df_brut.to_csv(DOSSIER_BRUT / "livres_brutes_app.csv", index=False, encoding="utf-8-sig")
                df_propre.to_csv(DOSSIER_NETTOYE / "livres_app.csv", index=False, encoding="utf-8-sig")
        else:
            brut = scraper_annonces(nb_pages=nb_pages, headless=headless, progress=avancer)
            df_brut = pd.DataFrame(brut)
            df_propre = nettoyer_annonces(brut)
            if not df_propre.empty:
                ajouter_annonces(df_propre)
                df_brut.to_csv(DOSSIER_BRUT / "annonces_brutes_app.csv", index=False, encoding="utf-8-sig")
                df_propre.to_csv(DOSSIER_NETTOYE / "annonces_app.csv", index=False, encoding="utf-8-sig")
        barre.progress(1.0, text="Terminé")
        st.session_state["scrape_brut"] = df_brut
        st.session_state["scrape_propre"] = df_propre
        st.session_state["scrape_livres"] = est_livres
        st.cache_data.clear()
    except Exception as erreur:
        barre.empty()
        st.error(
            "Le scraping n'a pas abouti. Chrome doit être installé sur la machine "
            "qui exécute l'application."
        )
        st.exception(erreur)

if "scrape_propre" in st.session_state:
    df_brut = st.session_state["scrape_brut"]
    df_propre = st.session_state["scrape_propre"]
    st.success(f"{len(df_propre)} lignes nettoyées enregistrées dans la base.")
    colonnes = COLONNES_LIVRES_SUJET if st.session_state.get("scrape_livres") else COLONNES_ANNONCES_SUJET
    onglet_brut, onglet_propre = st.tabs(["Textes bruts", "Données nettoyées"])
    with onglet_brut:
        st.dataframe(df_brut, width="stretch", hide_index=True)
    with onglet_propre:
        presentes = [c for c in colonnes if c in df_propre.columns]
        st.dataframe(df_propre[presentes], width="stretch", hide_index=True)
