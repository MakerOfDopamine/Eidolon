import discord
import sqlite3
import time
import json
from dataclasses import asdict
from util import formatTime
from player import Player
from campaigns import Campaign, random_campaign
import embeds

def check_exists(uid: int):
    global db, cached_rows
    if uid not in cached_rows:
        cursor: list[tuple[int, float, str]] = db.execute(
            """
            SELECT * FROM players WHERE user_id = ?           
            """, (uid, )
        ).fetchall()
        if cursor == None: return None
        if len(cursor) > 0:
            value = cursor[0]
            value_unloaded = (value[0], value[1], Player.from_dict(json.loads(value[2])))
        else:
            value_unloaded = None
    else:
        value_unloaded = cached_rows[uid]
    
    return value_unloaded

def save(uid: int, data: Player):
    print(uid, data)
    db.execute(
        """
        INSERT INTO players (user_id, data) VALUES (?,?)
        """,
        (uid, json.dumps(asdict(data)))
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

async def collect(interaction: discord.Interaction):
    global db
    value = check_exists(interaction.user.id)
    if value is None:
        return await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    
    last_checked = value[1]
    time_elapsed = time.time() - last_checked
    update_last_checked(interaction.user.id)
    db.commit()
    await interaction.response.send_message(f"The last time you ran this command was {formatTime(time_elapsed)} ago")

async def status(interaction: discord.Interaction):
    value = check_exists(interaction.user.id)
    
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        await interaction.response.send_message(embed=embeds.Status(value[2]))

async def reroll(interaction: discord.Interaction):
    global db, cached_players
    value = check_exists(interaction.user.id)
    
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        value[2].roll_stats_base()
        cached_rows[interaction.user.id] = value
        save(interaction.user.id, cached_rows[interaction.user.id][2])
        await interaction.response.send_message(embed=embeds.Status(value[2], title="Rerolled your stats!"))

async def create_profile(interaction: discord.Interaction):
    global db
    exists = check_exists(interaction.user.id) is not None
    
    if exists:
        await interaction.response.send_message("You already have a profile!")
    else:
        p = Player(interaction.user.name, interaction.user.id)
        p.roll_stats_base()
        save(interaction.user.id, p)
        update_last_checked(interaction.user.id)
        db.commit()
        
        await interaction.response.send_message("meow mrrp uwu")
    
async def camp(interaction: discord.Interaction):
    value = check_exists(interaction.user.id)
        
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        await interaction.response.send_message(view=embeds.Camp(interaction.user.id, value[2]))

async def debug(interaction: discord.Interaction):
    global db, cached_players
    value = check_exists(interaction.user.id)
    
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        value[2].add_campaign(random_campaign(value[2]))
        save(value[0], value[2])
        return await camp(interaction)
    #await interaction.response.send_message(embed=embeds.BasicMessage("sample text", "meow mrrp uwu"))
    
def reload():
    global cached_rows
    cached_rows.clear()
    return

cached_rows: dict[int, tuple[int, float, Player]] = {}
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

# manually check for columns that have been added because sqlite is an ass and doesn't let you dynamically update
cols: list[str] = [c[1] for c in db.execute("PRAGMA table_info(players)").fetchall()]
rows_to_modify: list[tuple[str, str]] = []
for i in rows_to_modify:
    if i[0] not in cols:
        db.execute("ALTER TABLE players ADD ? ?", (i[0], i[1]))
db.commit()