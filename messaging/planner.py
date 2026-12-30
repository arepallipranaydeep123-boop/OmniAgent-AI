import json

from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL

from messaging.models import WhatsAppRequest


client = Groq(api_key=GROQ_API_KEY)


def understand_whatsapp_command(command):

    system_prompt = """
    You are OmniAgent AI's WhatsApp planner.

    Understand English, Telugu and Hindi.

    Return only JSON:

    {
        "action": "draft",
        "recipient": "",
        "topic": "",
        "exact_message": null,
        "language": "English",
        "tone": "friendly"
    }

    Rules:

    1. Actions are open, draft and send.

    2. Extract the recipient's name.

    3. Never invent a phone number.

    4. Extract the message topic.

    5. If the user specifies exact message text,
       preserve it in exact_message.

    6. Otherwise use null for exact_message.

    7. Languages:
       English, Telugu, Hindi.

    8. Tones:
       casual, professional, friendly,
       formal, funny.

    9. Never send any message.

    10. Do not invent personal information.

    11. If information is missing,
        use empty strings or null.
    """

    response = client.chat.completions.create(

        model=GROQ_MODEL,

        messages=[
            {
                "role": "system",
                "content": system_prompt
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

        max_completion_tokens=1024
    )

    data = json.loads(
        response.choices[0].message.content
    )

    request = WhatsAppRequest.model_validate(data)

    return request.model_dump()