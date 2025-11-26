import sqlite3
conn = sqlite3.connect('example.db')

c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS users
             (id INTEGER PRIMARY KEY, name TEXT)''')

c.execute('''CREATE TABLE IF NOT EXISTS ranks
                (id INTEGER PRIMARY KEY, game TEXT, user_id INTEGER, rank REAL,
                FOREIGN KEY(user_id) REFERENCES users(id))''')

c.execute('''create table if not exists matchqueue
             (id INTEGER PRIMARY KEY, user_id INTEGER,
                 FOREIGN KEY(user_id) REFERENCES users(id))''')

c.execute('''CREATE TABLE IF NOT EXISTS matches
(id INTEGER PRIMARY KEY, game TEXT, winning_team_id integer, date TEXT, ongoing boolean)''')

c.execute('''CREATE TABLE IF NOT EXISTS match_players
(id INTEGER PRIMARY KEY, match_id INTEGER, user_id INTEGER, team_id INTEGER,
FOREIGN KEY(match_id) REFERENCES matches(id))''')

conn.commit()

conn.close()

def new_user(name):
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    result = c.execute("INSERT INTO users (name) VALUES (?)", (name,))
    user_id = result.lastrowid
    games = ['Overwatch', 'League of Legends', 'Valorant', 'Counterstrike', 'Siege']
    for game in games:
        c.execute("INSERT INTO ranks (game, user_id, rank) VALUES (?, ?, ?)", (game, user_id, 250.0))
    conn.commit()
    conn.close()
    return user_id

class User:
    def __init__(self, id: int, name: str):
        self.id = id
        self.name = name
        self.rank = {}
    def __repr__(self):
        return f"User(id={self.id}, name='{self.name}', rank={self.rank})"


def get_user(id: int):
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    c.execute("SELECT u.name,r.game,r.rank FROM users u JOIN ranks r ON r.user_id = u.id WHERE u.id = ?", (id,))
    user = c.fetchall()
    conn.close()
    name=""
    rank={}
    for row in user:
        rank[row[1]] = row[2]
        name=row[0]
    u = User(id, name)
    u.rank = rank
    return u

def get_num_users():
    conn = sqlite3.connect('example.db')
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users")
    count = c.fetchone()[0]
    conn.close()
    return count


if __name__ == '__main__':
    for i in range(get_num_users()):
        print(get_user(i+1))



