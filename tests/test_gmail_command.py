import unittest
from unittest.mock import patch

from fastapi import HTTPException

from backend.graph import run_command
from backend.schemas import RouteDecision


class GmailCommandTests(unittest.TestCase):
    def test_chat_command_reads_requested_count_for_authenticated_user(self):
        route = RouteDecision(
            application="gmail",
            intent="read_email",
            query="lastest 2",
            reply=""
        )
        emails = [
            {
                "subject": "First subject",
                "from": "first@example.com",
                "date": "Today"
            },
            {
                "subject": "Second subject",
                "from": "second@example.com",
                "date": "Yesterday"
            }
        ]

        with (
            patch("backend.graph.classify_command", return_value=route),
            patch(
                "backend.services.read_gmail_messages",
                return_value=emails
            ) as read_messages
        ):
            state = run_command(
                "show lastest 2 mails",
                user_id="authenticated-user"
            )

        read_messages.assert_called_once_with("authenticated-user", 2)
        self.assertEqual(state["result"]["status"], "answered")
        self.assertIn("First subject", state["result"]["message"])
        self.assertIn("Second subject", state["result"]["message"])
        self.assertNotIn("Multi-user Gmail authorization", state["result"]["message"])

    def test_chat_command_prompts_to_connect_gmail(self):
        route = RouteDecision(
            application="gmail",
            intent="read_email",
            query="lastest 2",
            reply=""
        )

        with (
            patch("backend.graph.classify_command", return_value=route),
            patch(
                "backend.services.read_gmail_messages",
                side_effect=HTTPException(
                    status_code=404,
                    detail="Gmail is not connected"
                )
            )
        ):
            state = run_command(
                "show lastest 2 mails",
                user_id="authenticated-user"
            )

        self.assertEqual(state["result"]["status"], "unavailable")
        self.assertIn("Connect Gmail", state["result"]["message"])
        self.assertTrue(
            state["result"]["data"]["authorization_required"]
        )


if __name__ == "__main__":
    unittest.main()
