import subprocess

from adapters.base import BaseAdapter
from automation.android_registry import get_package


class AndroidAdapter(BaseAdapter):

    def __init__(self, application):
        self.application = application
        self.package = get_package(application)

    def open_app(self):

        if not self.package:
            return {
                "status": "unsupported",
                "message": "Application not registered"
            }

        try:
            check = subprocess.run(
                ["adb", "shell", "pm", "path", self.package],
                capture_output=True,
                text=True,
                timeout=15
            )

            if "package:" not in check.stdout:
                return {
                    "status": "failed",
                    "message": "Application not installed or device unavailable"
                }

            result = subprocess.run(
                [
                    "adb", "shell", "monkey",
                    "-p", self.package,
                    "-c", "android.intent.category.LAUNCHER",
                    "1"
                ],
                capture_output=True,
                text=True,
                timeout=20
            )

            if (
                result.returncode == 0
                and "Events injected: 1" in result.stdout
            ):
                return {
                    "status": "launch_requested",
                    "application": self.application,
                    "package": self.package
                }

            return {
                "status": "failed",
                "message": result.stdout + result.stderr
            }

        except Exception as error:
            return {
                "status": "error",
                "message": str(error)
            }

    def search(self, query):

        return {
            "status": "manual_search_required",
            "application": self.application,
            "query": query
        }

    def prepare(self, task):

        return {
            "status": "draft_prepared",
            "application": self.application,
            "action": task.get("action"),
            "query": task.get("query"),
            "details": task.get("details", {}),
            "requires_confirmation": True,
            "external_action_executed": False
        }