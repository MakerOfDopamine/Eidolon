from __future__ import annotations
from dataclasses import dataclass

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

    def more(self, am: int) -> Item | None:
        self.count += am
        return self
    
    @classmethod
    def from_dict(cls, d):
        print(d)
        return cls(
            name=d["name"],
            category=d["category"],
            count=int(d["count"])
        )

ITEMS_GLOBAL = {
    "Empty": Item("Empty"),
    "Beer Bottle": Item("Beer Bottle", "Junk"),
    "Pebble": Item("Pebble", "Junk"),
    "Chest of Gold": Item("Chest of Gold", "Treasure")
}

DESCRIPTIONS = {
    "Empty": "This item is broken!", # TODO add error message
    "Beer Bottle": "An old beer bottle that someone drank. Eugh...",
    "Pebble": "A shiny pebble that you've picked up.",
    "Chest of Gold": "A whole chest of golden coins! You're rich!",
    "Plastic Bottle": "An empty plastic bottle. Probably worth like 10c.",
    "Piece of Metal": "Nobody knows what metal this is.",
    "Banana": "A... banana? Who knows if it's still safe to eat. \n\n Consume this to gain +10 EXP."
}

ITEM_FLAGS = {
    "Empty": ["empty"],
    "Beer Bottle": [],
    "Pebble": [],
    "Chest of Gold": ["use"],
    "Plastic Bottle": [],
    "Piece of Metal": [],
    "Banana": ["use"]
}

def _chest_of_gold(player):
    player.gold += 50
    return player

def _banana(player):
    player.exp += 10
    return player

ITEM_USE = {
    "Empty": None,
    "Beer Bottle": None,
    "Pebble": None,
    "Chest of Gold": _chest_of_gold,
    "Plastic Bottle": None,
    "Piece of Metal": None,
    "Banana": _banana
}