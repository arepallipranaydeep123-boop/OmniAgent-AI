import json

from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL

from shopping.models import ShoppingRequest


client = Groq(api_key=GROQ_API_KEY)


def understand_command(command):

    prompt = """
    You are OmniAgent AI's shopping planner.

    Understand English, Telugu and Hindi.

    Return only JSON:

    {
        "action": "search",
        "platform": "both",
        "product": "smartphone",
        "budget": 20000,
        "min_rating": 4,
        "quantity": 1
    }

    Rules:

    - Actions: open, search, compare, buy.
    - Platforms: amazon, flipkart, both.
    - Budget is in Indian rupees.
    - Budget means total spending limit.
    - Use null if budget is unspecified.
    - Use 0 if minimum rating is unspecified.
    - Default quantity is 1.
    - Normalize product categories to English.
    - Never invent prices or product availability.
    - Never place an order.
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

    return ShoppingRequest.model_validate(
        data
    ).model_dump()
