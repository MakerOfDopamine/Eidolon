import discord
import time
import dotenv
import sqlite3
import os
import importlib
import bot_back
import database
import embeds
from items import ITEMS_GLOBAL
from player import Player
from dataclasses import asdict

intents = discord.Intents.default()
client = discord.Client(intents=intents)
cmd_tree = discord.app_commands.CommandTree(client)

testing_server = discord.Object(id=1500844284352401479)

def get_new_player(user: discord.User):
    return Player(user.name, user.id)

def check_exists(uid):
    return database.check_exists(uid)

def save(uid, data):
    return database.save(uid, data)

def update_last_checked(uid, t = 0):
    return database.update_last_checked(uid, t=t)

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
    return await bot_back.collect(interaction)

@cmd_tree.command(name="status", description="Check your player status. (testing for now)")
async def status(interaction: discord.Interaction):
    return await bot_back.status(interaction)

@cmd_tree.command(name="start", description="Create a profile.")
async def create_profile(interaction: discord.Interaction):
    return await bot_back.create_profile(interaction)

@cmd_tree.command(name="camp", description="Shows your camp.")
async def camp(interaction: discord.Interaction):
    return await bot_back.camp(interaction)

@cmd_tree.command(name="debug", description="debug command (does random stuff depending on what i'm testing)")
async def debug(interaction: discord.Interaction):
    return await bot_back.debug(interaction)
    
@cmd_tree.command(name="add_campaign", description="(Debug) Adds a campaign to your profile.")
async def add_campaign(interaction: discord.Interaction, camp_length: discord.app_commands.Range[float, 0, 3]):
    return await bot_back.add_campaign(interaction, camp_length)

# TODO update these two command limits to be based on which campaigns you Actually Have
@cmd_tree.command(name="start_campaign", description="Start a campaign.")
async def start_campaign(interaction: discord.Interaction, idx: discord.app_commands.Range[int, 1, 3]):
    return await bot_back.start_campaign(interaction, idx)

@cmd_tree.command(name="clear_campaign", description="Clear your pending campaigns.")
async def clear_campaign(interaction: discord.Interaction):
    return await bot_back.clear_campaign(interaction)

@cmd_tree.command(name="inventory", description="View your inventory.")
async def inventory(interaction: discord.Interaction):
    return await bot_back.inventory(interaction)

@cmd_tree.command(name="item", description="View an item description.")
async def item(interaction: discord.Interaction, item: str):
    if item not in ITEMS_GLOBAL:
        return await interaction.response.send_message("That's not a valid item!")
    return await bot_back.item(interaction, item)

@item.autocomplete(name="item")
async def item_autocomplete(interaction: discord.Interaction, selected: str):
    sl = selected.lower()
    return [discord.app_commands.Choice(name=i, value=i) for i in ITEMS_GLOBAL if sl in i.lower()][:25] 

@cmd_tree.command(name="item_inspect", description="Inspect an item in your inventory slot.")
async def item_inspect(interaction: discord.Interaction, slot_no: discord.app_commands.Range[int, 1, 36]):
    return await bot_back.item_inspect(interaction, slot_no)

@cmd_tree.command(name="add_item", description="[DEBUG] adds an item to your inventory.")
async def add_item(interaction: discord.Interaction, item: str):
    if item not in ITEMS_GLOBAL:
        return await interaction.response.send_message("That's not a valid item!")
    return await bot_back.add_item(interaction, item)

@add_item.autocomplete(name="item")
async def add_item_autocorrect(interaction: discord.Interaction, selected: str):
    sl = selected.lower()
    return [discord.app_commands.Choice(name=i, value=i) for i in ITEMS_GLOBAL if sl in i.lower()][:25] 

@cmd_tree.command(name="collect_campaign", description="Collect the rewards of a finished campaign.")
async def collect_campaign(interaction: discord.Interaction, idx: discord.app_commands.Range[int, 1, 3]):
    return await bot_back.collect_campaign(interaction, idx)

@cmd_tree.command(name="start_dungeon", description="Starts a dungeon at your level.")
async def start_dungeon(interaction: discord.Interaction):
    return await bot_back.start_dungeon(interaction)

@cmd_tree.command(name="wardrobe", description="Views your current equipment.")
async def wardrobe(interaction: discord.Interaction):
    return await bot_back.wardrobe(interaction)

@cmd_tree.command(name="reload", description="Reloads the bot.")
async def reload(interaction: discord.Interaction):
    print(interaction.user.id)
    if interaction.user.id == 777310537036857394:
        importlib.reload(bot_back)
        importlib.reload(embeds)
        bot_back.reload()
        await interaction.response.send_message("Successfully reloaded the bot.")
    
@cmd_tree.command(name="ping", description="Tests whether the bot is currently active.")
async def ping(interaction: discord.Interaction):
    t = time.time()
    await interaction.response.send_message("Ping!")
    time_taken = time.time() - t
    await interaction.edit_original_response(content=f"Ping! ({round(time_taken * 1000)}ms)")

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

dotenv.load_dotenv(".env")
client.setup_hook = setup_hook
client.run(os.environ["DISCORD_TOKEN"])