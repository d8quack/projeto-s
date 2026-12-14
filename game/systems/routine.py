# game/systems/routine.py
from core.state import TIME_PERIODS


# ==========================================
# DAILY ACTIVITIES REGISTRY (DATA-DRIVEN)
# ==========================================
# Add or tweak activities here without touching logic code.

ACTIVITIES = {
    "study_dorm": {
        "name": "Study in Dorm",
        "description": "Review lecture notes to improve Intellect.",
        "allowed_periods": ("MORNING", "AFTERNOON", "EVENING", "LATE_NIGHT"),
        "allowed_locations": ("dorm_room",),
        "stamina_cost": 15,
        "money_cost": 0,
        "money_reward": 0,
        "stat_gains": {"intellect": 2},
        "stat_requirements": {},
        "periods_consumed": 1,
    },
    "study_library": {
        "name": "Study at the Library",
        "description": "Focused study session with reference books.",
        "allowed_periods": ("MORNING", "AFTERNOON", "EVENING"),
        "allowed_locations": ("university_library",),
        "stamina_cost": 20,
        "money_cost": 0,
        "money_reward": 0,
        "stat_gains": {"intellect": 3},
        "stat_requirements": {},
        "periods_consumed": 1,
    },
    "train_gym": {
        "name": "Work Out at the Gym",
        "description": "Heavy training to build Strength and Technique.",
        "allowed_periods": ("MORNING", "AFTERNOON", "EVENING"),
        "allowed_locations": ("campus_gym",),
        "stamina_cost": 30,
        "money_cost": 15,
        "money_reward": 0,
        "stat_gains": {"strength": 2, "technique": 1},
        "stat_requirements": {},
        "periods_consumed": 1,
    },
    "work_cafe": {
        "name": "Part-Time Shift (Cafe)",
        "description": "Serve customers to earn money and improve Charisma.",
        "allowed_periods": ("AFTERNOON", "EVENING"),
        "allowed_locations": ("commercial_district",),
        "stamina_cost": 25,
        "money_cost": 0,
        "money_reward": 120,
        "stat_gains": {"charisma": 1},
        "stat_requirements": {},
        "periods_consumed": 1,
    },
    "work_heavy_labor": {
        "name": "Warehouse Shift",
        "description": "Demanding physical labor with high pay.",
        "allowed_periods": ("MORNING", "AFTERNOON"),
        "allowed_locations": ("commercial_district",),
        "stamina_cost": 40,
        "money_cost": 0,
        "money_reward": 220,
        "stat_gains": {"strength": 1},
        "stat_requirements": {"strength": 3},
        "periods_consumed": 1,
    },
    "work_workshop": {
        "name": "Repair Shop Assistant",
        "description": "Precision repair work for good pay and Technique.",
        "allowed_periods": ("AFTERNOON", "EVENING"),
        "allowed_locations": ("university_workshop",),
        "stamina_cost": 25,
        "money_cost": 0,
        "money_reward": 180,
        "stat_gains": {"technique": 2},
        "stat_requirements": {"technique": 3},
        "periods_consumed": 1,
    },
    "rest_dorm": {
        "name": "Take a Nap",
        "description": "Rest for a period to recover Stamina.",
        "allowed_periods": ("MORNING", "AFTERNOON", "EVENING"),
        "allowed_locations": ("dorm_room",),
        "stamina_cost": -45,  # Negative cost restores stamina
        "money_cost": 0,
        "money_reward": 0,
        "stat_gains": {},
        "stat_requirements": {},
        "periods_consumed": 1,
    },
}


# ==========================================
# ACTIVITY VALIDATION & EXECUTION
# ==========================================

def can_perform_activity(game_state, activity_id, ignore_location=False):
    """Checks all requirements. Returns (bool, reason_string)."""
    if game_state.in_dungeon:
        return False, "Cannot perform daily activities while inside a dungeon."

    activity = ACTIVITIES.get(activity_id)
    if not activity:
        return False, "Activity not found."

    if game_state.current_period not in activity["allowed_periods"]:
        return False, "Not available during {}.".format(game_state.current_period.replace("_", " ").title())

    allowed_locs = activity.get("allowed_locations")
    if not ignore_location and allowed_locs and game_state.current_location not in allowed_locs:
        return False, "You must be at the right location for this activity."

    stamina_cost = activity.get("stamina_cost", 0)
    if stamina_cost > 0 and game_state.stamina < stamina_cost:
        return False, "Not enough Stamina ({} required).".format(stamina_cost)

    money_cost = activity.get("money_cost", 0)
    if money_cost > 0 and game_state.money < money_cost:
        return False, "Not enough money (${} required).".format(money_cost)

    for stat, min_val in activity.get("stat_requirements", {}).items():
        if game_state.social_stats.get(stat, 0) < min_val:
            return False, "Requires {} Lv. {}.".format(stat.title(), min_val)

    return True, ""


def get_available_activities(game_state, ignore_location=False):
    """Returns a list of (activity_id, activity_data, is_allowed, reason) for UI menus."""
    results = []
    for act_id, data in ACTIVITIES.items():
        if not ignore_location:
            allowed_locs = data.get("allowed_locations")
            if allowed_locs and game_state.current_location not in allowed_locs:
                continue
        allowed, reason = can_perform_activity(game_state, act_id, ignore_location=ignore_location)
        results.append({
            "id": act_id,
            "data": data,
            "allowed": allowed,
            "reason": reason,
        })
    return results


def perform_activity(game_state, activity_id, ignore_location=False):
    """
    Executes a daily activity, updates GameState, advances time,
    and returns a structured summary for HUD notifications.
    """
    allowed, reason = can_perform_activity(game_state, activity_id, ignore_location=ignore_location)
    if not allowed:
        return {"success": False, "reason": reason, "notifications": []}

    activity = ACTIVITIES[activity_id]
    notifications = []

    # 1. Stamina
    stamina_cost = activity.get("stamina_cost", 0)
    if stamina_cost != 0:
        game_state.modify_stamina(-stamina_cost)
        if stamina_cost > 0:
            notifications.append("Stamina -{}".format(stamina_cost))
        else:
            notifications.append("Stamina +{}".format(abs(stamina_cost)))

    # 2. Economy
    net_money = activity.get("money_reward", 0) - activity.get("money_cost", 0)
    if net_money != 0:
        game_state.money = max(0, game_state.money + net_money)
        sign = "+" if net_money > 0 else "-"
        notifications.append("Money {}${}".format(sign, abs(net_money)))

    # 3. Social Stats
    for stat, gain in activity.get("stat_gains", {}).items():
        game_state.modify_social_stat(stat, gain)
        notifications.append("{} +{}".format(stat.title(), gain))

    # 4. Time Progression
    day_changed = game_state.advance_period(activity.get("periods_consumed", 1))
    due_deadlines = get_due_deadlines(game_state) if day_changed else []

    return {
        "success": True,
        "activity_id": activity_id,
        "activity_name": activity["name"],
        "day_changed": day_changed,
        "due_deadlines": due_deadlines,
        "notifications": notifications,
    }


def sleep_until_morning(game_state):
    """Ends the current day immediately, advancing to next MORNING and restoring stamina."""
    remaining_periods = len(TIME_PERIODS) - game_state.period_idx
    game_state.advance_period(remaining_periods)
    due_deadlines = get_due_deadlines(game_state)

    return {
        "success": True,
        "day_changed": True,
        "due_deadlines": due_deadlines,
        "notifications": ["Stamina fully restored."],
    }


# ==========================================
# DEADLINES & ACADEMIC EXAMS
# ==========================================

def register_deadline(game_state, deadline_id, title, day, month, event_label=None):
    """Registers a calendar deadline (e.g., exam or main story cutoff)."""
    game_state.deadlines[deadline_id] = {
        "title": title,
        "day": day,
        "month": month,
        "completed": False,
        "event_label": event_label,
    }


def get_days_until_deadline(game_state, deadline_id):
    """Returns remaining days (30-day calendar months). Negative if overdue."""
    dl = game_state.deadlines.get(deadline_id)
    if not dl:
        return None
    current_total = (game_state.month - 1) * 30 + game_state.day
    target_total = (dl["month"] - 1) * 30 + dl["day"]
    return target_total - current_total


def get_due_deadlines(game_state):
    """Returns incomplete deadlines occurring today (or overdue)."""
    due = []
    for dl_id, dl in game_state.deadlines.items():
        if not dl.get("completed", False):
            remaining = get_days_until_deadline(game_state, dl_id)
            if remaining is not None and remaining <= 0:
                due.append({"id": dl_id, "data": dl, "remaining": remaining})
    return due


def evaluate_exam(game_state, exam_id, correct_answers, total_questions):
    """
    Evaluates a university exam weighted by Intellect.
    High grades grant scholarship money, Charisma bonus, and unlock academic flags.
    """
    if total_questions <= 0:
        raw_score = 0.0
    else:
        raw_score = (float(correct_answers) / float(total_questions)) * 100.0

    intellect = game_state.social_stats.get("intellect", 1)
    intellect_bonus = min(20, intellect * 2)
    final_score = min(100, int(round(raw_score + intellect_bonus)))

    if final_score >= 90:
        grade, money_bonus, charisma_bonus = "S", 500, 3
    elif final_score >= 80:
        grade, money_bonus, charisma_bonus = "A", 300, 2
    elif final_score >= 65:
        grade, money_bonus, charisma_bonus = "B", 100, 1
    elif final_score >= 50:
        grade, money_bonus, charisma_bonus = "C", 0, 0
    else:
        grade, money_bonus, charisma_bonus = "F", 0, 0

    notifications = ["Exam Result: {} ({}%)".format(grade, final_score)]

    if money_bonus > 0:
        game_state.money += money_bonus
        notifications.append("Scholarship +${}".format(money_bonus))

    if charisma_bonus > 0:
        game_state.modify_social_stat("charisma", charisma_bonus)
        notifications.append("Charisma +{}".format(charisma_bonus))

    # Unlock exclusive academic NPC interactions for top grades
    if grade in ("S", "A"):
        game_state.flags["academic_honors_{}".format(exam_id)] = True
        game_state.flags["is_top_student"] = True

    if exam_id in game_state.deadlines:
        game_state.deadlines[exam_id]["completed"] = True

    return {
        "exam_id": exam_id,
        "raw_score": int(round(raw_score)),
        "intellect_bonus": intellect_bonus,
        "final_score": final_score,
        "grade": grade,
        "money_bonus": money_bonus,
        "charisma_bonus": charisma_bonus,
        "notifications": notifications,
    }