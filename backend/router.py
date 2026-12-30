from groq import Groq

from backend.config import (
    GROQ_API_KEY,
    GROQ_MODEL
)

from backend.schemas import RouteDecision


SYSTEM_PROMPT = """
You are the OmniAgent AI application router.

Understand user commands in English, Telugu and Hindi.

Supported applications:
chat, youtube, instagram, whatsapp,
swiggy, zomato, bookmyshow,
amazon, flipkart, gmail.

Supported intents:
chat, open_app, search,
prepare_message, prepare_caption,
prepare_order, prepare_booking, read_email.

Return only a JSON object with these fields:
application, intent, query, reply.

For open-app commands, identify the application.
For search requests, extract the search query.
For captions and messages, prepare draft text.
For general questions, select chat.
For orders and bookings, prepare a plan only.

Never claim that a payment, order, booking,
message, email access or publishing action
has actually been completed.

Never request passwords, OTPs or payment credentials.

Respond in the requested language.
"""


def classify_command(
    command: str,
    language: str = "auto"
) -> RouteDecision:

    if not GROQ_API_KEY:

        raise RuntimeError(
            "Groq API key is not configured."
        )

    client = Groq(
        api_key=GROQ_API_KEY,
        timeout=30.0,
        max_retries=1
    )

    response = client.chat.completions.create(

        model=GROQ_MODEL,

        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": (
                    f"Language: {language}\n"
                    f"Command: {command}"
                )
            }
        ],

        response_format={
            "type": "json_object"
        },

        max_completion_tokens=1800

    )

    content = response.choices[0].message.content

    if not content:

        raise RuntimeError(
            "AI returned an empty response."
        )

    return RouteDecision.model_validate_json(
        content
    )