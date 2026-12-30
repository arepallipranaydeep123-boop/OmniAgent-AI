import os
import requests

from dotenv import load_dotenv

from messaging.models import (
    Contact,
    MessageContent
)


load_dotenv()


class WhatsAppBusinessAPI:

    def __init__(self):

        self.token = os.getenv(
            "WHATSAPP_ACCESS_TOKEN"
        )

        self.phone_id = os.getenv(
            "WHATSAPP_PHONE_NUMBER_ID"
        )

        self.version = os.getenv(
            "WHATSAPP_API_VERSION"
        )

        if not all([
            self.token,
            self.phone_id,
            self.version
        ]):

            raise ValueError(
                "WhatsApp Business API configuration missing."
            )

        self.url = (

            f"https://graph.facebook.com/"

            f"{self.version}/"

            f"{self.phone_id}/messages"
        )


    def send_text(

        self,

        phone,

        message,

        approved=False,

        recipient_opted_in=False
    ):

        if not approved:

            return {
                "status": "approval_required"
            }

        if not recipient_opted_in:

            return {
                "status": "recipient_consent_required"
            }

        contact = Contact(
            name="Recipient",
            phone=phone
        )

        content = MessageContent(
            message=message
        )

        payload = {

            "messaging_product": "whatsapp",

            "recipient_type": "individual",

            "to": contact.phone.lstrip("+"),

            "type": "text",

            "text": {
                "preview_url": False,
                "body": content.message
            }
        }

        headers = {

            "Authorization": f"Bearer {self.token}",

            "Content-Type": "application/json"
        }

        response = requests.post(

            self.url,

            headers=headers,

            json=payload,

            timeout=30
        )

        response.raise_for_status()

        return {

            "status": "accepted_by_api",

            "response": response.json()
        }