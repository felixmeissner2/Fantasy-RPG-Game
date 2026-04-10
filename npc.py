import random
from game_constants import NpcType, Colors

class DialogOption:
    """Dialog-Option"""
    
    def __init__(self, text, response, action=None):
        self.text = text
        self.response = response
        self.action = action
    
    def __repr__(self):
        return self.text


class Dialog:
    """Dialog mit mehreren Optionen"""
    
    def __init__(self, initial_text, options):
        self.initial_text = initial_text
        self.options = options
    
    def show(self):
        """Zeigt Dialog an"""
        print(f"\n{Colors.CYAN}{self.initial_text}{Colors.RESET}\n")
        
        for i, option in enumerate(self.options, 1):
            print(f"  {i}. {option.text}")
        
        while True:
            try:
                choice = int(input("\nWähle (1-{}): > ".format(len(self.options)))) - 1
                if 0 <= choice < len(self.options):
                    return self.options[choice]
            except ValueError:
                pass
            print("❌ Ungültige Eingabe")


class NPC:
    """Nicht-Spieler-Charakter"""
    
    def __init__(self, name, npc_type, dialog_text=""):
        self.name = name
        self.npc_type = npc_type
        self.dialog_text = dialog_text
        self.inventory = []
        self.reputation = 0
        self.quest_given = False
        self.dialogs = self._init_dialogs()
    
    def _init_dialogs(self):
        """Initialisiert Dialog basierend auf NPC-Typ"""
        if self.npc_type == NpcType.HAENDLER:
            return self._haendler_dialogs()
        elif self.npc_type == NpcType.QUEST_GEBER:
            return self._quest_geber_dialogs()
        elif self.npc_type == NpcType.SCHMIED:
            return self._schmied_dialogs()
        elif self.npc_type == NpcType.HEILER:
            return self._heiler_dialogs()
        else:
            return self._standard_dialogs()
    
    def _haendler_dialogs(self):
        """Dialog für Händler"""
        return {
            "greeting": Dialog(
                f"Hallo {self.name}! Willkommen in meinem Shop. Was möchtest du kaufen?",
                [
                    DialogOption("Ich hätte gerne Waffen", "Großartig! Schau dir meine Waffen an."),
                    DialogOption("Hast du Rüstungen?", "Natürlich, ich habe die besten Rüstungen!"),
                    DialogOption("Auf Wiedersehen", "Komm bald wieder!"),
                ]
            ),
            "farewell": "Viel Glück auf deiner Reise!"
        }
    
    def _quest_geber_dialogs(self):
        """Dialog für Quest-Geber"""
        return {
            "greeting": Dialog(
                f"Grüße, {self.name}! Ich habe eine wichtige Aufgabe für dich.",
                [
                    DialogOption("Was ist deine Quest?", "Ich brauche dich zum Kampf zu helfen."),
                    DialogOption("Erzähl mir mehr", "Es ist sehr geheimnisvoll und wichtig."),
                    DialogOption("Ich bin nicht interessiert", "Schade, dann musst du gehen."),
                ]
            ),
            "farewell": "Möge Glück mit dir sein!"
        }
    
    def _schmied_dialogs(self):
        """Dialog für Schmied"""
        return {
            "greeting": Dialog(
                f"{self.name}: Willkommen in meiner Schmiede! Ich kann deine Waffen verbessern.",
                [
                    DialogOption("Verbessere meine Waffe", "Das kostet dich... lass mich sehen."),
                    DialogOption("Wie lange dauert es?", "Etwa eine Stunde für eine gute Arbeit."),
                    DialogOption("Auf Wiedersehen", "Komm wieder wenn du Hilfe brauchst!"),
                ]
            ),
            "farewell": "Deine Waffe wird großartig sein!"
        }
    
    def _heiler_dialogs(self):
        """Dialog für Heiler"""
        return {
            "greeting": Dialog(
                f"{self.name}: Du siehst verletzt aus! Kann ich dir helfen?",
                [
                    DialogOption("Heile mich!", "Sehr gerne! Das kostet 50 Gold."),
                    DialogOption("Ich bin ok", "Wenn du sicher bist..."),
                    DialogOption("Auf Wiedersehen", "Mögest du gesund bleiben!"),
                ]
            ),
            "farewell": "Kümmere dich um dich selbst!"
        }
    
    def _standard_dialogs(self):
        """Standard-Dialog"""
        return {
            "greeting": Dialog(
                f"{self.name}: Hallo! Wie geht es dir?",
                [
                    DialogOption("Mir geht es gut", "Das freut mich zu hören!"),
                    DialogOption("Auf Wiedersehen", "Bis später!"),
                ]
            ),
            "farewell": "Viel Spaß noch!"
        }
    
    def interact(self, spieler):
        """Interaktion mit NPC"""
        print(f"\n{Colors.MAGENTA}{'='*50}")
        print(f"💬 {self.name} ({self.npc_type.value})")
        print(f"{'='*50}{Colors.RESET}")
        
        dialog = self.dialogs.get("greeting")
        if dialog:
            option = dialog.show()
            print(f"\n{Colors.MAGENTA}{self.name}: {option.response}{Colors.RESET}")
            
            # Effekt ausführen
            if option.action:
                option.action(spieler)
    
    def give_item(self, item):
        """Gibt Item"""
        self.inventory.append(item)
    
    def get_items(self):
        """Gibt Inventar"""
        return self.inventory.copy()
    
    def __repr__(self):
        icon = {
            NpcType.HAENDLER: "🏪",
            NpcType.QUEST_GEBER: "📜",
            NpcType.SCHMIED: "🔨",
            NpcType.HEILER: "⚕️",
            NpcType.RATGEBER: "🧙",
            NpcType.TAVERNE_KEEPER: "🍺",
        }.get(self.npc_type, "💬")
        
        return f"{icon} {self.name}"


class Shop:
    """Shop eines NPC"""
    
    def __init__(self, name, npc):
        self.name = name
        self.npc = npc
        self.items = []
        self.prices = {}
    
    def add_item(self, item, preis=None):
        """Fügt Item zu Shop hinzu"""
        if preis is None:
            preis = item.wert
        
        self.items.append(item)
        self.prices[item.id] = preis
    
    def get_price(self, item):
        """Gibt Preis für Item"""
        return self.prices.get(item.id, item.wert)
    
    def sell_item(self, item, spieler):
        """Verkauft Item an Spieler"""
        preis = self.get_price(item)
        
        if spieler.spend_gold(preis):
            self.items.remove(item)
            return True, f"✅ {item.name} gekauft für {preis} Gold"
        else:
            return False, f"❌ Nicht genug Gold (brauchst {preis}, hast {spieler.gold})"
    
    def buy_item(self, item, spieler):
        """Kauft Item vom Spieler"""
        resell_price = int(preis * 0.6)
        spieler.add_gold(resell_price)
        self.items.append(item)
        
        return f"✅ {item.name} verkauft für {resell_price} Gold"
    
    def __repr__(self):
        return f"🏪 {self.name}"


class NPCManager:
    """Verwaltet alle NPCs"""
    
    def __init__(self):
        self.npcs = []
        self.shops = []
        self._init_npcs()
    
    def _init_npcs(self):
        """Initialisiert NPCs"""
        
        # Händler
        haendler = NPC("Torben", NpcType.HAENDLER, "Willkommen in meinem Shop!")
        self.npcs.append(haendler)
        
        shop = Shop("Torben's Waren", haendler)
        from items import ItemFactory
        for item in ItemFactory.create_healing_potions():
            shop.add_item(item)
        self.shops.append(shop)
        
        # Quest-Geber
        quest_geber = NPC("König Harald", NpcType.QUEST_GEBER, "Ich habe wichtige Aufgaben!")
        self.npcs.append(quest_geber)
        
        # Schmied
        schmied = NPC("Durrin", NpcType.SCHMIED, "Ich kann deine Waffen verbessern!")
        self.npcs.append(schmied)
        
        # Heiler
        heiler = NPC("Lyssa", NpcType.HEILER, "Ich kann deine Wunden heilen!")
        self.npcs.append(heiler)
        
        # Ratgeber
        ratgeber = NPC("Gandor", NpcType.RATGEBER, "Ich kenne viele Geheimnisse...")
        self.npcs.append(ratgeber)
        
        # Taverne-Keeper
        tavern_keeper = NPC("Kael", NpcType.TAVERNE_KEEPER, "Was kann ich für dich machen?")
        self.npcs.append(tavern_keeper)
    
    def get_npc(self, index):
        """Gibt NPC nach Index"""
        if 0 <= index < len(self.npcs):
            return self.npcs[index]
        return None
    
    def list_npcs(self):
        """Listet alle NPCs"""
        print(f"\n{Colors.CYAN}{'='*50}")
        print(f"💬 NPCs")
        print(f"{'='*50}{Colors.RESET}\n")
        
        for i, npc in enumerate(self.npcs, 1):
            print(f"  {i}. {npc}")
    
    def interact_with_npc(self, index, spieler):
        """Interagiert mit NPC"""
        npc = self.get_npc(index)
        if npc:
            npc.interact(spieler)
        else:
            print("❌ NPC nicht gefunden")
    
    def get_shops(self):
        """Gibt alle Shops"""
        return self.shops.copy()


class Companion:
    """Begleiter des Spielers"""
    
    COMPANION_TYPES = [
        {"name": "Mittellark", "type": "Wolf", "bonus": {"schaden": 5}},
        {"name": "Felamara", "type": "Elf", "bonus": {"ruestung": 3}},
        {"name": "Grimlock", "type": "Zwerg", "bonus": {"max_hp": 20}},
    ]
    
    def __init__(self, name, companion_type):
        self.name = name
        self.companion_type = companion_type
        self.level = 1
        self.hp = 50
        self.max_hp = 50
        self.loyalty = 50
    
    def gain_loyalty(self, amount):
        """Erhöht Loyalität"""
        self.loyalty = min(100, self.loyalty + amount)
    
    def lose_loyalty(self, amount):
        """Reduziert Loyalität"""
        self.loyalty = max(0, self.loyalty - amount)
    
    def get_stats_bonus(self):
        """Gibt Stats-Bonus"""
        if self.loyalty >= 75:
            bonus_multiplier = 1.5
        elif self.loyalty >= 50:
            bonus_multiplier = 1.25
        elif self.loyalty >= 25:
            bonus_multiplier = 1.0
        else:
            bonus_multiplier = 0.5
        
        return bonus_multiplier
    
    def __repr__(self):
        return f"🐺 {self.name} ({self.companion_type}) - Loyalität: {self.loyalty}%"


class RelationshipSystem:
    """System für Beziehungen zu NPCs"""
    
    def __init__(self):
        self.relationships = {}
    
    def add_relationship(self, npc_name, initial_value=0):
        """Fügt Beziehung hinzu"""
        self.relationships[npc_name] = initial_value
    
    def modify_relationship(self, npc_name, amount):
        """Ändert Beziehungswert"""
        if npc_name in self.relationships:
            self.relationships[npc_name] += amount
            self.relationships[npc_name] = max(-100, min(100, self.relationships[npc_name]))
            
            if amount > 0:
                print(f"💚 {npc_name} mag dich jetzt mehr")
            else:
                print(f"💔 {npc_name} mag dich weniger")
    
    def get_relationship(self, npc_name):
        """Gibt Beziehungswert"""
        return self.relationships.get(npc_name, 0)
    
    def get_relationship_status(self, npc_name):
        """Gibt Beziehungs-Status"""
        value = self.get_relationship(npc_name)
        
        if value >= 75:
            return "Beste Freunde"
        elif value >= 50:
            return "Gute Freunde"
        elif value >= 25:
            return "Freunde"
        elif value >= 0:
            return "Neutral"
        elif value >= -50:
            return "Feindselig"
        else:
            return "Erzfeinde"
