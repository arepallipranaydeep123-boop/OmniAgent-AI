from food.swiggy import SwiggyAdapter
from food.zomato import ZomatoAdapter
from food.models import FoodRequest


ADAPTERS = {
    "swiggy": SwiggyAdapter(),
    "zomato": ZomatoAdapter()
}


def search_food(request):

    request = FoodRequest.model_validate(request)

    results = []

    if request.platform == "both":

        platforms = ["swiggy", "zomato"]

    else:

        platforms = [request.platform]

    for platform in platforms:

        adapter = ADAPTERS[platform]

        items = adapter.search_food(
            request.food
        )

        for item in items:

            if request.vegetarian is not None:

                if item["vegetarian"] != request.vegetarian:

                    continue

            subtotal = (
                item["price"] * request.quantity
            )

            total = round(
                subtotal + item["delivery_fee"],
                2
            )

            if request.budget is not None:

                if total > request.budget:

                    continue

            result = {
                **item,
                "quantity": request.quantity,
                "subtotal": subtotal,
                "estimated_total": total,
                "data_source": "sample_menu"
            }

            results.append(result)

    if request.sort_by == "rating":

        results.sort(
            key=lambda item: (
                -item["rating"],
                item["estimated_total"]
            )
        )

    else:

        results.sort(
            key=lambda item: item["estimated_total"]
        )

    return results