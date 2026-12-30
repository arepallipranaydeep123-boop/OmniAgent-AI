import json
from typing import Literal

from groq import Groq
from pydantic import BaseModel, Field
from config import GROQ_API_KEY, GROQ_MODEL

client = Groq(api_key=GROQ_API_KEY)


class TaskPlan(BaseModel):

    application: Literal[
        "swiggy",
        "zomato",
        "bookmyshow",
        "instagram",
        "whatsapp",
        "amazon",
        "flipkart",
        "youtube",
        "gmail",
        "google_maps",
        "general",
        "unsupported"
    ]

    action: Literal[
        "search",
        "open",
        "order",
        "book",
        "post",
        "send",
        "play",
        "read",
        "compare",
        "chat",
        "other"
    ]

    item: str | None = None

    quantity: int | None = Field(
        default=None,
        ge=1
    )

    budget: float | None = Field(
        default=None,
        ge=0
    )

    details: dict = Field(default_factory=dict)

    requires_confirmation: bool = True


PLANNER_PROMPT = """
You are the command planner for OmniAgent AI.

Convert the user's command into a JSON object.

Use exactly these keys:
application, action, item, quantity, budget,
details, requires_confirmation.

Supported applications:
swiggy, zomato, bookmyshow, instagram, whatsapp,
amazon, flipkart, youtube, gmail, google_maps,
general, unsupported.

Supported actions:
search, open, order, book, post, send, play,
read, compare, chat, other.

Rules:
- Use lowercase application and action names.
- Use null for unknown values.
- Budget must be a number in Indian rupees.
- Do not invent missing information.
- Use details for extra information such as
  location, date, recipient or movie name.
- Always return details as a JSON object; use {}
  when there are no extra details.
- Always return requires_confirmation as a JSON boolean.
- Use general and chat for normal conversation.
- Use unsupported for unavailable applications.
- Return only a JSON object.
- Do not execute any action.
"""


def create_plan(user_command):

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": PLANNER_PROMPT
            },
            {
                "role": "user",
                "content": user_command
            }
        ],
        response_format={"type": "json_object"},
        temperature=0,
        max_completion_tokens=1024
    )

    raw_output = response.choices[0].message.content

    data = json.loads(raw_output)

    if not isinstance(data.get("details"), dict):

        details = data.get("details")

        data["details"] = (
            {"description": details}
            if isinstance(details, str) and details.strip()
            else {}
        )

    if not isinstance(data.get("requires_confirmation"), bool):

        data.pop("requires_confirmation", None)

    plan = TaskPlan.model_validate(data)

    # Confirmation policy is controlled by Python,
    # not by the AI model.
    plan.requires_confirmation = (
        plan.action not in ["search", "open", "chat"]
    )

    return plan.model_dump()