import time
import httpx

from uuid import UUID
from dataclasses import dataclass, field

from collections import defaultdict, deque

from threading import Lock

from fastapi import Depends, HTTPException
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials
)

from backend.config import (
    SUPABASE_URL,
    SUPABASE_PUBLISHABLE_KEY,
    MAX_REQUESTS_PER_MINUTE
)


security = HTTPBearer(auto_error=False)

request_history = defaultdict(deque)

lock = Lock()


@dataclass(frozen=True)
class UserSession:

    user_id: str

    email: str

    access_token: str = field(repr=False)


def get_current_user(

    credentials: HTTPAuthorizationCredentials = Depends(
        security
    )

) -> UserSession:

    if credentials is None:

        raise HTTPException(
            status_code=401,
            detail="Login required"
        )

    if not SUPABASE_URL or not SUPABASE_PUBLISHABLE_KEY:

        raise HTTPException(
            status_code=503,
            detail="Authentication service not configured"
        )

    token = credentials.credentials

    try:

        response = httpx.get(

            f"{SUPABASE_URL}/auth/v1/user",

            headers={
                "apikey": SUPABASE_PUBLISHABLE_KEY,
                "Authorization": f"Bearer {token}"
            },

            timeout=10.0

        )

    except httpx.RequestError:

        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable"
        ) from None

    if response.status_code != 200:

        status = (
            401 if response.status_code in (400, 401, 403)
            else 503
        )

        raise HTTPException(
            status_code=status,
            detail="Unable to authenticate user"
        )

    user = response.json()

    try:

        user_id = str(UUID(user["id"]))

        if user.get("role") != "authenticated":

            raise ValueError("Unsupported user role")

    except (KeyError, ValueError, TypeError):

        raise HTTPException(
            status_code=401,
            detail="Invalid user account"
        ) from None

    return UserSession(

        user_id=user_id,

        email=user.get("email") or "",

        access_token=token

    )


def rate_limit(user_id: str):

    now = time.monotonic()

    with lock:

        history = request_history[user_id]

        while history and now - history[0] >= 60:

            history.popleft()

        if len(history) >= MAX_REQUESTS_PER_MINUTE:

            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please wait."
            )

        history.append(now)