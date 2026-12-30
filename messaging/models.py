from typing import Literal

from pydantic import BaseModel, Field


class WhatsAppRequest(BaseModel):

    action: Literal[
        "open",
        "draft",
        "send"
    ] = "draft"

    recipient: str = ""

    topic: str = ""

    exact_message: str | None = None

    language: Literal[
        "English",
        "Telugu",
        "Hindi"
    ] = "English"

    tone: Literal[
        "casual",
        "professional",
        "friendly",
        "formal",
        "funny"
    ] = "friendly"


class Contact(BaseModel):

    name: str = Field(min_length=1)

    phone: str = Field(
        pattern=r"^\+[1-9]\d{7,14}$"
    )


class MessageContent(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=4000
    )