import time
import os
import requests
from collections import Counter
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from deep_translator import GoogleTranslator

def setup_driver(local=True, caps=None):
    if local:
        options = webdriver.ChromeOptions()
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
    else:
        pass 
    return driver

def scrape_elpais(driver):
    try:
        print("Navigating directly to Opinion section...")
        driver.get("https://elpais.com/opinion/")
        try:
            accept_btn = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.ID, "didomi-notice-agree-button")))
            accept_btn.click()
            print("Cookies accepted.")
            time.sleep(2) 
        except Exception:
            print("Cookie banner not found or already accepted.")
        print("Fetching articles...")
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.TAG_NAME, "article"))
        )
        articles = driver.find_elements(By.TAG_NAME, "article")[:5]
        
        scraped_data = []

        for i, article in enumerate(articles):
            print(f"\n--- Processing Article {i+1} ---")
            try:
                title_element = article.find_element(By.CSS_SELECTOR, "h2 > a")
                title_es = title_element.text
            except:
                print("Could not find title.")
                continue
            try:
                content_es = article.find_element(By.CSS_SELECTOR, "p").text
            except:
                content_es = "Content preview not available."

            print(f"Title (ES): {title_es}")
            print(f"Content (ES): {content_es}")
            try:
                img_element = article.find_element(By.TAG_NAME, "img")
                img_url = img_element.get_attribute("src")
                if img_url:
                    img_data = requests.get(img_url).content
                    if not os.path.exists('images'):
                        os.makedirs('images')
                    with open(f'images/article_{i+1}.jpg', 'wb') as handler:
                        handler.write(img_data)
                    print(f"Image saved.")
            except:
                print("No image found.")
            title_en = GoogleTranslator(source='auto', target='en').translate(title_es)
            print(f"Title (EN): {title_en}")
            scraped_data.append(title_en)
        return scraped_data
    except Exception as e:
        print(f"An error occurred: {e}")
        return []
    
def analyze_headers(titles_en):
    all_words = []
    for title in titles_en:
        clean_title = ''.join(e for e in title if e.isalnum() or e.isspace()).lower()
        words = clean_title.split()
        all_words.extend(words)
    word_counts = Counter(all_words)
    found = False
    for word, count in word_counts.items():
        if count > 2:
            print(f"Word: '{word}' | Count: {count}")
            found = True
    if not found:
        print("No words repeated more than twice.")

if __name__ == "__main__":
    driver = setup_driver(local=True)
    translated_titles = scrape_elpais(driver)
    analyze_headers(translated_titles)
    driver.quit()
