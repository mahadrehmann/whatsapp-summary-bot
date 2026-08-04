import os
import sqlite3

import pytest

os.environ.setdefault("WHATSAPP_TOKEN", "test-token")
os.environ.setdefault("WHATSAPP_PHONE_NUMBER_ID", "123456")
os.environ.setdefault("WHATSAPP_VERIFY_TOKEN", "test-verify-token")
os.environ.setdefault("GEMINI_API_KEY", "test-gemini-key")

import app.db as db_module
from app.config import settings


@pytest.fixture(autouse=True)
def isolated_db(tmp_path):
    db_path = str(tmp_path / "test.db")
    settings.DATABASE_PATH = db_path
    yield db_path
    settings.DATABASE_PATH = "data/messages.db"


def test_init_db_creates_table():
    db_module.init_db()
    conn = sqlite3.connect(settings.DATABASE_PATH)
    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='messages'")
    assert cursor.fetchone() is not None
    conn.close()


def test_init_db_creates_senders_table():
    db_module.init_db()
    conn = sqlite3.connect(settings.DATABASE_PATH)
    cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='senders'")
    assert cursor.fetchone() is not None
    conn.close()


def test_save_and_get_messages_round_trip():
    db_module.init_db()
    db_module.save_message("15551234567", "Hello there", 1700000000)
    db_module.save_message("15551234567", "Any updates?", 1700000060)

    rows = db_module.get_messages_for_sender("15551234567")
    assert len(rows) == 2
    assert rows[0]["text"] == "Hello there"
    assert rows[0]["sender"] == "15551234567"
    assert rows[0]["received_at"] == 1700000000
    assert rows[1]["text"] == "Any updates?"


def test_get_messages_respects_since_filter():
    db_module.init_db()
    db_module.save_message("15551234567", "Old message", 1700000000)
    db_module.save_message("15551234567", "New message", 1700000100)

    rows = db_module.get_messages_for_sender("15551234567", since=1700000050)
    assert len(rows) == 1
    assert rows[0]["text"] == "New message"


def test_get_messages_unknown_sender_returns_empty():
    db_module.init_db()
    rows = db_module.get_messages_for_sender("99999999999")
    assert rows == []


def test_get_last_summarized_at_unknown_sender_returns_none():
    db_module.init_db()
    result = db_module.get_last_summarized_at("99999999999")
    assert result is None


def test_mark_summarized_upserts_correctly():
    db_module.init_db()

    db_module.mark_summarized("15551234567", 1700000500)
    assert db_module.get_last_summarized_at("15551234567") == 1700000500

    db_module.mark_summarized("15551234567", 1700001000)
    assert db_module.get_last_summarized_at("15551234567") == 1700001000
