import base64
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from agent.router import execute_task
from tools import gmail


class GmailTests(unittest.TestCase):

    @patch("tools.gmail.get_gmail_service")
    def test_reads_recent_email_headers_and_plain_text(self, get_service):

        service = Mock()
        get_service.return_value = service
        service.users.return_value.messages.return_value.list.return_value.execute.return_value = {
            "messages": [{"id": "message-1"}]
        }
        body = base64.urlsafe_b64encode(
            b"Hello from Gmail"
        ).decode("ascii").rstrip("=")
        service.users.return_value.messages.return_value.get.return_value.execute.return_value = {
            "id": "message-1",
            "snippet": "Hello from Gmail",
            "payload": {
                "mimeType": "text/plain",
                "headers": [
                    {"name": "From", "value": "Sender <sender@example.com>"},
                    {"name": "Subject", "value": "A test"},
                    {"name": "Date", "value": "Mon, 1 Jan 2026 10:00:00 +0000"}
                ],
                "body": {"data": body}
            }
        }

        result = gmail.read_recent_emails(
            query="is:unread",
            max_results=1
        )

        service.users.return_value.messages.return_value.list.assert_called_once_with(
            userId="me",
            q="is:unread",
            maxResults=1
        )
        self.assertEqual(result["emails"][0]["subject"], "A test")
        self.assertEqual(
            result["emails"][0]["body"],
            "Hello from Gmail"
        )

    def test_rejects_email_limits_outside_supported_range(self):

        with self.assertRaises(ValueError):

            gmail.read_recent_emails(max_results=0)

        with self.assertRaises(ValueError):

            gmail.read_recent_emails(max_results=11)

    @patch("tools.gmail.build")
    @patch("tools.gmail.InstalledAppFlow.from_client_secrets_file")
    def test_oauth_login_saves_token_with_read_only_scope(
        self,
        from_client_secrets_file,
        build
    ):

        with tempfile.TemporaryDirectory() as directory:

            credentials_dir = Path(directory)
            client_file = credentials_dir / "credentials.json"
            token_file = credentials_dir / "token.json"
            client_file.write_text("{}", encoding="utf-8")

            token = Mock(
                valid=True,
                expired=False
            )
            token.to_json.return_value = '{"token":"local-test"}'
            flow = Mock()
            flow.run_local_server.return_value = token
            from_client_secrets_file.return_value = flow

            with (
                patch.object(gmail, "CREDENTIALS_DIR", credentials_dir),
                patch.object(gmail, "CREDENTIALS_FILE", client_file),
                patch.object(gmail, "TOKEN_FILE", token_file)
            ):
                gmail.get_gmail_service()

            from_client_secrets_file.assert_called_once_with(
                str(client_file),
                ["https://www.googleapis.com/auth/gmail.readonly"]
            )
            flow.run_local_server.assert_called_once_with(port=0)
            self.assertEqual(
                json.loads(token_file.read_text(encoding="utf-8")),
                {"token": "local-test"}
            )
            build.assert_called_once()

    @patch("agent.router.read_recent_emails")
    def test_gmail_read_requires_approval(self, read_recent_emails):

        task = {
            "application": "gmail",
            "action": "read",
            "query": "is:unread"
        }

        result = execute_task(task)

        self.assertEqual(result["status"], "awaiting_approval")
        read_recent_emails.assert_not_called()

    @patch("agent.router.read_recent_emails")
    def test_approved_gmail_read_uses_requested_query(
        self,
        read_recent_emails
    ):

        read_recent_emails.return_value = {"emails": []}

        result = execute_task(
            {
                "application": "gmail",
                "action": "read",
                "query": "is:unread"
            },
            approved=True
        )

        self.assertEqual(result["status"], "read_completed")
        self.assertEqual(result["query"], "is:unread")
        read_recent_emails.assert_called_once_with(
            query="is:unread"
        )


if __name__ == "__main__":

    unittest.main()
