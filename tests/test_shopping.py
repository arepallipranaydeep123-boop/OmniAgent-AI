import unittest

from unittest.mock import patch

from shopping.catalog import search_products

from shopping.comparison import (
    filter_products,
    compare_prices
)

from shopping.cart import (
    prepare_cart,
    confirm_cart
)


class TestShopping(unittest.TestCase):

    def setUp(self):

        self.products = search_products(
            "smartphone"
        )


    def test_search(self):

        self.assertEqual(
            len(self.products),
            4
        )


    def test_budget_filter(self):

        results = filter_products(
            self.products,
            budget=16000
        )

        self.assertEqual(len(results), 2)


    def test_rating_filter(self):

        results = filter_products(
            self.products,
            min_rating=4.5
        )

        self.assertEqual(len(results), 1)


    def test_comparison(self):

        results = compare_prices(
            self.products
        )

        self.assertEqual(len(results), 2)


    def test_cart(self):

        cart = prepare_cart(
            self.products[0]
        )

        self.assertFalse(
            cart["order_placed"]
        )


    def test_budget_exceeded(self):

        with self.assertRaises(ValueError):

            prepare_cart(

                self.products[0],

                budget=1000
            )


    def test_cancel(self):

        cart = prepare_cart(
            self.products[0]
        )

        result = confirm_cart(
            cart,
            approved=False
        )

        self.assertEqual(
            result["status"],
            "cancelled"
        )


    @patch(
        "shopping.cart.ShoppingAdapter.open_search"
    )
    def test_approval(self, mock_open):

        mock_open.return_value = {
            "status": "launch_requested"
        }

        cart = prepare_cart(
            self.products[0]
        )

        result = confirm_cart(
            cart,
            approved=True
        )

        mock_open.assert_called_once()

        self.assertFalse(
            result["order_placed"]
        )


if __name__ == "__main__":

    unittest.main()