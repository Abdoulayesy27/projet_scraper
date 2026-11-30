import os
import re
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

from database.db_manager import init_db, insert_car, load_data

def get_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")

    if os.path.exists("/usr/bin/chromium-driver"):
        return webdriver.Chrome(service=Service("/usr/bin/chromium-driver"), options=options)
    return webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

def clean_int(text):
    """Extrait un entier pour le prix (V4), l'année (V3) et le kilométrage (V5)."""
    if not text:
        return 0
    cleaned = re.sub(r"[^\d]", "", text)
    return int(cleaned) if cleaned else 0

def scrape_gaaraas(max_pages=100, progress_bar=None):
    """Scrape Gaaraas sur 100 pages et stocke les 7 variables dans SQLite."""
    init_db()
    driver = get_driver()

    try:
        for page_idx in range(1, max_pages + 1):
            url = f"https://www.gaaraas.com/fr/users/dakar-auto?page={page_idx}"
            driver.get(url)
            time.sleep(1)

            containers = driver.find_elements(
                By.CSS_SELECTOR, "div.listing-card, div.car-item, article, div[class*='card']"
            )
            if not containers:
                continue

            for container in containers:
                try:
                    title_text = ""
                    try:
                        title_text = container.find_element(
                            By.CSS_SELECTOR, "h2, h3, .title, a[class*='title']"
                        ).text.strip()
                    except Exception:
                        pass

                    # V1 : Marque, V2 : Modèle, V3 : Année
                    brand, model, year = "Inconnue", "Inconnu", 0
                    if title_text:
                        parts = title_text.split()
                        if len(parts) >= 1:
                            brand = parts
                        if len(parts) >= 2:
                            model = parts
                        year_match = re.search(r"\b(19\d{2}|20\d{2})\b", title_text)
                        if year_match:
                            year = int(year_match.group(1))

                    # V4 : Prix
                    try:
                        price_text = container.find_element(By.CSS_SELECTOR, ".price, [class*='price']").text
                        price = float(clean_int(price_text))
                    except Exception:
                        price = 0.0

                    # V5 : Kilométrage
                    try:
                        km_elem = container.find_element(By.XPATH, ".//*[contains(text(), 'km') or contains(text(), 'KM')]")
                        mileage = clean_int(km_elem.text)
                    except Exception:
                        mileage = 0

                    # V6 : Type de boîte de vitesses
                    transmission = "Non renseigné"
                    try:
                        trans_elem = container.find_element(
                            By.XPATH,
                            ".//*[contains(translate(text(), 'MANUELLE', 'manuelle'), 'manuelle') or "
                            "contains(translate(text(), 'AUTOMATIQUE', 'automatique'), 'automatique')]"
                        )
                        trans_text = trans_elem.text.lower()
                        transmission = "Automatique" if "auto" in trans_text else "Manuelle"
                    except Exception:
                        pass

                    # V7 : Région de vente
                    region = "Dakar"
                    try:
                        region_elem = container.find_element(By.CSS_SELECTOR, ".location, .region, [class*='location']")
                        region = region_elem.text.strip()
                    except Exception:
                        pass

                    record = {
                        'brand': brand, 'model': model, 'year': year,
                        'price': price, 'mileage': mileage,
                        'transmission': transmission, 'region': region
                    }
                    # Persistance directe dans la base SQL
                    insert_car(record)

                except Exception:
                    pass

            if progress_bar:
                progress_bar.progress(page_idx / max_pages)

    finally:
        driver.quit()

    return load_data("Cars_table")

if __name__ == "__main__":
    print("Test local Gaaraas (1 page)...")
    df_test = scrape_gaaraas(max_pages=1)
    print(f"Lignes récupérées : {len(df_test)}")
    print(df_test.head())
