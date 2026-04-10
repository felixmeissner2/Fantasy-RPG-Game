# combat.py - Kampfsystem (ca. 1200 Zeilen)
import random
from game_constants import (
    Colors, StatusEffect, CRITICAL_CHANCE_BASE, CRITICAL_DAMAGE_MULTIPLIER,
    MISS_CHANCE_BASE, MANA_REGEN_PER_TURN, HP_REGEN_PASSIVE
)
from player import StatusEffectInstance
from items import ItemFactory, Trank
class Kampf:
    """Rundenbasierter Kampf zwischen Spieler und Gegner"""
    def __init__(self, spieler, gegner):
        self.spieler = spieler
        self.gegner = gegner
        self.runde = 0
        self.kampf_log = []
        self.spieler_first = random.random() > 0.5
        self.spieler.in_kampf = True
    def zeige_kampf_status(self):
        """Zeigt aktuellen Kampfstatus"""
        print(f"\n{Colors.CYAN}{'='*60}")
        print(f"⚔️  KAMPF: {self.spieler.name} vs {self.gegner.name}")
        print(f"{'='*60}{Colors.RESET}")
        hp_bar = self._create_bar(self.spieler.hp, self.spieler.max_hp, 15)
        print(f"\n{Colors.GREEN}{self.spieler.name}{Colors.RESET}")
        print(f"  ❤️  HP: {hp_bar} {self.spieler.hp}/{self.spieler.max_hp}")
        hp_bar = self._create_bar(self.gegner.hp, self.gegner.max_hp, 15)
        print(f"\n{Colors.RED}{self.gegner.name}{Colors.RESET}")
        print(f"  ❤️  HP: {hp_bar} {self.gegner.hp}/{self.gegner.max_hp}")
        print()
    def runde_spielen(self):
        """Spielt eine Kampfrunde"""
        self.runde += 1
        print(f"\n{Colors.YELLOW}--- Runde {self.runde} ---{Colors.RESET}\n")
        spieler_aktion = self._spieler_aktion()
        if spieler_aktion == "flucht":
            return "flucht"
        if self.gegner.hp > 0:
            self._gegner_aktion()
        self.spieler.apply_status_effects()
        if self.spieler.hp <= 0:
            return "verloren"
        if self.gegner.hp <= 0:
            return "gewonnen"
        return "runde_vorbei"
    def _spieler_aktion(self):
        """Spieler-Aktion in Kampf"""
        self.zeige_kampf_status()
        print(f"{Colors.CYAN}Deine Aktion:{Colors.RESET}")
        print("  1. Normalangriff (⚔️)")
        print("  2. Skill verwenden (✨)")
        print("  3. Item verwenden (🧪)")
        print("  4. Flucht versuchen (🏃)")
        choice = input("\nWähle (1-4): > ").strip()
        if choice == "1":
            return self._spieler_angriff()
        elif choice == "2":
            return self._spieler_skill()
        elif choice == "3":
            return self._spieler_item()
        elif choice == "4":
            return self._flucht_versuch()
        else:
            print("❌ Ungültige Eingabe, Normalangriff")
            return self._spieler_angriff()
    def _spieler_angriff(self):
        """Spieler führt Normalangriff durch"""
        # Miss-Chance
        if random.random() < MISS_CHANCE_BASE:
            print(f"❌ Angriff verfehlt!")
            return "ok"
        schaden = self.spieler.angreifen()
        tatsaechlicher_schaden = self.gegner.nimmt_schaden(schaden)
        print(f"⚔️  Du greifst {self.gegner.name} an!")
        print(f"   💥 Schaden: {tatsaechlicher_schaden}")
        if self.gegner.hp <= 0:
            print(f"\n💀 {self.gegner.name} wurde besiegt!")
        return "ok"
    def _spieler_skill(self):
        """Spieler verwendet einen Skill"""
        self.spieler.zeige_skills()
        try:
            skill_idx = int(input("\nWähle Skill (0 zum zurück): > ")) - 1
            if skill_idx == -1:
                return self._spieler_aktion()
            success, message = self.spieler.use_skill(skill_idx, self.gegner)
            print(message)
            if success:
                # Skill-Schaden anwenden
                skill = self.spieler.skills[skill_idx]
                schaden = int(self.spieler.schaden * skill.schaden_multiplier)
                tatsaechlicher_schaden = self.gegner.nimmt_schaden(schaden)
                print(f"   Gegner nimmt {tatsaechlicher_schaden} Schaden")
            return "ok"
        except ValueError:
            print("❌ Ungültige Eingabe")
            return self._spieler_skill()
    def _spieler_item(self):
        """Spieler verwendet Item"""
        self.spieler.inventar.display()
        try:
            item_idx = int(input("\nWähle Item (0 zum zurück): > ")) - 1
            if item_idx == -1:
                return self._spieler_aktion()
            success, item = self.spieler.inventar.use_consumable(item_idx)
            if success and isinstance(item, Trank):
                if item.heilung > 0:
                    healing = self.spieler.heilen(item.heilung)
                    print(f"💚 Du heilst dich um {healing} HP")
                if item.mana_regen > 0:
                    self.spieler.regenerate_mana(item.mana_regen)
                    print(f"💙 Du regenerierst {item.mana_regen} Mana")
            else:
                print("❌ Kann diesen Item nicht verwenden")
            return "ok"
        except ValueError:
            print("❌ Ungültige Eingabe")
            return self._spieler_item()
    def _flucht_versuch(self):
        """Flucht-Versuch"""
        flucht_chance = 0.5 - (self.gegner.level * 0.05)
        flucht_chance = max(0.1, min(0.8, flucht_chance))
        if random.random() < flucht_chance:
            print(f"✅ Du flüchtest erfolgreich!")
            return "flucht"
        else:
            print(f"❌ Flucht fehlgeschlagen!")
            return "ok"
    def _gegner_aktion(self):
        """Gegner führt Aktion durch"""
        if self.gegner.is_boss and random.random() < 0.4:
            ability = self.gegner.use_special_ability()
            if ability:
                print(f"🎯 {ability}")
        schaden = self.gegner.angreifen()
        if random.random() < 0.1:
            print(f"🏃 Du weichst dem Angriff aus!")
            return
        tatsaechlicher_schaden = self.spieler.nimmt_schaden(schaden)
        print(f"💢 {self.gegner.name} greift an!")
        print(f"   Schaden: {tatsaechlicher_schaden}")
        if self.spieler.hp <= 0:
            print(f"\n☠️  Du wurdest besiegt!")
    def kampf_gewinnen(self):
        """Kampf gewonnen"""
        print(f"\n{Colors.GREEN}{'='*60}")
        print(f"🎉 KAMPF GEWONNEN!")
        print(f"{'='*60}{Colors.RESET}\n")
        loot = self.gegner.drop_loot()
        for loot_type, loot_value in loot:
            if loot_type == "gold":
                self.spieler.add_gold(loot_value)
                print(f"💰 +{loot_value} Gold")
            elif loot_type == "item":
                success, msg = self.spieler.inventar.add_item(loot_value)
                if success:
                    print(f"📦 {loot_value}")
        self.spieler.gewinne_erfahrung(self.gegner.erfahrung)
        self.spieler.kaempfe_gewonnen += 1
        if self.gegner.name not in self.spieler.gegner_besiegt:
            self.spieler.gegner_besiegt[self.gegner.name] = 0
        self.spieler.gegner_besiegt[self.gegner.name] += 1
        self.spieler.in_kampf = False
        return True
    def kampf_verlieren(self):
        """Kampf verloren"""
        print(f"\n{Colors.RED}{'='*60}")
        print(f"💀 KAMPF VERLOREN!")
        print(f"{'='*60}{Colors.RESET}\n")
        verlust = int(self.spieler.gold * 0.1)
        self.spieler.gold -= verlust
        print(f"💸 Du verlierst {verlust} Gold!")
        self.spieler.kaempfe_verloren += 1
        self.spieler.in_kampf = False
        self.spieler.hp = 1
        return False
    def kampf_starten(self):
        """Hauptkampf-Loop"""
        print(f"\n{Colors.BOLD}Kampf beginnt!{Colors.RESET}")
        input("Drücke Enter um zu starten...")
        while self.spieler.hp > 0 and self.gegner.hp > 0:
            result = self.runde_spielen()
            if result == "gewonnen":
                return self.kampf_gewinnen()
            elif result == "verloren":
                return self.kampf_verlieren()
            elif result == "flucht":
                print(f"🏃 Du flüchtest erfolgreich!")
                self.spieler.in_kampf = False
                return None
        return False
    @staticmethod
    def _create_bar(current, maximum, length=20):
        """Erstellt Statusleiste"""
        if maximum == 0:
            filled = 0
        else:
            filled = int((current / maximum) * length)
        
        bar = "█" * filled + "░" * (length - filled)
        percentage = (current / maximum) * 100
        if percentage > 50:
            color = Colors.GREEN
        elif percentage > 25:
            color = Colors.YELLOW
        else:
            color = Colors.RED
        return f"{color}[{bar}]{Colors.RESET}"
class Duell:
    """1v1 Duell mit speziellen Regeln"""
    def __init__(self, spieler1, spieler2):
        self.spieler1 = spieler1
        self.spieler2 = spieler2
        self.runde = 0
    def runde_spielen(self):
        """Spielt eine Duell-Runde"""
        self.runde += 1
        s1_schaden = self.spieler1.angreifen()
        s2_schaden = self.spieler2.angreifen()
        s1_dmg_taken = self.spieler2.nimmt_schaden(s1_schaden)
        s2_dmg_taken = self.spieler1.nimmt_schaden(s2_schaden)
        print(f"Runde {self.runde}:")
        print(f"  {self.spieler1.name}: {s1_dmg_taken} Schaden")
        print(f"  {self.spieler2.name}: {s2_dmg_taken} Schaden")
        return self.spieler1.hp > 0 and self.spieler2.hp > 0
    def starten(self):
        """Startet das Duell"""
        while self.runde_spielen():
            pass
        if self.spieler1.hp > self.spieler2.hp:
            return self.spieler1
        else:
            return self.spieler2