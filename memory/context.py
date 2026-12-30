from memory.preferences import (
    get_all_preferences
)

from memory.history import get_history


def build_context():

    preferences = get_all_preferences()

    history = get_history(limit=10)

    return {

        "preferences": {

            item["key"]: item["value"]

            for item in preferences
        },

        "recent_conversations": [

            {

                "role": item["role"],

                "message": item["message"][:1000]

            }

            for item in history
        ]
    }