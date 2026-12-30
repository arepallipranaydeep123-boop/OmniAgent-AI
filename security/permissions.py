from urllib.parse import urlsplit

from adapters.registry import APP_REGISTRY


SAFE_ACTIONS = {
    "open",
    "search"
}


SENSITIVE_ACTIONS = {
    "order",
    "book",
    "post",
    "send",
    "buy",
    "pay",
    "delete",
    "read"
}


ALLOWED_HOSTS = {
    urlsplit(app.url).hostname
    for app in APP_REGISTRY.values()
}


def is_safe_url(url: str) -> bool:

    try:

        parsed = urlsplit(url)

        return (
            parsed.scheme == "https"
            and parsed.hostname in ALLOWED_HOSTS
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, 443)
        )

    except ValueError:

        return False


def requires_confirmation(action: str) -> bool:

    return action.lower() not in SAFE_ACTIONS


def can_execute(action: str) -> bool:

    return action.lower() in SAFE_ACTIONS