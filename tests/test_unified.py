import unittest

from unittest.mock import patch

from unified.graph import run_unified_agent

from unified.actions import (
    launch_application,
    execute_application_plan
)


class TestUnifiedAgent(unittest.TestCase):

    def test_empty_command(self):

        result = run_unified_agent("")

        self.assertEqual(
            result["status"],
            "error"
        )


    @patch("unified.graph.classify_command")
    @patch("food.graph.run_food_agent")
    def test_food_routing(
        self,
        mock_food,
        mock_classifier
    ):

        mock_classifier.return_value = {
            "module": "food",
            "reason": "Food request"
        }

        mock_food.return_value = {
            "status": "completed",
            "results": []
        }

        result = run_unified_agent(
            "Find chicken biryani"
        )

        self.assertEqual(
            result["module"],
            "food"
        )

        mock_food.assert_called_once()


    @patch("movies.graph.run_movie_agent")
    def test_movie_routing(self, mock_movies):

        mock_movies.return_value = {
            "status": "completed",
            "results": []
        }

        result = run_unified_agent(
            "Find movie tickets",
            selected_module="movies"
        )

        self.assertEqual(
            result["module"],
            "movies"
        )

        mock_movies.assert_called_once()


    @patch("messaging.graph.run_whatsapp_agent")
    def test_whatsapp_routing(
        self,
        mock_whatsapp
    ):

        mock_whatsapp.return_value = {
            "status": "message_ready"
        }

        result = run_unified_agent(
            "Write a birthday message",
            selected_module="whatsapp"
        )

        self.assertEqual(
            result["module"],
            "whatsapp"
        )


    def test_invalid_module(self):

        result = run_unified_agent(
            "Hello",
            selected_module="unknown"
        )

        self.assertEqual(
            result["status"],
            "error"
        )


    def test_launch_without_approval(self):

        result = launch_application(
            "instagram",
            approved=False
        )

        self.assertEqual(
            result["status"],
            "approval_required"
        )


    def test_plan_without_approval(self):

        plan = {
            "summary": "Open YouTube",
            "tasks": [
                {
                    "application": "youtube",
                    "action": "open"
                }
            ]
        }

        result = execute_application_plan(
            plan,
            approved=False
        )

        self.assertEqual(
            result["status"],
            "approval_required"
        )


if __name__ == "__main__":

    unittest.main()