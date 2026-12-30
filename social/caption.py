import json
import re

from groq import Groq

from config import GROQ_API_KEY, GROQ_MODEL

from social.models import (
    InstagramRequest,
    InstagramContent
)


client = Groq(api_key=GROQ_API_KEY)


def generate_content(request):

    request = InstagramRequest.model_validate(
        request
    )

    if not request.topic.strip():

        raise ValueError(
            "Please provide a post topic."
        )

    system_prompt = """
    You are an Instagram content writer.

    Generate captions and relevant hashtags.

    Return only JSON:

    {
        "caption": "Generated caption",
        "hashtags": ["#Python", "#Coding"]
    }

    Rules:

    - Follow the requested language and tone.
    - Keep captions concise and natural.
    - Generate relevant hashtags.
    - Do not invent achievements or personal facts.
    - Do not include private information.
    - Do not claim hashtags guarantee popularity.
    - Do not publish anything.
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
                "content": request.model_dump_json()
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

    hashtags = []

    for tag in data.get("hashtags", []):

        tag = str(tag).strip().lstrip("#")

        tag = re.sub(r"[^\w]", "", tag)

        if tag:

            tag = "#" + tag

            if tag.lower() not in [
                x.lower() for x in hashtags
            ]:

                hashtags.append(tag)

    data["hashtags"] = hashtags[
        :request.hashtag_count
    ]

    if request.action == "hashtags":

        data["caption"] = ""

    result = InstagramContent.model_validate(data)

    return result.model_dump()


def combine_content(content):

    caption = content["caption"]

    hashtags = " ".join(
        content["hashtags"]
    )

    return "\n\n".join(
        part for part in [caption, hashtags]
        if part
    )