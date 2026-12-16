"""
users.py - Week 10: everything about users, now stored in the database.

generate_hash and is_valid_hash are the Week 9 functions, unchanged.
register_user and login_user keep the same shape: they return (True or False, message).
"""

import sqlite3
import bcrypt

# ---- passwords (Week 9) -----------------------------------------------------

def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    byte_password = password.encode("utf-8")
    # Generate a random salt and hash the password
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")

def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


# ---- SQL: create, read, update, delete -------------------------------------
def add_user(conn, username, password_hash, first_name="", last_name="",
             email="", recovery_email="", security_question="",
             security_answer_hash="", terms_accepted=0, role="user"):
    """INSERT one user into the database."""

    cur = conn.cursor()

    # Insert the user's details using placeholders to prevent SQL injection
    cur.execute(
        """INSERT INTO users
        (username, password_hash, role, first_name, last_name, email,
         recovery_email, security_question, security_answer_hash,
         terms_accepted)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (username, password_hash, role, first_name, last_name, email,
         recovery_email, security_question, security_answer_hash,
         terms_accepted))

    conn.commit()

def get_user(conn, username):
    """SELECT one user: (id, username, password_hash, role), or None."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    return cur.fetchone()


def get_all_users(conn):
    """SELECT every user."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()


def update_role(conn, username, new_role):
    """UPDATE one user's role."""
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()


def delete_user(conn, username):
    """DELETE one user."""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()
    

# ---- register and log in (Week 9, now using the database) --------------------

def register_user(conn, username, password, first_name, last_name,
                  email, recovery_email, security_question,
                  security_answer, terms_accepted):
    """Register a new user. Returns (True or False, a message)."""

    # Clean up the input
    username = username.strip()
    first_name = first_name.strip()
    last_name = last_name.strip()
    email = email.strip().lower()
    recovery_email = recovery_email.strip().lower()
    security_question = security_question.strip()
    security_answer = security_answer.strip()

    # Check that all required fields are completed
    if not all([username, first_name, last_name, email,
                recovery_email, security_question, security_answer]):
        return False, "Please complete all fields."

    # Check password length
    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    # Check for an uppercase letter
    if not any(char.isupper() for char in password):
        return False, "Password must contain an uppercase letter."

    # Check for a lowercase letter
    if not any(char.islower() for char in password):
        return False, "Password must contain a lowercase letter."

    # Check for a number
    if not any(char.isdigit() for char in password):
        return False, "Password must contain a number."

    # Check for a symbol
    if not any(not char.isalnum() for char in password):
        return False, "Password must contain a symbol."

    # Email validation
    if "@" not in email or "." not in email:
        return False, "Please enter a valid email address."

    if "@" not in recovery_email or "." not in recovery_email:
        return False, "Please enter a valid recovery email."

    # Check that the Terms and Conditions have been accepted
    if not terms_accepted:
        return False, "You must accept the Terms and Conditions."

    # Hash the password and security answer
    password_hash = generate_hash(password)
    answer_hash = generate_hash(security_answer.casefold())

    # Save the new user in the database
    try:
        add_user(
            conn, username, password_hash,
            first_name, last_name, email,
            recovery_email, security_question,
            answer_hash, 1)
    # Handle database errors such as duplicate usernames
    except sqlite3.IntegrityError:
        return False, "That username is already taken."

    return True, "Registration successful! You may now log in. "


def login_user(conn, username, password):
    """Check a username and password. Returns (True or False, a message)."""
    user = get_user(conn, username.strip())

    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"

    return False, "Wrong username or password."


def migrate_users_file(conn, path):
    """Copy the users from the Week 9 users.txt into the database. Returns how many were added."""
    if not path.exists():
        return 0

    added = 0

    # Read the existing user records one line at a time
    with open(path, "r") as file:
        for line in file:
            name, password_hash = line.strip().split(",", 1)

            # Only migrate users who do not already exist
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1

    return added

def update_password(conn, username, new_password):
    """Update a user's password."""

    password_hash = generate_hash(new_password)

    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET password_hash = ? WHERE username = ?",
        (password_hash, username))

    conn.commit()
