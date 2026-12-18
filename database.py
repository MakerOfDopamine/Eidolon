import json
import time
import sqlite3
import discord
import player
import importlib
from dataclasses import asdict

def get(uid: int):
    global db
    cursor: list[tuple[int, float, str]] = db.execute(
        """
        SELECT * FROM players WHERE user_id = ?           
        """, (uid, )
    ).fetchall()
    if cursor == None: return None
    if len(cursor) > 0:
        value = cursor[0]
        value_unloaded = (value[0], value[1], player.Player.from_dict(json.loads(value[2])))
    else:
        value_unloaded = None
    
    return value_unloaded

def check_exists(uid: int) -> bool:
    return get(uid) is not None

def save(uid: int, data: player.Player):
    save_data = json.dumps(asdict(data))
    db.execute(
        """
        INSERT INTO players (user_id, data) VALUES (?,?)
        ON CONFLICT (user_id) DO UPDATE SET data = excluded.data 
        """,
        (uid, save_data)
    )
    db.commit()

def update_last_checked(uid: int, t: float = 0):
    if check_exists(uid) is None:
        return

    if t == 0: t = time.time()
    db.execute(
        """
        UPDATE players SET (last_connect) = (?) WHERE user_id = ?
        """,
        (t, uid)
    )
    db.commit()
    
async def profile(interaction: discord.Interaction) -> tuple[int, float, player.Player] | None:
    value = get(interaction.user.id)
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start", ephemeral=True)
        return None
    else:
        return value

def reload():
    importlib.reload(player)
    
db = sqlite3.connect("eidolon.db")
db.execute(
    """
    CREATE TABLE IF NOT EXISTS players(
        user_id INTEGER PRIMARY KEY,
        last_connect REAL,
        data TEXT
    )
    """
)

