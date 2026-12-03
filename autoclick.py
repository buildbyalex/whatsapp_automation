import pyautogui
import time

print("Starting in 10 seconds, move your mouse window/screen to make sure the target is visible...")
time.sleep(10)

try:
    # Locate the center of the send button image on the screen
    location = pyautogui.locateCenterOnScreen('/home/ac/WA automation/tutorial/send_button.png', confidence=0.8)  # Adjust confidence if needed

    if location is not None:
        print(f"Found send button at: {location}")
        # Move mouse to center of the located image and click
        pyautogui.moveTo(location.x, location.y, duration=0.5)
        pyautogui.click()
        print("Clicked the send button!")
    else:
        print("Send button image NOT found on the screen. Make sure it's visible and try again.")

except Exception as e:
    print(f"Error during image location or clicking: {e}")
#Point(x=np.int64(1870), y=np.int64(985))