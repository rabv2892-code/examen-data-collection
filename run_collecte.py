"""Collecte complète : scraping Selenium, nettoyage, CSV et base SQLite."""

import argparse

import pandas as pd

from cleaning.clean_autos import nettoyer_annonces
from cleaning.clean_books import nettoyer_livres
from config import DOSSIER_BRUT, DOSSIER_NETTOYE, PAGES_ANNONCES_MAX, assurer_dossiers
from database.db import compter, remplacer_annonces, remplacer_livres
from scraping.scrape_books import scraper_livres
from scraping.scrape_gaaraas import scraper_annonces


def sauver_csv(df, chemin):
    df.to_csv(chemin, index=False, encoding="utf-8-sig")
    print(f"CSV : {chemin} ({len(df)} lignes)")


def collecter_livres(nb_pages, headless):
    print("=== Livres : scraping Selenium ===")
    brut = scraper_livres(
        nb_pages=nb_pages,
        headless=headless,
        checkpoint=DOSSIER_BRUT / "livres_brutes.csv",
    )
    df_brut = pd.DataFrame(brut)
    sauver_csv(df_brut, DOSSIER_BRUT / "livres_brutes.csv")

    print("=== Livres : nettoyage ===")
    df = nettoyer_livres(brut)
    sauver_csv(df, DOSSIER_NETTOYE / "livres.csv")
    remplacer_livres(df)
    print(df[["prix", "note", "disponibilite", "type_produit"]].head(3).to_string(index=False))
    print("Valeurs manquantes :")
    print(df.isna().sum().to_string())
    return df


def collecter_annonces(nb_pages, headless):
    print("=== Annonces : scraping Selenium ===")
    brut = scraper_annonces(
        nb_pages=nb_pages,
        headless=headless,
        checkpoint=DOSSIER_BRUT / "annonces_brutes.csv",
        reprendre=nb_pages >= PAGES_ANNONCES_MAX,
    )
    df_brut = pd.DataFrame(brut)
    sauver_csv(df_brut, DOSSIER_BRUT / "annonces_brutes.csv")

    print("=== Annonces : nettoyage ===")
    df = nettoyer_annonces(brut)
    sauver_csv(df, DOSSIER_NETTOYE / "annonces.csv")
    remplacer_annonces(df)
    print(df[["marque", "modele", "annee", "prix", "boite_vitesses"]].head(5).to_string(index=False))
    print("Valeurs manquantes :")
    print(df.isna().sum().to_string())
    return df


def main():
    parser = argparse.ArgumentParser(description="Collecte Books to Scrape et Gaaraas")
    parser.add_argument(
        "--books-pages",
        type=int,
        default=0,
        help="Nombre de pages de livres. 0 = tout le catalogue.",
    )
    parser.add_argument(
        "--auto-pages",
        type=int,
        default=PAGES_ANNONCES_MAX,
        help="Nombre de pages d'annonces (le sujet demande 100).",
    )
    parser.add_argument("--headed", action="store_true", help="Afficher la fenêtre Chrome")
    parser.add_argument("--seulement", choices=["livres", "annonces", "tout"], default="tout")
    args = parser.parse_args()

    assurer_dossiers()
    headless = not args.headed
    pages_livres = None if args.books_pages == 0 else args.books_pages

    if args.seulement in {"livres", "tout"}:
        collecter_livres(pages_livres, headless)
    if args.seulement in {"annonces", "tout"}:
        collecter_annonces(args.auto_pages, headless)

    print("=== Base SQLite ===")
    print(compter())


if __name__ == "__main__":
    main()
