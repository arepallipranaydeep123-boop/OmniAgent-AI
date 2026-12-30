import unittest
from unittest.mock import Mock, patch

from adapters.android_adapter import AndroidAdapter


class AndroidAdapterTests(unittest.TestCase):

    @patch("adapters.android_adapter.subprocess.run")
    def test_open_app_launches_registered_installed_app(self, run):

        run.side_effect = [
            Mock(stdout="package:/data/app/instagram.apk"),
            Mock(stdout="Events injected: 1", returncode=0)
        ]
        adapter = AndroidAdapter("instagram")

        result = adapter.open_app()

        self.assertEqual(result["status"], "launch_requested")
        self.assertEqual(result["package"], "com.instagram.android")
        self.assertEqual(run.call_count, 2)


    @patch("adapters.android_adapter.subprocess.run")
    def test_open_app_reports_unregistered_application(self, run):

        adapter = AndroidAdapter("unknown")

        result = adapter.open_app()

        self.assertEqual(result["status"], "unsupported")
        run.assert_not_called()


    @patch("adapters.android_adapter.subprocess.run")
    def test_open_app_reports_missing_application(self, run):

        run.return_value = Mock(stdout="")
        adapter = AndroidAdapter("instagram")

        result = adapter.open_app()

        self.assertEqual(result["status"], "failed")
        self.assertEqual(
            result["message"],
            "Application not installed or device unavailable"
        )
        run.assert_called_once()


    @patch("adapters.android_adapter.subprocess.run")
    def test_prepare_requires_confirmation_without_running_external_action(
        self,
        run
    ):

        adapter = AndroidAdapter("instagram")

        result = adapter.prepare({
            "action": "search",
            "query": "Battery"
        })

        self.assertTrue(result["requires_confirmation"])
        self.assertFalse(result["external_action_executed"])
        run.assert_not_called()


if __name__ == "__main__":

    unittest.main()
