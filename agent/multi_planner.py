import json
import sys
from pathlib import Path

from typing import Literal

from groq import Groq
from pydantic import BaseModel, Field

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import GROQ_API_KEY, GROQ_MODEL
from adapters.registry import list_apps


client = Groq(api_key=GROQ_API_KEY)


class Task(BaseModel):

    application: str

    action: Literal[
        "open",
        "search",
        "order",
        "book",
        "post",
        "send",
        "buy",
        "pay",
        "play",
        "read",
        "compare",
        "other"
    ]

    query: str | None = None

    quantity: int | None = Field(
        default=None,
        ge=1
    )

    budget: float | None = Field(
        default=None,
        ge=0
    )

    details: dict = Field(
        default_factory=dict
    )


class MultiTaskPlan(BaseModel):

    summary: str

    tasks: list[Task] = Field(
        default_factory=list,
        max_length=10
    )


def create_multi_plan(command: str) -> dict:

    applications = ", ".join(list_apps())

    system_prompt = f"""
You are OmniAgent AI's multi-step task planner.

Supported applications:
{applications}

Convert the user's command into a JSON object.

Format:
{{
    "summary": "Short description",
    "tasks": [
        {{
            "application": "youtube",
            "action": "search",
            "query": "Python tutorials",
            "quantity": null,
            "budget": null,
            "details": {{}}
        }}
    ]
}}

Allowed actions:
open, search, order, book, post, send,
buy, pay, play, read, compare, other.

Rules:
1. Split multiple requests into separate tasks.
2. Preserve the order requested by the user.
3. Use lowercase application identifiers.
4. Never invent missing information.
5. Use null for unknown values.
6. Budget is in Indian rupees.
7. Use unsupported for unknown applications.
8. Return an empty tasks list for normal chat.
9. Do not generate URLs or system commands.
10. Do not execute anything.
11. Return only valid JSON.
12. Understand English, Telugu and Hindi.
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

        response_format={
            "type": "json_object"
        },

        temperature=0,

        max_completion_tokens=2048
    )

    raw = response.choices[0].message.content

    data = json.loads(raw)

    plan = MultiTaskPlan.model_validate(data)

    return plan.model_dump()