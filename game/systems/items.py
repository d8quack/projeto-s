# game/systems/items.py

INVENTORY_CATEGORIES = ("consumables", "equipment", "materials", "gifts", "key_items")
EQUIPMENT_SLOTS = ("weapon", "armor", "accessory")


# ==========================================
# 1. MASTER ITEM REGISTRY (5 GDD CATEGORIES)
# ==========================================

ITEMS = {
    # --- CONSUMABLES ---
    "hp_potion_small": {
        "name": "First-Aid Bandage",
        "category": "consumables",
        "description": "Restores 40 HP to one ally.",
        "price": 50,
        "effect": "heal_hp",
        "power": 40,
        "usable_in_combat": True,
        "usable_in_field": True,
    },
    "sp_drink_small": {
        "name": "Canned Espresso",
        "category": "consumables",
        "description": "Restores 20 SP to one ally.",
        "price": 90,
        "effect": "heal_sp",
        "power": 20,
        "usable_in_combat": True,
        "usable_in_field": True,
    },
    "energy_bar": {
        "name": "Protein Bar",
        "category": "consumables",
        "description": "Restores 25 daily Stamina.",
        "price": 60,
        "effect": "heal_stamina",
        "power": 25,
        "usable_in_combat": False,
        "usable_in_field": True,
    },
    "frost_bomb": {
        "name": "Cryo Canister",
        "category": "consumables",
        "description": "Deals Ice damage to one enemy in combat.",
        "price": 120,
        "effect": "damage_bomb",
        "damage_type": "ice",
        "power": 35,
        "usable_in_combat": True,
        "usable_in_field": False,
    },

    # --- EQUIPMENT (WEAPON / ARMOR / ACCESSORY) ---
    "iron_bat": {
        "name": "Reinforced Bat",
        "category": "equipment",
        "slot": "weapon",
        "description": "Heavy blunt weapon. Reliable Physical Attack.",
        "price": 250,
        "damage_type": "blunt",
        "stats": {"ATK": 6},
    },
    "tactical_pistol": {
        "name": "Sidearm Pistol",
        "category": "equipment",
        "slot": "weapon",
        "description": "Ranged piercing weapon with high Accuracy.",
        "price": 320,
        "damage_type": "pierce",
        "stats": {"ATK": 5, "ACC": 5},
    },
    "padded_jacket": {
        "name": "Kevlar-Lined Jacket",
        "category": "equipment",
        "slot": "armor",
        "description": "Balanced everyday protection.",
        "price": 280,
        "stats": {"DEF": 5, "RES": 3},
        "affinities": {},
    },
    "lucky_charm": {
        "name": "Silver Clover",
        "category": "equipment",
        "slot": "accessory",
        "description": "Boosts Luck and Agility.",
        "price": 200,
        "stats": {"LCK": 5, "AGI": 3},
    },

    # --- MATERIALS (FOR CRAFTING) ---
    "scrap_metal": {
        "name": "Rift Scrap",
        "category": "materials",
        "description": "Metallic debris salvaged from dungeons.",
        "price": 30,
    },
    "frost_core": {
        "name": "Chilled Shard",
        "category": "materials",
        "description": "Cold crystal used to craft elemental bombs.",
        "price": 65,
    },
    "medicinal_herb": {
        "name": "Campus Herb",
        "category": "materials",
        "description": "Base ingredient for healing consumables.",
        "price": 25,
    },

    # --- GIFTS (FOR NPC AFFINITY & MOOD) ---
    "artisan_coffee": {
        "name": "Artisan Coffee Beans",
        "category": "gifts",
        "description": "Rich roasted beans from the Commercial District.",
        "price": 80,
    },
    "plush_cat": {
        "name": "Cute Cat Plushie",
        "category": "gifts",
        "description": "A soft stuffed animal. Popular gift.",
        "price": 110,
    },

    # --- KEY ITEMS (QUESTS, PASSES, RECIPES) ---
    "recipe_frost_bomb": {
        "name": "Blueprint: Cryo Canister",
        "category": "key_items",
        "description": "Unlocks the Cryo Canister recipe at a workbench.",
        "price": 0,
        "sellable": False,
    },
}


# ==========================================
# 2. OUTFITS REGISTRY (SFW + PRIVATE HOOK)
# ==========================================
# Outfits unlock per NPC (ALLY or ROMANCE only).
# NSFW outfits should be registered from game/private/ using register_outfit(..., is_nsfw=True).

OUTFITS = {
    "default": {
        "name": "Everyday Outfit",
        "description": "Standard daily clothes.",
        "price": 0,
        "min_exhibitionism": 0,
        "is_nsfw": False,
        "allowed_chars": None,  # None = any ALLY/ROMANCE
    },
    "casual_summer": {
        "name": "Casual Summer Wear",
        "description": "Light and comfortable clothes for warm days.",
        "price": 180,
        "min_exhibitionism": 0,
        "is_nsfw": False,
        "allowed_chars": None,
    },
    "gym_wear": {
        "name": "Athletic Set",
        "description": "Sporty outfit for workouts and hanging out.",
        "price": 220,
        "min_exhibitionism": 10,
        "is_nsfw": False,
        "allowed_chars": None,
    },
}


# ==========================================
# 3. EXTENSIBILITY HOOKS (FOR game/private/)
# ==========================================

def register_item(item_id, item_data):
    """Allows private or story scripts to add items without modifying systems/items.py."""
    ITEMS[item_id] = item_data


def register_outfit(outfit_id, outfit_data):
    """Allows private scripts to register +18 outfits with is_nsfw=True."""
    OUTFITS[outfit_id] = outfit_data


# ==========================================
# 4. QUERY & COMBAT INTEGRATION HELPERS
# ==========================================

def get_item(item_id):
    return ITEMS.get(item_id)


def get_sell_price(item_id):
    """Returns 50% of buy price. Key items and unsellable items return 0."""
    item = ITEMS.get(item_id)
    if not item or item.get("category") == "key_items" or item.get("sellable") is False:
        return 0
    return max(1, int(item.get("price", 0) * 0.5))


def get_equipment_db():
    """Returns equipment subset formatted directly for CombatSession(..., equipment_db=...)."""
    return {
        item_id: data
        for item_id, data in ITEMS.items()
        if data.get("category") == "equipment"
    }


def get_inventory_tab(game_state, category):
    """Returns a list of enriched item dicts for rendering an inventory UI tab."""
    if category not in game_state.inventory:
        return []
    entries = []
    for item_id, qty in game_state.inventory[category].items():
        if qty <= 0:
            continue
        data = ITEMS.get(item_id)
        if data:
            entries.append({
                "id": item_id,
                "quantity": qty,
                "data": data,
            })
    entries.sort(key=lambda e: e["data"]["name"])
    return entries


# ==========================================
# 5. CONSUMABLE USAGE (FIELD / OUT OF COMBAT)
# ==========================================

def use_consumable_in_field(game_state, target_char, item_id):
    """Uses a field-usable consumable (HP, SP, or Stamina) from inventory."""
    item = ITEMS.get(item_id)
    if not item or item.get("category") != "consumables":
        return {"success": False, "reason": "Invalid consumable item."}

    if not item.get("usable_in_field", False):
        return {"success": False, "reason": "{} can only be used in combat.".format(item["name"])}

    if game_state.inventory["consumables"].get(item_id, 0) <= 0:
        return {"success": False, "reason": "You don't have any {}.".format(item["name"])}

    effect = item.get("effect")
    power = item.get("power", 0)

    if effect == "heal_stamina":
        if game_state.stamina >= game_state.max_stamina:
            return {"success": False, "reason": "Stamina is already full."}
        game_state.modify_stamina(power)
        game_state.remove_item("consumables", item_id, 1)
        return {"success": True, "message": "Restored {} Stamina.".format(power)}

    if not target_char or not target_char.can_fight:
        return {"success": False, "reason": "Target cannot use combat recovery items."}

    if effect == "heal_hp":
        if target_char.combat.hp >= target_char.combat.max_hp:
            return {"success": False, "reason": "{}'s HP is already full.".format(target_char.name)}
        target_char.combat.hp = min(target_char.combat.max_hp, target_char.combat.hp + power)
        game_state.remove_item("consumables", item_id, 1)
        return {"success": True, "message": "{} recovered {} HP.".format(target_char.name, power)}

    if effect == "heal_sp":
        if target_char.combat.sp >= target_char.combat.max_sp:
            return {"success": False, "reason": "{}'s SP is already full.".format(target_char.name)}
        target_char.combat.sp = min(target_char.combat.max_sp, target_char.combat.sp + power)
        game_state.remove_item("consumables", item_id, 1)
        return {"success": True, "message": "{} recovered {} SP.".format(target_char.name, power)}

    return {"success": False, "reason": "Item has no field effect."}


# ==========================================
# 6. EQUIPMENT MANAGEMENT (PLAYER & ALLY)
# ==========================================

def equip_item(game_state, character, item_id):
    """Equips a weapon, armor, or accessory from inventory onto a PLAYER or ALLY."""
    if not character or not character.can_fight:
        return {"success": False, "reason": "This character cannot equip combat gear."}

    item = ITEMS.get(item_id)
    if not item or item.get("category") != "equipment":
        return {"success": False, "reason": "Item is not equipment."}

    slot = item.get("slot")
    if slot not in EQUIPMENT_SLOTS:
        return {"success": False, "reason": "Invalid equipment slot."}

    if game_state.inventory["equipment"].get(item_id, 0) <= 0:
        return {"success": False, "reason": "You don't own {}.".format(item["name"])}

    # Return currently equipped item to inventory if present
    previous_id = character.combat.equipment.get(slot)
    if previous_id:
        game_state.add_item("equipment", previous_id, 1)

    game_state.remove_item("equipment", item_id, 1)
    character.combat.equipment[slot] = item_id

    return {
        "success": True,
        "slot": slot,
        "equipped": item_id,
        "unequipped": previous_id,
        "message": "{} equipped {}.".format(character.name, item["name"]),
    }


def unequip_item(game_state, character, slot):
    """Removes equipped item from a slot and returns it to inventory."""
    if not character or not character.can_fight:
        return {"success": False, "reason": "This character has no equipment slots."}

    if slot not in EQUIPMENT_SLOTS:
        return {"success": False, "reason": "Invalid equipment slot."}

    current_id = character.combat.equipment.get(slot)
    if not current_id:
        return {"success": False, "reason": "Slot is already empty."}

    character.combat.equipment[slot] = None
    game_state.add_item("equipment", current_id, 1)
    item_name = ITEMS[current_id]["name"] if current_id in ITEMS else current_id

    return {
        "success": True,
        "unequipped": current_id,
        "message": "{} unequipped {}.".format(character.name, item_name),
    }


# ==========================================
# 7. OUTFIT UNLOCK & SFW FILTERING
# ==========================================

def unlock_outfit_for_npc(character, outfit_id):
    """Unlocks an outfit in an ALLY or ROMANCE NPC's wardrobe."""
    if not character or not character.is_romanceable:
        return {"success": False, "reason": "This character does not have a wardrobe."}

    outfit = OUTFITS.get(outfit_id)
    if not outfit:
        return {"success": False, "reason": "Outfit not found."}

    allowed = outfit.get("allowed_chars")
    if allowed and character.char_id not in allowed:
        return {"success": False, "reason": "{} cannot wear this outfit.".format(character.name)}

    if outfit_id in character.adult.unlocked_outfits:
        return {"success": False, "reason": "{} already owns this outfit.".format(character.name)}

    character.adult.unlocked_outfits.append(outfit_id)
    return {
        "success": True,
        "outfit_id": outfit_id,
        "message": "Unlocked '{}' for {}!".format(outfit["name"], character.name),
    }


def get_wardrobe_for_npc(character, sfw_mode=False):
    """Returns unlocked outfits for UI, automatically hiding NSFW outfits in SFW mode."""
    if not character or not character.is_romanceable:
        return []

    wardrobe = []
    for outfit_id in character.adult.unlocked_outfits:
        data = OUTFITS.get(outfit_id)
        if not data:
            continue
        if sfw_mode and data.get("is_nsfw", False):
            continue
        wardrobe.append({
            "id": outfit_id,
            "data": data,
            "is_equipped": (character.adult.current_outfit == outfit_id),
            "meets_exhibitionism": (
                character.adult.meters["exhibitionism"] >= data.get("min_exhibitionism", 0)
            ),
        })
    return wardrobe