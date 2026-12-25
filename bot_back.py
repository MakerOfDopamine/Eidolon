import discord
import sqlite3
import time
import importlib
import player
import database
import campaigns
from dataclasses import asdict
from util import formatTime
from items import ITEMS_GLOBAL
import embeds

async def collect(interaction: discord.Interaction):
    global db
    value = await database.profile(interaction)
    if value is not None:
        last_checked = value[1]
        time_elapsed = time.time() - last_checked
        database.update_last_checked(interaction.user.id)
        db.commit()
        await interaction.response.send_message(f"The last time you ran this command was {formatTime(time_elapsed)} ago")

async def status(interaction: discord.Interaction):
    value = await database.profile(interaction)
    
    if value is not None:
        await interaction.response.send_message(embed=embeds.Status(value[2]))

async def create_profile(interaction: discord.Interaction):
    global db
    exists = database.get(interaction.user.id) is not None
    
    if exists:
        await interaction.response.send_message("You already have a profile!")
    else:
        p = player.Player(interaction.user.name, interaction.user.id)
        database.save(interaction.user.id, p)
        database.update_last_checked(interaction.user.id)
        db.commit()
        
        # TODO make this an actual introduction
        await interaction.response.send_message("Profile created! Try /status, /camp, or one of the slash commands with /campaign!")
    
async def camp(interaction: discord.Interaction):
    value = await database.profile(interaction)
        
    if value is not None:
        await interaction.response.send_message(view=embeds.Camp(interaction.user.id, value[2]))

async def add_campaign(interaction: discord.Interaction, camp_length: float):
    value = await database.profile(interaction)
    if value is not None:
        value[2].add_campaign(campaigns.random_campaign(value[2], length=camp_length))
        database.save(value[0], value[2])
        print("[ADD CAMPAIGN] saved")
        await interaction.response.send_message("did it")

async def start_campaign(interaction: discord.Interaction, idx: int):
    value = await database.profile(interaction)
    
    if value is not None:
        p = value[2]
        amt_campaigns = len(p.campaigns)
        
        if idx > amt_campaigns:
            await interaction.response.send_message("That's not a valid campaign!", ephemeral=True)
        else:
            started = p.campaigns[idx - 1].start()
            if started:
                database.save(value[0], p)
                await interaction.response.send_message(embed=embeds.StartCampaign(p.campaigns[idx - 1], idx))
            else:
                await interaction.response.send_message("Your campaign failed to start for whatever reason!", ephemeral=True) 

async def collect_campaign(interaction: discord.Interaction, idx: int):
    # PLACEHOLDER for now!
    value = await database.profile(interaction)
    
    if value is not None:
        p = value[2]
        amt_campaigns = len(p.campaigns)
        
        if idx > amt_campaigns:
            await interaction.response.send_message("That's not a valid campaign!", ephemeral=True)
        else:
            is_finished = p.campaigns[idx - 1].is_done()
            if not is_finished:
                await interaction.response.send_message("That campaign isn't finished yet!", ephemeral=True)
            else:
                sid, res = p.campaigns[idx - 1].collect(p)
                match sid:
                    case 0:
                        await interaction.response.send_message(embed=embeds.CollectCampaign(p.campaigns[idx - 1], idx)) 
                        p.campaigns.pop(idx - 1)
                        database.save(value[0], p)
                    case 1:
                        print("what")
                        print(res)
                        await interaction.response.send_message("Collecting your campaign failed for whatever reason!", ephemeral=True)
                    case 2:
                        await interaction.response.send_message(embed=embeds.CollectCampaign(p.campaigns[idx - 1], idx, res))
                        p.campaigns.pop(idx - 1)
                        database.save(value[0], p)

async def clear_campaign(interaction: discord.Interaction):
    value = await database.profile(interaction)
        
    if value is not None:
        p = value[2]
        if len(p.campaigns) > 0:
            p.campaigns = []
            database.save(value[0], p)
            await interaction.response.send_message("Cleared campaigns successfully!")
        else:
            await interaction.response.send_message("You have no pending campaigns!")

async def item_inspect(interaction: discord.Interaction, slot_no: int):
    p = await database.profile(interaction)
    
    if p is not None:
        slot_to_get = slot_no - 1
        amt_items = len(p[2].items)
        
        if slot_to_get < amt_items:
            return await interaction.response.send_message(view=embeds.ItemInspect(pl=p[2], slot_id=slot_to_get))
        else:
            return await interaction.response.send_message("That slot is empty!", ephemeral=True)

async def compare(interaction: discord.Interaction, item_slot_1: int, item_slot_2: int):
    p = await database.profile(interaction)
        
    if p is not None:
        l = len(p[2].items)
        if item_slot_1 < l and item_slot_2 < l:
            # TODO implement this shit bruh
            await interaction.response.send_message("not implemented")

async def add_item(interaction: discord.Interaction, item: str):
    p = await database.profile(interaction)
        
    if p is not None:
        pl = p[2]
        for idx, i in enumerate(pl.items):
            if isinstance(i, player.Item):
                if i.name == item:
                    pl.items[idx] = i.more(1)
                    database.save(p[0], pl)
                    return
        
        pl.items.append(ITEMS_GLOBAL[item].amount(1))
        database.save(p[0], pl)
        return

async def inventory(interaction: discord.Interaction):
    value = await database.profile(interaction)
    
    if value is not None:
        await interaction.response.send_message(view=embeds.Inventory(interaction.user.id, value[2]))
        
async def item(interaction: discord.Interaction, item_to_view: str):
    await interaction.response.send_message(view=embeds.ItemView(interaction.user.id, ITEMS_GLOBAL[item_to_view]))

async def start_dungeon(interaction: discord.Interaction):
    global dungeons_in_progress
    p = await database.profile(interaction)
    
    if p is not None:
        # TODO implement dungeon continue
        if p[0] in dungeons_in_progress:
            await continue_dungeon(interaction)
        else:
            dungeon = player.Dungeon(p[2])
            dungeon.generate_position()
            dungeons_in_progress[p[0]] = dungeon
            await interaction.response.send_message(view=embeds.Dungeon(owner=interaction.user.id, dungeon=dungeon, pl=p[2]))

async def continue_dungeon(interaction: discord.Interaction):
    global dungeons_in_progress
    p = await database.profile(interaction)
        
    if p is not None:
        if p[0] in dungeons_in_progress:
            dungeon = dungeons_in_progress[p[0]]
            await interaction.response.send_message(view=embeds.Dungeon(owner=interaction.user.id, dungeon=dungeon, pl=p[2]))
        else:
            await interaction.response.send_message("You don't have a current dungeon!")

async def end_dungeon(interaction: discord.Interaction):
    p = await database.profile(interaction)
        
    if p is not None:
        if p[0] in dungeons_in_progress:
            dungeons_in_progress.pop(p[0])
            await interaction.response.send_message("Terminated your current dungeon!")
        else:
            await interaction.response.send_message("You don't have a current dungeon!")

async def wardrobe(interaction: discord.Interaction):
    p = await database.profile(interaction)
    
    if p is not None:
        await interaction.response.send_message(view=embeds.Wardrobe(p[0], p[2]))

async def debug(interaction: discord.Interaction):
    value = await database.profile(interaction)
    
    if value is not None:
        value[2].items.append(player.Weapon(value[2].level, ""))
        
        database.save(value[0], value[2])
        print("[DEBUG] Saved")
        return await camp(interaction)
    #await interaction.response.send_message(embed=embeds.BasicMessage("sample text", "meow mrrp uwu"))
    
def reload():
    importlib.reload(player)
    importlib.reload(database)
    importlib.reload(embeds)
    importlib.reload(campaigns)
    embeds.reload()
    database.reload()
    campaigns.reload()

db = sqlite3.connect("eidolon.db")
dungeons_in_progress = {}

# TODO re-implement caching in a not horrible way
# manually check for columns that have been added because sqlite is an ass and doesn't let you dynamically update
cols: list[str] = [c[1] for c in db.execute("PRAGMA table_info(players)").fetchall()]
rows_to_modify: list[tuple[str, str]] = []
for i in rows_to_modify:
    if i[0] not in cols:
        db.execute("ALTER TABLE players ADD ? ?", (i[0], i[1]))
db.commit()