import discord
import dotenv
import sqlite3
import json
import os
import time
from player import Player
from modals import StartModal
from dataclasses import asdict

intents = discord.Intents.default()
client = discord.Client(intents=intents)
cmd_tree = discord.app_commands.CommandTree(client)

testing_server = discord.Object(id=1500844284352401479)

def get_new_player(user: discord.User):
    return Player(user.name, user.id)

def save(uid, last, data):
    db.execute(
        "INSERT OR REPLACE INTO players VALUES (?,?,?)",
        (uid, last, json.dumps(data))
    )
    db.commit()

@client.event
async def on_ready():
    print(f'We have logged in as {client.user}')
    
# discord can I *please* get my commands to Show Up
@client.event
async def setup_hook():
    cmd_tree.copy_global_to(guild=testing_server)
    await cmd_tree.sync(guild=testing_server)

@client.event
async def on_message(message):
    if message.author == client.user:
        return

@cmd_tree.command(name="start", description="Create a profile.")
async def create_profile(interaction: discord.Interaction):
    global db
    
    '''
    exists = db.execute(
        """
        SELECT 1 FROM players WHERE user_id = ? LIMIT 1
        """, (interaction.user.id,)
    ).fetchone() is not None
    '''
    exists = db.execute(
        """
        INSERT OR IGNORE INTO players (user_id) VALUES (?) 
        """, (interaction.user.id,)
    ).rowcount == 0
    
    if exists:
        await interaction.response.send_message("You already have a bunny!")
    else:
        save(interaction.user.id, time.time(), json.dumps(asdict(Player(interaction.user.name, interaction.user.id))))
        db.commit()
        
        '''
        user_modal = discord.ui.Modal(title="Test")
        #test = discord.ButtonStyle()
        user_modal.add_item(discord.ui.Button())
        
        await interaction.response.send_modal(user_modal)
        '''
        await interaction.response.send_message("meow mrrp uwu")

@cmd_tree.command(name="debug", description="debug command (does random stuff depending on what i'm testing)")
async def debug(interaction: discord.Interaction):
    await interaction.response.send_modal(StartModal())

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

dotenv.load_dotenv(".env")
client.setup_hook = setup_hook
client.run(os.environ["DISCORD_TOKEN"])