"""
db.py - Week 10: how the rest of the project connects to the database.
"""

import sqlite3
from pathlib import Path

# Define the path to the SQLite database file
DB_PATH = Path(__file__).parent.parent / "DATA" / "app.db"


def connect_database(path=DB_PATH):
    """Open the database file and return the connection."""
    # Create the database directory if it does not already exist
    path.parent.mkdir(exist_ok=True)
    # Open the SQLite database and return the connection
    return sqlite3.connect(path)