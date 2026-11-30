import streamlit as st
import pandas as pd
import plotly.express as px
from database.db_manager import load_data
from views.utils import apply_dark_theme

def show_dashboard_view():
    st.markdown("<h2 style='color:#f8fafc;'>📊 Tableau de Bord des Données Nettoyées (SQL)</h2>", unsafe_allow_html=True)
    st.caption("Visualisation interactive des données nettoyées persistées dans la base SQLite.")

    # Choix de la source de données
    tab_choice = st.radio(
        "Sélectionnez la base à analyser :",
        ["Books to Scrape (Livres)", "Gaaraas (Véhicules Dakar)"],
        horizontal=True
    )

    if "Books" in tab_choice:
        df_books = load_data("Books_table")
        if df_books.empty:
            st.warning("⚠️ Aucune donnée disponible dans la table Books_table. Lancez d'abord un scraping depuis le module dédié.")
        else:
            # Filtre interactif par catégorie
            categories = ["Toutes"] + sorted([str(c) for c in df_books['category'].dropna().unique()])
            selected_cat = st.selectbox("Filtrer par catégorie :", categories)

            df_filtered = df_books if selected_cat == "Toutes" else df_books[df_books['category'] == selected_cat]

            # Cartes d'indicateurs clés (KPI)
            k1, k2, k3, k4 = st.columns(4)
            with k1:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-label">Total Ouvrages</div>
                    <div class="kpi-value">{len(df_filtered)}</div>
                </div>
                """, unsafe_allow_html=True)
            with k2:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-label">Prix Moyen</div>
                    <div class="kpi-value">£{df_filtered['price'].mean():.2f}</div>
                </div>
                """, unsafe_allow_html=True)
            with k3:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-label">Note Moyenne</div>
                    <div class="kpi-value">{df_filtered['rating'].mean():.1f} / 5</div>
                </div>
                """, unsafe_allow_html=True)
            with k4:
                in_stock_pct = (df_filtered['availability'] == 'en stock').mean() * 100
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-label">Disponibilité</div>
                    <div class="kpi-value">{in_stock_pct:.0f}%</div>
                </div>
                """, unsafe_allow_html=True)

            st.write("")
            c1, c2 = st.columns(2)
            with c1:
                fig_rating = px.histogram(
                    df_filtered, x="rating", nbins=5,
                    title="Distribution des évaluations (étoiles 1 à 5)",
                    color_discrete_sequence=['#6366f1']
                )
                st.plotly_chart(apply_dark_theme(fig_rating), use_container_width=True)

            with c2:
                fig_price = px.box(
                    df_filtered, y="price",
                    title="Dispersion des prix de vente (£)",
                    color_discrete_sequence=['#10b981']
                )
                st.plotly_chart(apply_dark_theme(fig_price), use_container_width=True)

            st.markdown("### 📋 Données tabulaires")
            st.dataframe(df_filtered, use_container_width=True)

    else:
        df_cars = load_data("Cars_table")
        if df_cars.empty:
            st.warning("⚠️ Aucune donnée disponible dans la table Cars_table. Lancez d'abord un scraping depuis le module dédié.")
        else:
            transmissions = ["Toutes"] + sorted([str(t) for t in df_cars['transmission'].dropna().unique()])
            selected_trans = st.selectbox("Filtrer par boîte de vitesses :", transmissions)

            df_cars_filtered = df_cars if selected_trans == "Toutes" else df_cars[df_cars['transmission'] == selected_trans]

            k1, k2, k3 = st.columns(3)
            with k1:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-label">Véhicules Répertoriés</div>
                    <div class="kpi-value">{len(df_cars_filtered)}</div>
                </div>
                """, unsafe_allow_html=True)
            with k2:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-label">Prix Moyen</div>
                    <div class="kpi-value">{df_cars_filtered['price'].mean():,.0f} FCFA</div>
                </div>
                """, unsafe_allow_html=True)
            with k3:
                st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-label">Kilométrage Médian</div>
                    <div class="kpi-value">{df_cars_filtered['mileage'].median():,.0f} km</div>
                </div>
                """, unsafe_allow_html=True)

            st.write("")
            c1, c2 = st.columns(2)
            with c1:
                top_brands = df_cars_filtered['brand'].value_counts().head(10).reset_index()
                top_brands.columns = ['Marque', 'Volume']
                fig_brands = px.bar(
                    top_brands, x="Volume", y="Marque", orientation='h',
                    title="Top 10 des marques automobiles les plus fréquentes",
                    color_discrete_sequence=['#8b5cf6']
                )
                st.plotly_chart(apply_dark_theme(fig_brands), use_container_width=True)

            with c2:
                fig_scatter = px.scatter(
                    df_cars_filtered[df_cars_filtered['year'] > 1990],
                    x="year", y="price", color="transmission",
                    title="Corrélation Année de mise en circulation vs Prix",
                    color_discrete_sequence=['#38bdf8', '#f59e0b']
                )
                st.plotly_chart(apply_dark_theme(fig_scatter), use_container_width=True)

            st.markdown("### 📋 Données tabulaires")
            st.dataframe(df_cars_filtered, use_container_width=True)
