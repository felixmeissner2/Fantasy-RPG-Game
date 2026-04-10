import json
from datetime import datetime
from game_constants import (
    CharacterClass, StatusEffect, Colors, ElementType,
    INITIAL_PLAYER_HP, INITIAL_PLAYER_MANA, INITIAL_PLAYER_SCHADEN,
    BASE_EXPERIENCE_TO_LEVELUP, EXPERIENCE_MULTIPLIER_PER_LEVEL,
    LEVELUP_HP_BONUS, LEVELUP_SCHADEN_BONUS, LEVELUP_MANA_BONUS,
    PLAYER_STAT_SCALING, STATUS_EFFECT_DURATION, STATUS_EFFECT_DAMAGE,
    CLASS_SYMBOLS, ELEMENT_SYMBOLS
)
from items import Inventar, ItemFactory

class StatusEffectInstance:
    """Instanz eines Status-Effektes auf einem Charakter"""
    
    def __init__(self, effect_type, dauer=1, stärke=1.0):
        self.effect_type = effect_type
        self.dauer = dauer
        self.max_dauer = dauer
        self.stärke = stärke
    
    def tick(self):
        """Reduziert Dauer um 1"""
        self.dauer -= 1
        return self.dauer > 0
    
    def __repr__(self):
        return f"{self.effect_type.value} ({self.dauer}/{self.max_dauer})"
    
    def to_dict(self):
        return {
            "effect": self.effect_type.name,
            "dauer": self.dauer,
            "max_dauer": self.max_dauer,
            "stärke": self.stärke
        }


class Skill:
    """Fähigkeit mit Mana-Kosten und Cooldown"""
    
    def __init__(self, name, mana_kosten, schaden_multiplier, cooldown, 
                 beschreibung="", element=ElementType.PHYSISCH):
        self.name = name
        self.mana_kosten = mana_kosten
        self.schaden_multiplier = schaden_multiplier
        self.cooldown = cooldown
        self.cooldown_remaining = 0
        self.beschreibung = beschreibung
        self.element = element
        self.benutzt_counter = 0
    
    def is_ready(self):
        """Prüft, ob Skill bereit ist"""
        return self.cooldown_remaining <= 0
    
    def use(self):
        """Markiert Skill als benutzt"""
        self.cooldown_remaining = self.cooldown
        self.benutzt_counter += 1
    
    def tick_cooldown(self):
        """Reduziert Cooldown-Zeit"""
        if self.cooldown_remaining > 0:
            self.cooldown_remaining -= 1
    
    def __repr__(self):
        ready_str = "✓" if self.is_ready() else f"⏳({self.cooldown_remaining})"
        return f"{self.name} ({self.mana_kosten}💙) {ready_str}"
    
    def to_dict(self):
        return {
            "name": self.name,
            "mana_kosten": self.mana_kosten,
            "schaden_multiplier": self.schaden_multiplier,
            "cooldown": self.cooldown,
            "beschreibung": self.beschreibung,
            "element": self.element.name
        }


class Spieler:
    """Hauptspielklasse mit allen Attributen und Mechaniken"""
    
    def __init__(self, name, character_class=CharacterClass.KRIEGER):
        self.name = name
        self.character_class = character_class
        self.level = 1
        self.erfahrung = 0
        self.erfahrung_zum_levelup = BASE_EXPERIENCE_TO_LEVELUP
        
        # Basis-Attribute
        self.max_hp = INITIAL_PLAYER_HP
        self.hp = self.max_hp
        self.max_mana = INITIAL_PLAYER_MANA
        self.mana = self.max_mana
        self.schaden = INITIAL_PLAYER_SCHADEN
        self.ruestung = 0
        self.resistenzen = {}
        
        # Ressourcen
        self.gold = 0
        self.unentdeckte_punkte = 0
        
        # Inventar & Ausrüstung
        self.inventar = Inventar()
        
        # Fähigkeiten & Skills
        self.skills = self._init_skills()
        
        # Zustand
        self.status_effects = []
        self.in_kampf = False
        self.tot = False
        
        # Statistiken
        self.gesamt_schaden = 0
        self.gesamt_heilung = 0
        self.kaempfe_gewonnen = 0
        self.kaempfe_verloren = 0
        self.gegner_besiegt = {}
        self.zeit_gespielt = 0
        self.erstellungszeit = datetime.now()
        
        # Klassenboni
        self._apply_class_bonuses()
    
    def _init_skills(self):
        """Initialisiert Spieler-Skills basierend auf Klasse"""
        base_skills = [
            Skill("Starker Schlag", 0, 1.5, 1, "Mache 150% Schaden"),
            Skill("Riposte", 0, 1.2, 2, "Schneller Gegenschlag"),
        ]
        
        if self.character_class == CharacterClass.KRIEGER:
            base_skills.extend([
                Skill("Schockwelle", 0, 2.0, 3, "Großer AoE-Schaden"),
                Skill("Stahlhaut", 15, 0, 4, "Erhöhe Rüstung um 50%"),
            ])
        elif self.character_class == CharacterClass.MAGIER:
            base_skills.extend([
                Skill("Feuerball", 20, 2.5, 2, "Mage Feuer-Schaden"),
                Skill("Frostbrand", 20, 2.0, 2, "Einfrieren und Schaden"),
                Skill("Mana-Schild", 15, 0, 3, "Blockiere Schaden mit Mana"),
            ])
        elif self.character_class == CharacterClass.BOGENSCHUETZE:
            base_skills.extend([
                Skill("Mehrfachschuss", 10, 2.5, 2, "Schieße 3 Pfeile"),
                Skill("Giftpfeil", 15, 1.5, 2, "Vergiftet den Gegner"),
            ])
        elif self.character_class == CharacterClass.PALADINN:
            base_skills.extend([
                Skill("Heilige Strafe", 10, 2.0, 2, "Schaden + Heilung"),
                Skill("Defensiva", 5, 0, 3, "Große Rüstungserhöhung"),
            ])
        elif self.character_class == CharacterClass.ASSASSINE:
            base_skills.extend([
                Skill("Kritischer Schlag", 5, 3.0, 3, "Hoher Kritschaden"),
                Skill("Schatten-Ausweich", 10, 0, 2, "Weiche allen Schaden aus"),
            ])
        elif self.character_class == CharacterClass.DRUIDE:
            base_skills.extend([
                Skill("Naturheilung", 15, 0, 2, "Heile 50% Max-HP"),
                Skill("Dornenranken", 15, 1.8, 2, "Naturmagie Schaden"),
            ])
        
        return base_skills
    
    def _apply_class_bonuses(self):
        """Wendet Klassenboni an"""
        bonuses = {
            CharacterClass.KRIEGER: {"max_hp": 20, "schaden": 3},
            CharacterClass.MAGIER: {"max_mana": 20, "schaden": 1},
            CharacterClass.BOGENSCHUETZE: {"schaden": 2, "ruestung": 2},
            CharacterClass.PALADINN: {"max_hp": 15, "ruestung": 3},
            CharacterClass.ASSASSINE: {"schaden": 4, "ruestung": -2},
            CharacterClass.DRUIDE: {"max_hp": 10, "max_mana": 15},
        }
        
        if self.character_class in bonuses:
            bonus = bonuses[self.character_class]
            self.max_hp += bonus.get("max_hp", 0)
            self.max_mana += bonus.get("max_mana", 0)
            self.schaden += bonus.get("schaden", 0)
            self.ruestung += bonus.get("ruestung", 0)
            self.hp = self.max_hp
            self.mana = self.max_mana
    
    def add_status_effect(self, effect):
        """Fügt Status-Effekt hinzu"""
        self.status_effects.append(effect)
        print(f"   ⚠️ {effect.effect_type.value} angewendet!")
    
    def apply_status_effects(self):
        """Wendet Status-Effekte an und aktualisiert sie"""
        for effect in self.status_effects[:]:
            if effect.effect_type in STATUS_EFFECT_DAMAGE:
                damage = STATUS_EFFECT_DAMAGE[effect.effect_type]
                if damage < 0:
                    self.hp = min(self.max_hp, self.hp - damage)
                else:
                    self.hp -= damage
            
            if not effect.tick():
                self.status_effects.remove(effect)
    
    def gewinne_erfahrung(self, menge):
        """Erhöht Erfahrung und prüft auf Level-Up"""
        self.erfahrung += menge
        print(f"   ⭐ +{menge} Erfahrung")
        
        while self.erfahrung >= self.erfahrung_zum_levelup:
            self.levelup()
    
    def levelup(self):
        """Level Up mit Attributssteigerung"""
        self.level += 1
        self.erfahrung -= self.erfahrung_zum_levelup
        self.erfahrung_zum_levelup = int(
            self.erfahrung_zum_levelup * EXPERIENCE_MULTIPLIER_PER_LEVEL
        )
        
        # Attribute erhöhen
        self.max_hp += LEVELUP_HP_BONUS
        self.max_mana += LEVELUP_MANA_BONUS
        self.schaden += LEVELUP_SCHADEN_BONUS
        self.hp = self.max_hp
        self.mana = self.max_mana
        self.unentdeckte_punkte += 3
        
        print(f"\n{Colors.YELLOW}{'='*50}")
        print(f"🎉 LEVEL UP! Du bist jetzt Level {self.level}!")
        print(f"   ❤️  Max HP: +{LEVELUP_HP_BONUS} (jetzt {self.max_hp})")
        print(f"   💙 Max Mana: +{LEVELUP_MANA_BONUS} (jetzt {self.max_mana})")
        print(f"   ⚔️  Schaden: +{LEVELUP_SCHADEN_BONUS} (jetzt {self.schaden})")
        print(f"   ✨ +3 Unentdeckte Punkte")
        print(f"{'='*50}{Colors.RESET}\n")
    
    def add_gold(self, betrag):
        """Erhöht Gold"""
        self.gold += betrag
    
    def spend_gold(self, betrag):
        """Gibt Gold aus, falls genug vorhanden"""
        if self.gold >= betrag:
            self.gold -= betrag
            return True
        return False
    
    def heilen(self, betrag):
        """Heilt den Spieler"""
        betrag = int(betrag)
        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + betrag)
        actual_healing = self.hp - old_hp
        self.gesamt_heilung += actual_healing
        return actual_healing
    
    def regenerate_mana(self, betrag):
        """Regeneriert Mana"""
        betrag = int(betrag)
        self.mana = min(self.max_mana, self.mana + betrag)
    
    def angreifen(self):
        """Führt einen normalen Angriff durch"""
        import random
        base_damage = random.randint(
            int(self.schaden * 0.5), 
            int(self.schaden * 1.5)
        )
        
        # Kritischer Schlag 15% Chance
        if random.random() < 0.15:
            base_damage = int(base_damage * 1.5)
            print("   💥 KRITISCHER SCHLAG!")
        
        self.gesamt_schaden += base_damage
        return max(1, base_damage)
    
    def nimmt_schaden(self, schaden, element=ElementType.PHYSISCH):
        """Erleidet Schaden mit Rüstungs-Reduktion"""
        # Rüstungs-Reduktion
        ruestungs_reduktion = (self.ruestung / 100) * 0.5
        reduzierter_schaden = int(schaden * (1 - ruestungs_reduktion))
        reduzierter_schaden = max(1, reduzierter_schaden)
        
        # Element-Resistenzen
        if element in self.resistenzen:
            resistance = self.resistenzen[element] / 100
            reduzierter_schaden = int(reduzierter_schaden * (1 - resistance))
        
        self.hp -= reduzierter_schaden
        
        if self.hp <= 0:
            self.tot = True
            self.hp = 0
        
        return reduzierter_schaden
    
    def use_skill(self, skill_index, gegner=None):
        """Verwendet einen Skill"""
        if skill_index < 0 or skill_index >= len(self.skills):
            return False, "❌ Ungültiger Skill"
        
        skill = self.skills[skill_index]
        
        if not skill.is_ready():
            return False, f"❌ Skill ist noch auf Cooldown ({skill.cooldown_remaining})"
        
        if self.mana < skill.mana_kosten:
            return False, f"❌ Nicht genug Mana ({self.mana}/{skill.mana_kosten})"
        
        self.mana -= skill.mana_kosten
        skill.use()
        
        schaden = int(self.schaden * skill.schaden_multiplier)
        self.gesamt_schaden += schaden
        
        return True, f"✅ {skill.name} verwendet! Schaden: {schaden}"
    
    def get_equipped_stats(self):
        """Berechnet Gesamtstats mit Ausrüstung"""
        stats = {
            "schaden": self.schaden,
            "ruestung": self.ruestung,
            "resistenzen": self.resistenzen.copy()
        }
        
        equipment = self.inventar.get_equipped_items()
        
        if equipment.get("waffe"):
            waffe = equipment["waffe"]
            if hasattr(waffe, 'schaden_bonus'):
                stats["schaden"] += waffe.schaden_bonus
        
        if equipment.get("ruestung"):
            ruestung = equipment["ruestung"]
            if hasattr(ruestung, 'schutz_bonus'):
                stats["ruestung"] += ruestung.schutz_bonus
        
        return stats
    
    def zeige_stats(self):
        """Zeigt Spieler-Statistiken an"""
        equipped_stats = self.get_equipped_stats()
        
        print(f"\n{Colors.CYAN}{'='*60}")
        print(f"  {CLASS_SYMBOLS.get(self.character_class, '')} {self.name.upper()} - "
              f"Level {self.level} {self.character_class.value}")
        print(f"{'='*60}{Colors.RESET}")
        
        # HP & Mana
        hp_bar = self._create_bar(self.hp, self.max_hp, 20)
        mana_bar = self._create_bar(self.mana, self.max_mana, 20)
        
        print(f"\n  {Colors.RED}❤️  HP:    {hp_bar} {self.hp}/{self.max_hp}{Colors.RESET}")
        print(f"  {Colors.BLUE}💙 Mana:  {mana_bar} {self.mana}/{self.max_mana}{Colors.RESET}")
        
        # Kampfwerte
        print(f"\n  {Colors.YELLOW}KAMPFWERTE:{Colors.RESET}")
        print(f"    ⚔️  Schaden: {equipped_stats['schaden']}")
        print(f"    🛡️  Rüstung: {equipped_stats['ruestung']}")
        
        # Ressourcen
        print(f"\n  {Colors.GREEN}RESSOURCEN:{Colors.RESET}")
        print(f"    💰 Gold: {self.gold}")
        print(f"    ⭐ Erfahrung: {self.erfahrung}/{self.erfahrung_zum_levelup}")
        print(f"    ✨ Unentdeckte Punkte: {self.unentdeckte_punkte}")
        
        # Status-Effekte
        if self.status_effects:
            print(f"\n  {Colors.MAGENTA}STATUS EFFEKTE:{Colors.RESET}")
            for effect in self.status_effects:
                print(f"    {effect}")
        
        print(f"\n{Colors.CYAN}{'='*60}{Colors.RESET}\n")
    
    def zeige_skills(self):
        """Zeigt verfügbare Skills an"""
        print(f"\n{Colors.CYAN}SKILLS:{Colors.RESET}")
        for i, skill in enumerate(self.skills, 1):
            ready = "✓" if skill.is_ready() else f"⏳"
            print(f"   {i}. {skill.name} - Mana: {skill.mana_kosten}, {ready}")
    
    @staticmethod
    def _create_bar(current, maximum, length=20):
        """Erstellt einen visuellen Balken"""
        filled = int((current / maximum) * length)
        bar = "█" * filled + "░" * (length - filled)
        return f"[{bar}]"
    
    def to_dict(self):
        """Konvertiert Spieler zu Dictionary"""
        return {
            "name": self.name,
            "character_class": self.character_class.name,
            "level": self.level,
            "erfahrung": self.erfahrung,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "mana": self.mana,
            "max_mana": self.max_mana,
            "schaden": self.schaden,
            "ruestung": self.ruestung,
            "gold": self.gold,
            "gesamt_schaden": self.gesamt_schaden,
            "gesamt_heilung": self.gesamt_heilung,
            "kaempfe_gewonnen": self.kaempfe_gewonnen,
            "kaempfe_verloren": self.kaempfe_verloren,
            "erstellungszeit": self.erstellungszeit.isoformat()
        }
