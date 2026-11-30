"""Tableau de bord des annonces auto nettoyées."""

import plotly.express as px
import streamlit as st

from database.db import lire_annonces
from interface.style import COLONNES_ANNONCES_SUJET, fig_propre, injecter_style

injecter_style()

st.title("Dashboard — annonces auto")
st.caption(
    "Données nettoyées issues du scraping Selenium de Gaaraas (Dakar auto), "
    "lues dans la table SQL `annonces_auto`."
)

try:
    df = lire_annonces()
except Exception as erreur:
    st.error("Impossible de lire la base.")
    st.exception(erreur)
    st.stop()

if df.empty:
    st.info("La table `annonces_auto` est vide. Lancez une collecte avant d'ouvrir ce dashboard.")
    st.stop()

marques = sorted(df["marque"].dropna().unique())
f1, f2, f3 = st.columns(3)
choix_marques = f1.multiselect("Marque", marques)
boites = ["Toutes"] + sorted(df["boite_vitesses"].dropna().unique())
choix_boite = f2.selectbox("Boîte de vitesses", boites)
annees = df["annee"].dropna()
if not annees.empty:
    annee_min, annee_max = int(annees.min()), int(annees.max())
    if annee_min == annee_max:
        annee_max += 1
    fourchette = f3.slider("Année", annee_min, annee_max, (annee_min, annee_max))
else:
    fourchette = None

filtre = df.copy()
if choix_marques:
    filtre = filtre[filtre["marque"].isin(choix_marques)]
if choix_boite != "Toutes":
    filtre = filtre[filtre["boite_vitesses"] == choix_boite]
if fourchette is not None:
    filtre = filtre[filtre["annee"].between(fourchette[0], fourchette[1]) | filtre["annee"].isna()]

if filtre.empty:
    st.warning("Aucune annonce ne correspond à ces filtres.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Annonces", len(filtre))
k2.metric("Prix moyen", f"{filtre['prix'].mean():,.0f} F CFA" if filtre["prix"].notna().any() else "—")
km = filtre["kilometrage"].dropna()
k3.metric("Kilométrage médian", f"{km.median():,.0f} km" if not km.empty else "—")
k4.metric("Régions", filtre["region"].nunique())

gauche, droite = st.columns(2)
with gauche:
    top = filtre["marque"].value_counts().head(12).rename_axis("marque").reset_index(name="effectif")
    fig = px.bar(top, x="effectif", y="marque", orientation="h", color_discrete_sequence=["#1f4e79"])
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_propre(fig, "Annonces par marque"), width="stretch")
with droite:
    boite = filtre["boite_vitesses"].fillna("Non renseignée").value_counts().rename_axis("boite").reset_index(name="effectif")
    fig = px.pie(boite, names="boite", values="effectif", color_discrete_sequence=["#1f4e79", "#c47b2b", "#7d8b99"])
    st.plotly_chart(fig_propre(fig, "Type de boîte"), width="stretch")

nuage = filtre.dropna(subset=["kilometrage", "prix"])
if not nuage.empty:
    fig = px.scatter(
        nuage,
        x="kilometrage",
        y="prix",
        color="boite_vitesses",
        hover_data=["marque", "modele", "annee"],
        color_discrete_sequence=["#1f4e79", "#c47b2b"],
    )
    st.plotly_chart(fig_propre(fig, "Prix selon le kilométrage"), width="stretch")

annees_df = filtre.dropna(subset=["annee"])
if not annees_df.empty:
    fig = px.histogram(annees_df, x="annee", color_discrete_sequence=["#2f6f4e"])
    st.plotly_chart(fig_propre(fig, "Répartition par année"), width="stretch")

st.subheader("Table des variables demandées")
st.dataframe(filtre[COLONNES_ANNONCES_SUJET], width="stretch", hide_index=True)
st.download_button(
    "Télécharger le tableau filtré",
    data=filtre[COLONNES_ANNONCES_SUJET].to_csv(index=False).encode("utf-8-sig"),
    file_name="annonces_nettoyees.csv",
    mime="text/csv",
)
