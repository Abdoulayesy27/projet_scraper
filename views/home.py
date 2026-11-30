import os
import streamlit as st

def load_css(file_path="static/css/style.css"):
    """Lit et injecte un fichier CSS dans l'application Streamlit."""
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def render_html_template(template_path):
    """Lit et injecte un fragment HTML."""
    if os.path.exists(template_path):
        with open(template_path, "r", encoding="utf-8") as f:
            st.markdown(f.read(), unsafe_allow_html=True)


import streamlit as st
from views.utils import render_html_template

def show_home():
    render_html_template("static/templates/hero.html")

    st.subheader("Explorer les modules")
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown("""
        <div class="feature-card">
            <div>
                <span class="badge badge-indigo">Coding</span>
                <div class="feature-icon">🕷️</div>
                <div class="feature-title">Selenium Engine</div>
                <div class="feature-desc">Extraction multi-pages sans BeautifulSoup (Books to Scrape & Gaaraas).</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Lancer l'extraction", key="btn_nav_1", use_container_width=True):
            st.session_state["active_tab"] = "🕷️ Scraping en direct"
            st.rerun()

    with c2:
        st.markdown("""
        <div class="feature-card">
            <div>
                <span class="badge badge-amber">No-Code</span>
                <div class="feature-icon">📥</div>
                <div class="feature-title">Web Scraper</div>
                <div class="feature-desc">Téléchargement direct des jeux de données bruts non nettoyés.</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Voir les fichiers bruts", key="btn_nav_2", use_container_width=True):
            st.session_state["active_tab"] = "📥 Données Brutes (No-Code)"
            st.rerun()

    with c3:
        st.markdown("""
        <div class="feature-card">
            <div>
                <span class="badge badge-emerald">Analytics</span>
                <div class="feature-icon">📊</div>
                <div class="feature-title">Dashboard SQL</div>
                <div class="feature-desc">Visualisations interactives sur les tables SQLite.</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Consulter le Dashboard", key="btn_nav_3", use_container_width=True):
            st.session_state["active_tab"] = "📊 Dashboard SQL"
            st.rerun()

    with c4:
        st.markdown("""
        <div class="feature-card">
            <div>
                <span class="badge badge-purple">Feedback</span>
                <div class="feature-icon">📝</div>
                <div class="feature-title">Évaluations</div>
                <div class="feature-desc">Formulaires KoboToolbox et Google Forms intégrés in-app.</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Remplir l'évaluation", key="btn_nav_4", use_container_width=True):
            st.session_state["active_tab"] = "📝 Évaluation (Kobo & Forms)"
            st.rerun()
