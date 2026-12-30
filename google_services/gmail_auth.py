from pathlib import Path

from google.auth.transport.requests import Request

from google.oauth2.credentials import Credentials

from google_auth_oauthlib.flow import InstalledAppFlow

from googleapiclient.discovery import build


BASE_DIR = Path(
    __file__
).resolve().parent.parent


CREDENTIALS_FILE = (
    BASE_DIR / "credentials" / "credentials.json"
)


TOKEN_FILE = (
    BASE_DIR / "credentials" / "token.json"
)


SCOPES = [

    "https://www.googleapis.com/auth/gmail.readonly"
]


def get_gmail_service():

    creds = None

    if TOKEN_FILE.exists():

        creds = Credentials.from_authorized_user_file(

            str(TOKEN_FILE),

            SCOPES
        )

    if not creds or not creds.valid:

        if (
            creds
            and creds.expired
            and creds.refresh_token
        ):

            creds.refresh(Request())

        else:

            if not CREDENTIALS_FILE.exists():

                raise FileNotFoundError(
                    "credentials.json is missing."
                )

            flow = InstalledAppFlow.from_client_secrets_file(

                str(CREDENTIALS_FILE),

                SCOPES
            )

            creds = flow.run_local_server(
                port=0
            )

        TOKEN_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        TOKEN_FILE.write_text(

            creds.to_json(),

            encoding="utf-8"
        )

    return build(

        "gmail",

        "v1",

        credentials=creds,

        cache_discovery=False
    )