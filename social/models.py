from typing import Literal

from pydantic import BaseModel, Field


class InstagramRequest(BaseModel):

    action: Literal[
        "open",
        "caption",
        "hashtags",
        "prepare_post"
    ] = "prepare_post"

    topic: str = ""

    tone: Literal[
        "casual",
        "professional",
        "funny",
        "motivational",
        "creative"
    ] = "casual"

    language: Literal[
        "English",
        "Telugu",
        "Hindi"
    ] = "English"

    hashtag_count: int = Field(
        default=5,
        ge=0,
        le=30
    )


class InstagramContent(BaseModel):

    caption: str = Field(
        max_length=2200
    )

    hashtags: list[str] = Field(
        default_factory=list,
        max_length=30
    )