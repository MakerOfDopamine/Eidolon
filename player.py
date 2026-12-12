from __future__ import annotations
import math
import random
import json
from util import _random, _chance
from typing import Callable
from dataclasses import dataclass, field, asdict

@dataclass
class Item:
    on_use: Callable[[Item, Player], None]
    def __init__(self, category: str = "MISSING", use: Callable[[Item, Player], None] = lambda x, y: None) -> None:
        self.category = category
        self.count = None
        self.on_use = use
    
    def amount(self, am: int):
        self.count = am
    
class Armor:
    def __init__(self, level: int, item_type: int) -> None:
        self.level = level
        self.type = item_type
        # STR, DEX, CON, INT, WIS, CHA
        self.bonuses_stats = [0, 0, 0, 0, 0, 0]
        
        self.bonuses_base = {
            "defense": 0,
            "health": 0
        }
        
        self.bonuses_extra = []
        self.roll_base_stats()
        self.roll_bonus_stats()
    
    def roll_base_stats(self) -> None:
        sp_available = math.log(self.level + 1) / math.log(1.5)
        if sp_available < 100:
            for _ in range(math.floor(sp_available) + (1 if _chance(sp_available % 1) else 0)):
                self.bonuses_stats[random.randint(0, 5)] += 1
        else:
            remaining = math.floor(sp_available) + (1 if _chance(sp_available % 1) else 0)
            for i in range(5):
                c = random.binomialvariate(remaining, 1 / (6-i))
                self.bonuses_stats[i] = c
                remaining -= c
            self.bonuses_stats[5] = remaining

    def roll_bonus_stats(self) -> None:
        self.bonuses_base["defense"] = round(self.level ** 1.1 * _random(0.7, 1.4))
        self.bonuses_base["health"] = round(self.level ** 1.15 * 5 * _random(0.7, 1.4))

class Weapon:
    def __init__(self, level: int) -> None:
        self.level = level
        # STR, DEX, CON, INT, WIS, CHA
        self.bonuses_stats = [0, 0, 0, 0, 0, 0]
        
        self.bonuses_base = {
            "attack": 0,
            "strength": 0
        }
        
        self.bonuses_extra = []
        self.roll_base_stats()
        self.roll_bonus_stats()
    
    def roll_base_stats(self) -> None:
        sp_available = math.log(self.level + 1) / math.log(1.5)
        if sp_available < 100:
            for _ in range(math.floor(sp_available) + (1 if _chance(sp_available % 1) else 0)):
                self.bonuses_stats[random.randint(0, 5)] += 1
        else:
            remaining = math.floor(sp_available) + (1 if _chance(sp_available % 1) else 0)
            for i in range(5):
                c = random.binomialvariate(remaining, 1 / (6-i))
                self.bonuses_stats[i] = c
                remaining -= c
            self.bonuses_stats[5] = remaining
    
    def roll_bonus_stats(self) -> None:
        self.bonuses_base["attack"] = round(self.level ** 1.15 * 5 * _random(0.7, 1.4))
        self.bonuses_base["strength"] = round(self.level ** 1.1 * _random(0.7, 1.4))

@dataclass
class Player:
    name: str
    pid: int
    hp: int = 100
    gold: int = 0
    xp: int = 0
    level: int = 1
    stats_base: list[int] = field(default_factory=list)
    equipment: list[Armor | Weapon | Item | None] = field(default_factory=list)
    new: bool = False
    
    def __post_init__(self) -> None:
        if self.new: self.roll_stats_base()
    
    def roll_stats_base(self, point_override: int | None = None) -> None:
        self.stats_base = [0, 0, 0, 0, 0, 0]
        self.points = point_override if point_override else 72 + math.ceil(math.log(self.level) / math.log(1.5))

        if self.points < 500:
            self.stats_base = [8, 8, 8, 8, 8, 8]
            remaining = self.points - 48
            if remaining < 0:
                print("[player] ROLLING A CHARACTER WITH LESS BASE POINTS THAN 48!")
                print("[player] Actual rolled value:", point_override)
            while remaining > 0:
                chosen = random.randint(0, 5)
                if self.stats_base[chosen] < 18 or sum(self.stats_base) >= (18 * 6):
                    self.stats_base[chosen] += 1
                    remaining -= 1
        else:
            remaining = self.points
            for i in range(5):
                c = random.binomialvariate(remaining, 1 / (6-i))
                self.stats_base[i] = c
                remaining -= c
            self.stats_base[5] = remaining
        
        self.new = False
    
    @classmethod
    def from_dict(cls, d):
        return cls(
            name=d["name"],
            pid=int(d["pid"]),
            hp=int(d["hp"]),
            gold=int(d["gold"]),
            level=d["level"],
            stats_base=d["stats_base"],
            equipment=d["equipment"]
        )

ITEMS_GLOBAL = {
    "Empty": Item("MISSING")
}

def _get_reward_slots(player: Player) -> int:
    # TODO add more slots later
    return 3

def _random_item(player: Player) -> Item:
    return Item()

def _random_equipment(player: Player) -> Armor | Weapon:
    equip_type_no = random.randint(1, 5)
    match equip_type_no:
        case 1:
            equip_type = "Helmet"
        case 2:
            equip_type = "Chestplate"
        case 3:
            equip_type = "Leggings"
        case 4:
            equip_type = "Boots"
        case 5:
            equip_type = "Weapon"
    
    if equip_type == "Weapon":
        return Weapon(1)
    return Armor(1, equip_type_no)

# TODO make this not ass
def generate_rewards(player: Player, scale: int = 1) -> list[dict[str, str | float]]:
    rewards = []
    reward_slots = _get_reward_slots(player)
    
    for i in range(reward_slots):
        reward_type = random.random()
        
        if reward_type < 0.60:
            rewards.append({"type": "gold", "amount": round(scale * _random(0.7, 1.3) * 6 * (player.level * _random(0.9, 1.1) + _random(-2, 2)) ** 2)})
        elif reward_type < 0.90:
            rewards.append({"type": "item", "item": _random_item(player)})
        else:
            rewards.append({"type": "equipment", "item": _random_equipment(player)})
    
    return rewards