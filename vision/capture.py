import subprocess

from pathlib import Path
from uuid import uuid4

import mss
import mss.tools


BASE_DIR = Path(__file__).resolve().parent.parent

SCREENSHOT_DIR = BASE_DIR / "screenshots"

SCREENSHOT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def capture_android():

    filename = SCREENSHOT_DIR / (
        f"android_{uuid4().hex}.png"
    )

    result = subprocess.run(

        [
            "adb",
            "exec-out",
            "screencap",
            "-p"
        ],

        capture_output=True,

        timeout=30,

        check=True
    )

    if not result.stdout.startswith(
        b"\x89PNG\r\n\x1a\n"
    ):

        raise RuntimeError(
            "Invalid Android screenshot."
        )

    filename.write_bytes(
        result.stdout
    )

    return str(filename)


def capture_desktop():

    filename = SCREENSHOT_DIR / (
        f"desktop_{uuid4().hex}.png"
    )

    with mss.mss() as screen:

        monitor = screen.monitors[1]

        screenshot = screen.grab(monitor)

        mss.tools.to_png(

            screenshot.rgb,

            screenshot.size,

            output=str(filename)
        )

    return str(filename)