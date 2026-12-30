import unittest

from unittest.mock import patch

from social.post import (
    prepare_post,
    confirm_post
)


class TestInstagram(unittest.TestCase):

    def setUp(self):

        self.content = {

            "caption": "My Python project",

            "hashtags": [
                "#Python",
                "#Coding"
            ]
        }


    def test_prepare_post(self):

        draft = prepare_post(self.content)

        self.assertEqual(
            draft["status"],
            "awaiting_confirmation"
        )

        self.assertFalse(
            draft["published"]
        )


    def test_caption_combination(self):

        draft = prepare_post(self.content)

        self.assertIn(
            "#Python",
            draft["full_caption"]
        )


    def test_cancel_post(self):

        draft = prepare_post(self.content)

        result = confirm_post(
            draft,
            approved=False
        )

        self.assertEqual(
            result["status"],
            "cancelled"
        )


    @patch(
        "social.post.InstagramAdapter.open_app"
    )
    def test_confirm_post(self, mock_open):

        mock_open.return_value = {
            "status": "launch_requested"
        }

        draft = prepare_post(self.content)

        result = confirm_post(
            draft,
            approved=True
        )

        mock_open.assert_called_once()

        self.assertEqual(
            result["status"],
            "launch_requested"
        )

        self.assertFalse(
            result["published"]
        )


    def test_long_caption(self):

        with self.assertRaises(ValueError):

            prepare_post({
                "caption": "A" * 2300,
                "hashtags": []
            })


if __name__ == "__main__":

    unittest.main()