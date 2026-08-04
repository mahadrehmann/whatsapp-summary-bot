import sqlite3
import time
from pathlib import Path

from app.config import settings


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(settings.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    Path(settings.DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                sender      TEXT    NOT NULL,
                text        TEXT    NOT NULL,
                received_at INTEGER NOT NULL,
                created_at  INTEGER NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS senders (
                sender              TEXT    PRIMARY KEY,
                last_summarized_at  INTEGER
            )
            """
        )


def save_message(sender: str, text: str, received_at: int) -> None:
    with _connect() as conn:
        conn.execute(
            "INSERT INTO messages (sender, text, received_at, created_at) VALUES (?, ?, ?, ?)",
            (sender, text, received_at, int(time.time())),
        )


def get_messages_for_sender(sender: str, since: int | None = None) -> list[dict]:
    with _connect() as conn:
        if since is None:
            rows = conn.execute(
                "SELECT * FROM messages WHERE sender = ? ORDER BY received_at ASC",
                (sender,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM messages WHERE sender = ? AND received_at >= ? ORDER BY received_at ASC",
                (sender, since),
            ).fetchall()
    return [dict(row) for row in rows]


def get_last_summarized_at(sender: str) -> int | None:
    with _connect() as conn:
        row = conn.execute(
            "SELECT last_summarized_at FROM senders WHERE sender = ?",
            (sender,),
        ).fetchone()
    if row is None:
        return None
    return row["last_summarized_at"]


def mark_summarized(sender: str, at: int) -> None:
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO senders (sender, last_summarized_at)
            VALUES (?, ?)
            ON CONFLICT(sender) DO UPDATE SET last_summarized_at = excluded.last_summarized_at
            """,
            (sender, at),
        )
