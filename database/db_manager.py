import os
import sqlite3
import pandas as pd

# Chemin absolu vers la base de données SQLite
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "data.db")

def get_connection():
    """Établit la connexion avec SQLite."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    """Crée les tables Books_table et Cars_table si elles n'existent pas."""
    conn = get_connection()
    c = conn.cursor()

    # Table Books to Scrape (9 variables V1 à V9)
    c.execute('''
    CREATE TABLE IF NOT EXISTS Books_table (
        title TEXT,
        price REAL,
        availability TEXT,
        product_count INTEGER,
        rating INTEGER,
        reviews_count INTEGER,
        description TEXT,
        category TEXT,
        tax REAL
    )
    ''')

    # Table Gaaraas (7 variables V1 à V7)
    c.execute('''
    CREATE TABLE IF NOT EXISTS Cars_table (
        brand TEXT,
        model TEXT,
        year INTEGER,
        price REAL,
        mileage INTEGER,
        transmission TEXT,
        region TEXT
    )
    ''')

    conn.commit()
    conn.close()

# Alias pour rétro-compatibilité au cas où
init_database = init_db

def insert_book(record: dict):
    """Insère un livre dans Books_table."""
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO Books_table VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        record.get('title'), record.get('price'), record.get('availability'),
        record.get('product_count'), record.get('rating'), record.get('reviews_count'),
        record.get('description'), record.get('category'), record.get('tax')
    ))
    conn.commit()
    conn.close()

def insert_car(record: dict):
    """Insère un véhicule dans Cars_table."""
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO Cars_table VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        record.get('brand'), record.get('model'), record.get('year'),
        record.get('price'), record.get('mileage'), record.get('transmission'),
        record.get('region')
    ))
    conn.commit()
    conn.close()

def load_data(table_name: str) -> pd.DataFrame:
    """Charge une table SQL dans un DataFrame pandas."""
    conn = get_connection()
    try:
        df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
    except Exception:
        df = pd.DataFrame()
    finally:
        conn.close()
    return df
