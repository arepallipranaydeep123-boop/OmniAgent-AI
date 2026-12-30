import unittest

from unittest.mock import patch

from voice.graph import execute_voice_plan

from voice.assistant import confirmation_message


class TestVoiceSafety(unittest.TestCase):

    def setUp(self):

        self.plan = {

            "summary": "Open YouTube",

            "tasks": [

                {
                    "application": "youtube",
                    "action": "open",
                    "query": None
                }
            ]
        }


    @patch("voice.graph.run_execution")
    def test_no_approval(self, mock_run):

        result = execute_voice_plan(

            self.plan,

            approved=False
        )

        self.assertEqual(

            result["status"],

            "cancelled"
        )

        mock_run.assert_not_called()


    @patch("voice.graph.run_execution")
    def test_approved_execution(self, mock_run):

        mock_run.return_value = {

            "status": "finished"
        }

        result = execute_voice_plan(

            self.plan,

            approved=True,

            mode="web"
        )

        mock_run.assert_called_once()

        self.assertEqual(

            result["status"],

            "finished"
        )


    def test_invalid_mode(self):

        with self.assertRaises(ValueError):

            execute_voice_plan(

                self.plan,

                approved=True,

                mode="unknown"
            )


    def test_english_response(self):

        self.assertIn(

            "confirm",

            confirmation_message("en")
        )


    def test_telugu_response(self):

        self.assertTrue(

            confirmation_message("te")
        )


    def test_hindi_response(self):

        self.assertTrue(

            confirmation_message("hi")
        )


if __name__ == "__main__":

    unittest.main()