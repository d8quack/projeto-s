# game/core/state.py

TIME_PERIODS = ("MORNING", "AFTERNOON", "EVENING", "LATE_NIGHT")
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
SEASONS = ("Spring", "Summer", "Autumn", "Winter")


class GameState(object):
    def __init__(self):
        # --- 1. Calendar & Time ---
        self.day = 1
        self.month = 1
        self.year = 1
        self.season_idx = 0       # 0: Spring, 1: Summer, 2: Autumn, 3: Winter
        self.weekday_idx = 0      # 0: Monday ... 6: Sunday
        self.period_idx = 0       # 0: MORNING, 1: AFTERNOON, 2: EVENING, 3: LATE_NIGHT
        self.deadlines = {}       # e.g., {"midterm_1": {"day": 15, "month": 1, "completed": False}}

        # --- 2. Protagonist: Stamina & Economy ---
        self.stamina = 100
        self.max_stamina = 100
        self.money = 500

        # --- 3. Social Stats (Persona-style) ---
        self.social_stats = {
            "charisma": 1,
            "intellect": 1,
            "courage": 1,
            "technique": 1,
            "strength": 1,
        }

        # --- 4. Exploration, Party & Dungeon ---
        self.current_location = "dorm_room"
        self.in_dungeon = False
        self.current_dungeon = None
        self.current_room = None
        self.noise_level = 0          # Scale 0 to 4
        self.party = ["protagonist"]  # Active party member IDs

        # --- 5. Inventory (5 GDD Categories) ---
        self.inventory = {
            "consumables": {},   # {item_id: quantity}
            "equipment": {},
            "materials": {},
            "gifts": {},
            "key_items": {},
        }

        # --- 6. Narrative Flags & Smartphone ---
        self.flags = {}
        self.unread_messages = []

    # --- Utility Properties ---
    @property
    def current_period(self):
        return TIME_PERIODS[self.period_idx]

    @property
    def current_weekday(self):
        return WEEKDAYS[self.weekday_idx]

    @property
    def current_season(self):
        return SEASONS[self.season_idx]

    # --- Core State Methods ---
    def advance_period(self, steps=1):
        """Advances the clock. Returns True if the day rolled over."""
        day_changed = False
        for _ in range(steps):
            self.period_idx += 1
            if self.period_idx >= len(TIME_PERIODS):
                self.period_idx = 0
                self._next_day()
                day_changed = True
        return day_changed

    def _next_day(self):
        self.day += 1
        self.weekday_idx = (self.weekday_idx + 1) % len(WEEKDAYS)
        if self.day > 30:
            self.day = 1
            self.month += 1
            if self.month > 12:
                self.month = 1
                self.year += 1
            self.season_idx = ((self.month - 1) // 3) % len(SEASONS)
        # Restore base stamina on sleep / day rollover
        self.stamina = self.max_stamina

    def modify_stamina(self, amount):
        self.stamina = max(0, min(self.max_stamina, self.stamina + amount))

    def modify_noise(self, amount):
        self.noise_level = max(0, min(4, self.noise_level + amount))

    def modify_social_stat(self, stat, amount):
        if stat in self.social_stats:
            self.social_stats[stat] = max(0, self.social_stats[stat] + amount)

    def add_item(self, category, item_id, quantity=1):
        if category in self.inventory:
            current = self.inventory[category].get(item_id, 0)
            self.inventory[category][item_id] = current + quantity

    def remove_item(self, category, item_id, quantity=1):
        if category in self.inventory and item_id in self.inventory[category]:
            self.inventory[category][item_id] -= quantity
            if self.inventory[category][item_id] <= 0:
                del self.inventory[category][item_id]
            return True
        return False