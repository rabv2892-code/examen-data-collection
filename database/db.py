"""Deux tables SQL : une par source de données."""

import sqlite3

import pandas as pd

from config import CHEMIN_BASE, assurer_dossiers

SCHEMA = """
CREATE TABLE IF NOT EXISTS livres (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titre TEXT NOT NULL,
    prix REAL,
    disponibilite TEXT,
    nombre_produits INTEGER,
    note INTEGER,
    nombre_reviews INTEGER,
    description TEXT,
    type_produit TEXT,
    tax REAL,
    url TEXT UNIQUE,
    page INTEGER,
    date_collecte TEXT
);

CREATE TABLE IF NOT EXISTS temperatures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    station TEXT NOT NULL,
    annee INTEGER NOT NULL,
    mois INTEGER NOT NULL,
    mois_nom TEXT,
    tmax_max REAL,
    tmax_min REAL,
    tmin_max REAL,
    tmin_min REAL,
    date_collecte TEXT,
    UNIQUE(station, annee, mois)
);

CREATE TABLE IF NOT EXISTS annonces_auto (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    marque TEXT,
    modele TEXT,
    annee INTEGER,
    prix REAL,
    kilometrage INTEGER,
    boite_vitesses TEXT,
    region TEXT,
    titre TEXT,
    url TEXT UNIQUE,
    page INTEGER,
    date_collecte TEXT
);
"""

COLONNES_LIVRES = [
    "titre",
    "prix",
    "disponibilite",
    "nombre_produits",
    "note",
    "nombre_reviews",
    "description",
    "type_produit",
    "tax",
    "url",
    "page",
    "date_collecte",
]

COLONNES_TEMPERATURES = [
    "station",
    "annee",
    "mois",
    "mois_nom",
    "tmax_max",
    "tmax_min",
    "tmin_max",
    "tmin_min",
    "date_collecte",
]

COLONNES_ANNONCES = [
    "marque",
    "modele",
    "annee",
    "prix",
    "kilometrage",
    "boite_vitesses",
    "region",
    "titre",
    "url",
    "page",
    "date_collecte",
]


def connexion():
    assurer_dossiers()
    conn = sqlite3.connect(CHEMIN_BASE)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def _valeur(row, colonne):
    valeur = row[colonne] if colonne in row else None
    if valeur is None or (isinstance(valeur, float) and pd.isna(valeur)):
        return None
    if colonne in {"nombre_produits", "note", "nombre_reviews", "page", "annee", "kilometrage", "mois"}:
        return int(valeur)
    return valeur


def remplacer_livres(df):
    with connexion() as conn:
        conn.execute("DELETE FROM livres")
        _inserer_livres(conn, df)


def remplacer_annonces(df):
    with connexion() as conn:
        conn.execute("DELETE FROM annonces_auto")
        _inserer_annonces(conn, df)


def ajouter_livres(df):
    """Ajoute ou met à jour les livres déjà présents (même URL)."""
    with connexion() as conn:
        _inserer_livres(conn, df, remplacer_si_existe=True)


def ajouter_annonces(df):
    with connexion() as conn:
        _inserer_annonces(conn, df, remplacer_si_existe=True)


def _inserer_livres(conn, df, remplacer_si_existe=False):
    if df is None or df.empty:
        return 0
    sql = f"""
        INSERT INTO livres ({", ".join(COLONNES_LIVRES)})
        VALUES ({", ".join("?" for _ in COLONNES_LIVRES)})
    """
    if remplacer_si_existe:
        sql += """
            ON CONFLICT(url) DO UPDATE SET
                titre = excluded.titre,
                prix = excluded.prix,
                disponibilite = excluded.disponibilite,
                nombre_produits = excluded.nombre_produits,
                note = excluded.note,
                nombre_reviews = excluded.nombre_reviews,
                description = excluded.description,
                type_produit = excluded.type_produit,
                tax = excluded.tax,
                page = excluded.page,
                date_collecte = excluded.date_collecte
        """
    lignes = [tuple(_valeur(row, col) for col in COLONNES_LIVRES) for _, row in df.iterrows()]
    conn.executemany(sql, lignes)
    return len(lignes)


def _inserer_annonces(conn, df, remplacer_si_existe=False):
    if df is None or df.empty:
        return 0
    sql = f"""
        INSERT INTO annonces_auto ({", ".join(COLONNES_ANNONCES)})
        VALUES ({", ".join("?" for _ in COLONNES_ANNONCES)})
    """
    if remplacer_si_existe:
        sql += """
            ON CONFLICT(url) DO UPDATE SET
                marque = excluded.marque,
                modele = excluded.modele,
                annee = excluded.annee,
                prix = excluded.prix,
                kilometrage = excluded.kilometrage,
                boite_vitesses = excluded.boite_vitesses,
                region = excluded.region,
                titre = excluded.titre,
                page = excluded.page,
                date_collecte = excluded.date_collecte
        """
    lignes = [tuple(_valeur(row, col) for col in COLONNES_ANNONCES) for _, row in df.iterrows()]
    conn.executemany(sql, lignes)
    return len(lignes)


def remplacer_temperatures(df):
    with connexion() as conn:
        conn.execute("DELETE FROM temperatures")
        if df is None or df.empty:
            return 0
        sql = f"""
            INSERT INTO temperatures ({", ".join(COLONNES_TEMPERATURES)})
            VALUES ({", ".join("?" for _ in COLONNES_TEMPERATURES)})
        """
        lignes = [tuple(_valeur(row, col) for col in COLONNES_TEMPERATURES) for _, row in df.iterrows()]
        conn.executemany(sql, lignes)
        return len(lignes)


def lire_temperatures():
    with connexion() as conn:
        return pd.read_sql_query(
            "SELECT * FROM temperatures ORDER BY annee, mois, station",
            conn,
        )


def lire_livres():
    with connexion() as conn:
        return pd.read_sql_query(
            "SELECT * FROM livres ORDER BY page, titre",
            conn,
        )


def lire_annonces():
    with connexion() as conn:
        return pd.read_sql_query(
            "SELECT * FROM annonces_auto ORDER BY page, marque, modele",
            conn,
        )


def compter():
    with connexion() as conn:
        livres = conn.execute("SELECT COUNT(*) FROM livres").fetchone()[0]
        annonces = conn.execute("SELECT COUNT(*) FROM annonces_auto").fetchone()[0]
        temperatures = conn.execute("SELECT COUNT(*) FROM temperatures").fetchone()[0]
    return {"livres": livres, "annonces": annonces, "temperatures": temperatures}
