
"""
load_data.py - Week 10: fill the database. Safe to run again.

Run it: python load_data.py
"""

from pathlib import Path

from app_model.db import connect_database
from app_model.records import count_records, load_csv
from app_model.schema import create_user_table
from app_model.users import migrate_users_file

# Define the path to the DATA folder.
DATA_FOLDER = Path(__file__).parent / "DATA"

# Run the database-loading process only when this file is executed directly.
if __name__ == "__main__":
    conn = connect_database()
    create_user_table(conn)

    csv_file = DATA_FOLDER / "raw.csv"
    
    if csv_file.exists():
        # Display the number of loaded records or warn if the CSV file is missing.
        load_csv(conn, csv_file)
        print(f"Loaded {count_records(conn)} rows into the records table.")
    else:
        print("DATA/raw.csv not found - run fetch_data.py first.")

    # Migrate existing users into the database and close the connection.
    moved = migrate_users_file(conn, DATA_FOLDER / "users.txt")
    print(f"Moved {moved} user(s) from users.txt into the users table.")
    conn.close()
