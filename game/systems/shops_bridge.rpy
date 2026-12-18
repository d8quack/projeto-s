init python:
    from systems.shops import (
        SHOPS,
        get_shop_discount_info,
        get_shop_catalog,
        get_sellable_inventory,
        buy_item,
        buy_outfit,
        sell_item,
    )

    if not hasattr(store, "SFW_MODE"):
        SFW_MODE = not renpy.loadable("private/init_private.rpy")

    def _ui_shop_buy_item(shop_id, item_id, qty):
        res = buy_item(game_state, characters, shop_id, item_id, quantity=qty, sfw_mode=SFW_MODE)
        renpy.notify(res["message"] if res["success"] else res["reason"])

    def _ui_shop_buy_outfit(shop_id, outfit_id, target_id):
        res = buy_outfit(game_state, characters, shop_id, outfit_id, target_id, sfw_mode=SFW_MODE)
        renpy.notify(res["message"] if res["success"] else res["reason"])

    def _ui_shop_sell_item(item_id, qty):
        res = sell_item(game_state, item_id, quantity=qty)
        renpy.notify(res["message"] if res["success"] else res["reason"])

    def _ui_shop_get_wardrobe_targets():
        targets = [c for c in characters.values() if c.is_romanceable]
        targets.sort(key=lambda c: c.name)
        return targets


# ==========================================
# SHOP SCREEN (BUY & SELL WITH DISCOUNTS)
# ==========================================

screen shop_screen(shop_id):
    modal True
    default mode = "buy"          # "buy" or "sell"
    default selected_id = None
    default selected_kind = "item"
    default selected_npc_id = None

    $ shop_data = SHOPS.get(shop_id, {"name": "Shop", "description": ""})
    $ disc = get_shop_discount_info(game_state, characters, shop_id)
    $ wardrobe_targets = _ui_shop_get_wardrobe_targets()

    python:
        valid_npc_ids = [c.char_id for c in wardrobe_targets]
        if valid_npc_ids and selected_npc_id not in valid_npc_ids:
            selected_npc_id = valid_npc_ids[0]

    add Solid("#0f131ce6")

    # --- HEADER ---
    frame:
        pos (0.04, 0.04)
        xsize 0.92
        padding (20, 14)
        hbox:
            xfill True
            hbox:
                spacing 16
                text "[shop_data['name']]" size 26 bold True yalign 0.5 color "#88e0ff"
                textbutton "Buy":
                    yalign 0.5
                    selected (mode == "buy")
                    action [SetScreenVariable("mode", "buy"), SetScreenVariable("selected_id", None)]
                textbutton "Sell":
                    yalign 0.5
                    selected (mode == "sell")
                    action [SetScreenVariable("mode", "sell"), SetScreenVariable("selected_id", None)]

            vbox:
                xalign 1.0
                text "Money: $[game_state.money]" size 24 bold True color "#ffd166" xalign 1.0
                if disc["owner_angry"]:
                    text "Discount: [disc['total_pct']]% (Shopkeeper is ANGRY!)" size 15 color "#ff6b6b" xalign 1.0
                elif disc["total_pct"] > 0:
                    text "Discount: [disc['total_pct']]% (CHA [disc['charisma_pct']]% + Link [disc['rank_pct']]%)" size 15 color "#80ed99" xalign 1.0

    # --- LEFT PANEL: SCROLLABLE STOCK / INVENTORY ---
    frame:
        pos (0.04, 0.16)
        xsize 0.45
        ysize 0.72
        padding (16, 16)

        if mode == "buy":
            $ catalog = get_shop_catalog(game_state, characters, shop_id, sfw_mode=SFW_MODE)
            if not catalog:
                text "No items available right now." color "#888888" align (0.5, 0.5)
            else:
                viewport:
                    mousewheel True
                    draggable True
                    scrollbars "vertical"
                    vbox:
                        spacing 8
                        for entry in catalog:
                            $ e_id = entry["id"]
                            $ e_kind = entry["kind"]
                            $ e_name = entry["data"]["name"]
                            $ e_price = entry["final_price"]
                            $ kind_tag = "[[Outfit] " if e_kind == "outfit" else ""
                            $ owned_tag = " (Own: {})".format(entry["owned_qty"]) if e_kind == "item" else ""
                            textbutton "[kind_tag][e_name][owned_tag]  —  $[e_price]":
                                xfill True
                                selected (selected_id == e_id and selected_kind == e_kind)
                                action [
                                    SetScreenVariable("selected_id", e_id),
                                    SetScreenVariable("selected_kind", e_kind),
                                ]
        else:
            $ sell_list = get_sellable_inventory(game_state)
            if not sell_list:
                text "You have no sellable items." color "#888888" align (0.5, 0.5)
            else:
                viewport:
                    mousewheel True
                    draggable True
                    scrollbars "vertical"
                    vbox:
                        spacing 8
                        for entry in sell_list:
                            $ s_id = entry["id"]
                            $ s_name = entry["data"]["name"]
                            $ s_qty = entry["quantity"]
                            $ s_price = entry["sell_price"]
                            textbutton "[s_name] x[s_qty]  —  Sell: $[s_price]":
                                xfill True
                                selected (selected_id == s_id)
                                action [
                                    SetScreenVariable("selected_id", s_id),
                                    SetScreenVariable("selected_kind", "item"),
                                ]

    # --- RIGHT PANEL: DETAILS & TRANSACTION BUTTONS ---
    frame:
        pos (0.51, 0.16)
        xsize 0.45
        ysize 0.72
        padding (24, 20)

        vbox:
            spacing 14

            if mode == "buy" and selected_id:
                $ catalog = get_shop_catalog(game_state, characters, shop_id, sfw_mode=SFW_MODE)
                $ sel = next((e for e in catalog if e["id"] == selected_id and e["kind"] == selected_kind), None)

                if sel:
                    $ s_data = sel["data"]
                    text "[s_data['name']]" size 28 bold True
                    text "[s_data['description']]" size 20 color "#dddddd"

                    if sel["final_price"] < sel["base_price"]:
                        text "Price: $[sel['final_price']] (Was $[sel['base_price']])" size 22 color "#80ed99"
                    else:
                        text "Price: $[sel['final_price']]" size 22 color "#ffd166"

                    if sel["kind"] == "item":
                        if s_data.get("category") == "equipment":
                            $ stats_str = ", ".join(["+{} {}".format(v, k) for k, v in s_data.get("stats", {}).items()])
                            text "Slot: [s_data.get('slot', '').title()] | Bonuses: [stats_str]" size 19 color "#88e0ff"

                        null height 8
                        hbox:
                            spacing 14
                            textbutton "Buy x1 ($[sel['final_price']])":
                                sensitive (game_state.money >= sel["final_price"])
                                action Function(_ui_shop_buy_item, shop_id, selected_id, 1)

                            $ cost_5 = sel["final_price"] * 5
                            textbutton "Buy x5 ($[cost_5])":
                                sensitive (game_state.money >= cost_5)
                                action Function(_ui_shop_buy_item, shop_id, selected_id, 5)

                    elif sel["kind"] == "outfit":
                        if not SFW_MODE:
                            text "Required Exhibitionism to Wear: [s_data.get('min_exhibitionism', 0)]" size 19 color "#ff99cc"

                        text "Buy Outfit For:" size 20 color "#aaaaaa"
                        hbox:
                            spacing 10
                            for npc in wardrobe_targets:
                                textbutton "[npc.name]":
                                    selected (selected_npc_id == npc.char_id)
                                    action SetScreenVariable("selected_npc_id", npc.char_id)

                        if selected_npc_id:
                            $ tgt_npc = characters[selected_npc_id]
                            $ already_owned = selected_id in tgt_npc.adult.unlocked_outfits
                            if already_owned:
                                text "[tgt_npc.name] already owns this outfit." size 19 color "#888888"
                            else:
                                textbutton "Buy for [tgt_npc.name] ($[sel['final_price']])":
                                    sensitive (game_state.money >= sel["final_price"])
                                    action Function(_ui_shop_buy_outfit, shop_id, selected_id, selected_npc_id)

            elif mode == "sell" and selected_id:
                $ sell_list = get_sellable_inventory(game_state)
                $ sel = next((e for e in sell_list if e["id"] == selected_id), None)

                if sel:
                    text "[sel['data']['name']]" size 28 bold True
                    text "[sel['data']['description']]" size 20 color "#dddddd"
                    text "Owned: [sel['quantity']]  |  Sell Value: $[sel['sell_price']] each" size 21 color "#ffd166"

                    null height 8
                    hbox:
                        spacing 14
                        textbutton "Sell x1 (+$[sel['sell_price']])":
                            action Function(_ui_shop_sell_item, selected_id, 1)

                        if sel["quantity"] > 1:
                            $ all_gain = sel["sell_price"] * sel["quantity"]
                            textbutton "Sell All (+$[all_gain])":
                                action Function(_ui_shop_sell_item, selected_id, sel["quantity"])
            else:
                text "Select an item on the left to inspect." size 20 color "#777777"

    # --- FOOTER ---
    textbutton "Leave Shop":
        pos (0.04, 0.91)
        action Return()


label open_shop(shop_id):
    call screen shop_screen(shop_id)
    return