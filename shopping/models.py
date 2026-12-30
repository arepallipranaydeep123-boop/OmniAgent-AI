from typing import Literal
from pydantic import BaseModel, Field


class ShoppingRequest(BaseModel):

    action: Literal[
        "open",
        "search",
        "compare",
        "buy"
    ] = "search"

    platform: Literal[
        "amazon",
        "flipkart",
        "both"
    ] = "both"

    product: str = ""

    budget: float | None = Field(
        default=None,
        ge=0
    )

    min_rating: float = Field(
        default=0,
        ge=0,
        le=5
    )

    quantity: int = Field(
        default=1,
        ge=1,
        le=100
    )


class Product(BaseModel):

    id: str

    name: str

    category: str

    platform: Literal["amazon", "flipkart"]

    price: float = Field(gt=0)

    rating: float = Field(ge=0, le=5)

    stock: bool = True