import subprocess
import webbrowser

from urllib.parse import urlencode

from messaging.models import Contact


class WhatsAppAdapter:

    package = "com.whatsapp"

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

            success = (
                result.returncode == 0
                and "Events injected: 1"
                in result.stdout
            )

            return {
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

    def build_chat_url(self, phone, message):

        contact = Contact(
            name="Selected recipient",
            phone=phone
        )

        number = contact.phone.lstrip("+")

        query = urlencode({
            "text": message
        })

        return f"https://wa.me/{number}?{query}"

    def open_chat(
        self,
        phone,
        message,
        mode="android"
    ):

        url = self.build_chat_url(
            phone,
            message
        )

        try:

            if mode == "android":

                result = subprocess.run(

                    [
                        "adb",
                        "shell",
                        "am",
                        "start",
                        "-a",
                        "android.intent.action.VIEW",
                        "-d",
                        f"'{url}'",
                        "-p",
                        self.package
                    ],

                    capture_output=True,

                    text=True,

                    timeout=30
                )

                output = (
                    result.stdout + result.stderr
                )

                success = (
                    result.returncode == 0
                    and "Error" not in output
                    and "Exception" not in output
                )

            elif mode == "web":

                success = webbrowser.open(
                    url,
                    new=2
                )

            else:

                raise ValueError(
                    "Unsupported execution mode."
                )

            return {
                "status": (
                    "chat_launch_requested"
                    if success
                    else "chat_launch_failed"
                ),
                "message_sent": False
            }

        except Exception as error:

            return {
                "status": "error",
                "message": str(error),
                "message_sent": False
            }
        