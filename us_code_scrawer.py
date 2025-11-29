import os
import pandas as pd

output_path = "data/us_stock_codes.csv"
os.makedirs("data", exist_ok=True)
# ======================================
# If CSV exists → read directly, no Selenium
# ======================================
if os.path.exists(output_path):
    print("Found existing us_stock_codes.csv, loading directly")
    codes = pd.read_csv(output_path)["symbol"].tolist()

else:
    # ======================================
    # First time run → use Selenium to scrape data
    # ======================================
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from webdriver_manager.chrome import ChromeDriverManager
    from selenium.webdriver.common.by import By
    import time

    options = Options()
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    print("Start scraping US stock codes using Selenium...")
    driver.get("https://www.tradingview.com/markets/stocks-usa/market-movers-all-stocks/")
    time.sleep(2)

    # ======================================
    # Close ads if any
    # ======================================
    try:
        close_buttons = driver.find_elements(By.CSS_SELECTOR, "div[class*='tv-dialog__close'], div[class*='js-dialog__close']")
        for btn in close_buttons:
            if btn.is_displayed():
                btn.click()
                print("Closed a popup.")
                time.sleep(1)
    except:
        pass

    # ======================================
    # Keep scrolling until "Load more" button appears
    # ======================================
    while True:
        try:
            load_btn = driver.find_element(By.CLASS_NAME, "content-D4RPB3ZC") # <- Class name for "Load more" button
            print("Load more button found, start loading pages")
            break
        except:
            driver.execute_script("window.scrollBy(0, 1500);")
            time.sleep(0.3)

    # ======================================
    # Keep clicking "Load more" until it disappears
    # ======================================
    while True:
        try:
            load_btn = driver.find_element(By.CLASS_NAME, "content-D4RPB3ZC") # <- Class name for "Load more" button
            time.sleep(0.4)
            load_btn.click()
            print("Scrolling down to load more stock codes")
            time.sleep(2)
        except:
            print("Finished loading all stock codes")
            break

    time.sleep(2)

    # ======================================
    # Scrape all stock codes from the page
    # ======================================
    # elements = driver.find_elements(By.CSS_SELECTOR, "a[href^='/symbols/']") # Select all <a> tags with href starting with /symbols/ # <- Stock code names
    # codes = [e.text.strip() for e in elements if e.text.strip() != ""]

    codes = driver.execute_script("""
        return Array.from(document.querySelectorAll("a[href^='/symbols/']"))
                    .map(e => e.innerText.trim())
                    .filter(t => t !== "" && !t.includes(" "));
    """)
    
    print("Total codes scraped:", len(codes))
    driver.quit()

    # ======================================
    # Save to us_stock_codes.csv
    # ======================================
    pd.DataFrame(codes, columns=["symbol"]).to_csv(output_path, index=False)
    print("Saved to us_stock_codes.csv for future use.")


print("\n First 20 codes:")
print(codes[:20])

print("\n Last 20 codes:")
print(codes[-20:])

print("\n Total codes scraped:", len(codes))
