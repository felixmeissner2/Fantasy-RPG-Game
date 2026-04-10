import random
from game_constants import (
    LocationType, Colors, LOCATION_SYMBOLS, DifficultyEnum
)
from enemy import GegnerDatabase, Gegner, BossGegner

class Location:
    """Basis-Ort-Klasse"""
    
    def __init__(self, name, location_type, beschreibung, level_range=(1, 3)):
        self.name = name
        self.location_type = location_type
        self.beschreibung = beschreibung
        self.level_range = level_range
        self.gegner_spawn_rate = 0.6
        self.besucht = False
        self.events = []
    
    def get_gegner(self):
        """Generiert Gegner für diesen Ort"""
        level = random.randint(self.level_range[0], self.level_range[1])
        return GegnerDatabase.get_gegner_by_level(level)
    
    def visit(self):
        """Besucht diesen Ort"""
        self.besucht = True
        return self.get_description()
    
    def get_description(self):
        """Gibt Ortsbeschreibung"""
        symbol = LOCATION_SYMBOLS.get(self.location_type, "📍")
        return f"{symbol} {self.name}: {self.beschreibung}"
    
    def __repr__(self):
        symbol = LOCATION_SYMBOLS.get(self.location_type, "📍")
        return f"{symbol} {self.name}"


class Dungeon(Location):
    """Dungeon mit mehreren Ebenen"""
    
    def __init__(self, name, schwierigkeit=DifficultyEnum.NORMAL, ebenen=3):
        super().__init__(
            name,
            LocationType.DUNGEON,
            "Ein gefährlicher Dungeon voller Monster",
            level_range=(schwierigkeit.value, schwierigkeit.value + 3)
        )
        self.schwierigkeit = schwierigkeit
        self.ebenen = ebenen
        self.aktuelle_ebene = 1
        self.gegner_pro_ebene = 5
        self.boss_auf_letzter_ebene = True
    
    def get_boss(self):
        """Gibt Boss für diese Ebene"""
        level = min(10, self.level_range[1] + self.aktuelle_ebene)
        return BossGegner.create_random_boss()
    
    def enter_dungeon(self):
        """Betritt Dungeon"""
        print(f"\n{Colors.MAGENTA}{'='*60}")
        print(f"🕳️  Du betrittst {self.name}")
        print(f"Schwierigkeit: {self.schwierigkeit.name}")
        print(f"Ebenen: {self.ebenen}")
        print(f"{'='*60}{Colors.RESET}\n")
    
    def generate_floor_gegner(self):
        """Generiert Gegner für aktuelle Ebene"""
        gegner = []
        for _ in range(self.gegner_pro_ebene):
            gegner.append(self.get_gegner())
        
        if self.aktuelle_ebene == self.ebenen and self.boss_auf_letzter_ebene:
            gegner.append(self.get_boss())
        
        return gegner
    
    def next_floor(self):
        """Geht zur nächsten Ebene"""
        self.aktuelle_ebene += 1
        return self.aktuelle_ebene <= self.ebenen


class Stadt:
    """Stadtbereich mit NPCs und Services"""
    
    def __init__(self, name):
        self.name = name
        self.npcs = []
        self.shops = []
        self.tavern = None
    
    def add_npc(self, npc):
        """Fügt NPC hinzu"""
        self.npcs.append(npc)
    
    def add_shop(self, shop):
        """Fügt Shop hinzu"""
        self.shops.append(shop)
    
    def display_stadt(self):
        """Zeigt Stadt an"""
        print(f"\n{Colors.CYAN}{'='*60}")
        print(f"🏘️  {self.name}")
        print(f"{'='*60}{Colors.RESET}\n")
        
        if self.npcs:
            print("NPCs:")
            for npc in self.npcs:
                print(f"  - {npc}")
        
        if self.shops:
            print("\nShops:")
            for shop in self.shops:
                print(f"  - {shop}")


class Event:
    """Zufälliges Event an einem Ort"""
    
    def __init__(self, name, beschreibung, effekt):
        self.name = name
        self.beschreibung = beschreibung
        self.effekt = effekt
    
    def trigger(self, spieler):
        """Triggert Event"""
        print(f"\n⚡ EVENT: {self.name}")
        print(f"   {self.beschreibung}")
        return self.effekt(spieler)


class LocationManager:
    """Verwaltet alle Orte"""
    
    def __init__(self):
        self.locations = []
        self.besucht_locations = set()
        self._init_locations()
    
    def _init_locations(self):
        """Initialisiert alle Orte"""
        # Wald
        self.locations.append(Location(
            "Dunkler Wald",
            LocationType.WALD,
            "Ein modriger Wald voller verrotteter Bäume",
            (1, 3)
        ))
        
        # Berge
        self.locations.append(Location(
            "Schneebedeckte Berge",
            LocationType.BERGE,
            "Eisige Gipfel mit starkem Wind",
            (3, 5)
        ))
        
        # Höhle
        self.locations.append(Location(
            "Tiefe Höhle",
            LocationType.HOEHLE,
            "Eine dunkle Höhle voller Geheimnisse",
            (2, 4)
        ))
        
        # Schloss
        self.locations.append(Location(
            "Verfallenes Schloss",
            LocationType.SCHLOSS,
            "Ein altes Schloss, halb zerstört",
            (4, 6)
        ))
        
        # Friedhof
        self.locations.append(Location(
            "Alter Friedhof",
            LocationType.FRIEDHOF,
            "Ein gespenstischer Friedhof mit Untoten",
            (2, 5)
        ))
        
        # Dungeons
        self.locations.append(Dungeon(
            "Goblin-Höhle",
            DifficultyEnum.LEICHT,
            2
        ))
        
        self.locations.append(Dungeon(
            "Orc-Festung",
            DifficultyEnum.NORMAL,
            3
        ))
        
        self.locations.append(Dungeon(
            "Dämonentempel",
            DifficultyEnum.SCHWER,
            5
        ))
        
        self.locations.append(Dungeon(
            "Abgrund der Finsternis",
            DifficultyEnum.NIGHTMARE,
            7
        ))
    
    def display_locations(self):
        """Zeigt alle Orte an"""
        print(f"\n{Colors.CYAN}{'='*60}")
        print(f"📍 ORTE")
        print(f"{'='*60}{Colors.RESET}\n")
        
        for i, location in enumerate(self.locations, 1):
            visited = "✓" if location.name in self.besucht_locations else " "
            print(f"   {i}. [{visited}] {location}")
    
    def get_location(self, index):
        """Gibt Ort nach Index"""
        if 0 <= index < len(self.locations):
            return self.locations[index]
        return None
    
    def visit_location(self, location):
        """Besucht Ort"""
        if location:
            self.besucht_locations.add(location.name)
            print(location.get_description())


class EventManager:
    """Verwaltet Events"""
    
    EVENTS = [
        Event(
            "Schatz gefunden!",
            "Du findest einen verborgenen Schatz!",
            lambda p: p.add_gold(random.randint(50, 200))
        ),
        Event(
            "Mehrzahl von Goblins!",
            "Eine Horde Goblins erscheint!",
            lambda p: None  # Kampf
        ),
        Event(
            "Magische Quelle",
            "Du findest eine magische Quelle und wirst geheilt!",
            lambda p: p.heilen(p.max_hp // 2)
        ),
        Event(
            "Geheimnis gelüftet",
            "Du lernst ein altes Geheimnis!",
            lambda p: p.gewinne_erfahrung(50)
        ),
        Event(
            "Fallen!",
            "Du trittst in eine Falle und erleidest Schaden!",
            lambda p: p.nimmt_schaden(20)
        ),
    ]
    
    @staticmethod
    def trigger_random_event(spieler):
        """Triggert zufälliges Event"""
        if random.random() < 0.3:
            event = random.choice(EventManager.EVENTS)
            event.trigger(spieler)
            return True
        return False


class LockedArea:
    """Gesperrter Bereich mit Schlüssel-System"""
    
    def __init__(self, name, required_level, items_inside):
        self.name = name
        self.required_level = required_level
        self.items_inside = items_inside
        self.unlocked = False
    
    def try_unlock(self, spieler):
        """Versucht Bereich freizuschalten"""
        if spieler.level >= self.required_level:
            self.unlocked = True
            print(f"🔓 {self.name} freigeschaltet!")
            return True
        else:
            print(f"🔒 Du brauchst mindestens Level {self.required_level}")
            return False
    
    def collect_loot(self):
        """Sammelt Loot"""
        return self.items_inside if self.unlocked else []


class Tavern:
    """Taverne als Treffpunkt"""
    
    def __init__(self, name):
        self.name = name
        self.visitors = []
        self.rumors = []
    
    def add_rumor(self, rumor):
        """Fügt Gerücht hinzu"""
        self.rumors.append(rumor)
    
    def get_random_rumor(self):
        """Gibt zufälliges Gerücht"""
        if self.rumors:
            return random.choice(self.rumors)
        return "Keine Gerüchte gehört..."
    
    def display(self):
        """Zeigt Taverne an"""
        print(f"\n{Colors.YELLOW}{'='*60}")
        print(f"🍺 {self.name}")
        print(f"{'='*60}{Colors.RESET}\n")
        
        print(f"Gerüchte der Taverne:")
        print(f"  {self.get_random_rumor()}\n")
