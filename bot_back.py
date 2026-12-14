import discord
import sqlite3
import time
import json
import importlib
from dataclasses import asdict
from util import formatTime
from player import Player
from campaigns import Campaign, random_campaign
import embeds

# TODO refactor all the "You don't have a profile yet!" parts into a single command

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
        value_unloaded = (value[0], value[1], Player.from_dict(json.loads(value[2])))
    else:
        value_unloaded = None
    
    return value_unloaded

def check_exists(uid: int) -> bool:
    return get(uid) is not None

def save(uid: int, data: Player):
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

async def collect(interaction: discord.Interaction):
    global db
    value = get(interaction.user.id)
    if value is None:
        return await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    
    last_checked = value[1]
    time_elapsed = time.time() - last_checked
    update_last_checked(interaction.user.id)
    db.commit()
    await interaction.response.send_message(f"The last time you ran this command was {formatTime(time_elapsed)} ago")

async def status(interaction: discord.Interaction):
    value = get(interaction.user.id)
    
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        await interaction.response.send_message(embed=embeds.Status(value[2]))

async def reroll(interaction: discord.Interaction):
    global db
    value = get(interaction.user.id)
    
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        value[2].roll_stats_base()
        # TODO fix this line
        #save(interaction.user.id, cached_rows[interaction.user.id][2])
        await interaction.response.send_message(embed=embeds.Status(value[2], title="Rerolled your stats!"))

async def create_profile(interaction: discord.Interaction):
    global db
    exists = get(interaction.user.id) is not None
    
    if exists:
        await interaction.response.send_message("You already have a profile!")
    else:
        p = Player(interaction.user.name, interaction.user.id)
        p.roll_stats_base()
        save(interaction.user.id, p)
        update_last_checked(interaction.user.id)
        db.commit()
        
        # TODO make this an actual introduction
        await interaction.response.send_message("Profile created! Try /status, /camp, or one of the slash commands with /campaign!")
    
async def camp(interaction: discord.Interaction):
    value = get(interaction.user.id)
        
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        await interaction.response.send_message(view=embeds.Camp(interaction.user.id, value[2]))

async def add_campaign(interaction: discord.Interaction, camp_length: float):
    value = get(interaction.user.id)
    if value is None:
        return
    else:
        value[2].add_campaign(random_campaign(value[2], length=camp_length))
        save(value[0], value[2])
        print("[ADD CAMPAIGN] saved")
        await interaction.response.send_message("did it")

async def start_campaign(interaction: discord.Interaction, idx: int):
    value = get(interaction.user.id)
    
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        p = value[2]
        amt_campaigns = len(p.campaigns)
        
        if idx > amt_campaigns:
            await interaction.response.send_message("That's not a valid campaign!", ephemeral=True)
        else:
            started = p.campaigns[idx - 1].start()
            if started:
                save(value[0], p)
                await interaction.response.send_message(embed=embeds.StartCampaign(p.campaigns[idx - 1], idx))
            else:
                await interaction.response.send_message("Your campaign failed to start for whatever reason!", ephemeral=True) 

async def collect_campaign(interaction: discord.Interaction, idx: int):
    # PLACEHOLDER for now!
    value = get(interaction.user.id)
    
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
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
                        save(value[0], p)
                    case 1:
                        print("what")
                        print(res)
                        await interaction.response.send_message("Collecting your campaign failed for whatever reason!", ephemeral=True)
                    case 2:
                        await interaction.response.send_message(embed=embeds.CollectCampaign(p.campaigns[idx - 1], idx, res))
                        p.campaigns.pop(idx - 1)
                        save(value[0], p)
        
async def debug(interaction: discord.Interaction):
    global db
    value = get(interaction.user.id)
    
    if value is None:
        await interaction.response.send_message("You don't have a profile yet! Create one with /start")
    else:
        save(value[0], value[2])
        print("[DEBUG] Saved")
        return await camp(interaction)
    #await interaction.response.send_message(embed=embeds.BasicMessage("sample text", "meow mrrp uwu"))
    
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

# TODO re-implement caching in a not horrible way
# manually check for columns that have been added because sqlite is an ass and doesn't let you dynamically update
cols: list[str] = [c[1] for c in db.execute("PRAGMA table_info(players)").fetchall()]
rows_to_modify: list[tuple[str, str]] = []
for i in rows_to_modify:
    if i[0] not in cols:
        db.execute("ALTER TABLE players ADD ? ?", (i[0], i[1]))
db.commit()