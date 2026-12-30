from memory.database import get_connection


def save_message(role, message):

    if role not in ("user", "assistant"):

        raise ValueError("Invalid role.")

    connection = get_connection()

    try:

        connection.execute("""

            INSERT INTO conversations (
                role, message
            )

            VALUES (?, ?)

        """, (role, message[:10000]))

        connection.commit()

    finally:

        connection.close()


def get_history(limit=20):

    limit = max(1, min(int(limit), 100))

    connection = get_connection()

    try:

        rows = connection.execute("""

            SELECT *

            FROM conversations

            ORDER BY id DESC

            LIMIT ?

        """, (limit,)).fetchall()

        return [
            dict(row)
            for row in reversed(rows)
        ]

    finally:

        connection.close()


def search_history(query):

    connection = get_connection()

    try:

        rows = connection.execute("""

            SELECT *

            FROM conversations

            WHERE instr(
                lower(message),
                lower(?)
            ) > 0

            ORDER BY id DESC

            LIMIT 20

        """, (query,)).fetchall()

        return [dict(row) for row in rows]

    finally:

        connection.close()


def log_task(application, action, status):

    connection = get_connection()

    try:

        connection.execute("""

            INSERT INTO task_history (

                application,

                action,

                status
            )

            VALUES (?, ?, ?)

        """, (
            application,
            action,
            status
        ))

        connection.commit()

    finally:

        connection.close()


def get_task_history(limit=20):

    limit = max(1, min(int(limit), 100))

    connection = get_connection()

    try:

        rows = connection.execute("""

            SELECT *

            FROM task_history

            ORDER BY id DESC

            LIMIT ?

        """, (limit,)).fetchall()

        return [dict(row) for row in rows]

    finally:

        connection.close()


def clear_history():

    connection = get_connection()

    try:

        connection.execute(

            "DELETE FROM conversations"
        )

        connection.commit()

    finally:

        connection.close()


def clear_all_memory():

    connection = get_connection()

    try:

        connection.execute(
            "DELETE FROM conversations"
        )

        connection.execute(
            "DELETE FROM preferences"
        )

        connection.execute(
            "DELETE FROM task_history"
        )

        connection.commit()

    finally:

        connection.close()