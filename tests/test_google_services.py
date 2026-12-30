import unittest
import base64

from unittest.mock import patch

from urllib.parse import (
    urlparse,
    parse_qs
)

from google_services.youtube import YouTubeAgent

from google_services.gmail import (
    decode_body,
    extract_body
)

from google_services.models import GoogleRequest

from google_services.android import open_android_app


class TestGoogleServices(unittest.TestCase):

    def test_youtube_search_url(self):

        agent = YouTubeAgent()

        url = agent.search_url(
            "Python Telugu"
        )

        query = parse_qs(
            urlparse(url).query
        )

        self.assertEqual(

            query["search_query"][0],

            "Python Telugu"
        )

    def test_decode_email(self):

        encoded = base64.urlsafe_b64encode(

            b"Hello World"

        ).decode()

        self.assertEqual(

            decode_body(encoded),

            "Hello World"
        )

    def test_empty_email(self):

        self.assertEqual(
            decode_body(""),
            ""
        )

    def test_email_body(self):

        encoded = base64.urlsafe_b64encode(

            b"Interview tomorrow"

        ).decode()

        payload = {

            "mimeType": "text/plain",

            "body": {
                "data": encoded
            }
        }

        self.assertEqual(

            extract_body(payload),

            "Interview tomorrow"
        )

    def test_request_model(self):

        request = GoogleRequest(

            application="youtube",

            action="search",

            query="Python"
        )

        self.assertEqual(
            request.max_results,
            5
        )

    def test_invalid_application(self):

        with self.assertRaises(ValueError):

            GoogleRequest(

                application="unknown",

                action="search"
            )

    @patch(
        "google_services.android.subprocess.run"
    )
    def test_android_launch(self, mock_run):

        mock_run.return_value.returncode = 0

        mock_run.return_value.stdout = (
            "Events injected: 1"
        )

        result = open_android_app(
            "youtube"
        )

        self.assertEqual(

            result["status"],

            "launch_requested"
        )


if __name__ == "__main__":

    unittest.main()