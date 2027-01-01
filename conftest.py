"""Make every test use the test database, never your real notes."""

import os

os.environ["DATABASE_URL"] = "postgresql:///notes_app_test"
