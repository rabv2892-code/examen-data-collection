# Formulaire Google — même spécification que le XLSForm Kobo

Google Forms n'a pas de champ « calcul » affiché pendant la saisie. Le niveau de satisfaction est donc indiqué dans l'aide de la note, et peut être recalculé dans la feuille de réponses avec la formule donnée plus bas. Tout le reste (sections, types, obligatoires, conditions) se reproduit dans l'interface.

Titre du formulaire : **Évaluation de l’application web**

Message de confirmation (paramètres du formulaire) :

> Merci pour votre précieux retour ! Vos commentaires nous aideront à améliorer l’application.

Échelle utilisée pour toutes les questions de la section 2 et de la section 3, sauf la question à choix multiples :

Tout à fait en désaccord / En désaccord / Neutre / D’accord / Tout à fait d’accord

## Section 1 — Informations sur l’évaluateur

1. Date de l’évaluation — Date — obligatoire
2. Votre nom (facultatif) — Réponse courte — facultatif
3. Votre rôle / profession — Choix unique — obligatoire
   - Étudiant
   - Enseignant
   - Chercheur
   - Analyste de données
   - Développeur
   - Chef de projet
   - Autre
4. Après cette question : **Accéder à la section en fonction de la réponse**.
   - Autre → Section 1b
   - toutes les autres réponses → Section 1c

## Section 1b — Autre profession

5. Autre profession — Réponse courte — obligatoire
6. Après la section : aller à la Section 1c

## Section 1c — Accès

7. Comment avez-vous accédé à l’application ? — Choix unique — obligatoire
   - Ordinateur
   - Tablette
   - Smartphone
8. Est-ce votre première utilisation de l’application ? — Choix unique — obligatoire
   - Oui → Section 2
   - Non → Section 1d

## Section 1d — Utilisations précédentes

9. Combien de fois l’avez-vous utilisée auparavant ? — Choix unique — facultatif
   - 2 à 3 fois
   - 4 à 5 fois
   - Plus de 5 fois
10. Après la section : aller à la Section 2

## Section 2 — Première impression et interface

Questions à choix unique, obligatoires, avec l’échelle ci-dessus :

- L’interface est attrayante et bien conçue
- L’application est facile à naviguer
- Les menus et les boutons sont clairement libellés
- L’application se charge rapidement
- L’application fonctionne bien sur mon appareil

Après la section : Section 3.

## Section 3 — Fonctionnalités et performances

11. Quelles fonctionnalités avez-vous testées ? — Cases à cocher — obligatoire
    - Collecte (scraping) de données
    - Téléchargement
    - Remplissage du formulaire
    - Tableau de bord des données

Puis, échelle obligatoire :

- Les fonctionnalités répondent à mes besoins
- Les fonctionnalités sont faciles à utiliser
- Les résultats fournis sont précis
- L’application m’aide à accomplir mes tâches efficacement
- Les instructions et l’aide sont claires et utiles

Après la section : Section 4.

## Section 4 — Problèmes rencontrés

12. Avez-vous rencontré des problèmes ou des erreurs ? — Choix unique — obligatoire
    - Oui → Section 4b
    - Non → Section 5

## Section 4b — Détail des problèmes

13. Quel(s) type(s) de problème(s) ? — Cases à cocher — facultatif
    - Erreur de chargement
    - Problème d’affichage
    - Fonctionnalité non fonctionnelle
    - Perte de données
    - Performance lente
    - Interface confuse
    - Autre
14. Veuillez décrire le(s) problème(s) en détail — Paragraphe — facultatif

Après la section : Section 5.

## Section 5 — Satisfaction globale

15. Note globale de l’application — Réponse courte, validation « Nombre », entre 0 et 10 — obligatoire

    Texte d’aide : le niveau de satisfaction est calculé ainsi — 9 à 10 Excellent, 7 à 8 Très bon, 5 à 6 Bon, 3 à 4 Passable, 0 à 2 Médiocre.

16. Recommanderiez-vous cette application ? — Choix unique — obligatoire
    - Oui, sans hésiter
    - Oui, probablement
    - Peut-être
    - Probablement pas
    - Non
17. Utiliseriez-vous cette application à nouveau ? — Choix unique — obligatoire
    - Oui, régulièrement
    - Oui, occasionnellement
    - Peut-être
    - Probablement pas
    - Non

Après la section : Section 6.

## Section 6 — Suggestions d’amélioration

18. Quels sont les principaux points forts de cette application ? — Paragraphe — obligatoire
19. Qu’est-ce qui pourrait être amélioré ? — Paragraphe — obligatoire
20. Quelles fonctionnalités manquantes aimeriez-vous voir ajoutées ? — Paragraphe — facultatif
21. Commentaires ou suggestions supplémentaires — Paragraphe — facultatif

## Formule dans la feuille de réponses

Si la colonne de la note est `C` :

```
=SI(C2>=9;"Excellent";SI(C2>=7;"Très bon";SI(C2>=5;"Bon";SI(C2>=3;"Passable";"Médiocre"))))
```

C’est la même règle que le champ `calculate` du XLSForm (`rating`).

## Après publication

Copier le lien public. Dans l’application, page **Évaluation**, coller ce lien et celui du formulaire Kobo, puis cliquer sur **Enregistrer les liens**. Pour le déploiement, recopier aussi ces deux adresses dans les secrets Streamlit (`KOBO_FORM_URL` et `GOOGLE_FORM_URL`).
