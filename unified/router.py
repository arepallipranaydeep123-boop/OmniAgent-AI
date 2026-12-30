import json
from typing import Literal

from groq import Groq
from pydantic import BaseModel

from config import GROQ_API_KEY, GROQ_MODEL


MODULES = [
    "food",
    "movies",
    "instagram",
    "whatsapp",
    "shopping",
    "google",
    "app_control",
    "chat"
]


class Intent(BaseModel):

    module: Literal[
        "food",
        "movies",
        "instagram",
        "whatsapp",
        "shopping",
        "google",
        "app_control",
        "chat"
    ]

    reason: str = ""


def classify_command(command):

    client = Groq(api_key=GROQ_API_KEY)

    prompt = """
    You are OmniAgent AI's central intent classifier.

    Understand English, Telugu and Hindi.

    Classify the user request into one module.

    Available modules:

    food:
        Food search, Swiggy, Zomato,
        restaurant comparison and order drafts.

    movies:
        BookMyShow, movie search,
        ticket prices and booking drafts.

    instagram:
        Captions, hashtags and post preparation.

    whatsapp:
        Contact selection and message drafting.

    shopping:
        Amazon, Flipkart, product search,
        shopping recommendations.

    google:
        YouTube video search, Gmail,
        email reading and email writing.

    app_control:
        Opening applications and independent
        multi-app opening commands.

    chat:
        General questions and conversation.

    Rules:
    - Simple app-opening requests use app_control.
    - Use chat for unsupported general requests.
    - Never execute actions.
    - Return JSON only.

    Example:
    {
        "module": "food",
        "reason": "User wants to search for food"
    }
    """

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": prompt
            },
            {
                "role": "user",
                "content": command
            }
        ],
        temperature=0,
        response_format={"type": "json_object"},
        max_completion_tokens=512
    )

    data = json.loads(
        response.choices[0].message.content
    )

    return Intent.model_validate(data).model_dump()