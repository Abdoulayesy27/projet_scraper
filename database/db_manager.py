def import_raw_csv_to_db(csv_file_path: str, table_name: str):
    """
    Lit un fichier CSV brut issu de Web Scraper et l'injecte dans la base SQLite.
    Crée automatiquement la table si elle n'existe pas.
    """
    if not os.path.exists(csv_file_path):
        print(f"⚠️ Le fichier {csv_file_path} est introuvable.")
        return False

    # Chargement du CSV brut
    df_raw = pd.read_csv(csv_file_path)

    # Insertion directe dans SQLite
    conn = get_connection()
    # if_exists='replace' écrase et recrée la table avec les colonnes exactes du CSV brut
    df_raw.to_sql(table_name, conn, if_exists='replace', index=False)
    conn.commit()
    conn.close()

    print(f"✅ Table '{table_name}' mise à jour avec {len(df_raw)} lignes du CSV {csv_file_path}.")
    return True
