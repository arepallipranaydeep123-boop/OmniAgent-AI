import psycopg
from getpass import getpass

password = getpass("Enter Supabase DATABASE password: ")

try:
    with psycopg.connect(
        host="aws-1-eu-west-1.pooler.supabase.com",
        port=5432,
        dbname="postgres",
        user="postgres.vtknyaxtovwhqrrttjui",
        password=password,
        sslmode="verify-full",
        sslrootcert="C:/OmniAgent-AI/credentials/prod-supabase.cer",
        connect_timeout=15
    ) as conn:

        print("Database connected successfully!")

        result = conn.execute(
            "SELECT current_database()"
        ).fetchone()

        print("Database:", result[0])

except Exception as error:

    print("Connection failed")
    print("Error:", str(error))