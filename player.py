from __future__ import annotations
from typing import Any
import math
import random
import time
import json
from util import _random, _chance
from dataclasses import dataclass, field, asdict
from items import *

def get_equip_format(it: Weapon | Armor):
    # TODO make the modifiers not meaningless
    prefixes = [
        "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", 
        "Blazing ", "Frosted ", "Demonic ", "Angelic ", "Superior ", "Forceful ", "Keen ", "Fortunate "
    ]
    
    flavors = [
        "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", 
        "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", 
        "Stormtouched ", "Earthy ", "Tidal ", "Crystalline ", "Spectral ",
        "Hollowed ", "Full ", "Stuffed ", "Suspicious ", "Gilded ",
        "Overpriced ", "Speedy ", "Chained ", "Excitable ", "Bloodthirsty "
    ]
    
    weapon_types = [
        "Sword ", "Halberd ", "Spear ", "Axe ", "Knife ",
        "Dagger ", "Scimitar ", "Polearm ", "Claymore ", "Stiletto "
    ]
    
    if isinstance(it, Weapon):
        return f"{random.choice(prefixes)}{random.choice(flavors)}{random.choice(flavors)}{random.choice(weapon_types)}LV. {it.level}"
    else:
        return f"{random.choice(prefixes)}{random.choice(flavors)}{random.choice(flavors)}{["wtf", "Helmet", "Chestplate", "Leggings", "Boots"][it.type]} LV. {it.level}"
    
@dataclass
class Armor:
    level: int
    type: int
    name: str
    bonuses_base: dict[str, int] = field(default_factory=dict)
    bonuses_extra: list[tuple[str, int | float]] = field(default_factory=list)
    new: bool = True
    
    def __post_init__(self) -> None:
        if self.name == "":
            self.name = get_equip_format(self)
        
        if self.new:
            self.bonuses_base = {
                "defense": 0,
                "health": 0
            }
            
            self.roll_bonus_stats()

    def roll_bonus_stats(self) -> None:
        self.bonuses_base["defense"] = round(self.level ** 1.1 * _random(0.7, 1.4))
        self.bonuses_base["health"] = round(self.level ** 1.15 * 5 * _random(0.7, 1.4))
    
    @classmethod
    def from_dict(cls, d):
        return cls(
            level=int(d["level"]),
            type=int(d["type"]),
            name=d["name"] if "name" in d else "Unnamed Armor",
            bonuses_base=d["bonuses_base"],
            bonuses_extra=d["bonuses_extra"],
            new=False 
        )

@dataclass
class Weapon:
    level: int
    name: str
    bonuses_base: dict[str, int] = field(default_factory=dict)
    bonuses_extra: list[tuple[str, int | float]] = field(default_factory=list)
    new: bool = True
    
    def __post_init__(self) -> None:
        # STR, DEX, CON, INT, WIS, CHA
        if self.name == "":
            self.name = get_equip_format(self)
        if self.new:
            self.bonuses_base = {
                "attack": 0,
                "strength": 0
            }
        
            self.roll_bonus_stats()
    
    def roll_bonus_stats(self) -> None:
        self.bonuses_base["attack"] = round(self.level ** 1.15 * 5 * _random(0.7, 1.4))
        self.bonuses_base["strength"] = round(self.level ** 1.1 * _random(0.7, 1.4))
    
    @classmethod
    def from_dict(cls, d):
        return cls(
            level=int(d["level"]),
            name=d["name"] if "name" in d else "Unnamed Sword",
            bonuses_base=d["bonuses_base"],
            bonuses_extra=d["bonuses_extra"],
            new=False
        )
        
def _fix_rewards_dict(d: list[dict]) -> list[dict[str, float | str | Item | Armor | Weapon]]:
    fixed_list: list[dict[str, float | str | Item | Armor | Weapon]] = []
    for i in d:
        try:
            reward_type = i["type"]
            match reward_type:
                case "gold":
                    reward_value = float(i["amount"])
                case "item":
                    reward_value = Item.from_dict(i["item"])
                case "equipment":
                    if "type" in i["item"]:
                        reward_value = Armor.from_dict(i["item"])
                    else:
                        reward_value = Weapon.from_dict(i["item"])
            
            if reward_type == "gold":
                fixed_list.append({
                    "type": reward_type,
                    "amount": reward_value
                })
            else:
                fixed_list.append({
                    "type": reward_type,
                    "item": reward_value
                })
        except:
            raise Exception("No type in reward dict")
    
    return fixed_list         

@dataclass
class Campaign:
    level: int
    start_time: float | None
    duration: float
    rewards: list[dict[str, float | str | Item | Armor | Weapon]] = field(default_factory=list)
    
    def start(self) -> bool:
        if self.start_time is None:
            self.start_time = time.time()
            return True
        return False
    
    def is_done(self) -> bool:
        if self.start_time is None:
            return False
        
        elapsed_time = time.time() - self.start_time
        if elapsed_time > 3600 * self.duration:
            return True
        else: return False
    
    def collect(self, player: Player) -> tuple[int, list[str]]:
        """
        Returns a tuple:
        - 0: Completed without errors
        - 1: Errors
        - 2: Completed, with warnings
        """
        
        if not self.is_done():
            return (1, ["This expedition is not done!"])
        
        voided = []
        for i in self.rewards:
            t = i["type"]
            match t:
                case "gold":
                    # I hate the type checker :)
                    assert isinstance(i["amount"], float), "gold given is not an int"
                    v = int(i["amount"])
                    player.gold += v
                case "item":
                    assert isinstance(i["item"], Item), "item given is not an Item"
                    item_to_add = i["item"]
                    amt_curr_items = len(player.items)
                    if amt_curr_items >= 32:
                        voided.append(f"Your {item_to_add.name} has been voided!")
                    else:
                        player.items.append(item_to_add)
                case "equipment":
                    assert isinstance(i["item"], (Weapon, Armor)), "item given is not an Item"
                    item_to_add = i['item']
                    # TODO somehow avoid type checking twice?
                    if isinstance(item_to_add, Weapon):
                        item_name = "Weapon"
                    else:
                        item_name = ["wtf", "Helmet", "Chestplate", "Leggings", "Boots"][item_to_add.type]
                    amt_curr_items = len(player.items)
                    if amt_curr_items >= 32:
                        voided.append(f"Your {item_name} has been voided!")
                    else:
                        player.items.append(item_to_add)           

        if len(voided) == 0:
            return (0, [""])
        else:
            return (2, voided)
    
    @classmethod
    def from_dict(cls, d):
        return cls(
            level=int(d["level"]),
            start_time=None if d["start_time"] is None else float(d["start_time"]),
            duration=float(d["duration"]),
            rewards=_fix_rewards_dict(d["rewards"])
        )

@dataclass
class Player:
    name: str
    pid: int
    hp: int = 100
    gold: int = 0
    xp: int = 0
    level: int = 1
    version: str = "v1"
    equipment: list[Armor | None] = field(default_factory=list)
    weapon: Weapon | None = None
    items: list[Armor | Weapon | Item | None] = field(default_factory=list)
    campaigns: list[Campaign] = field(default_factory=list)
    new: bool = True
     
    def __post_init__(self) -> None:
        self.equipment = [None, None, None, None]
    
    def add_campaign(self, campaign: Campaign) -> bool:
        """
        Adds a campaign to this player. Returns True if it succeeded.
        """
        
        # TODO wire up a proper maximum
        if (len(self.campaigns) >= 3):
            return False
        
        self.campaigns.append(campaign)
        return True

    def attack(self) -> int:
        base_attack = 1
        base_attack += self.level
        if self.weapon is not None:
            base_attack += self.weapon.bonuses_base["attack"]
            base_attack *= (1 + 0.01 * self.weapon.bonuses_base["strength"])
        
        return round(base_attack)
    
    def armor(self) -> int:
        base_armor = 0
        base_armor += self.level
        
        for i in self.equipment:
            if i is not None:
                base_armor += i.bonuses_base["defense"]
        
        return math.floor(math.sqrt(base_armor))
                
    def max_hp(self) -> int:
        base_mhp = 100
        base_mhp += 5 * (self.level - 1)
        
        for i in self.equipment:
            if i is not None:
                base_mhp += i.bonuses_base["health"]
        
        return base_mhp

    def heal(self) -> int:
        self.hp = self.max_hp()
        return self.hp
    
    def add_exp(self, amount: int) -> Player:
        self.xp += amount
        self.level = max(1, 1 + math.floor(-3/2 + math.sqrt(max(0, self.xp - 3/4))))
        return self
    
    def get_next_level_up(self) -> int:
        next_level_up = (self.level) ** 2 + 3 * (self.level) + 3 - self.xp
        return next_level_up 
    
    @classmethod
    def fix(cls, d):
        if "count" in d:
            return Item.from_dict(d)
        elif "type" in d:
            return Armor.from_dict(d)
        elif "bonuses_extra" in d:
            return Weapon.from_dict(d)
        else:
            print("Player from dict,", d)
            raise ValueError(f"Incorrect class, {type(d)}")
    
    @classmethod
    def from_dict(cls, d):
        if "version" not in d:
            d["version"] = "v1"
        if d["version"] == "v1":
            d["xp"] = 0
            d["version"] = "v2"
            
        return cls(
            name=d["name"],
            pid=int(d["pid"]),
            hp=int(d["hp"]),
            gold=int(d["gold"]),
            xp=d["xp"],
            level=d["level"],
            version=d["version"],
            equipment=[None if i is None else Armor.from_dict(i) for i in d["equipment"]],
            weapon=(None if d["weapon"] is None else Weapon.from_dict(d["weapon"])),
            items=[Player.fix(i) for i in d["items"] if i is not None],
            campaigns=[Campaign.from_dict(i) for i in d["campaigns"]],
            new=False
        )

class Enemy:
    def __init__(self, level: int = 1) -> None:
        # TODO balance these numbers
        glass_factor = 2 ** _random(-1.0, 1.0)
        self.attack = round((1 + level ** 1.5) * glass_factor)
        self.armor = round(math.sqrt(max(0, level - 3)) / math.sqrt(glass_factor))
        self.hp = round(5 + (1 + 0.1 * level ** 1.5) * _random(5, 7) / math.sqrt(glass_factor))
    
    def fight(self, pl: Player) -> int | None:
        # TODO make it do something different when you die
        hp_a = pl.hp
        hp_b = self.hp
        
        str_pl = pl.attack()
        def_pl = pl.armor()
        
        if pl.attack() < self.armor:
            return None
        
        turns_pl_win = math.ceil(hp_b / (str_pl - self.armor))
        turns_self_win = math.ceil(hp_a / (self.attack - def_pl))
        
        if turns_self_win < turns_pl_win:
            print("Player death moment")
        return hp_a - turns_pl_win * (self.attack - def_pl)
        
class Dungeon:
    def __init__(self, pl: Player, level: int = 1) -> None:
        # TODO make the dungeon better
        # also me when i have to Any
        self.position: list[list[Any]] = [[None for _ in range(5)] for _ in range(5)]
        self.level = level
        self.player = pl
        self.player.heal()
        self.player_pos = (4, 0)
        self.SIZE = 5
        self.floor = 1
        self.notice = ""
    
    def generate_position(self) -> None:
        def inside(x, y):
            return -1 < x < self.SIZE and -1 < y < self.SIZE
        
        self.position = [[None for _ in range(self.SIZE)] for _ in range(self.SIZE)]
        for i in range(self.SIZE):
            for j in range(self.SIZE):
                tile = random.random()
                if tile < 0.05:
                    match random.randint(1, 3):
                        case 1:
                            self.position[i][j] = ITEMS_GLOBAL[random.choice([i for i in ITEMS_GLOBAL])].amount(random.randint(1, math.floor(math.sqrt(self.player.level))))
                        case 2:
                            self.position[i][j] = Armor(max(self.player.level + random.randint(-2, 2), 1), random.randint(1, 4), "")
                        case 3:
                            self.position[i][j] = Weapon(max(self.player.level + random.randint(-2, 2), 1), "")
                elif tile < 0.25:
                    self.position[i][j] = "#"
                elif tile < 0.4:
                    self.position[i][j] = Enemy(self.player.level)
                else:
                    self.position[i][j] = "."

        self.position[self.SIZE - 1][0] = "." # the player shouldn't spawn on a block or an enemy
        self.position[0][self.SIZE - 1] = "*"
        
        # Pathfind the thing to make sure the dungeon isn't fucking impossible
        self.path = [[False for _ in range(5)] for _ in range(5)]
        self.path[self.SIZE - 1][0] = True
        
        for _ in range(self.SIZE * self.SIZE): # This could probably be 5+5 and have it still work
            for i in range(self.SIZE):
                for j in range(self.SIZE):
                    if inside(i-1, j):
                        self.path[i][j] |= self.path[i-1][j] and self.position[i-1][j] != "#"
                    if inside(i+1, j):
                        self.path[i][j] |= self.path[i+1][j] and self.position[i+1][j] != "#"
                    if inside(i, j-1):
                        self.path[i][j] |= self.path[i][j-1] and self.position[i][j-1] != "#"
                    if inside(i, j+1):
                        self.path[i][j] |= self.path[i][j+1] and self.position[i][j+1] != "#"
        
        if not self.path[0][self.SIZE - 1]:
            self.generate_position()
    
    def move(self, pl: Player, d: int = 0) -> tuple[Dungeon, str, Any, Player]:
        def inside(x, y):
            return -1 < x < self.SIZE and -1 < y < self.SIZE
        
        delta = [(-1, 0), (0, 1), (1, 0), (0, -1)]
        if inside(self.player_pos[0] + delta[d][0], self.player_pos[1] + delta[d][1]):
            new_x = self.player_pos[0] + delta[d][0]
            new_y = self.player_pos[1] + delta[d][1]
            sq_to_move = self.position[new_x][new_y]
            if isinstance(sq_to_move, str):
                if sq_to_move == ".":
                    self.player_pos = (new_x, new_y)
                elif sq_to_move == "*":
                    self.player_pos = (self.SIZE - 1, 0)
                    if self.floor == 3:
                        print("TODO exit gracefully")
                        return self, "You finished the dungeon!", None, pl
                    self.floor += 1
                    self.generate_position()
                    return self, "You went up a floor!", None, pl
                elif sq_to_move == "#":
                    self.notice = "You can't walk into a wall!"
            elif isinstance(sq_to_move, (Item, Weapon, Armor)):
                if isinstance(sq_to_move, Item):
                    for i in self.player.items:
                        if isinstance(i, Item) and i.name == sq_to_move.name:
                            i.more(sq_to_move.count)
                            self.position[new_x][new_y] = "."
                            return self, self.notice, sq_to_move, pl
                    if len(self.player.items) < 32:
                        self.player.items.append(sq_to_move)
                        self.position[new_x][new_y] = "."
                        return self, self.notice, sq_to_move, pl
                    else:
                        self.notice = f"The {sq_to_move.name} you just picked up was voided because your inventory was full!"
                        self.position[new_x][new_y] = "."
                        return self, self.notice, None, pl
                else:
                    if len(self.player.items) < 32:
                        self.player.items.append(sq_to_move)
                        self.position[new_x][new_y] = "."
                        return self, self.notice, sq_to_move, pl
                    else:
                        self.notice = f"The {"weapon" if isinstance(sq_to_move, Weapon) else "armor"} you just picked up was voided because your inventory was full!"
                        self.position[new_x][new_y] = "."
                        return self, self.notice, None, pl
            elif isinstance(sq_to_move, Enemy):
                end_hp = sq_to_move.fight(self.player)
                
                if end_hp is None: return self, "Invalid fight", None, pl
                else:
                    if end_hp < 0:
                        self.notice = "You died!"
                        return self, self.notice, None, pl
                    else:
                        exp_to_add = round((10 if end_hp < self.player.max_hp() else 5) * _random(0.75, 1.5) * math.sqrt(self.level))
                        starting_level = self.player.level
                        self.player = self.player.add_exp(exp_to_add)
                        self.player.hp = end_hp
                        if self.player.level > starting_level:
                            self.notice = f"You gained {exp_to_add} exp! You levelled up from {starting_level} -> {self.player.level}! (Fully healed)"
                            self.player.hp = self.player.max_hp()
                        else:
                            self.notice = f"You gained {exp_to_add} exp!"
                        self.position[new_x][new_y] = "."
        else:
            self.notice = "You can't walk outside the map!"
                
        return self, self.notice, None, pl