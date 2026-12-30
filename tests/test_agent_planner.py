import json
import unittest
from unittest.mock import patch

from agent.planner import create_plan


class AgentPlannerTests(unittest.TestCase):

    @patch("agent.planner.client.chat.completions.create")
    def test_normalizes_string_details_from_model(self, create):

        create.return_value.choices[0].message.content = json.dumps({
            "application": "general",
            "action": "chat",
            "item": None,
            "quantity": None,
            "budget": None,
            "details": "birthday wish for Rahul in Telugu",
            "requires_confirmation": False
        })

        result = create_plan(
            "Generate a birthday wish for Rahul in Telugu"
        )

        self.assertEqual(
            result["details"],
            {"description": "birthday wish for Rahul in Telugu"}
        )
        self.assertFalse(result["requires_confirmation"])

    @patch("agent.planner.client.chat.completions.create")
    def test_uses_defaults_for_null_optional_model_fields(self, create):

        create.return_value.choices[0].message.content = json.dumps({
            "application": "general",
            "action": "chat",
            "item": None,
            "quantity": None,
            "budget": None,
            "details": None,
            "requires_confirmation": None
        })

        result = create_plan("hi")

        self.assertEqual(result["details"], {})
        self.assertFalse(result["requires_confirmation"])


if __name__ == "__main__":

    unittest.main()
