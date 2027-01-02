import os
import re
import httpx

from fastapi import HTTPException

from backend.schemas import RouteDecision
from backend.gmail_oauth import read_gmail_messages


SUPPORTED_APPS = {

    "youtube": "YouTube",
    "instagram": "Instagram",
    "whatsapp": "WhatsApp",
    "swiggy": "Swiggy",
    "zomato": "Zomato",
    "bookmyshow": "BookMyShow",
    "amazon": "Amazon",
    "flipkart": "Flipkart",
    "gmail": "Gmail"
}


def search_youtube(query: str):

    api_key = os.getenv("YOUTUBE_API_KEY", "")

    if not api_key:

        return {
            "status": "unavailable",
            "message": "YouTube API key is missing.",
            "data": {}
        }

    response = httpx.get(

        "https://www.googleapis.com/youtube/v3/search",

        params={
            "key": api_key,
            "part": "snippet",
            "q": query,
            "type": "video",
            "maxResults": 5
        },

        timeout=15.0
    )

    response.raise_for_status()

    payload = response.json()

    videos = []

    for item in payload.get("items", []):

        video_id = item.get("id", {}).get("videoId")

        if not video_id:
            continue

        snippet = item.get("snippet", {})

        videos.append({
            "title": snippet.get("title", ""),
            "channel": snippet.get("channelTitle", ""),
            "url": (
                "https://www.youtube.com/watch?v="
                + video_id
            )
        })

    return {
        "status": "answered",
        "message": "YouTube search completed.",
        "data": {
            "videos": videos
        }
    }


def _requested_email_count(command: str, query: str) -> int:
    text = f"{command} {query}"
    match = re.search(
        r"\b(?:latest|lastest|last|recent)\s+(\d{1,2})\b"
        r"|\b(\d{1,2})\s+(?:latest|lastest|last|recent|emails?|mails?)\b",
        text,
        re.IGNORECASE
    )
    if not match:
        return 5

    count = int(match.group(1) or match.group(2))
    return min(max(count, 1), 10)


def prepare_application_action(
    route: RouteDecision,
    user_id: str | None = None,
    command: str = ""
):

    app = route.application

    intent = route.intent

    result = {
        "status": "unavailable",
        "message": "This action is not supported yet.",
        "requires_confirmation": False,
        "client_action": None,
        "data": {}
    }

    # Open an application on the future Android client

    if intent == "open_app" and app in SUPPORTED_APPS:

        result.update({

            "status": "prepared",

            "message": (
                f"Ready to open {SUPPORTED_APPS[app]}."
            ),

            "client_action": "open_app",

            "data": {
                "application": app
            }

        })

    # Live YouTube search

    elif app == "youtube" and intent == "search":

        if not route.query.strip():

            result["message"] = "Please enter a search query."

        else:

            result.update(
                search_youtube(route.query)
            )

    # Prepare WhatsApp drafts

    elif app == "whatsapp" and intent == "prepare_message":

        result.update({

            "status": "prepared",

            "message": "Review your message draft.",

            "requires_confirmation": True,

            "client_action": "review_message",

            "data": {
                "draft": route.reply
            }

        })

    # Prepare Instagram captions

    elif app == "instagram" and intent == "prepare_caption":

        result.update({

            "status": "prepared",

            "message": "Your caption draft is ready.",

            "requires_confirmation": True,

            "data": {
                "caption": route.reply
            }

        })

    # Prepare food request

    elif app in ["swiggy", "zomato"] and intent in [
        "search", "prepare_order"
    ]:

        result.update({

            "status": "prepared",

            "message": (
                "Food request prepared. "
                "Live availability and price must "
                "be checked in the food delivery app."
            ),

            "requires_confirmation": True,

            "client_action": "review_food_request",

            "data": {
                "application": app,
                "query": route.query,
                "live_order_placed": False
            }

        })

    # Prepare movie booking

    elif app == "bookmyshow" and intent in [
        "search", "prepare_booking"
    ]:

        result.update({

            "status": "prepared",

            "message": (
                "Movie request prepared. "
                "Select the show and seats in BookMyShow."
            ),

            "requires_confirmation": True,

            "client_action": "review_booking",

            "data": {
                "query": route.query,
                "booking_completed": False
            }

        })

    # Product searches

    elif app in ["amazon", "flipkart"] and intent == "search":

        result.update({

            "status": "prepared",

            "message": "Product search prepared.",

            "client_action": "review_product_search",

            "data": {
                "application": app,
                "query": route.query
            }

        })

    # Gmail authorization

    elif app == "gmail" and intent == "read_email":
        if not user_id:
            result.update({
                "message": "Sign in to your account to read Gmail.",
                "data": {"authorization_required": True}
            })
        else:
            try:
                emails = read_gmail_messages(
                    user_id,
                    _requested_email_count(command, route.query)
                )
            except HTTPException as error:
                not_connected = error.status_code == 404
                result.update({
                    "message": (
                        "Connect Gmail from the Gmail dashboard first."
                        if not_connected
                        else str(error.detail)
                    ),
                    "data": {
                        "authorization_required": not_connected
                    }
                })
            else:
                if emails:
                    formatted_emails = []
                    for index, email in enumerate(emails, start=1):
                        details = [
                            f"{index}. {email.get('subject') or 'No subject'}"
                        ]
                        sender = email.get("from")
                        date = email.get("date")
                        if sender:
                            details.append(f"From: {sender}")
                        if date:
                            details.append(f"Date: {date}")
                        formatted_emails.append("\n".join(details))
                    message = (
                        "Here are the latest emails from your Gmail:\n\n"
                        + "\n\n".join(formatted_emails)
                    )
                else:
                    message = "No recent emails found in your Gmail inbox."

                result.update({
                    "status": "answered",
                    "message": message,
                    "data": {"emails": emails}
                })

    return result