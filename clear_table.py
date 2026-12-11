import sqlite3

db = sqlite3.connect("eidolon.db")
try:
    db.execute("DROP TABLE players;")
except: pass
db.execute(
    """
    CREATE TABLE IF NOT EXISTS players(
        user_id INTEGER PRIMARY KEY,
        last_connect REAL,
        data TEXT
    )
    """
)
db.commit()