from player import Item

ITEMS_GLOBAL = {
    "Empty": Item("MISSING"),
    "Beer Bottle": Item("Beer Bottle", "Junk"),
    "Pebble": Item("Pebble", "Junk"),
    "Chest of Gold": Item("Chest of Gold", "Treasure")
}

DESCRIPTIONS = {
    "Empty": "This item is broken!", # TODO add error message
    "Beer Bottle": "An old beer bottle that someone drank. Eugh...",
    "Pebble": "A shiny pebble that you've picked up.",
    "Chest of Gold": "A whole chest of golden coins! You're rich!"
}

ITEM_FLAGS = {
    "Empty": ["empty"],
    "Beer Bottle": [],
    "Pebble": [],
    "Chest of Gold": ["use"]    
}

def _chest_of_gold(player):
    player.gold += 50
    return player

ITEM_USE = {
    "Empty": None,
    "Beer Bottle": None,
    "Pebble": None,
    "Chest of Gold": _chest_of_gold
}