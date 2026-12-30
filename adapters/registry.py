from dataclasses import dataclass


@dataclass(frozen=True)
class AppConfig:

    name: str
    url: str
    category: str
    search_url: str | None = None


APP_REGISTRY = {

    "swiggy": AppConfig(
        name="Swiggy",
        url="https://www.swiggy.com/",
        category="food"
    ),

    "zomato": AppConfig(
        name="Zomato",
        url="https://www.zomato.com/",
        category="food"
    ),

    "bookmyshow": AppConfig(
        name="BookMyShow",
        url="https://in.bookmyshow.com/",
        category="movies"
    ),

    "instagram": AppConfig(
        name="Instagram",
        url="https://www.instagram.com/",
        category="social"
    ),

    "whatsapp": AppConfig(
        name="WhatsApp",
        url="https://web.whatsapp.com/",
        category="messaging"
    ),

    "amazon": AppConfig(
        name="Amazon",
        url="https://www.amazon.in/",
        category="shopping",
        search_url="https://www.amazon.in/s?k={query}"
    ),

    "flipkart": AppConfig(
        name="Flipkart",
        url="https://www.flipkart.com/",
        category="shopping",
        search_url=(
            "https://www.flipkart.com/search?q={query}"
        )
    ),

    "youtube": AppConfig(
        name="YouTube",
        url="https://www.youtube.com/",
        category="media",
        search_url=(
            "https://www.youtube.com/results"
            "?search_query={query}"
        )
    ),

    "gmail": AppConfig(
        name="Gmail",
        url="https://mail.google.com/",
        category="email"
    ),

    "google_maps": AppConfig(
        name="Google Maps",
        url="https://www.google.com/maps/",
        category="navigation",
        search_url=(
            "https://www.google.com/maps/search/"
            "?api=1&query={query}"
        )
    )
}


APP_ALIASES = {

    "book my show": "bookmyshow",
    "book_my_show": "bookmyshow",
    "google maps": "google_maps",
    "maps": "google_maps",
    "insta": "instagram",
    "whats app": "whatsapp",
    "yt": "youtube"
}


def normalize_app(application: str) -> str:

    application = application.lower().strip()

    return APP_ALIASES.get(
        application,
        application
    )


def get_app(application: str):

    application = normalize_app(application)

    return APP_REGISTRY.get(application)


def list_apps():

    return list(APP_REGISTRY.keys())