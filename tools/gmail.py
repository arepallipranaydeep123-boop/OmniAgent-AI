import base64
from email.header import decode_header, make_header
from html.parser import HTMLParser
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CREDENTIALS_DIR = PROJECT_ROOT / "credentials"
CREDENTIALS_FILE = CREDENTIALS_DIR / "credentials.json"
TOKEN_FILE = CREDENTIALS_DIR / "token.json"
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
MAX_EMAILS_PER_REQUEST = 10
MAX_BODY_CHARACTERS = 5000


class _HTMLTextParser(HTMLParser):

    def __init__(self):

        super().__init__()
        self.parts = []

    def handle_data(self, data):

        self.parts.append(data)


def _decode_header_value(value):

    return str(make_header(decode_header(value or "")))


def _decode_body_data(data):

    padding = "=" * (-len(data) % 4)
    decoded = base64.urlsafe_b64decode(data + padding)

    return decoded.decode("utf-8", errors="replace")


def _collect_body_parts(payload, plain_text, html_text):

    if payload.get("filename"):

        return

    mime_type = payload.get("mimeType")
    data = payload.get("body", {}).get("data")

    if data:

        text = _decode_body_data(data)

        if mime_type == "text/plain":

            plain_text.append(text)

        elif mime_type == "text/html":

            html_text.append(text)

    for part in payload.get("parts", []):

        _collect_body_parts(part, plain_text, html_text)


def _extract_body(payload):

    plain_text = []
    html_text = []

    _collect_body_parts(payload, plain_text, html_text)

    if plain_text:

        return "\n".join(plain_text).strip()

    if html_text:

        parser = _HTMLTextParser()

        for html in html_text:

            parser.feed(html)

        return " ".join(
            " ".join(parser.parts).split()
        )

    return ""


def get_gmail_service():

    credentials = None

    if TOKEN_FILE.is_file():

        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE),
            SCOPES
        )

    if credentials and credentials.expired and credentials.refresh_token:

        credentials.refresh(Request())

    if not credentials or not credentials.valid:

        if not CREDENTIALS_FILE.is_file():

            raise FileNotFoundError(
                "Gmail OAuth client file not found. Download the "
                "OAuth client JSON and save it as "
                f"{CREDENTIALS_FILE}."
            )

        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE),
            SCOPES
        )

        credentials = flow.run_local_server(port=0)

    CREDENTIALS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    TOKEN_FILE.write_text(
        credentials.to_json(),
        encoding="utf-8"
    )

    return build(
        "gmail",
        "v1",
        credentials=credentials,
        cache_discovery=False
    )


def read_recent_emails(query="in:inbox", max_results=5):

    if not isinstance(max_results, int) or not (
        1 <= max_results <= MAX_EMAILS_PER_REQUEST
    ):

        raise ValueError(
            f"max_results must be between 1 and "
            f"{MAX_EMAILS_PER_REQUEST}."
        )

    service = get_gmail_service()

    response = service.users().messages().list(
        userId="me",
        q=query.strip() or "in:inbox",
        maxResults=max_results
    ).execute()

    emails = []

    for message in response.get("messages", []):

        full_message = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="full"
        ).execute()

        payload = full_message.get("payload", {})
        headers = {
            header.get("name", "").lower():
                _decode_header_value(header.get("value", ""))
            for header in payload.get("headers", [])
        }

        body = _extract_body(payload)

        emails.append({
            "id": full_message.get("id", message["id"]),
            "from": headers.get("from", ""),
            "subject": headers.get("subject", ""),
            "date": headers.get("date", ""),
            "snippet": full_message.get("snippet", ""),
            "body": body[:MAX_BODY_CHARACTERS]
        })

    return {
        "query": query.strip() or "in:inbox",
        "emails": emails
    }
