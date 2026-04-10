import sys
import time
from datetime import datetime
from game_constants import Colors

from player import Spieler, CharacterClass
from enemy import Gegner, GegnerDatabase, BossGegner
from combat import Kampf
from items import ItemFactory, Item, ItemType, Inventar
from save_system import SaveManager, AchievementManager, Leaderboard, GameStatistics
from quests import QuestManager, KampfQuest
from locations import LocationManager, Location, Dungeon
from ui import UI, MainMenu, GameMenu, FightMenu, InventoryUI, ShopUI, QuestUI, SettingsUI, StatisticsUI
from npc import NPCManager, Shop

class Game:
    """Hauptspielklasse"""
    
    def __init__(self):
        self.spieler = None
        self.save_manager = SaveManager()
        self.quest_manager = QuestManager()
        self.location_manager = LocationManager()
        self.npc_manager = NPCManager()
        self.achievement_manager = AchievementManager()
        self.game_running = False
        self.difficulty = 2  # Normal
        self.start_time = None
        self.pause_time = 0
    
    def main_loop(self):
        """Hauptspiel-Loop"""
        while True:
            choice = MainMenu.show(self)
            
            if choice == "new_game":
                self.create_new_character()
            elif choice == "load_game":
                self.load_character()
            elif choice == "leaderboard":
                Leaderboard.display_leaderboard()
            elif choice == "settings":
                SettingsUI.show(self)
    
    def create_new_character(self):
        """Erstellt neuen Charakter"""
        UI.print_header("CHARAKTER ERSTELLEN")
        
        name = UI.show_text_input("Charakter-Name")
        if not name:
            name = "Held"
        
        print("\nWähle deine Klasse:")
        print("  1. Krieger ⚔️")
        print("  2. Magier 🔮")
        print("  3. Bogenschütze 🏹")
        print("  4. Paladin ⛑️")
        print("  5. Assassine 🗡️")
        print("  6. Druide 🌿\n")
        
        choice = input("Wähle (1-6): > ").strip()
        
        class_map = {
            "1": CharacterClass.KRIEGER,
            "2": CharacterClass.MAGIER,
            "3": CharacterClass.BOGENSCHUETZE,
            "4": CharacterClass.PALADINN,
            "5": CharacterClass.ASSASSINE,
            "6": CharacterClass.DRUIDE,
        }
        
        char_class = class_map.get(choice, CharacterClass.KRIEGER)
        
        self.spieler = Spieler(name, char_class)
        self.start_time = datetime.now()
        
        print(f"\n{Colors.GREEN}✅ {self.spieler.name} ({char_class.value}) erstellt!{Colors.RESET}\n")
        input("Drücke Enter um zu starten...")
        
        self.game_loop()
    
    def load_character(self):
        """Lädt Charakter"""
        UI.print_header("SPIEL LADEN")
        
        saves = self.save_manager.list_saves()
        
        if not saves:
            UI.print_error("Keine Spielstände gefunden")
            return
        
        print("Verfügbare Spielstände:")
        for i, save in enumerate(saves, 1):
            print(f"  {i}. {save['name']} (Level {save['level']}) - {save['save_date']}")
        
        choice = input("\nWähle Spielstand (0 zum zurück): > ").strip()
        
        try:
            idx = int(choice) - 1
            if idx == -1:
                return
            
            if 0 <= idx < len(saves):
                self.spieler = self.save_manager.load_game(saves[idx]["filename"])
                self.start_time = datetime.now()
                self.game_loop()
        except ValueError:
            UI.print_error("Ungültige Eingabe")
    
    def game_loop(self):
        """Spielhauptschleife"""
        self.game_running = True
        
        while self.game_running and self.spieler and self.spieler.hp > 0:
            choice = GameMenu.show(self.spieler, self)
            
            if choice == "fight":
                self.fight_menu()
            elif choice == "quests":
                QuestUI.show(self.spieler, self.quest_manager)
            elif choice == "explore":
                self.explore_menu()
            elif choice == "shop":
                self.shop_menu()
            elif choice == "inventory":
                InventoryUI.show(self.spieler)
            elif choice == "statistics":
                StatisticsUI.show(self.spieler)
            elif choice == "settings":
                SettingsUI.show(self)
            elif choice == "save":
                self.save_character()
            elif choice == "main_menu":
                if UI.show_yes_no("Wirklich zum Hauptmenü? (Speichern nicht vergessen!)"):
                    self.game_running = False
        
        if self.spieler.hp <= 0:
            UI.print_header("💀 DU BIST TOT")
            print("Dein Abenteuer endet hier...")
            
            Leaderboard.add_entry(self.spieler)
            self.game_running = False
    
    def fight_menu(self):
        """Kampfmenü"""
        UI.print_header("⚔️  KÄMPFEN")
        
        print("KAMPF-OPTIONEN:")
        print("  1. Gegner nach Level wählen")
        print("  2. Boss-Kampf")
        print("  3. Zufälliger Gegner")
        print("  4. Zurück\n")
        
        choice = input("Wähle (1-4): > ").strip()
        
        if choice == "1":
            level = UI.show_text_input("Level des Gegners (1-10)")
            try:
                level = max(1, min(10, int(level)))
                gegner = GegnerDatabase.get_gegner_by_level(level)
                self.start_combat(gegner)
            except ValueError:
                UI.print_error("Ungültig")
        
        elif choice == "2":
            gegner = BossGegner.create_random_boss()
            self.start_combat(gegner)
        
        elif choice == "3":
            gegner = GegnerDatabase.get_random_gegner(self.spieler.level + 2)
            self.start_combat(gegner)
    
    def start_combat(self, gegner):
        """Startet Kampf"""
        kampf = Kampf(self.spieler, gegner)
        result = kampf.kampf_starten()
        
        if result is True:
            # Gewonnen
            achievements = self.achievement_manager.check_achievements(self.spieler)
            for achievement in achievements:
                self.achievement_manager.display_achievement(achievement)
        elif result is False:
            # Verloren
            UI.print_header("💀 KAMPF VERLOREN")
            self.spieler.hp = 1
        elif result is None:
            UI.print_info("Flucht erfolgreich")
        
        input("\nDrücke Enter um fortzufahren...")
    
    def explore_menu(self):
        """Erkund-Menü"""
        while True:
            UI.print_header("📍 ORTE ERKUNDEN")
            
            self.location_manager.display_locations()
            
            print("  0. Zurück\n")
            
            try:
                choice = int(input("Wähle Ort (0 zum zurück): > ")) - 1
                
                if choice == -1:
                    break
                
                location = self.location_manager.get_location(choice)
                
                if location:
                    self.explore_location(location)
            except ValueError:
                UI.print_error("Ungültig")
    
    def explore_location(self, location):
        """Erkundet einen Ort"""
        UI.print_header(f"📍 {location.name}")
        
        print(location.get_description())
        print()
        
        if isinstance(location, Dungeon):
            self.explore_dungeon(location)
        else:
            print("OPTIONEN:")
            print("  1. Gegner suchen")
            print("  2. Zurück\n")
            
            choice = input("Wähle (1-2): > ").strip()
            
            if choice == "1":
                gegner = location.get_gegner()
                self.start_combat(gegner)
        
        self.location_manager.visit_location(location)
    
    def explore_dungeon(self, dungeon):
        """Erkundet Dungeon"""
        dungeon.enter_dungeon()
        
        print("DUNGEON-OPTIONEN:")
        print("  1. Ebene betreten")
        print("  2. Verlassen\n")
        
        choice = input("Wähle (1-2): > ").strip()
        
        if choice == "1":
            self.explore_dungeon_floor(dungeon)
    
    def explore_dungeon_floor(self, dungeon):
        """Erkundet Dungeon-Ebene"""
        gegner_list = dungeon.generate_floor_gegner()
        
        print(f"\n📍 Ebene {dungeon.aktuelle_ebene}/{dungeon.ebenen}")
        print(f"Gegner: {len(gegner_list)}\n")
        
        for gegner in gegner_list:
            print(f"  {gegner}")
            self.start_combat(gegner)
            
            if self.spieler.hp <= 0:
                break
        
        if self.spieler.hp > 0 and dungeon.aktuelle_ebene < dungeon.ebenen:
            if UI.show_yes_no("Nächste Ebene?"):
                dungeon.aktuelle_ebene += 1
                self.explore_dungeon_floor(dungeon)
    
    def shop_menu(self):
        """Shop-Menü"""
        shops = self.npc_manager.get_shops()
        
        if not shops:
            UI.print_error("Keine Shops verfügbar")
            return
        
        print(f"\n{Colors.CYAN}{'='*50}")
        print(f"🏪 SHOPS")
        print(f"{'='*50}{Colors.RESET}\n")
        
        for i, shop in enumerate(shops, 1):
            print(f"  {i}. {shop}")
        
        print("  0. Zurück\n")
        
        choice = input("Wähle Shop: > ").strip()
        
        try:
            idx = int(choice) - 1
            if idx == -1:
                return
            
            if 0 <= idx < len(shops):
                ShopUI.show(self.spieler, shops[idx])
        except ValueError:
            UI.print_error("Ungültig")
    
    def save_character(self):
        """Speichert Charakter"""
        filename = f"{self.spieler.name}_{datetime.now().strftime('%H%M%S')}"
        success = self.save_manager.save_game(self.spieler, filename)
        
        if success:
            UI.print_success("Spiel gespeichert!")
        else:
            UI.print_error("Fehler beim Speichern!")
        
        input("\nDrücke Enter...")
    
    def update_playtime(self):
        """Aktualisiert Spielzeit"""
        if self.start_time:
            elapsed = (datetime.now() - self.start_time).total_seconds()
            self.spieler.zeit_gespielt = int(elapsed)
    
    def run(self):
        """Startet das Spiel"""
        try:
            UI.clear_screen()
            self.main_loop()
        except KeyboardInterrupt:
            print(f"\n\n{Colors.YELLOW}⚠️  Spiel unterbrochen{Colors.RESET}")
            
            if self.spieler and UI.show_yes_no("Spielstand speichern?"):
                self.save_character()
            
            print(f"{Colors.YELLOW}Auf Wiedersehen!{Colors.RESET}")
            sys.exit(0)


def main():
    """Einstiegspunkt"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
