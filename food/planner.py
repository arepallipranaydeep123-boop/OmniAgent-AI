import json

from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL

from food.models import FoodRequest


client = Groq(api_key=GROQ_API_KEY)


def understand_food_command(command):

    system_prompt = """
    You are OmniAgent AI's food request planner.

    Understand English, Telugu and Hindi.

    Extract food requirements from the user command.

    Return only a JSON object with these fields:

    {
        "food": "chicken biryani",
        "platform": "both",
        "budget": 300,
        "quantity": 1,
        "vegetarian": false,
        "sort_by": "price"
    }

    Rules:

    1. Platform must be swiggy, zomato or both.
    2. Budget means total budget in Indian rupees.
    3. Use null if no budget is specified.
    4. Default quantity is 1.
    5. Vegetarian must be true, false or null.
    6. Translate food names into English.
    7. Use rating sorting when requested.
    8. Do not invent restaurants or prices.
    9. Do not place any orders.
    10. If no food is specified, return an empty food string.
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
        max_completion_tokens=512
    )

    content = response.choices[0].message.content

    data = json.loads(content)

    request = FoodRequest.model_validate(data)

    return request.model_dump()
