"""Database connection for the Notes API."""

import os

import psycopg
from psycopg.rows import dict_row


def get_connection():
    """Open a connection to the database.

    Use it with `with`: changes are saved at the end of the block, or undone
    if there was an error, and the connection is closed either way.
    """
    url = os.environ.get("DATABASE_URL", "postgresql:///notes_app")
    # dict_row gives each row as a dictionary, like the notes in week 1.
    return psycopg.connect(url, row_factory=dict_row)
