import os
import secrets
import hashlib
import base64

from pathlib import Path
from urllib.parse import urlencode

import httpx
import psycopg

from dotenv import load_dotenv
from cryptography.fernet import Fernet, InvalidToken

from fastapi import Depends, HTTPException
from fastapi.responses import JSONResponse, PlainTextResponse


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

GOOGLE_AUTH_URL = (
    "https://accounts.google.com/o/oauth2/v2/auth"
)

GOOGLE_TOKEN_URL = (
    "https://oauth2.googleapis.com/token"
)

GMAIL_API_URL = (
    "https://gmail.googleapis.com/gmail/v1/users/me"
)

GMAIL_SCOPE = (
    "https://www.googleapis.com/auth/gmail.readonly"
)


# Environment configuration

def config(name):

    value = os.getenv(name)

    if not value:

        raise HTTPException(
            status_code=503,
            detail=f"Missing configuration: {name}"
        )

    return value


# Database connection

def db():

    ca_file = Path(config("GMAIL_DB_CA_FILE"))

    if not ca_file.is_absolute():
        ca_file = BASE_DIR / ca_file

    database_url = (
        os.getenv("GMAIL_DATABASE_URL")
        or os.getenv("DATABASE_URL")
    )

    if not database_url:
        raise HTTPException(
            status_code=503,
            detail=(
                "Missing configuration: "
                "GMAIL_DATABASE_URL or DATABASE_URL"
            )
        )

    try:
        return psycopg.connect(
            database_url,
            sslmode="verify-full",
            sslrootcert=str(ca_file),
            connect_timeout=10
        )

    except psycopg.Error:
        import logging
        logging.exception("Gmail PostgreSQL connection failed")

        raise HTTPException(
            status_code=503,
            detail="Gmail database unavailable"
        ) from None

# Token encryption

def cipher():

    try:

        return Fernet(
            config("GMAIL_TOKEN_ENCRYPTION_KEY").encode()
        )

    except ValueError:

        raise HTTPException(
            status_code=503,
            detail="Invalid encryption configuration"
        ) from None


def encrypt_token(token):

    return cipher().encrypt(
        token.encode()
    ).decode()


def decrypt_token(token):

    try:

        return cipher().decrypt(
            token.encode()
        ).decode()

    except InvalidToken:

        raise HTTPException(
            status_code=503,
            detail="Unable to decrypt Gmail token"
        ) from None


# Secure OAuth state

def hash_state(state):

    return hashlib.sha256(
        state.encode()
    ).hexdigest()


# Prevent caching of private responses

def private_json(data):

    return JSONResponse(

        content=data,

        headers={
            "Cache-Control": "no-store"
        }

    )


# Google API requests

def google_request(method, url, **kwargs):
    import logging

    try:
        response = httpx.request(
            method,
            url,
            timeout=20,
            **kwargs
        )

    except httpx.RequestError:
        logging.exception("Google service connection failed")

        raise HTTPException(
            status_code=503,
            detail="Google service unavailable"
        ) from None

    if response.status_code >= 400:
        logging.error(
            "Google API error: method=%s endpoint=%s status=%s response=%s",
            method,
            url.split("?")[0],
            response.status_code,
            response.text[:1000]
        )

        raise HTTPException(
            status_code=502,
            detail="Google request failed. Reconnect Gmail if needed."
        )

    return response.json()


# Retrieve the current user's Gmail connection

def get_connection(user_id):

    with db() as conn:

        with conn.cursor() as cur:

            cur.execute(

                """
                SELECT encrypted_refresh_token, gmail_email
                FROM omni_private.gmail_connections
                WHERE user_id = %s
                """,

                (str(user_id),)

            )

            return cur.fetchone()


# Generate a fresh Google access token

def refresh_google_token(user_id):

    connection = get_connection(user_id)

    if not connection:

        raise HTTPException(
            status_code=404,
            detail="Gmail is not connected"
        )

    refresh_token = decrypt_token(
        connection[0]
    )

    data = google_request(

        "POST",

        GOOGLE_TOKEN_URL,

        data={

            "client_id": config("GOOGLE_CLIENT_ID"),

            "client_secret": config("GOOGLE_CLIENT_SECRET"),

            "refresh_token": refresh_token,

            "grant_type": "refresh_token"

        }

    )

    if not data.get("access_token"):

        raise HTTPException(
            status_code=502,
            detail="Gmail authorization failed"
        )

    return data["access_token"]


# Register Gmail API endpoints

def register_gmail_routes(
    app,
    get_current_user,
    rate_limit
):

    # 1. Connect Gmail

    @app.post(
        "/api/v1/gmail/connect",
        tags=["Gmail"]
    )
    def connect_gmail(

        user=Depends(get_current_user)

    ):

        rate_limit(user.user_id)

        if get_connection(user.user_id):

            raise HTTPException(
                status_code=409,
                detail="Disconnect existing Gmail first"
            )

        state = secrets.token_urlsafe(32)

        verifier = secrets.token_urlsafe(64)

        challenge = base64.urlsafe_b64encode(

            hashlib.sha256(
                verifier.encode()
            ).digest()

        ).decode().rstrip("=")

        with db() as conn:

            with conn.cursor() as cur:

                cur.execute(

                    """
                    DELETE FROM omni_private.gmail_oauth_states
                    WHERE expires_at < NOW()
                    OR user_id = %s
                    """,

                    (str(user.user_id),)

                )

                cur.execute(

                    """
                    INSERT INTO omni_private.gmail_oauth_states
                    (
                        state_hash,
                        user_id,
                        code_verifier,
                        expires_at
                    )
                    VALUES
                    (%s, %s, %s, NOW() + INTERVAL '10 minutes')
                    """,

                    (
                        hash_state(state),
                        str(user.user_id),
                        verifier
                    )

                )

        params = {

            "client_id": config("GOOGLE_CLIENT_ID"),

            "redirect_uri": config("GOOGLE_REDIRECT_URI"),

            "response_type": "code",

            "scope": GMAIL_SCOPE,

            "access_type": "offline",

            "prompt": "consent select_account",

            "state": state,

            "code_challenge": challenge,

            "code_challenge_method": "S256"

        }

        auth_url = (
            GOOGLE_AUTH_URL + "?" + urlencode(params)
        )

        return private_json({

            "authorization_url": auth_url

        })


    # 2. Google OAuth callback

    @app.get(
        "/api/v1/gmail/callback",
        tags=["Gmail"]
    )
    def gmail_callback(

        state: str = "",

        code: str = "",

        error: str = ""

    ):

        if not state:

            raise HTTPException(
                status_code=400,
                detail="Missing OAuth state"
            )

        with db() as conn:

            with conn.cursor() as cur:

                cur.execute(

                    """
                    DELETE FROM omni_private.gmail_oauth_states
                    WHERE state_hash = %s
                    AND expires_at > NOW()
                    RETURNING user_id, code_verifier
                    """,

                    (hash_state(state),)

                )

                record = cur.fetchone()

        if not record:

            raise HTTPException(
                status_code=400,
                detail="Invalid or expired OAuth session"
            )

        if error or not code:

            raise HTTPException(
                status_code=400,
                detail="Google authorization was not completed"
            )

        user_id, verifier = record

        tokens = google_request(

            "POST",

            GOOGLE_TOKEN_URL,

            data={

                "client_id": config("GOOGLE_CLIENT_ID"),

                "client_secret": config("GOOGLE_CLIENT_SECRET"),

                "redirect_uri": config("GOOGLE_REDIRECT_URI"),

                "code": code,

                "code_verifier": verifier,

                "grant_type": "authorization_code"

            }

        )

        refresh_token = tokens.get("refresh_token")

        access_token = tokens.get("access_token")

        if not refresh_token or not access_token:

            raise HTTPException(
                status_code=400,
                detail="Google did not provide the required tokens"
            )

        profile = google_request(

            "GET",

            GMAIL_API_URL + "/profile",

            headers={

                "Authorization": f"Bearer {access_token}"

            }

        )

        gmail_email = profile.get("emailAddress")

        encrypted_token = encrypt_token(refresh_token)

        with db() as conn:

            with conn.cursor() as cur:

                cur.execute(

                    """
                    INSERT INTO omni_private.gmail_connections
                    (
                        user_id,
                        encrypted_refresh_token,
                        gmail_email
                    )
                    VALUES (%s, %s, %s)

                    ON CONFLICT (user_id)

                    DO UPDATE SET

                        encrypted_refresh_token =
                            EXCLUDED.encrypted_refresh_token,

                        gmail_email =
                            EXCLUDED.gmail_email,

                        updated_at = NOW()
                    """,

                    (
                        str(user_id),
                        encrypted_token,
                        gmail_email
                    )

                )

        return PlainTextResponse(

            "Gmail connected successfully! "
            "You can return to OmniAgent AI.",

            headers={
                "Cache-Control": "no-store",
                "Referrer-Policy": "no-referrer"
            }

        )


    # 3. Check Gmail connection

    @app.get(
        "/api/v1/gmail/status",
        tags=["Gmail"]
    )
    def gmail_status(

        user=Depends(get_current_user)

    ):

        rate_limit(user.user_id)

        connection = get_connection(user.user_id)

        return private_json({

            "connected": connection is not None,

            "gmail_email": (
                connection[1] if connection else None
            )

        })


    # 4. Read recent Gmail messages

    @app.get(
        "/api/v1/gmail/messages",
        tags=["Gmail"]
    )
    def gmail_messages(

        user=Depends(get_current_user)

    ):

        rate_limit(user.user_id)

        access_token = refresh_google_token(
            user.user_id
        )

        headers = {

            "Authorization": f"Bearer {access_token}"

        }

        result = google_request(

            "GET",

            GMAIL_API_URL + "/messages",

            headers=headers,

            params={

                "maxResults": 5,

                "labelIds": "INBOX"

            }

        )

        messages = []

        for item in result.get("messages", []):

            message_id = item["id"]

            data = google_request(

                "GET",

                GMAIL_API_URL + "/messages/" + message_id,

                headers=headers,

                params={

                    "format": "metadata",

                    "metadataHeaders": [
                        "Subject",
                        "From",
                        "Date"
                    ]

                }

            )

            metadata = {

                header["name"].lower(): header["value"]

                for header in data.get(
                    "payload", {}
                ).get("headers", [])

            }

            messages.append({

                "subject": metadata.get(
                    "subject", "No subject"
                ),

                "from": metadata.get(
                    "from", ""
                ),

                "date": metadata.get(
                    "date", ""
                )

            })

        return private_json({

            "total": len(messages),

            "messages": messages

        })


    # 5. Disconnect Gmail

    @app.delete(
        "/api/v1/gmail/disconnect",
        tags=["Gmail"]
    )
    def disconnect_gmail(

        user=Depends(get_current_user)

    ):

        rate_limit(user.user_id)

        with db() as conn:

            with conn.cursor() as cur:

                cur.execute(

                    """
                    DELETE FROM omni_private.gmail_connections
                    WHERE user_id = %s
                    RETURNING encrypted_refresh_token
                    """,

                    (str(user.user_id),)

                )

                connection = cur.fetchone()

                cur.execute(

                    """
                    DELETE FROM omni_private.gmail_oauth_states
                    WHERE user_id = %s
                    """,

                    (str(user.user_id),)

                )

        google_revoked = False

        if connection:

            try:

                refresh_token = decrypt_token(connection[0])

                response = httpx.post(

                    "https://oauth2.googleapis.com/revoke",

                    data={"token": refresh_token},

                    timeout=15

                )

                google_revoked = response.status_code == 200

            except (httpx.HTTPError, HTTPException):

                google_revoked = False

        return private_json({

            "connected": False,

            "message": "Gmail disconnected from OmniAgent AI",

            "google_revoked": google_revoked

        })