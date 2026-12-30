import json
import re

from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL

from social.models import InstagramRequest


client = Groq(api_key=GROQ_API_KEY)


def _parse_hashtag_command(command):

    match = re.fullmatch(
        r"\s*(?:generate|create|suggest|give(?:\s+me)?)\s+"
        r"(?:(\d+)\s+)?(.+?)\s+hashtags?\s*[.!?]*\s*",
        command,
        re.IGNORECASE
    )

    if match is None:

        return None

    hashtag_count = int(match.group(1) or 5)

    request = InstagramRequest(
        action="hashtags",
        topic=match.group(2).strip(),
        hashtag_count=min(hashtag_count, 30)
    )

    return request.model_dump()


def understand_instagram_command(command):

    hashtag_request = _parse_hashtag_command(command)

    if hashtag_request is not None:

        return hashtag_request

    system_prompt = """
    You are OmniAgent AI's Instagram planner.

    Understand English, Telugu and Hindi.

    Extract the user's requirements.

    Return only a JSON object:

    {
        "action": "prepare_post",
        "topic": "College graduation",
        "tone": "professional",
        "language": "English",
        "hashtag_count": 5
    }

    Rules:

    1. Actions:
       open, caption, hashtags, prepare_post.

    2. Tone:
       casual, professional, funny,
       motivational or creative.

    3. Language:
       English, Telugu or Hindi.

    4. Default hashtag count is 5.

    5. Never exceed 30 hashtags.

    6. Do not invent personal details.

    7. Do not publish any content.

    8. If the topic is missing, use an empty string.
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

    request = InstagramRequest.model_validate(data)

    return request.model_dump()