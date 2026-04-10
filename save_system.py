import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from game_constants import SAVE_FOLDER, BACKUP_FOLDER, SAVE_FILE_EXTENSION, Colors

class SaveManager:
    """Verwaltet Speicherung und Laden von Spielständen"""
    
    def __init__(self):
        self.save_folder = Path(SAVE_FOLDER)
        self.backup_folder = Path(BACKUP_FOLDER)
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Stellt sicher, dass alle Ordner existieren"""
        self.save_folder.mkdir(parents=True, exist_ok=True)
        self.backup_folder.mkdir(parents=True, exist_ok=True)
    
    def save_game(self, spieler, filename=None):
        """Speichert Spielstand"""
        if filename is None:
            filename = f"{spieler.name.lower()}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Backup erstellen wenn Datei existiert
        save_path = self.save_folder / f"{filename}{SAVE_FILE_EXTENSION}"
        if save_path.exists():
            self._create_backup(save_path)
        
        # Spielerdaten kompilieren
        save_data = {
            "version": "1.0",
            "save_date": datetime.now().isoformat(),
            "spieler": self._serialize_player(spieler),
            "statistiken": self._get_statistiken(spieler),
        }
        
        try:
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=4, ensure_ascii=False)
            
            print(f"{Colors.GREEN}✅ Spiel gespeichert: {filename}{Colors.RESET}")
            return True
        except Exception as e:
            print(f"{Colors.RED}❌ Fehler beim Speichern: {e}{Colors.RESET}")
            return False
    
    def load_game(self, filename):
        """Lädt Spielstand"""
        save_path = self.save_folder / f"{filename}{SAVE_FILE_EXTENSION}"
        
        if not save_path.exists():
            print(f"{Colors.RED}❌ Spielstand nicht gefunden: {filename}{Colors.RESET}")
            return None
        
        try:
            with open(save_path, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
            
            spieler = self._deserialize_player(save_data["spieler"])
            print(f"{Colors.GREEN}✅ Spiel geladen: {filename}{Colors.RESET}")
            return spieler
        except Exception as e:
            print(f"{Colors.RED}❌ Fehler beim Laden: {e}{Colors.RESET}")
            return None
    
    def list_saves(self):
        """Listet alle Spielstände auf"""
        saves = []
        
        if not self.save_folder.exists():
            return saves
        
        for save_file in self.save_folder.glob(f"*{SAVE_FILE_EXTENSION}"):
            try:
                with open(save_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                saves.append({
                    "filename": save_file.stem,
                    "name": data["spieler"]["name"],
                    "level": data["spieler"]["level"],
                    "save_date": data["save_date"],
                    "gold": data["spieler"]["gold"]
                })
            except:
                continue
        
        return sorted(saves, key=lambda x: x["save_date"], reverse=True)
    
    def delete_save(self, filename):
        """Löscht einen Spielstand"""
        save_path = self.save_folder / f"{filename}{SAVE_FILE_EXTENSION}"
        
        if save_path.exists():
            save_path.unlink()
            print(f"{Colors.YELLOW}⚠️  Spielstand gelöscht: {filename}{Colors.RESET}")
            return True
        
        print(f"{Colors.RED}❌ Spielstand nicht gefunden{Colors.RESET}")
        return False
    
    def _create_backup(self, save_path):
        """Erstellt Backup vor Überschreiben"""
        backup_name = f"{save_path.stem}_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}{SAVE_FILE_EXTENSION}"
        backup_path = self.backup_folder / backup_name
        
        try:
            shutil.copy2(save_path, backup_path)
            self._cleanup_old_backups()
        except:
            pass
    
    def _cleanup_old_backups(self, keep=10):
        """Löscht alte Backups"""
        if not self.backup_folder.exists():
            return
        
        backups = sorted(
            self.backup_folder.glob(f"*_backup_*{SAVE_FILE_EXTENSION}"),
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )
        
        for backup in backups[keep:]:
            try:
                backup.unlink()
            except:
                pass
    
    @staticmethod
    def _serialize_player(spieler):
        """Konvertiert Spieler zu Dictionary"""
        from game_constants import CharacterClass
        
        return {
            "name": spieler.name,
            "character_class": spieler.character_class.name,
            "level": spieler.level,
            "erfahrung": spieler.erfahrung,
            "erfahrung_zum_levelup": spieler.erfahrung_zum_levelup,
            "hp": spieler.hp,
            "max_hp": spieler.max_hp,
            "mana": spieler.mana,
            "max_mana": spieler.max_mana,
            "schaden": spieler.schaden,
            "ruestung": spieler.ruestung,
            "gold": spieler.gold,
            "unentdeckte_punkte": spieler.unentdeckte_punkte,
            "inventar": spieler.inventar.to_dict(),
            "statistiken": {
                "gesamt_schaden": spieler.gesamt_schaden,
                "gesamt_heilung": spieler.gesamt_heilung,
                "kaempfe_gewonnen": spieler.kaempfe_gewonnen,
                "kaempfe_verloren": spieler.kaempfe_verloren,
                "gegner_besiegt": spieler.gegner_besiegt,
                "spielzeit_sekunden": spieler.zeit_gespielt
            }
        }
    
    @staticmethod
    def _deserialize_player(data):
        """Erstellt Spieler aus Dictionary"""
        from player import Spieler
        from game_constants import CharacterClass
        
        spieler = Spieler(
            data["name"],
            CharacterClass[data["character_class"]]
        )
        
        spieler.level = data["level"]
        spieler.erfahrung = data["erfahrung"]
        spieler.erfahrung_zum_levelup = data["erfahrung_zum_levelup"]
        spieler.hp = data["hp"]
        spieler.max_hp = data["max_hp"]
        spieler.mana = data["mana"]
        spieler.max_mana = data["max_mana"]
        spieler.schaden = data["schaden"]
        spieler.ruestung = data["ruestung"]
        spieler.gold = data["gold"]
        spieler.unentdeckte_punkte = data.get("unentdeckte_punkte", 0)
        
        spieler.gesamt_schaden = data["statistiken"].get("gesamt_schaden", 0)
        spieler.gesamt_heilung = data["statistiken"].get("gesamt_heilung", 0)
        spieler.kaempfe_gewonnen = data["statistiken"].get("kaempfe_gewonnen", 0)
        spieler.kaempfe_verloren = data["statistiken"].get("kaempfe_verloren", 0)
        spieler.gegner_besiegt = data["statistiken"].get("gegner_besiegt", {})
        
        return spieler
    
    @staticmethod
    def _get_statistiken(spieler):
        """Sammelt Spieler-Statistiken"""
        return {
            "level": spieler.level,
            "gold": spieler.gold,
            "kaempfe_gewonnen": spieler.kaempfe_gewonnen,
            "kaempfe_verloren": spieler.kaempfe_verloren,
            "gesamt_schaden": spieler.gesamt_schaden,
            "gesamt_heilung": spieler.gesamt_heilung,
        }


class AchievementManager:
    """Verwaltet Erfolge und Leistungen"""
    
    ACHIEVEMENTS = {
        "first_kill": {
            "name": "Erstes Blut",
            "beschreibung": "Besiege deinen ersten Gegner",
            "icon": "🎯"
        },
        "level_10": {
            "name": "Aufsteiger",
            "beschreibung": "Erreiche Level 10",
            "icon": "⬆️"
        },
        "1000_gold": {
            "name": "Goldrausch",
            "beschreibung": "Sammle 1000 Gold",
            "icon": "💰"
        },
        "100_kills": {
            "name": "Schlächter",
            "beschreibung": "Besiege 100 Gegner",
            "icon": "💀"
        },
        "boss_kill": {
            "name": "Boss-Slayer",
            "beschreibung": "Besiege einen Boss",
            "icon": "👹"
        },
        "10_kaempfe_in_folge": {
            "name": "Krieger",
            "beschreibung": "Gewinne 10 Kämpfe in Folge",
            "icon": "⚔️"
        },
        "legendary_item": {
            "name": "Legenden-Fund",
            "beschreibung": "Finde ein legendäres Item",
            "icon": "⭐"
        },
        "full_inventory": {
            "name": "Hortner",
            "beschreibung": "Fülle dein Inventar komplett",
            "icon": "📦"
        },
    }
    
    def __init__(self):
        self.earned_achievements = set()
    
    def check_achievements(self, spieler):
        """Prüft auf neue Erfolge"""
        new_achievements = []
        
        if spieler.kaempfe_gewonnen >= 1 and "first_kill" not in self.earned_achievements:
            new_achievements.append("first_kill")
            self.earned_achievements.add("first_kill")
        
        if spieler.level >= 10 and "level_10" not in self.earned_achievements:
            new_achievements.append("level_10")
            self.earned_achievements.add("level_10")
        
        if spieler.gold >= 1000 and "1000_gold" not in self.earned_achievements:
            new_achievements.append("1000_gold")
            self.earned_achievements.add("1000_gold")
        
        total_kills = sum(spieler.gegner_besiegt.values())
        if total_kills >= 100 and "100_kills" not in self.earned_achievements:
            new_achievements.append("100_kills")
            self.earned_achievements.add("100_kills")
        
        if len(spieler.inventar.items) >= spieler.inventar.MAX_ITEMS and \
           "full_inventory" not in self.earned_achievements:
            new_achievements.append("full_inventory")
            self.earned_achievements.add("full_inventory")
        
        return new_achievements
    
    def display_achievement(self, achievement_key):
        """Zeigt Erfolg an"""
        achievement = self.ACHIEVEMENTS.get(achievement_key, {})
        
        print(f"\n{Colors.YELLOW}{'='*50}")
        print(f"🏆 ERFOLG FREIGESCHALTET!")
        print(f"{achievement['icon']} {achievement['name']}")
        print(f"   {achievement['beschreibung']}")
        print(f"{'='*50}{Colors.RESET}\n")


class Leaderboard:
    """Verwaltung von Bestenlisten"""
    
    LEADERBOARD_FILE = Path(SAVE_FOLDER) / "leaderboard.json"
    
    @staticmethod
    def add_entry(spieler):
        """Fügt Spieler zu Bestenliste hinzu"""
        entry = {
            "name": spieler.name,
            "level": spieler.level,
            "gold": spieler.gold,
            "kaempfe_gewonnen": spieler.kaempfe_gewonnen,
            "gesamt_schaden": spieler.gesamt_schaden,
            "date": datetime.now().isoformat()
        }
        
        leaderboard = Leaderboard.load_leaderboard()
        
        # Nach Level sortiert einfügen
        for i, existing in enumerate(leaderboard):
            if existing["level"] < spieler.level or \
               (existing["level"] == spieler.level and existing["gold"] < spieler.gold):
                leaderboard.insert(i, entry)
                break
        else:
            leaderboard.append(entry)
        
        # Top 100 behalten
        leaderboard = leaderboard[:100]
        
        try:
            Leaderboard.LEADERBOARD_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(Leaderboard.LEADERBOARD_FILE, 'w', encoding='utf-8') as f:
                json.dump(leaderboard, f, indent=4, ensure_ascii=False)
        except:
            pass
    
    @staticmethod
    def load_leaderboard():
        """Lädt Bestenliste"""
        if not Leaderboard.LEADERBOARD_FILE.exists():
            return []
        
        try:
            with open(Leaderboard.LEADERBOARD_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    
    @staticmethod
    def display_leaderboard():
        """Zeigt Bestenliste an"""
        leaderboard = Leaderboard.load_leaderboard()
        
        if not leaderboard:
            print("❌ Bestenliste ist leer")
            return
        
        print(f"\n{Colors.CYAN}{'='*70}")
        print(f"{'🏆 TOP 10 SPIELER':^70}")
        print(f"{'='*70}{Colors.RESET}")
        
        print(f"{'Platz':<6} {'Name':<20} {'Level':<8} {'Gold':<12} {'Siege':<6}")
        print("-" * 70)
        
        for i, entry in enumerate(leaderboard[:10], 1):
            print(f"{i:<6} {entry['name']:<20} {entry['level']:<8} "
                  f"{entry['gold']:<12} {entry['kaempfe_gewonnen']:<6}")
        
        print(f"{Colors.CYAN}{'='*70}{Colors.RESET}\n")


class GameStatistics:
    """Verwaltet Spielstatistiken"""
    
    @staticmethod
    def generate_report(spieler):
        """Generiert Spieler-Report"""
        total_kills = sum(spieler.gegner_besiegt.values())
        win_rate = (spieler.kaempfe_gewonnen / max(1, spieler.kaempfe_gewonnen + spieler.kaempfe_verloren)) * 100
        
        print(f"\n{Colors.CYAN}{'='*60}")
        print(f"📊 STATISTIKEN - {spieler.name}")
        print(f"{'='*60}{Colors.RESET}\n")
        
        print(f"{Colors.GREEN}CHARAKTER:{Colors.RESET}")
        print(f"  Level: {spieler.level}")
        print(f"  Erfahrung: {spieler.erfahrung}/{spieler.erfahrung_zum_levelup}")
        print(f"  Klasse: {spieler.character_class.value}")
        
        print(f"\n{Colors.YELLOW}KÄMPFE:{Colors.RESET}")
        print(f"  Gewonnen: {spieler.kaempfe_gewonnen}")
        print(f"  Verloren: {spieler.kaempfe_verloren}")
        print(f"  Win-Rate: {win_rate:.1f}%")
        print(f"  Gesamt Gegner besiegt: {total_kills}")
        
        print(f"\n{Colors.RED}SCHADEN:{Colors.RESET}")
        print(f"  Gesamt Schaden: {spieler.gesamt_schaden}")
        print(f"  Gesamt Heilung: {spieler.gesamt_heilung}")
        
        print(f"\n{Colors.MAGENTA}RESSOURCEN:{Colors.RESET}")
        print(f"  Gold: {spieler.gold}")
        print(f"  Inventar-Items: {len(spieler.inventar.items)}/{spieler.inventar.MAX_ITEMS}")
        
        if spieler.gegner_besiegt:
            print(f"\n{Colors.CYAN}TOP 3 GEGNER:{Colors.RESET}")
            top_gegner = sorted(spieler.gegner_besiegt.items(), key=lambda x: x[1], reverse=True)[:3]
            for name, count in top_gegner:
                print(f"  {name}: {count}x")
        
        print(f"\n{Colors.CYAN}{'='*60}{Colors.RESET}\n")
