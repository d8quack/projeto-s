# Em game/eventsPrivate/ally_events.rpy
init python:
    register_rank_up_event(
        char_id="ally_test",
        target_rank=1,
        event_label="ally_test_rank_1",
        allowed_periods=("AFTERNOON", "EVENING"),
        required_location="dorm_room",
        social_stat_reqs={"charisma": 2},
    )

label ally_test_rank_1:
    "Cena privada de Rank 1 acontece aqui..."
    $ res = apply_meter_changes(characters["ally_test"], {"trust": 10, "relationship": 5})
    $ renpy.notify(" | ".join(res["notifications"]))
    return