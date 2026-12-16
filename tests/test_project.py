
"""
tests/test_project.py - Week 12 (optional): automatic checks that need no internet and no API key.

Run them from the CST1510_CW2 folder: python -m pytest
"""

import pandas as pd

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.records import add_record, count_records, delete_record, get_all_records, search_records, update_record
from app_model.schema import create_user_table
from app_model.users import get_user, login_user, register_user


def make_db(tmp_path):
    """Create a fresh temporary database and initialise the users table."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    """Create a temporary database containing sample records for testing."""
    conn = make_db(tmp_path)
    pd.DataFrame({"name": ["a", "b"], "score": [1.0, 2.0]}).to_sql("records", conn, index=False)
    return conn


def test_register_then_login(tmp_path):
    """Test that a user can successfully register and log in."""
    conn = make_db(tmp_path)

    assert register_user(
        conn, "anna", "StrongPass1!",
        "Anna", "Smith", "anna@example.com",
        "recovery@example.com", "Favourite colour?",
        "blue", True)[0] is True

    assert login_user(conn, "anna", "StrongPass1!")[0] is True


def test_wrong_password_is_refused(tmp_path):
    """Test that login is refused when an incorrect password is entered."""
    conn = make_db(tmp_path)

    register_user(
        conn, "anna", "StrongPass1!",
        "Anna", "Smith", "anna@example.com",
        "recovery@example.com", "Favourite colour?",
        "blue", True)

    assert login_user(conn, "anna", "WrongPass1!")[0] is False


def test_duplicate_username_is_refused(tmp_path):
    """Test that the system prevents registration with an existing username."""
    conn = make_db(tmp_path)

    register_user(
        conn, "anna", "StrongPass1!",
        "Anna", "Smith", "anna@example.com",
        "recovery@example.com", "Favourite colour?",
        "blue", True)

    assert register_user(
        conn, "ANNA", "StrongPass1!",
        "Anna", "Smith", "anna2@example.com",
        "recovery2@example.com", "Favourite colour?",
        "green", True)[0] is False


def test_password_is_not_stored_as_plain_text(tmp_path):
    """Test that passwords are stored as hashes rather than plain text."""
    conn = make_db(tmp_path)

    register_user(
        conn, "anna", "StrongPass1!",
        "Anna", "Smith", "anna@example.com",
        "recovery@example.com", "Favourite colour?",
        "blue", True)

    assert "StrongPass1!" not in get_user(conn, "anna")[2]


def test_unknown_username_is_refused(tmp_path):
    """Test that login is refused when the username does not exist."""
    conn = make_db(tmp_path)

    result = login_user(conn, "unknown", "SomePassword1!")

    assert result[0] is False


def test_add_update_delete(tmp_path):
    """Test that records can be added, updated and deleted successfully."""
    conn = make_records(tmp_path)

    add_record(conn, {"name": "c", "score": 3.0})
    assert count_records(conn) == 3

    update_record(conn, 1, "score", 9.0)
    assert get_all_records(conn).iloc[0]["score"] == 9.0

    delete_record(conn, 1)
    assert count_records(conn) == 2


def test_search_finds_a_known_row(tmp_path):
    """Test that searching returns the expected matching record."""
    conn = make_records(tmp_path)
    assert len(search_records(conn, "name", "a")) == 1


def test_unknown_column_is_blocked(tmp_path):
    """Test that searching with an invalid column name raises a ValueError."""
    conn = make_records(tmp_path)

    try:
        search_records(conn, "score; DROP TABLE records", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass


class FakeClient:
    """Simulate an AI client and store the messages sent to it."""

    def __init__(self):
        """Initialise the fake client and its chat completion attributes."""
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        """Simulate an AI response and save the messages received."""
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


def test_summary_mentions_rows_and_columns():
    """Test that the AI data summary includes the row count and column names."""
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "x" in text


def test_summary_counts_the_categories():
    """Test that the AI data summary correctly counts category occurrences."""
    text = build_data_summary(pd.DataFrame({"kind": ["cat", "cat", "dog"]}))
    assert "cat: 2" in text and "dog: 1" in text


def test_ask_ai_sends_the_question_and_returns_the_answer():
    """Test that the AI receives the question and returns its response."""
    client = FakeClient()
    answer = ask_ai("How many rows?", pd.DataFrame({"x": [1, 2]}), client=client)
    assert answer == "fake answer"
    assert client.sent[-1] == {"role": "user", "content": "How many rows?"}


def test_ask_ai_without_a_key_does_not_crash():
    """Test that the AI function handles a missing API key without crashing."""
    assert "No API key" in ask_ai("hi", pd.DataFrame({"x": [1]}))
