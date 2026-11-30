"""
Scraping des annonces Gaaraas (Dakar auto) avec Selenium uniquement.

Même démarche que pour les livres : la liste donne les liens, puis chaque
fiche est ouverte. Année, prix, kilométrage, boîte et région sont lus
tels qu'ils sont affichés. Marque et modèle sont séparés au nettoyage.
"""

import time
from pathlib import Path

import pandas as pd
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import PAGES_ANNONCES_MAX, URL_ANNONCES
from scraping.driver import creer_driver


def _texte(element, selecteur):
    try:
        return " ".join(element.find_element(By.CSS_SELECTOR, selecteur).text.split())
    except NoSuchElementException:
        return ""


def extraire_carte(carte, page):
    """Valeurs de repli, lues sur la liste si la fiche ne s'ouvre pas."""
    titre_el = carte.find_element(By.CSS_SELECTOR, "h4")
    titre = titre_el.get_attribute("title") or titre_el.text
    return {
        "titre": " ".join(titre.split()),
        "annee": "",
        "prix": _texte(carte, ".ad-vehicle-price .value"),
        "kilometrage": _texte(carte, ".ad-vehicle-mileage .value"),
        "boite_vitesses": _texte(carte, ".transmission"),
        "region": _texte(carte, ".location"),
        "url": carte.get_attribute("href"),
        "page": page,
    }


def _proprietes(driver):
    trouvees = {}
    for bloc in driver.find_elements(By.CSS_SELECTOR, "div.prop"):
        spans = bloc.find_elements(By.TAG_NAME, "span")
        if len(spans) < 2:
            continue
        nom = (spans[0].get_attribute("title") or spans[0].text or "").strip().lower()
        valeur = (spans[1].get_attribute("title") or spans[1].text or "").strip()
        trouvees[nom] = valeur
    return trouvees


def extraire_fiche(driver, fiche):
    """Complète l'annonce avec les champs affichés sur sa page."""
    driver.get(fiche["url"])
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".ad-title h2, div.prop"))
    )
    try:
        fiche["titre"] = " ".join(driver.find_element(By.CSS_SELECTOR, ".ad-title h2").text.split())
    except NoSuchElementException:
        pass
    try:
        fiche["region"] = " ".join(driver.find_element(By.CSS_SELECTOR, ".ad-title a").text.split())
    except NoSuchElementException:
        pass
    for element in driver.find_elements(By.CSS_SELECTOR, ".ad-price .price-wrap"):
        texte = " ".join((element.get_attribute("textContent") or "").split())
        if texte:
            fiche["prix"] = texte
            break

    props = _proprietes(driver)
    for nom, valeur in props.items():
        if "boîte" in nom or "boite" in nom:
            fiche["boite_vitesses"] = valeur
        elif "kilom" in nom:
            fiche["kilometrage"] = valeur
        elif "année" in nom or nom == "annee":
            fiche["annee"] = valeur
    return fiche


def scraper_annonces(nb_pages=PAGES_ANNONCES_MAX, headless=True, progress=None, checkpoint=None, reprendre=False):
    """
    Parcourt les pages 1 à nb_pages (100 dans le sujet), puis ouvre chaque annonce.
    S'arrête quand le site n'a plus de page suivante.
    """
    if nb_pages is None:
        nb_pages = PAGES_ANNONCES_MAX

    resultats = []
    deja_vues = set()
    page_depart = 1
    if reprendre and checkpoint and Path(checkpoint).exists():
        ancien = pd.read_csv(checkpoint)
        if not ancien.empty and "annee" in ancien.columns and "page" in ancien.columns:
            resultats = ancien.to_dict("records")
            deja_vues = set(ancien["url"].dropna().astype(str))
            page_depart = int(ancien["page"].max()) + 1
            print(
                f"Annonces — reprise à la page {page_depart} ({len(resultats)} déjà collectées)",
                flush=True,
            )

    driver = creer_driver(headless=headless)
    try:
        for page in range(page_depart, nb_pages + 1):
            driver.get(URL_ANNONCES.format(page=page))
            try:
                WebDriverWait(driver, 20).until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, "a.common-ad-card, div.pagination")
                    )
                )
            except TimeoutException:
                print(f"Annonces — page {page} : délai dépassé, arrêt.", flush=True)
                break

            cartes = driver.find_elements(By.CSS_SELECTOR, "a.common-ad-card")
            if not cartes:
                print(f"Annonces — page {page} vide, arrêt.", flush=True)
                break
            a_une_suite = len(driver.find_elements(By.CSS_SELECTOR, "a.next_page")) > 0

            fiches = []
            for carte in cartes:
                try:
                    fiche = extraire_carte(carte, page)
                except NoSuchElementException:
                    continue
                if not fiche["url"] or fiche["url"] in deja_vues:
                    continue
                deja_vues.add(fiche["url"])
                fiches.append(fiche)

            if not fiches:
                print("Annonces — plus de nouvelles fiches, arrêt.", flush=True)
                break

            for fiche in fiches:
                try:
                    extraire_fiche(driver, fiche)
                except TimeoutException:
                    pass
                resultats.append(fiche)
                time.sleep(0.25)

            if checkpoint:
                pd.DataFrame(resultats).to_csv(checkpoint, index=False, encoding="utf-8-sig")
            if progress is not None:
                progress(page, len(resultats))
            print(
                f"Annonces — page {page} : {len(fiches)} fiches ouvertes (total {len(resultats)})",
                flush=True,
            )

            if not a_une_suite:
                print(f"Annonces — dernière page atteinte : {page}.", flush=True)
                break
            time.sleep(0.3)
    finally:
        driver.quit()
    return resultats
