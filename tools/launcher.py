import webbrowser

from security.permissions import is_safe_url


def launch_website(url: str) -> dict:

    if not is_safe_url(url):

        return {
            "status": "blocked",
            "message": "Website is not approved."
        }

    try:

        opened = webbrowser.open(
            url,
            new=2
        )

        return {
            "status": (
                "launch_requested"
                if opened
                else "failed"
            ),
            "url": url,
            "message": (
                "Browser launch requested."
                if opened
                else "Browser could not be launched."
            )
        }

    except Exception as error:

        return {
            "status": "error",
            "message": type(error).__name__
        }