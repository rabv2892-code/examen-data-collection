"""Tableau de bord des livres nettoyés."""

import pandas as pd
import plotly.express as px
import streamlit as st

from database.db import lire_livres
from interface.style import COLONNES_LIVRES_SUJET, fig_propre, injecter_style

injecter_style()

st.title("Dashboard — livres")
st.caption("Données nettoyées issues du scraping Selenium, lues dans la table SQL `livres`.")

try:
    df = lire_livres()
except Exception as erreur:
    st.error("Impossible de lire la base.")
    st.exception(erreur)
    st.stop()

if df.empty:
    st.info("La table `livres` est vide. Lancez une collecte avant d'ouvrir ce dashboard.")
    st.stop()

categories = sorted(df["type_produit"].dropna().unique())
with st.container():
    f1, f2, f3 = st.columns(3)
    choix_cat = f1.multiselect("Catégorie", categories, default=[])
    choix_dispo = f2.multiselect(
        "Disponibilité",
        sorted(df["disponibilite"].dropna().unique()),
        default=[],
    )
    prix_min = float(df["prix"].min())
    prix_max = float(df["prix"].max())
    if prix_min == prix_max:
        fourchette = (prix_min, prix_max)
        f3.caption(f"Prix unique : {prix_min:.2f} £")
    else:
        fourchette = f3.slider("Prix (£)", prix_min, prix_max, (prix_min, prix_max))

filtre = df.copy()
if choix_cat:
    filtre = filtre[filtre["type_produit"].isin(choix_cat)]
if choix_dispo:
    filtre = filtre[filtre["disponibilite"].isin(choix_dispo)]
filtre = filtre[filtre["prix"].between(fourchette[0], fourchette[1])]

if filtre.empty:
    st.warning("Aucun livre ne correspond à ces filtres.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Livres", len(filtre))
k2.metric("Prix moyen", f"{filtre['prix'].mean():.2f} £")
k3.metric("Note moyenne", f"{filtre['note'].mean():.2f} / 5")
part_stock = (filtre["disponibilite"] == "En stock").mean() * 100
k4.metric("En stock", f"{part_stock:.0f} %")

gauche, droite = st.columns(2)
with gauche:
    fig = px.histogram(filtre, x="prix", nbins=30, color_discrete_sequence=["#1f4e79"])
    fig.update_traces(name="Livres")
    st.plotly_chart(fig_propre(fig, "Distribution des prix"), width="stretch")
with droite:
    compte_notes = filtre["note"].value_counts().sort_index().reset_index()
    compte_notes.columns = ["note", "effectif"]
    fig = px.bar(compte_notes, x="note", y="effectif", color_discrete_sequence=["#1f4e79"])
    st.plotly_chart(fig_propre(fig, "Répartition des notes"), width="stretch")

gauche, droite = st.columns(2)
with gauche:
    top = (
        filtre["type_produit"]
        .value_counts()
        .head(12)
        .rename_axis("categorie")
        .reset_index(name="effectif")
    )
    fig = px.bar(top, x="effectif", y="categorie", orientation="h", color_discrete_sequence=["#2f6f4e"])
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_propre(fig, "Livres par catégorie"), width="stretch")
with droite:
    dispo = filtre["disponibilite"].value_counts().rename_axis("disponibilite").reset_index(name="effectif")
    fig = px.pie(dispo, names="disponibilite", values="effectif", color_discrete_sequence=["#1f4e79", "#c47b2b"])
    st.plotly_chart(fig_propre(fig, "Disponibilité"), width="stretch")

prix_cat = (
    filtre.groupby("type_produit", as_index=False)["prix"]
    .mean()
    .sort_values("prix", ascending=False)
    .head(12)
)
fig = px.bar(prix_cat, x="type_produit", y="prix", color_discrete_sequence=["#1f4e79"])
st.plotly_chart(fig_propre(fig, "Prix moyen par catégorie (£)"), width="stretch")

st.subheader("Table des variables demandées")
st.dataframe(filtre[COLONNES_LIVRES_SUJET], width="stretch", hide_index=True)
st.download_button(
    "Télécharger le tableau filtré",
    data=filtre[COLONNES_LIVRES_SUJET].to_csv(index=False).encode("utf-8-sig"),
    file_name="livres_nettoyes.csv",
    mime="text/csv",
)
