from automation.android import AndroidManager

android = AndroidManager()

android.connect()

print("Device connected successfully")

print(android.device_info())

print(android.screen_size())

android.launch_app("com.android.settings")

input("Press Enter when Settings is open...")

android.swipe(500, 1800, 500, 500)

print("Scrolling down completed")

input("Press Enter to scroll up...")

android.swipe(500, 500, 500, 1800)

print("Scrolling up completed")

input("Manually open Settings search and press Enter...")

android.type_text("Battery")

print("Typing completed")

path = android.screenshot()

print("Screenshot saved:", path)

input("Press Enter to return Home...")

android.home()
