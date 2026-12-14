import discord
from player import Player, Campaign
from campaigns import _format_campaign_slot, _format_campaign_short

class BasicMessage(discord.Embed):
    def __init__(self, title: str = "Placeholder text", description: str = "If you see this I left an uninitialized value somewhere"):
        super().__init__(title=title, description=description, color=discord.Color.purple())
        self.title = title
        self.description = description

class StartCampaign(discord.Embed):
    def __init__(self, camp: Campaign, idx: int):
        title = f"Started campaign {idx}!"
        # TODO make this not a hack (possibly refactor the title part)
        description = (
            "Rewards:\n"
            f"{"\n".join(_format_campaign_short(camp).split("\n")[1:])}"
        )
        
        super().__init__(title=title, description=description, color=discord.Color.green())

class CollectCampaign(discord.Embed):
    def __init__(self, camp: Campaign, idx: int, warnings: list[str] | None = None):
        title = f"Collected campaign {idx}!"
        description = (
            "Collected Rewards:\n"
            f"{"\n".join(_format_campaign_short(camp).split("\n")[1:])}"
        )
        
        if warnings is not None:
            description += f"\n\n### Warnings\n{"\n".join(warnings)}"
        
        super().__init__(title=title, description=description, color=discord.Color.green())

STATUS_STRING = """
Your current statuses are listed below. 
[Will be filled out later]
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
        self.add_field(name="Your Money", value=player.gold)

class Camp(discord.ui.LayoutView):
    def __init__(self, owner: int, player: Player):
        super().__init__(timeout=60)
        
        self.owner = owner
        
        print("debug print", player) 
        self.add_item(discord.ui.Container(
            discord.ui.TextDisplay(
                "## Your Camp\n"
                "This is your camp. Your summary of stuff lives here.\n"
                f"{_format_campaign_slot(player)}"
            )
        ))
        
    async def interaction_check(self, interaction: discord.Interaction):
        if self.owner == interaction.user.id:
            print("Hello")
            return True
                
    '''
    @discord.ui.button(label="Go", style=discord.ButtonStyle.green)
    async def go(self, inter: discord.Interaction, button: discord.ui.Button):
        button.disabled = True
        await inter.response.edit_message(content="Going!", view=self)

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.red)
    async def cancel(self, inter: discord.Interaction, button: discord.ui.Button):
        await inter.response.send_message("Cancelled", ephemeral=True)
        self.stop()
    '''