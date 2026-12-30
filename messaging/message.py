from uuid import uuid4

from datetime import datetime

from messaging.models import (
    Contact,
    MessageContent
)

from messaging.whatsapp import WhatsAppAdapter


def prepare_message(contact, message):

    contact = Contact.model_validate(contact)

    content = MessageContent(
        message=message.strip()
    )

    return {

        "draft_id": str(uuid4()),

        "platform": "whatsapp",

        "recipient": contact.name,

        "phone": contact.phone,

        "message": content.message,

        "created_at": datetime.now().isoformat(),

        "status": "awaiting_confirmation",

        "message_sent": False
    }


def confirm_message(
    draft,
    approved=False,
    mode="android"
):

    if not approved:

        return {
            **draft,
            "status": "cancelled",
            "message_sent": False
        }

    if draft["status"] != "awaiting_confirmation":

        return {
            **draft,
            "status": "invalid_draft",
            "message_sent": False
        }

    adapter = WhatsAppAdapter()

    result = adapter.open_chat(

        phone=draft["phone"],

        message=draft["message"],

        mode=mode
    )

    return {

        **draft,

        "status": result["status"],

        "execution_result": result,

        "message_sent": False
    }