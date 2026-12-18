from __future__ import annotations
import math
import random
import time
import json
from util import _random, _chance
from dataclasses import dataclass, field, asdict

@dataclass
class Item:
    name: str = "MISSING"
    category: str = "MISSING"
    count: int = 0
    
    def amount(self, am: int) -> Item:
        self.count = am
        return self

    def less(self, am: int) -> Item | None:
        self.count -= am
        if self.count <= 0:
            return None
        return self
    
    @classmethod
    def from_dict(cls, d):
        print(d)
        return cls(
            name=d["name"],
            category=d["category"],
            count=int(d["count"])
        )
    
@dataclass
class Armor:
    level: int
    type: int
    bonuses_stats: list[int] = field(default_factory=list)
    bonuses_base: dict[str, int] = field(default_factory=dict)
    bonuses_extra: list[tuple[str, int | float]] = field(default_factory=list)
    new: bool = True
    
    def __post_init__(self) -> None:
        print("[ARMOR] Post initialization bonuses:")
        print(self.bonuses_stats)
        print(self.bonuses_base)
        if self.new:
            # STR, DEX, CON, INT, WIS, CHA
            self.bonuses_stats = [0, 0, 0, 0, 0, 0]
            
            self.bonuses_base = {
                "defense": 0,
                "health": 0
            }
            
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
    
    @classmethod
    def from_dict(cls, d):
        return cls(
            level=int(d["level"]),
            type=int(d["type"]),
            bonuses_stats=d["bonuses_stats"],
            bonuses_base=d["bonuses_base"],
            bonuses_extra=d["bonuses_extra"],
            new=False 
        )

@dataclass
class Weapon:
    level: int
    bonuses_stats: list[int] = field(default_factory=list)
    bonuses_base: dict[str, int] = field(default_factory=dict)
    bonuses_extra: list[tuple[str, int | float]] = field(default_factory=list)
    new: bool = True
    
    def __post_init__(self) -> None:
        # STR, DEX, CON, INT, WIS, CHA
        print("[WEAPON] Post initialization bonuses:")
        print(self.bonuses_stats)
        print(self.bonuses_base)
        if self.new:
            self.bonuses_stats = [0, 0, 0, 0, 0, 0]
            self.bonuses_base = {
                "attack": 0,
                "strength": 0
            }
        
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
    
    @classmethod
    def from_dict(cls, d):
        return cls(
            level=int(d["level"]),
            bonuses_stats=d["bonuses_stats"],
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
                        item_name = ["Helmet", "Chestplate", "Leggings", "Greaves"][item_to_add.type]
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
    stats_base: list[int] = field(default_factory=list)
    equipment: list[Armor | None] = field(default_factory=list)
    weapon: Weapon | None = None
    items: list[Armor | Weapon | Item | None] = field(default_factory=list)
    campaigns: list[Campaign] = field(default_factory=list)
    new: bool = True
     
    def __post_init__(self) -> None:
        self.equipment = [None, None, None, None]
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
    
    def add_campaign(self, campaign: Campaign) -> bool:
        """
        Adds a campaign to this player. Returns True if it succeeded.
        """
        
        # TODO wire up a proper maximum
        if (len(self.campaigns) >= 3):
            return False
        
        self.campaigns.append(campaign)
        return True
    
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
        return cls(
            name=d["name"],
            pid=int(d["pid"]),
            hp=int(d["hp"]),
            gold=int(d["gold"]),
            level=d["level"],
            stats_base=d["stats_base"],
            equipment=[None if i is None else Armor.from_dict(i) for i in d["equipment"]],
            weapon=(None if d["weapon"] is None else Weapon.from_dict(d["weapon"])),
            items=[None if i is None else Player.fix(i) for i in d["items"]],
            campaigns=[Campaign.from_dict(i) for i in d["campaigns"]],
            new=False
        )