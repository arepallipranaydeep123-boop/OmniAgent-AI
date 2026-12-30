from uuid import uuid4

from shopping.models import Product
from shopping.adapter import ShoppingAdapter


def prepare_cart(
    product,
    quantity=1,
    budget=None
):

    product = Product.model_validate(
        product
    ).model_dump()

    if quantity < 1:

        raise ValueError("Invalid quantity")

    if not product["stock"]:

        raise ValueError("Product unavailable")

    total = product["price"] * quantity

    if budget is not None and total > budget:

        raise ValueError("Budget exceeded")

    return {

        "cart_id": str(uuid4()),

        "product": product,

        "quantity": quantity,

        "estimated_total": total,

        "budget": budget,

        "status": "awaiting_confirmation",

        "order_placed": False
    }


def confirm_cart(cart, approved=False):

    if not approved:

        return {
            **cart,
            "status": "cancelled"
        }

    if cart["status"] != "awaiting_confirmation":

        raise ValueError("Invalid cart status")

    adapter = ShoppingAdapter()

    result = adapter.open_search(

        cart["product"]["platform"],

        cart["product"]["name"]
    )

    return {

        **cart,

        "status": result["status"],

        "order_placed": False
    }