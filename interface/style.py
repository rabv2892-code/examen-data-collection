"""Styles et petits affichages communs de l'application."""

import streamlit as st

CSS = """
<style>
.stApp {
    background: #f4f6f8;
}
h1, h2, h3 {
    color: #16324f;
    letter-spacing: -0.02em;
}
div[data-testid="stMetric"] {
    background: #ffffff;
    border: 1px solid #e3e8ee;
    border-radius: 12px;
    padding: 14px 16px 8px 16px;
}
div[data-testid="stMetric"] label {
    color: #5c6b7a;
}
.bloc-source {
    background: #ffffff;
    border: 1px solid #e3e8ee;
    border-radius: 14px;
    padding: 18px 20px 8px 20px;
    min-height: 180px;
}
.etape {
    background: #ffffff;
    border-left: 4px solid #1f4e79;
    border-radius: 8px;
    padding: 10px 14px;
    margin-bottom: 8px;
}
</style>
"""


def injecter_style():
    st.markdown(CSS, unsafe_allow_html=True)


def fig_propre(fig, titre):
    fig.update_layout(
        title=titre,
        template="simple_white",
        margin=dict(l=8, r=8, t=48, b=8),
        title_font_size=16,
        title_font_color="#16324f",
        paper_bgcolor="white",
        plot_bgcolor="white",
        legend_title_text="",
    )
    return fig


COLONNES_LIVRES_SUJET = [
    "titre",
    "prix",
    "disponibilite",
    "nombre_produits",
    "note",
    "nombre_reviews",
    "description",
    "type_produit",
    "tax",
]

COLONNES_ANNONCES_SUJET = [
    "marque",
    "modele",
    "annee",
    "prix",
    "kilometrage",
    "boite_vitesses",
    "region",
]
