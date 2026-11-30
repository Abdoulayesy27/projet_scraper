import streamlit as st
import time
from scrapers.books_scraper import scrape_books
from scrapers.gaaraas_scraper import scrape_gaaraas

def show_scraping_view():
    st.markdown("<h2 style='color:#f8fafc;'>🕷️ Extraction & Nettoyage Selenium</h2>", unsafe_allow_html=True)
    st.caption("Collecte automatisée via navigateur sans l'utilisation de BeautifulSoup.")

    # Paramètres d'entrée
    col_src, col_pg = st.columns(2)
    with col_src:
        target_source = st.selectbox(
            "Source à scraper :",
            ["Books to Scrape (9 variables)", "Gaaraas - Dakar Auto (7 variables)"]
        )
    with col_pg:
        max_pages = st.number_input(
            "Nombre de pages :",
            min_value=1,
            max_value=100,
            value=2,
            help="Sélectionnez le nombre de pages à parcourir pour le test ou la collecte complète."
        )

    # Bouton de déclenchement
    if st.button("🚀 Lancer l'extraction", type="primary", use_container_width=True):
        st.write("---")

        # 1. Création des conteneurs d'affichage dynamique
        status_text = st.empty()
        progress_bar = st.progress(0, text="Initialisation du navigateur Chrome headless...")
        start_time = time.time()

        try:
            # 2. Exécution du scraper avec passage des conteneurs
            if "Books" in target_source:
                df_result = scrape_books(
                    max_pages=max_pages,
                    progress_bar=progress_bar,
                    status_text=status_text
                )
            else:
                df_result = scrape_gaaraas(
                    max_pages=max_pages,
                    progress_bar=progress_bar,
                    status_text=status_text
                )

            # 3. Finalisation après l'exécution
            elapsed_time = time.time() - start_time
            progress_bar.progress(1.0, text="✅ Extraction terminée avec succès !")
            status_text.success(
                f"Collecte achevée en **{elapsed_time:.1f} secondes** ! "
                f"**{len(df_result)}** lignes enregistrées dans la base de données SQL."
            )

            # 4. Aperçu des données collectées
            st.markdown("### 📋 Aperçu des données persistées")
            st.dataframe(df_result.tail(20), use_container_width=True)

        except Exception as e:
            status_text.error(f"❌ Une erreur est survenue pendant l'extraction : {str(e)}")
