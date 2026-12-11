import discord
import dotenv
import sqlite3
import json
import os
import time
import importlib
import bot_back
from player import Player
from embeds import StartMessage
from dataclasses import asdict

intents = discord.Intents.default()
client = discord.Client(intents=intents)
cmd_tree = discord.app_commands.CommandTree(client)

testing_server = discord.Object(id=1500844284352401479)

def get_new_player(user: discord.User):
    return Player(user.name, user.id)

def check_exists(uid):
    return bot_back.check_exists(uid)

def save(uid, data):
    return bot_back.save(uid, data)

def update_last_checked(uid, t = 0):
    return bot_back.update_last_checked(uid, t=t)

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
    
@cmd_tree.command(name="collect", description="[testing for now]")
async def collect(interaction: discord.Interaction):
    return await bot_back._collect(interaction)

@cmd_tree.command(name="status", description="Check your player status. (testing for now)")
async def status(interaction: discord.Interaction):
    value = check_exists(interaction.user.id)
    
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        cached_rows[interaction.user.id] = value
        await interaction.response.send_message(f"Your base stats: {value[2].stats_base}")

@cmd_tree.command(name="reroll", description="Reroll your stats. (testing for now)")        
async def reroll(interaction: discord.Interaction):
    global db, cached_players
    value = check_exists(interaction.user.id)
    
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        value[2].roll_stats_base()
        cached_rows[interaction.user.id] = value
        save(interaction.user.id, json.dumps(asdict(cached_rows[interaction.user.id][2])))
        await interaction.response.send_message(f"Rerolled stats! Your new base stats: {value[2].stats_base}")

@cmd_tree.command(name="start", description="Create a profile.")
async def create_profile(interaction: discord.Interaction):
    return await bot_back.create_profile(interaction)

@cmd_tree.command(name="debug", description="debug command (does random stuff depending on what i'm testing)")
async def debug(interaction: discord.Interaction):
    await interaction.response.send_message(embed=StartMessage())
    
@cmd_tree.command(name="reload", description="Reloads the bot.")
async def reload(interaction: discord.Interaction):
    print(interaction.user.id)
    if interaction.user.id == 777310537036857394:
        importlib.reload(bot_back)
        await interaction.response.send_message("Successfully reloaded the bot.")


###################################################
#                                                 #
#                                                 #
#                                                 #
#                                                 #
#                                                 #
#                                                 #
###################################################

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

cached_rows: dict[int, tuple[int, float, Player]] = {}
dotenv.load_dotenv(".env")
client.setup_hook = setup_hook
client.run(os.environ["DISCORD_TOKEN"])