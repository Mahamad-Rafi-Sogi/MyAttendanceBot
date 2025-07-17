from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import traceback
import datetime

# Paths
CHROME_DRIVER_PATH = "/usr/local/bin/chromedriver"
CHROME_BINARY = "/usr/bin/google-chrome"

# Chrome options
options = webdriver.ChromeOptions()
options.add_argument("--headless=new")  # Enable headless mode
options.add_argument("--no-sandbox")
options.add_argument("--disable-gpu")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--window-size=1920,1080")
options.binary_location = CHROME_BINARY
options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.7151.119 Safari/537.36")

# Prompt for credentials
# --- Set your credentials here ---
username = "*********" 
password = "*********"

# Init driver
driver = webdriver.Chrome(service=Service(CHROME_DRIVER_PATH), options=options)
wait = WebDriverWait(driver, 20)

try:
    driver.get("https://**********")
    print("🌐 Opened login page")
    time.sleep(3)
    driver.save_screenshot("page_check.png")

    # Click the iEngage credentials button
    print("🔎 Buttons found on page:")
    buttons = driver.find_elements(By.TAG_NAME, "button")
    for idx, btn in enumerate(buttons):
        try:
            print(f"  [{idx}] '{btn.text.strip()}'")
        except Exception:
            print(f"  [{idx}] <unable to read text>")

    print("➡️ Clicking 'Click here to login via iEngage credentials' button...")
    # Always click the first button (index 0) for iEngage credentials
    try:
        buttons[0].click()
        print(f"✅ Clicked button: '{buttons[0].text.strip()}' (iEngage credentials)")
    except Exception:
        print("❌ Could not click the first button for iEngage credentials.")
        driver.save_screenshot("ad_login_button_not_found.png")
        with open("page_source.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        raise Exception("No login button found to click.")

    # Save screenshot and page source after clicking
    time.sleep(2)
    driver.save_screenshot("after_click_iengage.png")
    with open("after_click_iengage.html", "w", encoding="utf-8") as f:
        f.write(driver.page_source)

    # Switch to new window/tab if it opened
    if len(driver.window_handles) > 1:
        driver.switch_to.window(driver.window_handles[-1])
        print("🔄 Switched to the new login window/tab.")

    # After clicking, wait for login form and fill credentials
    try:
        # Use exact field names from HTML
        user_field = wait.until(EC.presence_of_element_located((By.NAME, "EmpCode")))
        pass_field = wait.until(EC.presence_of_element_located((By.NAME, "Password")))
        user_field.clear()
        pass_field.clear()
        user_field.send_keys(username)
        pass_field.send_keys(password)
        print("📝 Entered credentials using EmpCode and Password fields.")
        # Click the login button by id
        submit_btn = driver.find_element(By.ID, "imgBtnOK")
        submit_btn.click()
        print("🚀 Submitted login form.")
        time.sleep(3)
    except Exception as e:
        print("❌ Could not fill or submit login form.")
        driver.save_screenshot("error_final.png")
        with open("error_final.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        traceback.print_exc()
        raise

    # Wait for possible new window/tab and switch if needed
    time.sleep(2)
    if len(driver.window_handles) > 1:
        driver.switch_to.window(driver.window_handles[-1])
        print("🔄 Switched to the new login window/tab.")

    # Skip attendance on Saturday and Sunday
    if datetime.datetime.today().weekday() >= 5:
        print("🛑 Today is Saturday or Sunday. Attendance will not be marked.")
        exit(0)

    # Wait for manual login completion (if any)
    # No manual prompt, proceed to mark attendance automatically
    try:
        # Wait longer and use flexible XPath for attendance link
        attendance_xpath = "//a[contains(text(), 'Mark Attendance')] | //button[contains(text(), 'Mark Attendance')] | //a[contains(text(), 'Click Here To Mark Attendance')] | //button[contains(text(), 'Click Here To Mark Attendance')]"
        attendance_link = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.XPATH, attendance_xpath))
        )
        driver.execute_script("arguments[0].scrollIntoView();", attendance_link)
        attendance_link.click()
        print(f"✅ Attendance marked on {time.strftime('%Y-%m-%d')}")
    except Exception as e:
        print("ℹ️ Attendance popup not found – maybe already marked.")
        traceback.print_exc()
    finally:
        driver.quit()
        print("👋 Exiting after attendance.")

except Exception:
    print("❌ Automation failed:")
    traceback.print_exc()
    driver.save_screenshot("error_screenshot.png")
    driver.quit()
