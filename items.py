import random
import json
from game_constants import (
    ItemType, ItemRarityEnum, ElementType, Colors,
    RARITY_SYMBOLS, COMMON_DROP_CHANCE, UNCOMMON_DROP_CHANCE,
    RARE_DROP_CHANCE, EPIC_DROP_CHANCE, LEGENDARY_DROP_CHANCE
)
class Item:
    """Basis-Item-Klasse"""
    def __init__(self, name, item_type, wert, rarity=ItemRarityEnum.COMMON, 
                 beschreibung="", element=ElementType.PHYSISCH, sellable=True):
        self.name = name
        self.item_type = item_type
        self.wert = wert
        self.rarity = rarity
        self.beschreibung = beschreibung
        self.element = element
        self.sellable = sellable
        self.id = self._generate_id()
    def _generate_id(self):
        """Generiert eine eindeutige Item-ID"""
        return f"{self.name.lower().replace(' ', '_')}_{random.randint(1000, 9999)}"
    def __repr__(self):
        rarity_symbol = RARITY_SYMBOLS.get(self.rarity, "")
        return f"{rarity_symbol} {self.name} ({self.wert})"
    def to_dict(self):
        """Konvertiert Item zu Dictionary für Speicherung"""
        return {
            "name": self.name,
            "item_type": self.item_type.value,
            "wert": self.wert,
            "rarity": self.rarity.name,
            "beschreibung": self.beschreibung,
            "element": self.element.name,
            "sellable": self.sellable,
            "id": self.id
        }
    @staticmethod
    def from_dict(data):
        """Erstellt Item aus Dictionary"""
        return Item(
            name=data["name"],
            item_type=ItemType[data["item_type"]],
            wert=data["wert"],
            rarity=ItemRarityEnum[data["rarity"]],
            beschreibung=data["beschreibung"],
            element=ElementType[data["element"]],
            sellable=data["sellable"]
        )
class Waffe(Item):
    """Waffe mit zusätzliche Schaden und Element-Bonus"""
    def __init__(self, name, schaden_bonus, rarity=ItemRarityEnum.COMMON,
                 element=ElementType.PHYSISCH, beschreibung="", wert=None):
        self.schaden_bonus = schaden_bonus
        self.element = element
        if wert is None:
            wert = schaden_bonus * (rarity.value * 5)
        ().__init__(name, ItemType.WAFFE, wert, rarity, beschreibung, element)
    def __repr__(self):
        rarity_symbol = RARITY_SYMBOLS.get(self.rarity, "")
        return f"{rarity_symbol} ⚔️ {self.name} (+{self.schaden_bonus} ATK)"
    def to_dict(self):
        data = super().to_dict()
        data["schaden_bonus"] = self.schaden_bonus
        return data
class Ruestung(Item):
    """Rüstung mit Schutzwert und Resistenzen"""
    def __init__(self, name, schutz_bonus, rarity=ItemRarityEnum.COMMON,
                 element_resistance=None, beschreibung="", wert=None):
        self.schutz_bonus = schutz_bonus
        self.element_resistance = element_resistance or {}
        
        if wert is None:
            wert = schutz_bonus * (rarity.value * 4)
        
        super().__init__(name, ItemType.RUESTUNG, wert, rarity, beschreibung)
    def __repr__(self):
        rarity_symbol = RARITY_SYMBOLS.get(self.rarity, "")
        return f"{rarity_symbol} 🛡️ {self.name} (+{self.schutz_bonus} DEF)"
    def to_dict(self):
        data = super().to_dict()
        data["schutz_bonus"] = self.schutz_bonus
        data["element_resistance"] = self.element_resistance
        return data
class Trank(Item):
    """Trank mit Heilungs- oder Buff-Effekten"""
    def __init__(self, name, heilung=0, mana_regen=0, buff_type=None,
                 rarity=ItemRarityEnum.COMMON, beschreibung="", wert=None):
        self.heilung = heilung
        self.mana_regen = mana_regen
        self.buff_type = buff_type
        if wert is None:
            wert = (heilung + mana_regen) * 2
        super().__init__(name, ItemType.TRANK, wert, rarity, beschreibung)
    def __repr__(self):
        rarity_symbol = RARITY_SYMBOLS.get(self.rarity, "")
        effects = []
        if self.heilung > 0:
            effects.append(f"❤️{self.heilung}")
        if self.mana_regen > 0:
            effects.append(f"💙{self.mana_regen}")
        effect_str = " ".join(effects)
        return f"{rarity_symbol} 🧪 {self.name} ({effect_str})"
def to_dict(self):
        data = super().to_dict()
        data["heilung"] = self.heilung
        data["mana_regen"] = self.mana_regen
        data["buff_type"] = self.buff_type
        return data


class Schmuck(Item):
    """Schmuck mit speziellen Effekten"""
    
    def __init__(self, name, stat_bonuses=None, special_effect=None,
                 rarity=ItemRarityEnum.COMMON, beschreibung="", wert=None):
        self.stat_bonuses = stat_bonuses or {}
        self.special_effect = special_effect
        
        if wert is None:
            wert = sum(self.stat_bonuses.values()) * 3
        
        super().__init__(name, ItemType.SCHMUCK, wert, rarity, beschreibung)
    
    def __repr__(self):
        rarity_symbol = RARITY_SYMBOLS.get(self.rarity, "")
        return f"{rarity_symbol} 💍 {self.name}"
    
    def to_dict(self):
        data = super().to_dict()
        data["stat_bonuses"] = self.stat_bonuses
        data["special_effect"] = self.special_effect
        return data


class Inventar:
    """Verwaltung des Spieler-Inventars"""
    
    MAX_ITEMS = 30
    MAX_STACK_SIZE = 99
    
    def __init__(self):
        self.items = []
        self.equipment_slots = {
            "waffe": None,
            "ruestung": None,
            "schmuck_1": None,
            "schmuck_2": None,
        }
    
    def add_item(self, item, menge=1):
        """Fügt Item zum Inventar hinzu"""
        if len(self.items) >= self.MAX_ITEMS:
            return False, f"❌ Inventar ist voll! (Max. {self.MAX_ITEMS} Items)"
        
        for _ in range(menge):
            self.items.append(item)
        
        return True, f"✅ {item.name} hinzugefügt"
    
    def remove_item(self, index):
        """Entfernt Item nach Index"""
        if 0 <= index < len(self.items):
            item = self.items.pop(index)
            return True, f"❌ {item.name} entfernt"
        return False, "❌ Ungültiger Index"
    
    def get_item(self, index):
        """Gibt Item nach Index zurück"""
        if 0 <= index < len(self.items):
            return self.items[index]
        return None
    
    def equip_item(self, index, slot_type):
        """Rüstet Item in Slot aus"""
        item = self.get_item(index)
        if not item:
            return False, "❌ Item nicht gefunden"
        
        if item.item_type == ItemType.WAFFE:
            self.equipment_slots["waffe"] = item
            return True, f"⚔️ {item.name} ausgerüstet"
        elif item.item_type == ItemType.RUESTUNG:
            self.equipment_slots["ruestung"] = item
            return True, f"🛡️ {item.name} ausgerüstet"
        elif item.item_type == ItemType.SCHMUCK:
            slot = "schmuck_1" if self.equipment_slots["schmuck_1"] is None else "schmuck_2"
            self.equipment_slots[slot] = item
            return True, f"💍 {item.name} ausgerüstet"
        
        return False, "❌ Kann diesen Item-Typ nicht ausrüsten"
    
    def use_consumable(self, index):
        """Verwendet Verbrauchsgegenstand"""
        item = self.get_item(index)
        if not item or item.item_type != ItemType.TRANK:
            return False, "❌ Kann diesen Item nicht verwenden"
        
        self.remove_item(index)
        return True, item
    
    def get_equipped_items(self):
        """Gibt alle ausgerüsteten Items zurück"""
        return self.equipment_slots.copy()
    
    def display(self):
        """Zeigt Inventar an"""
        print(f"\n{Colors.CYAN}{'='*60}")
        print(f"📦 INVENTAR ({len(self.items)}/{self.MAX_ITEMS})")
        print(f"{'='*60}{Colors.RESET}\n")
        
        if not self.items:
            print("   Leer")
        else:
            for i, item in enumerate(self.items, 1):
                print(f"   {i}. {item}")
        
        print(f"\n{Colors.CYAN}AUSRÜSTUNG:{Colors.RESET}")
        for slot, item in self.equipment_slots.items():
            if item:
                print(f"   {slot}: {item}")
            else:
                print(f"   {slot}: (leer)")
    
    def to_dict(self):
        """Konvertiert Inventar zu Dictionary"""
        return {
            "items": [item.to_dict() for item in self.items],
            "equipment_slots": {
                slot: item.to_dict() if item else None 
                for slot, item in self.equipment_slots.items()
            }
        }
    
    def from_dict(self, data):
        """Lädt Inventar aus Dictionary"""
        self.items = [Item.from_dict(i) for i in data.get("items", [])]


class ItemFactory:
    """Factory für Item-Erstellung"""
    
    WAFFEN_DATABASE = [
        {"name": "Holzstab", "schaden": 5, "rarity": ItemRarityEnum.COMMON, "element": ElementType.PHYSISCH},
        {"name": "Eisenschwert", "schaden": 15, "rarity": ItemRarityEnum.COMMON, "element": ElementType.PHYSISCH},
        {"name": "Flammenklinge", "schaden": 18, "rarity": ItemRarityEnum.UNCOMMON, "element": ElementType.FEUER},
        {"name": "Frostbrand", "schaden": 18, "rarity": ItemRarityEnum.UNCOMMON, "element": ElementType.EIS},
        {"name": "Blitzstab", "schaden": 20, "rarity": ItemRarityEnum.UNCOMMON, "element": ElementType.BLITZ},
        {"name": "Heiliges Schwert", "schaden": 22, "rarity": ItemRarityEnum.RARE, "element": ElementType.HEILIG},
        {"name": "Schattendolch", "schaden": 25, "rarity": ItemRarityEnum.RARE, "element": ElementType.DUNKELHEIT},
        {"name": "Drachenklaue", "schaden": 35, "rarity": ItemRarityEnum.EPIC, "element": ElementType.FEUER},
        {"name": "Abyss-Klinge", "schaden": 40, "rarity": ItemRarityEnum.LEGENDARY, "element": ElementType.DUNKELHEIT},
    ]
    
    RUESTUNG_DATABASE = [
        {"name": "Lederrüstung", "schutz": 8, "rarity": ItemRarityEnum.COMMON},
        {"name": "Eisenrüstung", "schutz": 15, "rarity": ItemRarityEnum.COMMON},
        {"name": "Stahlplatte", "schutz": 20, "rarity": ItemRarityEnum.UNCOMMON},
        {"name": "Flammenschutz", "schutz": 22, "rarity": ItemRarityEnum.UNCOMMON},
        {"name": "Frostmantel", "schutz": 22, "rarity": ItemRarityEnum.UNCOMMON},
        {"name": "Drachenschuppe", "schutz": 30, "rarity": ItemRarityEnum.RARE},
        {"name": "Lichtrüstung", "schutz": 32, "rarity": ItemRarityEnum.RARE},
        {"name": "Abgrundpanzer", "schutz": 40, "rarity": ItemRarityEnum.EPIC},
        {"name": "Götterrüstung", "schutz": 50, "rarity": ItemRarityEnum.LEGENDARY},
    ]
    
    TRAENKE_DATABASE = [
        {"name": "Heilstoff", "heilung": 25, "rarity": ItemRarityEnum.COMMON},
        {"name": "Stärketrank", "heilung": 50, "rarity": ItemRarityEnum.UNCOMMON},
        {"name": "Verjüngungstrank", "heilung": 100, "rarity": ItemRarityEnum.RARE},
        {"name": "Manakristall", "mana_regen": 25, "rarity": ItemRarityEnum.UNCOMMON},
        {"name": "Mega-Heiltrank", "heilung": 150, "rarity": ItemRarityEnum.RARE},
        {"name": "Elixier der Weisheit", "heilung": 50, "mana_regen": 50, "rarity": ItemRarityEnum.EPIC},
    ]
    
    @staticmethod
    def create_random_loot(difficulty_level=1):
        """Generiert zufällige Beute basierend auf Schwierigkeit"""
        roll = random.random()
        
        if roll < LEGENDARY_DROP_CHANCE:
            rarity = ItemRarityEnum.LEGENDARY
        elif roll < EPIC_DROP_CHANCE:
            rarity = ItemRarityEnum.EPIC
        elif roll < RARE_DROP_CHANCE:
            rarity = ItemRarityEnum.RARE
        elif roll < UNCOMMON_DROP_CHANCE:
            rarity = ItemRarityEnum.UNCOMMON
        else:
            rarity = ItemRarityEnum.COMMON
        
        item_type = random.choice(["waffe", "ruestung", "trank"])
        
        if item_type == "waffe":
            items = [w for w in ItemFactory.WAFFEN_DATABASE if w["rarity"] == rarity]
            if items:
                data = random.choice(items)
                return Waffe(data["name"], data["schaden"], rarity, data["element"])
        elif item_type == "ruestung":
            items = [r for r in ItemFactory.RUESTUNG_DATABASE if r["rarity"] == rarity]
            if items:
                data = random.choice(items)
                return Ruestung(data["name"], data["schutz"], rarity)
        else:
            items = [t for t in ItemFactory.TRAENKE_DATABASE if t["rarity"] == rarity]
            if items:
                data = random.choice(items)
                return Trank(data["name"], data.get("heilung", 0), data.get("mana_regen", 0), rarity=rarity)
        
        return Item("Geheimnisvoll", ItemType.QUEST, 10, rarity)
    
    @staticmethod
    def create_healing_potions():
        """Erstellt verschiedene Heiltränke"""
        return [
            Trank("Heilstoff", heilung=25, wert=30),
            Trank("Stärkerer Heilstoff", heilung=50, wert=60),
            Trank("Manakristall", mana_regen=30, wert=40),
        ]
