import os
import sys

# Racine du projet
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

import streamlit as st

# Configuration de base
st.set_page_config(page_title="Nexus Data Studio", page_icon="⚡", layout="wide")

st.title("⚡ Nexus Data Studio")
st.write("Vérification : l'application est bien active et s'affiche correctement !")

# Test des imports
try:
    from database.db_manager import init_db
    init_db()
    st.success("✅ Connexion à la base de données SQL réussie.")
except Exception as e:
    st.error(f"❌ Erreur base de données : {e}")

try:
    from views.home import show_home
    st.write("---")
    show_home()
except Exception as e:
    st.error(f"❌ Erreur lors du chargement de la vue Accueil : {e}")
