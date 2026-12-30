import subprocess
import webbrowser

from urllib.parse import urlencode


PLATFORMS = {

    "amazon": {
        "url": "https://www.amazon.in/",
        "package": "in.amazon.mShop.android.shopping"
    },

    "flipkart": {
        "url": "https://www.flipkart.com/",
        "package": "com.flipkart.android"
    }
}


class ShoppingAdapter:

    def search_url(self, platform, product):

        if platform == "amazon":

            query = urlencode({"k": product})

            return (
                "https://www.amazon.in/s?"
                + query
            )

        if platform == "flipkart":

            query = urlencode({"q": product})

            return (
                "https://www.flipkart.com/search?"
                + query
            )

        raise ValueError("Unsupported platform")


    def open_app(self, platform, mode="web"):

        config = PLATFORMS[platform]

        if mode == "web":

            success = webbrowser.open(
                config["url"],
                new=2
            )

        elif mode == "android":

            result = subprocess.run(

                [
                    "adb",
                    "shell",
                    "monkey",
                    "-p",
                    config["package"],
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

        else:

            raise ValueError("Unsupported mode")

        return {

            "platform": platform,

            "status": (
                "launch_requested"
                if success
                else "launch_failed"
            )
        }


    def open_search(self, platform, product):

        url = self.search_url(
            platform,
            product
        )

        success = webbrowser.open(url, new=2)

        return {

            "platform": platform,

            "url": url,

            "status": (
                "launch_requested"
                if success
                else "launch_failed"
            )
        }