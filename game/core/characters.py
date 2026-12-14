# game/core/characters.py

COMBAT_ROWS = ("FRONT", "MIDDLE", "BACK")
MOODS = ("HAPPY", "NEUTRAL", "ANNOYED", "ANGRY")
CHARACTER_CATEGORIES = ("PLAYER", "ALLY", "ROMANCE", "FRIENDLY")


# ==========================================
# MODULAR PROFILES (COMPOSITION)
# ==========================================

class CombatProfile(object):
    """Combat stats, progression, positioning, equipment, and affinities."""

    def __init__(self, level=1):
        self.level = level
        self.xp = 0
        self.xp_to_next_level = 100
        self.stat_points = 0

        self.max_hp = 100
        self.hp = self.max_hp
        self.max_sp = 50
        self.sp = self.max_sp

        self.stats = {
            "ATK": 10,  # Physical Attack
            "MAG": 10,  # Elemental Attack / Healing
            "DEF": 10,  # Physical Defense
            "RES": 10,  # Elemental Resistance
            "AGI": 10,  # Agility / Turn Order / Flee
            "ACC": 10,  # Accuracy
            "LCK": 10,  # Luck / Crit / Drop Rate
        }

        self.row = "MIDDLE"  # FRONT, MIDDLE, BACK
        self.equipment = {
            "weapon": None,
            "armor": None,
            "accessory": None,
        }
        self.skills = []
        self.affinities = {}  # e.g., {"fire": "weak", "ice": "resist"}

    def gain_xp(self, amount):
        self.xp += amount
        levels_gained = 0
        while self.xp >= self.xp_to_next_level:
            self.xp -= self.xp_to_next_level
            self.level += 1
            self.stat_points += 1
            self.xp_to_next_level = int(self.xp_to_next_level * 1.25)
            levels_gained += 1
        return levels_gained

    def allocate_stat_point(self, stat):
        if self.stat_points > 0 and stat in self.stats:
            self.stats[stat] += 1
            self.stat_points -= 1
            return True
        return False


class SocialProfile(object):
    """Social Link progression, mood, gift preferences, and dungeon awareness."""

    def __init__(self, knows_dungeons=False):
        self.knows_dungeons = knows_dungeons
        self.rank = 0              # 0 to 50+
        self.affinity = 0
        self.mood = "NEUTRAL"      # HAPPY, NEUTRAL, ANNOYED, ANGRY

        self.gift_preferences = {
            "love": [],
            "like": [],
            "neutral": [],
            "dislike": [],
            "hate": [],
        }

    def can_rank_up(self):
        """Rank-up events are locked while the NPC is ANGRY."""
        return self.mood != "ANGRY"

    def evaluate_gift(self, item_id):
        for tier, items in self.gift_preferences.items():
            if item_id in items:
                return tier
        return "neutral"


class AdultProfile(object):
    """Isolated +18 / Trainer bipolar meters and outfit customization."""

    def __init__(self):
        # Bipolar meters: -100 to 100
        self.meters = {
            "corruption": 0,
            "submission": 0,      # > 0: NPC submissive | < 0: Player submissive
            "desire": 0,
            "trust": 0,
            "relationship": 0,
            "exhibitionism": 0,   # Governs outfit acceptance & public interactions
        }
        self.current_outfit = "default"
        self.unlocked_outfits = ["default"]

    def modify_meter(self, meter, amount):
        if meter in self.meters:
            new_val = self.meters[meter] + amount
            self.meters[meter] = max(-100, min(100, new_val))

    def equip_outfit(self, outfit_id, min_exhibitionism=0):
        if outfit_id in self.unlocked_outfits and self.meters["exhibitionism"] >= min_exhibitionism:
            self.current_outfit = outfit_id
            return True
        return False


# ==========================================
# THE 4 CHARACTER CATEGORIES
# ==========================================

class BaseCharacter(object):
    def __init__(self, char_id, name, category):
        self.char_id = char_id
        self.name = name
        self.category = category
        self.combat = None
        self.social = None
        self.adult = None

    @property
    def can_fight(self):
        return self.combat is not None

    @property
    def is_social(self):
        return self.social is not None

    @property
    def is_romanceable(self):
        return self.adult is not None


class PlayerCharacter(BaseCharacter):
    """Category 1: The Protagonist (Combat only; Social Stats live in GameState)."""

    def __init__(self, char_id="protagonist", name="Protagonist", level=1):
        super(PlayerCharacter, self).__init__(char_id, name, "PLAYER")
        self.combat = CombatProfile(level=level)


class AllyNPC(BaseCharacter):
    """Category 2: Recruitable Party Member (Combat + Social + Adult)."""

    def __init__(self, char_id, name, level=1, romanceable=True):
        super(AllyNPC, self).__init__(char_id, name, "ALLY")
        self.recruited = False  # Becomes True once unlocked for party selection
        self.combat = CombatProfile(level=level)
        self.social = SocialProfile(knows_dungeons=True)
        self.adult = AdultProfile() if romanceable else None


class RomanceNPC(BaseCharacter):
    """Category 3: Non-combat Romanceable NPC (Social + Adult)."""

    def __init__(self, char_id, name, knows_dungeons=False):
        super(RomanceNPC, self).__init__(char_id, name, "ROMANCE")
        self.social = SocialProfile(knows_dungeons=knows_dungeons)
        self.adult = AdultProfile()


class FriendlyNPC(BaseCharacter):
    """Category 4: Platonic / Support NPC (Social only)."""

    def __init__(self, char_id, name, knows_dungeons=False):
        super(FriendlyNPC, self).__init__(char_id, name, "FRIENDLY")
        self.social = SocialProfile(knows_dungeons=knows_dungeons)