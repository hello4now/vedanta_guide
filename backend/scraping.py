import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def scrape_youtube_ask_summaries(playlist_url, user_data_dir):
    """
    Scrapes AI summaries from the YouTube 'Ask' feature for videos in a playlist.
    Requires a pre-authenticated Chrome profile path.
    """
    chrome_options = Options()
    chrome_options.add_argument(f"--user-data-dir={user_data_dir}")
    driver = webdriver.Chrome(options=chrome_options)
    wait = WebDriverWait(driver, 15)

    try:
        driver.get(playlist_url)
        video_elements = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "ytd-playlist-video-renderer a#video-title")))
        video_urls = [v.get_attribute("href").split('&')[0] for v in video_elements]

        ingest_data = []
        for url in video_urls:
            driver.get(url)
            try:
                # Locate and click the 'Ask' button (AI feature)
                ask_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[contains(@aria-label, 'Ask')]")))
                ask_button.click()

                # Extract the summary text from the AI panel
                summary_container = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "yt-ask-ai-renderer #content")))
                raw_text = summary_container.text
                
                # Text processing: normalize whitespace
                processed_text = " ".join(raw_text.split()).strip()

                ingest_data.append({
                    "url": url,
                    "summary": processed_text
                })
            except Exception:
                continue

        with open("ingest_queue.json", "w", encoding="utf-8") as f:
            json.dump(ingest_data, f, indent=4)

    finally:
        driver.quit()
