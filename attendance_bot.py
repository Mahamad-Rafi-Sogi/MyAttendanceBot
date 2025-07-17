from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import traceback

# Paths
CHROME_DRIVER_PATH = "/usr/local/bin/chromedriver"
CHROME_BINARY = "/usr/bin/google-chrome"

# Chrome options
options = webdriver.ChromeOptions()
# Comment this if headless is not required
# options.add_argument("--headless=new")
options.add_argument("--no-sandbox")
options.add_argument("--disable-gpu")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--window-size=1920,1080")
options.binary_location = CHROME_BINARY
options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.7151.119 Safari/537.36")

# Init driver
driver = webdriver.Chrome(service=Service(CHROME_DRIVER_PATH), options=options)
wait = WebDriverWait(driver, 20)

try:
    driver.get("https://********************")
    print("🌐 Opened login page")

    time.sleep(3)
    driver.save_screenshot("page_check.png")

    # Debug: Print all button texts
    buttons = driver.find_elements(By.TAG_NAME, "button")
    print("🔎 Buttons found on page:")
    for idx, btn in enumerate(buttons):
        try:
            print(f"  [{idx}] '{btn.text.strip()}'")
        except Exception:
            print(f"  [{idx}] <unable to read text>")

    try:
        # Try to find the AD login button first
        ad_login_button = None
        try:
            ad_login_button = wait.until(EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'login with ad credentials')]")
            ))
        except Exception:
            pass
        if ad_login_button:
            ad_login_button.click()
            print("✅ Clicked 'Login with AD credentials'")
        else:
            print("❌ 'Login with AD credentials' button not found. Trying first available button...")
            # Try clicking the first button with non-empty text
            buttons = driver.find_elements(By.TAG_NAME, "button")
            clicked = False
            for btn in buttons:
                if btn.text.strip():
                    btn.click()
                    print(f"✅ Clicked button: '{btn.text.strip()}'")
                    clicked = True
                    break
            if not clicked:
                print("❌ No clickable button with text found.")
                driver.save_screenshot("ad_login_button_not_found.png")
                with open("page_source.html", "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                raise Exception("No login button found to click.")

            # After clicking, wait for login form and fill credentials
            try:
                username_field = wait.until(EC.presence_of_element_located((By.NAME, "username")))
                password_field = wait.until(EC.presence_of_element_located((By.NAME, "password")))
                username_field.clear()
                password_field.clear()
                username_field.send_keys("YOUR_USERNAME")  # <-- Replace with your username
                password_field.send_keys("YOUR_PASSWORD")  # <-- Replace with your password
                print("📝 Entered credentials.")
                # Try to find and click the login/submit button
                submit_btn = driver.find_element(By.XPATH, "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'login') or @type='submit']")
                submit_btn.click()
                print("🚀 Submitted login form.")
                time.sleep(3)
            except Exception as e:
                print("❌ Could not fill or submit login form.")
                driver.save_screenshot("error_final.png")
                traceback.print_exc()
                raise

    # Wait for possible new window/tab and switch if needed
    time.sleep(2)
    if len(driver.window_handles) > 1:
        driver.switch_to.window(driver.window_handles[-1])
        print("🔄 Switched to the new login window/tab.")

    # Wait for manual login completion
    print("⏳ Please complete Microsoft login in the opened Chrome window (including Authenticator if prompted)...")
    input("🔐 Press Enter here after login is complete and you see the dashboard: ")

    try:
        attendance_link = wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//div[@class='modal-body']//a[text()='Click Here To Mark Attendance']")
        ))
        attendance_link.click()
        print(f"✅ Attendance marked on {time.strftime('%Y-%m-%d')}")
    except:
        print("ℹ️ Attendance popup not found – maybe already marked.")

except Exception:
    print("❌ Automation failed:")
    traceback.print_exc()
    driver.save_screenshot("error_screenshot.png")

finally:
    driver.quit()