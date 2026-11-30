"""Construit le XLSForm Kobo à partir de la spécification du formulaire."""

import sys
from pathlib import Path

from openpyxl import Workbook

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from config import FICHIER_XLSFORM

# La formule est celle du document : le champ entier s'appelle rating.
CALCUL = (
    'if(${rating} >= 9, "Excellent", if(${rating} >= 7, "Très bon", '
    'if(${rating} >= 5, "Bon", if(${rating} >= 3, "Passable", "Médiocre"))))'
)

SURVEY = [
    ["type", "name", "label", "required", "relevant", "constraint", "constraint_message", "calculation", "appearance"],
    ["begin_group", "section_1", "SECTION 1 : Informations sur l’évaluateur", "", "", "", "", "", ""],
    ["date", "date_evaluation", "Date de l’évaluation", "yes", "", "", "", "", ""],
    ["text", "nom", "Votre nom (facultatif)", "", "", "", "", "", ""],
    ["select_one role", "role", "Votre rôle / profession", "yes", "", "", "", "", ""],
    ["text", "autre_profession", "Autre profession", "yes", "${role} = 'autre'", "", "", "", ""],
    ["select_one acces", "acces", "Comment avez-vous accédé à l’application ?", "yes", "", "", "", "", ""],
    ["select_one oui_non", "premiere_utilisation", "Est-ce votre première utilisation de l’application ?", "yes", "", "", "", "", ""],
    ["select_one frequence", "frequence", "Combien de fois l’avez-vous utilisée auparavant ?", "", "${premiere_utilisation} = 'non'", "", "", "", ""],
    ["end_group", "", "", "", "", "", "", "", ""],
    ["begin_group", "section_2", "SECTION 2 : Première impression et interface", "", "", "", "", "", ""],
    ["select_one likert", "interface_attrayante", "L’interface est attrayante et bien conçue", "yes", "", "", "", "", ""],
    ["select_one likert", "navigation_facile", "L’application est facile à naviguer", "yes", "", "", "", "", ""],
    ["select_one likert", "menus_clairs", "Les menus et les boutons sont clairement libellés", "yes", "", "", "", "", ""],
    ["select_one likert", "chargement_rapide", "L’application se charge rapidement", "yes", "", "", "", "", ""],
    ["select_one likert", "fonctionne_appareil", "L’application fonctionne bien sur mon appareil", "yes", "", "", "", "", ""],
    ["end_group", "", "", "", "", "", "", "", ""],
    ["begin_group", "section_3", "SECTION 3 : Fonctionnalités et performances", "", "", "", "", "", ""],
    ["select_multiple fonctionnalites", "fonctionnalites", "Quelles fonctionnalités avez-vous testées ?", "yes", "", "", "", "", ""],
    ["select_one likert", "repond_besoins", "Les fonctionnalités répondent à mes besoins", "yes", "", "", "", "", ""],
    ["select_one likert", "faciles_utiliser", "Les fonctionnalités sont faciles à utiliser", "yes", "", "", "", "", ""],
    ["select_one likert", "resultats_precis", "Les résultats fournis sont précis", "yes", "", "", "", "", ""],
    ["select_one likert", "taches_efficaces", "L’application m’aide à accomplir mes tâches efficacement", "yes", "", "", "", "", ""],
    ["select_one likert", "instructions_claires", "Les instructions et l’aide sont claires et utiles", "yes", "", "", "", "", ""],
    ["end_group", "", "", "", "", "", "", "", ""],
    ["begin_group", "section_4", "SECTION 4 : Problèmes rencontrés", "", "", "", "", "", ""],
    ["select_one oui_non", "problemes", "Avez-vous rencontré des problèmes ou des erreurs ?", "yes", "", "", "", "", ""],
    ["select_multiple type_probleme", "types_problemes", "Quel(s) type(s) de problème(s) ?", "", "${problemes} = 'oui'", "", "", "", ""],
    ["text", "description_problemes", "Veuillez décrire le(s) problème(s) en détail", "", "${problemes} = 'oui'", "", "", "", "multiline"],
    ["end_group", "", "", "", "", "", "", "", ""],
    ["begin_group", "section_5", "SECTION 5 : Satisfaction globale", "", "", "", "", "", ""],
    ["integer", "rating", "Note globale de l’application", "yes", "", ".>=0 and .<=10", "La note doit être comprise entre 0 et 10.", "", ""],
    ["calculate", "niveau_satisfaction", "Niveau de satisfaction", "", "", "", "", CALCUL, ""],
    ["note", "niveau_satisfaction_affiche", "Niveau de satisfaction : ${niveau_satisfaction}", "", "", "", "", "", ""],
    ["select_one recommandation", "recommandation", "Recommanderiez-vous cette application ?", "yes", "", "", "", "", ""],
    ["select_one reutilisation", "reutilisation", "Utiliseriez-vous cette application à nouveau ?", "yes", "", "", "", "", ""],
    ["end_group", "", "", "", "", "", "", "", ""],
    ["begin_group", "section_6", "SECTION 6 : Suggestions d’amélioration", "", "", "", "", "", ""],
    ["text", "points_forts", "Quels sont les principaux points forts de cette application ?", "yes", "", "", "", "", "multiline"],
    ["text", "ameliorations", "Qu’est-ce qui pourrait être amélioré ?", "yes", "", "", "", "", "multiline"],
    ["text", "fonctionnalites_manquantes", "Quelles fonctionnalités manquantes aimeriez-vous voir ajoutées ?", "", "", "", "", "", "multiline"],
    ["text", "commentaires", "Commentaires ou suggestions supplémentaires", "", "", "", "", "", "multiline"],
    ["end_group", "", "", "", "", "", "", "", ""],
    ["note", "remerciement", "Merci pour votre précieux retour ! Vos commentaires nous aideront à améliorer l’application.", "", "", "", "", "", ""],
]

CHOICES = [
    ["list_name", "name", "label"],
    ["role", "etudiant", "Étudiant"],
    ["role", "enseignant", "Enseignant"],
    ["role", "chercheur", "Chercheur"],
    ["role", "analyste", "Analyste de données"],
    ["role", "developpeur", "Développeur"],
    ["role", "chef_projet", "Chef de projet"],
    ["role", "autre", "Autre"],
    ["acces", "ordinateur", "Ordinateur"],
    ["acces", "tablette", "Tablette"],
    ["acces", "smartphone", "Smartphone"],
    ["oui_non", "oui", "Oui"],
    ["oui_non", "non", "Non"],
    ["frequence", "2_3", "2 à 3 fois"],
    ["frequence", "4_5", "4 à 5 fois"],
    ["frequence", "plus_5", "Plus de 5 fois"],
    ["likert", "tout_a_fait_desaccord", "Tout à fait en désaccord"],
    ["likert", "desaccord", "En désaccord"],
    ["likert", "neutre", "Neutre"],
    ["likert", "daccord", "D’accord"],
    ["likert", "tout_a_fait_daccord", "Tout à fait d’accord"],
    ["fonctionnalites", "scraping", "Collecte (scraping) de données"],
    ["fonctionnalites", "telechargement", "Téléchargement"],
    ["fonctionnalites", "formulaire", "Remplissage du formulaire"],
    ["fonctionnalites", "dashboard", "Tableau de bord des données"],
    ["type_probleme", "chargement", "Erreur de chargement"],
    ["type_probleme", "affichage", "Problème d’affichage"],
    ["type_probleme", "fonctionnalite", "Fonctionnalité non fonctionnelle"],
    ["type_probleme", "perte", "Perte de données"],
    ["type_probleme", "lenteur", "Performance lente"],
    ["type_probleme", "interface", "Interface confuse"],
    ["type_probleme", "autre", "Autre"],
    ["recommandation", "oui_sans_hesiter", "Oui, sans hésiter"],
    ["recommandation", "oui_probablement", "Oui, probablement"],
    ["recommandation", "peut_etre", "Peut-être"],
    ["recommandation", "probablement_pas", "Probablement pas"],
    ["recommandation", "non", "Non"],
    ["reutilisation", "oui_regulierement", "Oui, régulièrement"],
    ["reutilisation", "oui_occasionnellement", "Oui, occasionnellement"],
    ["reutilisation", "peut_etre", "Peut-être"],
    ["reutilisation", "probablement_pas", "Probablement pas"],
    ["reutilisation", "non", "Non"],
]

SETTINGS = [
    ["form_title", "form_id", "version"],
    ["Évaluation de l’application web", "evaluation_application_web", "1"],
]


def ecrire():
    classeur = Workbook()
    feuilles = {
        "survey": SURVEY,
        "choices": CHOICES,
        "settings": SETTINGS,
    }
    premiere = True
    for nom, lignes in feuilles.items():
        feuille = classeur.active if premiere else classeur.create_sheet(nom)
        feuille.title = nom
        premiere = False
        for ligne in lignes:
            feuille.append(ligne)
    FICHIER_XLSFORM.parent.mkdir(parents=True, exist_ok=True)
    classeur.save(FICHIER_XLSFORM)
    print(FICHIER_XLSFORM)


if __name__ == "__main__":
    ecrire()
