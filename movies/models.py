from datetime import date, time
from typing import Literal
from pydantic import BaseModel, Field


class MovieRequest(BaseModel):

    movie: str | None = None

    city: str = Field(min_length=1)

    language: str | None = None

    theatre: str | None = None

    show_date: date = Field(
        default_factory=date.today
    )

    tickets: int = Field(
        default=1,
        ge=1,
        le=10
    )

    budget: float | None = Field(
        default=None,
        ge=0
    )

    after_time: time | None = None

    before_time: time | None = None

    sort_by: Literal[
        "price",
        "rating",
        "time"
    ] = "price"


class MovieShow(BaseModel):

    id: str

    movie: str

    city: str

    theatre: str

    language: str

    format: str

    show_date: date

    show_time: time

    ticket_price: float = Field(ge=0)

    booking_fee: float = Field(ge=0)

    rating: float = Field(ge=0, le=10)

    available_seats: int = Field(ge=0)