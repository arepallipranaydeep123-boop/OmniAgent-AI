import sys

from playwright.sync_api import sync_playwright


sys.stdout.reconfigure(errors="backslashreplace")


with sync_playwright() as playwright:

    browser = playwright.chromium.launch(
        headless=False
    )

    page = browser.new_page()

    page.goto("https://example.com")

    print("Page title:", page.title())

    print("Page URL:", page.url)

    print("Page content:")
    print(page.locator("body").inner_text())

    page.wait_for_timeout(5000)

    browser.close()
