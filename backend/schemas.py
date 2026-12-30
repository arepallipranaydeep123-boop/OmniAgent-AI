from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


Application = Literal[
    "chat",
    "youtube",
    "instagram",
    "whatsapp",
    "swiggy",
    "zomato",
    "bookmyshow",
    "amazon",
    "flipkart",
    "gmail"
]


Intent = Literal[
    "chat",
    "open_app",
    "search",
    "prepare_message",
    "prepare_caption",
    "prepare_order",
    "prepare_booking",
    "read_email"
]


class CommandRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    command: str = Field(
        min_length=1,
        max_length=1000
    )

    language: Literal[
        "auto",
        "en",
        "te",
        "hi"
    ] = "auto"

    save_history: bool = False

class RouteDecision(BaseModel):

    model_config = ConfigDict(extra="forbid")

    application: Application

    intent: Intent

    query: str = Field(max_length=500)

    reply: str = Field(max_length=2000)


class CommandResponse(BaseModel):

    request_id: str

    user_id: str

    application: Application

    intent: Intent

    status: Literal[
        "answered",
        "prepared",
        "unavailable"
    ]

    message: str

    requires_confirmation: bool = False

    client_action: str | None = None

    data: dict = Field(default_factory=dict)
    history_saved: bool = False