import re
import shutil
import subprocess

from pathlib import Path
from uuid import uuid4

from security.android_policy import (
    is_allowed_package,
    is_test_package,
    validate_coordinates,
    validate_text
)


BASE_DIR = Path(__file__).resolve().parent.parent

SCREENSHOT_DIR = BASE_DIR / "screenshots"

SCREENSHOT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


class AndroidManager:

    def __init__(self, serial=None):

        self.adb = shutil.which("adb")

        if not self.adb:

            raise RuntimeError(
                "ADB not found. Check PATH."
            )

        self.serial = serial


    def _run(self, *args):

        command = [self.adb]

        if self.serial:

            command.extend([
                "-s",
                self.serial
            ])

        command.extend(args)

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=30,
            check=True
        )

        return result.stdout.strip()


    def list_devices(self):

        result = subprocess.run(
            [self.adb, "devices"],
            capture_output=True,
            text=True,
            timeout=15,
            check=True
        )

        devices = []

        for line in result.stdout.splitlines()[1:]:

            parts = line.split()

            if len(parts) >= 2:

                devices.append({
                    "serial": parts[0],
                    "status": parts[1]
                })

        return devices


    def connect(self):

        devices = [
            device
            for device in self.list_devices()
            if device["status"] == "device"
        ]

        if self.serial:

            devices = [
                device
                for device in devices
                if device["serial"] == self.serial
            ]

        if len(devices) != 1:

            raise RuntimeError(
                "Connect exactly one authorized device "
                "or specify its serial."
            )

        self.serial = devices[0]["serial"]

        return self.serial


    def device_info(self):

        self.connect()

        return {
            "serial": self.serial,

            "model": self._run(
                "shell",
                "getprop",
                "ro.product.model"
            ),

            "android_version": self._run(
                "shell",
                "getprop",
                "ro.build.version.release"
            )
        }


    def list_packages(self):

        self.connect()

        output = self._run(
            "shell",
            "pm",
            "list",
            "packages"
        )

        return [
            line.removeprefix("package:")
            for line in output.splitlines()
            if line.startswith("package:")
        ]


    def is_installed(self, package):

        return package in self.list_packages()


    def launch_app(self, package):

        self.connect()

        if not is_allowed_package(package):

            raise PermissionError(
                "Application is not approved."
            )

        if not self.is_installed(package):

            return {
                "status": "not_installed",
                "package": package
            }

        output = self._run(
            "shell",
            "monkey",
            "-p",
            package,
            "-c",
            "android.intent.category.LAUNCHER",
            "1"
        )

        success = "Events injected: 1" in output

        return {
            "status": (
                "launch_requested"
                if success
                else "launch_failed"
            ),
            "package": package
        }


    def current_package(self):

        self.connect()

        output = self._run(
            "shell",
            "dumpsys",
            "activity",
            "activities"
        )

        for line in output.splitlines():

            if (
                "mResumedActivity" in line
                or "topResumedActivity" in line
            ):

                match = re.search(
                    r"([\w.]+)/[\w.$]+",
                    line
                )

                if match:

                    return match.group(1)

        return None


    def _require_test_app(self):

        if not is_test_package(
            self.current_package()
        ):

            raise PermissionError(
                "Open Android Settings before "
                "testing interactive actions."
            )


    def tap(self, x, y):

        self._require_test_app()

        if not validate_coordinates(x, y):

            raise ValueError(
                "Invalid coordinates."
            )

        self._run(
            "shell",
            "input",
            "tap",
            str(x),
            str(y)
        )

        return {"status": "tap_requested"}


    def swipe(self, x1, y1, x2, y2):

        self._require_test_app()

        if not (
            validate_coordinates(x1, y1)
            and validate_coordinates(x2, y2)
        ):

            raise ValueError(
                "Invalid swipe coordinates."
            )

        self._run(
            "shell",
            "input",
            "swipe",
            str(x1),
            str(y1),
            str(x2),
            str(y2),
            "500"
        )

        return {"status": "swipe_requested"}


    def type_text(self, text):

        self._require_test_app()

        if not validate_text(text):

            raise ValueError(
                "Only basic English letters, "
                "numbers and spaces are supported."
            )

        encoded = text.replace(" ", "%s")

        self._run(
            "shell",
            "input",
            "text",
            encoded
        )

        return {"status": "typing_requested"}


    def back(self):

        self.connect()

        self._run(
            "shell",
            "input",
            "keyevent",
            "4"
        )


    def home(self):

        self.connect()

        self._run(
            "shell",
            "input",
            "keyevent",
            "3"
        )


    def screen_size(self):

        self.connect()

        return self._run(
            "shell",
            "wm",
            "size"
        )


    def screenshot(self):

        self.connect()

        filename = (
            SCREENSHOT_DIR
            / f"android_{uuid4().hex}.png"
        )

        command = [
            self.adb,
            "-s",
            self.serial,
            "exec-out",
            "screencap",
            "-p"
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            timeout=30,
            check=True
        )

        if not result.stdout.startswith(
            b"\x89PNG\r\n\x1a\n"
        ):

            raise RuntimeError(
                "Screenshot capture failed."
            )

        filename.write_bytes(
            result.stdout
        )

        return str(filename)