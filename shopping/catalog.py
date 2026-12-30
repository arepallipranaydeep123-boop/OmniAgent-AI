import json

from pathlib import Path

from shopping.models import Product


PRODUCT_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "products.json"
)


def load_products():

    with open(
        PRODUCT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    return [
        Product.model_validate(product).model_dump()
        for product in data
    ]


def search_products(query, platform="both"):

    query = query.lower().strip()

    if not query:
        return []

    products = load_products()

    results = []

    for product in products:

        searchable = (
            product["name"] + " " +
            product["category"]
        ).lower()

        matches = query in searchable

        platform_matches = (
            platform == "both"
            or product["platform"] == platform
        )

        if matches and platform_matches:

            if product["stock"]:

                results.append(product)

    return results