import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.gmail_oauth import db


class GmailDatabaseConfigTests(unittest.TestCase):
    def test_gmail_database_uses_database_url_fallback(self):
        database_url = "postgresql://db.example.invalid/postgres"
        with tempfile.TemporaryDirectory() as temp_dir:
            environment = {
                "DATABASE_URL": database_url,
                "GMAIL_DB_CA_FILE": str(Path(temp_dir) / "ca.crt"),
            }
            connection = object()

            with patch.dict(os.environ, environment, clear=True):
                with patch(
                    "backend.gmail_oauth.psycopg.connect",
                    return_value=connection,
                ) as connect:
                    self.assertIs(db(), connection)

            self.assertEqual(connect.call_args.args[0], database_url)

    def test_gmail_database_url_takes_precedence(self):
        gmail_database_url = "postgresql://gmail.example.invalid/postgres"
        with tempfile.TemporaryDirectory() as temp_dir:
            environment = {
                "GMAIL_DATABASE_URL": gmail_database_url,
                "DATABASE_URL": "postgresql://db.example.invalid/postgres",
                "GMAIL_DB_CA_FILE": str(Path(temp_dir) / "ca.crt"),
            }

            with patch.dict(os.environ, environment, clear=True):
                with patch("backend.gmail_oauth.psycopg.connect") as connect:
                    db()

            self.assertEqual(connect.call_args.args[0], gmail_database_url)
