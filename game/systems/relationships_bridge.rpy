init python:
    from systems.relationships import (
        give_gift,
        hang_out_with_npc,
        register_rank_up_event,
        check_rank_up_trigger,
        complete_rank_up,
        apply_meter_changes,
        try_change_outfit,
        send_phone_invite,
    )

label run_give_gift(char_id, item_id):
    $ npc = characters.get(char_id)
    if not npc:
        return

    $ result = give_gift(game_state, npc, item_id)
    if not result["success"]:
        $ renpy.notify(result["reason"])
        return

    if result["notifications"]:
        $ renpy.notify(" | ".join(result["notifications"]))
    return

label run_hang_out(char_id, base_affinity=15, stamina_cost=10):
    $ npc = characters.get(char_id)
    if not npc:
        return

    $ result = hang_out_with_npc(game_state, npc, base_affinity=base_affinity, stamina_cost=stamina_cost)
    if not result["success"]:
        $ renpy.notify(result["reason"])
        return

    $ renpy.notify(" | ".join(result["notifications"]))

    if result["day_changed"]:
        $ renpy.force_autosave()
        call check_calendar_deadlines(result["due_deadlines"])
    return

label try_npc_rank_up(char_id):
    $ npc = characters.get(char_id)
    if not npc:
        return

    $ can_trigger, label_or_reason, event_data = check_rank_up_trigger(game_state, npc)
    if not can_trigger:
        $ renpy.notify(label_or_reason)
        return

    if renpy.has_label(label_or_reason):
        call expression label_or_reason
        $ rank_res = complete_rank_up(npc)
        if rank_res["notifications"]:
            $ renpy.notify(" | ".join(rank_res["notifications"]))
    else:
        $ renpy.notify("Event label '{}' not found.".format(label_or_reason))
    return