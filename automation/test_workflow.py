from automation.browser import BrowserManager


with BrowserManager(headless=False) as browser:

    browser.load_demo()

    browser.fill(
        "#search",
        "Chicken Biryani"
    )

    browser.click(
        "#search-button"
    )

    result = browser.get_text(
        "#result"
    )

    print("Result:", result)

    screenshot = browser.screenshot()

    print("Screenshot:", screenshot)

    input(
        "Press Enter to close browser..."
    )