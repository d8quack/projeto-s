# game/test_sandbox.rpy
# Full integration sandbox for testing Core, Routine, Relationships, Combat, Navigation, and Inventory.

# ==========================================
# 1. PLACEHOLDER BACKGROUNDS (REPLACE WITH YOUR ART)
# ==========================================

image bg_dorm_room = Solid("#1f2433")
image bg_dorm_lounge = Solid("#282c3d")
image bg_library = Solid("#2b231d")
image bg_gym = Solid("#1e2d24")
image bg_workshop = Solid("#2d271e")
image bg_commercial = Solid("#2d1f2b")
image bg_weapon_shop = Solid("#241b1b")
image bg_gift_shop = Solid("#332230")
image bg_rift_hub = Solid("#140d21")


# ==========================================
# 2. INIT SCHEDULES & SAMPLE RANK-UP EVENTS
# ==========================================

init 10 python:
    from core.characters import PlayerCharacter, AllyNPC, RomanceNPC, FriendlyNPC
    from systems.navigation import register_npc_schedule, WORLD_REGIONS, toggle_party_member, set_character_row
    from systems.relationships import register_rank_up_event, shift_mood, apply_meter_changes
    from systems.items import unlock_outfit_for_npc
    from systems.combat import EnemyCharacter

    # --- Dynamic NPC Schedules (appear in rooms based on period) ---
    register_npc_schedule("ally_test", "university_library", periods=("MORNING", "AFTERNOON"))
    register_npc_schedule("ally_test", "dorm_room", periods=("EVENING", "LATE_NIGHT"))
    register_npc_schedule("romance_test", "commercial_district", periods=("MORNING", "AFTERNOON", "EVENING"))
    register_npc_schedule("friendly_test", "weapon_shop", periods=("AFTERNOON", "EVENING"))
    register_npc_schedule("friendly_test", "dorm_lounge", periods=("MORNING",))

    # --- Sample Rank-Up Event (Ally Rank 1) ---
    register_rank_up_event(
        char_id="ally_test",
        target_rank=1,
        event_label="sandbox_ally_rank_1",
        allowed_periods=("MORNING", "AFTERNOON", "EVENING", "LATE_NIGHT"),
        required_location=None,
        social_stat_reqs={"charisma": 1},
        min_affinity=20,
    )

    # --- Sample Rank-Up Event (Romance Rank 1) ---
    register_rank_up_event(
        char_id="romance_test",
        target_rank=1,
        event_label="sandbox_romance_rank_1",
        allowed_periods=("MORNING", "AFTERNOON", "EVENING"),
        required_location="commercial_district",
        social_stat_reqs={"charisma": 1},
        min_affinity=20,
    )

    def _sandbox_get_location_info(loc_id):
        for region in WORLD_REGIONS.values():
            if loc_id in region["locations"]:
                return region["locations"][loc_id]
        return {"name": loc_id, "bg": "bg_dorm_room"}


# ==========================================
# 3. TOP EXPLORATION HUD (QUICK ACCESS)
# ==========================================

screen sandbox_hud():
    zorder 50
    $ loc_info = _sandbox_get_location_info(game_state.current_location)

    frame:
        pos (0.01, 0.01)
        xsize 0.98
        padding (16, 10)
        background Solid("#0d111acc")

        hbox:
            xfill True
            # Left: Calendar, Location & Resources
            vbox:
                spacing 2
                text "Day [game_state.day] ([game_state.current_weekday]) — [game_state.current_period] | [loc_info['name']]" size 20 bold True color "#88e0ff"
                text "Stamina: [game_state.stamina]/[game_state.max_stamina]  |  Money: $[game_state.money]  |  CHA:[game_state.social_stats['charisma']] INT:[game_state.social_stats['intellect']] CRG:[game_state.social_stats['courage']] TEC:[game_state.social_stats['technique']] STR:[game_state.social_stats['strength']]" size 16 color "#cccccc"

            # Right: Quick Action Buttons
            hbox:
                spacing 12
                xalign 1.0
                yalign 0.5
                textbutton "Map" action Call("open_overworld_map")
                textbutton "Bag" action ShowMenu("inventory_screen")
                textbutton "Party" action ShowMenu("sandbox_party_screen")
                textbutton "Debug" action ShowMenu("sandbox_debug_screen")


# ==========================================
# 4. PARTY & COMBAT ROW SCREEN
# ==========================================

screen sandbox_party_screen():
    modal True
    add Solid("#0f131ce6")

    frame:
        align (0.5, 0.5)
        xsize 760
        padding (28, 24)
        vbox:
            spacing 16
            text "PARTY & COMBAT FORMATION (FRONT / MIDDLE / BACK)" size 24 bold True color "#88e0ff"

            for cid, char in characters.items():
                if char.can_fight:
                    $ in_party = cid in game_state.party
                    $ recruited_ok = (char.category == "PLAYER") or getattr(char, "recruited", False)
                    frame:
                        xfill True
                        padding (14, 10)
                        hbox:
                            spacing 16
                            vbox:
                                xsize 260
                                text "[char.name] (Lv.[char.combat.level])" size 20 bold True
                                text "HP [char.combat.hp]/[char.combat.max_hp] | SP [char.combat.sp]/[char.combat.max_sp]" size 16 color "#cccccc"

                            # Row Selector
                            hbox:
                                spacing 6
                                yalign 0.5
                                for r in ("FRONT", "MIDDLE", "BACK"):
                                    textbutton "[r]":
                                        text_size 15
                                        selected (char.combat.row == r)
                                        action Function(set_character_row, char, r)

                            # Party Toggle (Allies only)
                            if char.category == "ALLY" and recruited_ok:
                                textbutton ("In Party" if in_party else "Add"):
                                    yalign 0.5
                                    selected in_party
                                    action Function(toggle_party_member, game_state, characters, cid)

            textbutton "Close" xalign 1.0 action Return()


# ==========================================
# 5. CHEAT / DEBUG PANEL (TESTING ALL EDGE CASES)
# ==========================================

screen sandbox_debug_screen():
    modal True
    add Solid("#0f131ce6")

    frame:
        align (0.5, 0.5)
        xsize 720
        padding (28, 24)
        vbox:
            spacing 12
            text "SANDBOX DEBUG / CHEAT MENU" size 26 bold True color "#ffd166"

            hbox:
                spacing 12
                textbutton "+$500" action [SetField(game_state, "money", game_state.money + 500), Notify("+$500")]
                textbutton "Full Stamina" action [SetField(game_state, "stamina", game_state.max_stamina), Notify("Stamina Full")]
                textbutton "+2 All Social Stats" action Function(_debug_boost_social)

            hbox:
                spacing 12
                textbutton "Protag +6 Levels (Test Overlevel)" action Function(_debug_overlevel)
                textbutton "Noise = 4 (Max Alert)" action [SetField(game_state, "noise_level", 4), Notify("Noise set to 4/4")]
                textbutton "Toggle SFW Mode ([SFW_MODE])" action [ToggleVariable("SFW_MODE"), Notify("Toggled SFW Mode")]

            hbox:
                spacing 12
                textbutton "Set Ally ANGRY" action Function(_debug_set_mood, "ally_test", "ANGRY")
                textbutton "Set Ally HAPPY" action Function(_debug_set_mood, "ally_test", "HAPPY")
                textbutton "Ally Exhibitionism +20" action Function(_debug_exh, "ally_test", 20)

            null height 10
            textbutton "Close" xalign 1.0 action Return()

init python:
    def _debug_boost_social():
        for k in game_state.social_stats:
            game_state.modify_social_stat(k, 2)
        renpy.notify("All Social Stats +2")

    def _debug_overlevel():
        p = characters["protagonist"]
        p.combat.level += 6
        p.combat.max_hp += 60
        p.combat.hp = p.combat.max_hp
        p.combat.stats["ATK"] += 12
        p.combat.stats["MAG"] += 12
        renpy.notify("Protagonist is now Lv.{}".format(p.combat.level))

    def _debug_set_mood(cid, mood):
        if cid in characters and characters[cid].is_social:
            characters[cid].social.mood = mood
            renpy.notify("{} mood set to {}".format(characters[cid].name, mood))

    def _debug_exh(cid, amount):
        if cid in characters and characters[cid].is_romanceable:
            characters[cid].adult.modify_meter("exhibitionism", amount)
            renpy.notify("{} Exhibitionism: {}".format(
                characters[cid].name, characters[cid].adult.meters["exhibitionism"]
            ))


# ==========================================
# 6. SANDBOX SETUP & MAIN PLAYABLE LOOP
# ==========================================

label test_sandbox_start:
    python:
        # Ensure all 4 character categories exist cleanly
        if "protagonist" not in characters:
            characters["protagonist"] = PlayerCharacter("protagonist", "Protagonist", level=1)

        if "ally_test" not in characters:
            characters["ally_test"] = AllyNPC("ally_test", "Elena (Ally)", level=1)
        ally = characters["ally_test"]
        ally.recruited = True
        ally.social.gift_preferences["love"] = ["artisan_coffee"]
        ally.social.gift_preferences["hate"] = ["plush_cat"]
        unlock_outfit_for_npc(ally, "casual_summer")
        unlock_outfit_for_npc(ally, "gym_wear")
        if "ally_test" not in game_state.party:
            game_state.party.append("ally_test")

        if "romance_test" not in characters:
            characters["romance_test"] = RomanceNPC("romance_test", "Maya (Romance)")
        rom = characters["romance_test"]
        rom.social.gift_preferences["love"] = ["plush_cat"]
        rom.social.gift_preferences["like"] = ["artisan_coffee"]
        unlock_outfit_for_npc(rom, "casual_summer")

        if "friendly_test" not in characters:
            characters["friendly_test"] = FriendlyNPC("friendly_test", "Marcus (Shopkeeper)", knows_dungeons=True)
        characters["friendly_test"].social.gift_preferences["like"] = ["artisan_coffee"]

        # Starter test items across all 5 inventory categories
        game_state.add_item("consumables", "hp_potion_small", 3)
        game_state.add_item("consumables", "sp_drink_small", 2)
        game_state.add_item("consumables", "energy_bar", 2)
        game_state.add_item("equipment", "iron_bat", 1)
        game_state.add_item("equipment", "tactical_pistol", 1)
        game_state.add_item("equipment", "padded_jacket", 1)
        game_state.add_item("equipment", "lucky_charm", 1)
        game_state.add_item("materials", "scrap_metal", 4)
        game_state.add_item("materials", "frost_core", 2)
        game_state.add_item("gifts", "artisan_coffee", 3)
        game_state.add_item("gifts", "plush_cat", 2)
        game_state.add_item("key_items", "recipe_frost_bomb", 1)

        # Register a test Exam Deadline on Day 3
        register_deadline(game_state, "midterm_test", "Pop Quiz Exam", day=3, month=1, event_label="sandbox_exam_event")

    show screen sandbox_hud
    jump test_sandbox_loop


label test_sandbox_loop:
    python:
        loc_id = game_state.current_location
        loc_info = _sandbox_get_location_info(loc_id)
        bg_tag = loc_info.get("bg", "bg_dorm_room")
        npcs_here = get_npcs_at_location(game_state, characters, loc_id)
        local_activities = get_available_activities(game_state)

        # Build dynamic room menu choices
        room_choices = []

        # 1. NPCs present in this location right now
        for npc in npcs_here:
            room_choices.append(("[[NPC] Talk to {} ({})".format(npc.name, npc.social.mood), ("npc", npc.char_id)))

        # 2. Daily activities available in this location
        for act in local_activities:
            tag = "" if act["allowed"] else " [[Locked: {}]".format(act["reason"])
            room_choices.append(("[[Activity] {}{}".format(act["data"]["name"], tag), ("activity", act["id"])))

        # 3. Special location hooks
        if loc_info.get("can_sleep"):
            room_choices.append(("[[Rest] Sleep Until Morning (Next Day)", ("sleep", None)))

        if loc_info.get("is_dungeon_entrance"):
            room_choices.append(("[[Dungeon] Enter Rift Gate", ("dungeon", None)))

        # 4. Direct Sandbox Test Shortcuts
        room_choices.append(("[[Test] Quick Battle: 2x Fire Slimes (Test Weakness & Party Attack)", ("test_combat_2", None)))
        room_choices.append(("[[Test] Run Sample University Exam Now", ("test_exam", None)))
        room_choices.append(("[[Map] Open Overworld Map", ("map", None)))

    scene expression bg_tag

    $ choice_type, choice_val = renpy.display_menu(room_choices)

    if choice_type == "npc":
        call sandbox_npc_interaction(choice_val)

    elif choice_type == "activity":
        call run_daily_activity(choice_val)

    elif choice_type == "sleep":
        call run_sleep

    elif choice_type == "dungeon":
        hide screen sandbox_hud
        call dungeon_entrance_menu
        show screen sandbox_hud

    elif choice_type == "test_combat_2":
        hide screen sandbox_hud
        python:
            e1 = EnemyCharacter("slime_a", "Ember Slime A", level=1, max_hp=65, primary_element="fire")
            e2 = EnemyCharacter("slime_b", "Ember Slime B", level=1, max_hp=65, primary_element="fire")
        call start_combat([e1, e2], ambush="PLAYER")
        show screen sandbox_hud

    elif choice_type == "test_exam":
        call sandbox_exam_event

    elif choice_type == "map":
        call open_overworld_map

    jump test_sandbox_loop


# ==========================================
# 7. NPC INTERACTION SUBMENU & SAMPLE EVENTS
# ==========================================

label sandbox_npc_interaction(char_id):
    $ npc = characters[char_id]

    menu:
        "[npc.name] — Rank [npc.social.rank] | Affinity: [npc.social.affinity] | Mood: [npc.social.mood] | Category: [npc.category]"

        "Hang Out (Spend 1 Period, +Affinity, Calms Mood)":
            call run_hang_out(char_id)

        "Give Gift: Artisan Coffee" if game_state.inventory["gifts"].get("artisan_coffee", 0) > 0:
            call run_give_gift(char_id, "artisan_coffee")

        "Give Gift: Cat Plushie" if game_state.inventory["gifts"].get("plush_cat", 0) > 0:
            call run_give_gift(char_id, "plush_cat")

        "Trigger Rank-Up Event":
            call try_npc_rank_up(char_id)

        "Inspect Adult/Trainer Meters" if npc.is_romanceable and not SFW_MODE:
            $ m = npc.adult.meters
            "[npc.name]'s Meters:\nCorruption: [m['corruption']] | Submission: [m['submission']] | Desire: [m['desire']]\nTrust: [m['trust']] | Relationship: [m['relationship']] | Exhibitionism: [m['exhibitionism']]\nCurrent Outfit: [npc.adult.current_outfit]"

        "Leave":
            return
    return


label sandbox_ally_rank_1:
    "[[SAMPLE RANK 1 EVENT] You and Elena review dungeon tactics together."
    if not SFW_MODE:
        $ res = apply_meter_changes(characters["ally_test"], {"trust": 10, "relationship": 8})
        $ renpy.notify(" | ".join(res["notifications"]))
    return


label sandbox_romance_rank_1:
    "[[SAMPLE RANK 1 EVENT] You share a quiet coffee with Maya in the Commercial District."
    if not SFW_MODE:
        $ res = apply_meter_changes(characters["romance_test"], {"trust": 8, "desire": 6, "relationship": 10})
        $ renpy.notify(" | ".join(res["notifications"]))
    return


label sandbox_exam_event:
    "UNIVERSITY POP QUIZ — Your Intellect ([game_state.social_stats['intellect']]) will add bonus points!"
    $ correct = 0

    menu:
        "Q1: In the elemental cycle, which element beats Fire?"
        "Ice":
            $ correct += 1
        "Air":
            pass

    menu:
        "Q2: Which active defense window is shorter and higher risk?"
        "Parry (180ms)":
            $ correct += 1
        "Dodge (350ms)":
            pass

    $ exam_res = evaluate_exam(game_state, "midterm_test", correct, 2)
    $ renpy.notify(" | ".join(exam_res["notifications"]))
    "Final Grade: [exam_res['grade']] ([exam_res['final_score']]% | Raw: [exam_res['raw_score']]% + Intellect Bonus: +[exam_res['intellect_bonus']])."
    return