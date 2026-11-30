"""Tableau de bord des temperatures nettoyées."""

import plotly.express as px
import streamlit as st

from cleaning.clean_temperatures import MOIS
from database.db import lire_temperatures
from interface.style import fig_propre, injecter_style

injecter_style()

st.title("Dashboard — températures")
st.caption(
    "Bulletins mensuels réunis en une seule table SQL `temperatures` : "
    "station, année, mois, maximum et minimum des températures maximales et minimales."
)

try:
    df = lire_temperatures()
except Exception as erreur:
    st.error("Impossible de lire la base.")
    st.exception(erreur)
    st.stop()

if df.empty:
    st.info("La table `temperatures` est vide. Lancez `python collecte_bulletins.py`.")
    st.stop()

df["periode"] = df["annee"].astype(str) + "-" + df["mois"].astype(int).astype(str).str.zfill(2)

f1, f2, f3 = st.columns(3)
annees = sorted(df["annee"].dropna().unique())
mois_presents = sorted(df["mois"].dropna().unique())
stations = sorted(df["station"].dropna().unique())
choix_annees = f1.multiselect("Année", annees, default=annees)
choix_mois = f2.multiselect(
    "Mois",
    mois_presents,
    default=mois_presents,
    format_func=lambda m: MOIS.get(int(m), str(m)),
)
choix_stations = f3.multiselect("Station", stations)

filtre = df[df["annee"].isin(choix_annees) & df["mois"].isin(choix_mois)].copy()
if choix_stations:
    filtre = filtre[filtre["station"].isin(choix_stations)]

if filtre.empty:
    st.warning("Aucun relevé ne correspond à ces filtres.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Relevés", len(filtre))
k2.metric("Stations", filtre["station"].nunique())
k3.metric(
    "Plus forte Tmax",
    f"{filtre['tmax_max'].max():.1f} °C" if filtre["tmax_max"].notna().any() else "—",
)
k4.metric(
    "Plus faible Tmin",
    f"{filtre['tmin_min'].min():.1f} °C" if filtre["tmin_min"].notna().any() else "—",
)

courbe = filtre.dropna(subset=["tmax_max"])
if not courbe.empty:
    fig = px.line(
        courbe.sort_values("periode"),
        x="periode",
        y="tmax_max",
        color="station",
        markers=True,
    )
    fig.update_layout(legend_title_text="Station", height=480)
    st.plotly_chart(fig_propre(fig, "Température maximale du mois (°C)"), width="stretch")

gauche, droite = st.columns(2)
with gauche:
    moyennes = (
        filtre.groupby("station", as_index=False)["tmax_max"]
        .mean()
        .dropna()
        .sort_values("tmax_max", ascending=False)
        .head(12)
    )
    fig = px.bar(moyennes, x="tmax_max", y="station", orientation="h", color_discrete_sequence=["#c47b2b"])
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig_propre(fig, "Tmax moyenne par station"), width="stretch")
with droite:
    froids = (
        filtre.groupby("station", as_index=False)["tmin_min"]
        .min()
        .dropna()
        .sort_values("tmin_min")
        .head(12)
    )
    fig = px.bar(froids, x="tmin_min", y="station", orientation="h", color_discrete_sequence=["#1f4e79"])
    fig.update_layout(yaxis={"categoryorder": "total descending"})
    st.plotly_chart(fig_propre(fig, "Tmin la plus basse par station"), width="stretch")

st.subheader("Table unique nettoyée")
colonnes = ["station", "annee", "mois_nom", "tmax_max", "tmax_min", "tmin_max", "tmin_min"]
affichage = filtre[colonnes].rename(
    columns={
        "mois_nom": "mois",
        "tmax_max": "Tmax max",
        "tmax_min": "Tmax min",
        "tmin_max": "Tmin max",
        "tmin_min": "Tmin min",
    }
)
st.dataframe(affichage, width="stretch", hide_index=True)
st.download_button(
    "Télécharger le tableau nettoyé",
    data=affichage.to_csv(index=False).encode("utf-8-sig"),
    file_name="temperatures_nettoyees.csv",
    mime="text/csv",
)
