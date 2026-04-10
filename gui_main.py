import sys
import json
from pathlib import Path
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QComboBox, QProgressBar, QTableWidget,
    QTableWidgetItem, QListWidget, QListWidgetItem, QDialog, QSpinBox,
    QTextEdit, QTabWidget, QGridLayout, QMessageBox, QFileDialog,
    QScrollArea, QFrame, QMenuBar, QMenu, QAction, QSlider,
    QDialogButtonBox, QGroupBox, QRadioButton, QButtonGroup
)
from PyQt5.QtCore import Qt, QTimer, QSize, pyqtSignal, QObject
from PyQt5.QtGui import QPixmap, QIcon, QColor, QFont, QPalette, QImage, QPainter
from PyQt5.QtChart import QChart, QChartView, QPieSeries, QPieSlice
from PyQt5.QtCore import QRect
from player import Spieler, CharacterClass
from enemy import GegnerDatabase, BossGegner
from combat import Kampf
from items import ItemFactory, Trank, Waffe, Ruestung, Schmuck
from save_system import SaveManager, AchievementManager, Leaderboard, GameStatistics
from quests import QuestManager, KampfQuest
from locations import LocationManager
from npc import NPCManager
from game_constants import Colors, ItemRarityEnum, ElementType, RARITY_SYMBOLS
class SignalEmitter(QObject):
    """Signal-Emitter für Thread-sichere Updates"""
    update_signal = pyqtSignal(str)
class CharacterCreationDialog(QDialog):
    """Dialog für Charaktererstellung"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🐉 Charakter erstellen")
        self.setModal(True)
        self.setGeometry(100, 100, 600, 400)
        self.init_ui()
        self.character = None
    def init_ui(self):
        """Initialisiert UI"""
        layout = QVBoxLayout()
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("Charaktername:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Gib deinen Namen ein...")
        name_layout.addWidget(self.name_input)
        layout.addLayout(name_layout)
        class_layout = QHBoxLayout()
        class_layout.addWidget(QLabel("Charakterklasse:"))
        self.class_combo = QComboBox()
        self.class_combo.addItems([
            "⚔️  Krieger",
            "🔮 Magier",
            "🏹 Bogenschütze",
            "⛑️  Paladin",
            "🗡️  Assassine",
            "🌿 Druide"
        ])
        class_layout.addWidget(self.class_combo)
        layout.addLayout(class_layout)
        self.description_text = QTextEdit()
        self.description_text.setReadOnly(True)
        self.description_text.setMaximumHeight(150)
        self.update_class_description()
        self.class_combo.currentIndexChanged.connect(self.update_class_description)
        layout.addWidget(self.description_text)
        button_layout = QHBoxLayout()
        create_btn = QPushButton("✅ Erstellen")
        create_btn.clicked.connect(self.create_character)
        cancel_btn = QPushButton("❌ Abbrechen")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(create_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        self.setLayout(layout)
    def update_class_description(self):
        """Aktualisiert Klassenbeschreibung"""
        descriptions = {
            0: "Krieger - Starke physische Angreifer mit viel HP\nBonus: +20 HP, +3 Schaden",
            1: "Magier - Magische Angreifer mit großem Mana-Pool\nBonus: +20 Mana, +1 Schaden",
            2: "Bogenschütze - Schnelle Angreifer mit guter Balance\nBonus: +2 Schaden, +2 Rüstung",
            3: "Paladin - Tank mit Heilfähigkeiten\nBonus: +15 HP, +3 Rüstung",
            4: "Assassine - Kritische Angreifer mit hohem Schaden\nBonus: +4 Schaden, -2 Rüstung",
            5: "Druide - Balance aus Heilung und Magie\nBonus: +10 HP, +15 Mana"
        }
        self.description_text.setText(descriptions.get(self.class_combo.currentIndex(), ""))
    def create_character(self):
        """Erstellt Charakter"""
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Fehler", "Bitte gib einen Charakternamen ein!")
            return
        class_map = {
            0: CharacterClass.KRIEGER,
            1: CharacterClass.MAGIER,
            2: CharacterClass.BOGENSCHUETZE,
            3: CharacterClass.PALADINN,
            4: CharacterClass.ASSASSINE,
            5: CharacterClass.DRUIDE,
        }
        char_class = class_map[self.class_combo.currentIndex()]
        self.character = Spieler(name, char_class)
        self.accept()
class CharacterStatsWidget(QWidget):
    """Widget für Charakterstatistiken"""
    def __init__(self, spieler, parent=None):
        super().__init__(parent)
        self.spieler = spieler
        self.init_ui()
    def init_ui(self):
        """Initialisiert UI"""
        layout = QVBoxLayout()
        info_layout = QHBoxLayout()
        info_layout.addWidget(QLabel(f"<b>{self.spieler.name}</b>"))
        info_layout.addWidget(QLabel(f"Level {self.spieler.level}"))
        info_layout.addWidget(QLabel(f"{self.spieler.character_class.value}"))
        info_layout.addStretch()
        layout.addLayout(info_layout)
        hp_layout = QHBoxLayout()
        hp_layout.addWidget(QLabel("❤️  HP:"))
        self.hp_bar = QProgressBar()
        self.hp_bar.setMaximum(self.spieler.max_hp)
        self.hp_bar.setValue(self.spieler.hp)
        self.hp_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #333;
                border-radius: 5px;
                background-color: #222;
            }
            QProgressBar::chunk {
                background-color: #ff4444;
            }
        """)
        hp_layout.addWidget(self.hp_bar)
        self.hp_label = QLabel(f"{self.spieler.hp}/{self.spieler.max_hp}")
        hp_layout.addWidget(self.hp_label)
        layout.addLayout(hp_layout)
        mana_layout = QHBoxLayout()
        mana_layout.addWidget(QLabel("💙 Mana:"))
        self.mana_bar = QProgressBar()
        self.mana_bar.setMaximum(self.spieler.max_mana)
        self.mana_bar.setValue(self.spieler.mana)
        self.mana_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #333;
                border-radius: 5px;
                background-color: #222;
            }
            QProgressBar::chunk {
                background-color: #4444ff;
            }
        """)
        mana_layout.addWidget(self.mana_bar)
        self.mana_label = QLabel(f"{self.spieler.mana}/{self.spieler.max_mana}")
        mana_layout.addWidget(self.mana_label)
        layout.addLayout(mana_layout)
        exp_layout = QHBoxLayout()
        exp_layout.addWidget(QLabel("⭐ Erfahrung:"))
        self.exp_bar = QProgressBar()
        self.exp_bar.setMaximum(self.spieler.erfahrung_zum_levelup)
        self.exp_bar.setValue(self.spieler.erfahrung)
        self.exp_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #333;
                border-radius: 5px;
                background-color: #222;
            }
            QProgressBar::chunk {
                background-color: #ffff44;
            }
        """)
        exp_layout.addWidget(self.exp_bar)
        self.exp_label = QLabel(f"{self.spieler.erfahrung}/{self.spieler.erfahrung_zum_levelup}")
        exp_layout.addWidget(self.exp_label)
        layout.addLayout(exp_layout)
        attr_layout = QHBoxLayout()
        attr_layout.addWidget(QLabel(f"⚔️  Schaden: {self.spieler.schaden}"))
        attr_layout.addWidget(QLabel(f"🛡️  Rüstung: {self.spieler.ruestung}"))
        attr_layout.addWidget(QLabel(f"💰 Gold: {self.spieler.gold}"))
        attr_layout.addStretch()
        layout.addLayout(attr_layout)
        self.setLayout(layout)
    def update_stats(self):
        """Aktualisiert Statistiken"""
        self.hp_bar.setValue(self.spieler.hp)
        self.hp_label.setText(f"{self.spieler.hp}/{self.spieler.max_hp}")
        
        self.mana_bar.setValue(self.spieler.mana)
        self.mana_label.setText(f"{self.spieler.mana}/{self.spieler.max_mana}")
        
        self.exp_bar.setValue(self.spieler.erfahrung)
        self.exp_label.setText(f"{self.spieler.erfahrung}/{self.spieler.erfahrung_zum_levelup}")
class CombatWindow(QDialog):
    """Fenster für Kampf"""
    def __init__(self, spieler, gegner, parent=None):
        super().__init__(parent)
        self.spieler = spieler
        self.gegner = gegner
        self.kampf = Kampf(spieler, gegner)
        self.runde = 0
        self.setWindowTitle(f"⚔️  Kampf: {spieler.name} vs {gegner.name}")
        self.setGeometry(100, 100, 800, 600)
        self.init_ui()
    def init_ui(self):
        """Initialisiert UI"""
        layout = QVBoxLayout()
        gegner_layout = QHBoxLayout()
        gegner_layout.addWidget(QLabel(f"<b>{self.gegner.name}</b>"))
        gegner_layout.addWidget(QLabel(f"Level {self.gegner.level}"))
        if self.gegner.is_boss:
            gegner_layout.addWidget(QLabel("👹 BOSS"))
        gegner_layout.addStretch()
        layout.addLayout(gegner_layout)
        gegner_hp_layout = QHBoxLayout()
        gegner_hp_layout.addWidget(QLabel("❤️  HP:"))
        self.gegner_hp_bar = QProgressBar()
        self.gegner_hp_bar.setMaximum(self.gegner.max_hp)
        self.gegner_hp_bar.setValue(self.gegner.hp)
        gegner_hp_layout.addWidget(self.gegner_hp_bar)
        self.gegner_hp_label = QLabel(f"{self.gegner.hp}/{self.gegner.max_hp}")
        gegner_hp_layout.addWidget(self.gegner_hp_label)
        layout.addLayout(gegner_hp_layout)
        layout.addSpacing(20)
        spieler_layout = QHBoxLayout()
        spieler_layout.addWidget(QLabel(f"<b>{self.spieler.name}</b>"))
        spieler_layout.addStretch()
        layout.addLayout(spieler_layout)
        spieler_hp_layout = QHBoxLayout()
        spieler_hp_layout.addWidget(QLabel("❤️  HP:"))
        self.spieler_hp_bar = QProgressBar()
        self.spieler_hp_bar.setMaximum(self.spieler.max_hp)
        self.spieler_hp_bar.setValue(self.spieler.hp)
        spieler_hp_layout.addWidget(self.spieler_hp_bar)
        self.spieler_hp_label = QLabel(f"{self.spieler.hp}/{self.spieler.max_hp}")
        spieler_hp_layout.addWidget(self.spieler_hp_label)
        layout.addLayout(spieler_hp_layout)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(200)
        layout.addWidget(self.log_text)
        layout.addSpacing(10)
        button_layout = QHBoxLayout()
        attack_btn = QPushButton("🗡️  Angriff")
        attack_btn.clicked.connect(self.player_attack)
        skill_btn = QPushButton("✨ Skill")
        skill_btn.clicked.connect(self.use_skill)
        potion_btn = QPushButton("🧪 Trank")
        potion_btn.clicked.connect(self.use_potion)
        flee_btn = QPushButton("🏃 Flucht")
        flee_btn.clicked.connect(self.try_flee)
        button_layout.addWidget(attack_btn)
        button_layout.addWidget(skill_btn)
        button_layout.addWidget(potion_btn)
        button_layout.addWidget(flee_btn)
        layout.addLayout(button_layout)
        self.setLayout(layout)
        self.log_text.setText("🎬 Kampf beginnt!\n\n")
    def player_attack(self):
        """Spieler greift an"""
        schaden = self.spieler.angreifen()
        tatsaechlicher_schaden = self.gegner.nimmt_schaden(schaden)
        self.log_text.append(f"⚔️  Du greifst an! Schaden: {tatsaechlicher_schaden}")
        self.gegner_hp_bar.setValue(self.gegner.hp)
        self.gegner_hp_label.setText(f"{self.gegner.hp}/{self.gegner.max_hp}")
        if self.gegner.hp <= 0:
            self.log_text.append(f"\n💀 {self.gegner.name} wurde besiegt!")
            self.accept()
            return
        self.enemy_attack()
    def use_skill(self):
        """Verwendet Skill"""
        if not self.spieler.skills:
            QMessageBox.information(self, "Skills", "Keine Skills verfügbar!")
            return
        skills_text = "\n".join([f"{i+1}. {skill}" for i, skill in enumerate(self.spieler.skills)])
        skill_idx, ok = self.get_skill_selection(skills_text)
        if ok and 0 <= skill_idx < len(self.spieler.skills):
            success, message = self.spieler.use_skill(skill_idx, self.gegner)
            self.log_text.append(f"✨ {message}")
            if success:
                skill = self.spieler.skills[skill_idx]
                schaden = int(self.spieler.schaden * skill.schaden_multiplier)
                tatsaechlicher_schaden = self.gegner.nimmt_schaden(schaden)
                self.log_text.append(f"   Gegner nimmt {tatsaechlicher_schaden} Schaden")
                self.gegner_hp_bar.setValue(self.gegner.hp)
                self.gegner_hp_label.setText(f"{self.gegner.hp}/{self.gegner.max_hp}")
                if self.gegner.hp <= 0:
                    self.log_text.append(f"\n💀 {self.gegner.name} wurde besiegt!")
                    self.accept()
                    return
                self.enemy_attack()
    def use_potion(self):
        """Verwendet Trank"""
        potions = [item for item in self.spieler.inventar.items if isinstance(item, Trank)]
        if not potions:
            QMessageBox.information(self, "Tränke", "Keine Tränke im Inventar!")
            return
        potions_text = "\n".join([f"{i+1}. {potion.name} (Heilung: {potion.heilung})" for i, potion in enumerate(potions)])
        potion_idx, ok = self.get_item_selection(potions_text)
        if ok and 0 <= potion_idx < len(potions):
            potion = potions[potion_idx]
            healing = self.spieler.heilen(potion.heilung)
            self.log_text.append(f"💚 Du benutzt {potion.name}! Heilung: {healing}")
            self.spieler_hp_bar.setValue(self.spieler.hp)
            self.spieler_hp_label.setText(f"{self.spieler.hp}/{self.spieler.max_hp}")
            self.spieler.inventar.items.remove(potion)
            self.enemy_attack()
    def try_flee(self):
        """Versucht zu fliehen"""
        import random
        flucht_chance = 0.5 - (self.gegner.level * 0.05)
        flucht_chance = max(0.1, min(0.8, flucht_chance))
        if random.random() < flucht_chance:
            self.log_text.append("✅ Du flüchtest erfolgreich!")
            self.reject()
        else:
            self.log_text.append("❌ Flucht fehlgeschlagen!")
            self.enemy_attack()
    def enemy_attack(self):
        """Gegner greift an"""
        import random
        schaden = self.gegner.angreifen()
        if random.random() < 0.1:
            self.log_text.append(f"🏃 Du weichst dem Angriff aus!")
            return
        tatsaechlicher_schaden = self.spieler.nimmt_schaden(schaden)
        self.log_text.append(f"💢 {self.gegner.name} greift an! Schaden: {tatsaechlicher_schaden}")
        self.spieler_hp_bar.setValue(self.spieler.hp)
        self.spieler_hp_label.setText(f"{self.spieler.hp}/{self.spieler.max_hp}")
        if self.spieler.hp <= 0:
            self.log_text.append(f"\n☠️  Du wurdest besiegt!")
            self.reject()
    def get_skill_selection(self, text):
        """Dialog für Skill-Auswahl"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Skill wählen")
        dialog.setGeometry(200, 200, 400, 300)
        layout = QVBoxLayout()
        layout.addWidget(QLabel(text))
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.setLayout(layout)
        return 0, dialog.exec_() == QDialog.Accepted
    def get_item_selection(self, text):
        """Dialog für Item-Auswahl"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Trank wählen")
        dialog.setGeometry(200, 200, 400, 300)
        layout = QVBoxLayout()
        layout.addWidget(QLabel(text))
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.setLayout(layout)
        return 0, dialog.exec_() == QDialog.Accepted
class InventoryWidget(QWidget):
    """Widget für Inventarverwaltung"""
    def __init__(self, spieler, parent=None):
        super().__init__(parent)
        self.spieler = spieler
        self.init_ui()
    def init_ui(self):
        """Initialisiert UI"""
        layout = QVBoxLayout()
        tab_layout = QHBoxLayout()
        self.inventory_list = QListWidget()
        self.refresh_inventory()
        tab_layout.addWidget(self.inventory_list, 2)
        button_layout = QVBoxLayout()
        use_btn = QPushButton("Verwenden")
        use_btn.clicked.connect(self.use_item)
        button_layout.addWidget(use_btn)
        equip_btn = QPushButton("Ausrüsten")
        equip_btn.clicked.connect(self.equip_item)
        button_layout.addWidget(equip_btn)
        sell_btn = QPushButton("Verkaufen")
        sell_btn.clicked.connect(self.sell_item)
        button_layout.addWidget(sell_btn)
        refresh_btn = QPushButton("🔄 Aktualisieren")
        refresh_btn.clicked.connect(self.refresh_inventory)
        button_layout.addWidget(refresh_btn)
        button_layout.addStretch()
        tab_layout.addLayout(button_layout)
        layout.addLayout(tab_layout)
        equipment_group = QGroupBox("⚙️  Ausrüstung")
        equipment_layout = QGridLayout()
        equipment = self.spieler.inventar.get_equipped_items()
        equipment_layout.addWidget(QLabel("Waffe:"), 0, 0)
        self.weapon_label = QLabel(equipment["waffe"].name if equipment["waffe"] else "(keine)")
        equipment_layout.addWidget(self.weapon_label, 0, 1)
        equipment_layout.addWidget(QLabel("Rüstung:"), 1, 0)
        self.armor_label = QLabel(equipment["ruestung"].name if equipment["ruestung"] else "(keine)")
        equipment_layout.addWidget(self.armor_label, 1, 1)
        equipment_group.setLayout(equipment_layout)
        layout.addWidget(equipment_group)
        self.setLayout(layout)
    def refresh_inventory(self):
        """Aktualisiert Inventar-Liste"""
        self.inventory_list.clear()
        for i, item in enumerate(self.spieler.inventar.items):
            item_text = f"{item.name} ({item.item_type.value})"
            self.inventory_list.addItem(item_text)
    def use_item(self):
        """Verwendet Item"""
        current_row = self.inventory_list.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Fehler", "Kein Item ausgewählt!")
            return
        item = self.spieler.inventar.items[current_row]
        if isinstance(item, Trank):
            if item.heilung > 0:
                healing = self.spieler.heilen(item.heilung)
                QMessageBox.information(self, "Trank", f"💚 Du heilst dich um {healing} HP")
            self.spieler.inventar.items.pop(current_row)
            self.refresh_inventory()
        else:
            QMessageBox.warning(self, "Fehler", "Diesen Item kann man nicht verwenden!")
    def equip_item(self):
        """Rüstet Item aus"""
        current_row = self.inventory_list.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Fehler", "Kein Item ausgewählt!")
            return
        item = self.spieler.inventar.items[current_row]
        success, msg = self.spieler.inventar.equip_item(current_row, "any")
        QMessageBox.information(self, "Ausrüstung", msg)
        self.weapon_label.setText(
            self.spieler.inventar.equipment_slots["waffe"].name 
            if self.spieler.inventar.equipment_slots["waffe"] else "(keine)"
        )
        self.armor_label.setText(
            self.spieler.inventar.equipment_slots["ruestung"].name 
            if self.spieler.inventar.equipment_slots["ruestung"] else "(keine)"
        )
    def sell_item(self):
        """Verkauft Item"""
        current_row = self.inventory_list.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Fehler", "Kein Item ausgewählt!")
            return
        item = self.spieler.inventar.items[current_row]
        price = int(item.wert * 0.5)
        self.spieler.gold += price
        self.spieler.inventar.items.pop(current_row)
        QMessageBox.information(self, "Verkauf", f"✅ {item.name} verkauft für {price} Gold")
        self.refresh_inventory()
class QuestWidget(QWidget):
    """Widget für Quest-Management"""
    def __init__(self, spieler, quest_manager, parent=None):
        super().__init__(parent)
        self.spieler = spieler
        self.quest_manager = quest_manager
        self.init_ui()
    def init_ui(self):
        """Initialisiert UI"""
        layout = QVBoxLayout()
        tabs = QTabWidget()
        self.active_quests_list = QListWidget()
        self.refresh_active_quests()
        tabs.addTab(self.active_quests_list, "📋 Aktive Quests")
        new_quest_widget = QWidget()
        new_quest_layout = QVBoxLayout()
        new_quest_layout.addWidget(QLabel("Neue Quest akzeptieren:"))
        new_quest_btn = QPushButton("🎲 Zufällige Quest")
        new_quest_btn.clicked.connect(self.accept_new_quest)
        new_quest_layout.addWidget(new_quest_btn)
        new_quest_layout.addStretch()
        new_quest_widget.setLayout(new_quest_layout)
        tabs.addTab(new_quest_widget, "➕ Neue Quest")
        self.completed_quests_list = QListWidget()
        self.refresh_completed_quests()
        tabs.addTab(self.completed_quests_list, "✅ Abgeschlossen")
        layout.addWidget(tabs)
        button_layout = QHBoxLayout()
        complete_btn = QPushButton("✅ Quest abschließen")
        complete_btn.clicked.connect(self.complete_quest)
        button_layout.addWidget(complete_btn)
        refresh_btn = QPushButton("🔄 Aktualisieren")
        refresh_btn.clicked.connect(self.refresh_all)
        button_layout.addWidget(refresh_btn)
        layout.addLayout(button_layout)
        self.setLayout(layout)
    def refresh_active_quests(self):
        """Aktualisiert aktive Quests"""
        self.active_quests_list.clear()
        for quest in self.quest_manager.active_quests:
            text = f"{quest.name} ({quest.progress}/{quest.ziel})\n{quest.beschreibung}"
            self.active_quests_list.addItem(text)
    def refresh_completed_quests(self):
        """Aktualisiert abgeschlossene Quests"""
        self.completed_quests_list.clear()
        for quest in self.quest_manager.completed_quests:
            text = f"✅ {quest.name}\n+{quest.belohnung_exp} EXP, +{quest.belohnung_gold} Gold"
            self.completed_quests_list.addItem(text)
    def accept_new_quest(self):
        """Nimmt neue Quest an"""
        quest = self.quest_manager.generate_random_quest()
        self.quest_manager.add_quest(quest)
        QMessageBox.information(self, "Quest", f"✅ {quest.name} akzeptiert!\n{quest.beschreibung}")
        self.refresh_active_quests()
    def complete_quest(self):
        """Schließt Quest ab"""
        current_row = self.active_quests_list.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Fehler", "Keine Quest ausgewählt!")
            return
        quest = self.quest_manager.active_quests[current_row]
        success, msg = self.quest_manager.complete_quest(quest.quest_id, self.spieler)
        QMessageBox.information(self, "Quest", msg)
        self.refresh_all()
    def refresh_all(self):
        """Aktualisiert alle Quests"""
        self.refresh_active_quests()
        self.refresh_completed_quests()
class ShopWidget(QWidget):
    """Widget für Shop"""
    def __init__(self, spieler, shop, parent=None):
        super().__init__(parent)
        self.spieler = spieler
        self.shop = shop
        self.init_ui()
    def init_ui(self):
        """Initialisiert UI"""
        layout = QVBoxLayout()
        gold_layout = QHBoxLayout()
        gold_layout.addWidget(QLabel(f"💰 Dein Gold: {self.spieler.gold}"))
        gold_layout.addStretch()
        layout.addLayout(gold_layout)
        self.shop_list = QListWidget()
        self.refresh_shop()
        layout.addWidget(self.shop_list)
        button_layout = QHBoxLayout()
        buy_btn = QPushButton("🛒 Kaufen")
        buy_btn.clicked.connect(self.buy_item)
        button_layout.addWidget(buy_btn)
        sell_btn = QPushButton("💸 Verkaufen")
        sell_btn.clicked.connect(self.sell_item_dialog)
        button_layout.addWidget(sell_btn)
        layout.addLayout(button_layout)
        self.setLayout(layout)
    def refresh_shop(self):
        """Aktualisiert Shop-Liste"""
        self.shop_list.clear()
        for item in self.shop.items:
            price = self.shop.get_price(item)
            text = f"{item.name} - {price} Gold"
            self.shop_list.addItem(text)
    def buy_item(self):
        """Kauft Item"""
        current_row = self.shop_list.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Fehler", "Kein Item ausgewählt!")
            return
        item = self.shop.items[current_row]
        price = self.shop.get_price(item)
        if self.spieler.gold < price:
            QMessageBox.warning(self, "Fehler", f"Nicht genug Gold! (brauchst {price}, hast {self.spieler.gold})")
            return
        self.spieler.gold -= price
        success, msg = self.spieler.inventar.add_item(item)
        QMessageBox.information(self, "Kauf", msg)
    def sell_item_dialog(self):
        """Dialog zum Verkaufen"""
        from items import Item
        items_to_sell = [item for item in self.spieler.inventar.items if item.sellable]
        if not items_to_sell:
            QMessageBox.information(self, "Verkauf", "Keine Gegenstände zum Verkaufen!")
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Verkaufen")
        dialog.setGeometry(200, 200, 400, 300)
        layout = QVBoxLayout()
        sell_list = QListWidget()
        for i, item in enumerate(items_to_sell):
            price = int(item.wert * 0.6)
            sell_list.addItem(f"{item.name} - {price} Gold")
        layout.addWidget(sell_list)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(lambda: self.sell_selected_item(items_to_sell, sell_list.currentRow(), dialog))
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.setLayout(layout)
        dialog.exec_()
    def sell_selected_item(self, items, row, dialog):
        """Verkauft ausgewähltes Item"""
        if row < 0:
            QMessageBox.warning(self, "Fehler", "Kein Item ausgewählt!")
            return
        item = items[row]
        price = int(item.wert * 0.6)
        self.spieler.gold += price
        self.spieler.inventar.items.remove(item)
        QMessageBox.information(self, "Verkauf", f"✅ {item.name} verkauft für {price} Gold")
        dialog.accept()
class MainGameWindow(QMainWindow):
    """Hauptfenster des Spiels"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🐉 Fantasy RPG")
        self.setGeometry(50, 50, 1200, 800)
        self.spieler = None
        self.save_manager = SaveManager()
        self.quest_manager = QuestManager()
        self.location_manager = LocationManager()
        self.npc_manager = NPCManager()
        self.achievement_manager = AchievementManager()
        self.stats_widget = None
        self.quests_widget = None
        self.inventory_widget = None
        self.shop_widget = None
        self.statistics_widget = None
        self.main_tabs = None
        self.main_layout = None
        self.init_ui()
        self.create_menubar()
        self.show()
        self.show_character_creation()
    def init_ui(self):
        """Initialisiert Hauptfenster UI"""
        central_widget = QWidget()
        self.main_layout = QVBoxLayout()
        self.main_tabs = QTabWidget()
        combat_layout = QVBoxLayout()
        combat_buttons = QHBoxLayout()
        fight_level_btn = QPushButton("🗡️  Nach Level kämpfen")
        fight_level_btn.clicked.connect(self.fight_by_level)
        fight_boss_btn = QPushButton("👹 Boss-Kampf")
        fight_boss_btn.clicked.connect(self.fight_boss)
        fight_random_btn = QPushButton("🎲 Zufälliger Gegner")
        fight_random_btn.clicked.connect(self.fight_random)
        combat_buttons.addWidget(fight_level_btn)
        combat_buttons.addWidget(fight_boss_btn)
        combat_buttons.addWidget(fight_random_btn)
        combat_layout.addLayout(combat_buttons)
        combat_layout.addStretch()
        combat_widget = QWidget()
        combat_widget.setLayout(combat_layout)
        self.main_tabs.addTab(combat_widget, "⚔️  Kampf")
        self.main_layout.addWidget(self.main_tabs)
        central_widget.setLayout(self.main_layout)
        self.setCentralWidget(central_widget)
    def create_menubar(self):
        """Erstellt Menübar"""
        menubar = self.menuBar()
        file_menu = menubar.addMenu("📁 Datei")
        new_game = QAction("Neues Spiel", self)
        new_game.triggered.connect(self.show_character_creation)
        file_menu.addAction(new_game)
        load_game = QAction("Spiel laden", self)
        load_game.triggered.connect(self.load_game)
        file_menu.addAction(load_game)
        save_game = QAction("Speichern", self)
        save_game.triggered.connect(self.save_game)
        file_menu.addAction(save_game)
        file_menu.addSeparator()
        exit_action = QAction("Beenden", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        help_menu = menubar.addMenu("❓ Hilfe")
        about = QAction("Über das Spiel", self)
        about.triggered.connect(self.show_about)
        help_menu.addAction(about)
    def show_character_creation(self):
        """Zeigt Charaktererstellung"""
        dialog = CharacterCreationDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.spieler = dialog.character
            self.init_game()
    def init_game(self):
        """Initialisiert Spiel nach Charaktererstellung"""
        # Entferne alte Tabs (außer Combat Tab)
        while self.main_tabs.count() > 1:
            self.main_tabs.removeTab(self.main_tabs.count() - 1)
        if self.stats_widget:
            self.main_layout.removeWidget(self.stats_widget)
            self.stats_widget.deleteLater()
        self.stats_widget = CharacterStatsWidget(self.spieler)
        self.main_layout.insertWidget(0, self.stats_widget)
        self.quest_manager = QuestManager()
        self.quest_manager.generate_daily_quests()
        self.quests_widget = QuestWidget(self.spieler, self.quest_manager)
        self.main_tabs.addTab(self.quests_widget, "📋 Quests")
        self.inventory_widget = InventoryWidget(self.spieler)
        self.main_tabs.addTab(self.inventory_widget, "📦 Inventar")
        shops = self.npc_manager.get_shops()
        if shops:
            self.shop_widget = ShopWidget(self.spieler, shops[0])
            self.main_tabs.addTab(self.shop_widget, "🏪 Shop")
        self.statistics_widget = QWidget()
        stats_layout = QVBoxLayout()
        stats_layout.addWidget(QLabel("<b>📊 STATISTIKEN</b>"))
        stats_text = QTextEdit()
        stats_text.setReadOnly(True)
        stats_text.setText(self.generate_stats_text())
        stats_layout.addWidget(stats_text)
        self.statistics_widget.setLayout(stats_layout)
        self.main_tabs.addTab(self.statistics_widget, "📊 Statistiken")
    def generate_stats_text(self):
        """Generiert Statistik-Text"""
        if not self.spieler:
            return "Kein Charakter vorhanden"
        total_kills = sum(self.spieler.gegner_besiegt.values())
        win_rate = (self.spieler.kaempfe_gewonnen / max(1, self.spieler.kaempfe_gewonnen + self.spieler.kaempfe_verloren)) * 100
        text = f"""
        <b>Charakter:</b> {self.spieler.name} ({self.spieler.character_class.value})<br>
        <b>Level:</b> {self.spieler.level}<br>
        <br>
        <b>Kämpfe:</b><br>
        &nbsp;&nbsp;Gewonnen: {self.spieler.kaempfe_gewonnen}<br>
        &nbsp;&nbsp;Verloren: {self.spieler.kaempfe_verloren}<br>
        &nbsp;&nbsp;Win-Rate: {win_rate:.1f}%<br>
        <br>
        <b>Gegner:</b><br>
        &nbsp;&nbsp;Insgesamt besiegt: {total_kills}<br>
        <br>
        <b>Schaden:</b><br>
        &nbsp;&nbsp;Gesamt: {self.spieler.gesamt_schaden}<br>
        &nbsp;&nbsp;Heilung: {self.spieler.gesamt_heilung}<br>
        """
        return text
    def fight_by_level(self):
        """Kämpf nach Level auswählen"""
        if not self.spieler:
            QMessageBox.warning(self, "Fehler", "Kein Spiel aktiv!")
            return
        level, ok = self.get_level_input()
        if ok:
            gegner = GegnerDatabase.get_gegner_by_level(level)
            self.start_combat(gegner)
    def fight_boss(self):
        """Boss-Kampf starten"""
        if not self.spieler:
            QMessageBox.warning(self, "Fehler", "Kein Spiel aktiv!")
            return
        gegner = BossGegner.create_random_boss()
        self.start_combat(gegner)
    def fight_random(self):
        """Zufälliger Gegner"""
        if not self.spieler:
            QMessageBox.warning(self, "Fehler", "Kein Spiel aktiv!")
            return
        gegner = GegnerDatabase.get_random_gegner(self.spieler.level + 2)
        self.start_combat(gegner)
    def start_combat(self, gegner):
        """Startet Kampf"""
        combat_window = CombatWindow(self.spieler, gegner, self)
        if combat_window.exec_() == QDialog.Accepted:
            loot = gegner.drop_loot()
            for loot_type, loot_value in loot:
                if loot_type == "gold":
                    self.spieler.add_gold(loot_value)
                elif loot_type == "item":
                    self.spieler.inventar.add_item(loot_value)
            self.spieler.gewinne_erfahrung(gegner.erfahrung)
            self.spieler.kaempfe_gewonnen += 1
            QMessageBox.information(self, "Sieg", f"🎉 {gegner.name} besiegt!")
        else:
            self.spieler.kaempfe_verloren += 1
            verlust = int(self.spieler.gold * 0.1)
            self.spieler.gold -= verlust
            self.spieler.hp = max(1, self.spieler.hp - 20)
        if self.stats_widget:
            self.stats_widget.update_stats()
    def get_level_input(self):
        """Dialog für Level-Input"""
        dialog = QDialog(self)
        dialog.setWindowTitle("Level wählen")
        dialog.setGeometry(400, 300, 300, 150)
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Gegner-Level (1-10):"))
        spinbox = QSpinBox()
        spinbox.setMinimum(1)
        spinbox.setMaximum(10)
        spinbox.setValue(self.spieler.level)
        layout.addWidget(spinbox)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.setLayout(layout)
        if dialog.exec_() == QDialog.Accepted:
            return spinbox.value(), True
        return 0, False
    def save_game(self):
        """Speichert Spiel"""
        if not self.spieler:
            QMessageBox.warning(self, "Fehler", "Kein Spiel aktiv!")
            return
        filename = f"{self.spieler.name}_{datetime.now().strftime('%H%M%S')}"
        success = self.save_manager.save_game(self.spieler, filename)
        if success:
            QMessageBox.information(self, "Erfolg", "Spiel gespeichert!")
        else:
            QMessageBox.critical(self, "Fehler", "Fehler beim Speichern!")
    def load_game(self):
        """Lädt Spiel"""
        saves = self.save_manager.list_saves()
        if not saves:
            QMessageBox.information(self, "Info", "Keine Spielstände gefunden!")
            return
        dialog = QDialog(self)
        dialog.setWindowTitle("Spiel laden")
        dialog.setGeometry(200, 200, 500, 400)
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Wähle einen Spielstand:"))
        list_widget = QListWidget()
        for save in saves:
            text = f"{save['name']} (Level {save['level']}) - {save['save_date']}"
            list_widget.addItem(text)
        layout.addWidget(list_widget)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        dialog.setLayout(layout)
        if dialog.exec_() == QDialog.Accepted:
            current_row = list_widget.currentRow()
            if current_row >= 0:
                self.spieler = self.save_manager.load_game(saves[current_row]["filename"])
                self.init_game()
                QMessageBox.information(self, "Erfolg", "Spiel geladen!")
    def show_about(self):
        """Zeigt About-Dialog"""
        QMessageBox.information(self, "Über Fantasy RPG",
            "🐉 Fantasy RPG - Version 1.0\n"
            "Ein großes Text-Adventure RPG Spiel in Python\n"
            "mit professioneller GUI\n\n"
            "10.000+ Zeilen Code\n"
            "© 2024 Fantasy RPG Team"
        )
def main():
    """Haupteinstiegspunkt"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(30, 30, 30))
    palette.setColor(QPalette.WindowText, QColor(255, 255, 255))
    palette.setColor(QPalette.Button, QColor(50, 50, 50))
    palette.setColor(QPalette.ButtonText, QColor(255, 255, 255))
    app.setPalette(palette)
    window = MainGameWindow()
    sys.exit(app.exec_())
if __name__ == "__main__":
    main()