import os
import streamlit as st
import pandas as pd

def show_raw_data_view():
    st.markdown("<h2 style='color:#f8fafc;'>📥 Téléchargement des Données Brutes (No-Code)</h2>", unsafe_allow_html=True)
    st.caption("Fichiers CSV bruts non nettoyés issus de l'extension Web Scraper.")

    # Sélection de la source
    choice = st.radio(
        "Sélectionnez le jeu de données brut :",
        ["Books to Scrape (Brut)", "Gaaraas - Véhicules (Brut)"],
        horizontal=True
    )

    # Chemins vers les fichiers bruts dans data/raw/
    file_path = "data/raw/books_raw.csv" if "Books" in choice else "data/raw/gaaraas_raw.csv"

    if os.path.exists(file_path):
        df_raw = pd.read_csv(file_path)
        st.write(f"**Aperçu du fichier brut ({len(df_raw)} enregistrements) :**")
        st.dataframe(df_raw.head(20), use_container_width=True)

        with open(file_path, "rb") as f:
            st.download_button(
                label=f"⬇️ Télécharger {choice} (.csv)",
                data=f,
                file_name=os.path.basename(file_path),
                mime="text/csv",
                type="primary"
            )
    else:
        st.warning(f"⚠️ Le fichier `{file_path}` est introuvable.")
        st.info(
            "Vérifiez que vous avez bien placé vos exports bruts dans le dossier `data/raw/` "
            "nommés `books_raw.csv` et `gaaraas_raw.csv`."
        )
