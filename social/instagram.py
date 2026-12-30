import subprocess


class InstagramAdapter:

    package = "com.instagram.android"

    def open_app(self):

        try:

            result = subprocess.run(

                [
                    "adb",
                    "shell",
                    "monkey",
                    "-p",
                    self.package,
                    "-c",
                    "android.intent.category.LAUNCHER",
                    "1"
                ],

                capture_output=True,

                text=True,

                timeout=30
            )

            output = result.stdout + result.stderr

            success = (
                result.returncode == 0
                and "Events injected: 1" in output
            )

            return {

                "application": "Instagram",

                "status": (
                    "launch_requested"
                    if success
                    else "launch_failed"
                ),

                "output": output
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error)
            }