import sqlite3
from typing import Dict, Optional, List


DB_PATH = "example.db"


class UserModel:
    def __init__(self, user_id: Optional[int] = None, name: Optional[str] = None):
        self.id = user_id
        self.name = name
        self.ranks: Dict[str, float] = {}

        if self.id is not None:
            self.load()   # load full user from DB if ID provided

    # -----------------------------
    # Database helpers
    # -----------------------------
    @staticmethod
    def _conn():
        return sqlite3.connect(DB_PATH)

    # -----------------------------
    # Create new user
    # -----------------------------
    @classmethod
    def create(cls, name: str):
        conn = cls._conn()
        c = conn.cursor()

        c.execute("INSERT INTO users (name) VALUES (?)", (name,))
        user_id = c.lastrowid

        # Initialize ranks for 5 games
        default_games = [
            "Overwatch",
            "League of Legends",
            "Valorant",
            "Counterstrike",
            "Siege",
        ]

        for game in default_games:
            c.execute(
                "INSERT INTO ranks (game, user_id, rank) VALUES (?, ?, ?)",
                (game, user_id, 250.0)
            )

        conn.commit()
        conn.close()

        return cls(user_id=user_id)

    # -----------------------------
    # Load an existing user
    # -----------------------------
    def load(self):
        conn = self._conn()
        c = conn.cursor()

        c.execute("""
            SELECT u.name, r.game, r.rank
            FROM users u
            JOIN ranks r ON r.user_id = u.id
            WHERE u.id = ?
        """, (self.id,))

        rows = c.fetchall()
        conn.close()

        if not rows:
            raise ValueError(f"User with ID {self.id} does not exist")

        # First column is always the name
        self.name = rows[0][0]
        self.ranks = {game: rank for _, game, rank in rows}

    ###
    @classmethod
    def load_by_id(cls, user_id: int) -> "UserModel":
        u = cls(user_id=user_id)
        u.load()
        return u


    # -----------------------------
    # Save updated rank for a game
    # -----------------------------
    def update_rank(self, game: str, new_rank: float):
        if self.id is None:
            raise ValueError("User must exist before updating ranks")

        conn = self._conn()
        c = conn.cursor()

        c.execute("""
            UPDATE ranks
            SET rank = ?
            WHERE user_id = ? AND game = ?
        """, (new_rank, self.id, game))

        conn.commit()
        conn.close()

        # update in memory too
        self.ranks[game] = new_rank

    # -----------------------------
    # Return a readable display
    # -----------------------------
    def __repr__(self):
        return f"UserModel(id={self.id}, name='{self.name}', ranks={self.ranks})"

    # -----------------------------
    # Delete user from DB
    # -----------------------------
    def delete(self):
        if self.id is None:
            return

        conn = self._conn()
        c = conn.cursor()

        c.execute("DELETE FROM ranks WHERE user_id = ?", (self.id,))
        c.execute("DELETE FROM users WHERE id = ?", (self.id,))

        conn.commit()
        conn.close()

        self.id = None
        self.name = None
        self.ranks = {}

    def queue_user(self):
        if self.id is None:
            raise ValueError("User must exist before queuing")

        conn = self._conn()
        c = conn.cursor()

        c.execute("INSERT INTO matchqueue (user_id) VALUES (?)", (self.id,))

        conn.commit()
        conn.close()

    def dequeue_user(self):
        if self.id is None:
            raise ValueError("User must exist before dequeuing")

        conn = self._conn()
        c = conn.cursor()

        c.execute("DELETE FROM matchqueue WHERE user_id = ?", (self.id,))

        conn.commit()
        conn.close()

    # -----------------------------
    # Get all users (class method)
    # -----------------------------
    @classmethod
    def all(cls) -> List["UserModel"]:
        conn = cls._conn()
        c = conn.cursor()

        c.execute("SELECT id FROM users")
        ids = [row[0] for row in c.fetchall()]

        conn.close()

        return [cls(user_id=i) for i in ids]

