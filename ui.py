import os
import sys
from game_constants import Colors, SCREEN_WIDTH

class UI:
    """Zentrale UI-Verwaltung"""
    
    @staticmethod
    def clear_screen():
        """Löscht Bildschirm"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    @staticmethod
    def print_header(text):
        """Druckt Header"""
        print(f"\n{Colors.CYAN}{'='*SCREEN_WIDTH}")
        print(f"{text.center(SCREEN_WIDTH)}")
        print(f"{'='*SCREEN_WIDTH}{Colors.RESET}\n")
    
    @staticmethod
    def print_section(text):
        """Druckt Sektion"""
        print(f"\n{Colors.YELLOW}{text}{Colors.RESET}")
        print(f"{'-'*len(text)}\n")
    
    @staticmethod
    def print_success(text):
        """Druckt Success-Nachricht"""
        print(f"{Colors.GREEN}✅ {text}{Colors.RESET}")
    
    @staticmethod
    def print_error(text):
        """Druckt Error-Nachricht"""
        print(f"{Colors.RED}❌ {text}{Colors.RESET}")
    
    @staticmethod
    def print_warning(text):
        """Druckt Warning-Nachricht"""
        print(f"{Colors.YELLOW}⚠️  {text}{Colors.RESET}")
    
    @staticmethod
    def print_info(text):
        """Druckt Info-Nachricht"""
        print(f"{Colors.BLUE}ℹ️  {text}{Colors.RESET}")
    
    @staticmethod
    def show_menu(title, options):
        """Zeigt Menü an"""
        print(f"\n{Colors.CYAN}{title}{Colors.RESET}")
        for i, option in enumerate(options, 1):
            print(f"  {i}. {option}")
        
        while True:
            try:
                choice = int(input("\nWähle: > "))
                if 1 <= choice <= len(options):
                    return choice - 1
            except ValueError:
                pass
            UI.print_error("Ungültige Eingabe")
    
    @staticmethod
    def show_text_input(prompt="Eingabe: "):
        """Zeigt Text-Input"""
        return input(f"\n{prompt} > ").strip()
    
    @staticmethod
    def show_yes_no(question):
        """Zeigt Ja/Nein-Frage"""
        response = input(f"\n{question} (j/n) > ").strip().lower()
        return response == 'j'


class MainMenu:
    """Hauptmenü"""
    
    @staticmethod
    def show(game):
        """Zeigt Hauptmenü"""
        while True:
            UI.print_header("🐉 FANTASY RPG 🐉")
            
            print("HAUPTMENÜ")
            print("  1. Spiel starten")
            print("  2. Spiel laden")
            print("  3. Bestenliste")
            print("  4. Einstellungen")
            print("  5. Beenden\n")
            
            choice = input("Wähle (1-5): > ").strip()
            
            if choice == "1":
                return "new_game"
            elif choice == "2":
                return "load_game"
            elif choice == "3":
                return "leaderboard"
            elif choice == "4":
                return "settings"
            elif choice == "5":
                UI.print_info("Auf Wiedersehen!")
                sys.exit(0)
            else:
                UI.print_error("Ungültige Eingabe")


class GameMenu:
    """Spiel-Menü während des Spielens"""
    
    @staticmethod
    def show(spieler, game):
        """Zeigt Spiel-Menü"""
        while True:
            UI.print_header(f"{spieler.name} - Level {spieler.level}")
            
            print("HAUPTMENÜ")
            print("  1. 🗡️  Kämpfen")
            print("  2. 📋 Quests")
            print("  3. 📍 Orte erkunden")
            print("  4. 🏪 Shop")
            print("  5. 📦 Inventar")
            print("  6. 📊 Statistiken")
            print("  7. ⚙️  Einstellungen")
            print("  8. 💾 Speichern")
            print("  9. 🚪 Zum Menü zurück\n")
            
            choice = input("Wähle (1-9): > ").strip()
            
            if choice == "1":
                return "fight"
            elif choice == "2":
                return "quests"
            elif choice == "3":
                return "explore"
            elif choice == "4":
                return "shop"
            elif choice == "5":
                return "inventory"
            elif choice == "6":
                return "statistics"
            elif choice == "7":
                return "settings"
            elif choice == "8":
                return "save"
            elif choice == "9":
                return "main_menu"
            else:
                UI.print_error("Ungültige Eingabe")


class FightMenu:
    """Kampf-Menü"""
    
    @staticmethod
    def show_options():
        """Zeigt Kampf-Optionen"""
        print("\n🗡️  KAMPF-OPTIONEN")
        print("  1. Gegner auswählen")
        print("  2. Schwierigkeitsstufe wählen")
        print("  3. Boss-Kampf")
        print("  4. Zurück\n")
        
        choice = input("Wähle (1-4): > ").strip()
        return choice


class InventoryUI:
    """Inventar-UI"""
    
    @staticmethod
    def show(spieler):
        """Zeigt Inventar-Menü"""
        while True:
            UI.print_header("📦 INVENTAR")
            
            spieler.inventar.display()
            
            print("OPTIONS:")
            print("  1. Item verwenden")
            print("  2. Item ausrüsten")
            print("  3. Item verkaufen")
            print("  4. Zurück\n")
            
            choice = input("Wähle (1-4): > ").strip()
            
            if choice == "1":
                InventoryUI._use_item(spieler)
            elif choice == "2":
                InventoryUI._equip_item(spieler)
            elif choice == "3":
                InventoryUI._sell_item(spieler)
            elif choice == "4":
                break
            else:
                UI.print_error("Ungültige Eingabe")
    
    @staticmethod
    def _use_item(spieler):
        """Verwendet Item"""
        try:
            idx = int(input("\nWähle Item-Nummer (0 zum zurück): > ")) - 1
            if idx == -1:
                return
            
            item = spieler.inventar.get_item(idx)
            if item:
                UI.print_info(f"Verwende: {item.name}")
        except ValueError:
            UI.print_error("Ungültige Eingabe")
    
    @staticmethod
    def _equip_item(spieler):
        """Rüstet Item aus"""
        try:
            idx = int(input("\nWähle Item-Nummer zum Ausrüsten: > ")) - 1
            if idx < 0:
                return
            
            item = spieler.inventar.get_item(idx)
            if item:
                success, msg = spieler.inventar.equip_item(idx, "any")
                print(msg)
        except ValueError:
            UI.print_error("Ungültige Eingabe")
    
    @staticmethod
    def _sell_item(spieler):
        """Verkauft Item"""
        try:
            idx = int(input("\nWähle Item-Nummer zum Verkaufen: > ")) - 1
            if idx < 0:
                return
            
            item = spieler.inventar.get_item(idx)
            if item and item.sellable:
                preis = int(item.wert * 0.5)
                spieler.gold += preis
                spieler.inventar.remove_item(idx)
                UI.print_success(f"{item.name} verkauft für {preis} Gold")
            else:
                UI.print_error("Kann diesen Item nicht verkaufen")
        except ValueError:
            UI.print_error("Ungültige Eingabe")


class ShopUI:
    """Shop-Menü"""
    
    @staticmethod
    def show(spieler, shop):
        """Zeigt Shop-Menü"""
        while True:
            UI.print_header("🏪 SHOP")
            
            print(f"💰 Dein Gold: {spieler.gold}\n")
            print("VERFÜGBARE ITEMS:")
            
            items = shop.items
            for i, item in enumerate(items, 1):
                print(f"  {i}. {item} - Preis: {item.wert} Gold")
            
            print(f"  {len(items)+1}. Zurück\n")
            
            choice = input("Wähle Item-Nummer: > ").strip()
            
            try:
                idx = int(choice) - 1
                
                if idx == len(items):
                    break
                
                if 0 <= idx < len(items):
                    item = items[idx]
                    if spieler.gold >= item.wert:
                        spieler.gold -= item.wert
                        success, msg = spieler.inventar.add_item(item)
                        print(msg)
                    else:
                        UI.print_error("Nicht genug Gold!")
            except ValueError:
                UI.print_error("Ungültige Eingabe")


class QuestUI:
    """Quest-Menü"""
    
    @staticmethod
    def show(spieler, quest_manager):
        """Zeigt Quest-Menü"""
        while True:
            UI.print_header("📋 QUESTS")
            
            print("OPTIONS:")
            print("  1. Aktive Quests")
            print("  2. Neue Quest annehmen")
            print("  3. Tägliche Quests")
            print("  4. Abgeschlossene Quests")
            print("  5. Zurück\n")
            
            choice = input("Wähle (1-5): > ").strip()
            
            if choice == "1":
                quest_manager.display_quests()
            elif choice == "2":
                quest = quest_manager.generate_random_quest()
                quest_manager.add_quest(quest)
                UI.print_success(f"Quest angenommen: {quest.name}")
            elif choice == "3":
                quest_manager.display_daily_quests()
            elif choice == "4":
                quest_manager.display_completed()
            elif choice == "5":
                break
            else:
                UI.print_error("Ungültige Eingabe")


class SettingsUI:
    """Einstellungs-Menü"""
    
    @staticmethod
    def show(game):
        """Zeigt Einstellungen"""
        while True:
            UI.print_header("⚙️  EINSTELLUNGEN")
            
            print("OPTIONEN:")
            print("  1. Schwierigkeit")
            print("  2. Sound")
            print("  3. Grafik")
            print("  4. Sprache")
            print("  5. Über")
            print("  6. Zurück\n")
            
            choice = input("Wähle (1-6): > ").strip()
            
            if choice == "1":
                SettingsUI._difficulty_menu()
            elif choice == "2":
                UI.print_info("Sound-Optionen nicht verfügbar")
            elif choice == "3":
                UI.print_info("Grafik-Optionen nicht verfügbar")
            elif choice == "4":
                UI.print_info("Sprache: Deutsch")
            elif choice == "5":
                SettingsUI._about()
            elif choice == "6":
                break
    
    @staticmethod
    def _difficulty_menu():
        """Schwierigkeitsmenü"""
        print("\nSCHWIERIGKEIT:")
        print("  1. Leicht")
        print("  2. Normal")
        print("  3. Schwer")
        print("  4. Nightmare")
        
        choice = input("\nWähle: > ").strip()
        
        difficulties = {
            "1": "Leicht",
            "2": "Normal",
            "3": "Schwer",
            "4": "Nightmare"
        }
        
        if choice in difficulties:
            UI.print_success(f"Schwierigkeit: {difficulties[choice]}")
    
    @staticmethod
    def _about():
        """About-Seite"""
        print(f"\n{Colors.CYAN}{'='*SCREEN_WIDTH}")
        print("Fantasy RPG - Version 1.0")
        print("Ein großes Text-Adventure Rollenspiel in Python")
        print(f"{'='*SCREEN_WIDTH}{Colors.RESET}\n")


class StatisticsUI:
    """Statistiken-Anzeige"""
    
    @staticmethod
    def show(spieler):
        """Zeigt Statistiken"""
        from save_system import GameStatistics
        
        GameStatistics.generate_report(spieler)
        input("\nDrücke Enter um zurückzukehren...")
