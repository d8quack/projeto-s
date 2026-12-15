init python:
    from systems.navigation import (
        WORLD_REGIONS,
        DUNGEONS,
        get_available_sublocations,
        travel_to_overworld_location,
        get_npcs_at_location,
        get_discovered_checkpoints,
        is_room_cleared,
        mark_room_cleared,
        enter_dungeon,
        move_to_dungeon_room,
        rest_at_checkpoint,
        fast_travel_checkpoint,
        exit_dungeon,
        toggle_party_member,
        set_character_row,
    )
    from systems.combat import EnemyCharacter


# ==========================================
# 1. OVERWORLD MAP SCREEN ("CITY MAP ROOM")
# ==========================================

screen overworld_map_screen():
    modal True
    default selected_region = None

    # Placeholder dark backdrop (replace with illustrated city map image later)
    add Solid("#161b26")

    # Top Info Header
    frame:
        align (0.5, 0.04)
        padding (25, 12)
        hbox:
            spacing 30
            text "Day [game_state.day] ([game_state.current_weekday]) — [game_state.current_period]"
            text "Stamina: [game_state.stamina]/[game_state.max_stamina]"
            text "Money: $[game_state.money]"

    # Macro-Region Buttons positioned on the map
    for reg_id, reg_data in WORLD_REGIONS.items():
        textbutton "[reg_data['name']]":
            pos reg_data["map_pos"]
            anchor (0.5, 0.5)
            action SetScreenVariable("selected_region", reg_id)

    # Sub-location Drawer when a region is clicked
    if selected_region:
        $ reg_info = WORLD_REGIONS[selected_region]
        $ sublocs = get_available_sublocations(game_state, selected_region)

        frame:
            align (0.95, 0.5)
            xsize 380
            padding (20, 20)
            vbox:
                spacing 12
                text "[reg_info['name']]" size 28 bold True
                text "[reg_info['description']]" size 18 color "#bbbbbb"
                null height 8

                for loc in sublocs:
                    $ loc_id = loc["id"]
                    $ loc_name = loc["data"]["name"]
                    $ npcs_here = get_npcs_at_location(game_state, characters, loc_id)
                    $ npc_tag = " ({} NPC)".format(len(npcs_here)) if npcs_here else ""

                    if loc["is_open"]:
                        textbutton "[loc_name][npc_tag]":
                            action Return(loc_id)
                    else:
                        textbutton "[loc_name] (Closed)":
                            sensitive False

    textbutton "Close Map":
        align (0.05, 0.94)
        action Return(None)


# ==========================================
# 2. DUNGEON MAP SCREEN (CHECKPOINT FAST-TRAVEL)
# ==========================================

screen dungeon_map_screen(dungeon_id, allow_fast_travel=False):
    modal True
    $ d_data = DUNGEONS[dungeon_id]
    $ discovered_cps = get_discovered_checkpoints(game_state, dungeon_id)

    add Solid("#120f1c")

    frame:
        align (0.5, 0.05)
        padding (25, 12)
        vbox:
            spacing 4
            text "[d_data['name']] ([d_data['dungeon_type']])" xalign 0.5 size 28 bold True
            if allow_fast_travel:
                text "Select a discovered Checkpoint to Fast-Travel" xalign 0.5 size 18 color "#88e0ff"
            else:
                text "Map Overview (Fast-Travel available at Checkpoints)" xalign 0.5 size 18 color "#aaaaaa"

    # Render room nodes at their (x, y) coordinates
    for r_id, r_data in d_data["rooms"].items():
        $ is_here = (game_state.current_room == r_id)
        $ is_cp = r_data.get("is_checkpoint", False)
        $ is_discovered = r_id in discovered_cps
        $ cleared = is_room_cleared(game_state, dungeon_id, r_id)

        $ prefix = "[YOU] " if is_here else ("[CP] " if is_cp else "")
        $ suffix = " (Cleared)" if cleared else ""
        $ label_txt = "{}{}{}".format(prefix, r_data["name"], suffix)

        if allow_fast_travel and is_cp and is_discovered and not is_here:
            textbutton "[label_txt]":
                pos r_data["map_pos"]
                anchor (0.5, 0.5)
                action Return(r_id)
        else:
            textbutton "[label_txt]":
                pos r_data["map_pos"]
                anchor (0.5, 0.5)
                sensitive False

    textbutton "Back":
        align (0.05, 0.94)
        action Return(None)


# ==========================================
# 3. NAVIGATION & DUNGEON EXPLORATION LABELS
# ==========================================

label open_overworld_map:
    call screen overworld_map_screen
    $ chosen_loc = _return
    if chosen_loc:
        $ res = travel_to_overworld_location(game_state, chosen_loc)
        if not res["success"]:
            $ renpy.notify(res["reason"])
        else:
            $ renpy.notify("Arrived at " + res["location_data"]["name"])
            if res["location_data"].get("is_dungeon_entrance"):
                call dungeon_entrance_menu
    return


label dungeon_entrance_menu:
    menu:
        "Select a Dungeon to infiltrate:"

        "The Hollow Subway (Mementos Style)":
            call run_dungeon_loop("mementos_depths")

        "Shattered Ivory Tower (Palace Style)":
            call run_dungeon_loop("palace_campus_shadow")

        "Leave":
            return
    return


label run_dungeon_loop(dungeon_id):
    $ start_res = enter_dungeon(game_state, dungeon_id)
    if not start_res["success"]:
        $ renpy.notify(start_res["reason"])
        return

    $ renpy.force_autosave()

    while game_state.in_dungeon:
        python:
            d_data = DUNGEONS[game_state.current_dungeon]
            room_id = game_state.current_room
            room = d_data["rooms"][room_id]
            is_cp = room.get("is_checkpoint", False)
            connections = room.get("connections", [])

        menu:
            "[d_data['name']] — [room['name']] | Noise: [game_state.noise_level]/4"

            "Checkpoint: Rest (Restore HP/SP/Stamina)" if is_cp:
                $ rest_res = rest_at_checkpoint(game_state, characters)
                $ renpy.notify(rest_res["message"])
                $ renpy.force_autosave()

            "Checkpoint: Open Dungeon Map (Fast-Travel)" if is_cp:
                call screen dungeon_map_screen(game_state.current_dungeon, allow_fast_travel=True)
                $ target_cp = _return
                if target_cp:
                    $ ft_res = fast_travel_checkpoint(game_state, target_cp)
                    $ renpy.notify(ft_res["message"] if ft_res["success"] else ft_res["reason"])

            "View Dungeon Map" if not is_cp:
                call screen dungeon_map_screen(game_state.current_dungeon, allow_fast_travel=False)

            "Move to Next Room":
                python:
                    move_choices = [
                        (d_data["rooms"][cid]["name"], cid) for cid in connections
                    ]
                    move_choices.append(("Cancel", None))
                $ chosen_room = renpy.display_menu(move_choices)

                if chosen_room:
                    $ mv = move_to_dungeon_room(game_state, characters["protagonist"], chosen_room)
                    if mv["notifications"]:
                        $ renpy.notify(" | ".join(mv["notifications"]))

                    if mv["success"] and mv["encounter_ready"]:
                        if mv["ambush_state"] == "AVOIDED":
                            menu:
                                "Enemies here are much weaker and avoid you."
                                "Ambush them (Guaranteed Advantage)":
                                    $ ambush_type = "PLAYER"
                                    call .trigger_room_battle(ambush_type)
                                "Ignore them":
                                    pass
                        else:
                            call .trigger_room_battle(mv["ambush_state"])

            "Checkpoint: Exit Dungeon (Keep Loot)" if is_cp:
                $ exit_res = exit_dungeon(game_state)
                $ renpy.notify("Exited dungeon safely.")
                if exit_res["day_changed"]:
                    $ renpy.force_autosave()

    return


label .trigger_room_battle(ambush_type):
    python:
        d_data = DUNGEONS[game_state.current_dungeon]
        r_data = d_data["rooms"][game_state.current_room]
        lvl = max(1, r_data.get("enemy_level", 1))
        # Placeholder enemy generator scaled by room level
        foe = EnemyCharacter(
            "shadow_lvl_{}".format(lvl),
            "Rift Shadow (Lv.{})".format(lvl),
            level=lvl,
            max_hp=50 + (lvl * 15),
            primary_element="fire",
        )
    call start_combat([foe], ambush=ambush_type)
    if _return == "VICTORY":
        $ mark_room_cleared(game_state, game_state.current_dungeon, game_state.current_room)
    return