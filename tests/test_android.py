import json

from automation.android import AndroidManager


android = AndroidManager()

print("\nConnected devices:")

print(
    json.dumps(
        android.list_devices(),
        indent=4
    )
)

print("\nDevice information:")

print(
    json.dumps(
        android.device_info(),
        indent=4
    )
)

print("\nScreen resolution:")

print(android.screen_size())

print("\nLaunching Android Settings:")

print(
    android.launch_app(
        "com.android.settings"
    )
)

input(
    "\nPress Enter when Settings is visible..."
)

print(
    "Current application:",
    android.current_package()
)

print(
    "Screenshot:",
    android.screenshot()
)
