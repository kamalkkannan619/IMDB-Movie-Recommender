import pandas as pd
import time
import json
import re

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options

options = Options()
options.add_argument("--start-maximized")

driver = webdriver.Chrome(options=options)

movie_links = {}
movies_data = []

def check_verification():
    page = driver.page_source.lower()

    if "verify you are human" in page or "captcha" in page:
        input("Complete verification in Chrome, then press ENTER here...")

def get_storyline(url):
    try:
        driver.get(url)
        time.sleep(4)
        check_verification()

        selectors = [
            '[data-testid="plot-xl"]',
            '[data-testid="plot-l"]',
            '[data-testid="plot-summary"]'
        ]

        for selector in selectors:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)

            for element in elements:
                story = element.text.strip()

                if len(story) > 30:
                    return story

        scripts = driver.find_elements(
            By.CSS_SELECTOR,
            'script[type="application/ld+json"]'
        )

        for script in scripts:
            try:
                data = json.loads(script.get_attribute("innerHTML"))

                if isinstance(data, dict):
                    story = data.get("description", "")

                    if len(story) > 30:
                        return story
            except:
                continue

        return ""

    except Exception as error:
        print("Storyline error:", error)
        return ""

try:
    # STEP 1: Collect 2024 Indian movie links

    for start in [1, 51, 101]:

        url = (
            "https://www.imdb.com/search/title/"
            "?title_type=feature"
            "&release_date=2024-01-01,2024-12-31"
            "&countries=IN"
            f"&start={start}"
        )

        print("\nOpening:", url)

        driver.get(url)
        time.sleep(5)
        check_verification()

        links = driver.find_elements(
            By.CSS_SELECTOR,
            "a.ipc-title-link-wrapper[href*='/title/tt']"
        )

        print("Movie links found on page:", len(links))

        for link_element in links:
            try:
                link = link_element.get_attribute("href")

                try:
                    name = link_element.find_element(
                        By.CSS_SELECTOR, "h3"
                    ).text.strip()
                except:
                    name = link_element.text.strip()

                name = re.sub(r"^\d+\.\s*", "", name)

                if name and link:
                    link = link.split("?")[0]
                    movie_links[link] = name

            except:
                continue

    print("\nTotal movie links:", len(movie_links))

    # STEP 2: Collect storylines

    for index, (url, name) in enumerate(movie_links.items(), start=1):

        print(f"\n{index}/{len(movie_links)} - {name}")

        storyline = get_storyline(url)

        if storyline:
            movies_data.append({
                "Movie Name": name,
                "Storyline": storyline
            })
            print("Storyline collected.")
        else:
            print("Storyline not available.")

        pd.DataFrame(movies_data).to_csv(
            "movies_2024.csv",
            index=False
        )

        time.sleep(2)

    print("\nScraping completed!")
    print("Total movie links:", len(movie_links))
    print("Movies with storylines:", len(movies_data))
    print("Saved as movies_2024.csv")

except Exception as error:
    print("Error:", error)

finally:
    input("\nPress ENTER to close browser...")
    driver.quit() 