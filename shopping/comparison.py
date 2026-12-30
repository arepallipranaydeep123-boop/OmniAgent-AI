def filter_products(
    products,
    budget=None,
    min_rating=0,
    quantity=1
):

    results = []

    for product in products:

        total = product["price"] * quantity

        if budget is not None and total > budget:

            continue

        if product["rating"] < min_rating:

            continue

        results.append(product)

    return sorted(
        results,
        key=lambda p: p["price"]
    )


def compare_prices(products):

    grouped = {}

    for product in products:

        name = product["name"]

        grouped.setdefault(name, [])

        grouped[name].append(product)

    comparisons = []

    for name, listings in grouped.items():

        platforms = {
            p["platform"] for p in listings
        }

        if len(platforms) < 2:

            continue

        cheapest = min(
            listings,
            key=lambda p: p["price"]
        )

        highest = max(
            listings,
            key=lambda p: p["price"]
        )

        comparisons.append({

            "product": name,

            "best_platform": cheapest["platform"],

            "lowest_price": cheapest["price"],

            "highest_price": highest["price"],

            "savings": (
                highest["price"]
                - cheapest["price"]
            )
        })

    return comparisons


def recommend_product(products):

    if not products:

        return None

    return max(
        products,
        key=lambda p: (
            p["rating"],
            -p["price"]
        )
    )