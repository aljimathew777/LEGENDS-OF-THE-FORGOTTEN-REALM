"""Legends of the Forgotten Realm - Command-Line Turn-Based RPG in Python."""

import json
import os
import random
import time

SAVE_FILE = "forgotten_realm_save.json"
MAX_LEVEL = 100

RARITY_ORDER = [
    "Common",
    "Uncommon",
    "Rare",
    "Super Rare",
    "Epic",
    "Mythical",
    "Legendary",
]

RARITY_RANK = {name: idx for idx, name in enumerate(RARITY_ORDER)}

DROP_CHANCES = [
    ("Common", 50.0),
    ("Uncommon", 25.0),
    ("Rare", 15.0),
    ("Super Rare", 6.0),
    ("Epic", 3.0),
    ("Mythical", 0.9),
    ("Legendary", 0.1),
]

WEAPON_RANKS = {
    "Common": {"color": "White", "damage_mult": 1.0, "crit_bonus": 0.0, "price_mult": 1.0},
    "Uncommon": {"color": "Green", "damage_mult": 1.1, "crit_bonus": 2.0, "price_mult": 1.5},
    "Rare": {"color": "Blue", "damage_mult": 1.3, "crit_bonus": 5.0, "price_mult": 2.5},
    "Super Rare": {"color": "Purple", "damage_mult": 1.5, "crit_bonus": 8.0, "price_mult": 4.0},
    "Epic": {"color": "Orange", "damage_mult": 1.8, "crit_bonus": 12.0, "price_mult": 6.5},
    "Mythical": {"color": "Red", "damage_mult": 2.2, "crit_bonus": 18.0, "price_mult": 10.0},
    "Legendary": {"color": "Gold", "damage_mult": 2.8, "crit_bonus": 25.0, "price_mult": 16.0},
}

ARMOR_RANKS = {
    "Common": {"defense_mult": 1.0, "hp_bonus": 15, "mana_bonus": 5, "crit_resist": 0.0, "price_mult": 1.0},
    "Uncommon": {"defense_mult": 1.15, "hp_bonus": 35, "mana_bonus": 15, "crit_resist": 2.0, "price_mult": 1.5},
    "Rare": {"defense_mult": 1.35, "hp_bonus": 65, "mana_bonus": 30, "crit_resist": 5.0, "price_mult": 2.5},
    "Super Rare": {"defense_mult": 1.6, "hp_bonus": 110, "mana_bonus": 50, "crit_resist": 8.0, "price_mult": 4.0},
    "Epic": {"defense_mult": 1.9, "hp_bonus": 170, "mana_bonus": 80, "crit_resist": 12.0, "price_mult": 6.5},
    "Mythical": {"defense_mult": 2.3, "hp_bonus": 250, "mana_bonus": 120, "crit_resist": 17.0, "price_mult": 10.0},
    "Legendary": {"defense_mult": 2.8, "hp_bonus": 360, "mana_bonus": 180, "crit_resist": 25.0, "price_mult": 16.0},
}

CLASS_DATA = {
    "Warrior": {
        "hp": 150,
        "mana": 45,
        "attack": 20,
        "defense": 14,
        "crit_chance": 8.0,
        "crit_damage": 1.75,
        "skills": [
            {"name": "Slash", "unlock_level": 1, "mana": 8, "power": 1.5, "effect": "damage"},
            {"name": "Shield Bash", "unlock_level": 5, "mana": 14, "power": 1.7, "effect": "stun"},
            {"name": "Rage", "unlock_level": 10, "mana": 20, "power": 1.4, "effect": "rage"},
            {"name": "Earthquake", "unlock_level": 15, "mana": 30, "power": 2.4, "effect": "damage"},
        ],
    },
    "Mage": {
        "hp": 105,
        "mana": 140,
        "attack": 24,
        "defense": 7,
        "crit_chance": 14.0,
        "crit_damage": 1.9,
        "skills": [
            {"name": "Fireball", "unlock_level": 1, "mana": 15, "power": 1.7, "effect": "damage"},
            {"name": "Ice Blast", "unlock_level": 5, "mana": 22, "power": 1.9, "effect": "weaken"},
            {"name": "Thunder Strike", "unlock_level": 10, "mana": 32, "power": 2.3, "effect": "damage"},
            {"name": "Meteor", "unlock_level": 15, "mana": 48, "power": 3.0, "effect": "damage"},
        ],
    },
    "Archer": {
        "hp": 120,
        "mana": 85,
        "attack": 19,
        "defense": 10,
        "crit_chance": 22.0,
        "crit_damage": 2.0,
        "skills": [
            {"name": "Multi Shot", "unlock_level": 1, "mana": 12, "power": 1.6, "effect": "damage"},
            {"name": "Poison Arrow", "unlock_level": 5, "mana": 18, "power": 1.5, "effect": "poison"},
            {"name": "Explosive Arrow", "unlock_level": 10, "mana": 26, "power": 2.2, "effect": "damage"},
            {"name": "Sniper Shot", "unlock_level": 15, "mana": 36, "power": 2.9, "effect": "crit"},
        ],
    },
    "Assassin": {
        "hp": 100,
        "mana": 90,
        "attack": 23,
        "defense": 7,
        "crit_chance": 30.0,
        "crit_damage": 2.2,
        "skills": [
            {"name": "Backstab", "unlock_level": 1, "mana": 12, "power": 1.8, "effect": "crit"},
            {"name": "Smoke Bomb", "unlock_level": 5, "mana": 16, "power": 1.3, "effect": "evade"},
            {"name": "Shadow Strike", "unlock_level": 10, "mana": 25, "power": 2.3, "effect": "damage"},
            {"name": "Instant Kill", "unlock_level": 15, "mana": 45, "power": 2.5, "effect": "execute"},
        ],
    },
}


def init_weapons():
    """Create 21 weapons across all 7 rarity tiers."""
    entries = [
        ("Wooden Sword", "Common", 8, 25, 1),
        ("Rusty Axe", "Common", 10, 30, 1),
        ("Training Bow", "Common", 7, 25, 1),
        ("Forest Blade", "Uncommon", 14, 65, 5),
        ("Iron Spear", "Uncommon", 16, 75, 8),
        ("Scout Bow", "Uncommon", 15, 70, 6),
        ("Iron Sword", "Rare", 24, 150, 12),
        ("Steel Axe", "Rare", 27, 170, 15),
        ("Long Bow", "Rare", 25, 160, 14),
        ("Crystal Blade", "Super Rare", 38, 320, 22),
        ("Shadow Dagger", "Super Rare", 40, 340, 25),
        ("Lightning Bow", "Super Rare", 39, 330, 24),
        ("Flame Sword", "Epic", 56, 650, 38),
        ("Ice Spear", "Epic", 58, 680, 42),
        ("Thunder Hammer", "Epic", 62, 720, 48),
        ("Phoenix Blade", "Mythical", 82, 1300, 62),
        ("Demon Slayer", "Mythical", 88, 1450, 70),
        ("Celestial Staff", "Mythical", 85, 1380, 66),
        ("Dragon King's Sword", "Legendary", 115, 2600, 82),
        ("Blade of Eternity", "Legendary", 122, 2800, 90),
        ("Bow of the Gods", "Legendary", 120, 2750, 88),
    ]
    catalog = {}
    for name, rank, base_dmg, base_price, req_lvl in entries:
        r_info = WEAPON_RANKS[rank]
        catalog[name] = {
            "name": name,
            "type": "weapon",
            "rank": rank,
            "color": r_info["color"],
            "damage": int(round(base_dmg * r_info["damage_mult"])),
            "crit_bonus": r_info["crit_bonus"],
            "price": int(round(base_price * r_info["price_mult"])),
            "req_level": req_lvl,
        }
    return catalog


def init_armors():
    """Create 14 armor sets across rarity tiers."""
    entries = [
        ("Cloth Tunic", "Common", 4, 30, 1),
        ("Leather Jerkin", "Common", 6, 40, 3),
        ("Traveler Cloak", "Uncommon", 9, 75, 8),
        ("Chainmail Vest", "Rare", 14, 160, 15),
        ("Warden Plate", "Rare", 17, 190, 20),
        ("Shadow Garb", "Super Rare", 24, 350, 28),
        ("Runed Cuirass", "Super Rare", 28, 400, 35),
        ("Dragonscale Mail", "Epic", 40, 720, 45),
        ("Arcane Robes", "Epic", 36, 700, 48),
        ("Frostforged Plate", "Mythical", 56, 1400, 62),
        ("Voidwalker Mantle", "Mythical", 52, 1350, 70),
        ("Aegis of Eldoria", "Legendary", 75, 2700, 82),
        ("Crownforged Regalia", "Legendary", 72, 2650, 88),
        ("Celestial Sovereign Mail", "Legendary", 82, 3000, 95),
    ]
    catalog = {}
    for name, rank, base_def, base_price, req_lvl in entries:
        r_info = ARMOR_RANKS[rank]
        catalog[name] = {
            "name": name,
            "type": "armor",
            "rank": rank,
            "defense": int(round(base_def * r_info["defense_mult"])),
            "hp_bonus": r_info["hp_bonus"],
            "mana_bonus": r_info["mana_bonus"],
            "crit_resist": r_info["crit_resist"],
            "price": int(round(base_price * r_info["price_mult"])),
            "req_level": req_lvl,
        }
    return catalog


def init_potions():
    """Create 16 potions across health, mana, mixed, and buff types."""
    return {
        "Small Health Potion": {"name": "Small Health Potion", "type": "potion", "category": "health", "hp": 50, "price": 20},
        "Medium Health Potion": {"name": "Medium Health Potion", "type": "potion", "category": "health", "hp": 100, "price": 45},
        "Large Health Potion": {"name": "Large Health Potion", "type": "potion", "category": "health", "hp": 250, "price": 110},
        "Giant Health Potion": {"name": "Giant Health Potion", "type": "potion", "category": "health", "hp": 500, "price": 220},
        "Ultimate Health Potion": {"name": "Ultimate Health Potion", "type": "potion", "category": "health", "hp": "full", "price": 450},
        "Small Mana Potion": {"name": "Small Mana Potion", "type": "potion", "category": "mana", "mana": 30, "price": 20},
        "Medium Mana Potion": {"name": "Medium Mana Potion", "type": "potion", "category": "mana", "mana": 75, "price": 45},
        "Large Mana Potion": {"name": "Large Mana Potion", "type": "potion", "category": "mana", "mana": 150, "price": 110},
        "Giant Mana Potion": {"name": "Giant Mana Potion", "type": "potion", "category": "mana", "mana": 300, "price": 220},
        "Ultimate Mana Potion": {"name": "Ultimate Mana Potion", "type": "potion", "category": "mana", "mana": "full", "price": 450},
        "Minor Elixir": {"name": "Minor Elixir", "type": "potion", "category": "mixed", "hp": 80, "mana": 50, "price": 65},
        "Greater Elixir": {"name": "Greater Elixir", "type": "potion", "category": "mixed", "hp": 220, "mana": 140, "price": 160},
        "Supreme Elixir": {"name": "Supreme Elixir", "type": "potion", "category": "mixed", "hp": "full", "mana": "full", "price": 650},
        "Berserker Brew": {"name": "Berserker Brew", "type": "potion", "category": "buff", "stat": "attack", "amount": 15, "turns": 3, "price": 90},
        "StoneSkin Tonic": {"name": "StoneSkin Tonic", "type": "potion", "category": "buff", "stat": "defense", "amount": 12, "turns": 3, "price": 90},
        "EagleEye Draught": {"name": "EagleEye Draught", "type": "potion", "category": "buff", "stat": "crit", "amount": 15.0, "turns": 3, "price": 100},
    }


WEAPONS = init_weapons()
ARMORS = init_armors()
POTIONS = init_potions()

REGIONS = [
    {"id": 1, "name": "Village", "min_lvl": 1, "max_lvl": 10, "boss_lvl": 10, "boss": "Goblin King", "enemies": ["Goblin", "Wolf", "Slime", "Zombie", "Skeleton"]},
    {"id": 2, "name": "Forest", "min_lvl": 11, "max_lvl": 20, "boss_lvl": 20, "boss": "Forest Guardian", "enemies": ["Orc", "Bandit", "Troll", "Dark Archer", "Giant Spider"]},
    {"id": 3, "name": "Cave", "min_lvl": 21, "max_lvl": 30, "boss_lvl": 30, "boss": "Ancient Golem", "enemies": ["Vampire", "Werewolf", "Necromancer", "Ice Golem", "Fire Demon"]},
    {"id": 4, "name": "Desert", "min_lvl": 31, "max_lvl": 40, "boss_lvl": 40, "boss": "Vampire Lord", "enemies": ["Dune Stalker", "Sand Wraith", "Scorched Wyrm"]},
    {"id": 5, "name": "Ruins", "min_lvl": 41, "max_lvl": 50, "boss_lvl": 50, "boss": "Dragon Rider", "enemies": ["Cursed Sentinel", "Stone Automaton", "Ruins Stalker"]},
    {"id": 6, "name": "Castle", "min_lvl": 51, "max_lvl": 60, "boss_lvl": 60, "boss": "Demon General", "enemies": ["Crimson Knight", "Castle Specter", "Dark Paladin"]},
    {"id": 7, "name": "Volcano", "min_lvl": 61, "max_lvl": 70, "boss_lvl": 70, "boss": "Ice Titan", "enemies": ["Magma Fiend", "Cinder Drake", "Ash Elemental"]},
    {"id": 8, "name": "Frozen Mountain", "min_lvl": 71, "max_lvl": 80, "boss_lvl": 80, "boss": "Shadow Emperor", "enemies": ["Frost Stalker", "Yeti", "Glacier Wyvern"]},
    {"id": 9, "name": "Sky Temple", "min_lvl": 81, "max_lvl": 90, "boss_lvl": 90, "boss": "Celestial Dragon", "enemies": ["Storm Harpy", "Sky Sentinel", "Tempest Drake"]},
    {"id": 10, "name": "Demon Realm", "min_lvl": 91, "max_lvl": 100, "boss_lvl": 100, "boss": "Ancient Demon King", "enemies": ["Abyssal Hound", "Hellfire Knight", "Void Horror"]},
]


def prompt_int(message, min_val, max_val, allow_empty=False):
    """Safely read an integer within [min_val, max_val] without crashing."""
    while True:
        raw = input(message).strip()
        if allow_empty and raw == "":
            return None
        if not raw:
            print("Input cannot be empty. Please enter a valid number.")
            continue
        try:
            val = int(raw)
        except ValueError:
            print(f"Invalid input. Please enter a number between {min_val} and {max_val}.")
            continue
        if val < min_val or val > max_val:
            print(f"Out of range. Please choose between {min_val} and {max_val}.")
            continue
        return val


def get_current_level_cap(player):
    """Return current level cap; boss every 10 levels blocks progression beyond cap."""
    highest_unlocked = max(player["unlocked_regions"])
    reg = REGIONS[highest_unlocked - 1]
    if reg["boss"] not in player["defeated_bosses"]:
        return reg["boss_lvl"]
    return MAX_LEVEL


def create_new_player(name, class_name):
    """Create initial player state for a new character."""
    base = CLASS_DATA[class_name]
    start_weapon = "Wooden Sword"
    start_armor = "Cloth Tunic"
    player = {
        "name": name,
        "class": class_name,
        "level": 1,
        "exp": 0,
        "exp_to_next": 100,
        "base_hp": base["hp"],
        "base_mana": base["mana"],
        "base_attack": base["attack"],
        "base_defense": base["defense"],
        "hp": base["hp"],
        "max_hp": base["hp"],
        "mana": base["mana"],
        "max_mana": base["mana"],
        "attack": base["attack"],
        "defense": base["defense"],
        "crit_chance": base["crit_chance"],
        "crit_damage": base["crit_damage"],
        "gold": 120,
        "equipped_weapon": start_weapon,
        "equipped_armor": start_armor,
        "inventory": [
            {"name": start_weapon, "type": "weapon", "qty": 1},
            {"name": start_armor, "type": "armor", "qty": 1},
            {"name": "Small Health Potion", "type": "potion", "qty": 3},
            {"name": "Small Mana Potion", "type": "potion", "qty": 2},
        ],
        "unlocked_regions": [1],
        "defeated_bosses": [],
        "enemies_defeated": 0,
        "bosses_defeated": 0,
        "weapons_collected": [start_weapon],
        "rare_items_found": [],
        "play_time": 0.0,
        "score": 0,
    }
    sync_stats(player, restore_diff=True)
    return player


def sync_stats(player, restore_diff=False):
    """Update max HP, max Mana, Attack, and Defense from level and gear."""
    lvl_steps = player["level"] - 1
    weapon = WEAPONS.get(player.get("equipped_weapon"))
    armor = ARMORS.get(player.get("equipped_armor"))

    w_dmg = weapon["damage"] if weapon else 0
    a_def = armor["defense"] if armor else 0
    a_hp = armor["hp_bonus"] if armor else 0
    a_mana = armor["mana_bonus"] if armor else 0

    prev_hp = player["max_hp"]
    prev_mana = player["max_mana"]

    player["max_hp"] = player["base_hp"] + lvl_steps * 15 + a_hp
    player["max_mana"] = player["base_mana"] + lvl_steps * 8 + a_mana
    player["attack"] = player["base_attack"] + lvl_steps * 4 + w_dmg
    player["defense"] = player["base_defense"] + lvl_steps * 3 + a_def

    if restore_diff:
        if player["max_hp"] > prev_hp:
            player["hp"] += player["max_hp"] - prev_hp
        if player["max_mana"] > prev_mana:
            player["mana"] += player["max_mana"] - prev_mana

    player["hp"] = max(0, min(player["hp"], player["max_hp"]))
    player["mana"] = max(0, min(player["mana"], player["max_mana"]))


def get_unlocked_skills(player):
    """Return skills available at the player's current level."""
    return [s for s in CLASS_DATA[player["class"]]["skills"] if player["level"] >= s["unlock_level"]]


def add_item(player, item_name, item_type, qty=1):
    """Add item to inventory and record weapon/rare item milestones."""
    if item_type == "weapon" and item_name not in player["weapons_collected"]:
        player["weapons_collected"].append(item_name)

    rank = WEAPONS[item_name]["rank"] if item_name in WEAPONS else ARMORS[item_name]["rank"] if item_name in ARMORS else None
    if rank and RARITY_RANK[rank] >= RARITY_RANK["Rare"] and item_name not in player["rare_items_found"]:
        player["rare_items_found"].append(item_name)

    for entry in player["inventory"]:
        if entry["name"] == item_name and entry["type"] == item_type:
            entry["qty"] += qty
            return

    player["inventory"].append({"name": item_name, "type": item_type, "qty": qty})


def remove_item(player, item_name, item_type, qty=1):
    """Remove item quantity from inventory; return True if successful."""
    for idx, entry in enumerate(player["inventory"]):
        if entry["name"] == item_name and entry["type"] == item_type:
            if entry["qty"] < qty:
                return False
            entry["qty"] -= qty
            if entry["qty"] <= 0:
                player["inventory"].pop(idx)
            return True
    return False


def count_potions(player):
    """Return total count of all potions in inventory."""
    return sum(item["qty"] for item in player["inventory"] if item["type"] == "potion")


def get_region_for_level(level):
    """Return region matching the given level."""
    for reg in REGIONS:
        if reg["min_lvl"] <= level <= reg["max_lvl"]:
            return reg
    return REGIONS[-1]


def award_exp(player, exp_gain):
    """Add EXP and process level-ups up to current boss level cap and MAX_LEVEL."""
    cap = get_current_level_cap(player)
    if player["level"] >= cap:
        print(f"Level cap ({cap}) reached! Defeat the region Boss to advance further.")
        return

    player["exp"] += exp_gain
    print(f"Earned {exp_gain} EXP.")

    while player["level"] < cap and player["exp"] >= player["exp_to_next"]:
        player["exp"] -= player["exp_to_next"]
        player["level"] += 1
        player["exp_to_next"] = int(player["exp_to_next"] * 1.15) + 25
        sync_stats(player, restore_diff=False)
        player["hp"] = player["max_hp"]
        player["mana"] = player["max_mana"]
        print(f"\n*** LEVEL UP! Reached Level {player['level']}! ***")
        print("HP, Mana, Attack, and Defense increased! Vitals fully restored.")

        if player["level"] % 5 == 0:
            unlocked = get_unlocked_skills(player)
            if unlocked:
                print(f"Level {player['level']} Milestone: Skill '{unlocked[-1]['name']}' available!")

        reg = get_region_for_level(player["level"])
        if player["level"] == reg["boss_lvl"] and reg["boss"] not in player["defeated_bosses"]:
            print(f"Boss Alert: {reg['boss']} guards Level {reg['boss_lvl']} in {reg['name']}!")
            break


def spawn_enemy(region, level, is_boss=False):
    """Create a scaled regular monster or region boss."""
    if is_boss:
        tier = max(1, level // 10)
        max_hp = 240 + tier * 150
        return {
            "name": region["boss"],
            "is_boss": True,
            "hp": max_hp,
            "max_hp": max_hp,
            "attack": 24 + tier * 12,
            "defense": 10 + tier * 6,
            "crit_chance": 16.0,
            "crit_damage": 1.8,
            "exp_reward": 130 * tier,
            "gold_reward": 95 * tier,
            "turn": 0,
            "poison_turns": 0,
            "weakened_turns": 0,
        }

    name = random.choice(region["enemies"])
    max_hp = 50 + level * 14
    return {
        "name": name,
        "is_boss": False,
        "hp": max_hp,
        "max_hp": max_hp,
        "attack": 11 + level * 3,
        "defense": 3 + int(level * 1.4),
        "crit_chance": 8.0,
        "crit_damage": 1.5,
        "exp_reward": 35 + level * 12,
        "gold_reward": 15 + level * 7,
        "turn": 0,
        "poison_turns": 0,
        "weakened_turns": 0,
    }


def roll_drop_rarity(boss_guaranteed_rare=False):
    """Roll item rarity based on drop weights."""
    pool = (
        [(r, w) for r, w in DROP_CHANCES if RARITY_RANK[r] >= RARITY_RANK["Rare"]]
        if boss_guaranteed_rare
        else DROP_CHANCES
    )
    total = sum(w for _, w in pool)
    roll = random.uniform(0, total)
    acc = 0.0
    for rank, weight in pool:
        acc += weight
        if roll <= acc:
            return rank
    return pool[-1][0]


def drop_loot(player, enemy):
    """Award gold and chance for item loot after victory."""
    gold = enemy["gold_reward"] + random.randint(3, 12)
    player["gold"] += gold
    print(f"Loot: +{gold} Gold")

    chance = 0.90 if enemy["is_boss"] else 0.45
    if random.random() <= chance:
        rank = roll_drop_rarity(boss_guaranteed_rare=enemy["is_boss"])
        items = []
        for w_name, w_data in WEAPONS.items():
            if w_data["rank"] == rank and w_data["req_level"] <= player["level"] + 5:
                items.append((w_name, "weapon"))
        for a_name, a_data in ARMORS.items():
            if a_data["rank"] == rank and a_data["req_level"] <= player["level"] + 5:
                items.append((a_name, "armor"))
        for p_name in POTIONS:
            items.append((p_name, "potion"))

        if items:
            chosen_name, chosen_type = random.choice(items)
            add_item(player, chosen_name, chosen_type, 1)
            print(f"Dropped [{rank}] {chosen_name} ({chosen_type})!")


def get_buff_total(player, stat_name):
    """Sum active buff values for a given stat."""
    return sum(b["amount"] for b in player.get("_buffs", []) if b["stat"] == stat_name)


def get_crit_chance(player):
    """Calculate total critical hit chance."""
    weapon = WEAPONS.get(player.get("equipped_weapon"))
    w_crit = weapon["crit_bonus"] if weapon else 0.0
    return player["crit_chance"] + w_crit + get_buff_total(player, "crit")


def consume_potion(player, potion_name):
    """Use a potion from inventory and apply its effect."""
    potion = POTIONS.get(potion_name)
    if not potion or not remove_item(player, potion_name, "potion", 1):
        print("Potion unavailable.")
        return False

    cat = potion["category"]
    if cat == "health":
        player["hp"] = player["max_hp"] if potion["hp"] == "full" else min(player["max_hp"], player["hp"] + potion["hp"])
        print(f"Used {potion_name}. HP: {player['hp']}/{player['max_hp']}")
    elif cat == "mana":
        player["mana"] = player["max_mana"] if potion["mana"] == "full" else min(player["max_mana"], player["mana"] + potion["mana"])
        print(f"Used {potion_name}. Mana: {player['mana']}/{player['max_mana']}")
    elif cat == "mixed":
        player["hp"] = player["max_hp"] if potion["hp"] == "full" else min(player["max_hp"], player["hp"] + potion["hp"])
        player["mana"] = player["max_mana"] if potion["mana"] == "full" else min(player["max_mana"], player["mana"] + potion["mana"])
        print(f"Used {potion_name}. HP: {player['hp']}/{player['max_hp']} | Mana: {player['mana']}/{player['max_mana']}")
    elif cat == "buff":
        player.setdefault("_buffs", []).append({
            "stat": potion["stat"],
            "amount": potion["amount"],
            "turns": potion["turns"],
        })
        print(f"Used {potion_name}. +{potion['amount']} {potion['stat']} for {potion['turns']} turns.")
    return True


def update_buffs(player):
    """Tick down active buffs at end of turn."""
    remaining = []
    for b in player.get("_buffs", []):
        b["turns"] -= 1
        if b["turns"] > 0:
            remaining.append(b)
    player["_buffs"] = remaining


def attack_enemy(player, enemy, mult=1.0, guaranteed_crit=False):
    """Deal damage from player to enemy including critical hit check."""
    total_atk = player["attack"] + get_buff_total(player, "attack")
    base_dmg = int(total_atk * mult) - enemy["defense"]
    dmg = max(1, base_dmg + random.randint(-2, 4))

    crit_chance = min(95.0, get_crit_chance(player)) / 100.0
    if guaranteed_crit or random.random() < crit_chance:
        dmg = int(round(dmg * player["crit_damage"]))
        print(f"CRITICAL HIT! You dealt {dmg} Damage!")
    else:
        print(f"You dealt {dmg} Damage to {enemy['name']}!")

    enemy["hp"] = max(0, enemy["hp"] - dmg)


def enemy_action(player, enemy, defending, evading):
    """Execute enemy or boss turn."""
    enemy["turn"] += 1

    if enemy["poison_turns"] > 0:
        p_dmg = max(5, int(enemy["max_hp"] * 0.08))
        enemy["hp"] = max(0, enemy["hp"] - p_dmg)
        enemy["poison_turns"] -= 1
        print(f"{enemy['name']} takes {p_dmg} poison damage!")
        if enemy["hp"] <= 0:
            return

    if evading:
        print(f"You evaded {enemy['name']}'s attack!")
        return

    if enemy["is_boss"] and enemy["hp"] < enemy["max_hp"] * 0.35 and enemy["turn"] % 4 == 0:
        heal = int(enemy["max_hp"] * 0.12)
        enemy["hp"] = min(enemy["max_hp"], enemy["hp"] + heal)
        print(f"{enemy['name']} heals for {heal} HP!")
        return

    special_mult = 1.6 if (enemy["is_boss"] and enemy["turn"] % 3 == 0) else 1.0
    if special_mult > 1.0:
        print(f"{enemy['name']} uses a SPECIAL ATTACK!")

    atk = int(enemy["attack"] * 0.75) if enemy["weakened_turns"] > 0 else enemy["attack"]
    if enemy["weakened_turns"] > 0:
        enemy["weakened_turns"] -= 1

    total_def = player["defense"] + get_buff_total(player, "defense")
    dmg = max(1, int(atk * special_mult) - total_def + random.randint(-2, 3))

    if random.random() < enemy["crit_chance"] / 100.0:
        dmg = int(round(dmg * enemy["crit_damage"]))
        print(f"{enemy['name']} lands a CRITICAL HIT!")

    armor = ARMORS.get(player.get("equipped_armor"))
    if armor and armor["crit_resist"] > 0:
        dmg = max(1, int(dmg * (1.0 - min(0.4, armor["crit_resist"] / 200.0))))

    if defending:
        dmg = max(1, dmg // 2)

    player["hp"] = max(0, player["hp"] - dmg)
    print(f"{enemy['name']} deals {dmg} damage to {player['name']}!")


def show_stats(player):
    """Display full character stats."""
    w = WEAPONS.get(player.get("equipped_weapon"), {})
    a = ARMORS.get(player.get("equipped_armor"), {})
    print("\n=== CHARACTER STATS ===")
    print(f"Name: {player['name']} | Class: {player['class']} | Level: {player['level']}/{MAX_LEVEL} (Cap: {get_current_level_cap(player)})")
    print(f"EXP: {player['exp']}/{player['exp_to_next']} | Gold: {player['gold']}")
    print(f"HP: {player['hp']}/{player['max_hp']} | Mana: {player['mana']}/{player['max_mana']}")
    print(f"Attack: {player['attack'] + get_buff_total(player, 'attack')} | Defense: {player['defense'] + get_buff_total(player, 'defense')}")
    print(f"Crit Chance: {get_crit_chance(player):.1f}% | Crit Damage: {player['crit_damage']}x")
    print(f"Weapon: {player.get('equipped_weapon') or 'None'} ({w.get('rank', '-')})")
    print(f"Armor: {player.get('equipped_armor') or 'None'} ({a.get('rank', '-')})")
    print(f"Potions: {count_potions(player)} | Enemies Defeated: {player['enemies_defeated']} | Bosses Defeated: {player['bosses_defeated']}")


def open_inventory(player):
    """Manage inventory: Equip, Unequip, Use Potion, Drop, Sell."""
    while True:
        print("\n=== INVENTORY ===")
        if not player["inventory"]:
            print("Inventory is empty.")
        else:
            for idx, item in enumerate(player["inventory"], start=1):
                eq = " [EQUIPPED]" if item["name"] in (player.get("equipped_weapon"), player.get("equipped_armor")) else ""
                print(f"{idx}. {item['name']} ({item['type']}) x{item['qty']}{eq}")

        print("\n1. Equip  2. Unequip  3. Use Potion  4. Drop  5. Sell  6. Back")
        opt = prompt_int("Choose (1-6): ", 1, 6)
        if opt == 6:
            break
        if opt == 2:
            print("1. Unequip Weapon  2. Unequip Armor")
            sub = prompt_int("Choose (1-2): ", 1, 2)
            if sub == 1 and player.get("equipped_weapon"):
                print(f"Unequipped {player['equipped_weapon']}.")
                player["equipped_weapon"] = None
                sync_stats(player)
            elif sub == 2 and player.get("equipped_armor"):
                print(f"Unequipped {player['equipped_armor']}.")
                player["equipped_armor"] = None
                sync_stats(player)
            else:
                print("Nothing equipped in that slot.")
            continue

        if not player["inventory"]:
            print("No items in inventory.")
            continue

        idx = prompt_int("Select item number: ", 1, len(player["inventory"])) - 1
        item = player["inventory"][idx]

        if opt == 1:
            if item["type"] == "weapon":
                req = WEAPONS[item["name"]]["req_level"]
                if player["level"] < req:
                    print(f"Requires Level {req}.")
                else:
                    player["equipped_weapon"] = item["name"]
                    sync_stats(player, restore_diff=True)
                    print(f"Equipped {item['name']}.")
            elif item["type"] == "armor":
                req = ARMORS[item["name"]]["req_level"]
                if player["level"] < req:
                    print(f"Requires Level {req}.")
                else:
                    player["equipped_armor"] = item["name"]
                    sync_stats(player, restore_diff=True)
                    print(f"Equipped {item['name']}.")
            else:
                print("Only weapons and armor can be equipped.")
        elif opt == 3:
            if item["type"] == "potion":
                consume_potion(player, item["name"])
            else:
                print("Select a potion to use.")
        elif opt == 4:
            if item["name"] in (player.get("equipped_weapon"), player.get("equipped_armor")) and item["qty"] == 1:
                print("Unequip before dropping.")
            else:
                remove_item(player, item["name"], item["type"], 1)
                print(f"Dropped 1x {item['name']}.")
        elif opt == 5:
            if item["name"] in (player.get("equipped_weapon"), player.get("equipped_armor")) and item["qty"] == 1:
                print("Unequip before selling.")
            else:
                price = get_sell_value(item["name"], item["type"])
                remove_item(player, item["name"], item["type"], 1)
                player["gold"] += price
                print(f"Sold 1x {item['name']} for {price} Gold.")


def get_sell_value(name, item_type):
    """Return sell price (half of buy price)."""
    if item_type == "weapon" and name in WEAPONS:
        return max(5, WEAPONS[name]["price"] // 2)
    if item_type == "armor" and name in ARMORS:
        return max(5, ARMORS[name]["price"] // 2)
    if item_type == "potion" and name in POTIONS:
        return max(5, POTIONS[name]["price"] // 2)
    return 10


def open_shop(player):
    """Buy weapons, armor, potions, or sell items."""
    while True:
        print(f"\n=== VILLAGE SHOP === (Gold: {player['gold']})")
        print("1. Buy Weapons")
        print("2. Buy Armor")
        print("3. Buy Potions")
        print("4. Sell Items")
        print("5. Exit Shop")
        choice = prompt_int("Choose (1-5): ", 1, 5)
        if choice == 5:
            break
        if choice == 1:
            w_list = list(WEAPONS.values())
            for i, w in enumerate(w_list, start=1):
                print(f"{i}. {w['name']} [{w['rank']}] DMG:{w['damage']} Lvl:{w['req_level']} - {w['price']}G")
            pick = prompt_int("Choose weapon (0 to cancel): ", 0, len(w_list))
            if pick:
                w = w_list[pick - 1]
                if player["gold"] >= w["price"]:
                    player["gold"] -= w["price"]
                    add_item(player, w["name"], "weapon", 1)
                    print(f"Bought {w['name']}!")
                else:
                    print("Insufficient Gold.")
        elif choice == 2:
            a_list = list(ARMORS.values())
            for i, a in enumerate(a_list, start=1):
                print(f"{i}. {a['name']} [{a['rank']}] DEF:{a['defense']} Lvl:{a['req_level']} - {a['price']}G")
            pick = prompt_int("Choose armor (0 to cancel): ", 0, len(a_list))
            if pick:
                a = a_list[pick - 1]
                if player["gold"] >= a["price"]:
                    player["gold"] -= a["price"]
                    add_item(player, a["name"], "armor", 1)
                    print(f"Bought {a['name']}!")
                else:
                    print("Insufficient Gold.")
        elif choice == 3:
            p_list = list(POTIONS.values())
            for i, p in enumerate(p_list, start=1):
                print(f"{i}. {p['name']} ({p['category']}) - {p['price']}G")
            pick = prompt_int("Choose potion (0 to cancel): ", 0, len(p_list))
            if pick:
                p = p_list[pick - 1]
                if player["gold"] >= p["price"]:
                    player["gold"] -= p["price"]
                    add_item(player, p["name"], "potion", 1)
                    print(f"Bought {p['name']}!")
                else:
                    print("Insufficient Gold.")
        elif choice == 4:
            sellable = [
                it for it in player["inventory"]
                if not (it["name"] in (player.get("equipped_weapon"), player.get("equipped_armor")) and it["qty"] == 1)
            ]
            if not sellable:
                print("No items available to sell.")
                continue
            for i, it in enumerate(sellable, start=1):
                print(f"{i}. {it['name']} x{it['qty']} -> {get_sell_value(it['name'], it['type'])}G")
            pick = prompt_int("Choose item to sell (0 to cancel): ", 0, len(sellable))
            if pick:
                it = sellable[pick - 1]
                val = get_sell_value(it["name"], it["type"])
                remove_item(player, it["name"], it["type"], 1)
                player["gold"] += val
                print(f"Sold {it['name']} for {val} Gold.")


def run_battle(player, enemy):
    """Turn-based combat loop; returns 'win', 'loss', or 'fled'."""
    print(f"\n=== BATTLE: {enemy['name']} (HP: {enemy['hp']}) ===")
    player["_buffs"] = []
    stunned = False

    while player["hp"] > 0 and enemy["hp"] > 0:
        print(
            f"\n{player['name']} HP:{player['hp']}/{player['max_hp']} Mana:{player['mana']}/{player['max_mana']} | "
            f"{enemy['name']} HP:{enemy['hp']}/{enemy['max_hp']}"
        )
        print("YOUR TURN")
        print("1 Attack   2 Skills   3 Heal   4 Use Potion")
        print("5 Defend   6 Inventory 7 View Stats 8 Run")
        choice = prompt_int("Choose action (1-8): ", 1, 8)

        defending = False
        evading = False
        acted = False

        if choice == 1:
            attack_enemy(player, enemy, mult=1.0)
            acted = True
        elif choice == 2:
            skills = get_unlocked_skills(player)
            if not skills:
                print("No skills unlocked yet.")
            else:
                for i, sk in enumerate(skills, start=1):
                    print(f"{i}. {sk['name']} (Mana: {sk['mana']}, Power: {sk['power']}x)")
                pick = prompt_int("Choose skill (0 to cancel): ", 0, len(skills))
                if pick:
                    sk = skills[pick - 1]
                    if player["mana"] < sk["mana"]:
                        print("Not enough Mana.")
                    else:
                        player["mana"] -= sk["mana"]
                        acted = True
                        eff = sk["effect"]
                        if eff == "rage":
                            player["_buffs"].append({"stat": "attack", "amount": 12, "turns": 3})
                            attack_enemy(player, enemy, mult=sk["power"])
                        elif eff == "stun":
                            attack_enemy(player, enemy, mult=sk["power"])
                            stunned = True
                        elif eff == "poison":
                            attack_enemy(player, enemy, mult=sk["power"])
                            enemy["poison_turns"] = 3
                        elif eff == "weaken":
                            attack_enemy(player, enemy, mult=sk["power"])
                            enemy["weakened_turns"] = 2
                        elif eff == "evade":
                            attack_enemy(player, enemy, mult=sk["power"])
                            evading = True
                        elif eff == "crit":
                            attack_enemy(player, enemy, mult=sk["power"], guaranteed_crit=True)
                        elif eff == "execute":
                            if not enemy["is_boss"] and enemy["hp"] <= enemy["max_hp"] * 0.25 and random.random() < 0.25:
                                enemy["hp"] = 0
                                print(f"INSTANT KILL! {enemy['name']} defeated!")
                            else:
                                attack_enemy(player, enemy, mult=sk["power"])
                        else:
                            attack_enemy(player, enemy, mult=sk["power"])
        elif choice == 3:
            cost = 15
            if player["mana"] >= cost:
                player["mana"] -= cost
                heal = min(player["max_hp"] - player["hp"], 25 + player["level"] * 5)
                player["hp"] += heal
                print(f"Healed +{heal} HP!")
                acted = True
            else:
                print("Not enough Mana to Heal.")
        elif choice == 4:
            potions = [it for it in player["inventory"] if it["type"] == "potion"]
            if not potions:
                print("No potions available.")
            else:
                for i, p in enumerate(potions, start=1):
                    print(f"{i}. {p['name']} x{p['qty']}")
                pick = prompt_int("Choose potion (0 to cancel): ", 0, len(potions))
                if pick and consume_potion(player, potions[pick - 1]["name"]):
                    acted = True
        elif choice == 5:
            defending = True
            acted = True
            print("Defending! Incoming damage reduced by 50% this turn.")
        elif choice == 6:
            open_inventory(player)
        elif choice == 7:
            show_stats(player)
        elif choice == 8:
            if enemy["is_boss"]:
                print("Cannot flee from a Boss!")
                acted = True
            elif random.random() < 0.65:
                print("Escaped safely!")
                player.pop("_buffs", None)
                return "fled"
            else:
                print("Failed to escape!")
                acted = True

        if enemy["hp"] <= 0:
            print(f"\n{enemy['name']} defeated!")
            player["score"] += 250 if enemy["is_boss"] else 50
            if enemy["is_boss"]:
                player["bosses_defeated"] += 1
                if enemy["name"] not in player["defeated_bosses"]:
                    player["defeated_bosses"].append(enemy["name"])
            else:
                player["enemies_defeated"] += 1
            award_exp(player, enemy["exp_reward"])
            drop_loot(player, enemy)
            player.pop("_buffs", None)
            return "win"

        if acted:
            if stunned:
                print(f"{enemy['name']} is stunned and skips its turn!")
                stunned = False
            else:
                enemy_action(player, enemy, defending, evading)
            update_buffs(player)

        if player["hp"] <= 0:
            player.pop("_buffs", None)
            return "loss"

    player.pop("_buffs", None)
    return "loss"


def choose_region(player):
    """Display world map and select an unlocked region."""
    print("\n=== WORLD MAP ===")
    for reg in REGIONS:
        unlocked = reg["id"] in player["unlocked_regions"]
        state = "UNLOCKED" if unlocked else f"LOCKED (Boss Lvl {reg['boss_lvl']})"
        print(f"{reg['id']}. {reg['name']} (Lvl {reg['min_lvl']}-{reg['max_lvl']}) - {state}")

    picked = prompt_int("Select region number (or Enter for default): ", 1, len(REGIONS), allow_empty=True)
    if picked is not None:
        if picked in player["unlocked_regions"]:
            return next(r for r in REGIONS if r["id"] == picked)
        print("Region is locked.")
    return get_region_for_level(player["level"])


def save_progress(player, session_start):
    """Save player data to JSON file."""
    player["play_time"] += time.time() - session_start
    clean = {k: v for k, v in player.items() if not k.startswith("_")}
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as fp:
            json.dump(clean, fp, indent=2)
        print(f"Progress saved to {SAVE_FILE}.")
    except OSError as err:
        print(f"Save error: {err}")


def load_progress():
    """Load player data from JSON file."""
    if not os.path.exists(SAVE_FILE):
        print("No save file found.")
        return None
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as fp:
            data = json.load(fp)
        sync_stats(data, restore_diff=False)
        print("Save loaded.")
        return data
    except (OSError, json.JSONDecodeError, KeyError) as err:
        print(f"Load error: {err}")
        return None


def show_instructions():
    """Print instructions on how to play."""
    print("\n=== INSTRUCTIONS ===")
    print("- Choose your name and class (Warrior, Mage, Archer, Assassin).")
    print("- Battle enemies across 10 regions, earn EXP/Gold/Loot, and level up to 100.")
    print("- Unlock new skills every 5 levels; defeat the Boss every 10 levels to unlock new regions.")
    print("- Defeat the Ancient Demon King to win the game.")


def show_victory(player, session_start):
    """Show final summary upon defeating the Ancient Demon King."""
    elapsed = player["play_time"] + (time.time() - session_start)
    score = player["score"] + player["level"] * 100 + player["gold"]
    print("\n==========================================")
    print("VICTORY! ANCIENT DEMON KING DEFEATED!")
    print("==========================================")
    print(f"Player Name: {player['name']}")
    print(f"Final Level: {player['level']}")
    print(f"Total Gold: {player['gold']}")
    print(f"Bosses Defeated: {player['bosses_defeated']}")
    print(f"Enemies Defeated: {player['enemies_defeated']}")
    print(f"Weapons Collected: {len(player['weapons_collected'])}")
    print(f"Rare Items Found: {len(player['rare_items_found'])}")
    print(f"Total Play Time: {elapsed:.1f}s")
    print(f"Final Score: {score}")


def handle_game_over(player, session_start):
    """Game Over menu: Retry, Load Save, or Exit."""
    while True:
        print("\n====================")
        print("GAME OVER")
        print("====================")
        print("1 Retry")
        print("2 Load Save")
        print("3 Exit")
        opt = prompt_int("Choose (1-3): ", 1, 3)
        if opt == 1:
            player["hp"] = player["max_hp"]
            player["mana"] = player["max_mana"]
            return "retry", player
        if opt == 2:
            loaded = load_progress()
            if loaded:
                return "loaded", loaded
        elif opt == 3:
            return "exit", player


def create_character():
    """Prompt for player name and class."""
    while True:
        name = input("Enter Player Name: ").strip()
        if name:
            break
        print("Name cannot be empty.")

    classes = list(CLASS_DATA.keys())
    print("\nChoose Your Class")
    for idx, cname in enumerate(classes, start=1):
        c = CLASS_DATA[cname]
        print(f"{idx}. {cname} (HP:{c['hp']}, Mana:{c['mana']}, ATK:{c['attack']}, DEF:{c['defense']}, Crit:{c['crit_chance']}%)")

    pick = prompt_int("Enter choice (1-4): ", 1, len(classes))
    return create_new_player(name, classes[pick - 1])


def adventure_loop(player):
    """Main gameplay loop for an active character."""
    session_start = time.time()
    region = get_region_for_level(player["level"])

    while True:
        print(f"\n--- {region['name']} | {player['name']} (Lvl {player['level']} {player['class']}) | HP:{player['hp']}/{player['max_hp']} | Gold:{player['gold']} ---")
        print("1. Explore Enemy")
        print("2. Fight Region Boss")
        print("3. World Map")
        print("4. Shop")
        print("5. Inventory")
        print("6. View Stats")
        print("7. Save Game")
        print("8. Main Menu")
        choice = prompt_int("Choose (1-8): ", 1, 8)

        if choice == 1:
            enemy = spawn_enemy(region, player["level"], is_boss=False)
            res = run_battle(player, enemy)
            if res == "loss":
                action, player = handle_game_over(player, session_start)
                session_start = time.time()
                if action == "exit":
                    return
                region = get_region_for_level(player["level"])
        elif choice == 2:
            if player["level"] < region["boss_lvl"]:
                print(f"Reach Level {region['boss_lvl']} to fight {region['boss']}.")
                continue
            boss = spawn_enemy(region, player["level"], is_boss=True)
            res = run_battle(player, boss)
            if res == "win":
                if boss["name"] == "Ancient Demon King":
                    show_victory(player, session_start)
                    return
                next_id = region["id"] + 1
                if next_id <= len(REGIONS) and next_id not in player["unlocked_regions"]:
                    player["unlocked_regions"].append(next_id)
                    print(f"Unlocked {REGIONS[next_id - 1]['name']}!")
            elif res == "loss":
                action, player = handle_game_over(player, session_start)
                session_start = time.time()
                if action == "exit":
                    return
                region = get_region_for_level(player["level"])
        elif choice == 3:
            region = choose_region(player)
        elif choice == 4:
            open_shop(player)
        elif choice == 5:
            open_inventory(player)
        elif choice == 6:
            show_stats(player)
        elif choice == 7:
            save_progress(player, session_start)
            session_start = time.time()
        elif choice == 8:
            save_progress(player, session_start)
            return


def main():
    """Main menu entry point."""
    while True:
        print("\n==========================")
        print("LEGENDS OF THE FORGOTTEN REALM")
        print("==========================")
        print("1. New Game")
        print("2. Continue")
        print("3. Instructions")
        print("4. Exit")
        choice = prompt_int("Enter choice (1-4): ", 1, 4)

        if choice == 1:
            player = create_character()
            adventure_loop(player)
        elif choice == 2:
            player = load_progress()
            if player:
                adventure_loop(player)
        elif choice == 3:
            show_instructions()
        elif choice == 4:
            print("Goodbye, hero of Eldoria!")
            break


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExited safely.")