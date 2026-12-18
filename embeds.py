import discord
from player import *
from items import ITEMS_GLOBAL, DESCRIPTIONS, ITEM_FLAGS, ITEM_USE
from campaigns import _format_campaign_slot, _format_campaign_short
from database import *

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
        
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return await super().interaction_check(interaction)
                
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

class Inventory(discord.ui.LayoutView):
    def __init__(self, owner: int, player: Player):
        super().__init__(timeout=60)
        
        self.owner = owner
        self.inventory = player.items
        
        icons = []
        for i in self.inventory:
            if isinstance(i, Item):
                icons.append(":package:")
            elif isinstance(i, Weapon):
                icons.append(":sword:")
            elif isinstance(i, Armor):
                icons.append(":shield:")
            elif i is None:
                icons.append(":black_large_square:")
            else:
                print("wtf")
                icons.append(":question:" )
        
        for i in range(32 - len(icons)):
            icons.append(":black_large_square:")
        
        joined_icons = "\n".join(["".join(icons[i:i+8]) for i in range(0, 32, 8)])
        
        self.add_item(discord.ui.Container(
            discord.ui.TextDisplay(
                "This is your inventory!\n"
                f"You are currently carrying {len(self.inventory)} items.\n\n\n"
            ),
            discord.ui.TextDisplay(
                joined_icons
            )
        ))
    
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return await super().interaction_check(interaction)

class ItemView(discord.ui.LayoutView):
    def __init__(self, owner: int, item: Item):
        super().__init__(timeout=60)
        
        self.title = item.name
        self.description = DESCRIPTIONS[item.name]
        self.owner = owner
        
        self.add_item(discord.ui.Container(
            discord.ui.TextDisplay(
                f"# {self.title}\n\n"
                f"{self.description}"
            )
        ))
        
        action_row = discord.ui.ActionRow()
        
        if "use" in ITEM_FLAGS[item.name]:
            use_button = discord.ui.Button(label="Use Item")
            use_button.callback = self.callback(item)
            action_row.add_item(use_button)
            self.add_item(action_row)
    
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return await super().interaction_check(interaction)

    def callback(self, item: Item):
        async def __callback(interaction: discord.Interaction):
            p = await profile(interaction)
            
            if p is not None:
                # TODO refactor the system so that you don't have to loop over the items array every time you want to use something
                for idx, i in enumerate(p[2].items):
                    if isinstance(i, Item):
                        if i.name == item.name:
                            assert ITEM_USE[item.name] is not None, "invalid use on a non-usable item"
                            print(i)
                            new_player = ITEM_USE[item.name](p[2])
                            new_player.items[idx] = i.less(1)
                            save(p[0], new_player)
                            await interaction.response.send_message("Used 1")
        
        return __callback