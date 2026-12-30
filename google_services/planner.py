import json

from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL

from google_services.models import GoogleRequest


client = Groq(api_key=GROQ_API_KEY)


def understand_command(command):

    prompt = """
    You are OmniAgent AI's Google services planner.

    Understand English, Telugu and Hindi.

    Return only JSON:

    {
        "application": "youtube",
        "action": "search",
        "query": "Python tutorials",
        "topic": "",
        "language": "English",
        "tone": "professional",
        "max_results": 5
    }

    Rules:

    YouTube actions:
    open, search.

    Gmail actions:
    open, search, latest, unread,
    summarize, draft, reply.

    Convert Gmail searches to appropriate
    Gmail search syntax.

    Use the topic field for email writing.

    Never send emails.

    Never invent email addresses.

    Never access attachments automatically.

    Default maximum results is 5.
    Maximum allowed is 25.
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

        response_format={
            "type": "json_object"
        },

        max_completion_tokens=512
    )

    data = json.loads(

        response.choices[0].message.content
    )

    return GoogleRequest.model_validate(

        data

    ).model_dump()