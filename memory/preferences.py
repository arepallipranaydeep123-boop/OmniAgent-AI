from memory.database import get_connection


ALLOWED_KEYS = {

    "name",

    "language",

    "food_budget",

    "shopping_budget",

    "preferred_food",

    "preferred_platform",

    "preferred_city"
}


def save_preference(
    key,
    value,
    approved=False
):

    if not approved:

        return {
            "status": "approval_required"
        }

    key = key.lower().strip()

    value = str(value).strip()

    if key not in ALLOWED_KEYS:

        raise ValueError(
            "Unsupported preference."
        )

    if not value or len(value) > 300:

        raise ValueError(
            "Invalid preference value."
        )

    connection = get_connection()

    try:

        connection.execute("""

            INSERT INTO preferences (
                key, value
            )

            VALUES (?, ?)

            ON CONFLICT(key)

            DO UPDATE SET

                value = excluded.value,

                updated_at = CURRENT_TIMESTAMP

        """, (key, value))

        connection.commit()

        return {
            "status": "saved",
            "key": key,
            "value": value
        }

    finally:

        connection.close()


def get_preference(key):

    connection = get_connection()

    try:

        row = connection.execute(

            "SELECT value FROM preferences "
            "WHERE key = ?",

            (key,)
        ).fetchone()

        return row["value"] if row else None

    finally:

        connection.close()


def get_all_preferences():

    connection = get_connection()

    try:

        rows = connection.execute(

            "SELECT * FROM preferences "
            "ORDER BY key"

        ).fetchall()

        return [dict(row) for row in rows]

    finally:

        connection.close()


def delete_preference(key):

    connection = get_connection()

    try:

        cursor = connection.execute(

            "DELETE FROM preferences "
            "WHERE key = ?",

            (key,)
        )

        connection.commit()

        return cursor.rowcount > 0

    finally:

        connection.close()