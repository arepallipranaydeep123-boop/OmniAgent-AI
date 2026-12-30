import unittest

from datetime import date, timedelta

from unittest.mock import patch

from movies.service import search_movies

from movies.booking import (
    prepare_booking,
    confirm_booking
)


class TestMovieService(unittest.TestCase):

    def test_city_filter(self):

        results = search_movies({
            "city": "Warangal"
        })

        self.assertEqual(len(results), 4)


    def test_budget_filter(self):

        results = search_movies({
            "city": "Warangal",
            "tickets": 2,
            "budget": 500
        })

        self.assertEqual(len(results), 3)

        self.assertEqual(
            results[0]["estimated_total"],
            350
        )


    def test_evening_filter(self):

        results = search_movies({
            "city": "Warangal",
            "tickets": 2,
            "budget": 500,
            "after_time": "18:00:00"
        })

        self.assertEqual(len(results), 2)


    def test_language_filter(self):

        results = search_movies({
            "city": "Hyderabad",
            "language": "English"
        })

        self.assertEqual(len(results), 1)


    def test_tomorrow(self):

        tomorrow = (
            date.today() + timedelta(days=1)
        )

        results = search_movies({
            "city": "Warangal",
            "show_date": tomorrow.isoformat()
        })

        self.assertEqual(len(results), 1)


    def test_low_budget(self):

        results = search_movies({
            "city": "Warangal",
            "budget": 100
        })

        self.assertEqual(results, [])


    def test_sold_out(self):

        results = search_movies({
            "city": "Warangal"
        })

        ids = [
            item["id"]
            for item in results
        ]

        self.assertNotIn("M008", ids)


    def test_cancel_booking(self):

        show = search_movies({
            "city": "Warangal"
        })[0]

        draft = prepare_booking(show)

        result = confirm_booking(
            draft,
            approved=False
        )

        self.assertEqual(
            result["status"],
            "cancelled"
        )

        self.assertFalse(
            result["booking_completed"]
        )


    @patch(
        "movies.booking.BookMyShowAdapter.open_app"
    )
    def test_confirm_booking(self, mock_open):

        mock_open.return_value = {
            "status": "launch_requested"
        }

        show = search_movies({
            "city": "Warangal"
        })[0]

        draft = prepare_booking(show)

        result = confirm_booking(
            draft,
            approved=True
        )

        mock_open.assert_called_once()

        self.assertEqual(
            result["status"],
            "app_launch_requested"
        )

        self.assertFalse(
            result["booking_completed"]
        )


if __name__ == "__main__":

    unittest.main()