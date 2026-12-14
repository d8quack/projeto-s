init python:
    from systems.routine import (
        perform_activity,
        sleep_until_morning,
        register_deadline,
        evaluate_exam,
        get_available_activities,
    )

label run_daily_activity(activity_id):
    $ result = perform_activity(game_state, activity_id)

    if not result["success"]:
        $ renpy.notify(result["reason"])
        return

    # Exibe o feedback no canto da tela (placeholder até fazermos o HUD customizado)
    $ renpy.notify(" | ".join(result["notifications"]))

    if result["day_changed"]:
        $ renpy.force_autosave()
        call check_calendar_deadlines(result["due_deadlines"])

    return

label run_sleep:
    $ result = sleep_until_morning(game_state)
    $ renpy.notify("A new day begins. Stamina restored.")
    $ renpy.force_autosave()
    call check_calendar_deadlines(result["due_deadlines"])
    return

label check_calendar_deadlines(due_deadlines):
    python:
        next_label = None
        for item in due_deadlines:
            lbl = item["data"].get("event_label")
            if lbl and renpy.has_label(lbl):
                next_label = lbl
                break
    if next_label:
        call expression next_label
    return