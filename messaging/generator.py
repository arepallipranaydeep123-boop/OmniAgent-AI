import json

from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL

from messaging.models import (
    WhatsAppRequest,
    MessageContent
)


client = Groq(api_key=GROQ_API_KEY)


def generate_message(request):

    request = WhatsAppRequest.model_validate(
        request
    )

    # Preserve explicitly provided messages.

    if request.exact_message is not None:

        result = MessageContent(
            message=request.exact_message
        )

        return result.model_dump()

    if not request.topic.strip():

        raise ValueError(
            "Please provide a message topic."
        )

    system_prompt = """
    You are OmniAgent AI's message writer.

    Generate a natural WhatsApp message.

    Return only JSON:

    {
        "message": "Generated message"
    }

    Rules:

    - Follow the requested language.
    - Follow the requested tone.
    - Keep messages clear and natural.
    - Do not invent personal facts.
    - Do not invent commitments.
    - Do not include unnecessary explanations.
    - Do not send the message.
    """

    # Only send writing requirements to Groq.

    payload = {

        "topic": request.topic,

        "language": request.language,

        "tone": request.tone
    }

    response = client.chat.completions.create(

        model=GROQ_MODEL,

        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": json.dumps(
                    payload,
                    ensure_ascii=False
                )
            }
        ],

        temperature=0.7,

        response_format={
            "type": "json_object"
        },

        max_completion_tokens=1024
    )

    data = json.loads(
        response.choices[0].message.content
    )

    result = MessageContent.model_validate(data)

    return result.model_dump()