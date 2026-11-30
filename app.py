"""Application Streamlit — examen Data Collection."""

import streamlit as st

from interface.style import injecter_style

st.set_page_config(
    page_title="Collecte de données",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)
injecter_style()

pages = [
    st.Page("interface/accueil.py", title="Accueil", icon="🏠", default=True),
    st.Page("interface/scraping.py", title="Scraping", icon="🔎"),
    st.Page("interface/brut.py", title="Données brutes", icon="📥"),
    st.Page("interface/dashboard_livres.py", title="Dashboard livres", icon="📚"),
    st.Page("interface/dashboard_autos.py", title="Dashboard annonces", icon="🚗"),
    st.Page("interface/dashboard_temperatures.py", title="Dashboard températures", icon="🌡️"),
    st.Page("interface/evaluation.py", title="Évaluation", icon="📝"),
]

st.sidebar.markdown("**Examen — Data Collection**")
st.sidebar.caption("Selenium · nettoyage · SQLite · Streamlit")

st.navigation(pages).run()
