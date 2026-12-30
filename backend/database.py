import httpx

from fastapi import HTTPException

from backend.config import (
    SUPABASE_URL,
    SUPABASE_PUBLISHABLE_KEY
)


def database_request(

    token: str,

    table: str,

    method: str = "GET",

    params: dict | None = None,

    data: dict | None = None,

    prefer: str | None = None

):

    allowed_tables = {
        "omni_history",
        "omni_preferences"
    }

    if table not in allowed_tables:

        raise ValueError("Unsupported database table")

    headers = {

        "apikey": SUPABASE_PUBLISHABLE_KEY,

        "Authorization": f"Bearer {token}",

        "Content-Type": "application/json"

    }

    if prefer:

        headers["Prefer"] = prefer

    request_options = {

        "headers": headers,

        "params": params,

        "timeout": 15.0

    }

    if data is not None:

        request_options["json"] = data

    try:

        response = httpx.request(

            method,

            f"{SUPABASE_URL}/rest/v1/{table}",

            **request_options

        )

    except httpx.RequestError:

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        ) from None

    if response.status_code in (401, 403):

        raise HTTPException(
            status_code=response.status_code,
            detail="Database authorization failed"
        )

    if response.status_code >= 400:

        raise HTTPException(
            status_code=503,
            detail="Database operation failed"
        )

    if response.content:

        return response.json()

    return []