import sqlite3

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "omniagent_memory.db"


def get_connection():

    DB_PATH.parent.mkdir(

        parents=True,

        exist_ok=True
    )

    connection = sqlite3.connect(

        str(DB_PATH),

        timeout=10
    )

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():

    connection = get_connection()

    try:

        connection.executescript("""

        CREATE TABLE IF NOT EXISTS conversations (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            role TEXT NOT NULL,

            message TEXT NOT NULL,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP

        );


        CREATE TABLE IF NOT EXISTS preferences (

            key TEXT PRIMARY KEY,

            value TEXT NOT NULL,

            updated_at TEXT DEFAULT CURRENT_TIMESTAMP

        );


        CREATE TABLE IF NOT EXISTS task_history (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            application TEXT NOT NULL,

            action TEXT NOT NULL,

            status TEXT NOT NULL,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP

        );

        """)

        connection.commit()

    finally:

        connection.close()


if __name__ == "__main__":

    initialize_database()

    print("Memory database created successfully.")

    print(DB_PATH)