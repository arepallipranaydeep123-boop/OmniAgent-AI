from typing import Literal

from pydantic import BaseModel, Field


class GoogleRequest(BaseModel):

    application: Literal[
        "youtube",
        "gmail"
    ]

    action: Literal[
        "open",
        "search",
        "latest",
        "unread",
        "summarize",
        "draft",
        "reply"
    ]

    query: str = ""

    topic: str = ""

    language: Literal[
        "English",
        "Telugu",
        "Hindi"
    ] = "English"

    tone: str = "professional"

    max_results: int = Field(
        default=5,
        ge=1,
        le=25
    )