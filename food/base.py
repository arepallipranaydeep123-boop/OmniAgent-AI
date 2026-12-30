import json
from pathlib import Path

from food.models import FoodItem

from adapters.android_adapter import AndroidAdapter


DATA_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "food_menu.json"
)


class FoodAdapter:

    platform = None

    def load_menu(self):

        with open(
            DATA_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        return [
            FoodItem.model_validate(item).model_dump()
            for item in data
            if item["platform"] == self.platform
        ]

    def search_food(self, query):

        query = query.lower().strip()

        words = query.split()

        menu = self.load_menu()

        results = []

        for item in menu:

            name = item["food"].lower()

            if all(word in name for word in words):

                results.append(item)

        return results

    def open_app(self):

        adapter = AndroidAdapter(self.platform)

        return adapter.open_app()