from uuid import uuid4
from datetime import datetime

from food.service import ADAPTERS


def prepare_order(item):

    return {
        "draft_id": str(uuid4()),

        "platform": item["platform"],

        "restaurant": item["restaurant"],

        "food": item["food"],

        "quantity": item["quantity"],

        "unit_price": item["price"],

        "subtotal": item["subtotal"],

        "delivery_fee": item["delivery_fee"],

        "estimated_total": item["estimated_total"],

        "data_source": item["data_source"],

        "created_at": datetime.now().isoformat(),

        "status": "awaiting_confirmation",

        "order_placed": False
    }


def confirm_order(draft, approved=False):

    if not approved:

        return {
            **draft,
            "status": "cancelled",
            "order_placed": False
        }

    if draft["status"] != "awaiting_confirmation":

        return {
            **draft,
            "status": "invalid_draft",
            "order_placed": False
        }

    adapter = ADAPTERS.get(
        draft["platform"]
    )

    if adapter is None:

        return {
            **draft,
            "status": "unsupported_platform"
        }

    result = adapter.open_app()

    return {
        **draft,

        "status": (
            "app_launch_requested"
            if result.get("status") == "launch_requested"
            else "app_launch_failed"
        ),

        "launch_result": result,

        "order_placed": False,

        "message": (
            "Verify the real menu, restaurant, "
            "delivery address and final price "
            "inside the official app."
        )
    }