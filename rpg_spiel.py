import random
from enum import Enum

class ItemType(Enum):
    WAFFE = "Waffe"
    RUESTUNG = "Rüstung"
    TRANK = "Trank"

class Item:
    def __init__(self, name, item_type, wert):
        self.name = name
        self.item_type = item_type
        self.wert = wert
    
    def __repr__(self):
        return f"{self.name} ({self.wert})"

class Gegner:
    def __init__(self, name, level, hp, schaden, erfahrung):
        self.name = name
        self.level = level
        self.hp = hp
        self.max_hp = hp
        self.schaden = schaden
        self.erfahrung = erfahrung
    
    def angreifen(self):
        return random.randint(self.schaden // 2, self.schaden)
    
    def nimmt_schaden(self, schaden):
        self.hp -= schaden
        return self.hp <= 0

class Spieler:
    def __init__(self, name):
        self.name = name
        self.level = 1
        self.erfahrung = 0
        self.erfahrung_zum_levelup = 100
        self.hp = 100
        self.max_hp = 100
        self.schaden = 15
        self.ruestung = 0
        self.gold = 0
        self.inventar = []
        self.quests = {}
    
    def angreifen(self):
        basis_schaden = random.randint(self.schaden // 2, self.schaden)
        return max(1, basis_schaden - random.randint(0, 2))
    
    def nimmt_schaden(self, schaden):
        reduzierter_schaden = max(1, schaden - self.ruestung // 2)
        self.hp -= reduzierter_schaden
        return self.hp <= 0
    
    def heilen(self, betrag):
        self.hp = min(self.max_hp, self.hp + betrag)
        print(f"💚 {self.name} heilt sich um {betrag} HP. HP: {self.hp}/{self.max_hp}")
    
    def gewinne_erfahrung(self, menge):
        self.erfahrung += menge
        print(f"⭐ +{menge} Erfahrung ({self.erfahrung}/{self.erfahrung_zum_levelup})")
        
        if self.erfahrung >= self.erfahrung_zum_levelup:
            self.levelup()
    
    def levelup(self):
        self.level += 1
        self.erfahrung = 0
        self.erfahrung_zum_levelup = int(self.erfahrung_zum_levelup * 1.5)
        self.max_hp += 20
        self.hp = self.max_hp
        self.schaden += 5
        print(f"\n🎉 LEVEL UP! Du bist jetzt Level {self.level}!")
        print(f"   Max HP: +20 (jetzt {self.max_hp})")
        print(f"   Schaden: +5 (jetzt {self.schaden})\n")
    
    def item_hinzufuegen(self, item):
        self.inventar.append(item)
    
    def item_verwenden(self, index):
        if 0 <= index < len(self.inventar):
            item = self.inventar[index]
            if item.item_type == ItemType.TRANK:
                self.heilen(item.wert)
                self.inventar.pop(index)
            elif item.item_type == ItemType.WAFFE:
                self.schaden = item.wert
                print(f"⚔️  Du rüstest {item.name} aus! Schaden: {self.schaden}")
            elif item.item_type == ItemType.RUESTUNG:
                self.ruestung = item.wert
                print(f"🛡️  Du trägst {item.name}! Rüstung: {self.ruestung}")
    
    def zeige_stats(self):
        print(f"\n{'='*50}")
        print(f"  {self.name.upper()} - Level {self.level}")
        print(f"{'='*50}")
        print(f"  ❤️  HP: {self.hp}/{self.max_hp}")
        print(f"  ⚔️  Schaden: {self.schaden}")
        print(f"  🛡️  Rüstung: {self.ruestung}")
        print(f"  💰 Gold: {self.gold}")
        print(f"  ⭐ Erfahrung: {self.erfahrung}/{self.erfahrung_zum_levelup}")
        print(f"{'='*50}\n")
    
    def zeige_inventar(self):
        if not self.inventar:
            print("📦 Dein Inventar ist leer!")
            return
        print("\n📦 INVENTAR:")
        for i, item in enumerate(self.inventar, 1):
            print(f"  {i}. {item.name} - {item.item_type.value} (Wert: {item.wert})")
        print()

class Kampf:
    def __init__(self, spieler, gegner):
        self.spieler = spieler
        self.gegner = gegner
    
    def runde(self):
        print(f"\n⚔️  KAMPF: {self.spieler.name} vs {self.gegner.name}")
        print(f"   Deine HP: {self.spieler.hp}/{self.spieler.max_hp}")
        print(f"   {self.gegner.name} HP: {self.gegner.hp}/{self.gegner.max_hp}\n")
        
        runde = 0
        while self.spieler.hp > 0 and self.gegner.hp > 0:
            runde += 1
            print(f"--- Runde {runde} ---")
            
            # Spieler greift an
            schaden = self.spieler.angreifen()
            print(f"🗡️  Du greifst an und machst {schaden} Schaden!")
            
            if self.gegner.nimmt_schaden(schaden):
                print(f"💀 {self.gegner.name} wurde besiegt!")
                beute = self.gegner.erfahrung
                self.spieler.gewinne_erfahrung(beute)
                gold = random.randint(10, 30)
                self.spieler.gold += gold
                print(f"💰 Du erhältst {gold} Gold!")
                return True
            
            print(f"   {self.gegner.name} hat noch {self.gegner.hp}/{self.gegner.max_hp} HP\n")
            
            # Gegner greift an
            schaden = self.gegner.angreifen()
            print(f"💢 {self.gegner.name} greift dich an und macht {schaden} Schaden!")
            
            if self.spieler.nimmt_schaden(schaden):
                print(f"☠️  Du wurdest besiegt!")
                return False
            
            print(f"   Deine HP: {self.spieler.hp}/{self.spieler.max_hp}\n")
        
        return False

class Quest:
    def __init__(self, name, beschreibung, belohnung_exp, belohnung_gold):
        self.name = name
        self.beschreibung = beschreibung
        self.belohnung_exp = belohnung_exp
        self.belohnung_gold = belohnung_gold
        self.abgeschlossen = False
    
    def __repr__(self):
        status = "✅" if self.abgeschlossen else "⏳"
        return f"{status} {self.name}: {self.beschreibung}"

class Spiel:
    def __init__(self):
        self.spieler = None
        self.gegner_liste = []
        self.quests_verfuegbar = []
        self.haendler_items = []
        self.spiel_am_laufen = False
        self.init_gegner()
        self.init_quests()
        self.init_haendler()
    
    def init_gegner(self):
        self.gegner_liste = [
            Gegner("Goblin", 1, 30, 8, 25),
            Gegner("Orc", 2, 50, 12, 50),
            Gegner("Troll", 3, 80, 15, 100),
            Gegner("Drache", 5, 150, 25, 300),
        ]
    
    def init_quests(self):
        self.quests_verfuegbar = [
            Quest("Goblin-Jäger", "Besiege 3 Goblins", 75, 50),
            Quest("Orc-Vernichter", "Besiege 2 Orcs", 150, 100),
            Quest("Troll-Töter", "Besiege einen Troll", 200, 150),
        ]
    
    def init_haendler(self):
        self.haendler_items = [
            Item("Langschwert", ItemType.WAFFE, 25),
            Item("Eisen-Rüstung", ItemType.RUESTUNG, 15),
            Item("Mana-Trank", ItemType.TRANK, 50),
        ]
    
    def willkommen(self):
        print("\n" + "="*60)
        print("  🐉 WILLKOMMEN ZUM FANTASY RPG 🐉")
        print("="*60)
        name = input("\nWie heißt dein Charakter? > ").strip()
        self.spieler = Spieler(name if name else "Held")
        print(f"\nWillkommen {self.spieler.name}! Dein Abenteuer beginnt...\n")
    
    def hauptmenu(self):
        while self.spiel_am_laufen:
            self.spieler.zeige_stats()
            print("Was möchtest du tun?")
            print("  1. 🗡️  Kämpfen")
            print("  2. 📋 Quests")
            print("  3. 🏪 Händler")
            print("  4. 📦 Inventar")
            print("  5. 📊 Stats")
            print("  6. 🚪 Beenden")
            
            choice = input("\nWähle (1-6): > ").strip()
            
            if choice == "1":
                self.kaempfen()
            elif choice == "2":
                self.quests_anzeigen()
            elif choice == "3":
                self.haendler_besuchen()
            elif choice == "4":
                self.spieler.zeige_inventar()
            elif choice == "5":
                self.spieler.zeige_stats()
            elif choice == "6":
                print(f"\n👋 Auf Wiedersehen {self.spieler.name}!")
                self.spiel_am_laufen = False
            else:
                print("❌ Ungültige Eingabe!")
    
    def kaempfen(self):
        print("\n🗡️  KAMPF - Wähle einen Gegner:")
        for i, gegner in enumerate(self.gegner_liste, 1):
            print(f"  {i}. {gegner.name} (Level {gegner.level}, HP {gegner.max_hp})")
        print("  0. Zurück")
        
        choice = input("\nWähle (0-4): > ").strip()
        try:
            idx = int(choice) - 1
            if idx == -1:
                return
            if 0 <= idx < len(self.gegner_liste):
                gegner = self.gegner_liste[idx]
                gegner.hp = gegner.max_hp
                kampf = Kampf(self.spieler, gegner)
                if not kampf.runde():
                    self.spiel_am_laufen = False
            else:
                print("❌ Ungültige Wahl!")
        except ValueError:
            print("❌ Ungültige Eingabe!")
    
    def quests_anzeigen(self):
        if not self.quests_verfuegbar:
            print("❌ Keine Quests verfügbar!")
            return
        
        print("\n📋 VERFÜGBARE QUESTS:")
        for i, quest in enumerate(self.quests_verfuegbar, 1):
            print(f"  {i}. {quest}")
        
        choice = input("\nWähle eine Quest (0 zum zurück): > ").strip()
        try:
            idx = int(choice) - 1
            if idx == -1:
                return
            if 0 <= idx < len(self.quests_verfuegbar):
                quest = self.quests_verfuegbar[idx]
                if not quest.abgeschlossen:
                    self.quest_starten(quest)
        except ValueError:
            print("❌ Ungültige Eingabe!")
    
    def quest_starten(self, quest):
        print(f"\n📜 Quest: {quest.name}")
        print(f"   Beschreibung: {quest.beschreibung}")
        print(f"   Belohnung: {quest.belohnung_exp} EXP, {quest.belohnung_gold} Gold")
        
        eingabe = input("\nQuestbelohnung akzeptieren? (j/n) > ").strip().lower()
        if eingabe == 'j':
            self.spieler.gewinne_erfahrung(quest.belohnung_exp)
            self.spieler.gold += quest.belohnung_gold
            quest.abgeschlossen = True
            print(f"✅ Quest abgeschlossen!")
    
    def haendler_besuchen(self):
        print("\n🏪 HÄNDLER")
        print("Verfügbare Items:")
        for i, item in enumerate(self.haendler_items, 1):
            print(f"  {i}. {item.name} - {item.item_type.value} (Preis: {item.wert} Gold)")
        print("  0. Zurück")
        
        choice = input("\nWähle ein Item (0 zum zurück): > ").strip()
        try:
            idx = int(choice) - 1
            if idx == -1:
                return
            if 0 <= idx < len(self.haendler_items):
                item = self.haendler_items[idx]
                if self.spieler.gold >= item.wert:
                    self.spieler.gold -= item.wert
                    self.spieler.item_hinzufuegen(item)
                    print(f"✅ Du hast {item.name} gekauft!")
                else:
                    print(f"❌ Du hast nicht genug Gold! (Du brauchst {item.wert}, hast aber {self.spieler.gold})")
        except ValueError:
            print("❌ Ungültige Eingabe!")
    
    def starten(self):
        self.willkommen()
        self.spiel_am_laufen = True
        self.hauptmenu()

if __name__ == "__main__":
    spiel = Spiel()
    spiel.starten()
