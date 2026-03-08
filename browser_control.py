# browser_control.py - Control Chrome with Selenium

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

# Global browser instance
driver = None

def start_browser():
    """Start Chrome browser"""
    global driver
    if driver is None:
        driver = webdriver.Chrome()
    return driver

def search_google(query):
    """Search Google and return results"""
    try:
        browser = start_browser()
        browser.get("https://www.google.com")
        
        # Find search box and search
        search_box = browser.find_element(By.NAME, "q")
        search_box.send_keys(query)
        search_box.send_keys(Keys.RETURN)
        
        time.sleep(2)
        return True, f"Searched for {query}"
    except Exception as e:
        return False, f"Error: {e}"

def click_first_result():
    """Click the first Google result"""
    return click_result_by_index(1)

def click_result_by_index(index=1):
    """Click the Nth search result (1=first, 2=second, etc.)"""
    global driver
    try:
        if driver is None:
            return False, "No browser open. Say 'search for X' first."
        wait = WebDriverWait(driver, 10)
        results = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "h3")))
        if not results:
            return False, "No search results found"
        idx = max(0, min(index - 1, len(results) - 1))
        results[idx].click()
        return True, f"Opened result {index}"
    except Exception as e:
        return False, f"Say 'search for X' first, then 'click first result'. Error: {e}"

def open_youtube_video(search_query):
    """Search and open YouTube video"""
    try:
        browser = start_browser()
        browser.get(f"https://www.youtube.com/results?search_query={search_query.replace(' ', '+')}")
        
        time.sleep(2)
        
        # Click first video
        first_video = browser.find_element(By.ID, "video-title")
        first_video.click()
        
        return True, f"Playing YouTube video: {search_query}"
    except Exception as e:
        return False, f"Error: {e}"

def close_browser():
    """Close the browser"""
    global driver
    if driver:
        driver.quit()
        driver = None
 