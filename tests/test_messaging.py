import unittest

from unittest.mock import patch

from urllib.parse import (
    urlparse,
    parse_qs
)

from messaging.message import (

    prepare_message,

    confirm_message
)

from messaging.whatsapp import WhatsAppAdapter

from messaging.contacts import search_contacts


class TestMessaging(unittest.TestCase):

    def setUp(self):

        self.contact = {

            "name": "Test Contact",

            "phone": "+12025550123"
        }


    def test_prepare_message(self):

        draft = prepare_message(

            self.contact,

            "Hello"
        )

        self.assertEqual(

            draft["status"],

            "awaiting_confirmation"
        )

        self.assertFalse(
            draft["message_sent"]
        )


    def test_empty_message(self):

        with self.assertRaises(ValueError):

            prepare_message(
                self.contact,
                ""
            )


    def test_invalid_phone(self):

        with self.assertRaises(ValueError):

            prepare_message(

                {
                    "name": "Test",
                    "phone": "123"
                },

                "Hello"
            )


    def test_cancel_message(self):

        draft = prepare_message(
            self.contact,
            "Hello"
        )

        result = confirm_message(
            draft,
            approved=False
        )

        self.assertEqual(

            result["status"],

            "cancelled"
        )


    def test_telugu_url(self):

        adapter = WhatsAppAdapter()

        message = "శుభోదయం"

        url = adapter.build_chat_url(

            self.contact["phone"],

            message
        )

        parsed = parse_qs(
            urlparse(url).query
        )

        self.assertEqual(

            parsed["text"][0],

            message
        )


    @patch("messaging.contacts.load_contacts")
    def test_contact_search(self, mock_load):

        mock_load.return_value = [
            self.contact
        ]

        results = search_contacts("Test")

        self.assertEqual(
            len(results),
            1
        )


    @patch(
        "messaging.message.WhatsAppAdapter.open_chat"
    )
    def test_confirm_message(self, mock_open):

        mock_open.return_value = {

            "status": "chat_launch_requested",

            "message_sent": False
        }

        draft = prepare_message(

            self.contact,

            "Hello"
        )

        result = confirm_message(

            draft,

            approved=True
        )

        mock_open.assert_called_once()

        self.assertFalse(
            result["message_sent"]
        )

        self.assertEqual(

            result["status"],

            "chat_launch_requested"
        )


if __name__ == "__main__":

    unittest.main()