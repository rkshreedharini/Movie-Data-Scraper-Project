from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from colorama import Fore, Style
from pyfiglet import figlet_format
import argparse
import sys

def setup_driver(headless: bool = False):
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=options)

def scrape_top250(driver):
    url = "https://www.imdb.com/chart/top/"
    driver.get(url)
    movie_data = []

    try:
        # Wait for the movie table to appear
        rows = WebDriverWait(driver, 20).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "ul.ipc-metadata-list li"))
        )

        for row in rows:
            try:
                title_elem = row.find_element(By.CSS_SELECTOR, "h3.ipc-title__text")
                rating_elem = row.find_element(By.CSS_SELECTOR, "span.ipc-rating-star--rating")

                title = title_elem.text.strip()
                rating = rating_elem.text.strip()

                # Filter out empty rows
                if title and rating:
                    movie_data.append({"Title": title, "Rating": rating})

            except Exception:
                continue

    except Exception as e:
        print("❌ Failed to load movie elements:", e, file=sys.stderr)

    return movie_data

def save_to_csv(data, filepath):
    df = pd.DataFrame(data)
    df.to_csv(filepath, index=False)

def print_banner():
    banner = figlet_format("IMDb Scraper")
    print(Fore.CYAN + banner + Style.RESET_ALL)

def main():
    parser = argparse.ArgumentParser(description="IMDb Top 250 scraper")
    parser.add_argument("--headless", action="store_true", help="Run Chrome in headless mode")
    parser.add_argument("--output", default="imdb_top250.csv", help="Output CSV path")
    args = parser.parse_args()

    print_banner()
    driver = setup_driver(headless=args.headless)
    try:
        data = scrape_top250(driver)
    finally:
        driver.quit()

    if data:
        save_to_csv(data, args.output)
        print(f"Saved {len(data)} movies to {args.output}")
    else:
        print("No data scraped.", file=sys.stderr)

if __name__ == "__main__":
    main()