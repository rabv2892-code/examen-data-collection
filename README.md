# Collecte de données — examen

Scraping de deux sites avec Selenium, nettoyage, base SQLite et application Streamlit.

## Sources

- Livres : [Books to Scrape](https://books.toscrape.com/catalogue/page-1.html), de la page 1 jusqu’à la dernière (50 pages). Chaque livre est ouvert pour la description, la catégorie, la taxe et le nombre d’avis.
- Annonces : [Gaaraas, Dakar auto](https://www.gaaraas.com/fr/users/dakar-auto?page=1), pages 1 à 100. Le scraper s’arrête à la dernière page réellement publiée (le concessionnaire en a moins de 100).

BeautifulSoup n’est pas utilisé. Les balises sont lues avec Selenium (`find_element`, `find_elements`).

## Lancer la collecte complète

```bash
pip install -r requirements.txt
python run_collecte.py
```

Essai court : `python run_collecte.py --books-pages 1 --auto-pages 1`

Les CSV bruts sont dans `data/brut/`, les CSV nettoyés dans `data/nettoye/`, la base dans `data/collecte.db`.

Tables :

- `livres` — titre, prix, disponibilité, nombre de produits, note, avis, description, catégorie, taxe
- `annonces_auto` — marque, modèle, année, prix, kilométrage, boîte, région

## Application

```bash
streamlit run app.py
```

- **Scraping** : Selenium sur le nombre de pages choisi, puis enregistrement du nettoyage dans SQLite.
- **Données brutes** : téléchargement du CSV non nettoyé, et import de l’export Web Scraper.
- **Dashboards** : graphiques des données nettoyées.
- **Évaluation** : liens vers Kobo et Google Forms.

## Web Scraper (sans nettoyage)

1. Installer l’extension Chrome Web Scraper.
2. Importer `webscraper/books_sitemap.json` et `webscraper/gaaraas_sitemap.json`.
3. Lancer le scrape, exporter le CSV sans modifier les textes.
4. Dans l’application, page **Données brutes**, importer ce CSV. Le bouton de téléchargement sert ensuite ce fichier.

Le sitemap des annonces laisse le titre entier (`2008 Peugeot 307`). La séparation marque / modèle / année fait partie du nettoyage Selenium, pas du scrape no-code.

## Formulaires

Le XLSForm reprend les six sections, les types de champs et les conditions du document de spécification (rôle = Autre, première utilisation = Non, problèmes = Oui, note de 0 à 10, calcul du niveau de satisfaction).

1. KoboToolbox : nouveau projet, importer `forms/evaluation_application_web.xlsx`, déployer, copier le lien.
2. Google Forms : suivre `forms/GUIDE_GOOGLE_FORMS.md`.
3. Coller les deux liens dans la page **Évaluation**.

Pour Streamlit Community Cloud, ajouter dans les secrets :

```toml
KOBO_FORM_URL = "https://..."
GOOGLE_FORM_URL = "https://..."
```

## Déploiement

Dépôt GitHub, puis [share.streamlit.io](https://share.streamlit.io) : fichier principal `app.py`, `requirements.txt` et `packages.txt` (Chromium pour le scraping en ligne).

## Vidéo (10 minutes)

- 8 minutes : `scraping/scrape_books.py`, `scraping/scrape_gaaraas.py`, `cleaning/`, `database/db.py`, branchement dans `app.py`.
- 2 minutes : scraping de quelques pages, téléchargement du CSV brut, un dashboard, ouverture des deux formulaires.
