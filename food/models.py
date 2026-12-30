from typing import Literal
from pydantic import BaseModel, Field


class FoodRequest(BaseModel):

    food: str = Field(min_length=1)

    platform: Literal[
        "swiggy",
        "zomato",
        "both"
    ] = "both"

    budget: float | None = Field(
        default=None,
        ge=0
    )

    quantity: int = Field(
        default=1,
        ge=1,
        le=20
    )

    vegetarian: bool | None = None

    sort_by: Literal[
        "price",
        "rating"
    ] = "price"


class FoodItem(BaseModel):

    id: str
    platform: Literal["swiggy", "zomato"]
    restaurant: str
    food: str

    price: float = Field(ge=0)

    rating: float = Field(ge=0, le=5)

    delivery_fee: float = Field(ge=0)

    vegetarian: bool