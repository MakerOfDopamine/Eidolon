import discord
import player
from items import ITEMS_GLOBAL, DESCRIPTIONS, ITEM_FLAGS, ITEM_USE
from campaigns import _format_campaign_slot, _format_campaign_short
from database import *

class BasicMessage(discord.Embed):
    def __init__(self, title: str = "Placeholder text", description: str = "If you see this I left an uninitialized value somewhere"):
        super().__init__(title=title, description=description, color=discord.Color.purple())
        self.title = title
        self.description = description

class StartCampaign(discord.Embed):
    def __init__(self, camp: player.Campaign, idx: int):
        title = f"Started campaign {idx}!"
        # TODO make this not a hack (possibly refactor the title part)
        description = (
            "Rewards:\n"
            f"{"\n".join(_format_campaign_short(camp).split("\n")[1:])}"
        )
        
        super().__init__(title=title, description=description, color=discord.Color.green())

class CollectCampaign(discord.Embed):
    def __init__(self, camp: player.Campaign, idx: int, warnings: list[str] | None = None):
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
    def __init__(self, player: player.Player, title: str = "Your stats", description: str = f"{STATUS_STRING}"):
        super().__init__(title=title, description=description, color=discord.Color.green())
        
        self.title = title

        self.add_field(name="Gold", value=player.gold)

class Camp(discord.ui.LayoutView):
    def __init__(self, owner: int, player: player.Player):
        super().__init__(timeout=120)
        
        self.owner = owner
        
        print("debug print", player) 
        self.add_item(discord.ui.Container(
            discord.ui.TextDisplay(
                "## Your Camp\n"
                "This is your camp. Your summary of stuff lives here.\n"
            ),
            discord.ui.Separator(),
            discord.ui.TextDisplay(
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
    
class InventoryRow(discord.ui.LayoutView):
    def __init__(self, *, pl: player.Player, idx_start: int = 0) -> None:
        super().__init__(timeout=120)
        
        text_string = []

        for i in pl.items[idx_start:idx_start+8]:
            if isinstance(i, player.Item):
                text_string.append(f":package: {i.count}x {i.name}")
            elif isinstance(i, player.Weapon):
                # TODO make these names better
                text_string.append(f":sword: LV. {i.level} Sword")
            elif isinstance(i, player.Armor):
                text_string.append(f":shield: LV. {i.level} Shield")
            elif i is None:
                text_string.append(":black_large_square: Empty")
            else:
                print("wtf")
                print(i)
                text_string.append(":question: Broken item")
            
        self.add_item(discord.ui.Container(
            discord.ui.TextDisplay(
                f"## Your inventory, row {idx_start//8+1}\n\n{"\n".join(text_string)}"
            )
        ))

class Inventory(discord.ui.LayoutView):
    def __init__(self, owner: int, pl: player.Player):
        super().__init__(timeout=120)
        
        self.owner = owner
        self.inventory = pl.items
        
        icons = []
        for i in self.inventory:
            if isinstance(i, player.Item):
                icons.append(":package:")
            elif isinstance(i, player.Weapon):
                icons.append(":sword:")
            elif isinstance(i, player.Armor):
                icons.append(":shield:")
            elif i is None:
                icons.append(":black_large_square:")
            else:
                print("wtf")
                print(i)
                icons.append(":question:" )
        
        # TODO change these to be based on (???)
        for i in range(32 - len(icons)):
            icons.append(":black_large_square:")
        
        joined_icons = "\n".join(["".join(icons[i:i+8]) for i in range(0, 32, 8)])
        
        inventory_view_buttons = discord.ui.ActionRow()
        for i in range(0, 32, 8):
            if len(self.inventory) > i:
                print(i, "sdkjghksjfghksjhgkf")
                inventory_row_button = discord.ui.Button(label=f"View row {i//8+1}")
                inventory_row_button.callback = self.view_row(i//8)
                inventory_view_buttons.add_item(inventory_row_button)
        
        self.add_item(discord.ui.Container(
            discord.ui.TextDisplay(
                "This is your inventory!\n"
                f"You are currently carrying {len([i for i in self.inventory if i is not None])} items.\n\n\n"
            ),
            discord.ui.TextDisplay(
                joined_icons
            ),
            inventory_view_buttons
        ))
        print(inventory_view_buttons)
    
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return await super().interaction_check(interaction)
    
    def view_row(self, row_number: int):
        async def __callback(interaction: discord.Interaction):
            p = await profile(interaction)
            
            if p is not None:
                return await interaction.response.send_message(view=InventoryRow(pl=p[2], idx_start=row_number*8))
        
        return __callback

class ItemView(discord.ui.LayoutView):
    def __init__(self, owner: int, item: player.Item):
        super().__init__(timeout=120)
        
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

    def callback(self, item: player.Item):
        async def __callback(interaction: discord.Interaction):
            p = await profile(interaction)
            
            if p is not None:
                # TODO refactor the system so that you don't have to loop over the items array every time you want to use something
                for idx, i in enumerate(p[2].items):
                    if isinstance(i, player.Item):
                        if i.name == item.name:
                            assert ITEM_USE[item.name] is not None, "invalid use on a non-usable item"
                            print(i)
                            new_player = ITEM_USE[item.name](p[2])
                            new_player.items[idx] = i.less(1)
                            save(p[0], new_player)
                            await interaction.response.send_message("Used 1")
        
        return __callback

class ItemInspect(discord.ui.LayoutView):
    def __init__(self, *, pl: player.Player, slot_id: int) -> None:
        super().__init__(timeout=120)
        
        item_inspected = pl.items[slot_id]
        item_container = discord.ui.Container()
        if isinstance(item_inspected, player.Item):
            item_display_str = f"## {item_inspected.name}\n\n{DESCRIPTIONS[item_inspected.name]}\n\nThis slot has {item_inspected.count} in it."
            if "use" in ITEM_FLAGS[item_inspected.name]:
                print("im activating")
                item_use_button = discord.ui.Button()
                item_use_button.callback = self.use_item(item_inspected)
                item_container.add_item(
                    item_use_button
                )
            item_container.add_item(discord.ui.TextDisplay(item_display_str))
        
        self.add_item(item_container)
    
    def use_item(self, item: player.Item):
        async def __callback(interaction: discord.Interaction):
            p = await profile(interaction)
            
            if p is not None:
                # TODO refactor the system so that you don't have to loop over the items array every time you want to use something
                for idx, i in enumerate(p[2].items):
                    if isinstance(i, player.Item):
                        if i.name == item.name:
                            assert ITEM_USE[item.name] is not None, "invalid use on a non-usable item"
                            print(i)
                            new_player = ITEM_USE[item.name](p[2])
                            new_player.items[idx] = i.less(1)
                            # TODO figure out how to do this but better and not have to fucking manually pop it
                            if new_player.items[idx] is None:
                                new_player.items.pop(idx)
                            save(p[0], new_player)
                            await interaction.response.send_message(f"Used {item.name}.", )
        
        return __callback

class Dungeon(discord.ui.LayoutView):
    def __init__(self, dungeon: player.Dungeon, pl: player.Player) -> None:
        super().__init__(timeout=120)

def reload():
    importlib.reload(player)