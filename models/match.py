import sqlite3

DB_PATH = "example.db"


class MatchPlayer:
    def __init__(self, id, match_id, user_id, team_id):
        self.id = id
        self.match_id = match_id
        self.user_id = user_id
        self.team_id = team_id

    @staticmethod
    def load_for_match(match_id):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("""
            SELECT id, match_id, user_id, team_id
            FROM match_players
            WHERE match_id = ?
        """, (match_id,))
        rows = c.fetchall()
        conn.close()
        return [MatchPlayer(*r) for r in rows]

    def save(self):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        if self.id is None:
            c.execute("""
                INSERT INTO match_players (match_id, user_id, team_id)
                VALUES (?, ?, ?)
            """, (self.match_id, self.user_id, self.team_id))
            self.id = c.lastrowid
        else:
            c.execute("""
                UPDATE match_players
                SET match_id=?, user_id=?, team_id=?
                WHERE id=?
            """, (self.match_id, self.user_id, self.team_id, self.id))
        conn.commit()
        conn.close()

    def __repr__(self):
        return f"<MatchPlayer id={self.id} user_id={self.user_id} team={self.team_id}>"



class Match:
    def __init__(self, id, game, winning_team_id, date, ongoing, players=None):
        self.id = id
        self.game = game
        self.winning_team_id = winning_team_id
        self.date = date
        self.ongoing = ongoing
        self.players = players if players is not None else []

    @staticmethod
    def load(match_id):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("""
            SELECT id, game, winning_team_id, date, ongoing
            FROM matches WHERE id = ?
        """, (match_id,))
        row = c.fetchone()
        conn.close()

        if row is None:
            return None

        match = Match(*row)

        # Automatically load its players from DB
        match.players = MatchPlayer.load_for_match(match_id)

        return match

    def save(self):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        # Save match
        if self.id is None:
            c.execute("""
                INSERT INTO matches (game, winning_team_id, date, ongoing)
                VALUES (?, ?, ?, ?)
            """, (self.game, self.winning_team_id, self.date, self.ongoing))
            self.id = c.lastrowid
        else:
            c.execute("""
                UPDATE matches
                SET game=?, winning_team_id=?, date=?, ongoing=?
                WHERE id=?
            """, (self.game, self.winning_team_id, self.date, self.ongoing, self.id))

        conn.commit()
        conn.close()

        # Save match players
        for p in self.players:
            p.match_id = self.id
            p.save()

    def __repr__(self):
        return f"<Match id={self.id} game={self.game} players={len(self.players)}>"
