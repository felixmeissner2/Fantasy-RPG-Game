import random
from datetime import datetime, timedelta
from game_constants import Colors, QUEST_REWARD_MULTIPLIER, DAILY_QUEST_LIMIT

class Quest:
    """Basis-Quest-Klasse"""
    
    def __init__(self, name, beschreibung, ziel, belohnung_exp, belohnung_gold,
                 quest_id=None, schwierigkeit=1):
        self.name = name
        self.beschreibung = beschreibung
        self.ziel = ziel
        self.belohnung_exp = int(belohnung_exp * QUEST_REWARD_MULTIPLIER)
        self.belohnung_gold = int(belohnung_gold * QUEST_REWARD_MULTIPLIER)
        self.quest_id = quest_id or f"quest_{random.randint(10000, 99999)}"
        self.schwierigkeit = schwierigkeit
        self.abgeschlossen = False
        self.progress = 0
        self.erstellt_am = datetime.now()
    
    def is_complete(self):
        """Prüft ob Quest abgeschlossen"""
        return self.progress >= self.ziel
    
    def add_progress(self, amount=1):
        """Erhöht Quest-Progress"""
        self.progress = min(self.progress + amount, self.ziel)
        return self.is_complete()
    
    def complete(self):
        """Markiert Quest als abgeschlossen"""
        self.abgeschlossen = True
    
    def __repr__(self):
        status = "✅" if self.abgeschlossen else "⏳"
        progress_str = f"{self.progress}/{self.ziel}"
        return f"{status} {self.name} ({progress_str})"
    
    def to_dict(self):
        return {
            "quest_id": self.quest_id,
            "name": self.name,
            "beschreibung": self.beschreibung,
            "ziel": self.ziel,
            "progress": self.progress,
            "belohnung_exp": self.belohnung_exp,
            "belohnung_gold": self.belohnung_gold,
            "abgeschlossen": self.abgeschlossen,
            "schwierigkeit": self.schwierigkeit
        }


class KampfQuest(Quest):
    """Quest zum Besiegen von Gegnern"""
    
    def __init__(self, gegner_name, anzahl, belohnung_exp=None, belohnung_gold=None):
        self.gegner_name = gegner_name
        self.anzahl = anzahl
        
        if belohnung_exp is None:
            belohnung_exp = 50 * anzahl
        if belohnung_gold is None:
            belohnung_gold = 30 * anzahl
        
        name = f"{gegner_name}-Jäger"
        beschreibung = f"Besiege {anzahl} {gegner_name}"
        schwierigkeit = min(5, max(1, anzahl // 3))
        
        super().__init__(
            name, beschreibung, anzahl, 
            belohnung_exp, belohnung_gold,
            schwierigkeit=schwierigkeit
        )
    
    def check_enemy_defeated(self, gegner_name):
        """Prüft ob Gegner passt"""
        if gegner_name.lower() == self.gegner_name.lower():
            return self.add_progress()
        return False


class SammelmQuest(Quest):
    """Quest zum Sammeln von Items"""
    
    def __init__(self, item_name, anzahl, belohnung_exp=None, belohnung_gold=None):
        self.item_name = item_name
        
        if belohnung_exp is None:
            belohnung_exp = 30 * anzahl
        if belohnung_gold is None:
            belohnung_gold = 20 * anzahl
        
        name = f"Sammle {item_name}"
        beschreibung = f"Sammle {anzahl} {item_name}"
        
        super().__init__(
            name, beschreibung, anzahl,
            belohnung_exp, belohnung_gold,
            schwierigkeit=1
        )
    
    def check_item_collected(self, item_name, amount=1):
        """Prüft ob Item passt"""
        if item_name.lower() == self.item_name.lower():
            return self.add_progress(amount)
        return False


class ExplorationQuest(Quest):
    """Quest zum Erkunden von Orten"""
    
    def __init__(self, orte, belohnung_exp=None, belohnung_gold=None):
        self.orte = orte
        self.besuchte_orte = set()
        
        if belohnung_exp is None:
            belohnung_exp = 50 * len(orte)
        if belohnung_gold is None:
            belohnung_gold = 40 * len(orte)
        
        name = f"Erkunde {len(orte)} Orte"
        beschreibung = f"Besuche: {', '.join(orte)}"
        
        super().__init__(
            name, beschreibung, len(orte),
            belohnung_exp, belohnung_gold,
            schwierigkeit=2
        )
    
    def visit_location(self, location):
        """Markiert Ort als besucht"""
        if location in self.orte and location not in self.besuchte_orte:
            self.besuchte_orte.add(location)
            return self.add_progress()
        return False


class DailyQuest(Quest):
    """Tägliche Quest"""
    
    def __init__(self, name, beschreibung, ziel, belohnung_exp, belohnung_gold):
        super().__init__(
            name, beschreibung, ziel,
            belohnung_exp, belohnung_gold,
            schwierigkeit=1
        )
        self.expires_at = datetime.now() + timedelta(hours=24)
        self.quest_type = "daily"
    
    def is_expired(self):
        """Prüft ob Quest abgelaufen"""
        return datetime.now() >= self.expires_at
    
    def __repr__(self):
        status = "✅" if self.abgeschlossen else "⏳"
        time_left = (self.expires_at - datetime.now()).seconds // 3600
        return f"{status} {self.name} (verläuft in {time_left}h)"


class QuestManager:
    """Verwaltet Quests"""
    
    QUEST_TEMPLATES = [
        ("Goblin-Jäger", KampfQuest, {"gegner_name": "Goblin", "anzahl": 3}),
        ("Orc-Vernichter", KampfQuest, {"gegner_name": "Orc", "anzahl": 2}),
        ("Troll-Töter", KampfQuest, {"gegner_name": "Troll", "anzahl": 1}),
        ("Holz sammeln", SammelmQuest, {"item_name": "Holz", "anzahl": 5}),
        ("Stein sammeln", SammelmQuest, {"item_name": "Stein", "anzahl": 8}),
    ]
    
    def __init__(self):
        self.active_quests = []
        self.completed_quests = []
        self.daily_quests = []
        self.achievements = []
    
    def add_quest(self, quest):
        """Fügt Quest hinzu"""
        self.active_quests.append(quest)
        return quest
    
    def remove_quest(self, quest_id):
        """Entfernt Quest"""
        self.active_quests = [q for q in self.active_quests if q.quest_id != quest_id]
    
    def complete_quest(self, quest_id, spieler):
        """Vervollständigt eine Quest"""
        quest = None
        for q in self.active_quests:
            if q.quest_id == quest_id:
                quest = q
                break
        
        if not quest:
            return False, "❌ Quest nicht gefunden"
        
        if not quest.is_complete():
            return False, f"❌ Quest nicht fertig ({quest.progress}/{quest.ziel})"
        
        quest.complete()
        self.active_quests.remove(quest)
        self.completed_quests.append(quest)
        
        # Belohnungen
        spieler.gewinne_erfahrung(quest.belohnung_exp)
        spieler.add_gold(quest.belohnung_gold)
        
        return True, f"✅ Quest '{quest.name}' abgeschlossen! +{quest.belohnung_exp} EXP, +{quest.belohnung_gold} Gold"
    
    def generate_random_quest(self):
        """Generiert zufällige Quest"""
        quest_type = random.choice([KampfQuest, SammelmQuest, ExplorationQuest])
        
        if quest_type == KampfQuest:
            gegner_names = ["Goblin", "Orc", "Troll", "Skelett"]
            return quest_type(
                random.choice(gegner_names),
                random.randint(1, 5)
            )
        elif quest_type == SammelmQuest:
            item_names = ["Holz", "Stein", "Metall", "Kristall"]
            return quest_type(
                random.choice(item_names),
                random.randint(3, 10)
            )
        else:
            orte = ["Wald", "Berg", "Dungeon"]
            return ExplorationQuest(random.sample(orte, 2))
    
    def generate_daily_quests(self):
        """Generiert tägliche Quests"""
        self.daily_quests = []
        
        for _ in range(DAILY_QUEST_LIMIT):
            quest = self.generate_random_quest()
            daily = DailyQuest(
                quest.name,
                quest.beschreibung,
                quest.ziel,
                int(quest.belohnung_exp * 1.5),
                int(quest.belohnung_gold * 1.5)
            )
            self.daily_quests.append(daily)
    
    def display_quests(self):
        """Zeigt alle Quests an"""
        print(f"\n{Colors.CYAN}{'='*60}")
        print(f"📋 VERFÜGBARE QUESTS")
        print(f"{'='*60}{Colors.RESET}\n")
        
        if not self.active_quests:
            print("   Keine aktiven Quests")
        else:
            for i, quest in enumerate(self.active_quests, 1):
                difficulty = "⭐" * quest.schwierigkeit
                print(f"   {i}. {quest} {difficulty}")
                print(f"      {quest.beschreibung}")
                print(f"      Belohnung: +{quest.belohnung_exp} EXP, +{quest.belohnung_gold} Gold\n")
    
    def display_daily_quests(self):
        """Zeigt tägliche Quests an"""
        print(f"\n{Colors.CYAN}{'='*60}")
        print(f"📅 TÄGLICHE QUESTS")
        print(f"{'='*60}{Colors.RESET}\n")
        
        # Abgelaufene entfernen
        self.daily_quests = [q for q in self.daily_quests if not q.is_expired()]
        
        if not self.daily_quests:
            print("   Keine täglichen Quests verfügbar")
        else:
            for i, quest in enumerate(self.daily_quests, 1):
                print(f"   {i}. {quest}")
                print(f"      {quest.beschreibung}")
                print(f"      Belohnung: +{quest.belohnung_exp} EXP, +{quest.belohnung_gold} Gold\n")
    
    def display_completed(self):
        """Zeigt abgeschlossene Quests an"""
        print(f"\n{Colors.GREEN}{'='*60}")
        print(f"✅ ABGESCHLOSSENE QUESTS ({len(self.completed_quests)})")
        print(f"{'='*60}{Colors.RESET}\n")
        
        for i, quest in enumerate(self.completed_quests[-10:], 1):
            print(f"   {i}. {quest.name}")
            print(f"      +{quest.belohnung_exp} EXP, +{quest.belohnung_gold} Gold\n")


class QuestGiver:
    """NPC der Quests vergibt"""
    
    def __init__(self, name, location, quest_templates):
        self.name = name
        self.location = location
        self.quest_templates = quest_templates
        self.given_quests = []
    
    def give_quest(self):
        """Gibt zufällige Quest"""
        template = random.choice(self.quest_templates)
        
        if template[0] == "KampfQuest":
            quest = KampfQuest(
                template[1]["gegner_name"],
                template[1]["anzahl"]
            )
        elif template[0] == "SammelmQuest":
            quest = SammelmQuest(
                template[1]["item_name"],
                template[1]["anzahl"]
            )
        else:
            quest = ExplorationQuest(
                template[1]["orte"]
            )
        
        self.given_quests.append(quest)
        return quest
    
    def __repr__(self):
        return f"💬 {self.name} ({self.location})"
