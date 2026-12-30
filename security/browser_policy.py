from urllib.parse import urlsplit

from adapters.registry import APP_REGISTRY


ALLOWED_HOSTS = {
    urlsplit(app.url).hostname
    for app in APP_REGISTRY.values()
}

ALLOWED_HOSTS.add("example.com")


def validate_url(url: str) -> bool:

    try:

        parsed = urlsplit(url)

        return (
            parsed.scheme == "https"
            and parsed.hostname in ALLOWED_HOSTS
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, 443)
        )

    except (ValueError, TypeError):

        return False


def validate_action(action: str) -> bool:

    allowed_actions = {
        "navigate",
        "extract",
        "screenshot"
    }

    return action in allowed_actions