from groq import Groq

from config import (
    GROQ_API_KEY,
    GROQ_MODEL
)

from agent.multi_planner import (
    create_multi_plan
)


client = Groq(
    api_key=GROQ_API_KEY
)


LANGUAGE_NAMES = {

    "en": "English",

    "te": "Telugu",

    "hi": "Hindi"
}


def understand_voice_command(text):

    if not text.strip():

        raise ValueError(
            "No voice command detected."
        )

    plan = create_multi_plan(text)

    return plan


def generate_response(
    text,
    language="en"
):

    language_name = LANGUAGE_NAMES.get(
        language,
        "English"
    )

    prompt = f"""
    You are OmniAgent AI.

    Respond in {language_name}.

    Keep responses short and suitable
    for speaking aloud.

    Answer general questions.

    Do not claim that you opened an app,
    sent a message, booked a ticket,
    placed an order or made a payment.

    External actions require confirmation.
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
                "content": text
            }
        ],

        temperature=0.3,

        max_completion_tokens=512
    )

    return (
        response.choices[0].message.content
        or ""
    )


def confirmation_message(language="en"):

    messages = {

        "en": (
            "Your command is ready. "
            "Please review and confirm."
        ),

        "te": (
            "మీ ఆదేశం సిద్ధంగా ఉంది. "
            "దయచేసి పరిశీలించి నిర్ధారించండి."
        ),

        "hi": (
            "आपका आदेश तैयार है। "
            "कृपया जाँच करके पुष्टि करें।"
        )
    }

    return messages.get(
        language,
        messages["en"]
    )