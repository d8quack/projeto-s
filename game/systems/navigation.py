# game/systems/navigation.py
from core.characters import COMBAT_ROWS


# ==========================================
# 1. OVERWORLD MAP (REGIONS & SUB-LOCATIONS)
# ==========================================

WORLD_REGIONS = {
    "dormitory": {
        "name": "Student Dormitory",
        "description": "Your living quarters and crafting desk.",
        "map_pos": (0.20, 0.35),
        "locations": {
            "dorm_room": {
                "name": "Your Room",
                "allowed_periods": ("MORNING", "AFTERNOON", "EVENING", "LATE_NIGHT"),
                "bg": "bg_dorm_room",
                "has_crafting": True,
                "can_sleep": True,
            },
            "dorm_lounge": {
                "name": "Common Lounge",
                "allowed_periods": ("MORNING", "AFTERNOON", "EVENING"),
                "bg": "bg_dorm_lounge",
            },
        },
    },
    "university": {
        "name": "University Campus",
        "description": "Classrooms, library, gym, and workshop.",
        "map_pos": (0.50, 0.28),
        "locations": {
            "university_library": {
                "name": "Main Library",
                "allowed_periods": ("MORNING", "AFTERNOON", "EVENING"),
                "bg": "bg_library",
            },
            "campus_gym": {
                "name": "Campus Gym",
                "allowed_periods": ("MORNING", "AFTERNOON", "EVENING"),
                "bg": "bg_gym",
            },
            "university_workshop": {
                "name": "Engineering Workshop",
                "allowed_periods": ("AFTERNOON", "EVENING"),
                "bg": "bg_workshop",
                "has_crafting": True,
            },
        },
    },
    "commercial": {
        "name": "Commercial District",
        "description": "Shops, part-time jobs, and hangouts.",
        "map_pos": (0.78, 0.45),
        "locations": {
            "commercial_district": {
                "name": "Main Street & Cafe",
                "allowed_periods": ("MORNING", "AFTERNOON", "EVENING"),
                "bg": "bg_commercial",
            },
            "weapon_shop": {
                "name": "Armory & Gear",
                "allowed_periods": ("AFTERNOON", "EVENING"),
                "bg": "bg_weapon_shop",
                "shop_id": "weapons",
            },
            "gift_shop": {
                "name": "Boutique & Gifts",
                "allowed_periods": ("MORNING", "AFTERNOON", "EVENING"),
                "bg": "bg_gift_shop",
                "shop_id": "gifts",
            },
        },
    },
    "dungeon_zone": {
        "name": "Rift Entrance",
        "description": "Gateway to the Dungeons. Prepare your party first.",
        "map_pos": (0.50, 0.72),
        "locations": {
            "rift_hub": {
                "name": "Threshold Gate",
                "allowed_periods": ("AFTERNOON", "EVENING", "LATE_NIGHT"),
                "bg": "bg_rift_hub",
                "is_dungeon_entrance": True,
            },
        },
    },
}


# ==========================================
# 2. DUNGEONS REGISTRY (PALACE & MEMENTOS STYLE)
# ==========================================
# dungeon_type: "PALACE" (story-driven) or "MEMENTOS" (deep/repeatable sectors)

DUNGEONS = {
    "mementos_depths": {
        "name": "The Hollow Subway",
        "dungeon_type": "MEMENTOS",
        "description": "Endless shifting corridors scaling in danger with depth.",
        "entry_room": "sector_1_platform",
        "rooms": {
            "sector_1_platform": {
                "name": "Sector 1 - Entry Platform",
                "depth": 1,
                "is_checkpoint": True,
                "enemy_level": 0,
                "connections": ["sector_1_tunnel_a"],
                "map_pos": (0.15, 0.50),
            },
            "sector_1_tunnel_a": {
                "name": "Sector 1 - Dim Tunnel",
                "depth": 1,
                "is_checkpoint": False,
                "enemy_level": 1,
                "connections": ["sector_1_platform", "sector_1_junction", "sector_1_vault"],
                "map_pos": (0.38, 0.50),
            },
            "sector_1_vault": {
                "name": "Sector 1 - Storage Side-Room",
                "depth": 2,
                "is_checkpoint": False,
                "enemy_level": 2,
                "connections": ["sector_1_tunnel_a"],
                "map_pos": (0.38, 0.22),
            },
            "sector_1_junction": {
                "name": "Sector 1 - Safe Station",
                "depth": 2,
                "is_checkpoint": True,
                "enemy_level": 0,
                "connections": ["sector_1_tunnel_a", "sector_2_hall"],
                "map_pos": (0.65, 0.50),
            },
            "sector_2_hall": {
                "name": "Sector 2 - Deep Concourse",
                "depth": 3,
                "is_checkpoint": False,
                "enemy_level": 4,
                "connections": ["sector_1_junction"],
                "map_pos": (0.85, 0.50),
            },
        },
    },
    "palace_campus_shadow": {
        "name": "Shattered Ivory Tower",
        "dungeon_type": "PALACE",
        "description": "A distorted reflection of the University.",
        "entry_room": "tower_foyer",
        "rooms": {
            "tower_foyer": {
                "name": "Foyer (Safe Room)",
                "depth": 1,
                "is_checkpoint": True,
                "enemy_level": 0,
                "connections": ["west_wing"],
                "map_pos": (0.20, 0.70),
            },
            "west_wing": {
                "name": "West Lecture Hall",
                "depth": 2,
                "is_checkpoint": False,
                "enemy_level": 3,
                "connections": ["tower_foyer", "dean_antechamber"],
                "map_pos": (0.50, 0.50),
            },
            "dean_antechamber": {
                "name": "Upper Safe Room",
                "depth": 3,
                "is_checkpoint": True,
                "enemy_level": 0,
                "connections": ["west_wing"],
                "map_pos": (0.80, 0.25),
            },
        },
    },
}


# ==========================================
# 3. DYNAMIC NPC SCHEDULE REGISTRY
# ==========================================
# Format: NPC_SCHEDULES[char_id] = [
#     {"location": "university_library", "periods": ("MORNING", "AFTERNOON"),
#      "weekdays": None, "seasons": None}
# ]

NPC_SCHEDULES = {}


def register_npc_schedule(char_id, location_id, periods=None, weekdays=None, seasons=None):
    """Registers when and where an NPC appears on the Overworld map."""
    NPC_SCHEDULES.setdefault(char_id, []).append({
        "location": location_id,
        "periods": tuple(periods) if periods else None,
        "weekdays": tuple(weekdays) if weekdays else None,
        "seasons": tuple(seasons) if seasons else None,
    })


def get_npcs_at_location(game_state, characters, location_id):
    """Returns a list of NPC character objects currently at location_id."""
    present = []
    for char_id, rules in NPC_SCHEDULES.items():
        npc = characters.get(char_id)
        if not npc or not npc.is_social:
            continue
        for rule in rules:
            if rule["location"] != location_id:
                continue
            if rule["periods"] and game_state.current_period not in rule["periods"]:
                continue
            if rule["weekdays"] and game_state.current_weekday not in rule["weekdays"]:
                continue
            if rule["seasons"] and game_state.current_season not in rule["seasons"]:
                continue
            present.append(npc)
            break
    return present


# ==========================================
# 4. OVERWORLD NAVIGATION HELPERS
# ==========================================

def get_available_sublocations(game_state, region_id):
    """Returns sub-locations in a region open during the current time period."""
    region = WORLD_REGIONS.get(region_id)
    if not region:
        return []

    available = []
    for loc_id, data in region["locations"].items():
        is_open = game_state.current_period in data.get("allowed_periods", ())
        available.append({
            "id": loc_id,
            "data": data,
            "is_open": is_open,
        })
    return available


def travel_to_overworld_location(game_state, location_id):
    """Moves player to an open Overworld location (does not consume a time period)."""
    if game_state.in_dungeon:
        return {"success": False, "reason": "Exit the dungeon first."}

    for region in WORLD_REGIONS.values():
        if location_id in region["locations"]:
            loc = region["locations"][location_id]
            if game_state.current_period not in loc.get("allowed_periods", ()):
                return {"success": False, "reason": "{} is closed right now.".format(loc["name"])}
            game_state.current_location = location_id
            return {"success": True, "location_id": location_id, "location_data": loc}

    return {"success": False, "reason": "Location not found."}


# ==========================================
# 5. PRE-COMBAT PARTY & ROW MANAGEMENT
# ==========================================

def get_recruitable_allies(characters):
    """Returns all ALLY NPCs that have been recruited (know about dungeons)."""
    return [
        c for c in characters.values()
        if c.category == "ALLY" and getattr(c, "recruited", False)
    ]


def toggle_party_member(game_state, characters, char_id, max_party_size=4):
    """Adds or removes a recruited Ally from the active party."""
    if char_id == "protagonist":
        return {"success": False, "reason": "Protagonist cannot leave the party."}

    npc = characters.get(char_id)
    if not npc or npc.category != "ALLY" or not getattr(npc, "recruited", False):
        return {"success": False, "reason": "Character cannot join the dungeon party."}

    if char_id in game_state.party:
        game_state.party.remove(char_id)
        return {"success": True, "action": "removed", "message": "{} left the party.".format(npc.name)}

    if len(game_state.party) >= max_party_size:
        return {"success": False, "reason": "Party is full (max {} members).".format(max_party_size)}

    game_state.party.append(char_id)
    return {"success": True, "action": "added", "message": "{} joined the party!".format(npc.name)}


def set_character_row(character, row):
    """Sets default combat row (FRONT, MIDDLE, BACK) before entering combat."""
    if not character.can_fight or row not in COMBAT_ROWS:
        return False
    character.combat.row = row
    return True


# ==========================================
# 6. DUNGEON EXPLORATION, CHECKPOINTS & NOISE
# ==========================================

def _get_checkpoint_store(game_state):
    return game_state.flags.setdefault("discovered_checkpoints", {})


def _get_cleared_rooms_store(game_state):
    return game_state.flags.setdefault("dungeon_cleared_rooms", {})


def get_discovered_checkpoints(game_state, dungeon_id):
    store = _get_checkpoint_store(game_state)
    return list(store.get(dungeon_id, []))


def is_room_cleared(game_state, dungeon_id, room_id):
    cleared = _get_cleared_rooms_store(game_state)
    return room_id in cleared.get(dungeon_id, [])


def mark_room_cleared(game_state, dungeon_id, room_id):
    cleared = _get_cleared_rooms_store(game_state)
    room_list = cleared.setdefault(dungeon_id, [])
    if room_id not in room_list:
        room_list.append(room_id)


def enter_dungeon(game_state, dungeon_id, start_room_id=None):
    """Enters a dungeon at its entry room (or a previously discovered checkpoint)."""
    dungeon = DUNGEONS.get(dungeon_id)
    if not dungeon:
        return {"success": False, "reason": "Dungeon not found."}

    target_room = start_room_id or dungeon["entry_room"]
    if target_room not in dungeon["rooms"]:
        return {"success": False, "reason": "Invalid starting room."}

    game_state.in_dungeon = True
    game_state.current_dungeon = dungeon_id
    game_state.current_room = target_room
    game_state.noise_level = 0

    # Reset transient cleared rooms for a fresh run
    _get_cleared_rooms_store(game_state)[dungeon_id] = []

    if dungeon["rooms"][target_room].get("is_checkpoint"):
        cp_list = _get_checkpoint_store(game_state).setdefault(dungeon_id, [])
        if target_room not in cp_list:
            cp_list.append(target_room)

    return {"success": True, "dungeon": dungeon, "room": dungeon["rooms"][target_room]}


def evaluate_encounter_ambush(game_state, protagonist, room_enemy_level, player_initiated=False):
    """
    GDD Ambush Rules:
    - Overleveled (+5 levels): Enemies avoid direct clash -> PLAYER ambush if attacking.
    - Noise Level 4 (Max Alert): Automatic ENEMY ambush (unless player is overleveled).
    - Otherwise: PLAYER if player_initiated, else NONE.
    """
    is_overleveled = protagonist.combat.level >= (room_enemy_level + 5)

    if is_overleveled:
        return "PLAYER" if player_initiated else "AVOIDED"

    if game_state.noise_level >= 4:
        return "ENEMY"

    return "PLAYER" if player_initiated else "NONE"


def move_to_dungeon_room(game_state, protagonist, target_room_id):
    """
    Moves between connected dungeon rooms.
    Leaving a room with active enemies raises the Noise Meter (0 to 4).
    """
    if not game_state.in_dungeon:
        return {"success": False, "reason": "Not inside a dungeon."}

    dungeon_id = game_state.current_dungeon
    dungeon = DUNGEONS.get(dungeon_id)
    current_room_id = game_state.current_room
    current_room = dungeon["rooms"][current_room_id]

    if target_room_id not in current_room.get("connections", []):
        return {"success": False, "reason": "That room is not directly connected."}

    notifications = []

    # Leaving an uncleared enemy room without fighting raises Noise (+1)
    has_active_enemies = (
        current_room.get("enemy_level", 0) > 0
        and not is_room_cleared(game_state, dungeon_id, current_room_id)
    )
    is_overleveled = protagonist.combat.level >= (current_room.get("enemy_level", 0) + 5)

    if has_active_enemies and not is_overleveled:
        game_state.modify_noise(1)
        notifications.append("Sneaked past enemies! Noise Level: {}/4".format(game_state.noise_level))
        if game_state.noise_level >= 4:
            notifications.append("MAX ALERT! Enemies will ambush you!")

    # Advance into target room
    game_state.current_room = target_room_id
    target_room = dungeon["rooms"][target_room_id]

    # Discover checkpoint automatically upon entering
    if target_room.get("is_checkpoint"):
        cp_list = _get_checkpoint_store(game_state).setdefault(dungeon_id, [])
        if target_room_id not in cp_list:
            cp_list.append(target_room_id)
            notifications.append("Checkpoint Discovered: {}!".format(target_room["name"]))

    # Determine if an encounter triggers
    ambush_state = "NONE"
    encounter_ready = False
    if target_room.get("enemy_level", 0) > 0 and not is_room_cleared(game_state, dungeon_id, target_room_id):
        ambush_state = evaluate_encounter_ambush(game_state, protagonist, target_room["enemy_level"])
        encounter_ready = True

    return {
        "success": True,
        "room_id": target_room_id,
        "room_data": target_room,
        "encounter_ready": encounter_ready,
        "ambush_state": ambush_state,  # "PLAYER", "ENEMY", "NONE", or "AVOIDED"
        "notifications": notifications,
    }


def rest_at_checkpoint(game_state, characters):
    """Recovers HP, SP for active party and Stamina for protagonist at a Checkpoint."""
    if not game_state.in_dungeon:
        return {"success": False, "reason": "Not in a dungeon."}

    dungeon = DUNGEONS[game_state.current_dungeon]
    room = dungeon["rooms"][game_state.current_room]
    if not room.get("is_checkpoint"):
        return {"success": False, "reason": "You must be at a Checkpoint to rest."}

    for cid in game_state.party:
        member = characters.get(cid)
        if member and member.can_fight:
            member.combat.hp = member.combat.max_hp
            member.combat.sp = member.combat.max_sp

    game_state.stamina = game_state.max_stamina
    return {"success": True, "message": "Party HP, SP, and Stamina fully restored!"}


def fast_travel_checkpoint(game_state, target_checkpoint_id):
    """Teleports between discovered checkpoints while standing at a checkpoint."""
    if not game_state.in_dungeon:
        return {"success": False, "reason": "Not in a dungeon."}

    dungeon_id = game_state.current_dungeon
    dungeon = DUNGEONS[dungeon_id]
    current_room = dungeon["rooms"][game_state.current_room]

    if not current_room.get("is_checkpoint"):
        return {"success": False, "reason": "Dungeon Map fast-travel is only available at Checkpoints."}

    discovered = get_discovered_checkpoints(game_state, dungeon_id)
    if target_checkpoint_id not in discovered:
        return {"success": False, "reason": "Checkpoint not discovered yet."}

    game_state.current_room = target_checkpoint_id
    dest_name = dungeon["rooms"][target_checkpoint_id]["name"]
    return {"success": True, "room_id": target_checkpoint_id, "message": "Fast-traveled to {}.".format(dest_name)}


def exit_dungeon(game_state, return_location="rift_hub", consume_period=True):
    """Safely leaves the dungeon keeping all loot and resets noise."""
    game_state.in_dungeon = False
    game_state.current_dungeon = None
    game_state.current_room = None
    game_state.noise_level = 0
    game_state.current_location = return_location

    day_changed = False
    if consume_period:
        day_changed = game_state.advance_period(1)

    return {"success": True, "day_changed": day_changed}