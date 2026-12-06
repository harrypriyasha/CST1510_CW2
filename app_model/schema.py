"""
schema.py - Week 10: create the tables.
"""


def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT NOT NULL,
            recovery_email TEXT NOT NULL,
            security_question TEXT NOT NULL,
            security_answer_hash TEXT NOT NULL,
            terms_accepted INTEGER NOT NULL DEFAULT 0
        )
    """)
    conn.commit()


    # Check which columns already exist
    cur.execute("PRAGMA table_info(users)")
    existing_columns = [row[1] for row in cur.fetchall()]

    # Add missing columns
    new_columns = {
        "first_name": "TEXT NOT NULL DEFAULT ''",
        "last_name": "TEXT NOT NULL DEFAULT ''",
        "email": "TEXT NOT NULL DEFAULT ''",
        "recovery_email": "TEXT NOT NULL DEFAULT ''",
        "security_question": "TEXT NOT NULL DEFAULT ''",
        "security_answer_hash": "TEXT NOT NULL DEFAULT ''",
        "terms_accepted": "INTEGER NOT NULL DEFAULT 0"
    }

    for column, definition in new_columns.items():
        if column not in existing_columns:
            cur.execute(
                f"ALTER TABLE users ADD COLUMN {column} {definition}"
            )

    conn.commit()
