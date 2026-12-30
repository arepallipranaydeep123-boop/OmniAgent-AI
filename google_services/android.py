import subprocess


PACKAGES = {

    "youtube": "com.google.android.youtube",

    "gmail": "com.google.android.gm"
}


def open_android_app(application):

    if application not in PACKAGES:

        raise ValueError(
            "Unsupported application."
        )

    try:

        result = subprocess.run(

            [
                "adb",
                "shell",
                "monkey",
                "-p",
                PACKAGES[application],
                "-c",
                "android.intent.category.LAUNCHER",
                "1"
            ],

            capture_output=True,

            text=True,

            timeout=30
        )

        success = (

            result.returncode == 0

            and "Events injected: 1"
            in result.stdout
        )

        return {

            "application": application,

            "status": (
                "launch_requested"
                if success
                else "launch_failed"
            )
        }

    except Exception as error:

        return {

            "status": "error",

            "message": str(error)
        }