import discord
import dotenv
import sqlite3
import json
import os
import time
from player import Player
from embeds import StartMessage
from dataclasses import asdict
from util import formatTime

intents = discord.Intents.default()
client = discord.Client(intents=intents)
cmd_tree = discord.app_commands.CommandTree(client)

testing_server = discord.Object(id=1500844284352401479)

def get_new_player(user: discord.User):
    return Player(user.name, user.id)

def check_exists(uid):
    global db, cached_players
    if uid not in cached_players:
        value = db.execute(
            """
            SELECT data FROM players WHERE user_id = ? LIMIT 1           
            """, (uid, )
        ).fetchone()
        if len(value) > 0:
            print(type(json.loads(value[0])))
            value = Player.from_dict(json.loads(value[0]))
    else:
        value = cached_players[uid]
    
    return value

def save(uid, data):
    print(uid, data)
    db.execute(
        """
        INSERT INTO players (user_id, data) VALUES (?,?)
        """,
        (uid, json.dumps(data))
    )
    db.commit()

def update_last_checked(uid, t = 0):
    if check_exists(uid) is None:
        return

    if t == 0: t = time.time()
    db.execute(
        """
        INSERT INTO players (last) VALUES (?) WHERE user_id = ?
        """,
        (t, uid)
    )
    db.commit()

@client.event
async def on_ready():
    print(f'We have logged in as {client.user}')
    
# discord can I *please* get my commands to Show Up
@client.event
async def setup_hook():
    pass
    #cmd_tree.copy_global_to(guild=testing_server)
    #await cmd_tree.sync(guild=testing_server)

@client.event
async def on_message(message):
    if message.author == client.user:
        return
    
@cmd_tree.command(name="collect", description="[testing for now]")
async def collect(interaction: discord.Interaction):
    global db
    value = db.execute(
        """
        SELECT last_connect FROM players WHERE user_id = ? LIMIT 1           
        """, (interaction.user.id, )
    ).fetchone()[0]
    
    time_elapsed = time.time() - value
    db.execute(
        """
        INSERT OR REPLACE INTO players (last_connect) VALUES (?)
        """, (time.time(),)
    )
    db.commit()
    await interaction.response.send_message(f"The last time you ran this command was {formatTime(time_elapsed)} ago")

@cmd_tree.command(name="status", description="Check your player status. (testing for now)")
async def status(interaction: discord.Interaction):
    value = check_exists(interaction.user.id)
    
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        cached_players[interaction.user.id] = value
        await interaction.response.send_message(f"Your base stats: {value.stats_base}")

@cmd_tree.command(name="reroll", description="Reroll your stats. (testing for now)")        
async def reroll(interaction: discord.Interaction):
    global db, cached_players
    value = check_exists(interaction.user.id)
    
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        value.roll_stats_base()
        cached_players[interaction.user.id] = value
        save(interaction.user.id, json.dumps(asdict(cached_players[interaction.user.id])))
        await interaction.response.send_message(f"Rerolled stats! Your new base stats: {value.stats_base}")

@cmd_tree.command(name="start", description="Create a profile.")
async def create_profile(interaction: discord.Interaction):
    global db
    exists = check_exists(interaction.user.id) is not None
    if exists:
        await interaction.response.send_message("You already have a profile!")
    else:
        save(interaction.user.id, asdict(Player(interaction.user.name, interaction.user.id)))
        update_last_checked(interaction.user.id)
        db.commit()
        
        await interaction.response.send_message("meow mrrp uwu")

@cmd_tree.command(name="debug", description="debug command (does random stuff depending on what i'm testing)")
async def debug(interaction: discord.Interaction):
    await interaction.response.send_message(embed=StartMessage())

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

cached_players = {}
dotenv.load_dotenv(".env")
client.setup_hook = setup_hook
client.run(os.environ["DISCORD_TOKEN"])