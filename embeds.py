import math
from typing import Any
import discord
import player
from items import ITEMS_GLOBAL, DESCRIPTIONS, ITEM_FLAGS, ITEM_USE
from campaigns import _format_campaign_slot, _format_campaign_short
from database import *

def format_bar(cur: int, mx: int):
    PROGRESS = " ▏▎▍▌▋▊▉"
    length = 10 + math.floor(math.log10(max(mx, 1) / 100))

    proportion = cur / mx * length
    wh, fr = int(proportion), math.floor((proportion % 1) * 8)

    healthbar_str = "█" * wh + (PROGRESS[fr] if fr else "") + " " * max(0, length - wh - (1 if fr else 0))
    return f"{cur} / {mx} |" + healthbar_str + "|"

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

class Status(discord.ui.LayoutView):
    def __init__(self, player: player.Player):
        super().__init__(timeout=120)
        
        self.add_item(discord.ui.Container(
            discord.ui.TextDisplay(
                f"@{player.name}\n"
                f"Health: {format_bar(player.hp, player.max_hp())}\n"
                f"EXP: {format_bar(player.xp, 7 if player.level == 1 else player.level * 3 + 3)}\n"
                f"Pending Campaigns:\n"
                f"{_format_campaign_slot(player, True)}"
            )
        ))

class Camp(discord.ui.LayoutView):
    def __init__(self, owner: int, player: player.Player):
        super().__init__(timeout=120)
        
        self.owner = owner
        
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
        return interaction.user.id == self.owner
    
class InventoryRow(discord.ui.LayoutView):
    def __init__(self, *, owner: int, pl: player.Player, idx_start: int = 0) -> None:
        super().__init__(timeout=120)
        self.owner = owner
        self.player = pl
        
        text_string = []

        for i in pl.items[idx_start:idx_start+8]:
            if isinstance(i, player.Item):
                text_string.append(f":package: {i.count}x {i.name}")
            elif isinstance(i, (player.Weapon, player.Armor)):
                text_string.append(f"{":crossed_swords:" if isinstance(i, player.Weapon) else [":question:", ":helmet_with_cross:", ":safety_vest:", ":jeans:", ":athletic_shoe:"][i.type]} {i.name}")
            elif i is None:
                text_string.append(":black_large_square: Empty")
            else:
                print("broken item")
                print(i)
                text_string.append(":question: Broken item")
            
        back = discord.ui.Button(label="Back")
        back.callback = self.get_back_callback()
    
        self.add_item(discord.ui.Container(
            discord.ui.TextDisplay(
                f"## Your inventory, row {idx_start//8+1}\n\n{"\n".join(text_string)}"
            )
        ))
        self.add_item(discord.ui.ActionRow(back))
    
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return self.owner == interaction.user.id
    
    def get_back_callback(self):
        async def __callback(interaction: discord.Interaction):
            await interaction.response.send_message(view=Inventory(self.owner, self.player))
        
        return __callback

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
                icons.append(":crossed_swords:")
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
                return await interaction.response.send_message(view=InventoryRow(owner=self.owner, pl=p[2], idx_start=row_number*8))
        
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
                            await interaction.response.send_message(f"Used {item.name}.")
        
        return __callback

class Dungeon(discord.ui.LayoutView):
    def __init__(self, owner: int, dungeon: player.Dungeon, pl: player.Player) -> None:
        super().__init__(timeout=120)
        
        self.owner = owner
        self.pl = pl
        self.dungeon = dungeon
        self.finished = False
        self.facing = 0
        self.latest_notice = ""
        self.loot = []
        
        self.name = discord.ui.TextDisplay(
            f"@{pl.name}'s level {pl.level} dungeon\n"
        )
        
        self.status = discord.ui.TextDisplay(
            f"{self.get_healthbar()}\n"
        )
        
        self.board = discord.ui.TextDisplay(
            self.get_board()
        )
        
        self.movement_buttons = discord.ui.ActionRow()
        self.movement_up = discord.ui.Button(emoji="⬆️")
        self.movement_up.callback = self.get_move_callback(0)
        self.movement_right = discord.ui.Button(emoji="➡️")
        self.movement_right.callback = self.get_move_callback(1)
        self.movement_down = discord.ui.Button(emoji="⬇️")
        self.movement_down.callback = self.get_move_callback(2)
        self.movement_left = discord.ui.Button(emoji="⬅️")
        self.movement_left.callback = self.get_move_callback(3)
        
        self.movement_buttons.add_item(self.movement_up)
        self.movement_buttons.add_item(self.movement_right)
        self.movement_buttons.add_item(self.movement_down)
        self.movement_buttons.add_item(self.movement_left)
        
        self.container = discord.ui.Container(
            self.name,
            self.status,
            discord.ui.Separator(),
            self.board,
            self.movement_buttons
        )
        
        self.add_item(
            self.container
        )
    
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return interaction.user.id == self.owner
    
    def get_healthbar(self):
        return f"HP: {format_bar(self.pl.hp, self.pl.max_hp())}"

    def get_prediction(self, en: player.Enemy):
        prediction = en.fight(self.pl)
        base_str = (
            f"Player: :heart: {self.pl.hp} :crossed_swords: {self.pl.attack()} :shield: {self.pl.armor()}\n"
            f"Enemy: :heart: {en.hp} :crossed_swords: {en.attack} :shield: {en.armor}\n"
        )
        
        if prediction is None:
            return base_str + "You cannot fight this enemy yet!"
        else:
            if prediction <= 0:
                damage_str = "This fight would kill you."
            else:
                damage_str = f"This fight would take {self.pl.hp - prediction} damage."
            
            return base_str + damage_str
    
    def get_board(self):
        SIZE = self.dungeon.SIZE
        dungeon_str = ""
        
        for i in range(SIZE + 2):
            if i != 0 and i != SIZE + 1:
                for j in range(SIZE + 2):
                    if j != 0 and j != SIZE + 1:
                        if self.dungeon.player_pos[0] == i-1 and self.dungeon.player_pos[1] == j-1:
                            dungeon_str += ":rabbit:"
                        elif self.dungeon.position[i-1][j-1] == ".":
                            dungeon_str += ":black_large_square:"
                        elif self.dungeon.position[i-1][j-1] == "*":
                            dungeon_str += ":triangular_flag_on_post:"
                        elif self.dungeon.position[i-1][j-1] == "#":
                            dungeon_str += ":stop_button:"
                        elif isinstance(self.dungeon.position[i-1][j-1], player.Item):
                            dungeon_str += ":package:"
                        elif isinstance(self.dungeon.position[i-1][j-1], player.Armor):
                            dungeon_str += ":shield:"
                        elif isinstance(self.dungeon.position[i-1][j-1], player.Weapon):
                            dungeon_str += ":crossed_swords:"
                        elif isinstance(self.dungeon.position[i-1][j-1], player.Enemy):
                            dungeon_str += ":zombie:"
                        else:
                            print("unknown item", self.dungeon.position[i-1][j-1], "at", i, j)
                            dungeon_str += ":question:"
                    else: dungeon_str += ":brown_square:"
            else:
                dungeon_str += ":brown_square:" * (SIZE + 2) 
            dungeon_str += "\n"
        
        return dungeon_str

    def update_display(self, pickup: Any):
        delta = [(-1, 0), (0, 1), (1, 0), (0, -1)]
        base = (
            f"{self.get_healthbar()}\n"
        )
        if -1 < self.dungeon.player_pos[0] + delta[self.facing][0] < self.dungeon.SIZE and -1 < self.dungeon.player_pos[1] + delta[self.facing][1] < self.dungeon.SIZE:
            sq_faced = self.dungeon.position[self.dungeon.player_pos[0] + delta[self.facing][0]][self.dungeon.player_pos[1] + delta[self.facing][1]]
            print(sq_faced)
            if isinstance(sq_faced, player.Enemy):
                base += f"{self.get_prediction(sq_faced)}\n"
        
        if pickup is not None:
            base += f":package: {pickup.count}x {pickup.name}\n" if isinstance(pickup, (player.Item)) else (player.get_equip_format(pickup) + "\n")
        
        self.name.content = (
            f"@{self.pl.name}'s level {self.pl.level} dungeon\n"
            f"Floor {self.dungeon.floor} / 3\n" # TODO change this to be more floors
            f"{self.latest_notice}"
        )
        
        self.status.content = base
        print("updated name content", self.name.content)
        self.board.content = self.get_board()
    
    def finish_dungeon(self):
        print("I am finishing")
        self.status.content = (
            f"You finished the dungeon!\n"
            f"You got: \n"
            "\n".join([
                f":package: {it.count}x {it.name}" if isinstance(it, (player.Item)) else player.get_equip_format(it) for it in self.loot
            ])
        )
        
        self.remove_item(self.board)
        self.remove_item(self.movement_buttons)

    def get_move_callback(self, direction: int):
        async def __callback(interaction: discord.Interaction):
            if not self.finished:
                new, notice, pickup, npl = self.dungeon.move(self.pl, direction)
                
                self.dungeon = new
                self.pl = npl
                self.facing = direction
                self.latest_notice = notice
                if isinstance(pickup, (player.Item, player.Armor, player.Weapon)):
                    self.loot.append(pickup)
                self.update_display(pickup)
                await interaction.response.edit_message(view=self)
                if notice == "You finished the dungeon!":
                    self.finished = True
                    save(interaction.user.id, self.pl)
                    self.finish_dungeon()
                return notice
    
        return __callback
    
class Wardrobe(discord.ui.LayoutView):
    def __init__(self, uid: int, pl: player.Player) -> None:
        super().__init__(timeout=120)
        
        self.uid: int = uid
        self.pl: player.Player = pl
        self.screen_offset: int = 0
        
        print(pl.equipment)
        print(pl.weapon)
        print(pl.items)

        self.title = discord.ui.TextDisplay(
            f"@{pl.name}'s wardrobe\n"
            f"Current stats: :heart: {pl.max_hp()} :crossed_swords: {pl.attack()} :shield: {pl.armor()}"
        )
        
        self.current_equipped = discord.ui.TextDisplay(
            "Equipment: \n" + 
            (f":crossed_swords: {player.get_equip_format(pl.weapon)}\n" if pl.weapon is not None else ":black_large_square: None\n") + 
            (f":helmet_with_cross: {player.get_equip_format(pl.equipment[0])}\n" if pl.equipment[0] is not None else ":black_large_square: None\n") + 
            (f":safety_vest: {player.get_equip_format(pl.equipment[1])}\n" if pl.equipment[1] is not None else ":black_large_square: None\n") + 
            (f":jeans: {player.get_equip_format(pl.equipment[2])}\n" if pl.equipment[2] is not None else ":black_large_square: None\n") + 
            (f":athletic_shoe: {player.get_equip_format(pl.equipment[3])}\n" if pl.equipment[3] is not None else ":black_large_square: None\n")
        )
        
        self.inventory = discord.ui.TextDisplay(
            "\n".join([
                ((":crossed_swords:" if isinstance(i, player.Weapon) else [":question:", ":helmet_with_cross:", ":safety_vest:", ":jeans:", ":athletic_shoe:"][i.type]) + " " 
                 + player.get_equip_format(i)) for i in pl.items if isinstance(i, (player.Armor, player.Weapon))
            ]) or ":black_large_square: Nothing so far!"
        )
        
        self.item_use_row = discord.ui.ActionRow()
        self.item_switch_row = discord.ui.ActionRow()
        self.item_use = []
        
        inventory_array = [idx for idx, i in enumerate(self.pl.items) if isinstance(i, (player.Armor, player.Weapon))]
        shown = inventory_array[:5]
        for idx, i in enumerate(shown):
            btn = discord.ui.Button(label=f"Use item {idx+1}")
            btn.callback = self.get_item_use_callback(i, 0 if isinstance(self.pl.items[i], player.Weapon) else self.pl.items[i].type) # type: ignore
            self.item_use_row.add_item(btn)
        
        if len(shown) == 0:
            self.item_use_row.add_item(discord.ui.Button(label="You have no items!"))
                
        self.item_prev_page = discord.ui.Button(label="Previous page")
        self.item_prev_page.callback = self.get_item_switch_callback(False)
        self.item_next_page = discord.ui.Button(label="Next page")
        self.item_next_page.callback = self.get_item_switch_callback(True)
                
        self.item_switch_row.add_item(self.item_prev_page)
        self.item_switch_row.add_item(self.item_next_page)                
        
        self.add_item(discord.ui.Container(
            self.title,
            discord.ui.Separator(),
            self.current_equipped,
            discord.ui.Separator(),
            self.inventory,
            self.item_use_row,
            self.item_switch_row
        ))
    
    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        return interaction.user.id == self.uid
        
    def update_display(self):
        self.title.content = (
            f"@{self.pl.name}'s wardrobe\n"
            f"Current stats: :heart: {self.pl.max_hp()} :crossed_swords: {self.pl.attack()} :shield: {self.pl.armor()}"
        )
        
        self.current_equipped.content = (
            "Equipment: \n" + 
            (f":crossed_swords: {player.get_equip_format(self.pl.weapon)}\n" if self.pl.weapon is not None else ":black_large_square: None\n") + 
            (f":helmet_with_cross: {player.get_equip_format(self.pl.equipment[0])}\n" if self.pl.equipment[0] is not None else ":black_large_square: None\n") + 
            (f":safety_vest: {player.get_equip_format(self.pl.equipment[1])}\n" if self.pl.equipment[1] is not None else ":black_large_square: None\n") + 
            (f":jeans: {player.get_equip_format(self.pl.equipment[2])}\n" if self.pl.equipment[2] is not None else ":black_large_square: None\n") + 
            (f":athletic_shoe: {player.get_equip_format(self.pl.equipment[3])}\n" if self.pl.equipment[3] is not None else ":black_large_square: None\n")
        )
        
        self.inventory.content = (
            "\n".join([
                ((":crossed_swords:" if isinstance(i, player.Weapon) else [":question:", ":helmet_with_cross:", ":safety_vest:", ":jeans:", ":athletic_shoe:"][i.type]) + " " 
                    + player.get_equip_format(i)) for i in self.pl.items if isinstance(i, (player.Armor, player.Weapon))
            ]) or ":black_large_square: Nothing so far!"
        )
        
    def get_item_use_callback(self, idx: int, item_type: int):
        async def __callback(interaction: discord.Interaction):
            print("get_item_use_callback")
            temp = self.pl.weapon if item_type == 0 else self.pl.equipment[item_type - 1]
            slot_from = self.pl.items[idx]
            
            print(temp)
            print(slot_from)
            
            if item_type == 0:
                assert isinstance(slot_from, player.Weapon), "Slot from is not a weapon"
                self.pl.weapon = slot_from
            else:
                assert isinstance(slot_from, player.Armor), "Slot from is not an armor"
                self.pl.equipment[item_type - 1] = slot_from
                
            self.pl.items[idx] = temp
            save(self.uid, self.pl)
            self.update_display()
            await interaction.response.edit_message(view=self)
        
        return __callback

    def get_empty_callback(self):
        async def __callback(interaction: discord.Interaction):
            await interaction.response.send_message("That slot is empty!", ephemeral=True)
        
        return __callback

    def get_item_switch_callback(self, fwd: bool):
        async def __callback(interaction: discord.Interaction):
            print("get_item_switch_callback")
            inventory_array = [idx for idx, i in enumerate(self.pl.items) if isinstance(i, (player.Armor or player.Weapon))]
            if fwd and (self.screen_offset + 1) * 5 > len(inventory_array):
                self.screen_offset += 1
            else:
                if self.screen_offset > 0:
                    self.screen_offset -= 1
            
            shown = inventory_array[(self.screen_offset * 5) : (self.screen_offset * 5 + 5)]
            for idx, i in enumerate(shown):
                self.item_use[idx].callback = self.get_item_use_callback(i, 0 if isinstance(self.pl.items[i], player.Weapon) else self.pl.items[i].type) # type: ignore
            
            for i in range(5 - len(shown)):
                self.item_use[4 - i].callback = self.get_empty_callback()
            
            await interaction.response.edit_message(view=self)
        
        return __callback

def reload():
    importlib.reload(player)