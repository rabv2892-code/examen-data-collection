"""
Scraping du catalogue Books to Scrape avec Selenium uniquement.

Aucune bibliothèque d'analyse HTML (BeautifulSoup, lxml) n'est utilisée :
les balises sont lues avec find_element / find_elements.
Les textes sont conservés tels qu'ils apparaissent sur le site.
Le nettoyage est fait ensuite dans cleaning/clean_books.py.
"""

import time
from pathlib import Path

import pandas as pd
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import URL_LIVRES
from scraping.driver import creer_driver


def _texte(element, selecteur):
    try:
        return " ".join(element.find_element(By.CSS_SELECTOR, selecteur).text.split())
    except NoSuchElementException:
        return ""


def extraire_livre_liste(article):
    """Lit les champs visibles sur la carte d'un livre, sans les transformer."""
    lien = article.find_element(By.CSS_SELECTOR, "h3 a")
    classes_note = article.find_element(By.CSS_SELECTOR, "p.star-rating").get_attribute("class")
    note = classes_note.replace("star-rating", "").strip()
    return {
        "titre": lien.get_attribute("title") or lien.text,
        "prix": _texte(article, "p.price_color"),
        "disponibilite": _texte(article, "p.availability"),
        "note": note,
        "url": lien.get_attribute("href"),
    }


def extraire_livre_detail(driver, fiche):
    """Complète la fiche avec la page du livre : description, catégorie, tax, avis."""
    driver.get(fiche["url"])
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div.product_main, table"))
    )

    descriptions = driver.find_elements(By.CSS_SELECTOR, "#product_description + p")
    fiche["description"] = descriptions[0].text.strip() if descriptions else ""

    fils = driver.find_elements(By.CSS_SELECTOR, "ul.breadcrumb li")
    # Fil d'Ariane : Accueil / Books / catégorie / titre
    if len(fils) >= 3:
        fiche["type_produit"] = " ".join(fils[2].text.split())
    else:
        fiche["type_produit"] = ""

    fiche["tax"] = ""
    fiche["nombre_reviews"] = ""
    for ligne in driver.find_elements(By.CSS_SELECTOR, "table tr"):
        try:
            libelle = ligne.find_element(By.TAG_NAME, "th").text.strip()
            valeur = ligne.find_element(By.TAG_NAME, "td").text.strip()
        except NoSuchElementException:
            continue
        if libelle == "Tax":
            fiche["tax"] = valeur
        elif libelle == "Number of reviews":
            fiche["nombre_reviews"] = valeur
        elif libelle == "Product Type" and not fiche["type_produit"]:
            fiche["type_produit"] = valeur
    return fiche


def scraper_livres(nb_pages=None, headless=True, progress=None, checkpoint=None):
    """
    Parcourt le catalogue à partir de la page 1 jusqu'à la dernière page,
    ou jusqu'à nb_pages si une limite est demandée par l'application.
    Si checkpoint pointe vers un CSV déjà commencé, la collecte reprend
    à la page suivante.
    """
    resultats = []
    page = 1
    if checkpoint and nb_pages is None and Path(checkpoint).exists():
        ancien = pd.read_csv(checkpoint)
        if not ancien.empty and "page" in ancien.columns:
            resultats = ancien.to_dict("records")
            page = int(ancien["page"].max()) + 1
            print(f"Livres — reprise à la page {page} ({len(resultats)} déjà collectés)", flush=True)

    driver = creer_driver(headless=headless)
    try:
        while True:
            if nb_pages is not None and page > nb_pages:
                break

            driver.get(URL_LIVRES.format(page=page))
            try:
                WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "product_pod"))
                )
            except TimeoutException:
                break

            articles = driver.find_elements(By.CLASS_NAME, "product_pod")
            if not articles:
                break

            try:
                resultats_page = " ".join(
                    driver.find_element(By.CSS_SELECTOR, "form.form-horizontal").text.split()
                )
            except NoSuchElementException:
                resultats_page = str(len(articles))

            a_une_suite = len(driver.find_elements(By.CSS_SELECTOR, "li.next a")) > 0
            fiches = []
            for article in articles:
                fiche = extraire_livre_liste(article)
                fiche["nombre_produits"] = resultats_page
                fiche["page"] = page
                fiches.append(fiche)

            for fiche in fiches:
                try:
                    extraire_livre_detail(driver, fiche)
                except TimeoutException:
                    fiche["description"] = ""
                    fiche["type_produit"] = ""
                    fiche["tax"] = ""
                    fiche["nombre_reviews"] = ""
                resultats.append(fiche)

            if checkpoint:
                pd.DataFrame(resultats).to_csv(checkpoint, index=False, encoding="utf-8-sig")
            if progress is not None:
                progress(page, len(resultats))
            print(f"Livres — page {page} : {len(fiches)} ouvrages (total {len(resultats)})", flush=True)

            if not a_une_suite:
                break
            page += 1
            time.sleep(0.15)
    finally:
        driver.quit()
    return resultats
