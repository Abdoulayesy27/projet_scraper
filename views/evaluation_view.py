import streamlit as st
import streamlit.components.v1 as components

def show_evaluation_view():
    st.markdown("<h2 style='color:#f8fafc;'>📝 Évaluation de l'Application</h2>", unsafe_allow_html=True)
    st.caption("Renseignez l'un des formulaires intégrés ci-dessous pour soumettre votre évaluation.")

    # Vos URLs de formulaires
    KOBO_URL = "https://ee.kobotoolbox.org/x/3eiHrQDy" # Remplacez par votre URL Kobo
    GFORMS_URL = "https://docs.google.com/forms/d/e/.../viewform?embedded=true"
    GFORMS_LINK = "https://docs.google.com/forms/d/e/.../viewform"

    tab_choice = st.radio(
        "Sélectionnez le formulaire à afficher :",
        ["📋 KoboToolbox", "📄 Google Forms"],
        horizontal=True
    )

    if "Kobo" in tab_choice:
        st.link_button("↗️ Ouvrir Kobo dans un nouvel onglet", KOBO_URL)
        components.html(
            f"""
            <iframe src="{KOBO_URL}" width="100%" height="800" frameborder="0"
                    style="border: 1px solid rgba(255,255,255,0.1); border-radius: 12px; background: #ffffff;">
                Chargement du formulaire Kobo...
            </iframe>
            """,
            height=820,
            scrolling=True
        )
    else:
        st.link_button("↗️ Ouvrir Google Forms dans un nouvel onglet", GFORMS_LINK)
        components.html(
            f"""
            <iframe src="{GFORMS_URL}" width="100%" height="800" frameborder="0"
                    style="border: 1px solid rgba(255,255,255,0.1); border-radius: 12px; background: #ffffff;">
                Chargement de Google Forms...
            </iframe>
            """,
            height=820,
            scrolling=True
        )
