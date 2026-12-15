from core.characters import MOODS
from systems.routine import get_due_deadlines


# ==========================================
# CONSTANTS & BALANCE TABLES
# ==========================================

# Ordered from worst (0) to best (3) for easy step shifting
MOOD_SCALE = ("ANGRY", "ANNOYED", "NEUTRAL", "HAPPY")

GIFT_EFFECTS = {
    "love":    {"affinity": 25, "mood_shift": 2},
    "like":    {"affinity": 12, "mood_shift": 1},
    "neutral": {"affinity": 4,  "mood_shift": 0},
    "dislike": {"affinity": -8, "mood_shift": -1},
    "hate":    {"affinity": -20, "mood_shift": -2},
}

# Dynamic registry for rank-up event triggers.
# Key: (char_id, target_rank) -> dict of requirements + Ren'Py label.
# Populated by private scripts via register_rank_up_event().
RANK_UP_EVENTS = {}


# ==========================================
# AFFINITY & MOOD HELPERS
# ==========================================

def get_affinity_threshold(current_rank):
    """Affinity points required to unlock the next rank-up event (scales 0 to 50+)."""
    return 20 + (current_rank * 10)


def calculate_affinity_gain(game_state, base_amount):
    """Applies Charisma multiplier to positive affinity gains."""
    if base_amount <= 0:
        return int(base_amount)
    charisma = game_state.social_stats.get("charisma", 1)
    multiplier = 1.0 + (charisma * 0.05)
    return int(round(base_amount * multiplier))


def shift_mood(character, steps):
    """Moves NPC mood up or down along MOOD_SCALE. Returns (old_mood, new_mood)."""
    if not character.is_social:
        return None, None

    old_mood = character.social.mood
    try:
        idx = MOOD_SCALE.index(old_mood)
    except ValueError:
        idx = 2  # Default to NEUTRAL

    new_idx = max(0, min(len(MOOD_SCALE) - 1, idx + steps))
    new_mood = MOOD_SCALE[new_idx]
    character.social.mood = new_mood
    return old_mood, new_mood


def modify_affinity(game_state, character, base_amount):
    """Modifies NPC affinity (with Charisma bonus if positive). Returns actual delta."""
    if not character.is_social:
        return 0

    delta = calculate_affinity_gain(game_state, base_amount)
    character.social.affinity = max(0, character.social.affinity + delta)
    return delta


# ==========================================
# GIFTS & HANGOUTS (DAILY INTERACTIONS)
# ==========================================

def give_gift(game_state, character, item_id):
    """
    Consumes 1 gift from inventory, evaluates NPC preference,
    updates affinity & mood, and returns HUD notifications.
    """
    if not character.is_social:
        return {"success": False, "reason": "This character cannot receive gifts.", "notifications": []}

    if game_state.inventory["gifts"].get(item_id, 0) <= 0:
        return {"success": False, "reason": "You don't have this gift.", "notifications": []}

    game_state.remove_item("gifts", item_id, 1)
    tier = character.social.evaluate_gift(item_id)
    effect = GIFT_EFFECTS.get(tier, GIFT_EFFECTS["neutral"])

    affinity_delta = modify_affinity(game_state, character, effect["affinity"])
    old_mood, new_mood = shift_mood(character, effect["mood_shift"])

    notifications = []
    if affinity_delta != 0:
        sign = "+" if affinity_delta > 0 else ""
        notifications.append("{} Affinity {}{}".format(character.name, sign, affinity_delta))

    if new_mood != old_mood:
        notifications.append("{} is now {}".format(character.name, new_mood.replace("_", " ").title()))

    return {
        "success": True,
        "tier": tier,
        "affinity_delta": affinity_delta,
        "old_mood": old_mood,
        "new_mood": new_mood,
        "notifications": notifications,
    }


def hang_out_with_npc(game_state, character, base_affinity=15, stamina_cost=10, periods_consumed=1):
    """
    Spends free time with an NPC to build affinity and calm negative moods.
    Advances the clock and returns due deadlines if the day rolls over.
    """
    if game_state.in_dungeon:
        return {"success": False, "reason": "Cannot hang out inside a dungeon.", "notifications": []}

    if not character.is_social:
        return {"success": False, "reason": "You cannot hang out with this character.", "notifications": []}

    if game_state.stamina < stamina_cost:
        return {"success": False, "reason": "Not enough Stamina ({} required).".format(stamina_cost), "notifications": []}

    notifications = []

    if stamina_cost > 0:
        game_state.modify_stamina(-stamina_cost)
        notifications.append("Stamina -{}".format(stamina_cost))

    affinity_delta = modify_affinity(game_state, character, base_affinity)
    notifications.append("{} Affinity +{}".format(character.name, affinity_delta))

    # Spending time calms ANGRY/ANNOYED NPCs or lifts NEUTRAL -> HAPPY
    old_mood, new_mood = shift_mood(character, 1)
    if new_mood != old_mood:
        notifications.append("{} is now {}".format(character.name, new_mood.replace("_", " ").title()))

    day_changed = game_state.advance_period(periods_consumed)
    due_deadlines = get_due_deadlines(game_state) if day_changed else []

    return {
        "success": True,
        "affinity_delta": affinity_delta,
        "old_mood": old_mood,
        "new_mood": new_mood,
        "day_changed": day_changed,
        "due_deadlines": due_deadlines,
        "notifications": notifications,
    }


# ==========================================
# RANK-UP EVENTS & TRIGGERS
# ==========================================

def register_rank_up_event(
    char_id,
    target_rank,
    event_label,
    allowed_periods=None,
    allowed_weekdays=None,
    required_location=None,
    social_stat_reqs=None,
    meter_reqs=None,
    required_flags=None,
    min_affinity=None,
):
    """
    Registers trigger conditions for an NPC's rank-up event.
    Call this inside init python blocks in eventsPrivate/.
    """
    RANK_UP_EVENTS[(char_id, target_rank)] = {
        "event_label": event_label,
        "allowed_periods": tuple(allowed_periods) if allowed_periods else None,
        "allowed_weekdays": tuple(allowed_weekdays) if allowed_weekdays else None,
        "required_location": required_location,
        "social_stat_reqs": social_stat_reqs or {},
        "meter_reqs": meter_reqs or {},       # e.g., {"trust": 20, "corruption": -10}
        "required_flags": required_flags or [],
        "min_affinity": min_affinity,         # Overrides default threshold if set
    }


def check_rank_up_trigger(game_state, character, ignore_location=False):
    """
    Validates ALL conditions for the NPC's next rank-up event:
    mood != ANGRY, affinity threshold, period, weekday, location, social stats, meters, flags.
    Returns (can_trigger: bool, reason_or_label: str, event_data: dict|None).
    """
    if not character.is_social:
        return False, "Character has no Social Link.", None

    if not character.social.can_rank_up():
        return False, "{} is angry with you. Calm them down first.".format(character.name), None

    next_rank = character.social.rank + 1
    event = RANK_UP_EVENTS.get((character.char_id, next_rank))
    if not event:
        return False, "No rank-up event available for Rank {} yet.".format(next_rank), None

    req_affinity = event["min_affinity"]
    if req_affinity is None:
        req_affinity = get_affinity_threshold(character.social.rank)

    if character.social.affinity < req_affinity:
        missing = req_affinity - character.social.affinity
        return False, "Need {} more affinity for Rank {}.".format(missing, next_rank), event

    if event["allowed_periods"] and game_state.current_period not in event["allowed_periods"]:
        return False, "Not the right time of day for this event.", event

    if event["allowed_weekdays"] and game_state.current_weekday not in event["allowed_weekdays"]:
        return False, "Not available on {}.".format(game_state.current_weekday), event

    if not ignore_location and event["required_location"] and game_state.current_location != event["required_location"]:
        return False, "Must be at the right location.", event

    for stat, min_val in event["social_stat_reqs"].items():
        if game_state.social_stats.get(stat, 0) < min_val:
            return False, "Requires {} Lv. {}.".format(stat.title(), min_val), event

    if event["meter_reqs"]:
        if not character.is_romanceable:
            return False, "Character does not support romance meters.", event
        for meter, req_val in event["meter_reqs"].items():
            current_val = character.adult.meters.get(meter, 0)
            if req_val >= 0 and current_val < req_val:
                return False, "Requires higher {}.".format(meter.title()), event
            if req_val < 0 and current_val > req_val:
                return False, "Requires lower {}.".format(meter.title()), event

    for flag in event["required_flags"]:
        if not game_state.flags.get(flag, False):
            return False, "Missing story prerequisite.", event

    return True, event["event_label"], event


def complete_rank_up(character, consume_affinity=True):
    """Advances the NPC's rank after their rank-up scene finishes."""
    if not character.is_social:
        return {"success": False, "notifications": []}

    threshold = get_affinity_threshold(character.social.rank)
    if consume_affinity:
        character.social.affinity = max(0, character.social.affinity - threshold)

    character.social.rank += 1
    notifications = ["{} reached Rank {}!".format(character.name, character.social.rank)]

    # Hook for combat combo maneuvers on AllyNPC
    combo_unlocked = character.category == "ALLY" and character.social.rank in (5, 10, 20, 35, 50)
    if combo_unlocked:
        notifications.append("New Combo Maneuver unlocked with {}!".format(character.name))

    return {
        "success": True,
        "new_rank": character.social.rank,
        "combo_unlocked": combo_unlocked,
        "notifications": notifications,
    }


# ==========================================
# ADULT / TRAINER METERS & OUTFITS (ISOLATED)
# ==========================================

def apply_meter_changes(character, changes_dict):
    """
    Safely applies a dict of meter deltas to ALLY/ROMANCE characters.
    Example: apply_meter_changes(npc, {"trust": 5, "desire": 3, "submission": -2})
    """
    if not character.is_romanceable:
        return {"success": False, "notifications": []}

    notifications = []
    for meter, delta in changes_dict.items():
        if meter in character.adult.meters and delta != 0:
            character.adult.modify_meter(meter, delta)
            sign = "+" if delta > 0 else ""
            notifications.append("{} {} {}{}".format(character.name, meter.title(), sign, delta))

    return {"success": True, "notifications": notifications}


def try_change_outfit(character, outfit_id, min_exhibitionism=0):
    """Attempts to equip an outfit. Only works for ALLY and ROMANCE."""
    if not character.is_romanceable:
        return {"success": False, "reason": "Outfit customization is not available for this character."}

    if outfit_id not in character.adult.unlocked_outfits:
        return {"success": False, "reason": "Outfit is not unlocked yet."}

    if character.adult.meters["exhibitionism"] < min_exhibitionism:
        return {
            "success": False,
            "reason": "{} refuses to wear this (Exhibitionism {} required).".format(
                character.name, min_exhibitionism
            ),
        }

    character.adult.equip_outfit(outfit_id, min_exhibitionism=min_exhibitionism)
    return {"success": True, "outfit": outfit_id}


def send_phone_invite(game_state, char_id, title, body, target_location=None, event_label=None):
    """Adds a message/invite to the in-game smartphone (supports fast-travel to event)."""
    game_state.unread_messages.append({
        "from": char_id,
        "title": title,
        "body": body,
        "target_location": target_location,
        "event_label": event_label,
        "day": game_state.day,
        "period": game_state.current_period,
    })