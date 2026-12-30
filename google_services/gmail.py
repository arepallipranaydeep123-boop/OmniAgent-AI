import base64

from google_services.gmail_auth import (
    get_gmail_service
)


def decode_body(data):

    if not data:
        return ""

    padding = "=" * (-len(data) % 4)

    return base64.urlsafe_b64decode(

        data + padding

    ).decode(
        "utf-8",
        errors="replace"
    )


def extract_body(payload):

    mime_type = payload.get("mimeType", "")

    if mime_type == "text/plain":

        return decode_body(

            payload.get(
                "body", {}
            ).get("data", "")
        )

    for part in payload.get("parts", []):

        text = extract_body(part)

        if text:
            return text

    return ""


class GmailAgent:

    def __init__(self):

        self.service = get_gmail_service()

    def search_emails(
        self,
        query="",
        max_results=5
    ):

        max_results = max(
            1,
            min(max_results, 25)
        )

        response = self.service.users().messages().list(

            userId="me",

            q=query,

            maxResults=max_results

        ).execute()

        emails = []

        for message in response.get("messages", []):

            emails.append(

                self.get_email(
                    message["id"],
                    include_body=False
                )
            )

        return emails

    def get_email(
        self,
        message_id,
        include_body=True
    ):

        message = self.service.users().messages().get(

            userId="me",

            id=message_id,

            format=(
                "full"
                if include_body
                else "metadata"
            )

        ).execute()

        payload = message.get("payload", {})

        headers = {

            header["name"].lower(): header["value"]

            for header in payload.get("headers", [])
        }

        body = ""

        if include_body:

            body = extract_body(payload)

        return {

            "id": message["id"],

            "thread_id": message["threadId"],

            "sender": headers.get("from", ""),

            "subject": headers.get(
                "subject",
                "No Subject"
            ),

            "date": headers.get("date", ""),

            "snippet": message.get("snippet", ""),

            "body": body
        }

    def unread_emails(self, max_results=5):

        return self.search_emails(

            query="is:unread in:inbox",

            max_results=max_results
        )

    def latest_emails(self, max_results=5):

        return self.search_emails(

            query="in:inbox",

            max_results=max_results
        )
    from email.message import EmailMessage


def create_gmail_draft(
    recipient,
    subject,
    body,
    approved=False
):

    if not approved:

        return {
            "status": "approval_required"
        }

    if not recipient or not subject or not body:

        raise ValueError(
            "Recipient, subject and body are required."
        )

    message = EmailMessage()

    message["To"] = recipient

    message["Subject"] = subject

    message.set_content(body)

    encoded = base64.urlsafe_b64encode(

        message.as_bytes()

    ).decode("utf-8")

    service = get_gmail_service()

    draft = service.users().drafts().create(

        userId="me",

        body={

            "message": {

                "raw": encoded
            }
        }

    ).execute()

    return {

        "status": "draft_created",

        "draft_id": draft["id"],

        "email_sent": False
    }