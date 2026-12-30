import unittest
from unittest.mock import patch

from social.planner import understand_instagram_command


class InstagramPlannerTests(unittest.TestCase):

    @patch("social.planner.client.chat.completions.create")
    def test_parses_counted_hashtag_request_without_llm(self, create):

        result = understand_instagram_command(
            "Generate 10 Python hashtag"
        )

        self.assertEqual(
            result,
            {
                "action": "hashtags",
                "topic": "Python",
                "tone": "casual",
                "language": "English",
                "hashtag_count": 10
            }
        )
        create.assert_not_called()

    @patch("social.planner.client.chat.completions.create")
    def test_defaults_and_caps_hashtag_count(self, create):

        default_result = understand_instagram_command(
            "Suggest Python hashtags"
        )
        capped_result = understand_instagram_command(
            "Create 50 Python hashtags"
        )

        self.assertEqual(default_result["hashtag_count"], 5)
        self.assertEqual(capped_result["hashtag_count"], 30)
        create.assert_not_called()


if __name__ == "__main__":

    unittest.main()
