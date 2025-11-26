import sqlite3
from typing import Optional, List

DB_PATH = "example.db"


class MatchQueue:
    def __init__(self, queue_id: Optional[int] = None, user_id: Optional[int] = None):
        self.id = queue_id
        self.user_id = user_id

        if self.id is not None:
            self.load()

    @staticmethod
    def _conn():
        return sqlite3.connect(DB_PATH)

    # ------------------------------------------------
    # Create new queue entry
    # ------------------------------------------------
    @classmethod
    def enqueue(cls, user_id: int):
        conn = cls._conn()
        c = conn.cursor()

        c.execute("INSERT INTO matchqueue (user_id) VALUES (?)", (user_id,))
        queue_id = c.lastrowid

        conn.commit()
        conn.close()

        return cls(queue_id=queue_id)

    # ------------------------------------------------
    # Load from DB
    # ------------------------------------------------
    def load(self):
        if self.id is None:
            raise ValueError("No ID specified to load")

        conn = self._conn()
        c = conn.cursor()

        c.execute(
            "SELECT id, user_id FROM matchqueue WHERE id = ?",
            (self.id,)
        )
        row = c.fetchone()
        conn.close()

        if not row:
            raise ValueError(f"MatchQueue row with id={self.id} does not exist")

        self.id, self.user_id = row

    # ------------------------------------------------
    # Get all queue entries
    # ------------------------------------------------
    @classmethod
    def all(cls) -> List["MatchQueue"]:
        conn = cls._conn()
        c = conn.cursor()

        c.execute("SELECT id, user_id FROM matchqueue")
        rows = c.fetchall()
        conn.close()

        return [cls(queue_id=row[0], user_id=row[1]) for row in rows]

    # ------------------------------------------------
    # Delete this queue entry
    # ------------------------------------------------
    def delete(self):
        if self.id is None:
            return

        conn = self._conn()
        c = conn.cursor()

        c.execute("DELETE FROM matchqueue WHERE id = ?", (self.id,))
        conn.commit()
        conn.close()

        self.id = None
        self.user_id = None

    # ------------------------------------------------
    # Remove a user from queue (delete all their rows)
    # ------------------------------------------------
    @classmethod
    def dequeue_user(cls, user_id: int):
        conn = cls._conn()
        c = conn.cursor()

        c.execute("DELETE FROM matchqueue WHERE user_id = ?", (user_id,))
        conn.commit()
        conn.close()

    def __repr__(self):
        return f"MatchQueue(id={self.id}, user_id={self.user_id})"
