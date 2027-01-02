import os
import psycopg

from dotenv import load_dotenv

load_dotenv(
    "C:/OmniAgent-AI/.env",
    override=True
)

try:

    with psycopg.connect(

        os.environ["GMAIL_DATABASE_URL"],

        sslmode="verify-full",

        sslrootcert=os.environ["GMAIL_DB_CA_FILE"],

        connect_timeout=10

    ) as conn:

        result = conn.execute(
            "SELECT current_database()"
        ).fetchone()

        print("Database connected successfully!")

        print("Database:", result[0])

except Exception as error:
    print("Connection failed")
    print("Error type:", type(error).__name__)
    print("Error details:", str(error))