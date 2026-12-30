import os
import unittest

from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.main import app

from backend.schemas import RouteDecision


client = TestClient(app)

TEST_TOKEN = "local-test-token-" + "x" * 40


class TestOmniAgentAPI(unittest.TestCase):

    def test_health(self):

        response = client.get("/health")

        self.assertEqual(
            response.status_code,
            200
        )

    def test_unauthorized_access(self):

        response = client.get("/api/v1/user")

        self.assertEqual(
            response.status_code,
            401
        )

    def test_user_authentication(self):

        with patch.dict(
            os.environ,
            {"OMNI_TESTER_TOKEN_1": TEST_TOKEN}
        ):

            response = client.get(

                "/api/v1/user",

                headers={
                    "Authorization": f"Bearer {TEST_TOKEN}"
                }

            )

            self.assertEqual(
                response.status_code,
                200
            )

            self.assertEqual(
                response.json()["user_id"],
                "tester_1"
            )

    def test_open_youtube(self):

        decision = RouteDecision(
            application="youtube",
            intent="open_app",
            query="",
            reply="Ready to open YouTube."
        )

        with patch.dict(
            os.environ,
            {"OMNI_TESTER_TOKEN_1": TEST_TOKEN}
        ):

            with patch(
                "backend.graph.classify_command",
                return_value=decision
            ):

                response = client.post(

                    "/api/v1/command",

                    headers={
                        "Authorization":
                            f"Bearer {TEST_TOKEN}"
                    },

                    json={
                        "command": "Open YouTube",
                        "language": "en"
                    }

                )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()["application"],
            "youtube"
        )

        self.assertEqual(
            response.json()["status"],
            "prepared"
        )

    def test_empty_command(self):

        with patch.dict(
            os.environ,
            {"OMNI_TESTER_TOKEN_1": TEST_TOKEN}
        ):

            response = client.post(

                "/api/v1/command",

                headers={
                    "Authorization":
                        f"Bearer {TEST_TOKEN}"
                },

                json={
                    "command": "",
                    "language": "en"
                }

            )

        self.assertEqual(
            response.status_code,
            422
        )


if __name__ == "__main__":
    unittest.main()