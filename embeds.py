import discord
from player import Player

class BasicMessage(discord.Embed):
    def __init__(self, title: str = "Placeholder text", description: str = "If you see this I left an uninitialized value somewhere"):
        super().__init__(title=title, description=description, color=discord.Color.purple())
        self.title = title
        self.description = description

STATUS_STRING = """

"""

class Status(discord.Embed):
    def __init__(self, player: Player, title: str = "Your stats", description: str = f"{STATUS_STRING}"):
        super().__init__(title=title, description=description, color=discord.Color.green())
        
        self.title = title
        
        self.add_field(name="STR", value=player.stats_base[0])
        self.add_field(name="DEX", value=player.stats_base[1])
        self.add_field(name="CON", value=player.stats_base[2])
        self.add_field(name="INT", value=player.stats_base[3])
        self.add_field(name="WIS", value=player.stats_base[4])
        self.add_field(name="CHA", value=player.stats_base[5])

class Camp(discord.Embed):
    def __init__(self, title: str = "Base Camp", description: str = "If you see this I left an uninitialized value somewhere"):
        super().__init__(title=title, description=description, color=discord.Color.orange())
        
        self.title