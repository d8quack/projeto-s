init python:
    from systems.items import (
        ITEMS,
        OUTFITS,
        EQUIPMENT_SLOTS,
        get_inventory_tab,
        get_sell_price,
        use_consumable_in_field,
        equip_item,
        unequip_item,
        get_wardrobe_for_npc,
    )
    from systems.relationships import try_change_outfit

    # Auto-detects SFW build if game/private/ is absent
    if not hasattr(store, "SFW_MODE"):
        SFW_MODE = not renpy.loadable("private/init_private.rpy")

    INVENTORY_TABS = (
        ("consumables", "Consumables"),
        ("equipment", "Equipment"),
        ("outfits", "Outfits"),
        ("materials", "Materials"),
        ("gifts", "Gifts"),
        ("key_items", "Key Items"),
    )

    def _ui_get_combat_targets():
        """Returns PLAYER and recruited ALLY characters."""
        targets = []
        for cid, char in characters.items():
            if not char.can_fight:
                continue
            if char.category == "ALLY" and not getattr(char, "recruited", False):
                continue
            targets.append(char)
        targets.sort(key=lambda c: (0 if c.category == "PLAYER" else 1, c.name))
        return targets

    def _ui_get_wardrobe_targets():
        """Returns ALLY and ROMANCE characters who support outfit changes."""
        targets = [c for c in characters.values() if c.is_romanceable]
        targets.sort(key=lambda c: c.name)
        return targets

    def _ui_use_item(target_id, item_id):
        target = characters.get(target_id)
        res = use_consumable_in_field(game_state, target, item_id)
        renpy.notify(res["message"] if res["success"] else res["reason"])

    def _ui_equip_item(target_id, item_id):
        target = characters.get(target_id)
        res = equip_item(game_state, target, item_id)
        renpy.notify(res["message"] if res["success"] else res["reason"])

    def _ui_unequip_slot(target_id, slot):
        target = characters.get(target_id)
        res = unequip_item(game_state, target, slot)
        renpy.notify(res["message"] if res["success"] else res["reason"])

    def _ui_equip_outfit(target_id, outfit_id):
        target = characters.get(target_id)
        outfit = OUTFITS.get(outfit_id)
        if not target or not outfit:
            return
        min_exh = outfit.get("min_exhibitionism", 0)
        res = try_change_outfit(target, outfit_id, min_exhibitionism=min_exh)
        if res["success"]:
            renpy.notify("{} equipped '{}'!".format(target.name, outfit["name"]))
        else:
            renpy.notify(res["reason"])


# ==========================================
# PERSONA-STYLE BACKPACK / INVENTORY SCREEN
# ==========================================

screen inventory_screen():
    modal True
    default active_tab = "consumables"
    default selected_id = None
    default selected_char_id = "protagonist"

    # Determine valid target list based on active tab
    $ combat_targets = _ui_get_combat_targets()
    $ wardrobe_targets = _ui_get_wardrobe_targets()
    $ active_targets = wardrobe_targets if active_tab == "outfits" else combat_targets

    # Ensure selected_char_id is always valid for the current tab
    python:
        valid_ids = [c.char_id for c in active_targets]
        if valid_ids and selected_char_id not in valid_ids:
            selected_char_id = valid_ids[0]
        elif not valid_ids:
            selected_char_id = None
        selected_char = characters.get(selected_char_id) if selected_char_id else None

    # Dark semi-transparent backdrop
    add Solid("#0f131ce6")

    # --- HEADER & CATEGORY TABS ---
    frame:
        pos (0.04, 0.04)
        xsize 0.92
        padding (20, 14)
        hbox:
            spacing 16
            text "BAG" size 30 bold True yalign 0.5 color "#88e0ff"
            null width 10

            for tab_key, tab_label in INVENTORY_TABS:
                textbutton "[tab_label]":
                    yalign 0.5
                    selected (active_tab == tab_key)
                    action [
                        SetScreenVariable("active_tab", tab_key),
                        SetScreenVariable("selected_id", None),
                    ]

            null width 20
            text "$[game_state.money]" size 24 yalign 0.5 color "#ffd166"

    # --- LEFT PANEL: SCROLLABLE VERTICAL LIST (PERSONA-STYLE) ---
    frame:
        pos (0.04, 0.14)
        xsize 0.44
        ysize 0.74
        padding (16, 16)

        if active_tab == "outfits":
            vbox:
                spacing 10
                # Character selector bar for Outfits
                hbox:
                    spacing 10
                    text "Wardrobe:" size 20 yalign 0.5 color "#aaaaaa"
                    for npc in wardrobe_targets:
                        textbutton "[npc.name]":
                            selected (selected_char_id == npc.char_id)
                            action [
                                SetScreenVariable("selected_char_id", npc.char_id),
                                SetScreenVariable("selected_id", None),
                            ]

                if selected_char:
                    $ wardrobe_list = get_wardrobe_for_npc(selected_char, sfw_mode=SFW_MODE)
                    viewport:
                        mousewheel True
                        draggable True
                        scrollbars "vertical"
                        ysize 0.88
                        vbox:
                            spacing 8
                            for entry in wardrobe_list:
                                $ o_id = entry["id"]
                                $ o_name = entry["data"]["name"]
                                $ eq_tag = " [EQUIPPED]" if entry["is_equipped"] else ""
                                textbutton "[o_name][eq_tag]":
                                    xfill True
                                    selected (selected_id == o_id)
                                    action SetScreenVariable("selected_id", o_id)
                else:
                    text "No romanceable characters available." color "#888888"

        else:
            $ tab_items = get_inventory_tab(game_state, active_tab)
            if not tab_items:
                text "No items in this category." color "#888888" align (0.5, 0.5)
            else:
                viewport:
                    mousewheel True
                    draggable True
                    scrollbars "vertical"
                    vbox:
                        spacing 8
                        for entry in tab_items:
                            $ i_id = entry["id"]
                            $ i_name = entry["data"]["name"]
                            $ i_qty = entry["quantity"]
                            textbutton "[i_name]   x[i_qty]":
                                xfill True
                                selected (selected_id == i_id)
                                action SetScreenVariable("selected_id", i_id)

    # --- RIGHT PANEL: DETAILS, TARGET & DIRECT EQUIP/USE ---
    frame:
        pos (0.50, 0.14)
        xsize 0.46
        ysize 0.74
        padding (24, 20)

        vbox:
            spacing 14

            # Target Character Bar (for Consumables & Equipment)
            if active_tab in ("consumables", "equipment") and combat_targets:
                text "Select Character:" size 20 color "#aaaaaa"
                hbox:
                    spacing 10
                    for member in combat_targets:
                        textbutton "[member.name]":
                            selected (selected_char_id == member.char_id)
                            action SetScreenVariable("selected_char_id", member.char_id)

                if selected_char:
                    text "HP: [selected_char.combat.hp]/[selected_char.combat.max_hp]  |  SP: [selected_char.combat.sp]/[selected_char.combat.max_sp]  |  Stamina: [game_state.stamina]/[game_state.max_stamina]" size 19 color "#cccccc"

                # Current Equipped Gear (Quick Unequip)
                if active_tab == "equipment" and selected_char:
                    frame:
                        padding (12, 10)
                        xfill True
                        vbox:
                            spacing 6
                            text "Currently Equipped:" size 18 color "#88e0ff"
                            for slot in EQUIPMENT_SLOTS:
                                $ eq_id = selected_char.combat.equipment.get(slot)
                                $ eq_name = ITEMS[eq_id]["name"] if (eq_id and eq_id in ITEMS) else "---"
                                hbox:
                                    spacing 12
                                    text "[slot.title()]: [eq_name]" size 19 yalign 0.5
                                    if eq_id:
                                        textbutton "Unequip":
                                            text_size 16
                                            action Function(_ui_unequip_slot, selected_char.char_id, slot)

            # --- SELECTED ITEM / OUTFIT DETAILS ---
            if selected_id and active_tab == "outfits" and selected_id in OUTFITS:
                $ o_data = OUTFITS[selected_id]
                $ req_exh = o_data.get("min_exhibitionism", 0)
                text "[o_data['name']]" size 28 bold True
                text "[o_data['description']]" size 20 color "#dddddd"
                if not SFW_MODE and selected_char:
                    text "Required Exhibitionism: [req_exh] (Current: [selected_char.adult.meters['exhibitionism']])" size 19 color "#ff99cc"

                if selected_char:
                    $ already_on = (selected_char.adult.current_outfit == selected_id)
                    textbutton ("Equipped" if already_on else "Equip Outfit"):
                        sensitive (not already_on)
                        action Function(_ui_equip_outfit, selected_char.char_id, selected_id)

            elif selected_id and selected_id in ITEMS:
                $ item_data = ITEMS[selected_id]
                $ sell_val = get_sell_price(selected_id)
                text "[item_data['name']]" size 28 bold True
                text "[item_data['description']]" size 20 color "#dddddd"

                if active_tab == "equipment":
                    $ slot_lbl = item_data.get("slot", "").title()
                    $ stats_str = ", ".join(["+{} {}".format(v, k) for k, v in item_data.get("stats", {}).items()])
                    text "Slot: [slot_lbl]  |  Bonuses: [stats_str]" size 20 color "#88e0ff"

                    if selected_char:
                        textbutton "Equip on [selected_char.name]":
                            action Function(_ui_equip_item, selected_char.char_id, selected_id)

                elif active_tab == "consumables":
                    if item_data.get("usable_in_field", False) and selected_char:
                        textbutton "Use on [selected_char.name]":
                            action Function(_ui_use_item, selected_char.char_id, selected_id)
                    else:
                        text "Can only be used during combat." size 19 color "#ffaa66"

                if sell_val > 0:
                    text "Sell Value: $[sell_val]" size 18 color "#ffd166"

            else:
                text "Select an item from the list to inspect or equip." size 20 color "#777777"

    # --- FOOTER CLOSE BUTTON ---
    textbutton "Close Bag":
        pos (0.04, 0.91)
        action Return()