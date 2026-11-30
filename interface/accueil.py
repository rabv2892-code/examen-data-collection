"""Page d'accueil."""

import streamlit as st

from database.db import compter, lire_annonces, lire_livres, lire_temperatures
from interface.style import injecter_style

injecter_style()

st.title("Collecte de données")
st.markdown(
    "Application de scraping, de nettoyage et de visualisation. "
    "Les textes sont lus avec **Selenium**, nettoyés avec pandas, "
    "puis stockés dans une base **SQLite** (une table par source)."
)

try:
    totaux = compter()
    livres = lire_livres()
    annonces = lire_annonces()
    temperatures = lire_temperatures()
except Exception:
    totaux = {"livres": 0, "annonces": 0, "temperatures": 0}
    livres = None
    annonces = None
    temperatures = None

c1, c2, c3, c4 = st.columns(4)
c1.metric("Livres en base", totaux["livres"])
c2.metric("Annonces en base", totaux["annonces"])
c3.metric("Relevés de température", totaux.get("temperatures", 0))
if temperatures is not None and not temperatures.empty and temperatures["tmax_max"].notna().any():
    record = temperatures.loc[temperatures["tmax_max"].idxmax()]
    c4.metric("Plus forte Tmax", f"{record['tmax_max']:.1f} °C")
else:
    c4.metric("Plus forte Tmax", "—")

st.subheader("Sources")
col_a, col_b, col_c = st.columns(3)
with col_a:
    st.markdown(
        """
        <div class="bloc-source">
        <h3>Livres — Books to Scrape</h3>
        <p>Catalogue entier, de la page 1 à la dernière page.</p>
        <p>Titre, prix, disponibilité, nombre de produits sur la page,
        note, nombre d'avis, description, catégorie, taxe.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.link_button(
        "Ouvrir le catalogue",
        "https://books.toscrape.com/catalogue/page-1.html",
    )
with col_b:
    st.markdown(
        """
        <div class="bloc-source">
        <h3>Annonces — Gaaraas, Dakar auto</h3>
        <p>Pages demandées : 1 à 100. Le site s'arrête à la dernière page publiée.</p>
        <p>Marque, modèle, année, prix, kilométrage, boîte de vitesses, région.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.link_button(
        "Ouvrir les annonces",
        "https://www.gaaraas.com/fr/users/dakar-auto?page=1",
    )
with col_c:
    st.markdown(
        """
        <div class="bloc-source">
        <h3>Températures — bulletins mensuels</h3>
        <p>Onze bulletins de 2020 et 2021, réunis en une seule table.</p>
        <p>Station, année, mois, Tmax (max et min), Tmin (max et min).</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.subheader("Parcours")
st.markdown(
    """
    <div class="etape"><b>1. Scraping</b> — lancer Selenium sur plusieurs pages, puis enregistrer les données nettoyées.</div>
    <div class="etape"><b>2. Données brutes</b> — télécharger l'export non nettoyé de l'extension Web Scraper.</div>
    <div class="etape"><b>3. Tableaux de bord</b> — explorer les tables SQL des données nettoyées.</div>
    <div class="etape"><b>4. Évaluation</b> — ouvrir le formulaire Kobo et le formulaire Google.</div>
    """,
    unsafe_allow_html=True,
)

with st.expander("Tables SQL"):
    st.code(
        "SELECT COUNT(*) FROM livres;\n"
        "SELECT COUNT(*) FROM annonces_auto;\n"
        "SELECT COUNT(*) FROM temperatures;",
        language="sql",
    )
    st.caption(
        "Fichier de base : data/collecte.db — "
        f"{totaux['livres']} livres, {totaux['annonces']} annonces, "
        f"{totaux.get('temperatures', 0)} relevés de température."
    )
