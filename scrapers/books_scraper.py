import os
import re
import shutil
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

from database.db_manager import init_db, insert_book, load_data

RATING_MAP = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}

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


def clean_num(text):
    if not text:
        return 0.0
    match = re.search(r"[\d\.]+", text)
    return float(match.group()) if match else 0.0

def scrape_books(max_pages=100, progress_bar=None, status_text=None):
    """
    Scrape Books to Scrape (9 variables V1 à V9) sur 100 pages max
    avec mise à jour en direct de la barre de progression Streamlit.
    """
    init_db()
    driver = get_driver()

    try:
        for page_idx in range(1, max_pages + 1):
            url = f"https://books.toscrape.com/catalogue/page-{page_idx}.html"

            if status_text:
                status_text.markdown(f"📖 **Books to Scrape : Navigation vers la page {page_idx} / {max_pages}...**")

            driver.get(url)
            time.sleep(0.4)

            containers = driver.find_elements(By.CSS_SELECTOR, "article.product_pod")
            if not containers:
                if status_text:
                    status_text.markdown(f"ℹ️ Fin du catalogue atteinte à la page {page_idx - 1}.")
                break

            # V4 : Nombre de produits sur la page courante
            page_product_count = len(containers)

            # Extraction des liens vers les fiches détails
            book_urls = [
                c.find_element(By.CSS_SELECTOR, "h3 a").get_attribute("href")
                for c in containers
            ]

            for link in book_urls:
                driver.get(link)
                time.sleep(0.2)

                try:
                    # V1 Titre
                    title = driver.find_element(By.CSS_SELECTOR, "div.product_main h1").text.strip()
                    # V2 Prix
                    price = clean_num(driver.find_element(By.CSS_SELECTOR, "p.price_color").text)
                    # V3 Disponibilité
                    avail_txt = driver.find_element(By.CSS_SELECTOR, "p.availability").text.lower()
                    availability = "en stock" if "in stock" in avail_txt else "rupture de stock"
                    # V5 Note
                    r_elem = driver.find_element(By.CSS_SELECTOR, "p.star-rating")
                    r_cls = r_elem.get_attribute("class").split()[-1]
                    rating = RATING_MAP.get(r_cls, 0)
                    # V6 Nombre de reviews
                    try:
                        rev_elem = driver.find_element(By.XPATH, "//table//tr[th[text()='Number of reviews']]/td")
                        reviews = int(rev_elem.text.strip())
                    except Exception:
                        reviews = 0
                    # V7 Description
                    try:
                        desc = driver.find_element(By.XPATH, "//div[@id='product_description']/following-sibling::p").text.strip()
                    except Exception:
                        desc = ""
                    # V8 Catégorie
                    try:
                        cat = driver.find_element(By.XPATH, "//ul[@class='breadcrumb']/li/a").text.strip()
                    except Exception:
                        cat = "Inconnue"
                    # V9 Taxe
                    try:
                        tax_elem = driver.find_element(By.XPATH, "//table//tr[th[text()='Tax']]/td")
                        tax = clean_num(tax_elem.text)
                    except Exception:
                        tax = 0.0

                    record = {
                        'title': title, 'price': price, 'availability': availability,
                        'product_count': page_product_count, 'rating': rating,
                        'reviews_count': reviews, 'description': desc,
                        'category': cat, 'tax': tax
                    }
                    insert_book(record)

                except Exception:
                    pass

            # Mise à jour de la barre Streamlit
            if progress_bar:
                progress_fraction = page_idx / max_pages
                pct = int(progress_fraction * 100)
                progress_bar.progress(progress_fraction, text=f"Progression : Page {page_idx}/{max_pages} ({pct}%)")

    finally:
        driver.quit()

    return load_data("Books_table")
