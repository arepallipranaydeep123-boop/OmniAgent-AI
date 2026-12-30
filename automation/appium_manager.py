from pathlib import Path
from uuid import uuid4

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


BASE_DIR = Path(__file__).resolve().parent.parent
SCREENSHOT_DIR = BASE_DIR / "screenshots"


class AppiumManager:

    def __init__(
        self,
        server_url="http://127.0.0.1:4723",
        device_id=None
    ):

        options = UiAutomator2Options()
        options.platform_name = "Android"
        options.automation_name = "UiAutomator2"
        options.device_name = "Android"
        options.app_package = "com.android.settings"
        options.app_activity = ".MainSettings"
        options.app_wait_activity = "*"
        options.no_reset = True
        options.new_command_timeout = 600

        if device_id:

            options.udid = device_id

        self.driver = webdriver.Remote(
            command_executor=server_url,
            options=options
        )


    def __enter__(self):

        return self


    def __exit__(self, exc_type, exc_value, traceback):

        self.driver.quit()


    def _scroll(self, direction):

        size = self.driver.get_window_size()
        margin_x = size["width"] // 10
        margin_y = size["height"] // 10

        return self.driver.execute_script(
            "mobile: scrollGesture",
            {
                "left": margin_x,
                "top": margin_y,
                "width": size["width"] - 2 * margin_x,
                "height": size["height"] - 2 * margin_y,
                "direction": direction,
                "percent": 0.75
            }
        )


    def scroll_down(self):

        return self._scroll("down")


    def scroll_up(self):

        return self._scroll("up")


    def fill_search(self, text):

        search_field = WebDriverWait(
            self.driver,
            10
        ).until(
            EC.visibility_of_element_located(
                (
                    AppiumBy.CLASS_NAME,
                    "android.widget.EditText"
                )
            )
        )

        search_field.clear()
        search_field.send_keys(text)


    def screenshot(self):

        SCREENSHOT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        filename = SCREENSHOT_DIR / f"appium_{uuid4().hex}.png"

        if not self.driver.save_screenshot(str(filename)):

            raise RuntimeError(
                "Screenshot capture failed."
            )

        return str(filename)
