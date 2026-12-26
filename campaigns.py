import random
import player
import importlib
from items import ITEMS_GLOBAL
from util import _random

Item = player.Item
Armor = player.Armor
Weapon = player.Weapon
Campaign = player.Campaign
Player = player.Player

def _format_campaign_reward_entry(re: dict[str, float | str | player.Item | player.Armor | player.Weapon]):
    assert "type" in re, "broken campaign"
    match re["type"]:
        case "gold":
            return f"> :coin: {re["amount"]} gold"
        case "item":
            assert isinstance(re["item"], player.Item)
            # TODO customize the emojis by item type
            return f"> :package: {re["item"].name} x {re["item"].count}"
        case "equipment":
            if isinstance(re["item"], player.Weapon):
                return f"> :crossed_swords: {player.get_equip_format(re["item"])}"
            elif isinstance(re["item"], player.Armor):
                return f"> :shield: {player.get_equip_format(re["item"])}"
            else:
                print("wtf", "_format_campaign_reward_entry", re["item"])
                print(type(re["item"]))
                return f"> :question: some sort of mystical object that the code doesn't know"

def _format_campaign_short(c: player.Campaign, short: bool = False) -> str:
    if c.start_time is not None:
        return (
            f"Started <t:{int(c.start_time)}:R>, finishing <t:{int(c.start_time + 3600 * c.duration)}:R>" +
            ("" if short else f"\n{_format_campaign_reward_entry(c.rewards[0])}\n") +
            ("" if short else f"{_format_campaign_reward_entry(c.rewards[1])}\n") +
            ("" if short else f"{_format_campaign_reward_entry(c.rewards[2])}")
        )
    else:
        # TODO make this work with more than 3 campaign rewards
        return (
            f"Not started yet" +
            ("" if short else f"\n{_format_campaign_reward_entry(c.rewards[0])}\n") +
            ("" if short else f"{_format_campaign_reward_entry(c.rewards[1])}\n") +
            ("" if short else f"{_format_campaign_reward_entry(c.rewards[2])}")
        )

def _format_campaign_slot(player: player.Player, short: bool = False):
    count = len(player.campaigns) 
    max_count = 3 # TODO change this!!!!!
    
    if count > 4:
        first_line = player.campaigns[0]
        second_line = player.campaigns[1]
        last_line = player.campaigns[-1]
        print("[CAMPAIGN FORMAT]: list of campaigns: ", player.campaigns)
        
        return (
            f"### {count} / {max_count} ongoing campaigns:{"" if short else "\n"}"
            f"Campaign 1:{" Finished!" if first_line.is_done() else ""}\n"
            f"{" " if short else "> "}{_format_campaign_short(first_line, short)}\n"
            f"Campaign 2:{" Finished!" if second_line.is_done() else ""}\n"
            f"{" " if short else "> "}{_format_campaign_short(second_line, short)}\n"
            "...\n"
            f"Campaign {count}:{" Finished!" if last_line.is_done() else ""}\n"
            f"{" " if short else "> "}{_format_campaign_short(last_line, short)}"
        )
    else:
        campaign_slot_string = f"### {count} / {max_count} ongoing campaigns: \n"
        print("Formatting campaign slots", "short" if short else "long")
        for i, c in enumerate(player.campaigns):
            print(i, c)
            campaign_slot_string += f"Campaign {i + 1}:{" Finished!" if c.is_done() else ""}{"" if short else "\n"}"
            campaign_slot_string += f"{" " if short else "> "}{_format_campaign_short(c, short)}\n"
    
        print(campaign_slot_string)
        return campaign_slot_string

def _get_reward_slots(player: player.Player) -> int:
    # TODO add more slots later
    return 3

def _random_item(player: player.Player) -> player.Item:
    # TODO make the item generation better
    return ITEMS_GLOBAL[random.choice([i for i in ITEMS_GLOBAL if i != "Empty"])].amount(1)

def _random_equipment(player: player.Player) -> player.Armor | player.Weapon:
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
        return Weapon(1, "")
    return Armor(1, equip_type_no, "")

# TODO make campaigns not balanced like ass
def random_campaign(pl: player.Player, scale: int = 1, length: float = 1.0) -> player.Campaign:
    rewards: list[dict[str, float | str | player.Item | player.Armor | player.Weapon]] = []
    reward_slots = _get_reward_slots(pl)
    
    for i in range(reward_slots):
        reward_type = random.random()
        
        if reward_type < 0.60:
            rewards.append({"type": "gold", "amount": max(1, round(scale * _random(0.7, 1.3) * 2.5 * (pl.level * _random(0.9, 1.1) + _random(0, 2)) ** 2))})
        elif reward_type < 0.90:
            rewards.append({"type": "item", "item": _random_item(pl)})
        else:
            rewards.append({"type": "equipment", "item": _random_equipment(pl)})
    
    return Campaign(
        level=pl.level, 
        start_time=None, 
        duration=length, 
        rewards=rewards
    )

def reload():
    global Item, Armor, Weapon, Player, Campaign
    importlib.reload(player) 
    
    Item = player.Item
    Armor = player.Armor
    Weapon = player.Weapon
    Campaign = player.Campaign
    Player = player.Player