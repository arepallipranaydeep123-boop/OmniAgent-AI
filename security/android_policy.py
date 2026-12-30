from automation.android_registry import (
    ANDROID_APPS
)


ALLOWED_PACKAGES = set(
    ANDROID_APPS.values()
)


# Interactive automation is restricted
# to Android Settings for today's tests.

TEST_PACKAGES = {
    "com.android.settings"
}


def is_allowed_package(package: str):

    return package in ALLOWED_PACKAGES


def is_test_package(package: str):

    return package in TEST_PACKAGES


def validate_coordinates(x: int, y: int):

    return (
        isinstance(x, int)
        and isinstance(y, int)
        and 0 <= x <= 10000
        and 0 <= y <= 10000
    )


def validate_text(text: str):

    return (
        isinstance(text, str)
        and 0 < len(text) <= 200
        and all(
            c.isascii()
            and (c.isalnum() or c == " ")
            for c in text
        )
    )