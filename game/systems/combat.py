# game/systems/combat.py
import random
from core.characters import BaseCharacter, CombatProfile


# ==========================================
# CONSTANTS & COMBAT TABLES
# ==========================================

# Attacker element -> element it beats (6-element cycle)
ELEMENT_CYCLE = {
    "ice": "fire",
    "energy": "ice",
    "death": "energy",
    "mind": "death",
    "air": "mind",
    "fire": "air",
}

PHYSICAL_TYPES = ("blunt", "pierce")
BUFFABLE_STATS = ("ATK", "MAG", "DEF", "RES", "AGI", "ACC")

# Row tactical modifiers
ROW_MODIFIERS = {
    "FRONT":  {"acc_mod": 10,  "aggro_weight": 3.0},
    "MIDDLE": {"acc_mod": 0,   "aggro_weight": 1.5},
    "BACK":   {"acc_mod": -10, "aggro_weight": 0.5},
}

# Real-time active defense windows (milliseconds)
DEFENSE_WINDOWS_MS = {
    "dodge": 350,
    "parry": 180,
}

QTE_MULTIPLIERS = {
    "perfect": 1.35,
    "good": 1.15,
    "miss": 1.00,
    "none": 1.00,
}


# ==========================================
# ENEMY FACTORY (SHARES CombatProfile)
# ==========================================

class EnemyCharacter(BaseCharacter):
    """Combat-only enemy unit sharing the same CombatProfile as party members."""

    def __init__(
        self,
        char_id,
        name,
        level=1,
        max_hp=80,
        max_sp=30,
        stats=None,
        primary_element=None,
        affinities=None,
        skills=None,
        row="FRONT",
        xp_reward=35,
        money_reward=40,
        drops=None,
    ):
        super(EnemyCharacter, self).__init__(char_id, name, "ENEMY")
        self.combat = CombatProfile(level=level)
        self.combat.max_hp = max_hp
        self.combat.hp = max_hp
        self.combat.max_sp = max_sp
        self.combat.sp = max_sp
        self.combat.row = row

        if stats:
            for k, v in stats.items():
                if k in self.combat.stats:
                    self.combat.stats[k] = v

        self.primary_element = primary_element
        self.combat.affinities = dict(affinities) if affinities else {}
        self.combat.skills = list(skills) if skills else ["basic_strike"]

        self.xp_reward = xp_reward
        self.money_reward = money_reward
        # List of dicts: [{"category": "materials", "item_id": "scrap", "chance": 0.35}]
        self.drops = list(drops) if drops else []


# ==========================================
# DATA-DRIVEN SKILLS REGISTRY
# ==========================================

SKILLS = {
    "basic_strike": {
        "name": "Strike",
        "kind": "damage",
        "damage_type": "blunt",
        "stat_used": "ATK",
        "defense_stat": "DEF",
        "power": 18,
        "sp_cost": 0,
        "target_scope": "single_enemy",
        "uses_qte": False,
    },
    "pierce_shot": {
        "name": "Piercing Thrust",
        "kind": "damage",
        "damage_type": "pierce",
        "stat_used": "ATK",
        "defense_stat": "DEF",
        "power": 24,
        "sp_cost": 5,
        "target_scope": "single_enemy",
        "uses_qte": True,
    },
    "frost_shard": {
        "name": "Frost Shard",
        "kind": "damage",
        "damage_type": "ice",
        "stat_used": "MAG",
        "defense_stat": "RES",
        "power": 28,
        "sp_cost": 8,
        "target_scope": "single_enemy",
        "uses_qte": True,
    },
    "ember_burst": {
        "name": "Ember Burst",
        "kind": "damage",
        "damage_type": "fire",
        "stat_used": "MAG",
        "defense_stat": "RES",
        "power": 28,
        "sp_cost": 8,
        "target_scope": "single_enemy",
        "uses_qte": True,
    },
    "volt_arc": {
        "name": "Volt Arc",
        "kind": "damage",
        "damage_type": "energy",
        "stat_used": "MAG",
        "defense_stat": "RES",
        "power": 28,
        "sp_cost": 8,
        "target_scope": "single_enemy",
        "uses_qte": True,
    },
    "reaper_chill": {
        "name": "Reaper Chill",
        "kind": "damage",
        "damage_type": "death",
        "stat_used": "MAG",
        "defense_stat": "RES",
        "power": 30,
        "sp_cost": 10,
        "target_scope": "single_enemy",
        "uses_qte": True,
    },
    "psy_lance": {
        "name": "Psy Lance",
        "kind": "damage",
        "damage_type": "mind",
        "stat_used": "MAG",
        "defense_stat": "RES",
        "power": 30,
        "sp_cost": 10,
        "target_scope": "single_enemy",
        "uses_qte": True,
    },
    "gale_slash": {
        "name": "Gale Slash",
        "kind": "damage",
        "damage_type": "air",
        "stat_used": "MAG",
        "defense_stat": "RES",
        "power": 28,
        "sp_cost": 8,
        "target_scope": "single_enemy",
        "uses_qte": True,
    },
    "first_aid": {
        "name": "First Aid",
        "kind": "heal",
        "power": 35,
        "sp_cost": 8,
        "target_scope": "single_ally",
        "uses_qte": False,
    },
    "rally_cry": {
        "name": "Rally Cry",
        "kind": "buff",
        "stat": "ATK",
        "amount": 5,
        "duration": 3,  # GDD: 1 or 3 rounds
        "sp_cost": 10,
        "target_scope": "all_allies",
        "uses_qte": False,
    },
    "guard_break": {
        "name": "Guard Break",
        "kind": "debuff",
        "stat": "DEF",
        "amount": -5,
        "duration": 3,
        "sp_cost": 8,
        "target_scope": "single_enemy",
        "uses_qte": False,
    },
}


# ==========================================
# COMBAT SESSION ENGINE
# ==========================================

class CombatSession(object):
    """
    Manages a single turn-based encounter without polluting permanent
    character profiles with temporary battle buffs or turn flags.
    """

    def __init__(self, party, enemies, ambush="NONE", equipment_db=None):
        self.party = list(party)
        self.enemies = list(enemies)
        self.ambush = ambush  # "NONE", "PLAYER", "ENEMY"
        self.equipment_db = equipment_db or {}

        self.round_number = 0
        self.turn_queue = []
        self.pending_one_more = None  # Character granted immediate extra turn

        # Per-combatant transient state keyed by char_id
        self.buffs = {}               # {char_id: [{"stat", "amount", "rounds"}]}
        self.used_one_more = set()    # Reset every round (max 1 per char/round)
        self.downed = set()

        for unit in self.all_units:
            self.buffs[unit.char_id] = []

    @property
    def all_units(self):
        return self.party + self.enemies

    def is_alive(self, unit):
        return unit.can_fight and unit.combat.hp > 0

    def get_alive_party(self):
        return [u for u in self.party if self.is_alive(u)]

    def get_alive_enemies(self):
        return [u for u in self.enemies if self.is_alive(u)]

    def is_party_member(self, unit):
        return unit in self.party

    # --- Stats, Equipment & Buffs ---
    def get_equipment_bonus(self, unit, stat):
        total = 0
        for item_id in unit.combat.equipment.values():
            if item_id and item_id in self.equipment_db:
                total += self.equipment_db[item_id].get("stats", {}).get(stat, 0)
        return total

    def get_buff_bonus(self, unit, stat):
        total = 0
        for buff in self.buffs.get(unit.char_id, []):
            if buff["stat"] == stat:
                total += buff["amount"]
        return total

    def get_effective_stat(self, unit, stat):
        base = unit.combat.stats.get(stat, 0)
        equip = self.get_equipment_bonus(unit, stat)
        buff = self.get_buff_bonus(unit, stat)
        return max(1, base + equip + buff)

    def apply_buff(self, target, stat, amount, duration):
        if stat not in BUFFABLE_STATS:
            return
        valid_duration = 3 if duration >= 3 else 1
        self.buffs.setdefault(target.char_id, []).append({
            "stat": stat,
            "amount": amount,
            "rounds": valid_duration,
        })

    def tick_buffs(self):
        """Decrements buff/debuff durations at the end of each round."""
        for char_id, active_list in self.buffs.items():
            updated = []
            for buff in active_list:
                buff["rounds"] -= 1
                if buff["rounds"] > 0:
                    updated.append(buff)
            self.buffs[char_id] = updated

    # --- Initiative & Turn Order ---
    def start_new_round(self):
        self.round_number += 1
        self.used_one_more.clear()
        self.downed.clear()
        self.pending_one_more = None

        alive = [u for u in self.all_units if self.is_alive(u)]

        # Round 1 ambush puts advantaged side first
        if self.round_number == 1 and self.ambush in ("PLAYER", "ENEMY"):
            first_group = self.get_alive_party() if self.ambush == "PLAYER" else self.get_alive_enemies()
            second_group = self.get_alive_enemies() if self.ambush == "PLAYER" else self.get_alive_party()
            first_group.sort(key=lambda u: self.get_effective_stat(u, "AGI"), reverse=True)
            second_group.sort(key=lambda u: self.get_effective_stat(u, "AGI"), reverse=True)
            self.turn_queue = first_group + second_group
        else:
            alive.sort(key=lambda u: self.get_effective_stat(u, "AGI"), reverse=True)
            self.turn_queue = alive

        return list(self.turn_queue)

    def pop_next_actor(self):
        """Returns the next living combatant (prioritizing One More)."""
        if self.pending_one_more:
            actor = self.pending_one_more
            self.pending_one_more = None
            if self.is_alive(actor):
                return actor, True  # (unit, is_one_more)

        while self.turn_queue:
            actor = self.turn_queue.pop(0)
            if self.is_alive(actor):
                return actor, False

        return None, False

    # --- Row-Based Enemy Targeting ---
    def select_enemy_target(self):
        """Picks a living party member weighted by FRONT / MIDDLE / BACK row."""
        alive_party = self.get_alive_party()
        if not alive_party:
            return None

        weights = [
            ROW_MODIFIERS.get(u.combat.row, ROW_MODIFIERS["MIDDLE"])["aggro_weight"]
            for u in alive_party
        ]
        total = sum(weights)
        roll = random.uniform(0, total)
        acc = 0.0
        for unit, weight in zip(alive_party, weights):
            acc += weight
            if roll <= acc:
                return unit
        return alive_party[-1]

    # --- Elemental & Physical Affinity Resolution ---
    def get_affinity(self, target, damage_type):
        # 1. Explicit affinity always wins (handles blunt/pierce & custom overrides)
        if damage_type in target.combat.affinities:
            return target.combat.affinities[damage_type]

        # 2. Automatic 6-element cycle fallback if target has a primary_element
        primary = getattr(target, "primary_element", None)
        if primary and damage_type in ELEMENT_CYCLE:
            if ELEMENT_CYCLE[damage_type] == primary:
                return "weak"
            if ELEMENT_CYCLE.get(primary) == damage_type:
                return "resist"

        return "normal"

    # --- Core Action Resolution ---
    def resolve_action(
        self,
        attacker,
        targets,
        skill_id,
        qte_result="none",
        defense_results=None,
        parry_mode="counter",
    ):
        """
        Executes a skill against target(s).
        defense_results: dict {target_char_id: "none"|"block"|"dodge"|"parry"}
        parry_mode: "counter" (immediate strike) or "sp" (recover +10 SP)
        """
        skill = SKILLS.get(skill_id)
        if not skill:
            return {"success": False, "log": ["Unknown skill."]}

        sp_cost = skill.get("sp_cost", 0)
        if attacker.combat.sp < sp_cost:
            return {"success": False, "log": ["Not enough SP."]}

        attacker.combat.sp -= sp_cost
        defense_results = defense_results or {}
        logs = []
        triggered_one_more = False

        kind = skill["kind"]

        # --- HEAL ---
        if kind == "heal":
            mag = self.get_effective_stat(attacker, "MAG")
            heal_amount = int(round(skill["power"] + mag * 1.2))
            for tgt in targets:
                if self.is_alive(tgt):
                    tgt.combat.hp = min(tgt.combat.max_hp, tgt.combat.hp + heal_amount)
                    logs.append("{} healed {} for {} HP.".format(attacker.name, tgt.name, heal_amount))
            return {"success": True, "log": logs, "one_more": False}

        # --- BUFF / DEBUFF ---
        if kind in ("buff", "debuff"):
            stat = skill["stat"]
            amount = skill["amount"]
            duration = skill["duration"]
            for tgt in targets:
                if self.is_alive(tgt):
                    self.apply_buff(tgt, stat, amount, duration)
                    sign = "+" if amount > 0 else ""
                    logs.append("{} applied {}{} {} to {} ({} rounds).".format(
                        attacker.name, sign, amount, stat, tgt.name, duration
                    ))
            return {"success": True, "log": logs, "one_more": False}

        # --- DAMAGE ---
        atk_stat = self.get_effective_stat(attacker, skill["stat_used"])
        atk_acc = self.get_effective_stat(attacker, "ACC")
        atk_lck = self.get_effective_stat(attacker, "LCK")
        row_acc_mod = ROW_MODIFIERS.get(attacker.combat.row, ROW_MODIFIERS["MIDDLE"])["acc_mod"]
        qte_mult = QTE_MULTIPLIERS.get(qte_result, 1.0) if skill.get("uses_qte") else 1.0

        for tgt in targets:
            if not self.is_alive(tgt):
                continue

            # 1. Active Defense Check (only when party defends against enemy)
            defense_action = defense_results.get(tgt.char_id, "none")

            if defense_action == "dodge":
                logs.append("{} dodged {}'s {}!".format(tgt.name, attacker.name, skill["name"]))
                continue

            if defense_action == "parry":
                if parry_mode == "sp":
                    sp_gain = 10
                    tgt.combat.sp = min(tgt.combat.max_sp, tgt.combat.sp + sp_gain)
                    logs.append("{} PARRIED {} and recovered {} SP!".format(tgt.name, attacker.name, sp_gain))
                else:
                    counter_atk = self.get_effective_stat(tgt, "ATK")
                    attacker_def = self.get_effective_stat(attacker, "DEF")
                    counter_dmg = max(5, int(round((counter_atk * 1.4) - (attacker_def * 0.4))))
                    attacker.combat.hp = max(0, attacker.combat.hp - counter_dmg)
                    logs.append("{} PARRIED {} and countered for {} damage!".format(
                        tgt.name, attacker.name, counter_dmg
                    ))
                continue

            # 2. Accuracy Check
            tgt_agi = self.get_effective_stat(tgt, "AGI")
            hit_chance = max(20, min(98, 85 + (atk_acc - tgt_agi) + row_acc_mod))
            if random.randint(1, 100) > hit_chance:
                logs.append("{}'s {} missed {}!".format(attacker.name, skill["name"], tgt.name))
                continue

            # 3. Base Damage & Elemental/Physical Multiplier
            def_stat = self.get_effective_stat(tgt, skill["defense_stat"])
            raw_damage = max(1.0, (skill["power"] + atk_stat * 1.5) - (def_stat * 0.6))

            affinity = self.get_affinity(tgt, skill["damage_type"])
            aff_mult = {"weak": 1.5, "normal": 1.0, "resist": 0.5, "null": 0.0}.get(affinity, 1.0)

            # 4. Critical Hit Check (LCK)
            crit_chance = min(40, 5 + atk_lck * 0.8)
            is_crit = random.uniform(0, 100) <= crit_chance
            crit_mult = 1.5 if is_crit else 1.0

            # 5. Block Mitigation (50% reduction)
            block_mult = 0.5 if defense_action == "block" else 1.0

            final_dmg = int(round(raw_damage * aff_mult * crit_mult * qte_mult * block_mult))
            if aff_mult > 0:
                final_dmg = max(1, final_dmg)

            tgt.combat.hp = max(0, tgt.combat.hp - final_dmg)

            tags = []
            if affinity == "weak":
                tags.append("WEAKNESS")
            elif affinity == "resist":
                tags.append("RESIST")
            if is_crit:
                tags.append("CRIT")
            if defense_action == "block":
                tags.append("BLOCKED")
            tag_str = " [{}]".format(", ".join(tags)) if tags else ""

            logs.append("{} hit {} with {} for {} damage!{}".format(
                attacker.name, tgt.name, skill["name"], final_dmg, tag_str
            ))

            # 6. Down Target & One More Trigger (max 1 extra turn per character per round)
            if affinity == "weak" and self.is_alive(tgt):
                self.downed.add(tgt.char_id)
                if attacker.char_id not in self.used_one_more and self.is_alive(attacker):
                    self.used_one_more.add(attacker.char_id)
                    self.pending_one_more = attacker
                    triggered_one_more = True
                    logs.append("ONE MORE! {} gains an extra turn!".format(attacker.name))
        return {"success": True, "log": logs, "one_more": triggered_one_more}

    # --- Flee, Victory & Defeat Conditions ---
    def attempt_flee(self, game_state):
        """Calculates flee chance from average AGI difference and raises dungeon noise."""
        alive_party = self.get_alive_party()
        alive_enemies = self.get_alive_enemies()
        if not alive_party or not alive_enemies:
            return {"success": True, "chance": 100, "log": "Escaped safely."}

        avg_party_agi = sum(self.get_effective_stat(u, "AGI") for u in alive_party) / float(len(alive_party))
        avg_enemy_agi = sum(self.get_effective_stat(u, "AGI") for u in alive_enemies) / float(len(alive_enemies))

        chance = int(max(15, min(95, round(50 + (avg_party_agi - avg_enemy_agi) * 3))))
        escaped = random.randint(1, 100) <= chance

        # GDD: Fleeing increases dungeon noise meter (0 to 4)
        if game_state.in_dungeon:
            game_state.modify_noise(1)

        if escaped:
            return {"success": True, "chance": chance, "log": "Party fled the battle! (Noise +1)"}
        return {"success": False, "chance": chance, "log": "Failed to escape! (Noise +1)"}

    def check_battle_status(self):
        """
        DEFEAT if protagonist HP reaches 0 (even if allies are still standing).
        VICTORY if all enemies are defeated.
        """
        protagonist = next((u for u in self.party if u.category == "PLAYER"), None)
        if protagonist and protagonist.combat.hp <= 0:
            return "DEFEAT"

        if not self.get_alive_enemies():
            return "VICTORY"

        return "ONGOING"

    def apply_victory_rewards(self, game_state):
        total_xp = sum(e.xp_reward for e in self.enemies)
        total_money = sum(e.money_reward for e in self.enemies)
        game_state.money += total_money

        protagonist = next((u for u in self.party if u.category == "PLAYER"), None)
        lck_bonus = (self.get_effective_stat(protagonist, "LCK") * 0.01) if protagonist else 0.0

        level_ups = []
        for member in self.party:
            if self.is_alive(member):
                gained = member.combat.gain_xp(total_xp)
                if gained > 0:
                    level_ups.append((member.name, member.combat.level, gained))

        obtained_drops = []
        for enemy in self.enemies:
            for drop in enemy.drops:
                if random.random() <= min(0.95, drop.get("chance", 0.25) + lck_bonus):
                    game_state.add_item(drop["category"], drop["item_id"], 1)
                    obtained_drops.append(drop["item_id"])

        return {
            "xp": total_xp,
            "money": total_money,
            "level_ups": level_ups,
            "drops": obtained_drops,
        }

    # --- Party Attack (All Enemies Downed) ---
    def can_party_attack(self):
        """Returns True if all living enemies are currently downed by weaknesses."""
        alive_enemies = self.get_alive_enemies()
        if not alive_enemies or not self.get_alive_party():
            return False
        return all(enemy.char_id in self.downed for enemy in alive_enemies)

    def resolve_party_attack(self, qte_result="none"):
        """
        Executes a coordinated all-party finisher against all living enemies.
        Scales with combined party ATK/MAG, Ally Social Link Rank synergy, and QTE.
        """
        if not self.can_party_attack():
            return {"success": False, "log": ["Not all enemies are downed."]}

        alive_party = self.get_alive_party()
        alive_enemies = self.get_alive_enemies()

        # Combined offensive power of all living party members
        combined_power = sum(
            max(self.get_effective_stat(u, "ATK"), self.get_effective_stat(u, "MAG"))
            for u in alive_party
        )

        # Social Link synergy bonus from recruited Allies (up to +50% at Rank 50)
        ally_ranks = [u.social.rank for u in alive_party if u.is_social]
        avg_rank = (sum(ally_ranks) / float(len(ally_ranks))) if ally_ranks else 0.0
        synergy_mult = 1.0 + (avg_rank * 0.01)

        qte_mult = QTE_MULTIPLIERS.get(qte_result, 1.0)
        base_damage = combined_power * 1.6 * synergy_mult * qte_mult

        logs = ["PARTY ATTACK! The whole squad rushes in!"]
        if qte_result in ("perfect", "good"):
            logs.append("QTE {}! Damage boosted!".format(qte_result.upper()))

        for enemy in alive_enemies:
            avg_def = (
                self.get_effective_stat(enemy, "DEF")
                + self.get_effective_stat(enemy, "RES")
            ) * 0.35
            final_dmg = max(10, int(round(base_damage - avg_def)))
            enemy.combat.hp = max(0, enemy.combat.hp - final_dmg)
            logs.append("{} took {} damage from the Party Attack!".format(enemy.name, final_dmg))

        # Survivors recover from downed state and pending One More is consumed
        self.downed.clear()
        self.pending_one_more = None

        return {"success": True, "log": logs}

    def apply_defeat_penalty(self, game_state):
        """
        Expels party from dungeon, deducts 25% of current money,
        and advances the calendar to next morning with 50% stamina.
        """
        lost_money = int(game_state.money * 0.25)
        game_state.money = max(0, game_state.money - lost_money)

        game_state.in_dungeon = False
        game_state.current_dungeon = None
        game_state.current_room = None
        game_state.noise_level = 0
        game_state.current_location = "dorm_room"

        # Restore protagonist to 1 HP so they aren't stuck at 0 outside battle
        for member in self.party:
            member.combat.hp = max(1, int(member.combat.max_hp * 0.25))

        # Advance to next day with reduced stamina (50%)
        from core.state import TIME_PERIODS
        remaining = len(TIME_PERIODS) - game_state.period_idx
        game_state.advance_period(remaining)
        game_state.stamina = int(game_state.max_stamina * 0.5)

        return {
            "lost_money": lost_money,
            "new_stamina": game_state.stamina,
        }