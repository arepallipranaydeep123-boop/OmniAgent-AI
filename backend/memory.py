from datetime import datetime, timezone

from typing import Literal

from pydantic import BaseModel, Field, ConfigDict

from backend.auth import UserSession

from backend.database import database_request


class Preferences(BaseModel):

    model_config = ConfigDict(extra="forbid")

    language: Literal[
        "auto",
        "en",
        "te",
        "hi"
    ] = "auto"

    food_budget: int | None = Field(
        default=None,
        ge=0,
        le=100000
    )


def save_conversation(

    user: UserSession,

    command: str,

    response: str,

    application: str

):

    return database_request(

        token=user.access_token,

        table="omni_history",

        method="POST",

        data={

            "user_id": user.user_id,

            "command": command[:1000],

            "response": response[:4000],

            "application": application

        }

    )


def get_history(

    user: UserSession,

    limit: int = 20

):

    return database_request(

        token=user.access_token,

        table="omni_history",

        params={

            "user_id": f"eq.{user.user_id}",

            "select": (
                "id,command,response,"
                "application,created_at"
            ),

            "order": "created_at.desc",

            "limit": str(limit)

        }

    )


def clear_history(user: UserSession):

    return database_request(

        token=user.access_token,

        table="omni_history",

        method="DELETE",

        params={
            "user_id": f"eq.{user.user_id}"
        }

    )


def get_preferences(user: UserSession):

    rows = database_request(

        token=user.access_token,

        table="omni_preferences",

        params={
            "user_id": f"eq.{user.user_id}",
            "select": "language,food_budget"
        }

    )

    if not rows:

        return Preferences()

    return Preferences.model_validate(
        rows[0]
    )


def save_preferences(

    user: UserSession,

    preferences: Preferences

):

    database_request(

        token=user.access_token,

        table="omni_preferences",

        method="POST",

        params={
            "on_conflict": "user_id"
        },

        prefer="resolution=merge-duplicates",

        data={

            "user_id": user.user_id,

            **preferences.model_dump(),

            "updated_at": datetime.now(
                timezone.utc
            ).isoformat()

        }

    )

    return get_preferences(user)


def clear_preferences(user: UserSession):

    return database_request(

        token=user.access_token,

        table="omni_preferences",

        method="DELETE",

        params={
            "user_id": f"eq.{user.user_id}"
        }

    )