init python:
    import time
    from systems.combat import (
        CombatSession,
        EnemyCharacter,
        SKILLS,
        DEFENSE_WINDOWS_MS,
    )
    from systems.items import get_equipment_db

    def _eval_defense_input(start_ts, impact_delay, mode):
        """Evaluates Parry (180ms) or Dodge (350ms) at the exact moment the key is pressed."""
        elapsed = time.time() - start_ts
        window_sec = DEFENSE_WINDOWS_MS[mode] / 1000.0
        result = mode if abs(elapsed - impact_delay) <= window_sec else "none"
        renpy.end_interaction(result)

    def _eval_qte_input(start_ts, target_time):
        """Evaluates Offensive QTE timing at the exact moment Space is pressed."""
        diff = abs((time.time() - start_ts) - target_time)
        if diff <= 0.12:
            result = "perfect"
        elif diff <= 0.25:
            result = "good"
        else:
            result = "miss"
        renpy.end_interaction(result)


# ==========================================
# REAL-TIME ACTIVE DEFENSE SCREEN
# (Block: Press B | Dodge: 350ms | Parry: 180ms)
# ==========================================

screen active_defense_prompt(attacker_name, skill_name, impact_delay=1.2):
    modal True
    default start_ts = time.time()

    # Auto-resolve as "none" (full damage) shortly after impact passes
    timer (impact_delay + 0.25) action Return("none")

    frame:
        align (0.5, 0.35)
        padding (30, 20)
        vbox:
            spacing 10
            text "[attacker_name] uses [skill_name]!" xalign 0.5
            text "[[Space] Parry (180ms) | [[D] Dodge (350ms) | [[B] Block (-50%)" xalign 0.5 size 20

            # Visual countdown bar converging toward impact
            bar value AnimatedValue(value=1.0, range=1.0, delay=impact_delay, old_value=0.0) xsize 450

    key "K_SPACE" action Function(_eval_defense_input, start_ts, impact_delay, "parry")
    key "d" action Function(_eval_defense_input, start_ts, impact_delay, "dodge")
    key "b" action Return("block")


# ==========================================
# OFFENSIVE QTE SCREEN
# ==========================================

screen offensive_qte_prompt(skill_name, target_time=0.9):
    modal True
    default start_ts = time.time()

    timer (target_time + 0.3) action Return("miss")

    frame:
        align (0.5, 0.35)
        padding (30, 20)
        vbox:
            spacing 10
            text "QTE: [skill_name] — Press [[Space] at the peak!" xalign 0.5
            bar value AnimatedValue(value=1.0, range=1.0, delay=target_time, old_value=0.0) xsize 450

    key "K_SPACE" action Function(_eval_qte_input, start_ts, target_time)


# ==========================================
# MAIN COMBAT LOOP (ROLLBACK BLOCKED)
# ==========================================

label start_combat(enemy_list, ambush="NONE"):
    $ renpy.block_rollback()
    python:
        active_party = [characters[cid] for cid in game_state.party if cid in characters and characters[cid].can_fight]
        combat = CombatSession(active_party, enemy_list, ambush=ambush, equipment_db=get_equipment_db())
        combat_status = "ONGOING"

    while combat_status == "ONGOING":
        $ renpy.block_rollback()
        $ combat.start_new_round()

        label .turn_loop:
            $ renpy.block_rollback()
            $ actor, is_one_more = combat.pop_next_actor()

            if actor is None:
                $ combat.tick_buffs()
                jump .end_round

            if combat.is_party_member(actor):
                # Placeholder command menu (will be replaced by full Tactical HUD later)
                menu:
                    "[actor.name]'s Turn (HP [actor.combat.hp]/[actor.combat.max_hp] | SP [actor.combat.sp]/[actor.combat.max_sp])"

                    "Basic Strike":
                        $ chosen_skill = "basic_strike"
                    "Frost Shard (8 SP)" if actor.combat.sp >= 8:
                        $ chosen_skill = "frost_shard"
                    "Ember Burst (8 SP)" if actor.combat.sp >= 8:
                        $ chosen_skill = "ember_burst"
                    "First Aid (8 SP)" if actor.combat.sp >= 8:
                        $ chosen_skill = "first_aid"
                    "Attempt to Flee":
                        $ renpy.block_rollback()
                        $ flee_res = combat.attempt_flee(game_state)
                        "[flee_res['log']]"
                        if flee_res["success"]:
                            return "FLED"
                        jump .after_action

                python:
                    skill_data = SKILLS[chosen_skill]
                    if skill_data["target_scope"] == "single_enemy":
                        targets = [combat.get_alive_enemies()[0]]
                    elif skill_data["target_scope"] == "single_ally":
                        targets = [actor]
                    elif skill_data["target_scope"] == "all_allies":
                        targets = combat.get_alive_party()
                    else:
                        targets = combat.get_alive_enemies()

                if skill_data.get("uses_qte"):
                    call screen offensive_qte_prompt(skill_data["name"])
                    $ qte_res = _return
                else:
                    $ qte_res = "none"

                $ action_res = combat.resolve_action(actor, targets, chosen_skill, qte_result=qte_res)
                $ log_text = "\n".join(action_res["log"])
                "[log_text]"

                # Trigger Party Attack prompt if all living enemies are downed
                if combat.can_party_attack():
                    menu:
                        "All enemies are DOWN! Unleash a Party Attack?"

                        "Launch Party Attack!":
                            call screen offensive_qte_prompt("Party Attack", target_time=0.85)
                            $ pa_qte = _return
                            $ pa_res = combat.resolve_party_attack(qte_result=pa_qte)
                            $ pa_log = "\n".join(pa_res["log"])
                            "[pa_log]"

                        "Hold Back (Keep Turn)":
                            pass

            else:
                # Enemy Turn with Real-Time Active Defense
                $ target = combat.select_enemy_target()
                if target:
                    $ enemy_skill_id = actor.combat.skills[0] if actor.combat.skills else "basic_strike"
                    $ enemy_skill = SKILLS[enemy_skill_id]

                    call screen active_defense_prompt(actor.name, enemy_skill["name"])
                    $ def_input = _return

                    $ action_res = combat.resolve_action(
                        actor,
                        [target],
                        enemy_skill_id,
                        defense_results={target.char_id: def_input},
                    )
                    $ log_text = "\n".join(action_res["log"])
                    "[log_text]"

            label .after_action:
                $ combat_status = combat.check_battle_status()
                if combat_status != "ONGOING":
                    jump .end_round
                jump .turn_loop

        label .end_round:
            pass

    # --- RESOLUTION (ROLLBACK STILL BLOCKED) ---
    $ renpy.block_rollback()

    if combat_status == "VICTORY":
        $ rewards = combat.apply_victory_rewards(game_state)
        "Victory! Gained [rewards['xp']] XP and $[rewards['money']]."
        return "VICTORY"

    if combat_status == "DEFEAT":
        $ penalty = combat.apply_defeat_penalty(game_state)
        "Defeated... You were forced out of the dungeon and lost $[penalty['lost_money']]."
        $ renpy.force_autosave()
        return "DEFEAT" 