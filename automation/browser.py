
import asyncio
import os
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import sync_playwright

from security.browser_policy import validate_url


BASE_DIR = Path(__file__).resolve().parent.parent

SCREENSHOT_DIR = BASE_DIR / "screenshots"

SCREENSHOT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


class BrowserManager:

    def __init__(self, headless=False):

        self.headless = headless

        self.playwright = None

        self.browser = None

        self.context = None

        self.page = None

        self.demo_mode = False


    def start(self):

        if self.browser is not None:
            return

        if os.name == "nt":

            event_loop_policy = (
                asyncio.get_event_loop_policy()
            )

            asyncio.set_event_loop_policy(
                asyncio.WindowsProactorEventLoopPolicy()
            )

            try:

                self.playwright = (
                    sync_playwright().start()
                )

            finally:

                asyncio.set_event_loop_policy(
                    event_loop_policy
                )

        else:

            self.playwright = (
                sync_playwright().start()
            )

        try:

            self.browser = (
                self.playwright.chromium.launch(
                    headless=self.headless
                )
            )

            self.context = self.browser.new_context(
                viewport={
                    "width": 1280,
                    "height": 720
                },
                accept_downloads=False
            )

            self.context.set_default_timeout(10000)

            self.page = self.context.new_page()

            self.context.route(
                "**/*",
                self._route_request
            )

        except Exception:

            self.close()

            raise


    def _route_request(self, route):

        request = route.request

        # Block unapproved document navigation.

        if request.is_navigation_request():

            if not validate_url(request.url):

                route.abort()

                return

        # Allow only read-oriented HTTP requests.

        if request.method not in ["GET", "HEAD"]:

            route.abort()

            return

        route.continue_()


    def navigate(self, url: str):

        if not validate_url(url):

            raise ValueError(
                "URL is not approved."
            )

        self.start()

        self.demo_mode = False

        self.page.goto(
            url,
            wait_until="domcontentloaded",
            timeout=30000
        )

        if not validate_url(self.page.url):

            raise ValueError(
                "Navigation destination blocked."
            )

        return {
            "status": "page_loaded",
            "title": self.page.title(),
            "url": self.page.url
        }


    def load_demo(self):

        self.start()

        html_file = (
            BASE_DIR / "automation" / "demo.html"
        )

        html = html_file.read_text(
            encoding="utf-8"
        )

        self.page.set_content(html)

        self.demo_mode = True


    def click(self, selector: str):

        if not self.demo_mode:

            raise PermissionError(
                "Clicking is restricted to the demo page."
            )

        self.page.locator(selector).click()

        return {
            "status": "clicked",
            "selector": selector
        }


    def fill(self, selector: str, text: str):

        if not self.demo_mode:

            raise PermissionError(
                "Form filling is restricted to the demo page."
            )

        self.page.locator(selector).fill(text)

        return {
            "status": "filled",
            "selector": selector
        }


    def press(self, selector: str, key: str):

        if not self.demo_mode:

            raise PermissionError(
                "Keyboard interaction is restricted."
            )

        self.page.locator(selector).press(key)


    def get_text(self, selector="body"):

        return self.page.locator(
            selector
        ).inner_text()


    def screenshot(self):

        filename = (
            SCREENSHOT_DIR
            / f"{uuid4().hex}.png"
        )

        self.page.screenshot(
            path=str(filename),
            full_page=False
        )

        return str(filename)


    def close(self):

        try:

            if self.context:

                self.context.close()

        finally:

            try:

                if self.browser:

                    self.browser.close()

            finally:

                if self.playwright:

                    self.playwright.stop()

                self.context = None

                self.browser = None

                self.playwright = None

                self.page = None

                self.demo_mode = False


    def __enter__(self):

        self.start()

        return self


    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback
    ):

        self.close()