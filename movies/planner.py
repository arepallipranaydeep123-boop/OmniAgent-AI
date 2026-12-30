import json

from datetime import date

from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL

from movies.models import MovieRequest


client = Groq(api_key=GROQ_API_KEY)


def understand_movie_command(command):

    today = date.today().isoformat()

    system_prompt = f"""
    You are OmniAgent AI's movie booking planner.

    Today's local date is {today}.

    Understand English, Telugu and Hindi.

    Extract movie booking requirements.

    Return only a JSON object:

    {{
        "movie": null,
        "city": "Warangal",
        "language": null,
        "theatre": null,
        "show_date": "{today}",
        "tickets": 1,
        "budget": null,
        "after_time": null,
        "before_time": null,
        "sort_by": "price"
    }}

    Rules:

    1. Budget means total budget in INR.
    2. Default ticket quantity is 1.
    3. Use null when optional details are missing.
    4. If city is missing, use an empty string.
    5. Use YYYY-MM-DD for dates.
    6. Use HH:MM:SS in 24-hour format.
    7. Evening means after 17:00:00.
    8. Morning means before 12:00:00.
    9. Translate Telugu and Hindi requests into English.
    10. sort_by must be price, rating or time.
    11. Never invent movie listings or prices.
    12. Never purchase or book tickets.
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

    content = response.choices[0].message.content

    data = json.loads(content)

    if not str(data.get("city") or "").strip():

        raise ValueError(
            "Please specify your city."
        )

    request = MovieRequest.model_validate(data)

    return request.model_dump(mode="json")