# game/systems/shops.py
from systems.items import (
    ITEMS,
    OUTFITS,
    get_item,
    get_sell_price,
    unlock_outfit_for_npc,
)


# ==========================================
# 1. SPECIALIZED SHOPS REGISTRY
# ==========================================
# Matches shop_id keys in navigation.py ("weapons", "gifts", etc.)
# Stock entries support calendar progression via min_month / min_day.

SHOPS = {
    "weapons": {
        "name": "Armory & Gear (Melee & Ranged)",
        "description": "Combat weapons and tactical armor for dungeon runs.",
        "owner_char_id": "friendly_test",  # Grants Rank discount if not ANGRY
        "stock": [
            {"kind": "item", "id": "iron_bat", "min_month": 1, "min_day": 1},
            {"kind": "item", "id": "padded_jacket", "min_month": 1, "min_day": 1},
            {"kind": "item", "id": "tactical_pistol", "min_month": 1, "min_day": 3},
            {"kind": "item", "id": "lucky_charm", "min_month": 1, "min_day": 5},
        ],
    },
    "pharmacy": {
        "name": "Campus Pharmacy",
        "description": "Recovery supplies, stimulants, and combat canisters.",
        "owner_char_id": None,
        "stock": [
            {"kind": "item", "id": "hp_potion_small", "min_month": 1, "min_day": 1},
            {"kind": "item", "id": "energy_bar", "min_month": 1, "min_day": 1},
            {"kind": "item", "id": "sp_drink_small", "min_month": 1, "min_day": 2},
            {"kind": "item", "id": "frost_bomb", "min_month": 1, "min_day": 4},
            {"kind": "item", "id": "medicinal_herb", "min_month": 1, "min_day": 1},
        ],
    },
    "gifts": {
        "name": "Boutique & Gifts",
        "description": "Presents for friends and stylish outfits for your closest companions.",
        "owner_char_id": None,
        "stock": [
            {"kind": "item", "id": "artisan_coffee", "min_month": 1, "min_day": 1},
            {"kind": "item", "id": "plush_cat", "min_month": 1, "min_day": 1},
            {"kind": "outfit", "id": "casual_summer", "min_month": 1, "min_day": 1},
            {"kind": "outfit", "id": "gym_wear", "min_month": 1, "min_day": 2},
        ],
    },
}


# ==========================================
# 2. EXTENSIBILITY HOOKS (FOR game/private/)
# ==========================================

def register_shop(shop_id, shop_data):
    """Registers a new shop dynamically."""
    SHOPS[shop_id] = shop_data


def register_shop_stock(shop_id, entry):
    """
    Appends an item or outfit to an existing shop's stock.
    Use in game/private/ to inject +18 gifts/outfits with is_nsfw=True.
    """
    if shop_id in SHOPS:
        SHOPS[shop_id].setdefault("stock", []).append(entry)


# ==========================================
# 3. CALENDAR & DISCOUNT CALCULATIONS
# ==========================================

def _calendar_total_days(month, day):
    return (month - 1) * 30 + day


def is_stock_unlocked(game_state, entry):
    """Checks if the current calendar date has reached the entry's unlock date."""
    current = _calendar_total_days(game_state.month, game_state.day)
    req = _calendar_total_days(entry.get("min_month", 1), entry.get("min_day", 1))
    return current >= req


def get_shop_discount_info(game_state, characters, shop_id):
    """
    Computes shop discount from Protagonist Charisma (max 10%)
    + Shopkeeper Social Link Rank (max 25%), capped at 35% total.
    """
    shop = SHOPS.get(shop_id)
    if not shop:
        return {"total_pct": 0, "charisma_pct": 0, "rank_pct": 0, "owner_name": None, "owner_angry": False}

    charisma = game_state.social_stats.get("charisma", 1)
    charisma_pct = min(10, max(0, charisma))

    rank_pct = 0
    owner_name = None
    owner_angry = False

    owner_id = shop.get("owner_char_id")
    if owner_id and owner_id in characters:
        owner = characters[owner_id]
        owner_name = owner.name
        if owner.is_social:
            if owner.social.mood == "ANGRY":
                owner_angry = True
                rank_pct = 0
            else:
                rank_pct = min(25, max(0, owner.social.rank))

    total_pct = min(35, charisma_pct + rank_pct)
    return {
        "total_pct": total_pct,
        "charisma_pct": charisma_pct,
        "rank_pct": rank_pct,
        "owner_name": owner_name,
        "owner_angry": owner_angry,
    }


def get_discounted_price(base_price, discount_pct):
    if base_price <= 0:
        return 0
    return max(1, int(round(base_price * (1.0 - (discount_pct / 100.0)))))


# ==========================================
# 4. CATALOG QUERIES
# ==========================================

def get_shop_catalog(game_state, characters, shop_id, sfw_mode=False):
    """Returns currently unlocked stock for a shop, filtered by calendar and SFW mode."""
    shop = SHOPS.get(shop_id)
    if not shop:
        return []

    discount = get_shop_discount_info(game_state, characters, shop_id)["total_pct"]
    catalog = []

    for entry in shop.get("stock", []):
        if not is_stock_unlocked(game_state, entry):
            continue
        if sfw_mode and entry.get("is_nsfw", False):
            continue

        kind = entry.get("kind", "item")
        obj_id = entry["id"]

        if kind == "outfit":
            data = OUTFITS.get(obj_id)
            if not data:
                continue
            if sfw_mode and data.get("is_nsfw", False):
                continue
            base_price = data.get("price", 0)
            catalog.append({
                "kind": "outfit",
                "id": obj_id,
                "data": data,
                "base_price": base_price,
                "final_price": get_discounted_price(base_price, discount),
                "owned_qty": 0,
            })
        else:
            data = ITEMS.get(obj_id)
            if not data:
                continue
            if sfw_mode and data.get("is_nsfw", False):
                continue
            base_price = data.get("price", 0)
            cat = data.get("category")
            owned = game_state.inventory.get(cat, {}).get(obj_id, 0)
            catalog.append({
                "kind": "item",
                "id": obj_id,
                "data": data,
                "base_price": base_price,
                "final_price": get_discounted_price(base_price, discount),
                "owned_qty": owned,
            })

    return catalog


def get_sellable_inventory(game_state):
    """Returns all player-owned items that can be sold (excludes key_items and unsellables)."""
    sellable = []
    for cat, items_dict in game_state.inventory.items():
        if cat == "key_items":
            continue
        for item_id, qty in items_dict.items():
            if qty <= 0:
                continue
            sell_price = get_sell_price(item_id)
            data = get_item(item_id)
            if sell_price > 0 and data:
                sellable.append({
                    "id": item_id,
                    "category": cat,
                    "quantity": qty,
                    "sell_price": sell_price,
                    "data": data,
                })
    sellable.sort(key=lambda e: (e["category"], e["data"]["name"]))
    return sellable


# ==========================================
# 5. BUY & SELL TRANSACTIONS
# ==========================================

def buy_item(game_state, characters, shop_id, item_id, quantity=1, sfw_mode=False):
    """Purchases quantity of an item from shop_id."""
    if quantity <= 0:
        return {"success": False, "reason": "Invalid quantity."}

    catalog = get_shop_catalog(game_state, characters, shop_id, sfw_mode=sfw_mode)
    entry = next((e for e in catalog if e["kind"] == "item" and e["id"] == item_id), None)
    if not entry:
        return {"success": False, "reason": "Item is not available in this shop."}

    total_cost = entry["final_price"] * quantity
    if game_state.money < total_cost:
        return {"success": False, "reason": "Not enough money (${} required).".format(total_cost)}

    game_state.money -= total_cost
    game_state.add_item(entry["data"]["category"], item_id, quantity)

    return {
        "success": True,
        "total_cost": total_cost,
        "message": "Bought {} x{} for ${}.".format(entry["data"]["name"], quantity, total_cost),
    }


def buy_outfit(game_state, characters, shop_id, outfit_id, target_char_id, sfw_mode=False):
    """Purchases an outfit and unlocks it directly in an ALLY or ROMANCE NPC's wardrobe."""
    target = characters.get(target_char_id)
    if not target or not target.is_romanceable:
        return {"success": False, "reason": "Selected character cannot wear custom outfits."}

    catalog = get_shop_catalog(game_state, characters, shop_id, sfw_mode=sfw_mode)
    entry = next((e for e in catalog if e["kind"] == "outfit" and e["id"] == outfit_id), None)
    if not entry:
        return {"success": False, "reason": "Outfit is not available in this shop."}

    if outfit_id in target.adult.unlocked_outfits:
        return {"success": False, "reason": "{} already owns this outfit.".format(target.name)}

    allowed = entry["data"].get("allowed_chars")
    if allowed and target.char_id not in allowed:
        return {"success": False, "reason": "{} cannot wear this outfit.".format(target.name)}

    cost = entry["final_price"]
    if game_state.money < cost:
        return {"success": False, "reason": "Not enough money (${} required).".format(cost)}

    unlock_res = unlock_outfit_for_npc(target, outfit_id)
    if not unlock_res["success"]:
        return unlock_res

    game_state.money -= cost
    return {
        "success": True,
        "total_cost": cost,
        "message": "Bought '{}' for {} (${}).".format(entry["data"]["name"], target.name, cost),
    }


def sell_item(game_state, item_id, quantity=1):
    """Sells quantity of an owned item for 50% of its base price."""
    if quantity <= 0:
        return {"success": False, "reason": "Invalid quantity."}

    item = get_item(item_id)
    sell_price = get_sell_price(item_id)
    if not item or sell_price <= 0:
        return {"success": False, "reason": "This item cannot be sold."}

    cat = item["category"]
    owned = game_state.inventory.get(cat, {}).get(item_id, 0)
    if owned < quantity:
        return {"success": False, "reason": "Not enough items to sell."}

    total_gain = sell_price * quantity
    game_state.remove_item(cat, item_id, quantity)
    game_state.money += total_gain

    return {
        "success": True,
        "total_gain": total_gain,
        "message": "Sold {} x{} for ${}.".format(item["name"], quantity, total_gain),
    }