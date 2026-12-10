import math
import random
import json
from dataclasses import dataclass, field, asdict

@dataclass
class Item:
    def __init__(self) -> None:
        pass
    
class Armor:
    def __init__(self, level: int) -> None:
        self.level = level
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
        sp_available = 0

    def roll_bonus_stats(self) -> None:
        pass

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
        sp_available = 0
    
    def roll_bonus_stats(self) -> None:
        pass

@dataclass
class Player:
    name: str
    pid: int
    hp: int = 100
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
            level=d["level"],
            stats_base=d["stats_base"],
            equipment=d["equipment"]
        )