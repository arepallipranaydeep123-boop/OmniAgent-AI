from automation.appium_manager import AppiumManager

with AppiumManager() as appium:

    print("Appium connected successfully")

    print("Current app:", appium.driver.current_package)

    input("Press Enter to scroll down...")

    appium.scroll_down()

    print("Scrolling completed")

    input("Manually open Settings search and press Enter...")

    appium.fill_search("Battery")

    print("Text entered successfully")

    print("Screenshot:", appium.screenshot())

    input("Press Enter to close session...")