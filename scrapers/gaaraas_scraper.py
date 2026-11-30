import os
import re
import shutil
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

from database.db_manager import init_db, insert_car, load_data

def get_driver():
    """Configure et retourne une instance Chrome/Chromium headless compatible en local et sur Streamlit Cloud."""
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-features=NetworkService")
    options.add_argument("--window-size=1920,1080")

    # 1. Détection de Chromium sur Streamlit Cloud (Linux)
    chromium_path = shutil.which("chromium") or "/usr/bin/chromium"
    chromedriver_path = shutil.which("chromedriver") or "/usr/bin/chromedriver"

    if os.path.exists(chromium_path) and os.path.exists(chromedriver_path):
        options.binary_location = chromium_path
        service = Service(executable_path=chromedriver_path)
        return webdriver.Chrome(service=service, options=options)

    # 2. En local sous Windows / Mac (VS Code)
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)


def clean_int(text):
    if not text:
        return 0
    cleaned = re.sub(r"[^\d]", "", text)
    return int(cleaned) if cleaned else 0

def scrape_gaaraas(max_pages=100, progress_bar=None, status_text=None):
    """
    Scrape 100 pages d'annonces Gaaraas Dakar Auto (7 variables V1 à V7).
    """
    init_db()
    driver = get_driver()

    try:
        for page_idx in range(1, max_pages + 1):
            url = f"https://www.gaaraas.com/fr/users/dakar-auto?page={page_idx}"

            if status_text:
                status_text.markdown(f"🚗 **Gaaraas : Navigation vers la page {page_idx} / {max_pages}...**")

            driver.get(url)
            time.sleep(0.8)

            containers = driver.find_elements(
                By.CSS_SELECTOR, "div.listing-card, div.car-item, article, div[class*='card']"
            )
            if not containers:
                continue

            for container in containers:
                try:
                    title_text = ""
                    try:
                        title_text = container.find_element(By.CSS_SELECTOR, "h2, h3, .title, a[class*='title']").text.strip()
                    except Exception:
                        pass

                    # V1 Marque, V2 Modèle, V3 Année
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

                    # V4 Prix
                    try:
                        p_elem = container.find_element(By.CSS_SELECTOR, ".price, [class*='price']")
                        price = float(clean_int(p_elem.text))
                    except Exception:
                        price = 0.0

                    # V5 Kilométrage
                    try:
                        km_elem = container.find_element(By.XPATH, ".//*[contains(text(), 'km') or contains(text(), 'KM')]")
                        mileage = clean_int(km_elem.text)
                    except Exception:
                        mileage = 0

                    # V6 Boîte de vitesses
                    transmission = "Non renseigné"
                    try:
                        t_elem = container.find_element(
                            By.XPATH,
                            ".//*[contains(translate(text(), 'MANUELLE', 'manuelle'), 'manuelle') or "
                            "contains(translate(text(), 'AUTOMATIQUE', 'automatique'), 'automatique')]"
                        )
                        t_text = t_elem.text.lower()
                        transmission = "Automatique" if "auto" in t_text else "Manuelle"
                    except Exception:
                        pass

                    # V7 Région
                    region = "Dakar"
                    try:
                        loc_elem = container.find_element(By.CSS_SELECTOR, ".location, .region, [class*='location']")
                        region = loc_elem.text.strip()
                    except Exception:
                        pass

                    record = {
                        'brand': brand, 'model': model, 'year': year,
                        'price': price, 'mileage': mileage,
                        'transmission': transmission, 'region': region
                    }
                    insert_car(record)

                except Exception:
                    pass

            if progress_bar:
                frac = page_idx / max_pages
                pct = int(frac * 100)
                progress_bar.progress(frac, text=f"Progression : Page {page_idx}/{max_pages} ({pct}%)")

    finally:
        driver.quit()

    return load_data("Cars_table")
