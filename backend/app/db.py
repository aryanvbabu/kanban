from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Iterator

from .schemas import BoardData, Card, Column

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "kanban.db"


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def init_db() -> None:
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
              id TEXT PRIMARY KEY,
              username TEXT NOT NULL UNIQUE,
              created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS boards (
              id TEXT PRIMARY KEY,
              user_id TEXT NOT NULL,
              title TEXT NOT NULL,
              created_at TEXT NOT NULL,
              FOREIGN KEY(user_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS columns (
              id TEXT PRIMARY KEY,
              board_id TEXT NOT NULL,
              title TEXT NOT NULL,
              position INTEGER NOT NULL,
              FOREIGN KEY(board_id) REFERENCES boards(id)
            );
            CREATE TABLE IF NOT EXISTS cards (
              id TEXT PRIMARY KEY,
              column_id TEXT NOT NULL,
              title TEXT NOT NULL,
              details TEXT NOT NULL,
              position INTEGER NOT NULL,
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL,
              FOREIGN KEY(column_id) REFERENCES columns(id)
            );
            CREATE TABLE IF NOT EXISTS activity (
              id TEXT PRIMARY KEY,
              board_id TEXT NOT NULL,
              event_type TEXT NOT NULL,
              payload TEXT NOT NULL,
              created_at TEXT NOT NULL,
              FOREIGN KEY(board_id) REFERENCES boards(id)
            );
            """
        )

        cursor.execute("SELECT COUNT(*) FROM boards")
        has_board = cursor.fetchone()[0] > 0
        if not has_board:
            seed_data(connection)


def seed_data(connection: sqlite3.Connection) -> None:
    now = datetime.now(UTC).isoformat()
    connection.execute(
        "INSERT INTO users (id, username, created_at) VALUES (?, ?, ?)",
        ("user-1", "user", now),
    )
    connection.execute(
        "INSERT INTO boards (id, user_id, title, created_at) VALUES (?, ?, ?, ?)",
        ("board-1", "user-1", "Kanban Studio", now),
    )

    columns = [
        ("col-backlog", "board-1", "Backlog", 0),
        ("col-discovery", "board-1", "Discovery", 1),
        ("col-progress", "board-1", "In Progress", 2),
        ("col-review", "board-1", "Review", 3),
        ("col-done", "board-1", "Done", 4),
    ]
    connection.executemany(
        "INSERT INTO columns (id, board_id, title, position) VALUES (?, ?, ?, ?)",
        columns,
    )

    cards = [
        (
            "card-1",
            "col-backlog",
            "Align roadmap themes",
            "Draft quarterly themes with impact statements and metrics.",
            0,
        ),
        (
            "card-2",
            "col-backlog",
            "Gather customer signals",
            "Review support tags, sales notes, and churn feedback.",
            1,
        ),
        (
            "card-3",
            "col-discovery",
            "Prototype analytics view",
            "Sketch initial dashboard layout and key drill-downs.",
            0,
        ),
        (
            "card-4",
            "col-progress",
            "Refine status language",
            "Standardize column labels and tone across the board.",
            0,
        ),
        (
            "card-5",
            "col-progress",
            "Design card layout",
            "Add hierarchy and spacing for scanning dense lists.",
            1,
        ),
        (
            "card-6",
            "col-review",
            "QA micro-interactions",
            "Verify hover, focus, and loading states.",
            0,
        ),
        (
            "card-7",
            "col-done",
            "Ship marketing page",
            "Final copy approved and asset pack delivered.",
            0,
        ),
        (
            "card-8",
            "col-done",
            "Close onboarding sprint",
            "Document release notes and share internally.",
            1,
        ),
    ]
    connection.executemany(
        """
        INSERT INTO cards (id, column_id, title, details, position, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (card_id, column_id, title, details, position, now, now)
            for card_id, column_id, title, details, position in cards
        ],
    )


def _get_board_id(connection: sqlite3.Connection, user_id: str) -> str:
    row = connection.execute(
        "SELECT id FROM boards WHERE user_id = ?",
        (user_id,),
    ).fetchone()
    if row is None:
        raise ValueError("Board not found for user.")
    return row["id"]


def get_board_data(user_id: str) -> BoardData:
    with get_connection() as connection:
        board_id = _get_board_id(connection, user_id)
        columns_rows = connection.execute(
            "SELECT id, title FROM columns WHERE board_id = ? ORDER BY position",
            (board_id,),
        ).fetchall()
        cards_rows = connection.execute(
            """
            SELECT id, column_id, title, details
            FROM cards
            WHERE column_id IN (SELECT id FROM columns WHERE board_id = ?)
            ORDER BY position
            """,
            (board_id,),
        ).fetchall()

    columns: list[Column] = []
    cards: dict[str, Card] = {}
    card_ids_by_column: dict[str, list[str]] = {
        row["id"]: [] for row in columns_rows
    }

    for row in cards_rows:
        card = Card(id=row["id"], title=row["title"], details=row["details"])
        cards[row["id"]] = card
        card_ids_by_column[row["column_id"]].append(row["id"])

    for row in columns_rows:
        columns.append(
            Column(
                id=row["id"], title=row["title"], cardIds=card_ids_by_column[row["id"]]
            )
        )

    return BoardData(columns=columns, cards=cards)


def replace_board_data(user_id: str, board: BoardData) -> None:
    with get_connection() as connection:
        board_id = _get_board_id(connection, user_id)
        connection.execute(
            "DELETE FROM cards WHERE column_id IN (SELECT id FROM columns WHERE board_id = ?)",
            (board_id,),
        )
        connection.execute("DELETE FROM columns WHERE board_id = ?", (board_id,))

        for position, column in enumerate(board.columns):
            connection.execute(
                "INSERT INTO columns (id, board_id, title, position) VALUES (?, ?, ?, ?)",
                (column.id, board_id, column.title, position),
            )
            for card_position, card_id in enumerate(column.cardIds):
                card = board.cards[card_id]
                now = datetime.now(UTC).isoformat()
                connection.execute(
                    """
                    INSERT INTO cards (id, column_id, title, details, position, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        card.id,
                        column.id,
                        card.title,
                        card.details,
                        card_position,
                        now,
                        now,
                    ),
                )
