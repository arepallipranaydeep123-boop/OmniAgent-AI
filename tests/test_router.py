import unittest

from unittest.mock import patch

from agent.router import execute_task
from security.permissions import is_safe_url


class TestRouter(unittest.TestCase):

    def test_approved_url(self):

        self.assertTrue(
            is_safe_url(
                "https://www.youtube.com/"
            )
        )

    def test_blocked_url(self):

        self.assertFalse(
            is_safe_url(
                "https://unknown-example.com/"
            )
        )

    def test_fake_domain(self):

        self.assertFalse(
            is_safe_url(
                "https://www.youtube.com.example.com/"
            )
        )

    def test_no_approval(self):

        result = execute_task(
            {
                "application": "instagram",
                "action": "open"
            }
        )

        self.assertEqual(
            result["status"],
            "awaiting_approval"
        )

    @patch("tools.launcher.webbrowser.open")
    def test_open_application(self, mock_open):

        mock_open.return_value = True

        result = execute_task(
            {
                "application": "instagram",
                "action": "open"
            },
            approved=True
        )

        self.assertEqual(
            result["status"],
            "launch_requested"
        )

        mock_open.assert_called_once()

    @patch("tools.launcher.webbrowser.open")
    def test_search(self, mock_open):

        mock_open.return_value = True

        result = execute_task(
            {
                "application": "youtube",
                "action": "search",
                "query": "Python tutorials"
            },
            approved=True
        )

        self.assertEqual(
            result["status"],
            "launch_requested"
        )

        self.assertIn(
            "Python+tutorials",
            result["url"]
        )

    def test_food_order(self):

        result = execute_task(
            {
                "application": "swiggy",
                "action": "order",
                "query": "Chicken biryani",
                "budget": 250
            },
            approved=True
        )

        self.assertEqual(
            result["status"],
            "draft_prepared"
        )

        self.assertFalse(
            result["external_action_executed"]
        )

    def test_unsupported_app(self):

        result = execute_task(
            {
                "application": "unknown",
                "action": "open"
            }
        )

        self.assertEqual(
            result["status"],
            "unsupported"
        )


if __name__ == "__main__":
    unittest.main()