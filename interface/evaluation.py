"""Accès aux formulaires Kobo et Google, et saisie de leurs liens."""

import streamlit as st

from config import FICHIER_XLSFORM, enregistrer_liens, lien_formulaire
from interface.style import injecter_style

injecter_style()

st.title("Évaluation de l'application")
st.markdown(
    "Deux versions du même formulaire : l'une sur **Kobo**, l'autre sur **Google Forms**. "
    "Les questions, les sections et les conditions sont celles du document de spécification."
)


def lien_effectif(cle):
    from config import RACINE

    if (RACINE / ".streamlit" / "secrets.toml").exists():
        try:
            if cle in st.secrets and str(st.secrets[cle]).strip():
                return str(st.secrets[cle]).strip()
        except Exception:
            pass
    return lien_formulaire(cle)


kobo = lien_effectif("KOBO_FORM_URL")
google = lien_effectif("GOOGLE_FORM_URL")

col_k, col_g = st.columns(2)
with col_k:
    st.subheader("KoboToolbox")
    st.markdown(
        "Formulaire XLSForm avec groupes (sections), questions conditionnelles "
        "et champ calculé du niveau de satisfaction."
    )
    if kobo:
        st.link_button("Ouvrir le formulaire Kobo", kobo, type="primary")
    else:
        st.warning("Le lien Kobo n'est pas encore enregistré.")
with col_g:
    st.subheader("Google Forms")
    st.markdown(
        "Même questionnaire. Les réponses « Autre », « Non » et « Oui » "
        "ouvrent la section suivante prévue dans la spécification."
    )
    if google:
        st.link_button("Ouvrir le formulaire Google", google, type="primary")
    else:
        st.warning("Le lien Google Forms n'est pas encore enregistré.")

if kobo or google:
    apercu = kobo or google
    st.subheader("Aperçu")
    st.components.v1.iframe(apercu, height=640, scrolling=True)

st.subheader("Enregistrer les liens")
st.caption("Collez les liens publics, puis enregistrez. Ils sont réutilisés au prochain lancement.")
with st.form("liens"):
    nouveau_kobo = st.text_input("Lien du formulaire Kobo", value=kobo)
    nouveau_google = st.text_input("Lien du formulaire Google", value=google)
    if st.form_submit_button("Enregistrer les liens"):
        enregistrer_liens(nouveau_kobo, nouveau_google)
        st.success("Liens enregistrés dans data/liens_formulaires.json.")
        st.rerun()

st.subheader("Fichiers pour créer les formulaires")
if FICHIER_XLSFORM.exists():
    st.download_button(
        "Télécharger le XLSForm Kobo",
        data=FICHIER_XLSFORM.read_bytes(),
        file_name="evaluation_application_web.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
st.markdown(
    "Le pas à pas Google Forms est dans `forms/GUIDE_GOOGLE_FORMS.md`. "
    "Sur Kobo : **Nouveau projet > Importer un XLSForm**."
)
