import httpx

from fastapi import APIRouter, HTTPException

from pydantic import BaseModel, Field, ConfigDict

from backend.config import (
    SUPABASE_URL,
    SUPABASE_PUBLISHABLE_KEY
)


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


class LoginRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    email: str = Field(
        min_length=3,
        max_length=254
    )

    password: str = Field(
        min_length=1,
        max_length=128
    )


class RefreshRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    refresh_token: str = Field(
        min_length=1,
        max_length=4096
    )


def request_tokens(grant_type: str, payload: dict):

    if not SUPABASE_URL or not SUPABASE_PUBLISHABLE_KEY:

        raise HTTPException(
            status_code=503,
            detail="Supabase is not configured"
        )

    try:

        response = httpx.post(

            f"{SUPABASE_URL}/auth/v1/token",

            params={
                "grant_type": grant_type
            },

            headers={
                "apikey": SUPABASE_PUBLISHABLE_KEY
            },

            json=payload,

            timeout=15.0

        )

    except httpx.RequestError:

        raise HTTPException(
            status_code=503,
            detail="Login service unavailable"
        ) from None

    if response.status_code != 200:

        if response.status_code == 429:

            raise HTTPException(
                status_code=429,
                detail="Too many login attempts"
            )

        if response.status_code in (400, 401, 403):

            raise HTTPException(
                status_code=401,
                detail="Invalid credentials or expired session"
            )

        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable"
        )

    data = response.json()

    return {
        "access_token": data["access_token"],
        "refresh_token": data["refresh_token"],
        "expires_in": data.get("expires_in"),
        "token_type": "bearer",
        "user_id": data["user"]["id"]
    }


@router.post("/login")
def login(request: LoginRequest):

    return request_tokens(

        grant_type="password",

        payload={
            "email": request.email,
            "password": request.password
        }

    )


@router.post("/refresh")
def refresh(request: RefreshRequest):

    return request_tokens(

        grant_type="refresh_token",

        payload={
            "refresh_token": request.refresh_token
        }

    )