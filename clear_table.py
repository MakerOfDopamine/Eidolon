import sqlite3

db = sqlite3.connect("eidolon.db")
db.execute("DROP TABLE players;")
db.commit()