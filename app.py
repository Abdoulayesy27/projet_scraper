import os
import sys

# Résolution des imports pour Linux / Streamlit Cloud
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

import streamlit as st
from database.db_manager import init_db
from views.utils import load_css
from views.home import show_home
from views.scraping_view import show_scraping_view
from views.raw_data_view import show_raw_data_view
from views.dashboard_view import show_dashboard_view
from views.evaluation_view import show_evaluation_view

# Configuration globale
st.set_page_config(page_title="Nexus Data Studio", page_icon="⚡", layout="wide")

# Initialisation BDD & Chargement CSS externe
init_db()
load_css("static/css/style.css")

# État de la navigation
if "active_tab" not in st.session_state:
    st.session_state["active_tab"] = "🏠 Accueil"

# Barre latérale
with st.sidebar:
    st.markdown("""
    <div style="padding: 10px 0 20px 0;">
        <span style="font-size: 1.4rem; font-weight: 700; color: #f8fafc;">⚡ Nexus Studio</span>
        <p style="font-size: 0.8rem; color: #64748b; margin: 0;">Collecte & Analyse SQL</p>
    </div>
    """, unsafe_allow_html=True)

    nav_items = [
        "🏠 Accueil",
        "🕷️ Scraping en direct",
        "📥 Données Brutes (No-Code)",
        "📊 Dashboard SQL",
        "📝 Évaluation (Kobo & Forms)"
    ]

    selected = st.radio("Navigation", nav_items, index=0, label_visibility="collapsed")
    st.session_state["active_tab"] = selected

# Routage des vues
if "Accueil" in st.session_state["active_tab"]:
    show_home()
elif "Scraping" in st.session_state["active_tab"]:
    show_scraping_view()
elif "Données Brutes" in st.session_state["active_tab"]:
    show_raw_data_view()
elif "Dashboard" in st.session_state["active_tab"]:
    show_dashboard_view()
elif "Évaluation" in st.session_state["active_tab"]:
    show_evaluation_view()
