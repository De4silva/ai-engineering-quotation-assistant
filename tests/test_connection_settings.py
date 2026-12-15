import os
import unittest
from unittest.mock import patch
from psycopg.conninfo import conninfo_to_dict
from app.database import PostgresRepository


class ConnectionSettingsTests(unittest.TestCase):
    def test_existing_dsn_takes_precedence(self):
        with patch.dict(os.environ, {"DATABASE_URL": "postgresql://host/demo"}, clear=True):
            self.assertEqual(PostgresRepository.from_environment().dsn, "postgresql://host/demo")

    def test_raw_password_never_concatenated_into_dsn(self):
        env = {"PGHOST": "test.example.invalid", "PGUSER": "demo", "PGDATABASE": "postgres",
               "PGPASSWORD": "synthetic:@ /?special", "PGPORT": "5432"}
        with patch.dict(os.environ, env, clear=True):
            dsn = PostgresRepository.from_environment().dsn
            self.assertNotIn(env["PGPASSWORD"], dsn)
            params = conninfo_to_dict(dsn)
            self.assertNotIn("password", params)
            self.assertEqual(params["sslmode"], "require")
            self.assertEqual(params["host"], env["PGHOST"])

    def test_missing_connection_settings_fail_closed(self):
        with patch.dict(os.environ, {"PGHOST": "host"}, clear=True):
            with self.assertRaises(RuntimeError):
                PostgresRepository.from_environment()
