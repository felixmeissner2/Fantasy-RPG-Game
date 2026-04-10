import random
import json
from game_constants import (
    ElementType, StatusEffect, Colors, ELEMENT_SYMBOLS,
    ENEMY_LEVEL_SCALING, BOSS_HEALTH_MULTIPLIER, BOSS_DAMAGE_MULTIPLIER,
    BOSS_EXP_MULTIPLIER, BOSS_DROP_CHANCE, GOLD_DROP_BASE, GOLD_DROP_VARIANCE
)
from items import ItemFactory
class Gegner:
    """Basis-Gegner-Klasse"""
    def __init__(self, name, level, is_boss=False, element=ElementType.PHYSISCH):
        self.name = name
        self.level = level
        self.is_boss = is_boss
        self.element = element
        if level in ENEMY_LEVEL_SCALING:
            scaling = ENEMY_LEVEL_SCALING[level]
        else:
            scaling = ENEMY_LEVEL_SCALING[max(ENEMY_LEVEL_SCALING.keys())]
        hp_mult = BOSS_HEALTH_MULTIPLIER if is_boss else 1
        dmg_mult = BOSS_DAMAGE_MULTIPLIER if is_boss else 1
        exp_mult = BOSS_EXP_MULTIPLIER if is_boss else 1
        self.max_hp = int(scaling["hp_base"] * hp_mult)
        self.hp = self.max_hp
        self.schaden = int(scaling["dmg_base"] * dmg_mult)
        self.erfahrung = int(scaling["exp_base"] * exp_mult)
        self.gold = int(scaling["gold_base"])
        self.ruestung = max(0, level * 2)
        self.status_effects = []
        self.alive = True
    def angreifen(self):
        """Gegner greift an"""
        variance = random.uniform(0.7, 1.3)
        schaden = int(self.schaden * variance)
        if self.is_boss and random.random() < 0.25:
            schaden = int(schaden * 1.75)
            print(f"   💥 {self.name} macht einen KRITISCHEN SCHLAG!")
        return max(1, schaden)
    def nimmt_schaden(self, schaden):
        """Gegner nimmt Schaden"""
        ruestungs_reduktion = (self.ruestung / 100) * 0.3
        reduzierter_schaden = int(schaden * (1 - ruestungs_reduktion))
        reduzierter_schaden = max(1, reduzierter_schaden)
        self.hp -= reduzierter_schaden
        if self.hp <= 0:
            self.hp = 0
            self.alive = False
        return reduzierter_schaden
    def drop_loot(self):
        """Generiert Loot"""
        loot = []
        gold = random.randint(
            max(10, self.gold - GOLD_DROP_VARIANCE),
            self.gold + GOLD_DROP_VARIANCE
        )
        loot.append(("gold", gold))
        if self.is_boss and random.random() < BOSS_DROP_CHANCE:
            item = ItemFactory.create_random_loot(self.level)
            loot.append(("item", item))
        elif random.random() < 0.3:
            item = ItemFactory.create_random_loot(self.level)
            loot.append(("item", item))
        return loot
    def __repr__(self):
        boss_prefix = "👹 " if self.is_boss else "🐲 "
        return f"{boss_prefix}{self.name} (L{self.level}, HP {self.hp}/{self.max_hp})"
    def to_dict(self):
        return {
            "name": self.name,
            "level": self.level,
            "is_boss": self.is_boss,
            "element": self.element.name,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "schaden": self.schaden,
            "ruestung": self.ruestung
        }
class BossGegner(Gegner):
    """Boss-Gegner mit speziellen Fähigkeiten"""
    BOSSES = [
        {"name": "Feuer-Drachenlord", "level": 5, "element": ElementType.FEUER},
        {"name": "Frostkönigin", "level": 6, "element": ElementType.EIS},
        {"name": "Dämonenfürst", "level": 7, "element": ElementType.DUNKELHEIT},
        {"name": "Lichtkönig", "level": 8, "element": ElementType.HEILIG},
        {"name": "Uralter Drache", "level": 10, "element": ElementType.PHYSISCH},
    ]
    def __init__(self, name="Boss", level=5, element=ElementType.PHYSISCH):
        super().__init__(name, level, is_boss=True, element=element)
        self.special_ability_cooldown = 0
        self.rage_mode = False
        self.rage_counter = 0
    def use_special_ability(self):
        """Boss verwendet Spezialfähigkeit"""
        if self.special_ability_cooldown > 0:
            return None
        if self.hp < self.max_hp * 0.5 and not self.rage_mode:
            self.rage_mode = True
            self.schaden = int(self.schaden * 1.5)
            return f"😤 {self.name} gerät in RASEREI!"
        self.special_ability_cooldown = 3
        if self.element == ElementType.FEUER:
            return "🔥 Flammensturm!"
        elif self.element == ElementType.EIS:
            return "❄️ Frostnova!"
        elif self.element == ElementType.DUNKELHEIT:
            return "🌑 Schattenblitz!"
        elif self.element == ElementType.HEILIG:
            return "✨ Heilige Bestrafung!"
        return "💥 Mächtige Fähigkeit!"
    @staticmethod
    def create_random_boss():
        """Erstellt einen zufälligen Boss"""
        boss_data = random.choice(BossGegner.BOSSES)
        return BossGegner(
            boss_data["name"],
            boss_data["level"],
            boss_data["element"]
        )
class GegnerDatabase:
    """Datenbank aller Gegner-Typen"""
    GEGNER_LIST = [
        {"name": "Goblin", "level": 1, "element": ElementType.PHYSISCH},
        {"name": "Ratte", "level": 1, "element": ElementType.PHYSISCH},
        {"name": "Skelett", "level": 1, "element": ElementType.DUNKELHEIT},
        {"name": "Orc", "level": 2, "element": ElementType.PHYSISCH},
        {"name": "Goblin-Krieger", "level": 2, "element": ElementType.PHYSISCH},
        {"name": "Fledermaus", "level": 2, "element": ElementType.DUNKELHEIT},
        {"name": "Troll", "level": 3, "element": ElementType.PHYSISCH},
        {"name": "Steingolem", "level": 3, "element": ElementType.PHYSISCH},
        {"name": "Feuer-Elemental", "level": 3, "element": ElementType.FEUER},
        {"name": "Eis-Elemental", "level": 3, "element": ElementType.EIS},
        {"name": "Höhlen-Bestie", "level": 4, "element": ElementType.PHYSISCH},
        {"name": "Nekromant", "level": 4, "element": ElementType.DUNKELHEIT},
        {"name": "Blitzgeist", "level": 4, "element": ElementType.BLITZ},
        {"name": "Schwarzdrache", "level": 5, "element": ElementType.DUNKELHEIT},
        {"name": "Dämon", "level": 5, "element": ElementType.DUNKELHEIT},
        {"name": "Drachenlord", "level": 5, "element": ElementType.FEUER},
        {"name": "Abyss-Wesen", "level": 6, "element": ElementType.DUNKELHEIT},
        {"name": "Ältester Magier", "level": 6, "element": ElementType.HEILIG},
        {"name": "Zauberkönig", "level": 7, "element": ElementType.BLITZ},
    ]
    @staticmethod
    def get_gegner_by_level(level, is_boss=False):
        """Gibt Gegner mit bestimmtem Level"""
        if is_boss:
            return BossGegner.create_random_boss()
        matching = [g for g in GegnerDatabase.GEGNER_LIST if g["level"] == level]
        if not matching:
            matching = GegnerDatabase.GEGNER_LIST
        gegner_data = random.choice(matching)
        return Gegner(
            gegner_data["name"],
            gegner_data["level"],
            is_boss=False,
            element=gegner_data["element"]
        )
    @staticmethod
    def get_random_gegner(max_level=5):
        """Gibt zufälligen Gegner bis zu max_level"""
        level = random.randint(1, min(max_level, 10))
        return GegnerDatabase.get_gegner_by_level(level)
    @staticmethod
    def get_all_gegner_names():
        """Gibt alle Gegner-Namen"""
        return [g["name"] for g in GegnerDatabase.GEGNER_LIST]
class GegnerGruppe:
    """Gruppe von Gegnern"""
    def __init__(self, gegner_list):
        self.gegner = gegner_list
        self.index = 0
    def get_current_enemy(self):
        """Gibt aktuellen Gegner"""
        if self.index < len(self.gegner):
            return self.gegner[self.index]
        return None
    def next_enemy(self):
        """Zum nächsten Gegner"""
        self.index += 1
        return self.get_current_enemy()
    def are_all_defeated(self):
        """Prüft, ob alle Gegner besiegt"""
        return self.index >= len(self.gegner)
    def get_total_loot(self):
        """Sammelt Loot von allen besiegten Gegnern"""
        total_gold = 0
        items = []
        for gegner in self.gegner[:self.index]:
            loot = gegner.drop_loot()
            for loot_type, loot_value in loot:
                if loot_type == "gold":
                    total_gold += loot_value
                elif loot_type == "item":
                    items.append(loot_value)
        return total_gold, items