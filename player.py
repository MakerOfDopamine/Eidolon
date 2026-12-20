from __future__ import annotations
from typing import Any
import math
import random
import time
import json
from util import _random, _chance
from dataclasses import dataclass, field, asdict
from items import *
    
@dataclass
class Armor:
    level: int
    type: int
    bonuses_base: dict[str, int] = field(default_factory=dict)
    bonuses_extra: list[tuple[str, int | float]] = field(default_factory=list)
    new: bool = True
    
    def __post_init__(self) -> None:
        print("[ARMOR] Post initialization bonuses:")
        print(self.bonuses_base)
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
            bonuses_base=d["bonuses_base"],
            bonuses_extra=d["bonuses_extra"],
            new=False 
        )

@dataclass
class Weapon:
    level: int
    bonuses_base: dict[str, int] = field(default_factory=dict)
    bonuses_extra: list[tuple[str, int | float]] = field(default_factory=list)
    new: bool = True
    
    def __post_init__(self) -> None:
        # STR, DEX, CON, INT, WIS, CHA
        print("[WEAPON] Post initialization bonuses:")
        print(self.bonuses_base)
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
            bonuses_base=d["bonuses_base"],
            bonuses_extra=d["bonuses_extra"],
            new=False
        )
        
def _fix_rewards_dict(d: list[dict]) -> list[dict[str, float | str | Item | Armor | Weapon]]:
    fixed_list: list[dict[str, float | str | Item | Armor | Weapon]] = []
    for i in d:
        # TODO make the check not rely on try-except
        try:
            reward_type = i["type"]
            match reward_type:
                case "gold":
                    reward_value = float(i["amount"])
                case "item":
                    reward_value = Item.from_dict(i["item"])
                case "equipment":
                    try:
                        reward_value = Armor.from_dict(i["item"])
                    except:
                        try:
                            reward_value = Weapon.from_dict(i["item"])
                        except:
                            raise Exception("Equipment from_dict failed")
            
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
                    if amt_curr_items >= 32: # TODO change this to be a differing value based on strength
                        voided.append(f"Your {item_to_add.name} has been voided!")
                    else:
                        player.items.append(item_to_add)
                case "equipment":
                    assert isinstance(i["item"], Weapon) or isinstance(i["item"], Armor), "item given is not an Item"
                    item_to_add = i['item']
                    # TODO somehow avoid type checking twice?
                    if isinstance(item_to_add, Weapon):
                        item_name = "Weapon"
                    else:
                        print(type(item_to_add), item_to_add.type)
                        item_name = ["wtf", "Helmet", "Chestplate", "Leggings", "Greaves"][item_to_add.type]
                    amt_curr_items = len(player.items)
                    print(amt_curr_items)
                    if amt_curr_items >= 32: # TODO change this to be a differing value based on strength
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
        base_mhp += 5 * self.level
        
        for i in self.equipment:
            if i is not None:
                base_mhp += i.bonuses_base["health"]
        
        return base_mhp
    
    @classmethod
    def fix(cls, d):
        if "name" in d:
            return Item.from_dict(d)
        elif "type" in d:
            return Armor.from_dict(d)
        elif "bonuses_stats" in d:
            return Weapon.from_dict(d)
        else:
            print("Player from dict,", d)
            raise ValueError(f"Incorrect class, {type(d)}")
    
    @classmethod
    def from_dict(cls, d):
        if "version" not in d:
            d["version"] = "v1"
            
        return cls(
            name=d["name"],
            pid=int(d["pid"]),
            hp=int(d["hp"]),
            gold=int(d["gold"]),
            level=d["level"],
            version=d["version"],
            equipment=[None if i is None else Armor.from_dict(i) for i in d["equipment"]],
            weapon=(None if d["weapon"] is None else Weapon.from_dict(d["weapon"])),
            items=[None if i is None else Player.fix(i) for i in d["items"]],
            campaigns=[Campaign.from_dict(i) for i in d["campaigns"]],
            new=False
        )

class Enemy:
    def __init__(self, level: int = 1) -> None:
        # TODO balance these numbers
        self.strength = 1 + level
        self.armor = math.floor(math.sqrt(level - 3))
        self.hp = 5 + (1 + 0.1 * level) * _random(5, 7)
    
    def fight(self, pl: Player) -> Player | None:
        hp_a = pl.hp
        hp_b = self.hp
        
        str_pl = pl.attack()
        def_pl = pl.armor()
        
        if pl.attack() < self.armor:
            return None
        
        while hp_a > 0 and hp_b > 0:
            hp_a -= self.strength - def_pl
            hp_b -= str_pl - self.armor
        
        pl.hp = hp_a
        return pl
        
class Dungeon:
    def __init__(self, pl: Player) -> None:
        # TODO make the dungeon better
        # also me when i have to Any
        self.position: list[list[Any]] = [[None for _ in range(5)] for _ in range(5)]
        self.player = pl
    
    def generate_position(self) -> None:
        for i in range(5):
            for j in range(5):
                tile = random.random()
                if tile < 0.05:
                    match random.randint(1, 3):
                        case 0:
                            self.position[i][j] = ITEMS_GLOBAL[random.choice([i for i in ITEMS_GLOBAL])].amount(random.randint(1, math.floor(math.sqrt(self.player.level))))
                        case 1:
                            self.position[i][j] = Armor(max(self.player.level + random.randint(-2, 2), 1), random.randint(1, 4))
                        case 2:
                            self.position[i][j] = Weapon(max(self.player.level + random.randint(-2, 2), 1))
                elif tile < 0.25:
                    self.position[i][j] = "#"
                elif tile < 0.4:
                    self.position[i][j] = Enemy(self.player.level)
                else:
                    self.position[i][j] = "."
        
        