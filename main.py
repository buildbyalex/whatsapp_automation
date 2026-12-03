import time
import os
import pyautogui
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from excel_utils import ExcelManagerODS

# ==== USER CONFIG ====
FIREFOX_PROFILE_PATH = 
GECKODRIVER_PATH = 
ATTACHMENT_PATH = 
EXCEL_FILE = 
MAX_ATTEMPTS = 100
COUNTRY_CODE_PREFIX = 
# =====================

if not os.path.isfile(ATTACHMENT_PATH):
    raise FileNotFoundError(f"Attachment file not found: {ATTACHMENT_PATH}")

excel_manager = ExcelManagerODS(EXCEL_FILE)
contacts = excel_manager.get_contacts()

options = Options()
options.profile = FIREFOX_PROFILE_PATH
service = Service(executable_path=GECKODRIVER_PATH)

print("[+] Starting Firefox with your WhatsApp Web profile...")
driver = webdriver.Firefox(service=service, options=options)
driver.maximize_window()

def wait_for_dialog_handling(driver, max_wait=30, wait_step=2):
    start_time = time.time()
    while True:
        try:
            continue_buttons = driver.find_elements(By.XPATH,
                "//div[@role='dialog']//button[normalize-space(text())='Continue' or contains(., 'START CHAT')]"
            )
            if continue_buttons:
                print("[*] 'Continue' button found, clicking it...")
                continue_buttons[0].click()
                time.sleep(1)
                use_whatsapp_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Use WhatsApp Web')]")
                if use_whatsapp_buttons:
                    print("[*] 'Use WhatsApp Web' button found, clicking it...")
                    use_whatsapp_buttons[0].click()
                    time.sleep(1)
                continue

            cancel_buttons = driver.find_elements(By.XPATH,
                "//div[@role='dialog']//button[normalize-space(text())='Cancel']"
            )
            if cancel_buttons and not continue_buttons:
                print("[*] Only 'Cancel' button present; waiting for dialog to close...")
                elapsed = time.time() - start_time
                if elapsed > max_wait:
                    print("[!] Dialog did not close in max wait; continuing anyway.")
                    return True
                time.sleep(wait_step)
                continue

            print("[✓] Dialog gone or never appeared; proceeding...")
            return True
        except Exception as e:
            print(f"[!] Exception in dialog handling: {e}")
            return False

def is_number_invalid(driver, timeout=5):
    try:
        _ = WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((
                By.XPATH,
                "//*[contains(text(), 'Phone number shared via url is invalid.')]"
            ))
        )
        print("[!] Invalid phone number detected.")
        return True
    except TimeoutException:
        return False

def ensure_input_box_clickable(driver, input_element, retries=5, delay=1):
    from selenium.common.exceptions import ElementClickInterceptedException
    from selenium.webdriver.common.keys import Keys
    for i in range(retries):
        try:
            input_element.click()
            return True
        except ElementClickInterceptedException:
            print(f"[!] Input box click intercepted, attempt {i+1}/{retries}, trying to close overlay...")
            try:
                driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
                time.sleep(delay)
            except Exception:
                pass
            overlays = driver.find_elements(By.XPATH, "//button[normalize-space(text())='Cancel' or contains(text(),'Close')]")
            for button in overlays:
                try:
                    button.click()
                    print("[*] Closed overlay...")
                    time.sleep(delay)
                except Exception:
                    pass
    return False

def wait_for_single_tick(driver, timeout=10):
    try:
        WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((By.XPATH, "//span[@data-icon='msg-time']"))
        )
        print("[✓] Single tick detected.")
        return True
    except TimeoutException:
        print("[!] Single tick did not appear in time.")
        return False

def format_number_with_prefix(number):
    # Remove leading '+' or zeros if any
    number = number.lstrip('+').lstrip('0')
    if not number.startswith("91"):
        return "91" + number
    return number


success_count = 0
fail_count = 0
skip_count = 0
invalid_count = 0
total_attempts = 0

try:
    for contact in contacts:
        original_number = contact['number']
        formatted_number = format_number_with_prefix(original_number)
        
        status = (contact['status'] or "").lower()
        row = contact['row']
        name = contact.get('name') or ''

        if total_attempts >= MAX_ATTEMPTS:
            print(f"[!] Reached max attempts ({MAX_ATTEMPTS}). Stopping.")
            break

        if status in ['ok', 'sent already']:
            print(f"[~] Skipping {original_number} (status: {status}).")
            skip_count += 1
            total_attempts += 1
            continue

        print(f"\n--- Row {row} | Number: {original_number} (formatted: {formatted_number}) | Name: {name} ---")
        wa_url = f"https://web.whatsapp.com/send?phone={formatted_number}"
        print(f"[+] Loading contact with driver.get(): {wa_url}")
        driver.get(wa_url)
        time.sleep(5)  # Wait for page load

        if is_number_invalid(driver):
            excel_manager.update_status(row, "doesn't exist")
            invalid_count += 1
            total_attempts += 1
            continue

        if not wait_for_dialog_handling(driver):
            print("[!] Dialog handling failed, skipping.")
            excel_manager.update_status(row, "check")
            fail_count += 1
            total_attempts += 1
            continue

        try:
            input_box = WebDriverWait(driver, 20).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true" and @data-tab="10"]'))
            )
        except TimeoutException:
            print("[!] Chat input box not found, skipping.")
            excel_manager.update_status(row, "check")
            fail_count += 1
            total_attempts += 1
            continue

        try:
            attach_button = WebDriverWait(driver, 15).until(
                EC.element_to_be_clickable((By.XPATH, "//button[@title='Attach']"))
            )
            driver.execute_script("arguments[0].scrollIntoView(true);", attach_button)
            time.sleep(0.5)
            attach_button.click()
            time.sleep(1)
        except TimeoutException:
            print("[!] Attach button not found, skipping.")
            excel_manager.update_status(row, "check")
            fail_count += 1
            total_attempts += 1
            continue

        ext = os.path.splitext(ATTACHMENT_PATH)[1].lower()
        if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.mp4', '.3gp', '.mov']:
            file_input_xpath = '//input[@accept="image/*,video/mp4,video/3gpp,video/quicktime"]'
        else:
            file_input_xpath = '//input[@accept="*"]'

        try:
            file_input = WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.XPATH, file_input_xpath))
            )
            file_input.send_keys(ATTACHMENT_PATH)
        except TimeoutException:
            print("[!] File input not found, skipping.")
            excel_manager.update_status(row, "check")
            fail_count += 1
            total_attempts += 1
            continue

        time.sleep(3)  # Wait for preview to load

        if not ensure_input_box_clickable(driver, input_box):
            print("[!] Could not focus chat input, skipping.")
            excel_manager.update_status(row, "check")
            fail_count += 1
            total_attempts += 1
            continue

        input_box.click()
        time.sleep(0.3)
        pyautogui.press('enter')
        print("[*] Pressed Enter via PyAutoGUI to send attachment.")

        if wait_for_single_tick(driver, timeout=10):
            status_to_set = "ok"
            success_count += 1
        else:
            status_to_set = "check"
            fail_count += 1

        excel_manager.update_status(row, status_to_set)
        total_attempts += 1
        print(f"Status for {original_number}: {status_to_set}")
        excel_manager.save()

except Exception as e:
    print(f"[X] Unexpected error: {e}")

print("\n=== Summary ===")
print(f"Success: {success_count}, Fail: {fail_count}, Skipped: {skip_count}, Invalid: {invalid_count}, Total Attempts: {total_attempts}")
print("[*] Automation complete. Browser remains open for manual review.")
# Browser is intentionally left open.
