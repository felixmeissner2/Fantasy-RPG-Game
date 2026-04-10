from enum import Enum
class ItemType(Enum):
    WAFFE = "Waffe"
    RUESTUNG = "Rüstung"
    TRANK = "Trank"
    SCHMUCK = "Schmuck"
    MATERIAL = "Material"
    QUEST = "Quest-Item"
class ItemRarityEnum(Enum):
    COMMON = 1
    UNCOMMON = 2
    RARE = 3
    EPIC = 4
    LEGENDARY = 5
class ElementType(Enum):
    PHYSISCH = "Physisch"
    FEUER = "Feuer"
    EIS = "Eis"
    BLITZ = "Blitz"
    HEILIG = "Heilig"
    DUNKELHEIT = "Dunkelheit"
class SkillType(Enum):
    PHYSISCH = "Physisch"
    MAGIE = "Magie"
    VERTEIDIGUNG = "Verteidigung"
    HEILUNG = "Heilung"
    BUFF = "Buff"
    DEBUFF = "Debuff"
class CharacterClass(Enum):
    KRIEGER = "Krieger"
    MAGIER = "Magier"
    BOGENSCHUETZE = "Bogenschütze"
    PALADINN = "Paladin"
    ASSASSINE = "Assassine"
    DRUIDE = "Druide"
class LocationType(Enum):
    STADT = "Stadt"
    WALD = "Wald"
    DUNGEON = "Dungeon"
    BERGE = "Berge"
    HOEHLE = "Höhle"
    SCHLOSS = "Schloss"
    FRIEDHOF = "Friedhof"
class DifficultyEnum(Enum):
    LEICHT = 1
    NORMAL = 2
    SCHWER = 3
    NIGHTMARE = 4
    IMPOSSIBLE = 5
class StatusEffect(Enum):
    VERBRENNUNG = "Verbrennung"
    ERFRIERUNG = "Erfrierung"
    BETAEUBUNG = "Betäubung"
    GIFT = "Gift"
    BLUTUNG = "Blutung"
    REGENERATION = "Regeneration"
    INVULNERABEL = "Invulnerabel"
    RASEREI = "Raserei"
class NpcType(Enum):
    HAENDLER = "Händler"
    QUEST_GEBER = "Quest-Geber"
    SCHMIED = "Schmied"
    HEILER = "Heiler"
    RATGEBER = "Ratgeber"
    TAVERNE_KEEPER = "Taverne-Keeper"
INITIAL_PLAYER_HP = 100
INITIAL_PLAYER_MANA = 50
INITIAL_PLAYER_SCHADEN = 15
BASE_EXPERIENCE_TO_LEVELUP = 100
EXPERIENCE_MULTIPLIER_PER_LEVEL = 1.15
LEVELUP_HP_BONUS = 20
LEVELUP_SCHADEN_BONUS = 3
LEVELUP_MANA_BONUS = 10
MIN_DAMAGE_MODIFIER = 0.5
MAX_DAMAGE_VARIANCE = 0.3
CRITICAL_CHANCE_BASE = 0.15
CRITICAL_DAMAGE_MULTIPLIER = 1.5
MISS_CHANCE_BASE = 0.1
ARMOR_DAMAGE_REDUCTION = 0.5
RESISTANCE_DAMAGE_REDUCTION = 0.25
MAX_ARMOR_VALUE = 100
MAX_RESISTANCE_VALUE = 100
MANA_REGEN_PER_TURN = 5
HP_REGEN_PASSIVE = 1
MANA_REGEN_OUT_OF_COMBAT = 20
BOSS_HEALTH_MULTIPLIER = 3
BOSS_DAMAGE_MULTIPLIER = 2
BOSS_EXP_MULTIPLIER = 5
BOSS_DROP_CHANCE = 0.7
COMMON_DROP_CHANCE = 0.6
UNCOMMON_DROP_CHANCE = 0.3
RARE_DROP_CHANCE = 0.08
EPIC_DROP_CHANCE = 0.015
LEGENDARY_DROP_CHANCE = 0.005
GOLD_DROP_BASE = 50
GOLD_DROP_VARIANCE = 30
SKILL_COOLDOWN_BASE = 2
SPELL_MANA_COST_BASE = 20
SPELL_POWER_MULTIPLIER = 1.5
QUEST_REWARD_MULTIPLIER = 1.2
DAILY_QUEST_LIMIT = 5
SAVE_FOLDER = "./save_data"
SAVE_FILE_EXTENSION = ".json"
BACKUP_FOLDER = "./backups"
LOG_FILE = "./logs/game.log"
SCREEN_WIDTH = 80
SCREEN_HEIGHT = 24
BORDER_CHAR = "="
SECTION_SEPARATOR = "-"
class Colors:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
ELEMENT_SYMBOLS = {
    ElementType.PHYSISCH: "⚔️",
    ElementType.FEUER: "🔥",
    ElementType.EIS: "❄️",
    ElementType.BLITZ: "⚡",
    ElementType.HEILIG: "✨",
    ElementType.DUNKELHEIT: "🌑",
}
CLASS_SYMBOLS = {
    CharacterClass.KRIEGER: "⚔️",
    CharacterClass.MAGIER: "🔮",
    CharacterClass.BOGENSCHUETZE: "🏹",
    CharacterClass.PALADINN: "⛑️",
    CharacterClass.ASSASSINE: "🗡️",
    CharacterClass.DRUIDE: "🌿",
}
RARITY_SYMBOLS = {
    ItemRarityEnum.COMMON: "⚪",
    ItemRarityEnum.UNCOMMON: "🟢",
    ItemRarityEnum.RARE: "🔵",
    ItemRarityEnum.EPIC: "🟣",
    ItemRarityEnum.LEGENDARY: "🟠",
}
LOCATION_SYMBOLS = {
    LocationType.STADT: "🏘️",
    LocationType.WALD: "🌲",
    LocationType.DUNGEON: "🕳️",
    LocationType.BERGE: "⛰️",
    LocationType.HOEHLE: "🪨",
    LocationType.SCHLOSS: "🏰",
    LocationType.FRIEDHOF: "🪦",
}
ENEMY_LEVEL_SCALING = {
    1: {"hp_base": 30, "dmg_base": 8, "exp_base": 25, "gold_base": 20},
    2: {"hp_base": 50, "dmg_base": 12, "exp_base": 50, "gold_base": 40},
    3: {"hp_base": 80, "dmg_base": 15, "exp_base": 100, "gold_base": 70},
    4: {"hp_base": 120, "dmg_base": 18, "exp_base": 150, "gold_base": 100},
    5: {"hp_base": 150, "dmg_base": 22, "exp_base": 250, "gold_base": 150},
    6: {"hp_base": 200, "dmg_base": 28, "exp_base": 350, "gold_base": 200},
    7: {"hp_base": 250, "dmg_base": 35, "exp_base": 500, "gold_base": 300},
    8: {"hp_base": 320, "dmg_base": 42, "exp_base": 700, "gold_base": 400},
    9: {"hp_base": 400, "dmg_base": 50, "exp_base": 1000, "gold_base": 500},
    10: {"hp_base": 500, "dmg_base": 60, "exp_base": 1500, "gold_base": 700},
}
PLAYER_STAT_SCALING = {
    "hp": 20,
    "mana": 10,
    "schaden": 3,
    "ruestung": 2,
}
STATUS_EFFECT_DURATION = {
    StatusEffect.VERBRENNUNG: 3,
    StatusEffect.ERFRIERUNG: 3,
    StatusEffect.BETAEUBUNG: 2,
    StatusEffect.GIFT: 4,
    StatusEffect.BLUTUNG: 3,
    StatusEffect.REGENERATION: 5,
    StatusEffect.INVULNERABEL: 2,
    StatusEffect.RASEREI: 3,
}
STATUS_EFFECT_DAMAGE = {
    StatusEffect.VERBRENNUNG: 5,
    StatusEffect.GIFT: 8,
    StatusEffect.BLUTUNG: 3,
    StatusEffect.REGENERATION: -10,  # Negativ = Heilung
}