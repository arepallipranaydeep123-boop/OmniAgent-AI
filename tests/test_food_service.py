import unittest

from food.service import search_food


class TestFoodService(unittest.TestCase):

    def test_budget_filter(self):

        results = search_food({
            "food": "chicken biryani",
            "budget": 250
        })

        self.assertEqual(len(results), 3)

    def test_quantity(self):

        results = search_food({
            "food": "chicken biryani",
            "budget": 500,
            "quantity": 2
        })

        self.assertEqual(len(results), 3)

        self.assertEqual(
            results[0]["estimated_total"],
            403
        )

    def test_swiggy_only(self):

        results = search_food({
            "food": "chicken biryani",
            "platform": "swiggy"
        })

        self.assertEqual(len(results), 2)

    def test_low_budget(self):

        results = search_food({
            "food": "chicken biryani",
            "budget": 100
        })

        self.assertEqual(results, [])

    def test_rating_sort(self):

        results = search_food({
            "food": "chicken biryani",
            "sort_by": "rating"
        })

        self.assertEqual(
            results[0]["rating"],
            4.6
        )

    def test_vegetarian(self):

        results = search_food({
            "food": "biryani",
            "vegetarian": True
        })

        self.assertEqual(len(results), 2)


if __name__ == "__main__":

    unittest.main()