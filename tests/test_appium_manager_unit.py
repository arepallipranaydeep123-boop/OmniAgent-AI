import unittest
from unittest.mock import Mock, patch

from automation.appium_manager import AppiumManager


class AppiumManagerTests(unittest.TestCase):

    @patch("automation.appium_manager.webdriver.Remote")
    def test_creates_settings_session_for_selected_device(self, remote):

        manager = AppiumManager(device_id="test-device")

        options = remote.call_args.kwargs["options"]

        self.assertEqual(options.platform_name, "Android")
        self.assertEqual(
            options.to_capabilities()["appium:automationName"],
            "UiAutomator2"
        )
        self.assertEqual(options.app_package, "com.android.settings")
        self.assertEqual(options.app_activity, ".MainSettings")
        self.assertEqual(options.udid, "test-device")


    @patch("automation.appium_manager.webdriver.Remote")
    def test_context_manager_quits_driver(self, remote):

        with AppiumManager() as manager:

            self.assertIs(manager.driver, remote.return_value)

        manager.driver.quit.assert_called_once_with()


    def test_scroll_down_uses_device_screen_bounds(self):

        manager = object.__new__(AppiumManager)
        manager.driver = Mock()
        manager.driver.get_window_size.return_value = {
            "width": 1080,
            "height": 2400
        }

        manager.scroll_down()

        manager.driver.execute_script.assert_called_once_with(
            "mobile: scrollGesture",
            {
                "left": 108,
                "top": 240,
                "width": 864,
                "height": 1920,
                "direction": "down",
                "percent": 0.75
            }
        )


    @patch("automation.appium_manager.WebDriverWait")
    def test_fill_search_clears_and_enters_text(self, wait_class):

        manager = object.__new__(AppiumManager)
        manager.driver = Mock()
        search_field = Mock()
        wait_class.return_value.until.return_value = search_field

        manager.fill_search("Battery")

        search_field.clear.assert_called_once_with()
        search_field.send_keys.assert_called_once_with("Battery")


if __name__ == "__main__":

    unittest.main()
