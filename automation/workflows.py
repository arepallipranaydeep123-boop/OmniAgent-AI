from automation.browser import BrowserManager

from automation.extractor import PageExtractor


def inspect_website(
    url: str,
    headless=True
):

    with BrowserManager(
        headless=headless
    ) as browser:

        navigation = browser.navigate(url)

        extractor = PageExtractor(
            browser.page
        )

        content = extractor.extract_page()

        screenshot = browser.screenshot()

        return {
            "status": "inspection_completed",
            "navigation": navigation,
            "content": content,
            "screenshot": screenshot
        }


def run_demo_search(
    query: str,
    headless=True
):

    if not query.strip():

        raise ValueError(
            "Search query is required."
        )

    with BrowserManager(
        headless=headless
    ) as browser:

        browser.load_demo()

        browser.fill(
            "#search",
            query
        )

        browser.click(
            "#search-button"
        )

        result = browser.get_text(
            "#result"
        )

        screenshot = browser.screenshot()

        return {
            "status": "demo_completed",
            "query": query,
            "result": result,
            "screenshot": screenshot,
            "external_action_executed": False
        }