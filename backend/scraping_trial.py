import json
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager # Optional but recommended

def scrape_youtube_ask_summaries(playlist_url):
    # --- CONFIGURATION ---
    # Replace with your actual path. Example for Windows:
    # user_data = r"C:\Users\YourName\AppData\Local\Google\Chrome\User Data"
    user_data = "C:\\Users\\Owner\\AppData\\Local\\Google\\Chrome\\User Data" 
    profile_name = "Profile 2" # Or "Profile 1", "Profile 2", etc.

    chrome_options = Options()
    
    # Points to the root folder of all Chrome data
    chrome_options.add_argument(f"--user-data-dir={user_data}")
    
    # Points to the specific profile folder (Default, Profile 1, etc.)
    chrome_options.add_argument(f"--profile-directory={profile_name}")

    # Critical for avoiding detection and ensuring the session stays active
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    # Initialize Driver
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        driver.get(playlist_url)
        # Your scraping logic here...
        print("Page loaded using logged-in session.")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        driver.quit()

if __name__ == "__main__":
    scrape_youtube_ask_summaries(playlist_url)
# Run the function
# scrape_youtube_ask_summaries("https://www.youtube.com/playlist?list=...")