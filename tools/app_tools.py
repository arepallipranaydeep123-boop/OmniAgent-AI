import json

from langchain_core.tools import tool


APP_REGISTRY = {
    "swiggy": {
        "name": "Swiggy",
        "url": "https://www.swiggy.com/",
        "category": "Food"
    },
    "zomato": {
        "name": "Zomato",
        "url": "https://www.zomato.com/",
        "category": "Food"
    },
    "bookmyshow": {
        "name": "BookMyShow",
        "url": "https://in.bookmyshow.com/",
        "category": "Entertainment"
    },
    "instagram": {
        "name": "Instagram",
        "url": "https://www.instagram.com/",
        "category": "Social Media"
    },
    "whatsapp": {
        "name": "WhatsApp",
        "url": "https://web.whatsapp.com/",
        "category": "Messaging"
    },
    "amazon": {
        "name": "Amazon",
        "url": "https://www.amazon.in/",
        "category": "Shopping"
    },
    "flipkart": {
        "name": "Flipkart",
        "url": "https://www.flipkart.com/",
        "category": "Shopping"
    },
    "youtube": {
        "name": "YouTube",
        "url": "https://www.youtube.com/",
        "category": "Entertainment"
    },
    "gmail": {
        "name": "Gmail",
        "url": "https://mail.google.com/",
        "category": "Email"
    },
    "google_maps": {
        "name": "Google Maps",
        "url": "https://maps.google.com/",
        "category": "Navigation"
    }
}


@tool
def list_applications() -> str:
    """List all applications registered in OmniAgent AI."""

    return json.dumps(
        APP_REGISTRY,
        indent=2
    )


@tool
def get_application_info(application: str) -> str:
    """Get the official website and category of an application."""

    application = application.lower().strip()

    if application not in APP_REGISTRY:
        return "Application not registered."

    return json.dumps(
        APP_REGISTRY[application],
        indent=2
    )


@tool
def prepare_food_order(
    food: str,
    quantity: int = 1,
    budget: float = 0,
    application: str = "swiggy"
) -> str:
    """Prepare a food order plan without placing a real order."""

    application = application.lower()

    if application not in ["swiggy", "zomato"]:
        return "Unsupported food application."

    if quantity < 1 or budget < 0:
        return "Invalid quantity or budget."

    result = {
        "application": application,
        "food": food,
        "quantity": quantity,
        "budget": budget if budget > 0 else None,
        "status": "plan_prepared",
        "requires_confirmation": True,
        "order_placed": False
    }

    return json.dumps(result, indent=2)


@tool
def prepare_movie_booking(
    movie: str,
    city: str,
    tickets: int = 1,
    budget: float = 0
) -> str:
    """Prepare a BookMyShow booking plan without booking tickets."""

    if tickets < 1 or budget < 0:
        return "Invalid ticket quantity or budget."

    result = {
        "application": "bookmyshow",
        "movie": movie,
        "city": city,
        "tickets": tickets,
        "budget": budget if budget > 0 else None,
        "status": "plan_prepared",
        "requires_confirmation": True,
        "booking_completed": False
    }

    return json.dumps(result, indent=2)


@tool
def prepare_social_post(
    application: str,
    caption: str
) -> str:
    """Prepare a social media caption without publishing it."""

    if application.lower() != "instagram":
        return "Unsupported social media application."

    result = {
        "application": "instagram",
        "caption": caption,
        "status": "draft_prepared",
        "requires_confirmation": True,
        "published": False
    }

    return json.dumps(result, indent=2)


@tool
def prepare_message(
    application: str,
    recipient: str,
    message: str
) -> str:
    """Prepare a message draft without sending it."""

    if application.lower() not in ["whatsapp", "gmail"]:
        return "Unsupported messaging application."

    result = {
        "application": application.lower(),
        "recipient": recipient,
        "message": message,
        "status": "draft_prepared",
        "requires_confirmation": True,
        "message_sent": False
    }

    return json.dumps(result, indent=2)