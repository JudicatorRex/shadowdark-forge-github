from __future__ import annotations

import base64
import hashlib
import html
import json
import random
import re
import sqlite3
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Iterable

import streamlit as st
from pypdf import PdfReader


APP_TITLE = "Shadowdark Forge"
DB_PATH = Path("shadowdark_forge.sqlite3")
EXPORT_DIR = Path("exports")
MONSTER_NAMING_LEXICON_PATH = Path("monster_naming_lexicon.json")
MONSTER_TRAINING_DATA_PATH = Path("Monster training data.json")
COMBAT_ROLES_PATH = Path("Combat Roles.txt")
FOUNDRY_ITEM_TYPES_PATH = Path("Typesofitems.json")
FOUNDRY_PROPERTIES_PATH = Path("Properties.Json")
FOUNDRY_WEAPON_BASES_PATH = Path("Weaponbase.json")
FOUNDRY_SPELLS_PATH = Path(r"C:\Users\CFVan\Downloads\Spells.Json")
FOUNDRY_ARMOR_BASE_PATHS = [
    Path(r"C:\Users\CFVan\Downloads\fvtt-Item-shield-jCSbmvGUfHjwrm8t.json"),
    Path(r"C:\Users\CFVan\Downloads\fvtt-Item-round-shield-7YeWpegx72ofIYzi.json"),
    Path(r"C:\Users\CFVan\Downloads\fvtt-Item-plate-mail-HJeVOiZp6IDcQl8h.json"),
    Path(r"C:\Users\CFVan\Downloads\fvtt-Item-mithral-plate-mail-fVlDixovdWSy7NQp.json"),
    Path(r"C:\Users\CFVan\Downloads\fvtt-Item-mithral-chainmail-76hgiJurU8r6d6x5.json"),
    Path(r"C:\Users\CFVan\Downloads\fvtt-Item-leather-armor-pWs8d5PZ3oGlDJEw.json"),
    Path(r"C:\Users\CFVan\Downloads\fvtt-Item-chainmail-rR0Cpmpua87P9gHD.json"),
]
WEAPON_NAMING_RULES_PATH = Path("Weapon Naming Convention.Json")
WEAPON_DESCRIPTION_RULES_PATH = Path("Weapon Descriptions.json")
MAGIC_WEAPON_IDEAS_PATH = Path("Curse and Magic Items.json")
DEFAULT_PDF = Path(r"C:\Users\charl\Downloads\Shadowdark_RPG_-_V4-8 (1).pdf")
CHUNK_WORDS = 180
SNIPPET_WORDS = 28


MONSTER_ROLES = [
    "Mook",
    "Soldier",
    "Striker",
    "Tank",
    "Controller",
    "Legendary",
]

MONSTER_ROLE_PROFILES = {
    "Mook": {"ac": -1, "hp": 0.65, "attack": -1, "damage": -1, "stat": "dex", "traits": 1},
    "Soldier": {"ac": 0, "hp": 1.0, "attack": 0, "damage": 0, "stat": "str", "traits": 1},
    "Striker": {"ac": -1, "hp": 0.75, "attack": 1, "damage": 1, "stat": "dex", "traits": 1},
    "Tank": {"ac": 2, "hp": 1.45, "attack": 0, "damage": 0, "stat": "con", "traits": 1},
    "Controller": {"ac": -1, "hp": 0.8, "attack": 0, "damage": 0, "stat": "int", "traits": 2},
    "Legendary": {"ac": 2, "hp": 1.8, "attack": 1, "damage": 1, "stat": "str", "traits": 3},
}

MONSTER_TAGS = [
    "aberration",
    "beast",
    "construct",
    "dragon",
    "elemental",
    "fey",
    "fiend",
    "fungus",
    "giant",
    "humanoid",
    "ooze",
    "plant",
    "poison",
    "shadow",
    "spider",
    "undead",
]

TAG_DESCRIPTION_DETAILS = {
    "aberration": {
        "body": "asymmetrical limbs, too many joints, lamprey mouth",
        "texture": "slick, translucent, bruised-purple",
        "sound_smell": "wet clicking, sour bile",
        "movement": "folds, jerks, unfolds wrong",
        "supernatural": "nearby shadows bend incorrectly",
    },
    "beast": {
        "body": "fangs, claws, matted hide, low-slung body",
        "texture": "tawny, black-bristled, blood-matted",
        "sound_smell": "musk, growl, panting",
        "movement": "prowls, pounces, circles",
        "supernatural": "animals flee before it",
    },
    "construct": {
        "body": "plated body, rune seams, gemstone eye",
        "texture": "bronze, iron, clay, cracked stone",
        "sound_smell": "grinding gears, dust, ozone",
        "movement": "marches, pivots, lurches",
        "supernatural": "old sigils flare under damage",
    },
    "dragon": {
        "body": "horned skull, scaled chest, ember throat",
        "texture": "jewel-scaled, ash-black, molten",
        "sound_smell": "sulfur, smoke, deep rumble",
        "movement": "coils, glides, rears",
        "supernatural": "heat or frost gathers around it",
    },
    "elemental": {
        "body": "body of flame, stone, storm, water, ash",
        "texture": "glowing, glassy, molten, clouded",
        "sound_smell": "roar, crackle, hiss, thunder",
        "movement": "surges, billows, crashes",
        "supernatural": "terrain reacts to its mood",
    },
    "fey": {
        "body": "delicate face, antler crown, needle teeth",
        "texture": "moon-pale, emerald, petal-soft",
        "sound_smell": "bells, laughter, flowers over rot",
        "movement": "dances, skips, appears suddenly",
        "supernatural": "truth feels slippery nearby",
    },
    "fiend": {
        "body": "horns, barbed tail, burning eyes, talons",
        "texture": "coal-black, crimson, blistered",
        "sound_smell": "brimstone, whispers, chains",
        "movement": "stalks, lunges, vanishes in smoke",
        "supernatural": "flames dim or turn strange colors",
    },
    "fungus": {
        "body": "capped growths, spore sacs, rootlike limbs",
        "texture": "pallid, yellow, mold-green",
        "sound_smell": "mildew, rot, puffing spores",
        "movement": "shambles, blooms, pulses",
        "supernatural": "spores drift against the wind",
    },
    "giant": {
        "body": "massive hands, thick bones, boulder jaw",
        "texture": "weathered, scarred, mud-caked",
        "sound_smell": "booming breath, sweat, earth",
        "movement": "stomps, heaves, strides",
        "supernatural": "ground trembles as it moves",
    },
    "humanoid": {
        "body": "weapons, armor scraps, expressive face",
        "texture": "scarred, tattooed, filthy, ceremonial",
        "sound_smell": "muttering, breath, leather",
        "movement": "limps, charges, skulks",
        "supernatural": "carries signs of culture or ritual",
    },
    "ooze": {
        "body": "eyeless mass, engulfing folds, suspended bones",
        "texture": "glassy, tar-black, acidic, milky",
        "sound_smell": "slurp, hiss, chemical stink",
        "movement": "seeps, slides, pours",
        "supernatural": "metal pits nearby",
    },
    "plant": {
        "body": "thorn limbs, bark shell, vine hair, seed pods",
        "texture": "bark-brown, mossy, blood-red flowers",
        "sound_smell": "sap, pollen, creaking wood",
        "movement": "roots, lashes, unfurls",
        "supernatural": "flowers open when blood is spilled",
    },
    "poison": {
        "body": "swollen glands, dripping fangs, stained claws",
        "texture": "green-black, jaundiced, oily",
        "sound_smell": "bitter almonds, venom hiss",
        "movement": "strikes suddenly, recoils",
        "supernatural": "wounds discolor immediately",
    },
    "shadow": {
        "body": "hollow outline, smoke body, empty face",
        "texture": "ink-black, gray, lightless",
        "sound_smell": "silence, whispers, cold breath",
        "movement": "glides, flickers, lengthens",
        "supernatural": "torchlight weakens near it",
    },
    "spider": {
        "body": "many eyes, spinnerets, hooked legs",
        "texture": "chitinous, glossy, hairy",
        "sound_smell": "skittering, silk stretch, dry hiss",
        "movement": "climbs, drops, scuttles",
        "supernatural": "webs appear where none were before",
    },
    "undead": {
        "body": "exposed bone, sunken eyes, grave-wrappings",
        "texture": "corpse-pale, dusty, blackened",
        "sound_smell": "grave soil, rattling, dry moan",
        "movement": "staggers, crawls, floats",
        "supernatural": "breath fogs in its presence",
    },
}

ITEM_TYPES = [
    "armor",
    "curio",
    "potion",
    "relic",
    "ring",
    "Scrolls & Wands",
    "tool",
    "weapon",
    "wondrous",
]
SCROLLS_WANDS_TYPE = "Scrolls & Wands"
SCROLLS_WANDS_BASE_TYPES = ["Scroll", "Wand"]
SPELLCASTER_CLASS_IDS = {
    "Priest": "Compendium.shadowdark.classes.Item.oZWzXx1WRLg286zD",
    "Seer": "Compendium.shadowdark.classes.Item.xdjod5gPhNPIkLth",
    "Witch": "Compendium.shadowdark.classes.Item.KGnBAFiTiLHZJUND",
    "Wizard": "Compendium.shadowdark.classes.Item.035nuVkU9q2wtMPs",
}
SCROLL_QUALITY_TIERS = {
    "Poor": (1, 3),
    "Normal": (1, 2),
    "Fabulous": (2, 3),
    "Legendary": (4, 5),
}
WAND_QUALITY_TIERS = {
    "Poor": (1, 3),
    "Fabulous": (1, 2),
    "Legendary": (3, 4),
}
POOR_SPELL_CURSES = {
    1: [
        ("Arcane Backlash", "Raw magic burns through the caster, dealing 1d4 damage."),
        ("Static Charge", "The caster crackles with stray power. The next creature to touch them before their next rest takes 1 damage."),
        ("Flash of Light", "A harsh flash erupts from the item, revealing hidden creatures within near range."),
        ("Elemental Residue", "For 1 hour, the caster visibly glows, smokes, frosts over, sparks, or sheds harmless ash."),
        ("Crooked Syllable", "For 1d4 rounds, the caster's voice echoes at the wrong time. They cannot speak quietly or remain unnoticed while speaking."),
        ("Sour Magic", "All mundane food and drink carried by the caster spoils immediately."),
    ],
    2: [
        ("Spell Echo", "At the start of the caster's next turn, the spell casts itself again at a random valid target."),
        ("Wild Targeting", "The spell ignores the chosen target and affects a random valid creature within near range."),
        ("Mana Leak", "Until the caster completes a rest, they cannot activate magic items."),
        ("Arcane Noise", "A thunderous crack rings out to far distance, likely alerting nearby creatures."),
        ("Dimensional Slip", "The caster teleports 1d6 squares in a random direction. If the space is unsafe, they land in the nearest open space."),
        ("Hungry Rune", "The caster must immediately destroy or abandon one carried item. If they cannot or refuse, they take 1d6 damage."),
    ],
    3: [
        ("Reverse Effect", "The magic twists its intent. A beneficial spell targets an enemy if possible; a harmful spell targets an ally if possible."),
        ("Spell Drain", "The item spends 1 additional charge. If it is a scroll or has no charges left, it is consumed."),
        ("Temporal Stutter", "The caster slips out of rhythm with time and loses their next action."),
        ("Arcane Sickness", "For 1 hour, the caster has disadvantage on spellcasting checks."),
        ("Summoning Error", "A small extraplanar nuisance appears and follows the caster until their next rest, making stealth impossible while it remains nearby."),
        ("Magic Inversion", "The item warps. The GM replaces its spell with another spell of the same tier."),
        ("Drain Vitality", "The caster loses 1 point of Strength until their next rest."),
        ("Ruptured Conduit", "The item explodes and is destroyed. All creatures within close range take 1d6 damage."),
        (
            "Arcane Corruption",
            "Until their next rest, the caster gains a visible magical mutation such as glowing eyes, floating hair, smoking footprints, a spectral voice, or a flickering shadow.",
        ),
        ("Soul Soot", "Until their next rest, the caster's shadow moves a heartbeat late. They have disadvantage on checks to hide, disguise themself, or pass unnoticed in bright light."),
    ],
}
POTION_UNIDENTIFIED_TRAITS = [
    ("Spicy Potion", "The liquid smells sharply spicy and warms the glass."),
    ("Spider Potion", "A pickled spider curls inside the murky liquid."),
    ("Bubbling Potion", "The liquid bubbles from within even when left still."),
    ("Clear Potion", "The liquid is clear as water, with only a faint shimmer at the edges."),
    ("Green Potion", "Green fumes drift from the stopper whenever it is loosened."),
    ("Purple Potion", "Purple streaks coil through the liquid like smoke in glass."),
    ("Deep Blue Potion", "The liquid is deep blue and nearly black where the light thins."),
    ("Starry Potion", "Tiny stars and moons drift lazily in the liquid."),
    ("Flame-Touched Potion", "Tiny flames dance across the surface without heating the bottle."),
    ("Citrus Potion", "A bright citrus smell leaks through the cork."),
    ("Golden Potion", "Gold flakes turn slowly in the liquid."),
    ("Floral Potion", "The bottle smells of crushed flowers and rainwater."),
    ("Sulfurous Potion", "A sulfurous stink clings to the neck of the bottle."),
    ("Vortex Potion", "The liquid turns in a slow, silent vortex."),
    ("Skullmarked Potion", "A small skull is painted on the bottle in flaking ink."),
    ("Fizzy Potion", "The liquid fizzes softly against the glass."),
    ("Whistling Potion", "A quiet whistle comes from the cork."),
    ("Warm Potion", "The bottle is warm to the touch."),
    ("Chilly Potion", "Frost gathers near the stopper and the glass feels chilly."),
    ("Rattling Potion", "The bottle rattles and shakes when carried."),
    ("Molar Potion", "A large molar bumps against the inside of the glass."),
    ("Blood Red Potion", "The liquid is blood red and clings thickly to the sides."),
    ("Eyeball Potion", "An eyeball turns slowly inside the pink liquid."),
    ("Starburst Potion", "Pink starbursts flash in the liquid when it is shaken."),
]
POTION_BENEFITS = [
    {"name": "Potion of Fire Immunity", "text": "The drinker is immune to fire damage for 5 rounds."},
    {"name": "Potion of Cold Immunity", "text": "The drinker is immune to cold damage for 5 rounds."},
    {"name": "Potion of Lightning Immunity", "text": "The drinker is immune to electricity damage for 5 rounds."},
    {"name": "Potion of Poison Immunity", "text": "The drinker is immune to poison damage and poison effects for 5 rounds."},
    {"name": "Healing Potion", "text": "Heals for 1d4.", "healing": "1d4"},
    {"name": "Greater Healing Potion", "text": "Heals for 2d6.", "healing": "2d6"},
    {"name": "Superior Healing Potion", "text": "Heals for 3d8.", "healing": "3d8"},
    {"name": "Supreme Healing Potion", "text": "Heals for 4d10.", "healing": "4d10"},
    {"name": "Potion of Mind Reading", "text": "For 1 hour, the drinker can read the surface thoughts of all creatures within near range."},
    {"name": "Potion of Flight", "text": "For 5 rounds, the drinker can fly a near distance on their turn."},
    {"name": "Potion of Speed", "text": "For 5 rounds, the drinker can move far on their turn and still take an action."},
    {"name": "Potion of Invisibility", "text": "The drinker becomes invisible for 5 rounds or until they attack or cast a spell."},
    {"name": "Potion of the Deep", "text": "For 1 hour, the drinker can breathe underwater and knows the Merran language."},
    {"name": "Potion of Giant Strength", "text": "For 5 rounds, the drinker's Strength becomes 18 (+4)."},
    {"name": "Potion of Cat's Grace", "text": "For 5 rounds, the drinker's Dexterity becomes 18 (+4)."},
    {"name": "Potion of Iron Vigor", "text": "For 5 rounds, the drinker's Constitution becomes 18 (+4)."},
    {"name": "Potion of Brilliant Thought", "text": "For 5 rounds, the drinker's Intelligence becomes 18 (+4)."},
    {"name": "Potion of Clear Sight", "text": "For 5 rounds, the drinker's Wisdom becomes 18 (+4)."},
    {"name": "Potion of Silver Tongue", "text": "For 5 rounds, the drinker's Charisma becomes 18 (+4)."},
    {"name": "Potion of Violet Vapor", "text": "The drinker turns into purple, flying gas for 5 rounds."},
    {"name": "Potion of Cleansing", "text": "The drinker is cured of one disease or affliction affecting them."},
    {"name": "Potion of Animal Speech", "text": "For 1 hour, the drinker can speak to and understand animals."},
    {"name": "Potion of Invulnerability", "text": "The drinker is immune to all damage for 5 rounds."},
    {"name": "Potion of Spider Climb", "text": "For 1 hour, the drinker can climb sheer surfaces as easily as walking."},
    {"name": "Potion of Night Eyes", "text": "For 1 hour, the drinker can see in total darkness as if it were torchlight."},
]
POTION_CURSES = [
    "The drinker has disadvantage on CON checks for 1 hour.",
    "The drinker becomes loudly hiccuping and cannot move silently for 1 hour.",
    "The potion also deals 1d4 damage as it burns going down.",
    "The drinker's skin changes color until their next rest.",
    "The drinker is afraid of open flames until their next rest.",
    "The drinker shrinks by half for 5 rounds.",
    "The drinker grows painfully bright and sheds near-range light for 1 hour.",
    "The drinker cannot speak above a whisper until their next rest.",
    "The drinker attracts insects, bats, or crawling things for 1 hour.",
    "The drinker must pass a DC 12 WIS check or immediately drink another potion they can reach.",
    "The drinker becomes clumsy and has disadvantage on DEX checks for 5 rounds.",
    "The potion's benefit affects a random nearby creature instead of the drinker.",
    "The drinker must pass a DC 15 WIS check or attack the nearest creature for 3 rounds.",
    "The drinker turns into a 1 HP newt for 3 rounds.",
    "One random stat becomes 3 (-4) for 1 hour.",
    "The drinker must pass a DC 15 CON check or take 2d10 damage.",
    "The drinker forgets all languages they know for 1 hour.",
    "The drinker shrinks to half size and has disadvantage on attacks for 5 rounds.",
    "The drinker must sing at the top of their lungs for 3 rounds.",
    "For 1 hour, the drinker becomes magnetic to all metal within near range.",
    "For 1 hour, the drinker is compelled to jump into any pit they can see.",
    "The drinker must pass a DC 15 CON check or go blind for 5 rounds.",
    "For 1 hour, the drinker becomes the center of an antimagic shell spell.",
    "Two of the drinker's limbs petrify for 5 rounds. Roll 1d4: 1-2 arms, 3-4 legs.",
]

ITEM_CREATOR_EXCLUDED_FOUNDRY_TYPES = {
    "Ancestry",
    "Background",
    "Boon",
    "Class",
    "Class Ability",
    "Deity",
    "Effect",
    "Language",
    "Patron",
    "Property",
    "Spell",
    "Scroll",
    "Talent",
    "Wand",
    "base",
    "NPC Attack",
    "NPC Special Attack",
    "NPC Spell",
    "NPC Feature",
}
WEAPON_EXCLUDED_PROPERTIES = {"sundering"}
ARMOR_BASE_PROPERTY_RULES = {
    "plate mail": {
        "labels": ["Disadvantage/Stealth", "No Swim"],
        "refs": [
            "Compendium.shadowdark.properties.Item.WhfSBiji8VG1mMzV",
            "Compendium.shadowdark.properties.Item.kBLs47xhX1snaDGA",
        ],
    },
    "chainmail": {
        "labels": ["Disadvantage/Stealth", "Disadvantage/Swim"],
        "refs": [
            "Compendium.shadowdark.properties.Item.WhfSBiji8VG1mMzV",
            "Compendium.shadowdark.properties.Item.F4wv0ycualMPaoco",
        ],
    },
}

ITEM_QUALITIES = ["Poor", "Normal", "Fabulous", "Legendary"]
POTION_QUALITIES = ["Stable", "Unstable"]
ITEM_QUALITY_PRICE_RANGES = {
    "Poor": (8, 16),
    "Normal": (24, 40),
    "Fabulous": (80, 160),
    "Legendary": (250, 500),
}
TREASURE_QUALITY_RULES = {
    "Poor": {
        "descriptors": ["Bent", "Muddy", "Cracked", "Dusty", "Chipped", "Scuffed", "Simple"],
        "value": (1, 40),
    },
    "Normal": {
        "descriptors": ["Fine", "Polished", "Ceremonial", "Ancient", "Rare", "Dwarven", "Elven"],
        "value": (40, 80),
    },
    "Fabulous": {
        "descriptors": ["Radiant", "Gilded", "Glittering", "Life-Sized", "Giant", "Intricate"],
        "value": (80, 200),
    },
    "Legendary": {
        "descriptors": ["Flawless", "Dazzling", "Unique", "Lost", "Ancient", "Royal", "Sacred"],
        "value": (250, 700),
    },
}
TREASURE_CATEGORIES = {
    "Coins": {
        "objects": ["pouch of copper coins", "moldy wooden coin box", "oak lockbox of silver", "small chest of gold"],
        "materials": ["copper", "silver", "gold"],
        "details": ["dark finger oils", "old mint marks", "frayed drawstrings", "a cracked brass latch"],
        "origins": ["borderland trade", "a forgotten tax caravan", "a buried strongbox", "a ruined counting house"],
        "value": (1, 250),
    },
    "Gemstones": {
        "objects": ["emerald chip", "sapphire fragment", "ruby", "diamond", "black pearl", "opal"],
        "materials": ["emerald", "sapphire", "ruby", "diamond", "pearl", "opal"],
        "details": ["a smoky inner flaw", "a cold gleam", "knife-cut facets", "a luminous sheen"],
        "origins": ["deep dwarven mines", "ancient riverbeds", "a noble jeweler's hand", "a monster-haunted cavern"],
        "value": (10, 720),
    },
    "Jewelry": {
        "objects": ["scarab pin", "necklace", "circlet", "ring", "pendant", "torc", "locket"],
        "materials": ["gold", "silver", "mithral", "ivory", "jade"],
        "details": ["pearl studs", "ruby chips", "emerald inlays", "sapphire settings"],
        "origins": ["lost human courts", "elven workshops", "dwarven vault-smiths", "a funerary treasure hoard"],
        "value": (10, 360),
    },
    "Art Objects": {
        "objects": ["golden bowl", "ancient vase", "oil painting", "tapestry", "stained glass panel", "sculpture", "statue"],
        "materials": ["gold leaf", "painted clay", "dyed wool", "colored glass", "marble", "bronze"],
        "details": ["saints in procession", "coiling dragons", "crowned kings", "angels and demons", "mythic beasts"],
        "origins": ["a temple atelier", "a fallen palace", "an old royal commission", "a city swallowed by war"],
        "value": (15, 360),
    },
    "Religious Relics": {
        "objects": ["holy symbol", "censer", "idol figure", "bundle of sacred candles", "shrine bell", "votive plaque"],
        "materials": ["silver", "bronze", "ivory", "jade", "gold"],
        "details": ["Madeera's sunburst", "Ramlaat's stern sigil", "Gede's funerary marks", "Memnon's flame", "Shune's smiling mask"],
        "origins": ["pilgrim shrines", "a sealed reliquary", "a roadside chapel", "a cult strongroom"],
        "value": (50, 840),
    },
    "Luxury Goods": {
        "objects": ["silk robes", "silk slippers", "spidersilk cloak", "ivory dice", "bestiary", "masterwork lyre", "game pieces"],
        "materials": ["silk", "spidersilk", "ivory", "vellum", "polished wood", "silver"],
        "details": ["careful stitching", "tiny carved faces", "dyed threadwork", "gilded page edges"],
        "origins": ["merchant princes", "elven clothiers", "courtly workshops", "a vanished noble house"],
        "value": (20, 250),
    },
    "Curiosities": {
        "objects": ["meteorite fragment", "amber-preserved creature", "clockwork toy", "strange egg", "taxidermied beast", "exotic monster part"],
        "materials": ["iron stone", "amber", "brass", "shell", "preserved hide", "bone"],
        "details": ["unnatural weight", "frozen motion", "minute gears", "odd speckling", "careful taxidermy"],
        "origins": ["monster-haunted wilderness", "a traveling collector", "a ruined observatory", "a forbidden cabinet"],
        "value": (25, 360),
    },
    "Monster Components": {
        "objects": ["dragon scale", "unicorn horn", "griffon egg", "cockatrice egg", "basilisk egg", "minotaur hoof", "wyvern specimen"],
        "materials": ["scale", "horn", "shell", "hoof", "preserved flesh", "bone"],
        "details": ["old alchemical scoring", "a musky smell", "careful wrapping", "a faint natural iridescence"],
        "origins": ["dangerous hunts", "a ranger's cache", "an alchemist's commission", "a lair picked clean"],
        "value": (25, 120),
    },
}
TREASURE_SIZE_RULES = {
    "small": {"count": (1, 2), "quality_shift": -1, "magic_bonus": -10},
    "medium": {"count": (2, 4), "quality_shift": 0, "magic_bonus": 0},
    "large": {"count": (4, 7), "quality_shift": 0, "magic_bonus": 6},
    "hoard": {"count": (8, 12), "quality_shift": 0, "magic_bonus": 10},
}
TREASURE_DANGER_RULES = {
    "safe": {"quality_shift": -1, "magic_bonus": -8, "curse_chance": 0.02},
    "normal": {"quality_shift": 0, "magic_bonus": 0, "curse_chance": 0.06},
    "dangerous": {"quality_shift": 0, "magic_bonus": 6, "curse_chance": 0.12},
    "deadly": {"quality_shift": 0, "magic_bonus": 10, "curse_chance": 0.2},
}
TREASURE_CATEGORY_TABLE = {
    "basic": {"item_type": "Basic", "base_weight": 100, "level_sensitivity": 0.0},
    "weapon": {"item_type": "Weapon", "base_weight": 28, "level_sensitivity": 0.25},
    "potion": {"item_type": "Potion", "base_weight": 22, "level_sensitivity": 0.35},
    "scroll": {"item_type": SCROLLS_WANDS_TYPE, "base_weight": 10, "level_sensitivity": 0.65, "scroll_wand_base": "Scroll"},
    "wand": {"item_type": SCROLLS_WANDS_TYPE, "base_weight": 4, "level_sensitivity": 0.8, "scroll_wand_base": "Wand"},
    "armor": {"item_type": "Armor", "base_weight": 3, "level_sensitivity": 0.5},
}
TREASURE_LEVEL_BANDS = [
    {"max_level": 1, "magic_bonus": -20, "quality": {"Poor": 48, "Normal": 50, "Fabulous": 2, "Legendary": 0}},
    {"max_level": 3, "magic_bonus": 0, "quality": {"Poor": 32, "Normal": 65, "Fabulous": 3, "Legendary": 0}},
    {"max_level": 6, "magic_bonus": 22, "quality": {"Poor": 22, "Normal": 68, "Fabulous": 10, "Legendary": 0}},
    {"max_level": 9, "magic_bonus": 45, "quality": {"Poor": 14, "Normal": 68, "Fabulous": 17, "Legendary": 1}},
    {"max_level": 10, "magic_bonus": 55, "quality": {"Poor": 10, "Normal": 69, "Fabulous": 20, "Legendary": 1}},
    {"max_level": 99, "magic_bonus": 55, "quality": {"Poor": 10, "Normal": 69, "Fabulous": 20, "Legendary": 1}},
]
TREASURE_LOCALE_RULES = {
    "forest": {
        "prompt_terms": [
            "forest",
            "natural",
            "wooden",
            "herbal",
            "animal",
            "druidic",
            "poison",
            "healing",
            "camouflage",
            "thorn",
            "vine",
            "moonlight",
            "old ruin",
        ],
        "category_multipliers": {"basic": 1.25, "potion": 1.35, "scroll": 1.05, "wand": 0.9, "armor": 0.8},
        "treasure_categories": {
            "Monster Components": 1.65,
            "Curiosities": 1.45,
            "Luxury Goods": 1.2,
            "Religious Relics": 1.1,
            "Coins": 0.75,
            "Art Objects": 0.75,
        },
        "potion_names": [
            "Healing Potion",
            "Potion of Poison Immunity",
            "Potion of Animal Speech",
            "Potion of Spider Climb",
            "Potion of Night Eyes",
            "Potion of Cleansing",
        ],
        "avoid_terms": ["fire", "lava", "infernal", "desert", "ocean", "urban"],
    },
    "dungeon": {
        "prompt_terms": ["dungeon", "ancient", "cursed", "stone", "bone", "shadow", "undead", "lost civilization", "trap", "relic"],
        "category_multipliers": {"basic": 1.05, "scroll": 1.15, "wand": 1.1, "armor": 1.1, "weapon": 1.1},
        "treasure_categories": {"Religious Relics": 1.45, "Art Objects": 1.25, "Coins": 1.15, "Jewelry": 1.15},
    },
    "swamp": {
        "prompt_terms": ["swamp", "rot", "poison", "disease", "insects", "murk", "decay", "bog iron", "leeches", "drowned"],
        "category_multipliers": {"basic": 1.15, "potion": 1.35, "armor": 0.8, "weapon": 0.9},
        "treasure_categories": {"Monster Components": 1.6, "Curiosities": 1.4, "Gemstones": 0.85, "Art Objects": 0.75},
        "potion_names": ["Potion of Poison Immunity", "Potion of Cleansing", "Potion of Spider Climb", "Potion of Night Eyes"],
    },
    "mountain": {
        "prompt_terms": ["mountain", "stone", "ice", "wind", "giants", "dwarves", "ore", "crystals", "ancient vault"],
        "category_multipliers": {"basic": 1.05, "armor": 1.25, "weapon": 1.2, "potion": 0.85},
        "treasure_categories": {"Gemstones": 1.6, "Coins": 1.25, "Jewelry": 1.2, "Monster Components": 1.15},
        "potion_names": ["Potion of Cold Immunity", "Potion of Giant Strength", "Potion of Iron Vigor"],
    },
    "urban": {
        "prompt_terms": ["urban", "jewelry", "coins", "documents", "tools", "trade goods", "noble", "stolen goods", "crafted magic"],
        "category_multipliers": {"basic": 1.35, "curio": 1.3, "potion": 0.95, "armor": 0.9, "weapon": 0.9},
        "treasure_categories": {
            "Jewelry": 1.6,
            "Coins": 1.5,
            "Luxury Goods": 1.45,
            "Art Objects": 1.3,
            "Monster Components": 0.55,
        },
    },
    "desert": {
        "prompt_terms": ["desert", "sun-bleached", "sand", "glass", "salt", "mirage", "scarab", "nomad", "buried tomb"],
        "category_multipliers": {"basic": 1.2, "weapon": 1.05, "potion": 1.1, "scroll": 0.95, "wand": 0.8, "armor": 0.75},
        "treasure_categories": {
            "Gemstones": 1.35,
            "Jewelry": 1.3,
            "Religious Relics": 1.2,
            "Coins": 1.15,
            "Monster Components": 0.8,
            "Luxury Goods": 0.75,
        },
        "potion_names": ["Potion of Fire Immunity", "Potion of Clear Sight", "Potion of Giant Strength"],
        "avoid_terms": ["ocean", "swamp", "ice", "forest"],
    },
    "coast": {
        "prompt_terms": ["coast", "salt", "pearl", "coral", "shipwreck", "tide", "storm", "smugglers", "drowned"],
        "category_multipliers": {"basic": 1.25, "weapon": 1.05, "potion": 1.1, "scroll": 0.95, "wand": 0.85, "armor": 0.75},
        "treasure_categories": {
            "Coins": 1.35,
            "Gemstones": 1.25,
            "Jewelry": 1.2,
            "Luxury Goods": 1.15,
            "Art Objects": 0.85,
            "Religious Relics": 0.85,
        },
        "potion_names": ["Potion of the Deep", "Potion of Cold Immunity", "Potion of Cleansing"],
        "avoid_terms": ["desert", "lava", "infernal"],
    },
    "arctic": {
        "prompt_terms": ["arctic", "ice", "frost", "white stone", "aurora", "wolf", "seal bone", "lost expedition"],
        "category_multipliers": {"basic": 1.1, "weapon": 1.15, "potion": 1.0, "scroll": 0.9, "wand": 0.8, "armor": 1.0},
        "treasure_categories": {
            "Gemstones": 1.35,
            "Monster Components": 1.25,
            "Coins": 0.9,
            "Luxury Goods": 0.75,
            "Art Objects": 0.7,
        },
        "potion_names": ["Potion of Cold Immunity", "Potion of Iron Vigor", "Potion of Night Eyes"],
        "avoid_terms": ["fire", "lava", "desert", "swamp"],
    },
    "cavern": {
        "prompt_terms": ["cavern", "underground", "stalactite", "fungus", "ore", "echo", "dark river", "deep vault"],
        "category_multipliers": {"basic": 1.15, "weapon": 1.15, "potion": 0.9, "scroll": 0.9, "wand": 0.85, "armor": 1.05},
        "treasure_categories": {
            "Gemstones": 1.75,
            "Coins": 1.2,
            "Monster Components": 1.2,
            "Curiosities": 1.15,
            "Luxury Goods": 0.65,
        },
        "potion_names": ["Potion of Night Eyes", "Potion of Spider Climb", "Potion of Iron Vigor"],
        "avoid_terms": ["urban", "ocean", "desert"],
    },
    "crypt": {
        "prompt_terms": ["crypt", "grave", "bone", "funerary", "undead", "dust", "sealed tomb", "ancestor", "mourning"],
        "category_multipliers": {"basic": 1.2, "weapon": 1.1, "potion": 0.85, "scroll": 1.2, "wand": 0.95, "armor": 1.05},
        "treasure_categories": {
            "Religious Relics": 1.75,
            "Jewelry": 1.3,
            "Coins": 1.25,
            "Art Objects": 1.15,
            "Monster Components": 0.85,
            "Luxury Goods": 0.75,
        },
        "potion_names": ["Potion of Cleansing", "Potion of Night Eyes", "Potion of Poison Immunity"],
        "avoid_terms": ["fresh", "urban", "ocean"],
    },
    "temple": {
        "prompt_terms": ["temple", "holy", "votive", "incense", "pilgrim", "idol", "altar", "blessing", "heresy"],
        "category_multipliers": {"basic": 1.25, "weapon": 0.85, "potion": 1.05, "scroll": 1.25, "wand": 0.9, "armor": 0.85},
        "treasure_categories": {
            "Religious Relics": 2.0,
            "Art Objects": 1.35,
            "Coins": 1.2,
            "Jewelry": 1.15,
            "Monster Components": 0.55,
        },
        "potion_names": ["Healing Potion", "Potion of Cleansing", "Potion of Clear Sight"],
        "avoid_terms": ["profane", "swamp", "urban"],
    },
    "battlefield": {
        "prompt_terms": ["battlefield", "mud", "banner", "broken spear", "blood", "siege", "war chest", "fallen knight"],
        "category_multipliers": {"basic": 1.0, "weapon": 1.7, "potion": 0.85, "scroll": 0.75, "wand": 0.55, "armor": 1.35},
        "treasure_categories": {
            "Coins": 1.25,
            "Jewelry": 1.05,
            "Religious Relics": 1.0,
            "Monster Components": 0.8,
            "Luxury Goods": 0.65,
            "Art Objects": 0.65,
        },
        "potion_names": ["Healing Potion", "Potion of Giant Strength", "Potion of Iron Vigor"],
        "avoid_terms": ["courtly", "ocean", "fey"],
    },
    "feywild": {
        "prompt_terms": ["fey", "moonlit", "thorn", "silver leaf", "glamour", "mushroom ring", "dream", "bargain", "enchanted"],
        "category_multipliers": {"basic": 1.2, "weapon": 0.85, "potion": 1.35, "scroll": 1.15, "wand": 1.15, "armor": 0.7},
        "treasure_categories": {
            "Curiosities": 1.6,
            "Luxury Goods": 1.35,
            "Jewelry": 1.25,
            "Monster Components": 1.15,
            "Coins": 0.7,
            "Art Objects": 0.85,
        },
        "potion_names": ["Potion of Animal Speech", "Potion of Cat's Grace", "Potion of Violet Vapor", "Potion of Invisibility"],
        "avoid_terms": ["infernal", "urban", "lava"],
    },
}
WEAPON_DICE = ["d4", "d6", "d8", "d10", "d12"]
VALUABLE_MATERIALS = [
    "silver",
    "cold iron",
    "black steel",
    "moonstone-inlaid",
    "dragonbone",
    "star-metal",
]
NORMAL_WEAPON_NAME_MODIFIERS = [
    "Plain",
    "Iron",
    "Oiled",
    "Serviceable",
    "Well-Balanced",
    "Soldier's",
    "Guard's",
    "Travel-Worn",
]
NORMAL_ARMOR_NAME_MODIFIERS = [
    "Plain",
    "Oiled",
    "Serviceable",
    "Well-Fitted",
    "Guard's",
    "Soldier's",
    "Travel-Worn",
]
ARMOR_FEATURES = [
    "a demonic horned face",
    "an oak leaf motif",
    "rows of shark teeth",
    "overlapping dragon scales",
    "bone and metal spikes",
    "faint arcane runes",
    "turtle shell plating",
    "scorpion chitin plates",
    "gilded metalwork",
    "scorched edges and a burned smell",
    "pearl-white fish scales",
    "thin lines of weeping blood",
    "clusters of pale fungi",
    "a distant sound like surf",
    "set crystals",
    "draped holy symbols",
    "slow beads of tree sap",
    "blurry, indistinct edges",
    "a large golden cat eye",
    "a crust of lasting frost",
]
ARMOR_BENEFITS = [
    "Once per day, the wearer may deflect a ranged attack that would hit them.",
    "Checks to stabilize the wearer are easy (DC 9).",
    "The wearer cannot be knocked prone while conscious.",
    "Undetected creatures do not gain advantage to attack the wearer.",
    "The wearer knows Diabolic and ignores harm from mundane fire, lava, and magma.",
    "The wearer is immune to the curse of one item they choose.",
    "Once per day, the wearer gains advantage on all attacks for 3 rounds.",
    "The wearer gains a +4 bonus to death timers.",
    "After suffering a poison's effects once, the wearer becomes immune to that poison.",
    "The wearer knows Celestial and can fly for 3 rounds once per day.",
    "Critical hits against the wearer are treated as normal hits.",
    "The wearer ignores damage of 3 points or less.",
    "Once per day, the wearer may turn a failed STR or CON check into a success.",
    "The wearer can stand firm against a shove, charge, or forced movement once per combat.",
    "The first time each day the wearer would fall to 0 HP, they remain at 1 HP instead.",
    "The wearer gains advantage on checks to resist fear, pain, or exhaustion.",
]
ARMOR_CURSES = [
    "The wearer takes 2d10 damage if they remove this armor.",
    "The party cannot add CHA bonuses to reaction checks while the armor is worn.",
    "Mounts fear the wearer and will not allow them to ride.",
    "On the first round of combat, the wearer must pass a DC 15 WIS check or attack the nearest creature.",
    "The wearer takes double damage from blunt or bludgeoning weapons.",
    "The armor uses 5 gear slots and is extremely loud and clunky.",
    "Ranged attacks against the wearer have advantage.",
    "A natural 1 attack roll against the wearer is treated as a critical hit.",
    "Beneficial spells that target the wearer are hard to cast (DC 15).",
    "The wearer has disadvantage on Dexterity checks.",
    "Each NPC ally has a secret 1-in-6 chance to betray the wearer when danger peaks.",
    "The wearer takes double damage from silvered weapons.",
    "The armor cannot be hidden, polished, or disguised; it always draws attention.",
    "The wearer cannot willingly retreat from the first enemy who wounds them each combat.",
    "Food spoils and water tastes brackish after a day in the wearer's pack.",
    "The wearer has disadvantage on checks to sneak, climb, or swim unless the armor is removed.",
]
WEAPON_SPECIAL_EFFECTS = [
    "On a critical hit, it reveals a weakness, fear, or hidden mark on the target.",
    "Once per combat, it deals +1 damage when used from darkness or surprise.",
    "It counts as magical against spirits, undead, and creatures of shadow.",
    "When it drops a foe to 0 HP, the bearer may move close without provoking danger.",
]
D20_BUTTON_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96">
  <rect width="96" height="96" rx="12" fill="#f7f3ea"/>
  <path d="M48 6 88 30 80 74 48 92 16 74 8 30Z" fill="none" stroke="#111" stroke-width="4" stroke-linejoin="round"/>
  <path d="M48 6 48 92M8 30 88 30M16 74 48 30 80 74M8 30 48 92 88 30M48 6 16 74M48 6 80 74" fill="none" stroke="#111" stroke-width="3" stroke-linejoin="round"/>
  <text x="48" y="55" text-anchor="middle" font-family="Arial, sans-serif" font-size="24" font-weight="800" fill="#111">20</text>
  <text x="28" y="44" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#111" transform="rotate(-18 28 44)">2</text>
  <text x="68" y="44" text-anchor="middle" font-family="Arial, sans-serif" font-size="13" font-weight="700" fill="#111" transform="rotate(20 68 44)">14</text>
  <text x="48" y="24" text-anchor="middle" font-family="Arial, sans-serif" font-size="9" font-weight="700" fill="#111">18</text>
  <text x="49" y="78" text-anchor="middle" font-family="Arial, sans-serif" font-size="16" font-weight="800" fill="#111">8</text>
</svg>
""".strip()
D20_BUTTON_LABEL = (
    "![Roll d20](data:image/svg+xml;base64,"
    + base64.b64encode(D20_BUTTON_SVG.encode("utf-8")).decode("ascii")
    + ")"
)

MONSTER_NAME_NOUNS = [
    "aberration",
    "apparition",
    "beast",
    "construct",
    "dragon",
    "devourer",
    "elemental",
    "fey",
    "fiend",
    "fungus",
    "giant",
    "hexer",
    "horror",
    "keeper",
    "man",
    "mushroom",
    "prowler",
    "recluse",
    "shade",
    "stalker",
    "thrall",
    "warden",
]

ITEM_NAME_NOUNS = [
    "amulet",
    "bell",
    "blade",
    "bottle",
    "candle",
    "charm",
    "coin",
    "crown",
    "key",
    "mask",
    "needle",
    "sigil",
]

ITEM_TYPE_PROFILES = {
    "armor": {
        "nouns": ["hauberk", "helm", "mantle", "shield", "vest", "ward"],
        "slots": ["worn", "armor", "shield hand"],
        "effects": [
            "While worn, it grants a small edge against the first physical harm suffered each session.",
            "When the bearer would be reduced to 0 HP, it cracks and leaves them at 1 HP instead.",
            "It turns aside one mundane missile or thrown weapon, then becomes dented until repaired.",
        ],
        "drawbacks": [
            "It is noisy in absolute silence.",
            "It grows heavier in consecrated places.",
            "Repair requires an unusual material tied to its origin.",
        ],
    },
    "curio": {
        "nouns": ["bell", "charm", "coin", "eye", "key", "mask", "needle", "sigil"],
        "slots": ["carried", "pack", "held"],
        "effects": [
            "When handled in darkness, it reveals one hidden danger nearby but attracts attention.",
            "Once per session, it answers one yes-or-no question through omen, heat, or motion.",
            "It can be broken to create a brief opening, escape route, or warning sign.",
        ],
        "drawbacks": [
            "Each use leaves an obvious sign that something can follow.",
            "A rival faction recognizes it immediately.",
            "On a natural 1 while relying on it, it demands a small sacrifice.",
        ],
    },
    "potion": {
        "nouns": ["draught", "elixir", "phial", "serum", "vial", "wine"],
        "slots": ["carried", "pack"],
        "effects": [
            "Drink to gain advantage on one narrow task for 1d4 rounds.",
            "Drink to ignore one environmental hazard for 1d6 rounds.",
            "Drink to recover briefly from fear, poison, or exhaustion, but not all three.",
        ],
        "drawbacks": [
            "The aftertaste announces the drinker to nearby predators.",
            "Its benefit ends immediately in bright sunlight.",
            "After it fades, the drinker must pass a CON check or become briefly weakened.",
        ],
    },
    "relic": {
        "nouns": ["bone", "crown", "finger", "icon", "reliquary", "tooth"],
        "slots": ["carried", "worn", "held"],
        "effects": [
            "Once per session, invoke it to force an undead, fiend, or spirit to hesitate.",
            "It lets the bearer ask one question of a corpse, idol, or ancient place.",
            "It protects the bearer from one curse trigger, then sleeps until dawn.",
        ],
        "drawbacks": [
            "It stains dreams with old memories.",
            "Holy or profane witnesses may demand it be surrendered.",
            "It becomes inert if treated casually or sold for coin.",
        ],
    },
    "ring": {
        "nouns": ["band", "circle", "loop", "ring", "seal", "signet"],
        "slots": ["worn"],
        "effects": [
            "While worn, it grants advantage on one kind of social or stealthy approach.",
            "Twist it once to become difficult to notice until you speak or attack.",
            "It lets the bearer understand one short message in an old or monstrous tongue.",
        ],
        "drawbacks": [
            "It tightens painfully when its owner lies.",
            "It leaves a visible mark that persists after removal.",
            "It calls faintly to its prior owner.",
        ],
    },
    "scroll": {
        "nouns": ["canticle", "cipher", "edict", "page", "scroll", "wand", "writ"],
        "slots": ["carried", "pack", "held"],
        "effects": [
            "Read aloud to create a brief ward, omen, or magical pressure in the room.",
            "Read to learn the nearest source of danger, treasure, or escape.",
            "Read to impose a DC 12 check on one creature that can hear the words.",
        ],
        "drawbacks": [
            "The ink vanishes after use.",
            "A wrong word invites a minor magical complication.",
            "The reader's voice cannot drop below a whisper for 1d6 rounds.",
        ],
    },
    "tool": {
        "nouns": ["awl", "chalk", "hook", "lens", "rod", "wire"],
        "slots": ["carried", "pack", "held"],
        "effects": [
            "It grants advantage on one precise exploration task tied to its form.",
            "It reveals weak points in locks, stone, traps, or bindings.",
            "It completes one delicate task silently if the bearer has enough time.",
        ],
        "drawbacks": [
            "It breaks on a natural 1 unless repaired.",
            "It leaves distinctive marks.",
            "It refuses to work for anyone who stole it directly.",
        ],
    },
    "weapon": {
        "nouns": ["axe", "blade", "dagger", "mace", "spear", "sword"],
        "slots": ["weapon hand", "carried"],
        "effects": [
            "On a critical hit, it reveals a weakness, fear, or hidden mark on the target.",
            "Once per combat, it may deal +1 damage after the bearer moves from darkness.",
            "It counts as magical against spirits, undead, and creatures of shadow.",
        ],
        "drawbacks": [
            "It hungers for a visible trophy from worthy foes.",
            "It rings softly near old blood.",
            "It becomes cold and heavy when drawn for mercy.",
        ],
    },
    "wondrous": {
        "nouns": ["cage", "lantern", "mirror", "orb", "thread", "veil"],
        "slots": ["carried", "worn", "held"],
        "effects": [
            "Once per session, it bends the immediate situation in a strange but narrow way.",
            "It opens a small supernatural opportunity that lasts only a few breaths.",
            "It lets the bearer trade a resource for a clue, escape, or impossible glimpse.",
        ],
        "drawbacks": [
            "It attracts attention from things that notice magic.",
            "It works best when the user accepts an eerie cost.",
            "Its effect always leaves behind a sign or residue.",
        ],
    },
}

WEAPON_BASES = [
    {"noun": "club", "base": "", "damage": "d4", "range": "close", "properties": []},
    {"noun": "dagger", "base": "", "damage": "d4", "range": "near", "properties": ["Finesse", "Thrown"]},
    {"noun": "mace", "base": "", "damage": "d6", "range": "close", "properties": []},
    {"noun": "spear", "base": "", "damage": "d6", "range": "near", "properties": ["Thrown"]},
    {"noun": "shortsword", "base": "", "damage": "d6", "range": "close", "properties": ["Finesse"]},
    {"noun": "longsword", "base": "", "damage": "d8", "range": "close", "properties": []},
    {"noun": "bastard sword", "base": "", "damage": "d8", "range": "close", "properties": ["Versatile"]},
    {"noun": "greatsword", "base": "", "damage": "d10", "range": "close", "properties": ["Two-Handed"]},
    {"noun": "greataxe", "base": "", "damage": "d10", "range": "close", "properties": ["Two-Handed"]},
    {"noun": "staff", "base": "", "damage": "d4", "range": "close", "properties": []},
    {"noun": "shortbow", "base": "", "damage": "d4", "range": "far", "properties": ["Two-Handed"]},
    {"noun": "longbow", "base": "", "damage": "d6", "range": "far", "properties": ["Two-Handed"]},
]

MOODS = [
    "ashen",
    "bone",
    "candlelit",
    "gloaming",
    "grave",
    "iron",
    "lantern",
    "mire",
    "moon",
    "salt",
    "thorn",
    "withered",
]

NOUNS = [
    "acolyte",
    "basilisk",
    "crown",
    "knife",
    "lantern",
    "marauder",
    "oracle",
    "pilgrim",
    "reaver",
    "sentinel",
    "shroud",
    "wight",
]


@dataclass
class SourceRef:
    document: str
    page: int
    summary: str


@dataclass
class Monster:
    kind: str = "monster"
    name: str = ""
    level: int = 1
    role: str = "skirmisher"
    alignment: str = "N"
    ac: int = 12
    hp: int = 5
    mv: str = "near"
    stats: dict[str, int] = field(default_factory=dict)
    attacks: list[str] = field(default_factory=list)
    traits: list[str] = field(default_factory=list)
    morale: int = 7
    description: str = ""
    source_refs: list[dict] = field(default_factory=list)
    foundry: dict = field(default_factory=dict)


@dataclass
class Item:
    kind: str = "item"
    name: str = ""
    item_type: str = "curio"
    quality: str = "Normal"
    rarity: str = "Normal"
    description: str = ""
    slot: str = "carried"
    price_gp: int = 50
    charges: int = 0
    activation: str = "action"
    duration: str = "instant"
    recharge: str = "none"
    damage: str = ""
    two_handed_damage: str = ""
    range: str = ""
    base_weapon: str = ""
    base_armor: str = ""
    armor_ac_base: int = 0
    armor_ac_modifier: int = 0
    armor_ac_attribute: str = ""
    armor_img: str = ""
    armor_export_properties: list[str] = field(default_factory=list)
    slots_used: int = 1
    material: str = ""
    attack_bonus: int = 0
    damage_bonus: int = 0
    special_effect: str = ""
    weapon_img: str = ""
    properties: list[str] = field(default_factory=list)
    treasure_category: str = ""
    currency: str = "gp"
    scroll_wand_kind: str = ""
    spell_name: str = ""
    spell_class: list[str] = field(default_factory=list)
    spell_tier: int = 0
    spell_img: str = ""
    spell_duration: dict = field(default_factory=dict)
    spell_range: str = ""
    wand_uses: int = 0
    placeholder: bool = False
    unidentified_name: str = ""
    unidentified_description: str = ""
    potion_healing: str = ""
    effect: str = ""
    drawback: str = ""
    source_refs: list[dict] = field(default_factory=list)
    foundry: dict = field(default_factory=dict)


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY,
                path TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                file_hash TEXT NOT NULL,
                indexed_at REAL NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE VIRTUAL TABLE IF NOT EXISTS pdf_chunks USING fts5(
                document_id UNINDEXED,
                document_title UNINDEXED,
                page UNINDEXED,
                chunk_index UNINDEXED,
                text
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS creations (
                id INTEGER PRIMARY KEY,
                kind TEXT NOT NULL,
                name TEXT NOT NULL,
                payload TEXT NOT NULL,
                created_at REAL NOT NULL,
                updated_at REAL NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS house_rules (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at REAL NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS random_tables (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE,
                entries TEXT NOT NULL,
                created_at REAL NOT NULL
            )
            """
        )


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def strip_html(value: str) -> str:
    return clean_text(re.sub(r"<[^>]+>", " ", value or ""))


def chunk_words(text: str, chunk_size: int = CHUNK_WORDS) -> Iterable[str]:
    words = text.split()
    for start in range(0, len(words), chunk_size):
        chunk = " ".join(words[start : start + chunk_size]).strip()
        if chunk:
            yield chunk


def index_pdf(path: Path) -> tuple[int, str]:
    if not path.exists():
        raise FileNotFoundError(path)

    title = path.stem
    digest = file_hash(path)
    reader = PdfReader(str(path))

    with connect() as conn:
        existing = conn.execute(
            "SELECT id, file_hash FROM documents WHERE path = ?", (str(path),)
        ).fetchone()
        if existing and existing["file_hash"] == digest:
            count = conn.execute(
                "SELECT COUNT(*) AS c FROM pdf_chunks WHERE document_id = ?",
                (existing["id"],),
            ).fetchone()["c"]
            return count, "Already indexed"

        if existing:
            document_id = existing["id"]
            conn.execute("DELETE FROM pdf_chunks WHERE document_id = ?", (document_id,))
            conn.execute(
                "UPDATE documents SET title = ?, file_hash = ?, indexed_at = ? WHERE id = ?",
                (title, digest, time.time(), document_id),
            )
        else:
            cur = conn.execute(
                "INSERT INTO documents(path, title, file_hash, indexed_at) VALUES (?, ?, ?, ?)",
                (str(path), title, digest, time.time()),
            )
            document_id = cur.lastrowid

        chunk_count = 0
        for page_index, page in enumerate(reader.pages, start=1):
            page_text = clean_text(page.extract_text() or "")
            for chunk_index, chunk in enumerate(chunk_words(page_text)):
                conn.execute(
                    """
                    INSERT INTO pdf_chunks(document_id, document_title, page, chunk_index, text)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (document_id, title, page_index, chunk_index, chunk),
                )
                chunk_count += 1
        return chunk_count, "Indexed"


def search_sources(query: str, limit: int = 5) -> list[SourceRef]:
    query = sanitize_fts_query(query)
    if not query:
        return []

    with connect() as conn:
        rows = conn.execute(
            """
            SELECT document_title, page, text
            FROM pdf_chunks
            WHERE pdf_chunks MATCH ?
            ORDER BY bm25(pdf_chunks)
            LIMIT ?
            """,
            (query, limit),
        ).fetchall()

    refs = []
    for row in rows:
        summary = summarize_inspiration(row["text"])
        refs.append(SourceRef(row["document_title"], int(row["page"]), summary))
    return refs


def sanitize_fts_query(query: str) -> str:
    terms = re.findall(r"[A-Za-z0-9_'-]{3,}", query)
    return " OR ".join(dict.fromkeys(terms[:12]))


def summarize_inspiration(text: str) -> str:
    words = re.findall(r"[A-Za-z][A-Za-z'-]+", text)
    stop = {
        "the",
        "and",
        "that",
        "with",
        "from",
        "this",
        "into",
        "your",
        "have",
        "they",
        "their",
        "when",
        "there",
        "shadowdark",
    }
    keywords = []
    for word in words:
        lower = word.lower()
        if len(lower) > 4 and lower not in stop and lower not in keywords:
            keywords.append(lower)
        if len(keywords) >= 6:
            break
    if not keywords:
        return "General tonal or mechanical inspiration from this page."
    return "Inspiration keywords: " + ", ".join(keywords) + "."


def source_ref_dicts(refs: list[SourceRef]) -> list[dict]:
    return [asdict(ref) for ref in refs]


def roll_from_tables() -> list[str]:
    with connect() as conn:
        rows = conn.execute("SELECT name, entries FROM random_tables ORDER BY name").fetchall()
    picks = []
    for row in rows:
        entries = [line.strip() for line in row["entries"].splitlines() if line.strip()]
        if entries:
            picks.append(f"{row['name']}: {random.choice(entries)}")
    return picks


def house_rule_notes() -> list[str]:
    with connect() as conn:
        rows = conn.execute("SELECT title, body FROM house_rules ORDER BY id DESC LIMIT 4").fetchall()
    return [f"{row['title']}: {row['body'][:140]}" for row in rows]


def clamp(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def median_int(values: list[int], fallback: int) -> int:
    if not values:
        return fallback
    ordered = sorted(values)
    return int(round(ordered[len(ordered) // 2]))


@st.cache_data(show_spinner=False)
def load_monster_training_rows() -> list[dict]:
    if not MONSTER_TRAINING_DATA_PATH.exists():
        return []
    try:
        data = json.loads(MONSTER_TRAINING_DATA_PATH.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return []
    rows = []
    for monster in data.get("monsters", []):
        system = monster.get("system") or {}
        attributes = system.get("attributes") or {}
        abilities = system.get("abilities") or {}
        attacks = []
        special_items = []
        for item in monster.get("items", []):
            item_type = item.get("type")
            if item_type == "NPC Attack":
                item_system = item.get("system") or {}
                bonuses = item_system.get("bonuses") or {}
                damage = item_system.get("damage") or {}
                attacks.append(
                    {
                        "name": item.get("name", "Attack"),
                        "bonus": int(bonuses.get("attackBonus") or 0),
                        "damage": str(damage.get("value") or "1d4"),
                        "ranges": item_system.get("ranges") or ["close"],
                    }
                )
            elif item_type in {"NPC Feature", "NPC Special Attack", "NPC Spell"}:
                special_items.append(item.get("name", "Feature"))
        rows.append(
            {
                "name": monster.get("name", "Monster"),
                "level": int((system.get("level") or {}).get("value") or 1),
                "ac": int((attributes.get("ac") or {}).get("value") or 10),
                "hp": int((attributes.get("hp") or {}).get("max") or 1),
                "move": system.get("move") or "near",
                "stats": {
                    stat: int((abilities.get(stat) or {}).get("mod") or 0)
                    for stat in ["str", "dex", "con", "int", "wis", "cha"]
                },
                "attacks": attacks,
                "feature_count": len(special_items),
            }
        )
    return rows


@st.cache_data(show_spinner=False)
def load_monster_trait_inspirations() -> list[dict]:
    if not MONSTER_TRAINING_DATA_PATH.exists():
        return []
    try:
        data = json.loads(MONSTER_TRAINING_DATA_PATH.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return []
    inspirations = []
    for monster in data.get("monsters", []):
        system = monster.get("system") or {}
        level = int((system.get("level") or {}).get("value") or 1)
        text_blob = f"{monster.get('name', '')} {strip_html(system.get('notes', ''))}".lower()
        tags = [tag for tag in MONSTER_TAGS if tag in text_blob]
        for item in monster.get("items", []):
            if item.get("type") not in {"NPC Feature", "NPC Special Attack"}:
                continue
            desc = strip_html((item.get("system") or {}).get("description", ""))
            combined = f"{item.get('name', '')} {desc}".lower()
            if any(word in combined for word in ["immune", "impervious", "resist"]):
                pattern = "immunity"
            elif any(word in combined for word in ["breath", "line", "cube", "all enemies", "near-sized"]):
                pattern = "area"
            elif any(word in combined for word in ["held", "grab", "break free", "crush"]):
                pattern = "grab"
            elif any(word in combined for word in ["poison", "disease", "con damage", "vomit"]):
                pattern = "affliction"
            elif any(word in combined for word in ["regain", "regenerate", "heal"]):
                pattern = "regeneration"
            elif any(word in combined for word in ["dark", "light", "invisible", "blind"]):
                pattern = "darkness"
            elif any(word in combined for word in ["move", "terrain", "storm", "tree", "awaken", "speed"]):
                pattern = "terrain"
            elif any(word in combined for word in ["paralyzed", "charm", "control", "flee", "disadv"]):
                pattern = "control"
            else:
                pattern = "special"
            inspirations.append(
                {
                    "monster": monster.get("name", ""),
                    "level": level,
                    "name": item.get("name", "Trait"),
                    "description": desc,
                    "pattern": pattern,
                    "tags": tags,
                    "type": item.get("type"),
                }
            )
    return inspirations


def trait_inspiration_candidates(prompt: str, level: int) -> list[dict]:
    prompt_text = prompt.lower()
    prompt_tags = set(matched_theme_names(prompt_text))
    inspirations = load_monster_trait_inspirations()
    if not inspirations:
        return []
    scored = []
    for item in inspirations:
        score = max(0, 6 - abs(item["level"] - level))
        score += 4 * len(prompt_tags.intersection(item["tags"]))
        if any(word in f"{item['name']} {item['description']}".lower() for word in prompt_tags):
            score += 2
        scored.append((score, random.random(), item))
    scored.sort(reverse=True, key=lambda row: (row[0], row[1]))
    return [item for _, _, item in scored[:24]]


def inspired_special_trait(theme: str, dc: int, damage: str) -> str:
    themed_options = {
        "aberration": [
            ("Wrong Angles", f"When first bloodied, it folds through itself and teleports near; one close creature must pass a DC {dc} WIS save or be unable to attack it until the end of its next turn."),
            ("Reality Twitch", f"When first bloodied, all close creatures must pass a DC {dc} DEX save or be pushed close and knocked prone."),
        ],
        "beast": [
            ("Cornered Fury", f"When first bloodied, it immediately makes one attack with advantage against the creature that damaged it."),
            ("Panic Musk", f"When first bloodied, creatures close to it must pass a DC {dc} CON save or have disadvantage on attacks against targets other than it for 1 round."),
        ],
        "construct": [
            ("Ruptured Core", f"When first bloodied, creatures close to it must pass a DC {dc} DEX save or take {damage} damage from shrapnel or arcane discharge."),
            ("Emergency Protocol", "When first bloodied, it gains +2 AC until the start of its next turn."),
        ],
        "dragon": [
            ("Wounded Breath", f"When first bloodied, it immediately uses its breath or forces creatures in a near line to pass a DC {dc} DEX save or take {damage} damage."),
            ("Draconic Terror", f"When first bloodied, enemies within near range must pass a DC {dc} WIS save or cannot move closer to it for 1 round."),
        ],
        "elemental": [
            ("Unstable Burst", f"When first bloodied, creatures close to it must pass a DC {dc} DEX save or take {damage} elemental damage."),
            ("Surging Form", "When first bloodied, it may move near without provoking danger and can pass through a gap as narrow as a handspan."),
        ],
        "fey": [
            ("Cruel Glamour", f"When first bloodied, one enemy within near range must pass a DC {dc} WIS save or waste its next action chasing a false image."),
            ("Vanishing Grudge", "When first bloodied, it becomes hidden until it attacks or moves into bright light."),
        ],
        "fiend": [
            ("Hellish Spite", f"When first bloodied, the creature that damaged it must pass a DC {dc} CHA save or take {damage} damage."),
            ("Infernal Command", f"When first bloodied, one enemy within near range must pass a DC {dc} WIS save or use its next move to approach it."),
        ],
        "fungus": [
            ("Spore Rupture", f"When first bloodied, all close creatures must pass a DC {dc} CON save or become poisoned for 1 round."),
            ("Mycelial Lash", f"When first bloodied, one creature within near range must pass a DC {dc} STR save or be pulled close."),
        ],
        "giant": [
            ("Shaking Roar", f"When first bloodied, all close enemies must pass a DC {dc} STR save or fall prone."),
            ("Boulder Sweep", f"When first bloodied, it hurls debris at one target within near range for {damage} damage unless the target passes a DC {dc} DEX save."),
        ],
        "humanoid": [
            ("Desperate Order", "When first bloodied, one ally within near range may immediately move close or make an attack."),
            ("Dirty Escape", "When first bloodied, it may move close without provoking danger and gains +2 AC until the start of its next turn."),
        ],
        "ooze": [
            ("Splitting Mass", "When first bloodied, it creates a smaller ooze with 1 HP in a close space."),
            ("Acid Slough", f"When first bloodied, creatures close to it must pass a DC {dc} DEX save or take {damage} acid damage."),
        ],
        "plant": [
            ("Root Surge", f"When first bloodied, enemies within near range must pass a DC {dc} DEX save or be unable to move on their next turn."),
            ("Thorn Bloom", f"When first bloodied, creatures close to it take {damage} damage unless they pass a DC {dc} DEX save."),
        ],
        "poison": [
            ("Venom Spray", f"When first bloodied, creatures close to it must pass a DC {dc} CON save or become poisoned for 1d4 rounds."),
            ("Toxic Panic", f"When first bloodied, the creature that damaged it must pass a DC {dc} CON save or take {damage} poison damage."),
        ],
        "shadow": [
            ("Lightless Retreat", "When first bloodied, it extinguishes one mundane light within near range and becomes hidden until it attacks."),
            ("Stolen Shape", f"When first bloodied, one enemy within near range must pass a DC {dc} WIS save or mistake an ally for it for 1 round."),
        ],
        "undead": [
            ("Grave Surge", f"When first bloodied, creatures close to it must pass a DC {dc} WIS save or be unable to regain HP for 1 round."),
            ("Dead Nerves", "When first bloodied, it ignores the next damage it would take before the start of its next turn."),
        ],
    }
    default_options = [
        ("Bloodied Retaliation", f"When first bloodied, it immediately makes one attack against the creature that damaged it."),
        ("Desperate Shift", f"When first bloodied, it moves near and one close enemy must pass a DC {dc} DEX save or fall prone."),
        ("Wounded Menace", f"When first bloodied, enemies close to it must pass a DC {dc} WIS save or have disadvantage on their next attack."),
    ]
    trait_name, effect = random.choice(themed_options.get(theme, default_options))
    return f"{trait_name}. {effect}"


def inspired_trait_from_pattern(inspiration: dict, prompt: str, level: int, role: str) -> str:
    dc = trait_save_dc(level)
    damage = monster_damage_die(level, role)
    name = str(inspiration.get("name") or "Trait")
    pattern = inspiration.get("pattern")
    theme_tags = matched_theme_names(prompt.lower())
    theme = theme_tags[0] if theme_tags else "monster"
    if pattern == "immunity":
        element = random.choice(["cold", "fire", "poison", "fear", "ordinary weapons", "charm"])
        trait_name = random.choice(["Impervious", "Unharmed", "Proof Against Harm", name])
        return f"{trait_name}. It is immune to {element}."
    if pattern == "area":
        save = random.choice(["DEX", "CON", "WIS"])
        shape = random.choice(["near cone", "near-sized cube", "straight line extending double near"])
        return f"{name}. Once per combat, creatures in a {shape} must pass a DC {dc} {save} save or take {damage} damage."
    if pattern == "grab":
        return f"{name}. On a successful attack, the target must pass a DC {dc} STR save or be held until it uses an action to break free."
    if pattern == "affliction":
        save = random.choice(["CON", "WIS", "CHA"])
        condition = random.choice(["poisoned", "weakened", "unable to regain HP", "disoriented"])
        return f"{name}. On a successful attack, the target must pass a DC {dc} {save} save or become {condition} for 1d4 rounds."
    if pattern == "regeneration":
        return f"{name}. At the start of its turn, it regains {damage} HP unless damaged by a fitting baneful source since its last turn."
    if pattern == "darkness":
        return f"{name}. Once per combat, it snuffs mundane light within near range or becomes hidden in dim light until it attacks."
    if pattern == "terrain":
        return f"{name}. Once per combat, it alters nearby terrain; enemies within near range must pass a DC {dc} DEX save or move only close on their next turn."
    if pattern == "control":
        save = random.choice(["WIS", "CHA"])
        return f"{name}. One enemy within near range must pass a DC {dc} {save} save or suffer disadvantage on its next attack or check."
    return inspired_special_trait(theme, dc, damage)


def trait_signature(trait: str) -> str:
    text = trait.lower()
    for key in [
        "poison",
        "immune",
        "fire",
        "cold",
        "dark",
        "web",
        "held",
        "grab",
        "regain",
        "disadvantage",
        "fear",
        "move",
    ]:
        if key in text:
            return key
    return re.sub(r"[^a-z]+", " ", text).split(" ")[0] if text else ""


def append_trait_unique(selected: list[str], trait: str) -> None:
    signatures = {trait_signature(existing) for existing in selected}
    if trait not in selected and trait_signature(trait) not in signatures:
        selected.append(trait)


def monster_training_candidates(level: int) -> list[dict]:
    rows = load_monster_training_rows()
    if not rows:
        return []
    candidates = [row for row in rows if abs(row["level"] - level) <= 1]
    if candidates:
        return candidates
    return sorted(rows, key=lambda row: abs(row["level"] - level))[:20]


def monster_stat_baseline(level: int) -> dict:
    candidates = monster_training_candidates(level)
    fallback_hp = max(1, level * 5)
    attacks = [attack for row in candidates for attack in row["attacks"]]
    return {
        "ac": median_int([row["ac"] for row in candidates], 10 + min(level, 6)),
        "hp": median_int([row["hp"] for row in candidates], fallback_hp),
        "attack_bonus": median_int([attack["bonus"] for attack in attacks], max(0, min(level, level // 2 + 1))),
        "feature_count": median_int([row["feature_count"] for row in candidates], 1 if level <= 3 else 2),
        "stats": {
            stat: median_int([row["stats"][stat] for row in candidates], 0)
            for stat in ["str", "dex", "con", "int", "wis", "cha"]
        },
    }


@st.cache_data(show_spinner=False)
def monster_trait_frequency_by_level() -> dict:
    rows = load_monster_training_rows()
    by_level: dict[int, dict[str, int]] = {}
    for row in rows:
        level = int(row["level"])
        bucket = by_level.setdefault(level, {"total": 0, "with_traits": 0, "trait_count": 0})
        bucket["total"] += 1
        bucket["with_traits"] += 1 if row["feature_count"] > 0 else 0
        bucket["trait_count"] += row["feature_count"]
    frequencies = {}
    for level, bucket in by_level.items():
        total = max(1, bucket["total"])
        frequencies[level] = {
            "chance": bucket["with_traits"] / total,
            "average": bucket["trait_count"] / total,
        }
    return frequencies


def monster_trait_plan(level: int, role: str) -> int:
    frequencies = monster_trait_frequency_by_level()
    if not frequencies:
        return 1 if level >= 3 else random.choice([0, 1])
    nearest_level = min(frequencies, key=lambda candidate: abs(candidate - level))
    frequency = frequencies[nearest_level]
    chance = frequency["chance"]
    if role == "Mook":
        chance *= 0.75
    elif role == "Controller":
        chance = min(1.0, chance + 0.15)
    elif role == "Legendary":
        chance = 1.0
    if random.random() > chance:
        return 0
    average = frequency["average"]
    if average < 1:
        base_count = 1
    else:
        base_count = int(average)
        if random.random() < average - int(average):
            base_count += 1
    role_min = int(MONSTER_ROLE_PROFILES.get(role, {}).get("traits", 1))
    if role == "Mook":
        base_count = min(base_count, 1)
    elif role in {"Controller", "Legendary"}:
        base_count = max(base_count, role_min)
    return clamp(base_count, 1, 3)


def monster_damage_die(level: int, role: str) -> str:
    if level <= 3:
        die = random.choice(["1d4", "1d6"])
    elif level <= 6:
        die = random.choice(["1d6", "1d8"])
    elif level <= 9:
        die = random.choice(["1d8", "1d10"])
    else:
        die = random.choice(["1d12", "2d8"])
    if MONSTER_ROLE_PROFILES.get(role, {}).get("damage", 0) > 0:
        die = {"1d4": "1d6", "1d6": "1d8", "1d8": "1d10", "1d10": "1d12"}.get(die, die)
    if MONSTER_ROLE_PROFILES.get(role, {}).get("damage", 0) < 0:
        die = {"1d6": "1d4", "1d8": "1d6", "1d10": "1d8", "1d12": "1d10"}.get(die, die)
    return die


def monster_attack_count(level: int, role: str) -> int:
    if level <= 3:
        count = random.choice([1, 1, 2])
    elif level <= 6:
        count = random.choice([2, 2, 3])
    elif level <= 9:
        count = random.choice([3, 3, 4])
    else:
        count = random.choice([4, 5])
    if role == "Mook":
        count = 1
    if role == "Legendary":
        count = max(count, 3 if level < 7 else 4)
    return count


def gen_stats(level: int, role: str) -> dict[str, int]:
    baseline = monster_stat_baseline(level)
    stats = {
        stat: baseline["stats"][stat] + random.choice([-1, 0, 0, 1])
        for stat in ["str", "dex", "con", "int", "wis", "cha"]
    }
    profile = MONSTER_ROLE_PROFILES.get(role, MONSTER_ROLE_PROFILES["Soldier"])
    focus = profile["stat"]
    stats[focus] += 2 if role == "Legendary" else 1
    if role == "Striker":
        stats["con"] -= 1
    if role == "Tank":
        stats["dex"] -= 1
    if role == "Controller":
        stats[random.choice(["int", "wis", "cha"])] += 1
        stats["con"] -= 1
    if role == "Mook":
        stats["str"] = min(stats["str"], 1)
        stats["con"] = min(stats["con"], 1)
    for stat in stats:
        stats[stat] = clamp(stats[stat], -4, 8)
    return stats


def trait_save_dc(level: int) -> int:
    return 11 + min(6, max(0, level))


def level_description_band(level: int) -> dict:
    bands = [
        (
            2,
            {
                "scale": "small, local, unsettling",
                "language": ["scrawny", "half-starved", "twitching", "ragged", "furtive"],
                "presence": ["easy to underestimate", "more nuisance than legend", "dangerous in numbers"],
            },
        ),
        (
            4,
            {
                "scale": "dangerous, predatory, memorable",
                "language": ["hulking", "scarred", "watchful", "brutish", "unnatural"],
                "presence": ["commands attention", "has claimed territory", "feels like a true threat"],
            },
        ),
        (
            6,
            {
                "scale": "elite, terrifying, mythic",
                "language": ["towering", "ancient", "monstrous", "dread-marked", "relentless"],
                "presence": ["warps the mood of the room", "inspires rumors", "has survived many hunters"],
            },
        ),
        (
            8,
            {
                "scale": "boss-level, legendary, supernatural",
                "language": ["colossal", "blasphemous", "crowned", "nightmarish", "deathless"],
                "presence": ["feels like a calamity", "dominates the battlefield", "carries old curses"],
            },
        ),
        (
            10,
            {
                "scale": "apex horror, campaign-defining",
                "language": ["world-scarred", "god-cursed", "primordial", "apocalyptic", "unnameable"],
                "presence": ["feels older than kingdoms", "changes the air around it", "belongs in prophecy"],
            },
        ),
    ]
    for max_level, band in bands:
        if level <= max_level:
            return band
    return bands[-1][1]


def article_for(phrase: str) -> str:
    return "an" if phrase[:1].lower() in {"a", "e", "i", "o", "u"} else "a"


def detail_option(text: str) -> str:
    options = [part.strip() for part in text.split(",") if part.strip()]
    return random.choice(options) if options else text


def atmosphere_phrase(detail: str) -> str:
    sounds = {"rattling", "growl", "panting", "wet clicking", "deep rumble", "bells", "laughter", "whispers", "chains", "roar", "crackle", "hiss", "thunder", "skittering", "silk stretch", "dry hiss", "muttering", "slurp", "dry moan"}
    if detail in sounds:
        verb = "follow" if detail in {"bells", "whispers", "chains"} else "follows"
        article = "" if detail in {"bells", "whispers", "chains", "rattling", "panting", "wet clicking", "laughter", "skittering", "muttering"} else f"{article_for(detail)} "
        return f"{article}{detail} {verb} it"
    return f"it smells of {detail}"


def surface_for_tag(tag: str) -> str:
    surfaces = {
        "aberration": "skin",
        "beast": "hide",
        "construct": "plating",
        "dragon": "scales",
        "elemental": "form",
        "fire": "body",
        "cold": "body",
        "fey": "skin",
        "fiend": "flesh",
        "fungus": "flesh",
        "giant": "hide",
        "humanoid": "skin",
        "ooze": "membrane",
        "plant": "bark",
        "poison": "flesh",
        "shadow": "outline",
        "spider": "chitin",
        "web": "chitin",
        "undead": "flesh",
    }
    return surfaces.get(tag, "flesh")


def body_texture_phrase(body: str, texture: str, surface: str) -> str:
    body = body.strip()
    material_bodies = {"flame", "stone", "storm", "water", "ash"}
    if body in material_bodies:
        return f"Its body is made of {body}, streaked with {texture} {surface}"
    if body.startswith("body of "):
        return f"Its {body[8:]} body is streaked with {texture} {surface}"
    if body in {"eyeless mass"}:
        return f"It is an {body} with {texture} {surface}"
    if body in {"horns", "fangs", "claws", "talons", "many eyes", "spinnerets", "hooked legs", "needle teeth"}:
        return f"{body[0].upper() + body[1:]} jut from {texture} {surface}"
    if body.endswith("body"):
        return f"Its {body} is {texture}"
    if body in {"hollow outline", "smoke body", "empty face"}:
        return f"It shows {article_for(body)} {body} against {texture} {surface}"
    if body == "expressive face":
        return f"An expressive face peers from {texture} {surface}"
    if body in {"weapons", "armor scraps"}:
        return f"{body[0].upper() + body[1:]} hang over {texture} {surface}"
    return f"It has {body} and {texture} {surface}"


def lowercase_first(text: str) -> str:
    return text[:1].lower() + text[1:] if text else text


def strip_sentence_period(text: str) -> str:
    return text.strip().rstrip(".")


def supernatural_sentence(sign: str) -> str:
    text = sign.rstrip(".")
    rewrites = {
        "metal pits nearby": "Metal pits and corrodes nearby.",
        "animals flee before it": "Animals flee before it arrives.",
        "webs appear where none were before": "Webs appear where none were before.",
        "carries signs of culture or ritual": "Ritual scars, trophies, or tools hint at a culture behind it.",
    }
    if text in rewrites:
        return rewrites[text]
    if text.startswith(("nearby", "old", "truth", "terrain", "animals", "spores", "flowers", "metal", "torchlight", "webs", "breath", "flames", "wounds", "ground")):
        return text[0].upper() + text[1:] + "."
    return f"The air turns strange around it: {text}."


def dominant_description_tags(prompt_text: str) -> list[str]:
    matched = matched_theme_names(prompt_text)
    tags = [tag for tag in matched if tag in TAG_DESCRIPTION_DETAILS or tag in EXTRA_DESCRIPTION_DETAILS]
    if not tags:
        return []
    priority = {
        "fire": 0,
        "cold": 0,
        "web": 0,
        "fear": 0,
        "curse": 0,
        "poison": 1,
        "shadow": 1,
        "undead": 1,
        "fey": 1,
        "fiend": 1,
    }
    tags.sort(key=lambda tag: (priority.get(tag, 2), matched.index(tag)))
    count = min(len(tags), random.choice([2, 3]) if len(tags) > 1 else 1)
    if count == 1:
        return tags[:1]
    secondary = tags[1:]
    random.shuffle(secondary)
    return [tags[0], *secondary[: count - 1]]


EXTRA_DESCRIPTION_DETAILS = {
    "fire": {
        "body": "ember throat, charred claws, flame-wreathed ribs",
        "texture": "ash-black, ember-red, smoke-stained",
        "sound_smell": "smoke, crackle, scorched hair",
        "movement": "flares, smolders, surges",
        "supernatural": "flames dim or turn strange colors",
    },
    "cold": {
        "body": "ice-rimed teeth, frostbitten hands, glassy eyes",
        "texture": "ice-blue, snow-pale, frost-caked",
        "sound_smell": "thin cracking, winter air, frozen earth",
        "movement": "glides, stiffens, creeps",
        "supernatural": "breath fogs in its presence",
    },
    "web": {
        "body": "many eyes, spinnerets, hooked legs",
        "texture": "chitinous, glossy, silk-draped",
        "sound_smell": "skittering, silk stretch, dry hiss",
        "movement": "climbs, drops, scuttles",
        "supernatural": "webs appear where none were before",
    },
    "fear": {
        "body": "wide staring eyes, clenched teeth, a too-still face",
        "texture": "ashen, sweat-slick, corpse-pale",
        "sound_smell": "whispers, shallow breathing, cold sweat",
        "movement": "waits too still, flinches forward, turns its head slowly",
        "supernatural": "nearby shadows bend incorrectly",
    },
    "curse": {
        "body": "blackened nails, branded skin, a marked brow",
        "texture": "scarred, ink-stained, waxy",
        "sound_smell": "muttering, old incense, bitter smoke",
        "movement": "limps, circles, gestures sharply",
        "supernatural": "truth feels slippery nearby",
    },
}


def monster_description_tags(prompt_text: str) -> list[str]:
    tags = dominant_description_tags(prompt_text)
    return tags or ["monster"]


def monster_tag_detail(tag: str, key: str, fallback: list[str]) -> str:
    details = TAG_DESCRIPTION_DETAILS.get(tag, {}) or EXTRA_DESCRIPTION_DETAILS.get(tag, {})
    if key in details:
        return detail_option(details[key])
    return random.choice(fallback)


def monster_physical_appearance(tags: list[str], level_word: str, creature_label: str) -> str:
    tag = tags[0]
    body = monster_tag_detail(tag, "body", ["scarred limbs", "a hunched body", "hard eyes", "old wounds"])
    texture_tag = tags[1] if len(tags) > 1 else tag
    texture = monster_tag_detail(texture_tag, "texture", ["scarred", "dust-caked", "mottled", "bruised"])
    surface = surface_for_tag(texture_tag)
    physical = strip_sentence_period(body_texture_phrase(body, texture, surface))
    if physical.startswith(("It ", "Its ")):
        templates = [
            f"{article_for(level_word).title()} {level_word} {creature_label}, {lowercase_first(physical)}.",
            f"At a glance, this {level_word} {creature_label} is hard to mistake: {lowercase_first(physical)}.",
            f"{physical}, giving the {creature_label} a {level_word} outline.",
        ]
    else:
        templates = [
            f"{physical} on this {level_word} {creature_label}.",
            f"At a glance, the {creature_label}'s shape is defined by one detail: {lowercase_first(physical)}.",
            f"The first thing visible on this {level_word} {creature_label}: {lowercase_first(physical)}.",
        ]
    return random.choice(templates)


def monster_defining_feature(tags: list[str]) -> str:
    feature_options = {
        "monster": [
            "One feature draws the eye: fresh scars arranged like tally marks.",
            "Its silhouette is wrong at a glance, as if something important is missing.",
            "A cracked charm, old wound, or trophy marks it as more than a wandering beast.",
        ],
        "fire": ["Heat ripples from its mouth whenever it breathes.", "Old burns glow under its skin when it tenses to strike."],
        "cold": ["Frost collects along its joints even in warm air.", "Its breath falls as white crystals that crackle underfoot."],
        "fear": ["Looking directly at it makes small sounds seem distant.", "Its gaze lingers like a threat remembered from childhood."],
        "curse": ["Old curse-marks crawl across its body when it notices prey.", "Its shadow carries a second shape that moves a heartbeat late."],
        "web": ["Strands of silk trail from it and catch on stone, armor, and skin.", "Its path is marked by fresh webbing where no spider has walked."],
        "humanoid": [
            "A stolen badge, ritual cord, or crude trophy gives away who it once served.",
            "Its gear has been repaired too many times, each patch showing a different hand.",
            "Fresh notches on its weapon count victories, debts, or names it refuses to forget.",
        ],
    }
    tag = tags[0] if tags[0] in feature_options else tags[1] if len(tags) > 1 else tags[0]
    if tag in feature_options:
        return random.choice(feature_options[tag])
    movement = monster_tag_detail(tag, "movement", ["paces", "lurks", "circles", "shudders", "waits too still"])
    templates = [
        f"The warning is in its movement: it {movement} before committing to violence.",
        f"Before it attacks, it {movement}, measuring distance with predatory care.",
        f"It {movement} in a way that makes the next strike feel inevitable.",
    ]
    return random.choice(templates)


def monster_temperament_presence(tags: list[str], role: str, presence: str) -> str:
    role_presence = {
        "Mook": [
            "It is skittish alone but bold when allies crowd the same target.",
            "It snaps at openings, then looks ready to run if the fight turns.",
        ],
        "Soldier": [
            "It advances with grim patience, testing defenses before committing.",
            "It fights like it knows its role, steady enough to hold a line.",
        ],
        "Striker": [
            "It watches for isolation, then lunges with sudden cruelty.",
            "It waits for one careless step and turns that mistake into blood.",
        ],
        "Tank": [
            "It plants itself in the way and dares enemies to waste strength on it.",
            "It seems built to absorb pain and make retreat difficult.",
        ],
        "Controller": [
            "It studies the whole fight, steering movement with noise, pressure, or magic.",
            "It behaves less like a brawler and more like a trap being sprung.",
        ],
        "Legendary": [
            "It carries itself like the room already belongs to it.",
            "It does not hurry; everything nearby adjusts to its presence.",
        ],
    }
    tag_presence = {
        "beast": ["It is hungry, territorial, and quick to punish weakness.", "It reads fear like a scent and presses toward it."],
        "construct": ["It is coldly purposeful, obeying some old command without hesitation.", "It moves with the certainty of a machine completing a sentence."],
        "fey": ["It feels playful in the worst possible way, amused by confusion and fear.", "Its cruelty has the bright, casual edge of a game."],
        "undead": ["It shows no haste, only the patience of something already dead.", "It waits with the awful calm of a grave that learned to move."],
        "shadow": ["It is quiet enough that its stillness feels like an ambush.", "It lets silence do half the hunting."],
        "giant": ["It carries a blunt, territorial confidence that fills the space around it.", "It treats walls, doors, and smaller bodies as temporary obstacles."],
        "humanoid": [
            "It thinks like a person, which makes its cruelty feel deliberate.",
            "It understands fear, bargaining, and spite well enough to use all three.",
            "There is intent behind its violence, not just hunger.",
        ],
    }
    tag = tags[0]
    if random.random() < 0.45 and tag in tag_presence:
        return random.choice(tag_presence[tag])
    if role in role_presence:
        return random.choice(role_presence[role])
    presence_sentence = presence if re.match(r"^(is|has|feels|commands|warps|inspires|dominates|carries|changes|belongs)\b", presence) else f"is {presence}"
    return f"It {presence_sentence}."


def monster_memorable_detail(tags: list[str], refs: list[SourceRef]) -> str:
    tag = tags[0]
    supernatural = (TAG_DESCRIPTION_DETAILS.get(tag, {}) or EXTRA_DESCRIPTION_DETAILS.get(tag, {})).get("supernatural", "")
    memorable_options = {
        "monster": [
            "After it passes, dust and loose stones settle in a ring around its tracks.",
            "It leaves behind a smell of iron, wet ash, or opened earth.",
            "The smallest nearby sounds stop for a breath whenever it turns its head.",
        ],
        "fire": ["Its footprints smoke for a few seconds before fading.", "Flames nearby lean toward it like grass in wind."],
        "cold": ["Water beads freeze on nearby metal as it passes.", "Its tracks rim over with frost even on dry stone."],
        "fear": ["Anyone hearing it goes quiet before realizing they have stopped speaking.", "Even after it leaves, the room feels watched."],
        "curse": ["Small lucky charms crack when it comes close.", "Its name feels unpleasant to say aloud."],
        "web": ["Loose threads cling to boots and blades long after it moves on.", "A thin strand of silk always points back toward its lair."],
        "humanoid": [
            "It leaves bootprints beside deliberate drag marks, as if staging the scene.",
            "When it retreats, it takes something small: a button, a tooth, a scrap of cloth.",
            "Its camp signs are tidy, practical, and unsettlingly close to the road.",
        ],
    }
    if tag in memorable_options and (tag == "humanoid" or random.random() < 0.6):
        detail = random.choice(memorable_options[tag])
    else:
        detail = supernatural_sentence(supernatural) if supernatural else random.choice(memorable_options["monster"])
    if refs:
        pages = ", ".join(f"p. {ref.page}" for ref in refs[:2])
        detail = f"{detail} Source inspiration: {pages}."
    return detail


def prompt_subject(prompt: str) -> str:
    cleaned = re.sub(r"\s+", " ", prompt or "").strip()
    if not cleaned:
        return ""
    subject = re.split(r"\b(?:who|that|which|with|has|have|having|and)\b", cleaned, maxsplit=1, flags=re.I)[0]
    words = [
        word
        for word in re.findall(r"[A-Za-z][A-Za-z'-]*", subject)
        if word.lower() not in {"a", "an", "the", "of"}
    ]
    if 1 <= len(words) <= 4:
        return " ".join(words).title()
    return ""


def prompt_has_keyword(prompt_text: str, keyword: str) -> bool:
    if " " in keyword:
        return keyword in prompt_text
    return re.search(rf"\b{re.escape(keyword)}\b", prompt_text) is not None


def matched_theme_names(prompt_text: str) -> list[str]:
    keyword_map = {
        "aberration": ["aberration", "alien", "eldritch", "mutant", "warped"],
        "beast": ["beast", "animal", "wolf", "bear", "serpent", "rat"],
        "construct": ["construct", "golem", "statue", "automaton", "animated"],
        "dragon": ["dragon", "drake", "wyrm", "wyrmling"],
        "elemental": ["elemental", "air", "earth", "stone", "storm", "water"],
        "fey": ["fey", "faerie", "fairy", "elf", "glamour"],
        "fiend": ["fiend", "demon", "devil", "hell", "infernal"],
        "fungus": ["fungus", "fungal", "mushroom", "mycelium", "spore", "spores", "toadstool"],
        "giant": ["giant", "ogre", "titan"],
        "humanoid": ["humanoid", "cultist", "bandit", "knight", "person"],
        "ooze": ["ooze", "slime", "gelatinous", "acid", "muck"],
        "plant": ["plant", "vine", "thorn", "root", "bramble"],
        "poison": ["poison", "poisonous", "toxic", "toxin", "venom", "venomous"],
        "fire": ["fire", "flame", "burn", "burning", "cinder", "ash"],
        "cold": ["cold", "frost", "frozen", "ice", "winter"],
        "shadow": ["shadow", "dark", "darkness", "night", "torch", "torchbearer"],
        "fear": ["fear", "terrify", "terrifying", "terror", "dread", "panic"],
        "web": ["web", "spider", "silk", "cocoon", "snare"],
        "undead": ["undead", "skeleton", "wight", "zombie", "ghost", "grave"],
        "curse": ["curse", "cursed", "hex", "witch", "jinx"],
    }
    return [
        theme for theme, keywords in keyword_map.items() if any(prompt_has_keyword(prompt_text, keyword) for keyword in keywords)
    ]


def build_monster_traits(prompt: str, level: int, role: str) -> list[str]:
    prompt_text = prompt.lower()
    dc = trait_save_dc(level)
    damage = "1d4" if level <= 2 else "1d6" if level <= 5 else "1d8"
    traits_by_theme = {
        "aberration": {
            "traits": [
            f"Mind-Scrape. On a successful attack, the target must pass a DC {dc} WIS save or be unable to speak coherently for 1 round.",
            f"Warped Anatomy. The first critical hit against it each combat becomes a normal hit instead.",
            ],
        },
        "beast": {
            "traits": [
            f"Raking Pounce. If it moves before attacking, a hit deals +{damage} damage.",
            f"Blood Scent. It has advantage on checks to track wounded creatures.",
            ],
        },
        "construct": {
            "traits": [
            f"Grinding Body. It ignores poison and fear, but takes +{damage} damage from a critical hit.",
            f"Lockstep. When reduced below half HP, it gains +2 AC until the start of its next turn.",
            ],
        },
        "dragon": {
            "traits": [
            f"Breath Weapon. Once per combat, creatures in a near line must pass a DC {dc} DEX save or take {damage} damage.",
            f"Terrible Majesty. A creature that starts combat within near range must pass a DC {dc} WIS save or have disadvantage on its first attack.",
            ],
        },
        "elemental": {
            "traits": [
            f"Elemental Surge. When first bloodied, all creatures within close range must pass a DC {dc} DEX save or take {damage} elemental damage.",
            f"Unstable Form. It can move through gaps as narrow as a handspan, but cannot carry objects while doing so.",
            ],
        },
        "fey": {
            "traits": [
            f"Glamour. Once per combat, one creature within near range must pass a DC {dc} WIS save or mistake an illusion for real danger for 1 round.",
            f"Twisted Bargain. A creature that accepts its offer gains advantage on one roll, then suffers disadvantage on its next save.",
            ],
        },
        "fiend": {
            "traits": [
            f"Infernal Wound. On a successful attack, the target must pass a DC {dc} CHA save or take {damage} damage if it lies before its next turn.",
            f"Hellish Rebuke. The first creature to damage it each round takes {damage} damage unless it passes a DC {dc} DEX save.",
            ],
        },
        "fungus": {
            "traits": [
            f"Toxic Spores. Once per combat, all creatures within close range must pass a DC {dc} CON save or be poisoned for 1d4 rounds.",
            f"Spore Cloud. When it takes damage, one creature within close range must pass a DC {dc} CON save or take {damage} poison damage and have disadvantage on its next attack.",
            f"Mycelial Grip. On a successful attack, fungal threads root the target in place unless it passes a DC {dc} STR save.",
            ],
        },
        "giant": {
            "traits": [
            f"Sweeping Blow. On a successful attack, one other creature close to the target must pass a DC {dc} DEX save or take {damage} damage.",
            f"Massive Reach. It can make melee attacks against targets within close range.",
            ],
        },
        "humanoid": {
            "traits": [
            f"Dirty Trick. On a successful attack, the target must pass a DC {dc} DEX save or drop one held item.",
            f"Tactical Retreat. After missing an attack, it may move close without exposing itself to a free attack.",
            ],
        },
        "ooze": {
            "traits": [
            f"Acidic Body. A creature that hits it with a melee attack must pass a DC {dc} DEX save or take {damage} acid damage.",
            f"Engulfing Slime. On a successful attack, the target must pass a DC {dc} STR save or be unable to move until it uses an action to break free.",
            ],
        },
        "plant": {
            "traits": [
            f"Thorn Lash. On a successful attack, the target must pass a DC {dc} STR save or be pulled close.",
            f"Root Snare. A creature that starts its turn close to it must pass a DC {dc} DEX save or have its movement halved for 1 round.",
            ],
        },
        "poison": {
            "traits": [
            f"Venom. On a successful attack, the target must pass a DC {dc} CON save or be poisoned for 1d4 rounds.",
            f"Toxic Blood. A creature that hits it with a melee attack must pass a DC {dc} CON save or take {damage} poison damage.",
            ],
        },
        "fire": {
            "traits": [
            f"Burning Grasp. On a successful attack, the target catches fire and takes {damage} damage at the start of its turn until it spends an action to extinguish the flames.",
            f"Cinder Burst. When reduced to half HP, all creatures within close range must pass a DC {dc} DEX save or take {damage} fire damage.",
            ],
        },
        "cold": {
            "traits": [
            f"Numbing Strike. On a successful attack, the target must pass a DC {dc} CON save or its movement is halved for 1d4 rounds.",
            f"Frost Rime. The first creature to hit it each round must pass a DC {dc} CON save or lose its next move action.",
            ],
        },
        "shadow": {
            "traits": [
            f"Light Eater. Once per round after it damages a creature, one mundane light source within near range is extinguished.",
            f"Shadow Step. After taking damage, it may teleport to a shadowed space within near range.",
            ],
        },
        "fear": {
            "traits": [
            f"Dread Gaze. One creature that starts its turn within near range must pass a DC {dc} WIS save or be unable to move closer until the end of its turn.",
            f"Terrifying Cry. Once per combat, nearby enemies must pass a DC {dc} CHA save or flee for 1 round.",
            ],
        },
        "web": {
            "traits": [
            f"Web Snare. On a successful attack, the target must pass a DC {dc} DEX save or be stuck in place until it uses an action to break free.",
            f"Clinging Silk. The first time each round a creature moves away from it, that creature must pass a DC {dc} STR save or fall prone.",
            ],
        },
        "undead": {
            "traits": [
            f"Grave Chill. On a successful attack, the target must pass a DC {dc} CON save or cannot regain HP for 1 round.",
            f"Deathless. The first time it would drop to 0 HP, roll 1d6. On a 5-6, it remains at 1 HP instead.",
            ],
        },
        "curse": {
            "traits": [
            f"Hexing Wound. On a successful attack, the target must pass a DC {dc} WIS save or take a -2 penalty to its next d20 roll.",
            f"Spite Mark. A creature that damages it must pass a DC {dc} CHA save or have disadvantage on its next attack against another target.",
            ],
        },
    }
    role_traits = {
        "Mook": [
            f"Swarm Tactics. It gains +1 to attacks while another ally is close to its target.",
            f"Breakable Morale. If half its allies fall, it must pass a DC {dc} WIS save or flee.",
        ],
        "Soldier": [
            f"Holding Strike. On a successful attack, the target must pass a DC {dc} STR save or cannot move away until the end of its next turn.",
            f"Shielded Advance. It gains +1 AC while moving directly toward a target it can see.",
        ],
        "Striker": [
            f"Sudden Strike. If it begins its turn hidden or unengaged, its first hit deals +{damage} damage.",
            f"Exploit Opening. After an ally damages a target, it has advantage on its next attack against that target.",
        ],
        "Tank": [
            f"Interpose. Once per round, it can take the damage from an attack that would hit an ally within close range.",
            f"Crushing Hold. On a successful attack, the target must pass a DC {dc} STR save or be knocked prone.",
        ],
        "Controller": [
            f"Battlefield Shift. Once per combat, all enemies within near range must pass a DC {dc} DEX save or be moved close.",
            f"Disrupting Cry. One creature within near range must pass a DC {dc} WIS save or lose its next move action.",
        ],
        "Legendary": [
            f"Legendary Ferocity. Once per round after being damaged, it may immediately make one attack.",
            f"Dread Presence. At the start of combat, enemies within near range must pass a DC {dc} WIS save or have disadvantage on their first attack.",
        ],
    }
    fallback_traits = [
        f"Bleeding Wound. On a successful attack, the target must pass a DC {dc} CON save or take 1 damage at the start of each turn until healed or bandaged.",
        f"Armor Splitter. On a successful attack, the target must pass a DC {dc} STR save or suffer -1 AC until repaired or rested.",
        f"Stunning Impact. On a critical hit, the target must pass a DC {dc} CON save or lose its next action.",
        f"Pack Threat. It gains +1 to attacks while an ally is within close range of its target.",
        f"Desperate Frenzy. While below half HP, it deals +{damage} damage but has -2 AC.",
    ]

    trait_count = monster_trait_plan(level, role)
    if trait_count <= 0:
        return []
    selected = []
    matched_themes = matched_theme_names(prompt_text)
    inspirations = trait_inspiration_candidates(prompt, level)
    if inspirations:
        random.shuffle(inspirations)
        inspired_target = 1 if trait_count < 3 else random.choice([1, 2])
        for inspiration in inspirations[:inspired_target]:
            trait = inspired_trait_from_pattern(inspiration, prompt, level, role)
            append_trait_unique(selected, trait)

    if matched_themes:
        random.shuffle(matched_themes)
        for theme_name in matched_themes:
            if len(selected) >= trait_count:
                break
            theme_traits = traits_by_theme.get(theme_name, {}).get("traits", [])
            if theme_traits:
                trait = random.choice(theme_traits)
                append_trait_unique(selected, trait)
        themed_candidates = []
        for theme_name in matched_themes:
            themed_candidates.extend(traits_by_theme.get(theme_name, {}).get("traits", []))
        random.shuffle(themed_candidates)
        for trait in themed_candidates:
            if len(selected) >= trait_count:
                break
            append_trait_unique(selected, trait)

    remaining_candidates = role_traits.get(role, []) + fallback_traits
    random.shuffle(remaining_candidates)
    for trait in remaining_candidates:
        if len(selected) >= trait_count:
            break
        append_trait_unique(selected, trait)

    return selected


def build_monster_description(prompt: str, level: int, role: str, refs: list[SourceRef]) -> str:
    prompt_text = prompt.lower()
    band = level_description_band(level)
    level_word = random.choice(band["language"])
    presence = random.choice(band["presence"])
    subject = prompt_subject(prompt)
    creature_label = subject.lower() if subject else role.lower()
    tags = monster_description_tags(prompt_text)
    parts = [
        monster_physical_appearance(tags, level_word, creature_label),
        monster_defining_feature(tags),
        monster_temperament_presence(tags, role, presence),
        monster_memorable_detail(tags, refs),
    ]
    return " ".join(part.strip() for part in parts if part.strip())


def choose_attack_verb(prompt: str) -> str:
    prompt_text = prompt.lower()
    themed_attacks = {
        "aberration": ["Mind Spike", "Warped Claw", "Reality Bite"],
        "beast": ["Raking Bite", "Pounce", "Gore"],
        "construct": ["Stone Fist", "Iron Slam", "Grinding Strike"],
        "dragon": ["Rending Bite", "Breath Blast", "Tail Sweep"],
        "elemental": ["Elemental Slam", "Storm Lash", "Stone Break"],
        "fey": ["Glamour Cut", "Thorn Kiss", "Moonlit Knife"],
        "fiend": ["Hellfire Claw", "Infernal Bite", "Brimstone Lash"],
        "fungus": ["Spore Burst", "Fungal Claw", "Mycelium Lash"],
        "giant": ["Sweeping Club", "Crushing Fist", "Boulder Smash"],
        "humanoid": ["Short Blade", "Dirty Strike", "Spear Thrust"],
        "ooze": ["Acid Slap", "Engulf", "Caustic Lash"],
        "plant": ["Thorn Lash", "Root Snare", "Briar Claw"],
        "poison": ["Venom Strike", "Toxic Bite", "Poisoned Claw"],
        "fire": ["Burning Grasp", "Ember Strike", "Cinder Bite"],
        "cold": ["Frost Claw", "Numbing Touch", "Ice Bite"],
        "shadow": ["Shadow Cut", "Lightless Claw", "Gloom Strike"],
        "fear": ["Dread Touch", "Panic Cry", "Terror Bite"],
        "web": ["Silk Snare", "Needle Bite", "Web Lash"],
        "undead": ["Grave Touch", "Bone Claw", "Death Bite"],
        "curse": ["Hexing Touch", "Cursed Knife", "Spiteful Claw"],
    }
    options = []
    for theme in matched_theme_names(prompt_text):
        options.extend(themed_attacks.get(theme, []))
    return random.choice(options or ["Bite", "Claw", "Curse", "Slash", "Sting", "Strike"])


def generate_monster(
    prompt: str, level: int, role: str, refs: list[SourceRef], name_override: str = ""
) -> Monster:
    mood = random.choice(MOODS)
    noun = random.choice(NOUNS)
    name = clean_name(name_override) or prompt_subject(prompt) or title_from_prompt(prompt) or f"{mood.title()} {noun.title()}"
    baseline = monster_stat_baseline(level)
    profile = MONSTER_ROLE_PROFILES.get(role, MONSTER_ROLE_PROFILES["Soldier"])
    ac = clamp(baseline["ac"] + int(profile["ac"]) + random.choice([-1, 0, 0, 1]), 8, 22)
    hp = max(1, int(round(baseline["hp"] * float(profile["hp"]))) + random.randint(-2, 3))
    stats = gen_stats(level, role)
    attack_bonus = clamp(
        baseline["attack_bonus"] + int(profile["attack"]) + random.choice([-1, 0, 0, 1]),
        -2,
        max(0, level),
    )
    damage = monster_damage_die(level, role)
    attack_count = monster_attack_count(level, role)
    table_notes = roll_from_tables()
    rule_notes = house_rule_notes()
    attack_verb = choose_attack_verb(prompt)
    traits = build_monster_traits(prompt, level, role)
    if table_notes:
        traits.append(f"Table Spark. {table_notes[0]}.")
    if rule_notes:
        traits.append(f"House Rule Hook. {rule_notes[0]}.")
    description = build_monster_description(prompt, level, role, refs)
    return Monster(
        name=name,
        level=level,
        role=role,
        alignment=random.choice(["C", "N", "L"]),
        ac=ac,
        hp=hp,
        mv=random.choice(["near", "near, climb near", "near, swim near", "double near"]),
        stats=stats,
        attacks=[f"{attack_count} {attack_verb} {attack_bonus:+d} ({damage})"],
        traits=traits,
        morale=random.randint(6, 10),
        description=description,
        source_refs=source_ref_dicts(refs),
        foundry={
            "type": "npc",
            "system": {
                "level": level,
                "ac": ac,
                "hp": {"max": hp, "value": hp},
                "attributes": stats,
            },
        },
    )


def dice_step(die: str, steps: int) -> str:
    if die not in WEAPON_DICE:
        return die
    index = max(0, min(len(WEAPON_DICE) - 1, WEAPON_DICE.index(die) + steps))
    return WEAPON_DICE[index]


def item_quality_price(quality: str) -> int:
    low, high = ITEM_QUALITY_PRICE_RANGES.get(quality, ITEM_QUALITY_PRICE_RANGES["Normal"])
    return random.choice(list(range(low, high + 1, 5)))


def armor_quality_price(quality: str) -> int:
    low, high = TREASURE_QUALITY_RULES.get(quality, TREASURE_QUALITY_RULES["Normal"])["value"]
    return random.randint(low, high)


def treasure_quality_price(quality: str) -> int:
    low, high = TREASURE_QUALITY_RULES.get(quality, TREASURE_QUALITY_RULES["Normal"])["value"]
    return random.randint(low, high)


def is_basic_treasure_type(item_type: str) -> bool:
    return str(item_type or "").strip().lower() == "basic"


def treasure_value(category: str, quality: str) -> int:
    quality_low, quality_high = TREASURE_QUALITY_RULES.get(quality, TREASURE_QUALITY_RULES["Normal"])["value"]
    return random.randint(quality_low, quality_high)


def treasure_material_for_object(category: str, obj: str, fallback: str) -> str:
    obj_lower = str(obj or "").lower()
    for material in sorted(TREASURE_CATEGORIES[category]["materials"], key=len, reverse=True):
        if material.lower() in obj_lower:
            return material
    if category == "Luxury Goods":
        if any(word in obj_lower for word in ["cloak", "robe", "slipper"]):
            return "spidersilk" if "spidersilk" in obj_lower else "silk"
        if any(word in obj_lower for word in ["dice", "game pieces"]):
            return "ivory"
        if any(word in obj_lower for word in ["bestiary", "book"]):
            return "vellum"
        if any(word in obj_lower for word in ["lyre", "instrument"]):
            return "polished wood"
    if category == "Monster Components":
        if "scale" in obj_lower:
            return "scale"
        if "horn" in obj_lower:
            return "horn"
        if "egg" in obj_lower:
            return "shell"
        if "hoof" in obj_lower:
            return "hoof"
        if "specimen" in obj_lower:
            return "preserved flesh"
    return fallback


def treasure_details_from_name(category: str, name: str, fallback_obj: str, fallback_material: str) -> tuple[str, str]:
    lowered_name = str(name or "").lower()
    obj = fallback_obj
    for option in sorted(TREASURE_CATEGORIES[category]["objects"], key=len, reverse=True):
        if option.lower() in lowered_name:
            obj = option
            break

    material = treasure_material_for_object(category, obj, fallback_material)
    for option in sorted(TREASURE_CATEGORIES[category]["materials"], key=len, reverse=True):
        if option.lower() in lowered_name:
            material = option
            if obj == fallback_obj and option.lower() not in str(obj or "").lower():
                obj = option
            break
    return obj, material


def treasure_name(category: str, quality: str) -> tuple[str, str, str]:
    category_rules = TREASURE_CATEGORIES[category]
    quality_rules = TREASURE_QUALITY_RULES.get(quality, TREASURE_QUALITY_RULES["Normal"])
    descriptor = random.choice(quality_rules["descriptors"])
    obj = random.choice(category_rules["objects"])
    material = treasure_material_for_object(category, obj, random.choice(category_rules["materials"]))
    if category in {"Gemstones", "Monster Components"}:
        name = f"{descriptor} {obj}"
    elif category in {"Jewelry", "Art Objects", "Religious Relics"} and random.random() < 0.45:
        name = f"{name_case(material)} {obj} with {random.choice(category_rules['details'])}"
    else:
        name = f"{descriptor} {obj}"
    return name_case(name), material, obj


def treasure_detail_for_object(category: str, obj: str, quality: str) -> str:
    obj_lower = str(obj or "").lower()
    if any(word in obj_lower for word in ["cloak", "robe", "slipper"]):
        options = {
            "Poor": ["frayed but fine stitching", "faded dyed threadwork", "careful seams worn thin"],
            "Normal": ["careful stitching", "subtle dyed threadwork", "well-kept seams"],
            "Fabulous": ["delicate embroidery", "shimmering threadwork", "nearly weightless folds"],
            "Legendary": ["impossible threadwork", "ancient courtly patterns", "sacred knots in the hem"],
        }
        return random.choice(options.get(quality, options["Normal"]))
    if any(word in obj_lower for word in ["dice", "game pieces"]):
        options = {
            "Poor": ["worn edges", "small chips", "dulled carving"],
            "Normal": ["tiny carved faces", "balanced cuts", "polished corners"],
            "Fabulous": ["intricate carving", "gilded pips", "minute inlays"],
            "Legendary": ["royal maker marks", "impossibly fine carving", "symbols from a lost court"],
        }
        return random.choice(options.get(quality, options["Normal"]))
    if any(word in obj_lower for word in ["bestiary", "book"]):
        options = {
            "Poor": ["dog-eared pages", "faded ink", "a cracked binding"],
            "Normal": ["neat marginal notes", "clean vellum pages", "a sturdy binding"],
            "Fabulous": ["gilded page edges", "careful illuminations", "painted beast plates"],
            "Legendary": ["gold-leaf illuminations", "annotations by a famous hand", "paint that has not faded"],
        }
        return random.choice(options.get(quality, options["Normal"]))
    if any(word in obj_lower for word in ["lyre", "instrument"]):
        options = {
            "Poor": ["a scratched frame", "worn tuning pegs", "one replaced string"],
            "Normal": ["a smooth frame", "well-set tuning pegs", "clean stringwork"],
            "Fabulous": ["delicate inlay", "silver tuning pegs", "a resonant carved body"],
            "Legendary": ["royal maker marks", "impossibly fine inlay", "strings bright as wire"],
        }
        return random.choice(options.get(quality, options["Normal"]))
    return random.choice(TREASURE_CATEGORIES[category]["details"])


def treasure_origin_for_object(category: str, obj: str) -> str:
    obj_lower = str(obj or "").lower()
    if any(word in obj_lower for word in ["cloak", "robe", "slipper"]):
        return random.choice(["elven clothiers", "courtly tailors", "a noble wardrobe", "a merchant prince's household"])
    if any(word in obj_lower for word in ["dice", "game pieces"]):
        return random.choice(["a practiced ivory carver", "a court artisan", "a noble gaming set", "a well-used gaming table"])
    if any(word in obj_lower for word in ["bestiary", "book"]):
        return random.choice(["a careful scribe", "a noble library", "a monastery workshop", "a scholar's private collection"])
    if any(word in obj_lower for word in ["lyre", "instrument"]):
        return random.choice(["a master instrument maker", "a court musician's collection", "a bardic college", "a noble music room"])
    return random.choice(TREASURE_CATEGORIES[category]["origins"])


def treasure_quality_tone(quality: str) -> tuple[str, str]:
    if quality == "Poor":
        craft = random.choice(
            [
                "plain workmanship beneath the wear",
                "decent construction softened by age",
                "once-fine construction dulled by hard travel",
            ]
        )
        ending = random.choice(
            [
                "It is valuable more for its material and age than for pristine condition.",
                "A buyer would prize the material, though not mistake it for a flawless piece.",
                "Its worth survives in spite of the wear, not because of polish or ornament.",
            ]
        )
        return craft, ending
    if quality == "Normal":
        craft = random.choice(["steady workmanship", "practical craft", "competent handwork"])
        ending = random.choice(
            [
                "It feels well kept, but not so fine that anyone would mistake it for a showpiece.",
                "A trader would treat it as solid work, not a famous treasure.",
                "It has the look of a respectable possession from a better household or trade chest.",
            ]
        )
        return craft, ending
    if quality == "Fabulous":
        craft = random.choice(["careful handwork", "patient craftsmanship", "refined old-world technique"])
        ending = random.choice(
            [
                "Collectors would linger over the quality of the work.",
                "Its finish and provenance would draw attention in a serious market.",
                "It has the look of a piece kept for display rather than daily use.",
            ]
        )
        return craft, ending
    craft = random.choice(
        [
            "workmanship rarely seen outside old courts",
            "masterwork technique from a vanished age",
            "ceremonial craft of exceptional precision",
        ]
    )
    ending = random.choice(
        [
            "Its provenance would make nobles, temples, or collectors compete for it.",
            "Even worn by time, it carries the presence of a singular treasure.",
            "It looks like the sort of treasure named in inventories and old disputes.",
        ]
    )
    return craft, ending


def treasure_description(category: str, name: str, material: str, obj: str, quality: str, value: int) -> str:
    detail = treasure_detail_for_object(category, obj, quality)
    origin = treasure_origin_for_object(category, obj)
    craft, ending = treasure_quality_tone(quality)
    object_text = obj
    if object_text == "ivory dice":
        object_text = "set of ivory dice"
    material_text = str(material or "").strip()
    if material_text and material_text.lower() in str(obj or "").lower():
        opening = f"This {object_text} is marked by {detail}."
    else:
        opening = f"This {object_text} is crafted from {material_text} and marked by {detail}."
    return (
        f"{opening} "
        f"The {craft} suggests {origin}. "
        f"{ending}"
    )


def generate_treasure(
    item_type: str,
    quality: str,
    refs: list[SourceRef],
    name_override: str = "",
    category_override: str = "",
) -> Item:
    category = category_override if category_override in TREASURE_CATEGORIES else random.choice(list(TREASURE_CATEGORIES.keys()))
    value = treasure_value(category, quality)
    generated_name, material, obj = treasure_name(category, quality)
    name = clean_name(name_override) or generated_name
    obj, material = treasure_details_from_name(category, name, obj, material)
    description = treasure_description(category, name, material, obj, quality, value)
    return Item(
        name=name,
        item_type=item_type,
        quality=quality,
        rarity=quality_rarity(quality),
        description=description,
        slot="carried",
        price_gp=value,
        charges=0,
        activation="none",
        duration="none",
        recharge="none",
        material=material,
        treasure_category=category,
        currency="gp",
        source_refs=source_ref_dicts(refs),
        foundry={
            "type": "treasure",
            "category": "basic",
            "currency": "gp",
        },
    )


def quality_rarity(quality: str) -> str:
    return quality if quality in ITEM_QUALITIES else "Normal"


@st.cache_data(show_spinner=False)
def load_weapon_naming_rules() -> dict:
    if not WEAPON_NAMING_RULES_PATH.exists():
        return {}
    try:
        data = json.loads(WEAPON_NAMING_RULES_PATH.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data.get("weapon_name_rules") or {}


@st.cache_data(show_spinner=False)
def load_weapon_description_rules() -> dict:
    if not WEAPON_DESCRIPTION_RULES_PATH.exists():
        return {}
    try:
        raw = WEAPON_DESCRIPTION_RULES_PATH.read_text(encoding="utf-8-sig")
        data = json.loads(re.sub(r",\s*([}\]])", r"\1", raw))
    except (OSError, json.JSONDecodeError):
        return {}
    return data.get("weapon_description_rules") or {}


@st.cache_data(show_spinner=False)
def load_magic_weapon_ideas() -> dict:
    if not MAGIC_WEAPON_IDEAS_PATH.exists():
        return {}
    try:
        raw = MAGIC_WEAPON_IDEAS_PATH.read_text(encoding="utf-8-sig")
        data = json.loads(re.sub(r",\s*([}\]])", r"\1", raw))
    except (OSError, json.JSONDecodeError):
        return {}
    return data.get("magic_weapon_generation_rules") or {}


def weapon_base_name(weapon_base: dict) -> str:
    return name_case(weapon_base.get("noun") or weapon_base.get("base") or "Weapon")


def weapon_property_allowed(prop: object) -> bool:
    return str(prop or "").strip().lower() not in WEAPON_EXCLUDED_PROPERTIES


def weapon_property_flavor(properties: list[str], rules: dict, influence_key: str) -> str:
    influences = rules.get(influence_key) or {}
    aliases = {
        "two-handed": "two-handed",
        "two handed": "two-handed",
        "thrown": "thrown",
        "finesse": "finesse",
        "versatile": "versatile",
        "loading": "loading",
        "lash": "reach",
        "blowgun": "ranged",
        "returning": "thrown",
    }
    options = []
    for prop in properties:
        key = aliases.get(str(prop).strip().lower())
        if key and key in influences:
            options.extend(influences.get(key) or [])
    return str(random.choice(options)) if options else ""


def weapon_property_modifier(properties: list[str], rules: dict) -> str:
    return weapon_property_flavor(properties, rules, "property_influences")


def weapon_name_from_rules(weapon_base: dict, quality: str, properties: list[str]) -> str:
    base_name = weapon_base_name(weapon_base)
    rules = load_weapon_naming_rules()
    tiers = rules.get("tiers") or {}
    tier = tiers.get(quality) or tiers.get("Normal") or {}
    property_modifier = weapon_property_modifier(properties, rules)
    if property_modifier and property_modifier.lower() in base_name.lower():
        property_modifier = ""

    if quality == "Poor":
        adjectives = tier.get("adjectives") or ["rusty", "chipped", "battered"]
        return name_case(f"{random.choice(adjectives)} {base_name}")
    if quality == "Normal":
        return base_name
    if quality == "Fabulous":
        materials = tier.get("materials") or [material.title() for material in VALUABLE_MATERIALS]
        material = random.choice(materials)
        if property_modifier and random.random() < 0.2:
            material = property_modifier
        return name_case(f"{material} {base_name}")
    if quality == "Legendary":
        patterns = tier.get("patterns") or ["[proper_name] [weapon_base]", "The [epic_descriptor] [weapon_base]"]
        descriptor = property_modifier if property_modifier and random.random() < 0.5 else random.choice(
            tier.get("descriptors") or ["Dread", "Blessed", "Cursed"]
        )
        name = random.choice(patterns)
        replacements = {
            "[owner_name]": random.choice(tier.get("owner_names") or ["Old Ketha"]),
            "[title]": random.choice(tier.get("proper_names") or ["Widowbite"]),
            "[proper_name]": random.choice(tier.get("proper_names") or ["Widowbite"]),
            "[descriptor]": descriptor,
            "[epic_descriptor]": random.choice(tier.get("epic_descriptors") or ["Star-Forged"]),
            "[weapon_base]": base_name,
        }
        for token, value in replacements.items():
            name = name.replace(token, value)
        return name_case(name)
    return base_name


def pick_rule_value(tier: dict, key: str, fallback: list[str]) -> str:
    values = tier.get(key) or fallback
    return str(random.choice(values))


def weapon_property_sentence(detail: str, quality: str = "") -> str:
    text = str(detail or "").strip()
    lowered = text.lower()
    if quality == "Poor":
        poor_phrasing = {
            "adaptable in close quarters": "It was built for close work, though age has made it less dependable.",
            "balanced for changing grips": "It was made for changing grips, though it no longer moves cleanly.",
            "balanced for precise strikes": "It was once balanced for precise strikes.",
            "balanced to fly true": "It was made to fly true, though the wear shows.",
            "comfortable in one or both hands": "It was meant to sit comfortably in one or both hands.",
            "made for speed and accuracy": "It was made for speed, though its best days are past.",
            "marked with distance notches": "Old distance notches are still visible along it.",
            "suited to a practiced hand": "It was made for a practiced hand, though age has dulled that promise.",
            "weighted for throwing": "It was weighted for throwing, though the balance has suffered.",
        }
        if lowered in poor_phrasing:
            return poor_phrasing[lowered]
    phrasing = {
        "adaptable in close quarters": "It remains useful in close quarters.",
        "balanced for changing grips": "The grip shifts cleanly between one and two hands.",
        "balanced for precise strikes": "Its balance favors precise strikes.",
        "balanced to fly true": "Its weight carries it cleanly through the air.",
        "comfortable in one or both hands": "It sits comfortably in one or both hands.",
        "made for speed and accuracy": "It favors speed and accuracy.",
        "marked with distance notches": "Distance notches are marked along it.",
        "suited to a practiced hand": "It rewards a practiced hand.",
        "weighted for throwing": "Its weight favors a clean throw.",
    }
    if lowered in phrasing:
        return phrasing[lowered]
    if lowered.startswith("requiring "):
        return f"It takes {text[10:]} to use well."
    if lowered.startswith("too "):
        return f"Its size makes it {text}."
    if lowered.startswith(("balanced ", "weighted ", "suited ")):
        return f"It is {text}."
    if lowered.startswith("built "):
        return f"It is {text}."
    if lowered.startswith("made "):
        return f"It is {text}."
    if lowered.startswith("marked ") or lowered.startswith("fitted ") or lowered.startswith("worn "):
        return f"It is {text}."
    return f"It feels {text}."


def weapon_material_from_name(weapon_name: str) -> str:
    lowered_name = str(weapon_name or "").lower()
    material_options = []
    naming_tiers = (load_weapon_naming_rules().get("tiers") or {}).get("Fabulous") or {}
    description_tiers = (load_weapon_description_rules().get("tiers") or {}).get("Fabulous") or {}
    material_options.extend(naming_tiers.get("materials") or [])
    material_options.extend(description_tiers.get("materials") or [])
    for material in sorted({str(value) for value in material_options}, key=len, reverse=True):
        if material and material.lower() in lowered_name:
            return material
    return ""


def weapon_physical_words(base_name: str) -> dict[str, list[str]]:
    base = base_name.lower()
    if "sling" in base:
        return {
            "parts": ["cord", "pouch", "leather cup", "braid"],
            "damage_details": ["frayed cords", "a stretched pouch", "knotted repairs"],
            "plain_details": ["a worn leather pouch", "braided cords", "simple lead shot"],
            "craft_details": ["tight braiding", "a balanced pouch", "careful stitching"],
            "fabulous_details": ["colored cords", "silver-threaded braids", "a polished shot pouch"],
            "appearance_details": ["worn smooth by use", "coiled like a sleeping serpent"],
            "legendary_marks": ["knots no sailor admits to knowing", "names worked into the braid", "a saint's bead sewn into the pouch"],
        }
    if any(word in base for word in ["bow", "crossbow", "blowgun"]):
        return {
            "parts": ["stock", "limb", "string", "grip", "tube"],
            "damage_details": ["a fraying string", "a warped stock", "a cracked grip"],
            "plain_details": ["a smooth grip", "a practical draw", "plain fittings"],
            "craft_details": ["a perfect draw", "careful carving", "a polished stock"],
            "fabulous_details": ["delicate inlay", "a flawless draw", "subtle maker marks"],
            "appearance_details": ["polished by careful hands", "dark along its carved length"],
            "legendary_marks": ["a maker's mark carved near the grip", "names scratched along the stock", "a saint's seal burned into the wood"],
        }
    if "bolas" in base:
        return {
            "parts": ["cord", "knot", "weight", "braid"],
            "damage_details": ["frayed cords", "chipped weights", "knotted repairs"],
            "plain_details": ["simple weights", "braided cords", "a plain knot"],
            "craft_details": ["balanced weights", "tight braiding", "careful knots"],
            "fabulous_details": ["engraved weights", "silver-threaded cords", "ritual knots"],
            "appearance_details": ["coiled and heavy", "scarred by old impacts"],
            "legendary_marks": ["names etched into the weights", "ritual knots tied in black cord", "a saint's bead bound into the braid"],
        }
    if any(word in base for word in ["mace", "hammer", "club", "morningstar"]):
        return {
            "parts": ["head", "haft", "grip", "spikes"],
            "damage_details": ["a dented head", "a loose grip", "a cracked haft"],
            "plain_details": ["a sturdy haft", "plain iron fittings", "balanced weight"],
            "craft_details": ["a polished head", "a perfect balance", "careful metalwork"],
            "fabulous_details": ["fine inlay", "a polished striking head", "subtle maker marks"],
            "appearance_details": ["scarred by old battles", "dark around the striking head"],
            "legendary_marks": ["a maker's mark struck into the head", "names scratched into the haft", "a black jewel set below the grip"],
        }
    if any(word in base for word in ["spear", "pike", "javelin", "staff", "stave"]):
        return {
            "parts": ["shaft", "point", "grip", "haft"],
            "damage_details": ["a warped shaft", "a dull point", "frayed wrapping"],
            "plain_details": ["a sturdy shaft", "a plain grip", "balanced weight"],
            "craft_details": ["careful carving", "a perfect balance", "a polished shaft"],
            "fabulous_details": ["fine inlay", "subtle maker marks", "an elegant point"],
            "appearance_details": ["straight as a moonbeam", "scarred by old battles"],
            "legendary_marks": ["names carved along the shaft", "a saint's seal burned into the wood", "runes spiraling toward the point"],
        }
    if any(word in base for word in ["whip", "chain"]):
        return {
            "parts": ["lash", "links", "grip", "chain"],
            "damage_details": ["frayed wrapping", "loose links", "a cracked grip"],
            "plain_details": ["a plain grip", "oiled links", "balanced weight"],
            "craft_details": ["careful braiding", "polished links", "an elegant grip"],
            "fabulous_details": ["silver wire", "fine inlay", "subtle maker marks"],
            "appearance_details": ["coiled with patient menace", "dark along the links"],
            "legendary_marks": ["names worked into the lash", "runes stamped into the links", "a grip wrapped in funeral cloth"],
        }
    return {
        "parts": ["blade", "haft", "grip", "edge", "head", "guard"],
        "damage_details": [],
        "plain_details": [],
        "craft_details": [],
        "fabulous_details": [],
        "appearance_details": ["dark along the edge", "scarred by old battles", "too pristine for its age"],
        "legendary_marks": [],
    }


def weapon_specific_value(words: dict[str, list[str]], tier: dict, key: str, fallback: list[str]) -> str:
    specific = words.get(key) or []
    if specific:
        return str(random.choice(specific))
    return pick_rule_value(tier, key, fallback)


def weapon_description_from_rules(
    weapon_base: dict, weapon_name: str, quality: str, properties: list[str], material: str = ""
) -> str:
    base_name = weapon_base_name(weapon_base)
    physical_words = weapon_physical_words(base_name)
    rules = load_weapon_description_rules()
    tiers = rules.get("tiers") or {}
    tier = tiers.get(quality) or tiers.get("Normal") or {}
    pattern = random.choice(tier.get("patterns") or ["A practical [weapon_base]."])
    material_choice = weapon_material_from_name(weapon_name) or material or pick_rule_value(
        tier,
        "materials",
        ["silver", "black iron", "moonsteel", "starfall metal"],
    )
    material_choice = str(material_choice).lower()
    replacements = {
        "[weapon_name]": weapon_name,
        "[weapon_base]": base_name,
        "[poor_condition]": pick_rule_value(tier, "condition_words", ["worn", "battered", "rusty"]),
        "[damage_detail]": weapon_specific_value(
            physical_words, tier, "damage_details", ["a nicked edge", "a loose grip"]
        ),
        "[handling_flaw]": pick_rule_value(tier, "handling_flaws", ["awkward", "unbalanced"]),
        "[part]": random.choice(physical_words["parts"]),
        "[sensory_detail]": random.choice(["it smells faintly of oil and rust", "it creaks under pressure"]),
        "[history_hint]": random.choice(["the marks of careless owners", "signs of hard use"]),
        "[plain_detail]": weapon_specific_value(
            physical_words, tier, "plain_details", ["a plain grip", "a serviceable edge"]
        ),
        "[material]": material_choice,
        "[craft_detail]": weapon_specific_value(
            physical_words, tier, "craft_details", ["careful etching", "a perfect balance"]
        ),
        "[ornament_detail]": pick_rule_value(tier, "ornament_details", ["silver wire", "ancient maker marks"]),
        "[sensory_quality]": pick_rule_value(tier, "sensory_qualities", ["catches the torchlight"]),
        "[fabulous_detail]": random.choice(
            physical_words.get("fabulous_details") or ["fine inlay", "a flawless edge", "subtle maker marks"]
        ),
        "[legendary_material]": pick_rule_value(tier, "legendary_materials", ["star-forged"]),
        "[legendary_history]": pick_rule_value(tier, "legendary_histories", ["survived a forgotten war"]),
        "[legendary_mark]": weapon_specific_value(
            physical_words, tier, "legendary_marks", ["a maker's mark no smith admits to knowing"]
        ),
        "[supernatural_detail]": pick_rule_value(tier, "supernatural_details", ["gleams with a cold inner light"]),
        "[ominous_trait]": pick_rule_value(tier, "ominous_traits", ["never seems clean"]),
        "[appearance_detail]": random.choice(physical_words["appearance_details"]),
        "[legendary_power_hint]": random.choice(
            ["knows the blood of tyrants", "stirs when oaths are broken", "hungers for impossible foes"]
        ),
    }
    for token, value in replacements.items():
        pattern = pattern.replace(token, value)
    detail = weapon_property_flavor(properties, rules, "property_description_influences")
    if detail:
        pattern = f"{pattern} {weapon_property_sentence(detail, quality)}"
    if base_name.lower() not in pattern.lower():
        pattern = f"{pattern} It is a {base_name}."
    return re.sub(r"\s+", " ", pattern).strip()


def weapon_base_from_name(name: str, weapon_bases: list[dict]) -> dict:
    lowered_name = str(name or "").lower()
    matches = sorted(
        weapon_bases,
        key=lambda base: len(str(base.get("noun") or base.get("base") or "")),
        reverse=True,
    )
    for weapon_base in matches:
        base_name = str(weapon_base.get("noun") or weapon_base.get("base") or "").lower()
        if base_name and re.search(rf"\b{re.escape(base_name)}\b", lowered_name):
            return weapon_base
    return {}


def weapon_base_by_display_name(name: str, weapon_bases: list[dict]) -> dict:
    requested = str(name or "").strip().lower()
    for weapon_base in weapon_bases:
        if weapon_base_name(weapon_base).lower() == requested:
            return weapon_base
    return {}


def armor_base_name(armor_base: dict) -> str:
    return name_case(armor_base.get("name") or "Armor")


def armor_base_by_display_name(name: str, armor_bases: list[dict]) -> dict:
    requested = str(name or "").strip().lower()
    for armor_base in armor_bases:
        if armor_base_name(armor_base).lower() == requested:
            return armor_base
    return {}


def armor_base_from_name(name: str, armor_bases: list[dict]) -> dict:
    lowered_name = str(name or "").lower()
    matches = sorted(armor_bases, key=lambda base: len(str(base.get("name") or "")), reverse=True)
    for armor_base in matches:
        base_name = str(armor_base.get("name") or "").lower()
        if base_name and re.search(rf"\b{re.escape(base_name)}\b", lowered_name):
            return armor_base
    return {}


def armor_rule_key(armor_base: dict) -> str:
    identity = f"{armor_base.get('name', '')} {armor_base.get('base_armor', '')}".lower().replace("-", " ")
    if "mithral" in identity:
        return ""
    if "plate mail" in identity:
        return "plate mail"
    if "chainmail" in identity or "chain mail" in identity:
        return "chainmail"
    return ""


def armor_base_available_for_quality(armor_base: dict, quality: str) -> bool:
    is_mithral = "mithral" in armor_base_name(armor_base).lower()
    return not is_mithral or quality in {"Fabulous", "Legendary"}


def armor_bases_for_quality(quality: str) -> list[dict]:
    return [base for base in load_foundry_armor_bases() if armor_base_available_for_quality(base, quality)]


def armor_rule_properties(armor_base: dict) -> tuple[list[str], list[str]]:
    rule = ARMOR_BASE_PROPERTY_RULES.get(armor_rule_key(armor_base), {})
    return list(rule.get("labels") or []), list(rule.get("refs") or [])


def is_mithral_armor(armor_base: dict) -> bool:
    identity = f"{armor_base.get('name', '')} {armor_base.get('base_armor', '')}".lower()
    return "mithral" in identity


def armor_feature_for_quality(quality: str) -> str:
    if quality not in {"Fabulous", "Legendary"}:
        return ""
    return random.choice(ARMOR_FEATURES)


def inspired_armor_benefit(quality: str) -> str:
    if quality != "Legendary":
        return ""
    return random.choice(ARMOR_BENEFITS)


def inspired_armor_curse(cursed: bool) -> str:
    if not cursed:
        return ""
    return random.choice(ARMOR_CURSES)


def armor_legendary_hint(effect: str, armor_base: dict) -> str:
    base_name = armor_base_name(armor_base).lower()
    is_shield = "shield" in base_name
    lower = str(effect or "").lower()
    if "deflect a ranged attack" in lower:
        if is_shield:
            return random.choice(
                [
                    "Its face is layered with chevroned steel, as if every ridge were shaped to turn arrows aside.",
                    "Tiny silver arrows are etched around the rim, each one bent before it reaches the center.",
                ]
            )
        return random.choice(
            [
                "Narrow plates overlap at odd angles, giving missiles no clean place to land.",
                "The outer plates are traced with arrowhead marks that split and curl away from the heart.",
            ]
        )
    if "stabilize" in lower or "death timers" in lower or "fall to 0 hp" in lower:
        if is_shield:
            return random.choice(
                [
                    "A small sunburst is carved into the boss, its rays worn bright by many desperate hands.",
                    "Red enamel fills old grooves along the rim, forming the shape of closing wounds.",
                    "Healer's marks circle the handgrip where only the bearer would see them.",
                ]
            )
        return random.choice(
            [
                "A small sunburst is worked over the heart, its rays worn bright by many desperate hands.",
                "The lining is stitched with red thread in the shape of closing wounds.",
                "Old healer's marks run along the inner straps where only the wearer would feel them.",
            ]
        )
    if "knocked prone" in lower or "forced movement" in lower:
        return random.choice(
            [
                "Heavy rootlike patterns curl down its lower edge, giving it the look of something that refuses to move.",
                "The metal is stamped with mountain glyphs and broad-footed stances.",
                "Its weight settles strangely when lifted, as though the ground itself recognizes it.",
            ]
        )
    if "undetected" in lower:
        return random.choice(
            [
                "Small mirrored studs catch movement at the edge of sight, even where torchlight fails.",
                "Watchful eyes are hidden in the tooling, almost invisible until one notices them staring back.",
                "A faint silver line runs around the collar and shoulders, brightening when shadows shift nearby.",
            ]
        )
    if "diabolic" in lower or "fire" in lower or "lava" in lower or "magma" in lower:
        return random.choice(
            [
                "Blackened plates are lined with red script that stays warm without burning the hand.",
                "Ash-dark metal and infernal letters coil around it like banked embers.",
                "The surface is smoke-stained, but the marks beneath shine like cooled lava.",
            ]
        )
    if "curse" in lower:
        return random.choice(
            [
                "Broken hex marks are hammered flat beneath a ring of clean silver.",
                "Warding knots cover the straps, each one crossing over an older, uglier symbol.",
                "A pale sigil at the clasp seems to swallow nearby scratches and stains.",
            ]
        )
    if "advantage on all attacks" in lower:
        return random.choice(
            [
                "Gold battle-script runs along the edges, brightening where a warrior's arms would tense.",
                "Its fittings are shaped like striking talons, all angled forward.",
                "Thin red enamel lines point toward the wearer's weapon hand like a command to advance.",
            ]
        )
    if "poison" in lower:
        return random.choice(
            [
                "Green-black serpents coil through the trim, their fangs capped in dull silver.",
                "The inner lining is marked with tiny antivenom sigils and faded apothecary stamps.",
                "A pattern of thorned vines circles it, each leaf etched with a healer's mark.",
            ]
        )
    if "celestial" in lower or "fly" in lower:
        return random.choice(
            [
                "White feather shapes are chased into the shoulders, light enough to seem almost raised.",
                "Its pale fittings catch the air like folded wings.",
                "A line of star-bright script runs across the back where wings might unfold.",
            ]
        )
    if "critical hits" in lower:
        return random.choice(
            [
                "The plates are thickest where a killing blow would seek the heart.",
                "Old dents gather around its strongest points, each one stopped short of the vital places.",
                "A dwarvish ward of turning is carved over the breast, deep and sure.",
            ]
        )
    if "damage of 3" in lower:
        return random.choice(
            [
                "The surface is covered in tiny overlapping scales that deaden light taps and glancing cuts.",
                "Soft padding beneath the plates gives under pressure, then settles back into shape.",
                "Small dents vanish into the pattern, as if lesser blows never quite matter to it.",
            ]
        )
    if "str or con" in lower or "fear" in lower or "exhaustion" in lower:
        return random.choice(
            [
                "Bold knotwork circles the chest and shoulders, the old sign of endurance under trial.",
                "A stern maker's oath is stamped inside the collar where it rests against the throat.",
                "The piece feels steady in the hands, with iron-gray marks of resolve worked into every clasp.",
            ]
        )
    return armor_feature_sentence(armor_feature_for_quality("Legendary"), is_shield)


def merge_unique(values: list[str]) -> list[str]:
    merged = []
    seen = set()
    for value in values:
        key = str(value).lower()
        if value and key not in seen:
            merged.append(value)
            seen.add(key)
    return merged


def armor_name_from_rules(armor_base: dict, quality: str) -> str:
    base_name = armor_base_name(armor_base)
    if quality == "Poor":
        return name_case(f"{random.choice(['Dented', 'Scuffed', 'Patched', 'Weathered'])} {base_name}")
    if quality == "Fabulous":
        if "mithral" in base_name.lower():
            return base_name
        material = random.choice(["Black Iron", "Silver-Edged", "Dwarven", "Elven"])
        if material.lower() in base_name.lower():
            return base_name
        return name_case(f"{material} {base_name}")
    if quality == "Legendary":
        return name_case(
            random.choice(
                [
                    f"The {random.choice(['Oathbound', 'King-Warded', 'Saint-Kept'])} {base_name}",
                    f"{random.choice(['Bulwark', 'Dawnward', 'Griefguard'])} {base_name}",
                    f"{random.choice(['Old Ketha', 'Saint Odran', 'The Red Nun'])}'s {base_name}",
                ]
            )
        )
    return base_name


def armor_feature_sentence(feature: str, is_shield: bool) -> str:
    if not feature:
        return ""
    if feature.endswith((".", "!", "?")):
        return feature
    subject_surface = (
        random.choice(["the boss", "the rim", "the shield face"])
        if is_shield
        else random.choice(["the breastplate", "the shoulders", "the plates"])
    )
    if "sound" in feature:
        return "A faint sound of surf seems to follow each shift of its weight."
    if "burned smell" in feature:
        return "Its scorched edges still carry the dry smell of old fire."
    if "weeping blood" in feature:
        return f"Thin red lines seep across {subject_surface}, too deliberate to look like rust."
    if "tree sap" in feature:
        return f"Slow beads of tree sap gather along {subject_surface}, no matter how often it is wiped clean."
    if "lasting frost" in feature:
        return f"A skin of frost clings to {subject_surface}, cold enough to fog the air near it."
    if "blurry" in feature:
        return "Its edges seem to blur whenever they are not looked at directly."
    return random.choice(
        [
            f"The maker built the design around {feature} without softening its practical shape.",
            f"It bears {feature}, unmistakable at a glance but still ready for hard use.",
            f"The detail that lingers in memory is {feature}, placed where it catches both light and attention.",
        ]
    )


def sentence_item_name(name: str) -> str:
    if str(name or "").startswith("The "):
        return "the " + str(name)[4:]
    return name


def armor_description(armor_base: dict, armor_name: str, quality: str, feature: str = "") -> str:
    base_name = armor_base_name(armor_base)
    sentence_name = sentence_item_name(armor_name)
    is_shield = "shield" in base_name.lower()
    subject = "shield" if is_shield else "armor"
    feature_text = armor_feature_sentence(feature, is_shield)
    if quality == "Poor":
        flaw = random.choice(
            [
                "dents along the edge and straps stretched past their best years",
                "patched lining, old field repairs, and a few places where the fit has gone crooked",
                "scuffed fittings and repairs made for speed rather than beauty",
                "hard wear from bad roads, wet camps, and hurried maintenance",
            ]
        )
        return random.choice(
            [
                f"This {subject} has {flaw}. It will still serve, though every buckle and plate asks to be checked twice.",
                f"The {subject} has survived more use than care, with {flaw}. It is practical equipment, not a thing anyone would show off.",
                f"Someone kept this {subject} in service past its proud years. Its {flaw} make it dependable only in the most generous sense.",
            ]
        )
    if quality == "Normal":
        detail = random.choice(
            [
                "plain fittings and the honest weight of daily use",
                "well-set straps, clean joins, and no unnecessary flourish",
                "a practical finish that favors the road over the hall",
                "steady workmanship from someone who expected it to see trouble",
            ]
        )
        return random.choice(
            [
                f"This {base_name} is built around {detail}. It has the quiet confidence of gear made to be worn, repaired, and worn again.",
                f"The {base_name} is ordinary in the useful sense: {detail}, with nothing fragile or fussy about it.",
                f"There is no ceremony to this {base_name}, just {detail}. It feels ready for the road rather than the display rack.",
            ]
        )
    if quality == "Fabulous":
        return random.choice(
            [
                f"{armor_name} has the clean fit of a masterwork piece. {feature_text} It looks valuable, but not too delicate for use.",
                f"The craft in {sentence_name} shows in the way it sits, moves, and catches the light. {feature_text} Nothing about it feels pasted on for show.",
                f"{armor_name} feels like battlefield gear commissioned by someone with taste. {feature_text} The result is handsome without becoming fragile.",
            ]
        )
    mark = random.choice(["a saint's seal", "old royal marks", "runes worked into the rim", "a maker's mark from a lost forge"])
    return random.choice(
        [
            f"{armor_name} bears {mark}, half-hidden by age and careful upkeep. {feature_text} It feels less like treasure than a surviving piece of history.",
            f"Old hands made {sentence_name}, and later generations seem to have feared changing it too much. {feature_text} That detail feels like part of its legend now.",
            f"There is ceremony in {sentence_name}, but also the blunt promise of protection. {feature_text} Whatever battles made it famous, they do not feel finished.",
        ]
    )


def magic_idea_table(name: str) -> list[object]:
    ideas = load_magic_weapon_ideas()
    table = ((ideas.get(name) or {}).get("table") or []) if isinstance(ideas, dict) else []
    return table if isinstance(table, list) else []


def inspired_weapon_effect(quality: str, weapon_name: str) -> str:
    benefits = magic_idea_table("weapon_benefit")
    source = str(random.choice(benefits)) if benefits else ""
    lower = source.lower()
    if "ignites" in lower or "damage" in lower and "1d4" in lower:
        return "Once per day, the weapon can flare with violent power for 5 rounds, dealing +1d4 damage."
    if "wild animal" in lower:
        return "Once per day, the bearer may make a DC 15 CHA check to cow, calm, or command a wild animal within far range."
    if "true name" in lower:
        return "On a hit, the weapon whispers a fragment of the target's True Name or hidden nature."
    if "energy bolt" in lower:
        return "Once per combat, the bearer may loose a near-range bolt of force with DEX for 1d6 damage."
    if "deflect" in lower:
        return "Once per day, the bearer may turn aside a melee attack that would otherwise hit."
    if "regain" in lower or "slay" in lower:
        return "When the weapon drops a creature to 0 HP, the bearer regains 1d6 HP."
    if "initiative" in lower:
        return "The bearer gains advantage on initiative rolls while the weapon is ready."
    if "thrown" in lower or "returns" in lower:
        return "The weapon can be hurled to near range and returns to the bearer after the attack."
    if "double damage" in lower:
        enemy = random.choice(["undead", "demons", "dragons"])
        return f"The weapon deals double damage against {enemy}."
    if "natural 1" in lower:
        return "Once per session, the bearer may reroll a natural 1 on an attack with this weapon."
    if "cut" in lower or "smash" in lower or "material" in lower:
        return "Once per day, the weapon can bite through an object or barrier no mundane weapon should breach."
    return random.choice(WEAPON_SPECIAL_EFFECTS)


def inspired_weapon_curse(weapon_name: str) -> str:
    curses = magic_idea_table("weapon_curse")
    source = str(random.choice(curses)) if curses else ""
    lower = source.lower()
    if "cannot see" in lower:
        creature = random.choice(["undead", "demons", "snakes", "spiders"])
        return f"While bearing it, the wielder cannot perceive {creature} until they attack or are touched."
    if "gemstones" in lower:
        return "The wielder feels a gnawing compulsion to swallow gemstones they could reasonably claim."
    if "straw doll" in lower:
        return "Each day, the wielder must burn a crude doll or the weapon's magic sleeps until the next dawn."
    if "light source" in lower:
        return "Flames and lanterns held by the wielder sputter out as soon as the weapon is drawn."
    if "praise" in lower or "god" in lower:
        return "The wielder must loudly praise a god whenever they see a holy symbol."
    if "venomous" in lower:
        return "Venomous creatures show unnatural hatred for the wielder and choose them when able."
    if "rat" in lower:
        return "At midnight, the wielder becomes a rat for one hour unless protected by strong magic."
    if "swimming" in lower:
        return "Swimming checks made by the wielder become extreme, DC 18."
    if "gold" in lower:
        return "Gold burns the wielder's bare skin like a coal."
    if "blood daily" in lower:
        return "The weapon must taste fresh blood each day or its magic goes dormant until it does."
    if "armor" in lower:
        return "The wielder cannot benefit from armor while carrying the weapon openly."
    if "possess" in lower:
        return "In moments of stress, the weapon may contest the wielder's CHA with a +2 bonus to seize control briefly."
    return random.choice(ITEM_TYPE_PROFILES["weapon"]["drawbacks"])


def apply_weapon_quality(quality: str, damage: str, name: str) -> tuple[str, str, int, int, str, str]:
    material = ""
    attack_bonus = 0
    damage_bonus = 0
    special_effect = ""
    adjusted_damage = damage
    adjusted_name = name
    if quality == "Poor":
        adjusted_damage = dice_step(damage, -1)
    elif quality == "Fabulous":
        material = weapon_material_from_name(name)
        choice = random.choice(["bonus", "bonus", "bonus", "special"])
        if choice == "bonus":
            damage_bonus = 1
        else:
            special_effect = inspired_weapon_effect(quality, name)
    elif quality == "Legendary":
        material = weapon_material_from_name(name) or random.choice(VALUABLE_MATERIALS)
        damage_bonus = 1
        special_effect = inspired_weapon_effect(quality, name)
    return adjusted_damage, adjusted_name, attack_bonus, damage_bonus, material, special_effect


def generate_item(
    prompt: str,
    item_type: str,
    refs: list[SourceRef],
    name_override: str = "",
    quality: str = "Normal",
    cursed: bool = False,
    weapon_base_override: str = "",
    treasure_category_override: str = "",
    armor_base_override: str = "",
    scroll_wand_base_override: str = "",
) -> Item:
    mood = random.choice(MOODS)
    requested_item_type = str(item_type or "").strip().lower()
    item_type = canonical_item_type(item_type)
    if is_basic_treasure_type(item_type):
        return generate_treasure(item_type, quality, refs, name_override, treasure_category_override)

    profile_key = item_profile_key(item_type)
    profile = ITEM_TYPE_PROFILES.get(profile_key, ITEM_TYPE_PROFILES["curio"])
    requested_name = clean_name(name_override)
    if profile_key == "potion":
        return generate_potion_item(refs, quality, requested_name)
    if profile_key == "armor":
        armor_bases = armor_bases_for_quality(quality)
        armor_requested_name = requested_name
        if "mithral" in armor_requested_name.lower() and quality not in {"Fabulous", "Legendary"}:
            armor_requested_name = ""
        requested_armor_base = armor_base_from_name(armor_requested_name, armor_bases)
        selected_armor_base = armor_base_by_display_name(armor_base_override, armor_bases)
        armor_base = requested_armor_base or selected_armor_base or (random.choice(armor_bases) if armor_bases else {})
        generated_name = armor_name_from_rules(armor_base, quality) if armor_base else title_from_prompt(prompt)
        name = armor_requested_name or generated_name or "Armor"
        armor_effect = inspired_armor_benefit(quality)
        armor_feature = ""
        if armor_base:
            armor_feature = (
                armor_legendary_hint(armor_effect, armor_base)
                if quality == "Legendary" and armor_effect
                else armor_feature_for_quality(quality)
            )
        description = armor_description(armor_base, name, quality, armor_feature) if armor_base else ""
        rule_property_labels, rule_property_refs = armor_rule_properties(armor_base)
        properties = merge_unique(list(armor_base.get("properties", [])) + rule_property_labels)
        armor_export_properties = merge_unique(list(armor_base.get("export_properties", [])) + rule_property_refs)
        is_shield = "shield" in armor_base_name(armor_base).lower()
        is_mithral = is_mithral_armor(armor_base)
        armor_ac_base = int(armor_base.get("ac_base") or 0)
        armor_ac_modifier = int(armor_base.get("ac_modifier") or 0)
        if quality == "Poor":
            if is_shield:
                armor_ac_modifier = max(0, armor_ac_modifier - 1)
            else:
                armor_ac_base = max(0, armor_ac_base - 1)
        elif quality in {"Fabulous", "Legendary"} and not is_mithral:
            if is_shield:
                armor_ac_modifier += 1
            else:
                armor_ac_base += 1
        price_gp = armor_quality_price(quality)
        return Item(
            name=name,
            item_type=item_type,
            quality=quality,
            rarity=quality_rarity(quality),
            description=description,
            slot="shield hand" if is_shield else "armor",
            price_gp=price_gp,
            charges=0,
            activation="worn",
            duration="while worn",
            recharge="none",
            base_armor=armor_base.get("base_armor", ""),
            armor_ac_base=armor_ac_base,
            armor_ac_modifier=armor_ac_modifier,
            armor_ac_attribute=armor_base.get("ac_attribute", ""),
            armor_img=armor_base.get("img", ""),
            armor_export_properties=armor_export_properties,
            slots_used=int(armor_base.get("slots") or 1),
            properties=properties,
            effect=armor_effect,
            drawback=inspired_armor_curse(cursed),
            source_refs=source_ref_dicts(refs),
            foundry={
                "type": "item",
                "system": {
                    "itemType": item_type,
                    "rarity": quality_rarity(quality),
                },
            },
        )

    if profile_key == "scroll" and item_type == SCROLLS_WANDS_TYPE:
        base_type = "Wand" if str(scroll_wand_base_override or "").strip().lower() == "wand" else "Scroll"
        kind_name = base_type.lower()
        is_placeholder = scroll_wand_placeholder(base_type, quality)
        eligible_spells = spells_for_scroll_wand(base_type, quality)
        chosen_spell = spell_from_requested_name(requested_name, eligible_spells) or (
            random.choice(eligible_spells) if eligible_spells else {}
        )
        if is_placeholder or not chosen_spell:
            placeholder_name = f"{base_type} Placeholder"
            return Item(
                name=requested_name or placeholder_name,
                item_type=item_type,
                quality=quality,
                rarity=quality_rarity(quality),
                description="Placeholder for future additions.",
                slot="held" if kind_name == "wand" else "carried",
                price_gp=treasure_quality_price(quality),
                charges=0,
                activation="none",
                duration="none",
                recharge="none",
                scroll_wand_kind=kind_name,
                placeholder=True,
                source_refs=source_ref_dicts(refs),
                foundry={"type": "item", "system": {"itemType": item_type, "rarity": quality_rarity(quality)}},
            )
        name = f"{base_type} of {chosen_spell['name']}"
        wand_uses = wand_uses_for_quality(quality) if kind_name == "wand" else 0
        spell_tier = int(chosen_spell.get("tier") or 0)
        spell_item_curse = poor_spell_item_curse(spell_tier) if quality == "Poor" else ""
        return Item(
            name=name,
            item_type=item_type,
            quality=quality,
            rarity=quality_rarity(quality),
            description=chosen_spell.get("description", ""),
            slot="held" if kind_name == "wand" else "carried",
            price_gp=treasure_quality_price(quality),
            charges=wand_uses,
            activation="action",
            duration="spell",
            recharge="none",
            range=chosen_spell.get("range", "close"),
            scroll_wand_kind=kind_name,
            spell_name=chosen_spell.get("name", ""),
            spell_class=list(chosen_spell.get("class") or []),
            spell_tier=spell_tier,
            spell_img=chosen_spell.get("img", ""),
            spell_duration=chosen_spell.get("duration") or {"type": "instant", "value": 1},
            spell_range=chosen_spell.get("range", "close"),
            wand_uses=wand_uses,
            drawback=spell_item_curse,
            source_refs=source_ref_dicts(refs),
            foundry={"type": "item", "system": {"itemType": item_type, "rarity": quality_rarity(quality)}},
        )

    weapon_bases = load_foundry_weapon_bases() if profile_key == "weapon" else []
    requested_weapon_base = weapon_base_from_name(requested_name, weapon_bases)
    selected_weapon_base = weapon_base_by_display_name(weapon_base_override, weapon_bases)
    weapon_base = requested_weapon_base or selected_weapon_base or (
        random.choice(weapon_bases) if weapon_bases else {}
    )
    noun = weapon_base.get("noun") or random.choice(profile["nouns"])
    scroll_wand_kind = ""
    if profile_key == "scroll" and item_type == SCROLLS_WANDS_TYPE:
        requested_base_type = str(scroll_wand_base_override or "").strip().lower()
        if requested_base_type == "wand" or requested_item_type == "wand" or "wand" in requested_name.lower():
            noun = "wand"
        elif requested_base_type == "scroll" or requested_item_type == "scroll" or "scroll" in requested_name.lower():
            noun = "scroll"
        scroll_wand_kind = "wand" if noun == "wand" else "scroll"
    weapon_properties = list(weapon_base.get("properties", []))
    if profile_key == "weapon":
        generated_name = weapon_name_from_rules(weapon_base, quality, weapon_properties)
    else:
        generated_name = title_from_prompt(prompt) or f"{mood.title()} {noun.title()}"
    name = requested_name or generated_name
    rarity = quality_rarity(quality)
    table_notes = roll_from_tables()
    effect = "" if profile_key == "weapon" else random.choice(profile["effects"])
    if table_notes and effect:
        effect = f"{effect} Table spark: {table_notes[0]}."
    if cursed and profile_key == "weapon":
        drawback = inspired_weapon_curse(name)
    else:
        drawback = random.choice(profile["drawbacks"]) if cursed else ""
    charges = 0 if profile_key in {"armor", "weapon", "tool"} else random.choice([0, 1, 1, 3])
    activation = random.choice(["action", "use", "worn", "held"])
    duration = random.choice(["instant", "1 round", "1d4 rounds", "until next rest", "session"])
    recharge = "none" if charges == 0 else random.choice(["dawn", "session", "never"])
    damage = weapon_base.get("damage", "")
    two_handed_damage = weapon_base.get("two_handed", "")
    item_range = weapon_base.get("range", "")
    base_weapon = weapon_base.get("base", "") or (weapon_base_name(weapon_base).lower() if weapon_base else "")
    properties = weapon_properties
    attack_bonus = 0
    damage_bonus = 0
    material = ""
    special_effect = ""
    description = ""
    if profile_key == "weapon":
        damage, name, attack_bonus, damage_bonus, material, special_effect = apply_weapon_quality(quality, damage, name)
        material = weapon_material_from_name(name) or material
        effect = special_effect
        description = weapon_description_from_rules(weapon_base, name, quality, properties, material)
    return Item(
        name=name,
        item_type=item_type,
        quality=quality,
        rarity=rarity,
        description=description,
        slot="held" if scroll_wand_kind == "wand" else random.choice(profile["slots"]),
        price_gp=item_quality_price(quality),
        charges=charges,
        activation=activation,
        duration=duration,
        recharge=recharge,
        damage=damage,
        two_handed_damage=two_handed_damage,
        range=item_range,
        base_weapon=base_weapon,
        material=material,
        attack_bonus=attack_bonus,
        damage_bonus=damage_bonus,
        special_effect=special_effect,
        weapon_img=weapon_base.get("img", ""),
        properties=properties,
        scroll_wand_kind=scroll_wand_kind,
        effect=effect,
        drawback=drawback,
        source_refs=source_ref_dicts(refs),
        foundry={
            "type": "item",
            "system": {
                "itemType": item_type,
                "rarity": rarity,
            },
        },
    )


def weighted_choice(weight_map: dict[str, float]) -> str:
    positive = [(key, max(0.0, float(weight))) for key, weight in weight_map.items()]
    total = sum(weight for _, weight in positive)
    if total <= 0:
        return random.choice(list(weight_map.keys()))
    roll = random.uniform(0, total)
    upto = 0.0
    for key, weight in positive:
        upto += weight
        if roll <= upto:
            return key
    return positive[-1][0]


def normalized_treasure_locale(locale: object) -> str:
    requested = str(locale or "dungeon").strip().lower()
    if requested in TREASURE_LOCALE_RULES:
        return requested
    for locale_key in TREASURE_LOCALE_RULES:
        if locale_key in requested:
            return locale_key
    return "dungeon"


def normalized_treasure_size(treasure_size: object) -> str:
    requested = str(treasure_size or "medium").strip().lower()
    return requested if requested in TREASURE_SIZE_RULES else "medium"


def normalized_danger_level(danger_level: object) -> str:
    requested = str(danger_level or "normal").strip().lower()
    return requested if requested in TREASURE_DANGER_RULES else "normal"


def normalized_treasure_level(level: object) -> int:
    return max(0, min(10, int(level or 0)))


def treasure_level_band(level: int) -> dict:
    for band in TREASURE_LEVEL_BANDS:
        if level <= int(band["max_level"]):
            return band
    return TREASURE_LEVEL_BANDS[-1]


def shifted_quality_weights(weights: dict[str, int], shift: int) -> dict[str, int]:
    qualities = ITEM_QUALITIES
    shifted = {quality: 0 for quality in qualities}
    for quality, weight in weights.items():
        if quality not in qualities:
            continue
        target_index = max(0, min(len(qualities) - 1, qualities.index(quality) + shift))
        shifted[qualities[target_index]] += int(weight)
    return shifted


def level_scaling(level: int, treasure_size: str = "medium", danger_level: str = "normal") -> dict:
    level = normalized_treasure_level(level)
    size_rule = TREASURE_SIZE_RULES.get(treasure_size, TREASURE_SIZE_RULES["medium"])
    danger_rule = TREASURE_DANGER_RULES.get(danger_level, TREASURE_DANGER_RULES["normal"])
    band = treasure_level_band(level)
    shift = int(size_rule["quality_shift"]) + int(danger_rule["quality_shift"])
    return {
        "magic_bonus": int(band["magic_bonus"]) + int(size_rule["magic_bonus"]) + int(danger_rule["magic_bonus"]),
        "quality_weights": shifted_quality_weights(band["quality"], shift),
        "curse_chance": float(danger_rule["curse_chance"]),
    }


def locale_weighting(locale: object) -> dict:
    locale_key = normalized_treasure_locale(locale)
    return TREASURE_LOCALE_RULES.get(locale_key, TREASURE_LOCALE_RULES["dungeon"])


def treasure_category_weights(level: int, locale: object, treasure_size: str, danger_level: str) -> dict[str, float]:
    scaling = level_scaling(level, treasure_size, danger_level)
    locale_rules = locale_weighting(locale)
    weights = {}
    for category_key, category_rules in TREASURE_CATEGORY_TABLE.items():
        weight = float(category_rules["base_weight"])
        level_sensitivity = float(category_rules.get("level_sensitivity", 0.0))
        weight *= 1 + (max(-50, scaling["magic_bonus"]) / 100.0 * level_sensitivity)
        weight *= float(locale_rules.get("category_multipliers", {}).get(category_key, 1.0))
        weights[category_key] = max(1.0, weight)
    return weights


def treasure_basic_category(locale: object) -> str:
    locale_rules = locale_weighting(locale)
    weights = {category: 1.0 for category in TREASURE_CATEGORIES}
    for category, multiplier in locale_rules.get("treasure_categories", {}).items():
        if category in weights:
            weights[category] *= float(multiplier)
    return weighted_choice(weights)


def treasure_basic_name_override(locale: object, category: str, quality: str) -> str:
    locale_key = normalized_treasure_locale(locale)
    object_options = {
        "forest": {
            "Coins": ["oak lockbox of silver", "moldy wooden coin box"],
            "Gemstones": ["opal", "emerald chip", "black pearl"],
            "Jewelry": ["pendant", "torc", "scarab pin"],
            "Art Objects": ["ancient vase", "tapestry", "sculpture"],
            "Religious Relics": ["holy symbol", "idol figure", "votive plaque"],
            "Luxury Goods": ["spidersilk cloak", "bestiary", "masterwork lyre"],
            "Curiosities": ["amber-preserved creature", "strange egg", "taxidermied beast"],
            "Monster Components": ["unicorn horn", "griffon egg", "basilisk egg", "wyvern specimen"],
        },
        "dungeon": {
            "Coins": ["small chest of gold", "moldy wooden coin box"],
            "Gemstones": ["sapphire fragment", "diamond", "black pearl"],
            "Jewelry": ["ring", "circlet", "locket"],
            "Art Objects": ["ancient vase", "statue", "stained glass panel"],
            "Religious Relics": ["censer", "idol figure", "shrine bell"],
            "Luxury Goods": ["bestiary", "game pieces", "ivory dice"],
            "Curiosities": ["meteorite fragment", "strange egg", "exotic monster part"],
            "Monster Components": ["minotaur hoof", "basilisk egg", "dragon scale"],
        },
        "swamp": {
            "Coins": ["moldy wooden coin box", "pouch of copper coins"],
            "Gemstones": ["black pearl", "opal", "emerald chip"],
            "Jewelry": ["locket", "pendant", "scarab pin"],
            "Art Objects": ["ancient vase", "sculpture"],
            "Religious Relics": ["idol figure", "votive plaque"],
            "Luxury Goods": ["spidersilk cloak", "bestiary"],
            "Curiosities": ["amber-preserved creature", "strange egg", "taxidermied beast"],
            "Monster Components": ["wyvern specimen", "cockatrice egg", "basilisk egg"],
        },
        "mountain": {
            "Coins": ["oak lockbox of silver", "small chest of gold"],
            "Gemstones": ["diamond", "sapphire fragment", "ruby"],
            "Jewelry": ["torc", "circlet", "ring"],
            "Art Objects": ["statue", "sculpture", "golden bowl"],
            "Religious Relics": ["shrine bell", "holy symbol"],
            "Luxury Goods": ["game pieces", "ivory dice", "bestiary"],
            "Curiosities": ["meteorite fragment", "strange egg"],
            "Monster Components": ["dragon scale", "minotaur hoof", "griffon egg"],
        },
        "urban": {
            "Coins": ["small chest of gold", "oak lockbox of silver", "pouch of copper coins"],
            "Gemstones": ["ruby", "diamond", "sapphire fragment"],
            "Jewelry": ["necklace", "ring", "locket", "circlet"],
            "Art Objects": ["oil painting", "tapestry", "golden bowl"],
            "Religious Relics": ["holy symbol", "censer", "votive plaque"],
            "Luxury Goods": ["silk robes", "ivory dice", "game pieces", "masterwork lyre"],
            "Curiosities": ["clockwork toy", "meteorite fragment"],
            "Monster Components": ["dragon scale", "unicorn horn"],
        },
        "desert": {
            "Coins": ["small chest of gold", "pouch of copper coins"],
            "Gemstones": ["ruby", "opal", "diamond"],
            "Jewelry": ["scarab pin", "circlet", "torc"],
            "Art Objects": ["ancient vase", "golden bowl", "statue"],
            "Religious Relics": ["idol figure", "votive plaque", "holy symbol"],
            "Luxury Goods": ["silk robes", "ivory dice", "game pieces"],
            "Curiosities": ["strange egg", "meteorite fragment", "amber-preserved creature"],
            "Monster Components": ["dragon scale", "basilisk egg", "wyvern specimen"],
        },
        "coast": {
            "Coins": ["small chest of gold", "oak lockbox of silver"],
            "Gemstones": ["black pearl", "opal", "sapphire fragment"],
            "Jewelry": ["necklace", "pendant", "locket"],
            "Art Objects": ["stained glass panel", "sculpture", "golden bowl"],
            "Religious Relics": ["shrine bell", "holy symbol", "votive plaque"],
            "Luxury Goods": ["silk robes", "masterwork lyre", "game pieces"],
            "Curiosities": ["strange egg", "taxidermied beast", "amber-preserved creature"],
            "Monster Components": ["griffon egg", "wyvern specimen", "dragon scale"],
        },
        "arctic": {
            "Coins": ["oak lockbox of silver", "moldy wooden coin box"],
            "Gemstones": ["diamond", "sapphire fragment", "opal"],
            "Jewelry": ["torc", "pendant", "ring"],
            "Art Objects": ["sculpture", "statue"],
            "Religious Relics": ["idol figure", "holy symbol"],
            "Luxury Goods": ["spidersilk cloak", "bestiary"],
            "Curiosities": ["taxidermied beast", "strange egg", "meteorite fragment"],
            "Monster Components": ["unicorn horn", "griffon egg", "dragon scale"],
        },
        "cavern": {
            "Coins": ["moldy wooden coin box", "oak lockbox of silver"],
            "Gemstones": ["emerald chip", "sapphire fragment", "ruby", "diamond"],
            "Jewelry": ["torc", "ring", "pendant"],
            "Art Objects": ["statue", "sculpture", "ancient vase"],
            "Religious Relics": ["idol figure", "shrine bell"],
            "Luxury Goods": ["bestiary", "game pieces"],
            "Curiosities": ["meteorite fragment", "strange egg", "exotic monster part"],
            "Monster Components": ["minotaur hoof", "basilisk egg", "dragon scale"],
        },
        "crypt": {
            "Coins": ["moldy wooden coin box", "small chest of gold"],
            "Gemstones": ["black pearl", "opal", "diamond"],
            "Jewelry": ["locket", "ring", "circlet"],
            "Art Objects": ["stained glass panel", "statue", "ancient vase"],
            "Religious Relics": ["censer", "idol figure", "shrine bell"],
            "Luxury Goods": ["bestiary", "ivory dice", "game pieces"],
            "Curiosities": ["taxidermied beast", "exotic monster part"],
            "Monster Components": ["minotaur hoof", "dragon scale", "wyvern specimen"],
        },
        "temple": {
            "Coins": ["small chest of gold", "oak lockbox of silver"],
            "Gemstones": ["ruby", "diamond", "opal"],
            "Jewelry": ["circlet", "necklace", "pendant"],
            "Art Objects": ["stained glass panel", "golden bowl", "statue"],
            "Religious Relics": ["holy symbol", "censer", "idol figure", "votive plaque"],
            "Luxury Goods": ["silk robes", "masterwork lyre", "bestiary"],
            "Curiosities": ["amber-preserved creature", "strange egg"],
            "Monster Components": ["unicorn horn", "dragon scale"],
        },
        "battlefield": {
            "Coins": ["pouch of copper coins", "oak lockbox of silver", "small chest of gold"],
            "Gemstones": ["ruby", "sapphire fragment", "emerald chip"],
            "Jewelry": ["locket", "ring", "torc"],
            "Art Objects": ["tapestry", "sculpture"],
            "Religious Relics": ["holy symbol", "votive plaque", "shrine bell"],
            "Luxury Goods": ["ivory dice", "game pieces"],
            "Curiosities": ["meteorite fragment", "taxidermied beast"],
            "Monster Components": ["minotaur hoof", "dragon scale", "wyvern specimen"],
        },
        "feywild": {
            "Coins": ["moldy wooden coin box", "oak lockbox of silver"],
            "Gemstones": ["opal", "emerald chip", "black pearl"],
            "Jewelry": ["pendant", "ring", "necklace"],
            "Art Objects": ["tapestry", "stained glass panel", "sculpture"],
            "Religious Relics": ["votive plaque", "shrine bell", "idol figure"],
            "Luxury Goods": ["spidersilk cloak", "silk slippers", "masterwork lyre"],
            "Curiosities": ["amber-preserved creature", "strange egg", "clockwork toy"],
            "Monster Components": ["unicorn horn", "griffon egg", "cockatrice egg"],
        },
    }
    options = object_options.get(locale_key, {}).get(category) or TREASURE_CATEGORIES.get(category, {}).get("objects") or []
    if not options or random.random() > 0.65:
        return ""
    descriptor = random.choice(TREASURE_QUALITY_RULES.get(quality, TREASURE_QUALITY_RULES["Normal"])["descriptors"])
    return name_case(f"{descriptor} {random.choice(options)}")


def treasure_prompt(locale: object, category_key: str) -> str:
    locale_key = normalized_treasure_locale(locale)
    locale_rules = locale_weighting(locale)
    terms = list(locale_rules.get("prompt_terms") or [])
    avoid_terms = locale_rules.get("avoid_terms") or []
    exception_hint = ""
    if avoid_terms and random.random() < 0.04:
        exception_hint = f" rare exception with {random.choice(avoid_terms)} motif"
    return f"{locale_key} {category_key} treasure {' '.join(terms)}{exception_hint}".strip()


def treasure_item_count(treasure_size: object) -> int:
    size = normalized_treasure_size(treasure_size)
    low, high = TREASURE_SIZE_RULES[size]["count"]
    return random.randint(int(low), int(high))


def treasure_quality(level: int, treasure_size: str, danger_level: str, category_key: str) -> str:
    weights = dict(level_scaling(level, treasure_size, danger_level)["quality_weights"])
    level = normalized_treasure_level(level)
    if category_key in {"armor", "weapon"}:
        if level <= 3:
            weights = {"Poor": 35, "Normal": 64, "Fabulous": 1, "Legendary": 0}
        elif level <= 6:
            weights = {"Poor": 32, "Normal": 64, "Fabulous": 4, "Legendary": 0}
        elif level <= 9:
            weights = {"Poor": 30, "Normal": 64, "Fabulous": 5, "Legendary": 1}
        else:
            weights = {"Poor": 28, "Normal": 66, "Fabulous": 5, "Legendary": 1}
    elif category_key == "scroll":
        if level <= 3:
            weights = {"Poor": 20, "Normal": 78, "Fabulous": 2, "Legendary": 0}
        elif level <= 6:
            weights = {"Poor": 14, "Normal": 82, "Fabulous": 4, "Legendary": 0}
        elif level <= 9:
            weights = {"Poor": 10, "Normal": 83, "Fabulous": 6, "Legendary": 1}
        else:
            weights = {"Poor": 8, "Normal": 84, "Fabulous": 7, "Legendary": 1}
    elif category_key == "wand":
        if level <= 3:
            weights = {"Poor": 96, "Normal": 0, "Fabulous": 4, "Legendary": 0}
        elif level <= 6:
            weights = {"Poor": 90, "Normal": 0, "Fabulous": 10, "Legendary": 0}
        elif level <= 9:
            weights = {"Poor": 86, "Normal": 0, "Fabulous": 13, "Legendary": 1}
        else:
            weights = {"Poor": 82, "Normal": 0, "Fabulous": 17, "Legendary": 1}
    if category_key == "basic":
        weights["Poor"] += 10
        if level <= 6:
            weights["Legendary"] = 0
        else:
            weights["Legendary"] = max(0, weights["Legendary"])
    return weighted_choice(weights)


def valid_treasure_quality(category_key: str, quality: str) -> bool:
    if quality not in ITEM_QUALITIES:
        return False
    if category_key == "wand":
        return quality in WAND_QUALITY_TIERS
    return True


def treasure_potion_quality(quality: str, danger_level: str) -> str:
    unstable_chance = 0.1 if danger_level in {"safe", "normal"} else 0.25
    if quality == "Poor":
        unstable_chance += 0.25
    return "Unstable" if random.random() < unstable_chance else "Stable"


def treasure_potion_name(locale: object) -> str:
    potion_names = locale_weighting(locale).get("potion_names") or []
    if potion_names and random.random() < 0.7:
        return random.choice(potion_names)
    return ""


def final_item_generation(category_key: str, quality: str, input_data: dict, refs: list[SourceRef] | None = None) -> Item:
    refs = refs or []
    locale = input_data.get("locale", "dungeon")
    treasure_size = normalized_treasure_size(input_data.get("treasureSize") or input_data.get("treasure_size"))
    danger_level = normalized_danger_level(input_data.get("dangerLevel") or input_data.get("danger_level"))
    level = normalized_treasure_level(input_data.get("level"))
    if not valid_treasure_quality(category_key, quality):
        quality = treasure_quality(level, treasure_size, danger_level, category_key)
    prompt = treasure_prompt(locale, category_key)
    category_rules = TREASURE_CATEGORY_TABLE.get(category_key, TREASURE_CATEGORY_TABLE["basic"])
    item_type = category_rules["item_type"]
    item_quality = treasure_potion_quality(quality, danger_level) if category_key == "potion" else quality
    treasure_category_override = treasure_basic_category(locale) if category_key == "basic" else ""
    if category_key == "potion":
        name_override = treasure_potion_name(locale)
    elif category_key == "basic":
        name_override = treasure_basic_name_override(locale, treasure_category_override, quality)
    else:
        name_override = ""
    scroll_wand_base = str(category_rules.get("scroll_wand_base") or "")
    cursed = random.random() < level_scaling(level, treasure_size, danger_level)["curse_chance"]
    return generate_item(
        prompt,
        item_type,
        refs,
        name_override,
        item_quality,
        cursed,
        "",
        treasure_category_override,
        "",
        scroll_wand_base,
    )


def generate_treasure_items(input_data: dict, refs: list[SourceRef] | None = None) -> list[Item]:
    level = normalized_treasure_level(input_data.get("level"))
    locale = input_data.get("locale", "dungeon")
    treasure_size = normalized_treasure_size(input_data.get("treasureSize") or input_data.get("treasure_size"))
    danger_level = normalized_danger_level(input_data.get("dangerLevel") or input_data.get("danger_level"))
    forced_category = str(input_data.get("treasureType") or input_data.get("treasure_type") or "").strip().lower()
    forced_rarity = str(input_data.get("rarity") or "").strip().title()
    count = treasure_item_count(treasure_size)
    category_weights = treasure_category_weights(level, locale, treasure_size, danger_level)
    items = []
    for _ in range(count):
        category_key = forced_category if forced_category in TREASURE_CATEGORY_TABLE else weighted_choice(category_weights)
        quality = (
            forced_rarity
            if valid_treasure_quality(category_key, forced_rarity)
            else treasure_quality(level, treasure_size, danger_level, category_key)
        )
        items.append(final_item_generation(category_key, quality, input_data, refs))
    return items


def generateTreasure(input_data: dict) -> list[dict]:
    return [foundry_item_payload(asdict(item)) for item in generate_treasure_items(input_data)]


def generate_treasure_bundle(input_data: dict, refs: list[SourceRef] | None = None) -> dict:
    items = generate_treasure_items(input_data, refs)
    foundry_items = [foundry_item_payload(asdict(item)) for item in items]
    locale = normalized_treasure_locale(input_data.get("locale"))
    treasure_size = normalized_treasure_size(input_data.get("treasureSize") or input_data.get("treasure_size"))
    danger_level = normalized_danger_level(input_data.get("dangerLevel") or input_data.get("danger_level"))
    level = normalized_treasure_level(input_data.get("level"))
    return {
        "kind": "treasure",
        "name": f"{locale.title()} Level {level} {treasure_size.title()} Treasure",
        "input": {
            "level": level,
            "locale": locale,
            "treasureSize": treasure_size,
            "dangerLevel": danger_level,
            "treasureType": input_data.get("treasureType") or input_data.get("treasure_type") or "",
            "rarity": input_data.get("rarity") or "",
        },
        "items": [asdict(item) for item in items],
        "foundry_items": foundry_items,
    }


def title_from_prompt(prompt: str) -> str:
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", prompt)
    if len(words) >= 2 and len(" ".join(words[:4])) <= 42:
        return " ".join(words[:4]).title()
    return ""


def clean_name(name: str) -> str:
    words = re.findall(r"[A-Za-z0-9][A-Za-z0-9' -]*", name or "")
    if not words:
        return ""
    return re.sub(r"\s+", " ", words[0]).strip()[:64]


def prompt_name_words(prompt: str) -> list[str]:
    stop = {
        "that",
        "with",
        "from",
        "into",
        "creature",
        "monster",
        "item",
        "magic",
        "magical",
        "toxic",
        "successful",
        "attack",
        "steal",
        "steals",
        "stealing",
        "hunt",
        "hunts",
        "hunting",
        "eats",
        "eating",
        "causes",
        "makes",
    }
    words = []
    for word in re.findall(r"[A-Za-z][A-Za-z'-]+", prompt.lower()):
        if len(word) > 3 and word not in stop and word not in words:
            words.append(word)
    return words[:5]


@st.cache_data(show_spinner=False)
def load_foundry_item_types() -> list[str]:
    if not FOUNDRY_ITEM_TYPES_PATH.exists():
        return ITEM_TYPES
    try:
        data = json.loads(FOUNDRY_ITEM_TYPES_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ITEM_TYPES
    labels = data.get("itemTypeLabels") or {}
    item_types = [
        item_type
        for item_type in labels.keys()
        if item_type not in ITEM_CREATOR_EXCLUDED_FOUNDRY_TYPES
    ]
    if SCROLLS_WANDS_TYPE not in item_types:
        item_types.append(SCROLLS_WANDS_TYPE)
    preferred_order = [
        "Weapon",
        "Armor",
        "Potion",
        SCROLLS_WANDS_TYPE,
        "Basic",
        "Gem",
    ]
    ordered = [item_type for item_type in preferred_order if item_type in item_types]
    ordered.extend(sorted(item_type for item_type in item_types if item_type not in ordered))
    return ordered or ITEM_TYPES


@st.cache_data(show_spinner=False)
def load_foundry_spells() -> list[dict]:
    if not FOUNDRY_SPELLS_PATH.exists():
        return []
    try:
        data = json.loads(FOUNDRY_SPELLS_PATH.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return []
    raw_spells = data.get("spells") or data.get("monsters") or data.get("items") or []
    spells = []
    allowed_classes = set(SPELLCASTER_CLASS_IDS.values())
    for spell in raw_spells:
        system = spell.get("system") or {}
        classes = [class_id for class_id in system.get("class", []) if class_id in allowed_classes]
        try:
            tier = int(system.get("tier") or 0)
        except (TypeError, ValueError):
            tier = 0
        name = str(spell.get("name") or "").strip()
        if not name or not classes or tier <= 0:
            continue
        spells.append(
            {
                "name": name,
                "description": str(system.get("description") or ""),
                "class": classes[:1],
                "duration": system.get("duration") or {"type": "instant", "value": 1},
                "range": system.get("range") or "close",
                "tier": tier,
                "img": spell.get("img") or "",
                "source": (system.get("source") or {}).get("title", ""),
                "predefinedEffects": system.get("predefinedEffects") or "",
            }
        )
    return spells


def spell_tier_range(base_type: str, quality: str) -> tuple[int, int] | None:
    base = str(base_type or "").strip().lower()
    if base == "wand":
        return WAND_QUALITY_TIERS.get(quality)
    return SCROLL_QUALITY_TIERS.get(quality)


def scroll_wand_placeholder(base_type: str, quality: str) -> bool:
    return spell_tier_range(base_type, quality) is None


def spells_for_scroll_wand(base_type: str, quality: str) -> list[dict]:
    tier_range = spell_tier_range(base_type, quality)
    if not tier_range:
        return []
    low, high = tier_range
    return [spell for spell in load_foundry_spells() if low <= int(spell.get("tier") or 0) <= high]


def spell_from_requested_name(requested_name: str, spells: list[dict]) -> dict:
    lowered = str(requested_name or "").lower()
    matches = sorted(spells, key=lambda spell: len(str(spell.get("name") or "")), reverse=True)
    for spell in matches:
        spell_name = str(spell.get("name") or "").lower()
        if spell_name and re.search(rf"\b{re.escape(spell_name)}\b", lowered):
            return spell
    return {}


def wand_uses_for_quality(quality: str) -> int:
    if quality == "Poor":
        return random.choice([1, 1, 2, 3])
    if quality == "Legendary":
        return random.choice([1, 1, 1, 2, 2, 3])
    if quality == "Fabulous":
        return random.randint(1, 6)
    return 0


def spell_curse_dc(spell_tier: int) -> int:
    if spell_tier <= 1:
        return 9
    if spell_tier == 2:
        return 12
    if spell_tier == 3:
        return 15
    return 18


def poor_spell_item_curse(spell_tier: int) -> str:
    severity = max(1, min(3, int(spell_tier or 1)))
    name, text = random.choice(POOR_SPELL_CURSES[severity])
    return f"{name} (DC {spell_curse_dc(spell_tier)}). {text}"


def potion_quality_price(quality: str) -> int:
    value_quality = "Normal" if quality == "Stable" else "Poor"
    return treasure_quality_price(value_quality)


def potion_healing_parts(healing: str) -> tuple[int, str]:
    match = re.match(r"(?:(\d+))?d(\d+)", str(healing or "").strip())
    if not match:
        return 1, "d4"
    return int(match.group(1) or 1), f"d{match.group(2)}"


def potion_benefit_from_name(name: str) -> dict:
    requested = str(name or "").strip().lower()
    if not requested:
        return {}
    for benefit in POTION_BENEFITS:
        benefit_name = str(benefit.get("name") or "")
        if requested == benefit_name.lower():
            return benefit
    for benefit in POTION_BENEFITS:
        benefit_name = str(benefit.get("name") or "")
        if benefit_name and benefit_name.lower() in requested:
            return benefit
    return {}


def generate_potion_item(refs: list[SourceRef], quality: str, name_override: str = "") -> Item:
    quality = quality if quality in POTION_QUALITIES else "Stable"
    unstable = quality == "Unstable"
    unidentified_name, unidentified_description = random.choice(POTION_UNIDENTIFIED_TRAITS)
    include_benefit = not unstable or random.random() < 0.75
    requested_benefit = potion_benefit_from_name(name_override)
    benefit = requested_benefit if include_benefit and requested_benefit else random.choice(POTION_BENEFITS) if include_benefit else {}
    curse = random.choice(POTION_CURSES) if unstable else ""
    name = benefit.get("name") if benefit else "Unstable Potion"
    description_parts = []
    if benefit:
        description_parts.append(str(benefit.get("text", "")))
    return Item(
        name=name,
        item_type="Potion",
        quality=quality,
        rarity=quality,
        description=" ".join(part for part in description_parts if part),
        slot="carried",
        slots_used=0.5,
        price_gp=potion_quality_price(quality),
        charges=0,
        activation="drink",
        duration="varies",
        recharge="none",
        unidentified_name=unidentified_name,
        unidentified_description=f"<p>{escape(unidentified_description)}</p>",
        potion_healing=str(benefit.get("healing", "")) if benefit else "",
        effect="",
        drawback=curse,
        source_refs=source_ref_dicts(refs),
        foundry={"type": "item", "system": {"itemType": "Potion", "rarity": quality}},
    )


def canonical_item_type(item_type: object) -> str:
    item_text = str(item_type or "Basic").strip()
    normalized = item_text.lower()
    if normalized in {"scroll", "wand", "scrolls & wands", "scrolls and wands", "scroll/wand", "scrolls/wands"}:
        return SCROLLS_WANDS_TYPE
    return item_text or "Basic"


def item_profile_key(item_type: object) -> str:
    normalized = canonical_item_type(item_type).lower()
    return {
        "armor": "armor",
        "basic": "curio",
        "boon": "wondrous",
        "effect": "wondrous",
        "gem": "curio",
        "potion": "potion",
        "property": "curio",
        "scrolls & wands": "scroll",
        "spell": "scroll",
        "weapon": "weapon",
    }.get(normalized, "curio")


@st.cache_data(show_spinner=False)
def load_foundry_property_refs() -> dict:
    if not FOUNDRY_PROPERTIES_PATH.exists():
        return {}
    try:
        data = json.loads(FOUNDRY_PROPERTIES_PATH.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return {}
    pack = data.get("pack", "shadowdark.properties")
    refs = {}
    for doc in data.get("documents", []):
        name = str(doc.get("name", "")).strip()
        doc_id = doc.get("_id")
        if name and doc_id:
            refs[name.lower()] = f"Compendium.{pack}.Item.{doc_id}"
    return refs


@st.cache_data(show_spinner=False)
def load_foundry_weapon_bases() -> list[dict]:
    if not FOUNDRY_WEAPON_BASES_PATH.exists():
        return WEAPON_BASES
    try:
        data = json.loads(FOUNDRY_WEAPON_BASES_PATH.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return WEAPON_BASES
    bases = []
    property_refs = {value.lower(): key.title() for key, value in load_foundry_property_refs().items()}
    for doc in data.get("documents", []):
        if doc.get("type") != "Weapon":
            continue
        system = doc.get("system") or {}
        damage = system.get("damage") or {}
        one_handed = damage.get("oneHanded") or ""
        two_handed = damage.get("twoHanded") or ""
        base_damage = one_handed or two_handed or "d4"
        properties = []
        for prop_ref in system.get("properties") or []:
            prop_name = property_refs.get(str(prop_ref).lower(), str(prop_ref))
            if weapon_property_allowed(prop_name):
                properties.append(prop_name)
        bases.append(
            {
                "noun": str(doc.get("name") or "Weapon").lower(),
                "base": "",
                "damage": base_damage,
                "two_handed": two_handed,
                "range": system.get("range") or "close",
                "properties": properties,
                "img": doc.get("img") or "icons/weapons/swords/swords-short.webp",
                "slots": system.get("slots", {}).get("slots_used", 1),
                "cost_gp": system.get("cost", {}).get("gp", 0),
            }
        )
    return bases or WEAPON_BASES


@st.cache_data(show_spinner=False)
def load_foundry_armor_bases() -> list[dict]:
    bases = []
    property_refs = {value.lower(): key.title() for key, value in load_foundry_property_refs().items()}
    for path in FOUNDRY_ARMOR_BASE_PATHS:
        if not path.exists():
            continue
        try:
            doc = json.loads(path.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError):
            continue
        if doc.get("type") != "Armor":
            continue
        system = doc.get("system") or {}
        ac = system.get("ac") or {}
        slots = system.get("slots") or {}
        cost = system.get("cost") or {}
        properties = []
        export_properties = []
        for prop_ref in system.get("properties") or []:
            prop_text = str(prop_ref)
            export_properties.append(prop_text)
            properties.append(property_refs.get(prop_text.lower(), prop_text))
        bases.append(
            {
                "name": str(doc.get("name") or "Armor"),
                "base_armor": system.get("baseArmor") or "",
                "ac_base": int(ac.get("base") or 0),
                "ac_modifier": int(ac.get("modifier") or 0),
                "ac_attribute": ac.get("attribute") or "",
                "properties": properties,
                "export_properties": export_properties,
                "img": doc.get("img") or "icons/equipment/chest/breastplate-layered-steel.webp",
                "slots": int(slots.get("slots_used") or 1),
                "cost_gp": int(cost.get("gp") or 0),
            }
        )
    return bases


@st.cache_data(show_spinner=False)
def load_monster_naming_lexicon() -> dict:
    if not MONSTER_NAMING_LEXICON_PATH.exists():
        return {}
    try:
        return json.loads(MONSTER_NAMING_LEXICON_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def name_case(value: object) -> str:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    if not text:
        return ""
    small_words = {"a", "an", "and", "by", "from", "of", "or", "the", "to"}
    parts = []
    for index, word in enumerate(text.split(" ")):
        if index > 0 and word.lower() in small_words:
            parts.append(word.lower())
        elif "-" in word:
            parts.append("-".join(piece.capitalize() for piece in word.split("-")))
        else:
            parts.append(word[:1].upper() + word[1:])
    return " ".join(parts)


def level_title_for_name(lexicon: dict, level: int) -> str:
    modifiers = lexicon.get("level_modifiers", {}) if isinstance(lexicon, dict) else {}
    for range_text, data in modifiers.items():
        match = re.match(r"(\d+)-(\d+)", str(range_text))
        if match and int(match.group(1)) <= level <= int(match.group(2)):
            titles = data.get("titles", []) if isinstance(data, dict) else []
            return random.choice(titles) if titles else ""
    if level > 10:
        apex = modifiers.get("9-10", {})
        titles = apex.get("titles", []) if isinstance(apex, dict) else []
        return random.choice(titles) if titles else ""
    return ""


def monster_name_tags(prompt: str, lexicon: dict) -> list[str]:
    lexicon_tags = set((lexicon.get("tags") or {}).keys())
    tags = [tag for tag in matched_theme_names(prompt) if tag in lexicon_tags]
    for word in re.findall(r"[A-Za-z][A-Za-z'-]+", prompt.lower()):
        if word in lexicon_tags and word not in tags:
            tags.append(word)
    return tags


def blended_monster_name(tags: list[str], lexicon: dict) -> str:
    blends = lexicon.get("multi_tag_blends") or {}
    if len(tags) < 2 or not blends:
        return ""
    pairs = []
    for left_index, left in enumerate(tags):
        for right in tags[left_index + 1 :]:
            pairs.extend([f"{left}+{right}", f"{right}+{left}"])
    random.shuffle(pairs)
    for key in pairs:
        options = blends.get(key)
        if options:
            return random.choice(options)
    return ""


def proper_monster_name(lexicon: dict) -> str:
    fragments = lexicon.get("proper_name_fragments") or {}
    prefixes = fragments.get("prefix_syllables") or []
    suffixes = fragments.get("suffix_syllables") or []
    if not prefixes or not suffixes:
        return ""
    return f"{random.choice(prefixes)}{random.choice(suffixes)}"


def place_monster_name(lexicon: dict) -> str:
    fragments = lexicon.get("place_name_fragments") or {}
    adjectives = fragments.get("adjectives") or []
    nouns = fragments.get("nouns") or []
    if not adjectives or not nouns:
        return ""
    return f"{random.choice(adjectives)} {random.choice(nouns)}"


def is_clean_name_candidate(name: str, existing: list[str]) -> bool:
    if not name or name in existing:
        return False
    words = [word.lower().rstrip("s") for word in re.findall(r"[A-Za-z]+", name)]
    if len(words) != len(set(words)):
        return False
    semantic_repeats = [
        {"dead", "death", "deathless"},
        {"grave", "graven"},
        {"bone", "boned"},
        {"shadow", "shade", "umbral"},
    ]
    for group in semantic_repeats:
        if len(group.intersection(words)) > 1:
            return False
    return True


def suggest_monster_names_from_lexicon(prompt: str, level: int, count: int) -> list[str]:
    lexicon = load_monster_naming_lexicon()
    tag_data = lexicon.get("tags") or {}
    tags = monster_name_tags(prompt, lexicon)
    if not tags:
        return []
    suggestions = []
    first_blend = blended_monster_name(tags, lexicon)
    first_title = level_title_for_name(lexicon, level)
    if first_blend:
        blend_name = (
            f"{first_title} {first_blend}"
            if first_title and level >= 5 and random.random() < 0.45
            else first_blend
        )
        blend_name = name_case(blend_name)
        if is_clean_name_candidate(blend_name, suggestions):
            suggestions.append(blend_name)
    attempts = 0
    while len(suggestions) < count and attempts < count * 30:
        attempts += 1
        prefix_tag = random.choice(tags)
        creature_tag = random.choice(tags)
        prefix_data = tag_data.get(prefix_tag, {})
        creature_data = tag_data.get(creature_tag, {})
        prefixes = prefix_data.get("prefixes") or []
        creature_words = creature_data.get("creature_words") or []
        suffixes = prefix_data.get("suffixes") or creature_data.get("suffixes") or []
        domains = prefix_data.get("domains") or creature_data.get("domains") or []
        if not prefixes or not creature_words:
            continue

        title = level_title_for_name(lexicon, level)
        prefix = random.choice(prefixes)
        creature_word = random.choice(creature_words)
        compound = f"{prefix}-{creature_word}"
        proper = proper_monster_name(lexicon)
        place = place_monster_name(lexicon)
        pattern = random.choice(
            [
                "{prefix} {creature_word}",
                "{compound}",
                "{title} {prefix} {creature_word}" if title and (level >= 5 or random.random() < 0.35) else "{prefix} {creature_word}",
                "{prefix} {creature_word} {suffix}" if suffixes else "{prefix} {creature_word}",
                "{proper}'s {creature_word}" if proper and random.random() < 0.2 else "{prefix} {creature_word}",
                "{place} {creature_word}" if place and random.random() < 0.25 else "{prefix} {creature_word}",
                "{prefix} {creature_word} of {domain}" if domains else "{prefix} {creature_word}",
            ]
        )
        name = pattern.format(
            prefix=prefix,
            compound=compound,
            creature_word=creature_word,
            title=title,
            suffix=random.choice(suffixes) if suffixes else "",
            proper=proper,
            place=place,
            domain=random.choice(domains) if domains else "",
        )
        if random.random() < 0.25:
            blend = blended_monster_name(tags, lexicon)
            if blend:
                name = f"{title} {blend}" if title and level >= 5 and random.random() < 0.45 else blend
        name = name_case(name)
        if is_clean_name_candidate(name, suggestions):
            suggestions.append(name)
    return suggestions


def suggest_weapon_names(quality: str, count: int = 6, weapon_base: dict | None = None) -> list[str]:
    suggestions = []
    weapon_bases = [weapon_base] if weapon_base else load_foundry_weapon_bases()
    attempts = 0
    while len(suggestions) < count and attempts < count * 12:
        attempts += 1
        weapon_base = random.choice(weapon_bases)
        if quality == "Normal" and len(weapon_bases) == 1 and suggestions:
            base_name = weapon_base_name(weapon_base)
            name = name_case(f"{random.choice(NORMAL_WEAPON_NAME_MODIFIERS)} {base_name}")
        else:
            name = weapon_name_from_rules(weapon_base, quality, list(weapon_base.get("properties", [])))
        if name and name not in suggestions:
            suggestions.append(name)
    return suggestions or ["Longsword"]


def suggest_treasure_names(category: str, quality: str, count: int = 6) -> list[str]:
    category = category if category in TREASURE_CATEGORIES else random.choice(list(TREASURE_CATEGORIES.keys()))
    suggestions = []
    attempts = 0
    while len(suggestions) < count and attempts < count * 12:
        attempts += 1
        name, _, _ = treasure_name(category, quality)
        if name and name not in suggestions:
            suggestions.append(name)
    return suggestions or ["Polished Silver Locket"]


def suggest_armor_names(quality: str, count: int = 6, armor_base: dict | None = None) -> list[str]:
    suggestions = []
    armor_bases = [armor_base] if armor_base else armor_bases_for_quality(quality)
    armor_bases = [base for base in armor_bases if armor_base_available_for_quality(base, quality)]
    attempts = 0
    while len(suggestions) < count and attempts < count * 12:
        attempts += 1
        if not armor_bases:
            break
        base = random.choice(armor_bases)
        if quality == "Normal" and len(armor_bases) == 1 and suggestions:
            name = name_case(f"{random.choice(NORMAL_ARMOR_NAME_MODIFIERS)} {armor_base_name(base)}")
        else:
            name = armor_name_from_rules(base, quality)
        if name and name not in suggestions:
            suggestions.append(name)
    return suggestions or ["Leather Armor"]


def suggest_scroll_wand_names(base_type: str, quality: str = "Normal", count: int = 6) -> list[str]:
    noun = "Wand" if str(base_type or "").lower() == "wand" else "Scroll"
    spells = spells_for_scroll_wand(noun, quality)
    if not spells:
        return [f"{noun} Placeholder"]
    suggestions = []
    attempts = 0
    while len(suggestions) < count and attempts < count * 10:
        attempts += 1
        name = f"{noun} of {random.choice(spells)['name']}"
        if name not in suggestions:
            suggestions.append(name)
    return suggestions or [f"{noun} of {spells[0]['name']}"]


def suggest_potion_names(count: int = 6) -> list[str]:
    suggestions = []
    attempts = 0
    while len(suggestions) < count and attempts < count * 10:
        attempts += 1
        name = random.choice(POTION_BENEFITS)["name"]
        if name not in suggestions:
            suggestions.append(name)
    return suggestions or ["Healing Potion"]


def suggest_names(
    prompt: str,
    kind: str,
    subtype: str,
    count: int = 6,
    level: int = 1,
    quality: str = "Normal",
    weapon_base: dict | None = None,
    treasure_category: str = "",
    armor_base: dict | None = None,
    scroll_wand_base: str = "",
) -> list[str]:
    if kind == "monster":
        lexicon_suggestions = suggest_monster_names_from_lexicon(prompt, level, count)
        if len(lexicon_suggestions) >= count:
            return lexicon_suggestions[:count]
    elif item_profile_key(subtype) == "weapon":
        return suggest_weapon_names(quality, count, weapon_base)
    elif item_profile_key(subtype) == "armor":
        return suggest_armor_names(quality, count, armor_base)
    elif canonical_item_type(subtype) == SCROLLS_WANDS_TYPE:
        return suggest_scroll_wand_names(scroll_wand_base, quality, count)
    elif item_profile_key(subtype) == "potion":
        return suggest_potion_names(count)
    elif is_basic_treasure_type(subtype):
        return suggest_treasure_names(treasure_category, quality, count)

    prompt_words = prompt_name_words(prompt)
    nouns = MONSTER_NAME_NOUNS if kind == "monster" else ITEM_NAME_NOUNS
    subtype_word = subtype.replace("_", " ").split()[0] if subtype else ""
    prompt_nouns = [word for word in prompt_words if word in nouns or word in NOUNS]
    noun = random.choice(prompt_nouns) if prompt_nouns else random.choice(nouns)
    suggestions = lexicon_suggestions if kind == "monster" else []
    while len(suggestions) < count:
        mood = random.choice(MOODS)
        noun = random.choice(prompt_nouns) if prompt_nouns and random.random() < 0.65 else random.choice(nouns)
        spark = random.choice(prompt_words) if prompt_words else random.choice(NOUNS)
        if kind == "item":
            patterns = [
                f"{mood} {noun}",
                f"{spark} {noun}",
                f"{noun} of {mood} {spark}",
                f"{subtype_word} of {mood} {spark}" if subtype_word else f"{mood} {noun}",
            ]
        else:
            patterns = [
                f"{mood} {noun}",
                f"{spark} {noun}",
                f"{mood} {spark}",
                f"{spark} of the {mood} {noun}",
                f"{mood} {subtype_word} {noun}" if subtype_word else f"{mood} {noun}",
            ]
        pattern = random.choice(patterns)
        name = re.sub(r"\s+", " ", pattern).strip().title()
        name_words = [word.lower().rstrip("s") for word in name.split()]
        if len(name_words) != len(set(name_words)):
            continue
        if name not in suggestions:
            suggestions.append(name)
    return suggestions


def render_name_generator(
    kind: str,
    subtype: str,
    prompt: str,
    level: int = 1,
    quality: str = "Normal",
    weapon_base: dict | None = None,
    treasure_category: str = "",
    armor_base: dict | None = None,
    scroll_wand_base: str = "",
) -> str:
    weapon_base_key = weapon_base_name(weapon_base or {}) if weapon_base else ""
    armor_base_key = armor_base_name(armor_base or {}) if armor_base else ""
    prompt_key = hashlib.sha1(
        f"{prompt}:{level}:{quality}:{weapon_base_key}:{treasure_category}:{armor_base_key}:{scroll_wand_base}".encode("utf-8")
    ).hexdigest()[:8]
    state_key = f"{kind}_{subtype}_{prompt_key}_name_suggestions"
    pick_key = f"pick_{state_key}"
    name_key = f"name_to_use_{state_key}"
    st.caption("Suggested names")
    cols = st.columns([0.35, 0.65])
    if cols[0].button("Roll names", key=f"roll_{state_key}", use_container_width=True):
        st.session_state[state_key] = suggest_names(
            prompt,
            kind,
            subtype,
            level=level,
            quality=quality,
            weapon_base=weapon_base,
            treasure_category=treasure_category,
            armor_base=armor_base,
            scroll_wand_base=scroll_wand_base,
        )
        st.session_state[pick_key] = st.session_state[state_key][0]
        st.session_state[name_key] = st.session_state[state_key][0]
    suggestions = st.session_state.get(state_key) or suggest_names(
        prompt,
        kind,
        subtype,
        count=3,
        level=level,
        quality=quality,
        weapon_base=weapon_base,
        treasure_category=treasure_category,
        armor_base=armor_base,
        scroll_wand_base=scroll_wand_base,
    )
    if name_key not in st.session_state:
        st.session_state[name_key] = suggestions[0]

    def sync_selected_name() -> None:
        st.session_state[name_key] = st.session_state[pick_key]

    cols[1].selectbox(
        "Pick a suggestion",
        suggestions,
        key=pick_key,
        on_change=sync_selected_name,
    )
    return st.text_input(
        "Name to use",
        key=name_key,
        help="Generation uses this name. Edit it or roll a fresh set.",
    )


def save_creation(kind: str, payload: dict, creation_id: int | None = None) -> int:
    now = time.time()
    name = payload.get("name", "Untitled")
    data = json.dumps(payload, indent=2)
    with connect() as conn:
        if creation_id:
            conn.execute(
                "UPDATE creations SET kind = ?, name = ?, payload = ?, updated_at = ? WHERE id = ?",
                (kind, name, data, now, creation_id),
            )
            return creation_id
        cur = conn.execute(
            "INSERT INTO creations(kind, name, payload, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (kind, name, data, now, now),
        )
        return int(cur.lastrowid)


def load_creations(kind: str | None = None) -> list[sqlite3.Row]:
    with connect() as conn:
        if kind:
            return conn.execute(
                "SELECT * FROM creations WHERE kind = ? ORDER BY updated_at DESC", (kind,)
            ).fetchall()
        return conn.execute("SELECT * FROM creations ORDER BY updated_at DESC").fetchall()


def delete_creation(creation_id: int) -> None:
    with connect() as conn:
        conn.execute("DELETE FROM creations WHERE id = ?", (creation_id,))


def render_json_editor(label: str, payload: dict, key: str) -> dict:
    edited = st.text_area(label, json.dumps(payload, indent=2), height=520, key=key)
    try:
        return json.loads(edited)
    except json.JSONDecodeError as exc:
        st.error(f"JSON is not valid yet: {exc}")
        return payload


def render_editable_creation_sheet(payload: dict, editor_key: str) -> dict:
    with st.expander("Edit"):
        edited = render_json_editor("JSON", payload, editor_key)
    render_creation_sheet(edited)
    return edited


def parse_manual_lines(value: str) -> list[str]:
    return [line.strip() for line in str(value or "").splitlines() if line.strip()]


def manual_monster_payload(
    *,
    name: str,
    level: int,
    role: str,
    alignment: str,
    ac: int,
    hp: int,
    mv: str,
    morale: int,
    stats: dict[str, int],
    attacks: str,
    traits: str,
    description: str,
) -> dict:
    return asdict(
        Monster(
            name=name.strip() or "Untitled Monster",
            level=int(level),
            role=role,
            alignment=alignment,
            ac=int(ac),
            hp=int(hp),
            mv=mv.strip() or "near",
            stats=stats,
            attacks=parse_manual_lines(attacks) or ["Strike +1 (1d4)"],
            traits=parse_manual_lines(traits),
            morale=int(morale),
            description=description.strip(),
            source_refs=[],
            foundry={"source": "manual"},
        )
    )


def render_manual_monster_entry() -> None:
    st.caption("Enter a complete monster, preview it, then save or export it like any generated monster.")
    with st.form("manual_monster_form"):
        name = st.text_input("Name", value="New Monster")
        top_cols = st.columns([0.2, 0.25, 0.2, 0.18, 0.17])
        level = top_cols[0].number_input("Level", min_value=0, max_value=20, value=1)
        role = top_cols[1].selectbox("Role", MONSTER_ROLES, index=MONSTER_ROLES.index("Soldier"))
        alignment = top_cols[2].selectbox("Alignment", ["N", "C", "L", "neutral", "chaotic", "lawful"], index=0)
        ac = top_cols[3].number_input("AC", min_value=1, max_value=30, value=12)
        hp = top_cols[4].number_input("HP", min_value=1, max_value=500, value=5)

        detail_cols = st.columns([0.35, 0.2, 0.45])
        mv = detail_cols[0].text_input("Movement", value="near")
        morale = detail_cols[1].number_input("Morale", min_value=2, max_value=12, value=7)
        description = detail_cols[2].text_area("Description", height=90)

        stat_cols = st.columns(6)
        stats = {
            "str": int(stat_cols[0].number_input("STR", min_value=-5, max_value=10, value=0)),
            "dex": int(stat_cols[1].number_input("DEX", min_value=-5, max_value=10, value=0)),
            "con": int(stat_cols[2].number_input("CON", min_value=-5, max_value=10, value=0)),
            "int": int(stat_cols[3].number_input("INT", min_value=-5, max_value=10, value=0)),
            "wis": int(stat_cols[4].number_input("WIS", min_value=-5, max_value=10, value=0)),
            "cha": int(stat_cols[5].number_input("CHA", min_value=-5, max_value=10, value=0)),
        }

        attacks = st.text_area(
            "Attacks",
            value="Strike +1 (1d4)",
            height=110,
            help="One attack per line. Foundry reads entries like: 2 Claw +3 (1d6).",
        )
        traits = st.text_area(
            "Traits",
            height=130,
            help="One trait per line. A period after the trait name becomes the Foundry feature title.",
        )
        submitted = st.form_submit_button("Preview manual monster", type="primary")

    if submitted:
        if not name.strip():
            st.error("Give the monster a name before previewing it.")
            return
        set_generated_payload(
            manual_monster_payload(
                name=name,
                level=int(level),
                role=role,
                alignment=alignment,
                ac=int(ac),
                hp=int(hp),
                mv=mv,
                morale=int(morale),
                stats=stats,
                attacks=attacks,
                traits=traits,
                description=description,
            )
        )


def foundry_id(seed: str) -> str:
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    return "".join(alphabet[byte % len(alphabet)] for byte in digest[:16])


def foundry_stats(stats: dict) -> dict:
    return {
        name: {"mod": int(stats.get(name, 0)) if isinstance(stats, dict) else 0}
        for name in ["str", "int", "dex", "wis", "con", "cha"]
    }


def foundry_alignment(value: object) -> str:
    normalized = str(value or "N").strip().lower()
    return {
        "c": "chaotic",
        "chaotic": "chaotic",
        "n": "neutral",
        "neutral": "neutral",
        "l": "lawful",
        "lawful": "lawful",
    }.get(normalized, normalized or "neutral")


def foundry_movement(value: object) -> tuple[str, str]:
    raw = str(value or "near").strip()
    normalized = raw.lower()
    options = ["double near", "far", "near", "close"]
    move = next((option for option in options if option in normalized), "near")
    notes = [part.strip() for part in raw.split(",") if part.strip()]
    note = ", ".join(part for part in notes if part.lower() != move)
    if move == "double near":
        note = ", ".join(part for part in [note, "double near"] if part)
        move = "near"
    return move, note


def html_paragraph(text: object) -> str:
    return f"<p>{escape(text)}</p>"


def parse_attack(attack: str, fallback_bonus: int) -> dict:
    text = str(attack or "Strike").strip()
    match = re.match(
        r"^(?:(?P<num>\d+)\s+)?(?P<name>.+?)\s+(?P<bonus>[+-]?\d+)\s*\((?P<damage>[^)]+)\)",
        text,
        flags=re.IGNORECASE,
    )
    if match:
        attack_num = match.group("num") or "1"
        name = match.group("name").strip().title()
        bonus = int(match.group("bonus"))
        damage = match.group("damage").strip()
    else:
        attack_num = "1"
        name = text.split("(")[0].strip().title() or "Strike"
        bonus = fallback_bonus
        damage_match = re.search(r"\(([^)]+)\)", text)
        damage = damage_match.group(1).strip() if damage_match else "1d4"

    lower = text.lower()
    ranges = ["far"] if "far" in lower else ["near"] if "near" in lower else ["close"]
    dice_match = re.match(r"(?P<num>\d+)d\d+", damage)
    return {
        "name": name,
        "num": attack_num,
        "bonus": bonus,
        "damage": damage,
        "num_dice": dice_match.group("num") if dice_match else "1",
        "ranges": ranges,
    }


def foundry_stats_block(payload: dict) -> str:
    stats = payload.get("stats", {})

    def stat(name: str) -> str:
        value = stats.get(name, 0) if isinstance(stats, dict) else 0
        return f"+{value}" if isinstance(value, int) and value >= 0 else str(value)

    attacks = " or ".join(str(attack).lower() for attack in payload.get("attacks") or ["strike +1 (1d4)"])
    return (
        f"<p><strong>AC</strong> {escape(payload.get('ac', 10))}, "
        f"<strong>HP</strong> {escape(payload.get('hp', 1))}, "
        f"<strong>ATK</strong> {escape(attacks)}, "
        f"<strong>MV</strong> {escape(payload.get('mv', 'near'))}, "
        f"<strong>S</strong> {escape(stat('str'))}, "
        f"<strong>D</strong> {escape(stat('dex'))}, "
        f"<strong>C</strong> {escape(stat('con'))}, "
        f"<strong>I</strong> {escape(stat('int'))}, "
        f"<strong>W</strong> {escape(stat('wis'))}, "
        f"<strong>Ch</strong> {escape(stat('cha'))}, "
        f"<strong>AL</strong> <strong>{escape(payload.get('alignment', 'N'))}</strong>, "
        f"<strong>LV</strong> {escape(payload.get('level', 1))}</p>"
    )


def foundry_item_stats() -> dict:
    return {
        "compendiumSource": None,
        "duplicateSource": None,
        "exportSource": None,
        "coreVersion": "13.351",
        "systemId": "shadowdark",
        "systemVersion": "3.6.2",
        "lastModifiedBy": None,
    }


def foundry_actor_stats() -> dict:
    return {
        "compendiumSource": None,
        "duplicateSource": None,
        "exportSource": None,
        "coreVersion": "13.351",
        "systemId": "shadowdark",
        "systemVersion": "3.6.2",
        "lastModifiedBy": None,
    }


def foundry_prototype_token(name: str) -> dict:
    return {
        "actorLink": False,
        "alpha": 1,
        "appendNumber": False,
        "bar1": {"attribute": None},
        "bar2": {"attribute": None},
        "detectionModes": [],
        "displayBars": 0,
        "displayName": 0,
        "disposition": -1,
        "flags": {},
        "height": 1,
        "light": {
            "alpha": 0.5,
            "angle": 360,
            "animation": {"intensity": 5, "reverse": False, "speed": 5, "type": None},
            "attenuation": 0.5,
            "bright": 0,
            "color": None,
            "coloration": 1,
            "contrast": 0,
            "darkness": {"max": 1, "min": 0},
            "dim": 0,
            "luminosity": 0.5,
            "negative": False,
            "priority": 0,
            "saturation": 0,
            "shadows": 0,
        },
        "lockRotation": False,
        "movementAction": None,
        "name": name,
        "occludable": {"radius": 0},
        "prependAdjective": False,
        "randomImg": False,
        "ring": {
            "colors": {"background": None, "ring": None},
            "effects": 1,
            "enabled": False,
            "subject": {"scale": 1, "texture": None},
        },
        "rotation": 0,
        "sight": {
            "angle": 360,
            "attenuation": 0.1,
            "brightness": 0,
            "color": None,
            "contrast": 0,
            "enabled": False,
            "range": 100,
            "saturation": 0,
            "visionMode": "basic",
        },
        "texture": {
            "alphaThreshold": 0.75,
            "anchorX": 0.5,
            "anchorY": 0.5,
            "fit": "contain",
            "offsetX": 0,
            "offsetY": 0,
            "rotation": 0,
            "scaleX": 1,
            "scaleY": 1,
            "src": "icons/svg/mystery-man.svg",
            "tint": "#ffffff",
        },
        "turnMarker": {"animation": None, "disposition": False, "mode": 1, "src": None},
        "width": 1,
    }


def foundry_attack_item(actor_name: str, attack_text: str, index: int, fallback_bonus: int) -> dict:
    attack = parse_attack(attack_text, fallback_bonus)
    return {
        "_id": foundry_id(f"{actor_name}:attack:{index}:{attack_text}"),
        "effects": [],
        "folder": None,
        "img": "icons/skills/melee/weapons-crossed-swords-yellow.webp",
        "name": attack["name"],
        "system": {
            "description": "",
            "source": {"title": ""},
            "attack": {"num": attack["num"]},
            "attackType": "physical",
            "bonuses": {
                "attackBonus": attack["bonus"],
                "critical": {"failureThreshold": 1, "multiplier": 2, "successThreshold": 20},
                "damageBonus": 0,
            },
            "damage": {"numDice": attack["num_dice"], "special": "", "value": attack["damage"]},
            "ranges": attack["ranges"],
        },
        "type": "NPC Attack",
        "_stats": foundry_item_stats(),
        "sort": 0,
        "flags": {},
        "ownership": {"default": 0},
    }


def foundry_feature_item(actor_name: str, trait_text: str, index: int) -> dict:
    name, _, description = str(trait_text).partition(".")
    name = name.strip() or "Feature"
    description = description.strip() or str(trait_text).strip()
    return {
        "_id": foundry_id(f"{actor_name}:feature:{index}:{trait_text}"),
        "effects": [],
        "folder": None,
        "img": "icons/creatures/abilities/dragon-breath-purple.webp",
        "name": name,
        "system": {
            "description": html_paragraph(description),
            "source": {"title": ""},
            "predefinedEffects": "",
        },
        "type": "NPC Feature",
        "_stats": foundry_item_stats(),
        "sort": 0,
        "flags": {},
        "ownership": {"default": 0},
    }


def foundry_actor_payload(payload: dict) -> dict:
    name = str(payload.get("name") or "Untitled Monster")
    level = int(payload.get("level") or 1)
    hp = int(payload.get("hp") or 1)
    stats = payload.get("stats") if isinstance(payload.get("stats"), dict) else {}
    attacks = payload.get("attacks") or ["Strike +1 (1d4)"]
    traits = payload.get("traits") or []
    fallback_bonus = max(1, level)
    move, move_note = foundry_movement(payload.get("mv"))
    notes = "\n".join(
        [
            f"<p><i>{escape(payload.get('description', ''))}</i></p>",
            foundry_stats_block(payload),
            *[
                f"<p><strong>{escape(str(trait).partition('.')[0].strip() or 'Feature')}</strong>. "
                f"{escape(str(trait).partition('.')[2].strip() or trait)}</p>"
                for trait in traits
            ],
        ]
    )
    return {
        "effects": [],
        "folder": None,
        "img": "icons/svg/mystery-man.svg",
        "items": [
            *[foundry_attack_item(name, attack, index, fallback_bonus) for index, attack in enumerate(attacks)],
            *[foundry_feature_item(name, trait, index) for index, trait in enumerate(traits)],
        ],
        "name": name,
        "prototypeToken": foundry_prototype_token(name),
        "system": {
            "alignment": foundry_alignment(payload.get("alignment")),
            "attributes": {
                "ac": {"value": int(payload.get("ac") or 10)},
                "hp": {"max": hp, "value": hp, "hd": 0},
            },
            "level": {"value": level},
            "notes": notes,
            "abilities": foundry_stats(stats),
            "darkAdapted": True,
            "move": move,
            "moveNote": move_note,
            "spellcastingAbility": "",
            "spellcastingBonus": 0,
            "spellcastingAttackNum": 0,
        },
        "type": "NPC",
        "_stats": foundry_actor_stats(),
        "flags": {},
        "ownership": {"default": 0},
    }


def foundry_download_name(payload: dict) -> str:
    name = re.sub(r"[^a-z0-9]+", "-", str(payload.get("name", "monster")).lower()).strip("-")
    return f"fvtt-Actor-{name or 'monster'}.json"


def foundry_item_type(payload: dict) -> str:
    item_type = canonical_item_type(payload.get("item_type") or "Basic")
    if item_type == SCROLLS_WANDS_TYPE:
        return "Wand" if scrolls_wands_kind(payload) == "wand" else "Scroll"
    available = {foundry_type.lower(): foundry_type for foundry_type in load_foundry_item_types()}
    return available.get(item_type.lower(), "Basic")


def scrolls_wands_kind(payload: dict) -> str:
    explicit = str(payload.get("scroll_wand_kind") or "").strip().lower()
    if explicit in {"scroll", "wand"}:
        return explicit
    name = str(payload.get("name") or "").lower()
    slot = str(payload.get("slot") or "").lower()
    if "wand" in name or slot == "held":
        return "wand"
    return "scroll"


def foundry_item_img(payload: dict) -> str:
    if payload.get("weapon_img"):
        return str(payload.get("weapon_img"))
    if payload.get("armor_img"):
        return str(payload.get("armor_img"))
    if foundry_item_type(payload) == "Wand":
        return "icons/weapons/wands/wand-gem-violet.webp"
    item_type = item_profile_key(payload.get("item_type"))
    return {
        "armor": "icons/equipment/chest/breastplate-layered-steel.webp",
        "curio": "icons/commodities/treasure/token-runed-os-grey.webp",
        "potion": "icons/consumables/potions/bottle-round-empty-glass.webp",
        "relic": "icons/commodities/treasure/reliquary-gold-red.webp",
        "ring": "icons/equipment/finger/ring-band-engraved-scrolls-silver.webp",
        "scroll": "icons/sundries/scrolls/scroll-bound-sealed-red.webp",
        "tool": "icons/tools/hand/hammer-and-nail.webp",
        "weapon": "icons/weapons/swords/swords-short.webp",
        "wondrous": "icons/magic/symbols/rune-sigil-hook-white-red.webp",
    }.get(item_type, "icons/svg/item-bag.svg")


def foundry_item_description(payload: dict) -> str:
    parts = []
    item_type = foundry_item_type(payload)
    is_weapon = item_type == "Weapon"
    is_spell_item = item_type in {"Scroll", "Wand"}
    is_treasure = is_basic_treasure_type(item_type)
    if payload.get("description"):
        if is_spell_item and str(payload.get("description", "")).lstrip().startswith("<p"):
            parts.append(str(payload.get("description", "")))
        else:
            parts.append(f"<p>{escape(payload.get('description', ''))}</p>")
    if payload.get("effect"):
        parts.append(f"<p>{escape(payload.get('effect', ''))}</p>")
    if payload.get("drawback"):
        parts.append(f"<p><strong>Curse.</strong> {escape(payload.get('drawback', ''))}</p>")
    details = []
    detail_fields = [] if is_spell_item else [("Quality", "quality"), ("Material", "material")]
    if is_treasure:
        detail_fields.insert(1, ("Category", "treasure_category"))
    if not is_weapon and not is_spell_item and not is_treasure:
        detail_fields.extend([("Activation", "activation"), ("Duration", "duration"), ("Recharge", "recharge")])
    for label, key in detail_fields:
        value = payload.get(key)
        if value:
            details.append(f"<strong>{label}</strong> {escape(value)}")
    charges = int(payload.get("charges") or 0)
    if charges and not is_weapon and not is_spell_item and not is_treasure:
        details.append(f"<strong>Charges</strong> {charges}")
    attack_bonus = int(payload.get("attack_bonus") or 0)
    if attack_bonus:
        details.append(f"<strong>Attack Bonus</strong> +{attack_bonus}")
    damage_bonus = int(payload.get("damage_bonus") or 0)
    if damage_bonus:
        details.append(f"<strong>Damage Bonus</strong> +{damage_bonus}")
    if details:
        parts.append(f"<p>{'; '.join(details)}</p>")
    return "\n".join(parts)


def foundry_cost(price_gp: object) -> dict:
    try:
        gp = max(0, int(price_gp))
    except (TypeError, ValueError):
        gp = 0
    return {"cp": 0, "gp": gp, "sp": 0}


def foundry_slots(payload: dict) -> dict:
    if payload.get("slots_used") is not None:
        try:
            raw_slots = float(payload.get("slots_used") or 0)
            slots_used = max(0, raw_slots)
            if slots_used.is_integer():
                slots_used = int(slots_used)
            return {"free_carry": 0, "per_slot": 1, "slots_used": slots_used}
        except (TypeError, ValueError):
            pass
    slot = str(payload.get("slot") or "carried").lower()
    slots_used = 0 if slot in {"worn", "ring"} else 1
    return {"free_carry": 0, "per_slot": 1, "slots_used": slots_used}


def foundry_damage_parts(value: object) -> tuple[int, str]:
    damage = str(value or "").strip()
    match = re.match(r"(?:(\d+))?(d\d+)", damage)
    num_dice = int(match.group(1)) if match and match.group(1) else 1
    die = match.group(2) if match else "d4"
    return num_dice, die


def foundry_weapon_properties(properties: object) -> list[str]:
    if not isinstance(properties, list):
        return []
    property_refs = load_foundry_property_refs()
    excluded_refs = {
        ref.lower()
        for name, ref in property_refs.items()
        if name.lower() in WEAPON_EXCLUDED_PROPERTIES
    }
    refs = []
    for prop in properties:
        prop_text = str(prop)
        if not weapon_property_allowed(prop_text) or prop_text.lower() in excluded_refs:
            continue
        if prop_text.startswith("Compendium."):
            refs.append(prop_text)
            continue
        ref = property_refs.get(prop_text.lower())
        if ref and ref not in refs:
            refs.append(ref)
    return refs


def foundry_armor_properties(payload: dict) -> list[str]:
    export_properties = payload.get("armor_export_properties")
    if isinstance(export_properties, list):
        return [str(prop) for prop in export_properties if prop]
    if isinstance(payload.get("properties"), list):
        return [str(prop) for prop in payload.get("properties") if str(prop).startswith("Compendium.")]
    return []


def scroll_spell_name(payload: dict) -> str:
    if payload.get("placeholder"):
        return ""
    if payload.get("spell_name"):
        return str(payload.get("spell_name"))
    name = str(payload.get("name") or "Scroll")
    cleaned = re.sub(r"^(scroll|wand)\s+of\s+", "", name, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"\s+(scroll|wand)$", "", cleaned, flags=re.IGNORECASE).strip()
    return cleaned or name


def foundry_spell_duration(value: object) -> dict:
    duration = str(value or "instant").strip().lower()
    if duration in {"instant", "instantaneous"}:
        return {"type": "instant", "value": 1}
    match = re.search(r"(\d+)", duration)
    amount = int(match.group(1)) if match else 1
    if "round" in duration:
        return {"type": "round", "value": amount}
    if "turn" in duration:
        return {"type": "turn", "value": amount}
    if "minute" in duration:
        return {"type": "minute", "value": amount}
    if "hour" in duration:
        return {"type": "hour", "value": amount}
    if "day" in duration or "rest" in duration:
        return {"type": "day", "value": amount}
    return {"type": "instant", "value": 1}


def scroll_tier(payload: dict) -> int:
    if payload.get("placeholder"):
        return 0
    if payload.get("spell_tier"):
        return int(payload.get("spell_tier") or 0)
    quality = str(payload.get("quality") or "Normal")
    return {"Poor": 1, "Normal": 1, "Fabulous": 2, "Legendary": 3}.get(quality, 1)


def scroll_spell_img(payload: dict) -> str:
    if payload.get("spell_img"):
        return str(payload.get("spell_img"))
    text = f"{payload.get('name', '')} {payload.get('description', '')} {payload.get('effect', '')}".lower()
    if any(word in text for word in ["cure", "heal", "life", "wound"]):
        return "icons/magic/life/cross-explosion-burst-green.webp"
    if any(word in text for word in ["fire", "flame", "burn", "ember"]):
        return "icons/magic/fire/flame-burning-hand-orange.webp"
    if any(word in text for word in ["ward", "protect", "shield"]):
        return "icons/magic/defensive/shield-barrier-flaming-diamond-blue.webp"
    if any(word in text for word in ["omen", "danger", "detect", "learn"]):
        return "icons/magic/perception/eye-ringed-glow-angry-small-red.webp"
    return foundry_item_img(payload)


def foundry_shadowdark_spell_flags(item_type: str = "Scroll", wand_uses: int = 0) -> dict:
    extras = {
        "wandUses": (
            {"enabled": True, "current": int(wand_uses), "max": int(wand_uses)}
            if int(wand_uses or 0) > 0
            else {"enabled": False}
        ),
    } if item_type == "Wand" else {}
    extras.update(
        {
            "targeting": {
                "mode": "targeted",
                "template": {
                    "type": "circle",
                    "size": 30,
                    "fillColor": "#4e9a06",
                    "placement": "choose",
                    "deleteMode": "none",
                    "hideOutline": False,
                    "excludeCaster": False,
                    "tokenMagic": {"texture": "", "opacity": 0.5, "preset": "NOFX"},
                },
            },
            "templateEffects": {
                "enabled": False,
                "triggers": {"onEnter": False, "onTurnStart": False, "onTurnEnd": False, "onLeave": False},
                "damage": {"formula": "", "type": ""},
                "save": {"enabled": False, "dc": "12", "ability": "dex", "halfOnSuccess": True},
                "applyConfiguredEffects": False,
                "runItemMacro": False,
            },
            "auraEffects": {
                "enabled": False,
                "attachTo": "caster",
                "radius": 30,
                "triggers": {
                    "onEnter": False,
                    "onLeave": False,
                    "onSourceTurnStart": False,
                    "onSourceTurnEnd": False,
                    "onTargetTurnStart": False,
                    "onTargetTurnEnd": False,
                },
                "damage": {"formula": "", "type": ""},
                "damageTriggers": {
                    "onEnter": False,
                    "onLeave": False,
                    "onSourceTurnStart": False,
                    "onSourceTurnEnd": False,
                    "onTargetTurnStart": False,
                    "onTargetTurnEnd": False,
                },
                "save": {"enabled": False, "dc": 12, "ability": "con", "halfOnSuccess": False},
                "disposition": "all",
                "includeSelf": False,
                "applyToOriginator": True,
                "checkVisibility": False,
                "animation": {"enabled": True, "style": "circle", "tint": "#4488ff", "scaleMultiplier": 1, "opacity": 0.6},
                "tokenFilters": {"enabled": False, "preset": ""},
                "applyConfiguredEffects": False,
                "effectsTriggers": {
                    "onEnter": False,
                    "onLeave": False,
                    "onSourceTurnStart": False,
                    "onSourceTurnEnd": False,
                    "onTargetTurnStart": False,
                    "onTargetTurnEnd": False,
                },
                "runItemMacro": False,
                "macroTriggers": {
                    "onEnter": False,
                    "onLeave": False,
                    "onSourceTurnStart": False,
                    "onSourceTurnEnd": False,
                    "onTargetTurnStart": False,
                    "onTargetTurnEnd": False,
                },
            },
            "spellDamage": {
                "enabled": False,
                "damageType": "",
                "damageRequirement": "",
                "damageRequirementFailAction": "zero",
                "formulaType": "basic",
                "numDice": 1,
                "dieType": "d6",
                "bonus": 0,
                "scaling": "none",
                "scalingDice": 0,
                "formula": "",
                "tieredFormula": "",
                "effects": "[]",
                "criticalEffects": "[]",
                "effectsRequirement": "",
                "effectsApplyToTarget": True,
                "effectSelectionMode": "all",
                "trackDuration": False,
                "perTurnTrigger": "start",
                "perTurnDamage": "",
                "reapplyEffects": False,
            },
            "summoning": {"enabled": False, "profiles": "[]", "deleteAtExpiry": False},
            "itemGive": {"enabled": False, "profiles": "[]"},
        }
    )
    if item_type == "Scroll":
        extras["unidentified"] = True
    return {
        "shadowdark-extras": {
            **extras,
        }
    }


def foundry_potion_flags(payload: dict) -> dict:
    healing = str(payload.get("potion_healing") or "")
    num_dice, die_type = potion_healing_parts(healing)
    spell_damage = {
        "enabled": bool(healing),
        "damageType": "Healing" if healing else "",
        "formulaType": "basic",
        "numDice": num_dice,
        "dieType": die_type,
        "bonus": 0,
        "scaling": "none",
        "scalingDice": 0,
        "formula": "",
        "tieredFormula": "",
        "damageRequirement": "",
        "damageRequirementFailAction": "half",
        "effectsRequirement": "",
        "effectsApplyToTarget": False,
        "effectSelectionMode": "all",
        "trackDuration": False,
        "perTurnTrigger": "start",
        "perTurnDamage": "",
        "reapplyEffects": False,
    }
    flags = {
        "shadowdark-extras": {
            "unidentified": True,
            "unidentifiedName": payload.get("unidentified_name") or "Unknown Potion",
            "spellDamage": spell_damage,
            "summoning": {"enabled": False, "deleteAtExpiry": False},
            "itemGive": {"enabled": False},
            "coatingPoison": {
                "enabled": False,
                "formulaType": "basic",
                "numDice": 1,
                "dieType": "d6",
                "bonus": 0,
                "formula": "",
                "tieredFormula": "",
                "usage": None,
            },
            "unidentifiedDescription": payload.get("unidentified_description") or "",
            "itemMacro": {"runAsGm": False, "executeOnUse": True},
        }
    }
    if healing:
        flags["itemacro"] = {"macro": {"command": f"roll {healing}\napply that amount as HP healing to the target/user"}}
    return flags


def foundry_item_payload(payload: dict) -> dict:
    item_type = foundry_item_type(payload)
    name = str(payload.get("name") or "Untitled Item")
    attack_bonus = int(payload.get("attack_bonus") or 0)
    damage_bonus = int(payload.get("damage_bonus") or 0)
    base_system = {
        "description": foundry_item_description(payload),
        "source": {"title": ""},
        "broken": False,
        "canBeEquipped": item_type == "Weapon"
        or str(payload.get("slot") or "").lower() in {"armor", "held", "shield hand", "weapon hand", "worn"},
        "cost": foundry_cost(payload.get("price_gp")),
        "equipped": False,
        "isPhysical": True,
        "magicItem": False,
        "quantity": 1,
        "slots": foundry_slots(payload),
        "stashed": False,
        "light": {"isSource": False},
        "treasure": is_basic_treasure_type(item_type),
    }
    if item_type == "Weapon":
        num_dice, damage_die = foundry_damage_parts(payload.get("damage") or "d4")
        properties = payload.get("properties") or []
        one_handed = damage_die
        two_handed = str(payload.get("two_handed_damage") or "")
        if "Versatile" in properties:
            two_handed = dice_step(damage_die, 1)
        elif "Two-Handed" in properties:
            one_handed = ""
            two_handed = damage_die
        base_system.update(
            {
                "isAmmunition": False,
                "ammoClass": "",
                "baseWeapon": payload.get("base_weapon") or "",
                "bonuses": {
                    "attackBonus": attack_bonus,
                    "critical": {"failureThreshold": 1, "multiplier": 2, "successThreshold": 20},
                    "damageBonus": damage_bonus,
                    "damageMultiplier": 1,
                },
                "damage": {"numDice": num_dice, "oneHanded": one_handed, "twoHanded": two_handed, "bonus": damage_bonus},
                "properties": foundry_weapon_properties(properties),
                "range": payload.get("range") or "close",
                "type": "ranged" if payload.get("range") == "far" else "melee",
                "weaponMastery": False,
                "attackBonus": attack_bonus,
                "predefinedEffects": "",
            }
        )
    elif item_type == "Armor":
        base_system.update(
            {
                "ac": {
                    "attribute": payload.get("armor_ac_attribute") or "",
                    "base": int(payload.get("armor_ac_base") or 0),
                    "modifier": int(payload.get("armor_ac_modifier") or 0),
                },
                "baseArmor": payload.get("base_armor") or "",
                "properties": foundry_armor_properties(payload),
                "predefinedEffects": "",
            }
        )
    elif item_type in {"Scroll", "Wand"}:
        base_system.pop("light", None)
        base_system.pop("treasure", None)
        base_system.update(
            {
                "class": list(payload.get("spell_class") or []),
                "duration": payload.get("spell_duration") or foundry_spell_duration(payload.get("duration")),
                "range": payload.get("spell_range") or payload.get("range") or "close",
                "tier": scroll_tier(payload),
                "canBeEquipped": False,
                "isAmmunition": False,
                "magicItem": True,
                "spellName": scroll_spell_name(payload),
                "predefinedEffects": "",
                "spellImg": scroll_spell_img(payload),
            }
        )
        if item_type == "Wand":
            base_system["lost"] = False
    elif item_type == "Potion":
        base_system.pop("light", None)
        base_system.pop("treasure", None)
        base_system.update(
            {
                "class": [],
                "duration": {"type": "", "value": 1},
                "range": "",
                "tier": 1,
                "canBeEquipped": False,
                "isAmmunition": False,
                "magicItem": True,
                "spellName": "",
            }
        )
    else:
        base_system.update(
            {
                "charges": {"max": int(payload.get("charges") or 0), "value": int(payload.get("charges") or 0)},
                "itemType": canonical_item_type(payload.get("item_type") or "curio"),
                "rarity": payload.get("quality") or payload.get("rarity") or "Normal",
            }
        )
        if is_basic_treasure_type(item_type):
            base_system.update(
                {
                    "treasure": True,
                    "category": "basic",
                    "treasureCategory": payload.get("treasure_category") or "",
                    "currency": payload.get("currency") or "gp",
                    "value": int(payload.get("price_gp") or 0),
                }
            )
    return {
        "name": name,
        "type": item_type,
        "img": foundry_item_img(payload),
        "system": base_system,
        "effects": [],
        "folder": None,
        "flags": (
            {"shadowdark-extras": {"baseDamageType": "standard"}}
            if item_type == "Weapon"
            else foundry_shadowdark_spell_flags(item_type, int(payload.get("wand_uses") or payload.get("charges") or 0))
            if item_type in {"Scroll", "Wand"}
            else foundry_potion_flags(payload)
            if item_type == "Potion"
            else {}
        ),
        "_stats": foundry_item_stats(),
        "ownership": {"default": 0},
    }


def foundry_item_download_name(payload: dict) -> str:
    item_type = str(foundry_item_type(payload) or "item").lower()
    name = re.sub(r"[^a-z0-9]+", "-", str(payload.get("name", item_type)).lower()).strip("-")
    return f"fvtt-Item-{item_type}-{name or 'item'}.json"


def save_foundry_actor_file(payload: dict) -> Path:
    EXPORT_DIR.mkdir(exist_ok=True)
    path = EXPORT_DIR / foundry_download_name(payload)
    path.write_text(json.dumps(foundry_actor_payload(payload), indent=2), encoding="utf-8")
    return path


def save_foundry_item_file(payload: dict) -> Path:
    EXPORT_DIR.mkdir(exist_ok=True)
    path = EXPORT_DIR / foundry_item_download_name(payload)
    path.write_text(json.dumps(foundry_item_payload(payload), indent=2), encoding="utf-8")
    return path


def save_foundry_treasure_files(payload: dict) -> list[Path]:
    EXPORT_DIR.mkdir(exist_ok=True)
    saved_paths = []
    items = payload.get("items") if isinstance(payload.get("items"), list) else []
    foundry_items = payload.get("foundry_items") if isinstance(payload.get("foundry_items"), list) else []
    if items:
        for item in items:
            if isinstance(item, dict):
                saved_paths.append(save_foundry_item_file(item))
        return saved_paths
    for index, foundry_item in enumerate(foundry_items, start=1):
        if not isinstance(foundry_item, dict):
            continue
        item_type = str(foundry_item.get("type") or "item").lower()
        name = re.sub(r"[^a-z0-9]+", "-", str(foundry_item.get("name", item_type)).lower()).strip("-")
        path = EXPORT_DIR / f"fvtt-Item-{item_type}-{index:02d}-{name or 'item'}.json"
        path.write_text(json.dumps(foundry_item, indent=2), encoding="utf-8")
        saved_paths.append(path)
    return saved_paths


def foundry_treasure_items(payload: dict) -> list[dict]:
    items = payload.get("items") if isinstance(payload.get("items"), list) else []
    if items:
        return [foundry_item_payload(item) for item in items if isinstance(item, dict)]
    foundry_items = payload.get("foundry_items") if isinstance(payload.get("foundry_items"), list) else []
    return [item for item in foundry_items if isinstance(item, dict)]


def foundry_treasure_download_name(payload: dict) -> str:
    name = re.sub(r"[^a-z0-9]+", "-", str(payload.get("name", "treasure")).lower()).strip("-")
    return f"fvtt-Treasure-{name or 'treasure'}.json"


def save_foundry_treasure_bundle_file(payload: dict) -> Path:
    EXPORT_DIR.mkdir(exist_ok=True)
    path = EXPORT_DIR / foundry_treasure_download_name(payload)
    path.write_text(json.dumps(foundry_treasure_items(payload), indent=2), encoding="utf-8")
    return path


def set_generated_payload(payload: dict) -> None:
    st.session_state.generated = payload
    st.session_state.generation_serial = st.session_state.get("generation_serial", 0) + 1


def escape(value: object) -> str:
    return html.escape("" if value is None else str(value))


def render_list(items: object) -> str:
    if isinstance(items, list) and items:
        return "".join(f"<li>{escape(item)}</li>" for item in items)
    return "<li>None listed</li>"


def render_source_refs(payload: dict) -> str:
    refs = payload.get("source_refs") or []
    if not refs:
        return "<p class='muted'>No source references attached.</p>"
    parts = []
    for ref in refs:
        document = escape(ref.get("document", "Source"))
        page = escape(ref.get("page", "?"))
        summary = escape(ref.get("summary", "Inspiration reference."))
        parts.append(f"<li><strong>{document}, p. {page}</strong><br>{summary}</li>")
    return f"<ul>{''.join(parts)}</ul>"


def render_stat_grid(stats: dict) -> str:
    names = ["str", "dex", "con", "int", "wis", "cha"]
    cells = []
    for name in names:
        value = stats.get(name, 0) if isinstance(stats, dict) else 0
        value_text = f"+{value}" if isinstance(value, int) and value >= 0 else str(value)
        cells.append(
            "<div class='stat-cell'>"
            f"<span>{name.upper()}</span>"
            f"<strong>{escape(value_text)}</strong>"
            "</div>"
        )
    return "".join(cells)


def render_creation_sheet(payload: dict) -> None:
    kind = payload.get("kind", "monster")
    if kind == "item":
        render_item_sheet(payload)
    elif kind == "treasure":
        render_treasure_sheet(payload)
    else:
        render_monster_sheet(payload)


def render_weapon_line(payload: dict) -> str:
    if not payload.get("damage"):
        return ""
    damage = escape(payload.get("damage"))
    if payload.get("two_handed_damage"):
        damage = f"{damage} / {escape(payload.get('two_handed_damage'))}"
    base = escape(str(payload.get("base_weapon") or payload.get("name", "")).title())
    return (
        "<h3>Weapon</h3>"
        f"<p><strong>Base</strong> {base}; "
        f"<strong>Damage</strong> {damage}; "
        f"<strong>Range</strong> {escape(payload.get('range'))}</p>"
    )


def render_field_rows(rows: list[tuple[str, object]]) -> str:
    return "".join(
        "<div class='item-field-row'>"
        f"<span>{escape(label)}</span>"
        f"<strong>{escape(value if value not in {None, ''} else '-')}</strong>"
        "</div>"
        for label, value in rows
    )


def render_monster_text_rows(values: object) -> str:
    if not isinstance(values, list) or not values:
        return "<p class='muted'>None listed.</p>"
    return "".join(
        "<div class='monster-text-row'>"
        f"<span>{escape(value)}</span>"
        "</div>"
        for value in values
    )


def render_monster_ability_rows(stats: dict) -> str:
    rows = []
    labels = [("STR", "str"), ("DEX", "dex"), ("CON", "con"), ("INT", "int"), ("WIS", "wis"), ("CHA", "cha")]
    for label, key in labels:
        value = stats.get(key, 0) if isinstance(stats, dict) else 0
        value_text = f"+{value}" if isinstance(value, int) and value >= 0 else str(value)
        rows.append((label, value_text))
    return render_field_rows(rows)


def render_monster_sheet(payload: dict) -> None:
    subtitle_parts = [
        f"Level {payload.get('level', '?')}",
        str(payload.get("role", "creature")).title(),
        f"AL {payload.get('alignment', '?')}",
    ]
    description = escape(payload.get("description", "")) or "<span class='muted'>No description.</span>"
    st.markdown(
        f"""
        <section class="sheet monster-foundry-sheet">
          <div class="item-title-bar monster-title-bar">
            <div class="item-icon-box monster-icon-box">{escape(str(payload.get("name", "M"))[:1].upper())}</div>
            <div>
              <h2>{escape(payload.get("name", "Untitled Monster"))}</h2>
              <p>{escape(" / ".join(subtitle_parts))}</p>
            </div>
          </div>
          <div class="item-sheet-tabs">
            <span class="active">Details</span>
          </div>
          <div class="monster-sheet-body">
            <section class="monster-panel monster-panel-combat">
              <h3>Combat</h3>
              {render_field_rows([
                  ("AC", payload.get("ac", "?")),
                  ("HP", payload.get("hp", "?")),
                  ("Move", payload.get("mv", "?")),
                  ("Morale", payload.get("morale", "?")),
              ])}
            </section>
            <section class="monster-panel monster-panel-abilities">
              <h3>Abilities</h3>
              {render_monster_ability_rows(payload.get("stats", {}))}
            </section>
            <section class="monster-panel monster-panel-attacks">
              <h3>Attacks</h3>
              {render_monster_text_rows(payload.get("attacks"))}
            </section>
            <section class="monster-panel monster-panel-traits">
              <h3>Traits</h3>
              {render_monster_text_rows(payload.get("traits"))}
            </section>
            <section class="monster-panel monster-panel-description">
              <h3>Description</h3>
              <p>{description}</p>
            </section>
            <section class="monster-panel monster-panel-source">
              <h3>Source Page References</h3>
              {render_source_refs(payload)}
            </section>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def item_sheet_details(payload: dict) -> str:
    item_type = str(payload.get("item_type") or "")
    is_weapon = item_type.lower() == "weapon"
    is_armor = item_type.lower() == "armor"
    is_treasure = is_basic_treasure_type(item_type)
    if is_weapon:
        weapon_type = "Ranged" if payload.get("range") == "far" else "Melee"
        rows = [
            ("Base Weapon", str(payload.get("base_weapon") or payload.get("name") or "-").title()),
            ("Type", weapon_type),
            ("Damage Type", "Standard Damage"),
            ("Range", payload.get("range") or "-"),
            ("1H Damage", payload.get("damage") or "-"),
            ("2H Damage", payload.get("two_handed_damage") or "-"),
        ]
    elif is_armor:
        ac_base = int(payload.get("armor_ac_base") or 0)
        ac_modifier = int(payload.get("armor_ac_modifier") or 0)
        ac_text = f"+{ac_modifier}" if ac_modifier and not ac_base else str(ac_base or ac_modifier or 0)
        rows = [
            ("Base Armor", str(payload.get("base_armor") or payload.get("name") or "-").title()),
            ("AC", ac_text),
            ("DEX Applies", "Yes" if payload.get("armor_ac_attribute") == "dex" else "No"),
            ("Slot", payload.get("slot") or "armor"),
            ("Slots Used", payload.get("slots_used") or 1),
            ("Quality", payload.get("quality") or "-"),
        ]
    elif is_treasure:
        rows = [
            ("Treasure Category", payload.get("treasure_category") or "-"),
            ("Material", payload.get("material") or "-"),
            ("Quality", payload.get("quality") or "-"),
            ("Currency", payload.get("currency") or "gp"),
            ("Carry", payload.get("slot") or "carried"),
        ]
    else:
        rows = [
            ("Item Type", payload.get("item_type") or "-"),
            ("Quality", payload.get("quality") or "-"),
            ("Activation", payload.get("activation") or "-"),
            ("Duration", payload.get("duration") or "-"),
            ("Recharge", payload.get("recharge") or "-"),
        ]
        if item_profile_key(item_type) == "potion":
            rows = [
                ("Item Type", "Potion"),
                ("Quality", payload.get("quality") or "-"),
                ("Identified", payload.get("name") or "-"),
                ("Unidentified", payload.get("unidentified_name") or "-"),
                ("Activation", "drink"),
            ]
    return render_field_rows(rows)


def render_item_cost_box(payload: dict) -> str:
    return render_field_rows([("GP", payload.get("price_gp", 0)), ("SP", 0), ("CP", 0)])


def render_item_slots_box(payload: dict) -> str:
    rows = [("Quantity", 1), ("Carry Slot", payload.get("slot") or "carried"), ("Slots Used", payload.get("slots_used", 1))]
    if payload.get("charges"):
        rows.append(("Charges", payload.get("charges")))
    if payload.get("base_weapon"):
        rows.append(("Base", str(payload.get("base_weapon")).title()))
    return render_field_rows(rows)


def render_item_properties_box(payload: dict) -> str:
    item_type = str(payload.get("item_type") or "")
    props = [
        str(prop).title()
        for prop in payload.get("properties", [])
        if prop and weapon_property_allowed(prop) and not str(prop).startswith("Compendium.")
    ]
    if payload.get("attack_bonus"):
        props.append(f"Attack +{payload.get('attack_bonus')}")
    if payload.get("damage_bonus"):
        props.append(f"Damage +{payload.get('damage_bonus')}")
    if payload.get("material"):
        props.append(f"Material: {payload.get('material')}")
    if payload.get("drawback"):
        props.append("Cursed")
    if is_basic_treasure_type(item_type):
        props.append("Treasure")
    if not props:
        props.append("No special properties")
    return "".join(
        "<div class='item-property-row'>"
        f"<span>{escape(prop)}</span>"
        "<i></i>"
        "</div>"
        for prop in props
    )


def render_item_description_text(description: object) -> str:
    text = str(description or "")
    if not text:
        return ""
    if not text.lstrip().startswith("<p"):
        return f"<p>{escape(text)}</p>"

    def format_uuid_tag(match: re.Match) -> str:
        label = match.group(2).strip()
        label = re.sub(r"^Spell Effect:\s*", "", label, flags=re.IGNORECASE)
        return f"<span class='spell-effect-tag'>{escape(label)}</span>"

    rendered = re.sub(r"@UUID\[([^\]]+)\]\{([^}]+)\}", format_uuid_tag, text)
    rendered = re.sub(r"</p>\s*<p>\s*(<span class='spell-effect-tag'>)", r" \1", rendered)
    rendered = re.sub(r"(<span class='spell-effect-tag'>[^<]+</span>)\s*</p>\s*<p>", r"\1 ", rendered)
    return rendered


def item_quality_glow_class(payload: dict) -> str:
    quality = str(payload.get("quality") or payload.get("rarity") or "Normal").strip().lower()
    if quality == "unstable":
        return "poor"
    if quality == "stable":
        return "normal"
    if quality in {"poor", "normal", "fabulous", "legendary"}:
        return quality
    return "normal"


def treasure_item_icon_kind(item: dict) -> str:
    item_type = foundry_item_type(item).lower()
    identity = " ".join(
        str(item.get(key) or "")
        for key in ("name", "base_armor", "slot", "treasure_category", "scroll_wand_kind")
    ).lower()
    if item_type == "wand" or str(item.get("scroll_wand_kind") or "").lower() == "wand":
        return "wand"
    if item_type == "scroll":
        return "scroll"
    if item_type == "weapon":
        return "sword"
    if item_type == "armor":
        return "shield" if "shield" in identity else "armor"
    if item_type == "potion":
        return "potion"
    if any(word in identity for word in ["coin", "gemstone", "gem", "jewelry", "ring", "necklace", "locket"]):
        return "treasure"
    if any(word in identity for word in ["relic", "religious", "holy", "idol", "censer"]):
        return "relic"
    return "basic"


def treasure_item_icon_svg(item: dict) -> str:
    kind = treasure_item_icon_kind(item)
    if kind not in {"armor", "basic", "potion", "relic", "scroll", "shield", "sword", "treasure", "wand"}:
        kind = "basic"
    return f'<span class="treasure-symbol treasure-symbol-{kind}" aria-hidden="true"><i></i></span>'


def treasure_item_banner_html(item: dict, index: int) -> str:
    item_type = str(item.get("item_type") or foundry_item_type(item) or "Item")
    quality = str(item.get("quality") or item.get("rarity") or "Normal")
    subtitle_parts = [item_type.title(), quality]
    if item.get("treasure_category"):
        subtitle_parts.insert(1, str(item.get("treasure_category")))
    if item.get("price_gp") not in {None, ""}:
        subtitle_parts.append(f"{item.get('price_gp')} gp")
    glow_class = item_quality_glow_class(item)
    return f"""
        <section class="treasure-item-banner treasure-glow-{glow_class}">
          <div class="treasure-item-icon">{treasure_item_icon_svg(item)}</div>
          <div class="treasure-item-banner-text">
            <h3>{escape(item.get("name", "Untitled Item"))}</h3>
            <p>{escape(" / ".join(part for part in subtitle_parts if part))}</p>
          </div>
        </section>
    """


def render_treasure_item_banner(item: dict, index: int) -> None:
    st.markdown(treasure_item_banner_html(item, index), unsafe_allow_html=True)


def item_sheet_html(payload: dict) -> str:
    item_type = str(payload.get("item_type") or "item")
    subtitle_parts = [
        item_type.title(),
        str(payload.get("quality") or "Normal"),
    ]
    if payload.get("treasure_category"):
        subtitle_parts.insert(1, str(payload.get("treasure_category")))
    description_blocks = []
    if payload.get("description"):
        description_blocks.append(render_item_description_text(payload.get("description")))
    if payload.get("unidentified_description"):
        unidentified_text = re.sub(r"</?p>", "", str(payload.get("unidentified_description")))
        description_blocks.append(f"<p><strong>Unidentified.</strong> {escape(unidentified_text)}</p>")
    if payload.get("effect"):
        description_blocks.append(f"<p><strong>Effect.</strong> {escape(payload.get('effect'))}</p>")
    if payload.get("drawback"):
        description_blocks.append(f"<p><strong>Curse.</strong> {escape(payload.get('drawback'))}</p>")
    description_html = "".join(description_blocks) or "<p class='muted'>No description.</p>"
    return f"""
        <section class="sheet item-foundry-sheet">
          <div class="item-title-bar">
            <div class="item-icon-box">{escape(str(payload.get("name", "I"))[:1].upper())}</div>
            <div>
              <h2>{escape(payload.get("name", "Untitled Item"))}</h2>
              <p>{escape(" / ".join(part for part in subtitle_parts if part))}</p>
            </div>
          </div>
          <div class="item-sheet-tabs">
            <span class="active">Details</span>
          </div>
          <div class="item-sheet-body">
            <section class="item-panel item-panel-details">
              <h3>Details</h3>
              {item_sheet_details(payload)}
            </section>
            <section class="item-panel item-panel-description">
              <h3>Description</h3>
              {description_html}
            </section>
            <section class="item-panel item-panel-cost">
              <h3>Cost</h3>
              {render_item_cost_box(payload)}
            </section>
            <section class="item-panel item-panel-slots">
              <h3>Slots</h3>
              {render_item_slots_box(payload)}
            </section>
            <section class="item-panel item-panel-properties">
              <h3>Item Properties</h3>
              {render_item_properties_box(payload)}
            </section>
            <section class="item-panel item-panel-source">
              <h3>Source Page References</h3>
              {render_source_refs(payload)}
            </section>
          </div>
        </section>
    """


def render_treasure_sheet(payload: dict) -> None:
    input_data = payload.get("input") if isinstance(payload.get("input"), dict) else {}
    items = payload.get("items") if isinstance(payload.get("items"), list) else []
    foundry_items = payload.get("foundry_items") if isinstance(payload.get("foundry_items"), list) else []
    subtitle_parts = [
        f"Level {input_data.get('level', '?')}",
        str(input_data.get("locale", "dungeon")).title(),
        str(input_data.get("treasureSize", "medium")).title(),
        str(input_data.get("dangerLevel", "normal")).title(),
    ]
    st.markdown(
        f"""
        <section class="sheet item-foundry-sheet">
          <div class="item-title-bar">
            <div class="item-icon-box">T</div>
            <div>
              <h2>{escape(payload.get("name", "Treasure"))}</h2>
              <p>{escape(" / ".join(subtitle_parts))}</p>
            </div>
          </div>
        </section>
        """,
        unsafe_allow_html=True,
    )
    if items:
        for index, item in enumerate(items, start=1):
            st.html(
                f"""
                <details class="treasure-item-details">
                  <summary>{treasure_item_banner_html(item, index)}</summary>
                  <div class="treasure-item-full-sheet">
                    {item_sheet_html(item)}
                  </div>
                </details>
                """
            )
    elif foundry_items:
        st.json(foundry_items)
    else:
        st.info("No treasure items generated yet.")


def roll_session_choice(state_key: str, choices: list[str]) -> None:
    if choices:
        st.session_state[state_key] = random.choice(choices)


def render_item_sheet(payload: dict) -> None:
    st.markdown(item_sheet_html(payload), unsafe_allow_html=True)


def apply_sheet_styles() -> None:
    st.markdown(
        """
        <style>
        .sheet {
            border: 1px solid #d7d0c4;
            border-radius: 8px;
            background: #fffaf1;
            color: #211b16;
            padding: 22px;
            box-shadow: 0 1px 8px rgba(33, 27, 22, 0.08);
        }
        .sheet h2 {
            margin: 0 0 6px 0;
            font-size: 1.85rem;
            line-height: 1.1;
            letter-spacing: 0;
        }
        .sheet h3 {
            border-top: 1px solid #e4dccf;
            font-size: 0.9rem;
            letter-spacing: 0;
            margin: 18px 0 8px 0;
            padding-top: 12px;
            text-transform: uppercase;
        }
        .sheet ul {
            margin: 0;
            padding-left: 1.15rem;
        }
        .sheet li {
            margin-bottom: 0.45rem;
        }
        .sheet p {
            margin: 0;
        }
        .sheet-kicker {
            color: #7b1f1f;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0;
            margin-bottom: 4px;
            text-transform: uppercase;
        }
        .meta-line {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin: 10px 0 16px 0;
        }
        .meta-line span {
            border: 1px solid #d8c8b4;
            border-radius: 999px;
            padding: 3px 10px;
            background: #f4eadc;
            font-size: 0.83rem;
            font-weight: 650;
        }
        .quick-grid,
        .stat-grid {
            display: grid;
            gap: 8px;
            margin-bottom: 12px;
        }
        .quick-grid {
            grid-template-columns: repeat(4, minmax(0, 1fr));
        }
        .item-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
        .stat-grid {
            grid-template-columns: repeat(6, minmax(0, 1fr));
        }
        .quick-grid div,
        .stat-cell {
            background: #f7efe3;
            border: 1px solid #dfd1bf;
            border-radius: 6px;
            min-height: 58px;
            padding: 8px;
            text-align: center;
        }
        .quick-grid span,
        .stat-cell span {
            color: #6d6258;
            display: block;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0;
            text-transform: uppercase;
        }
        .quick-grid strong,
        .stat-cell strong {
            display: block;
            font-size: 1.05rem;
            line-height: 1.35;
            overflow-wrap: anywhere;
        }
        button:has(img[alt="Roll d20"]) {
            min-height: 2.7rem;
            padding: 0.25rem 0.6rem;
        }
        button img[alt="Roll d20"] {
            height: 2.15rem !important;
            max-height: 2.15rem !important;
            width: 2.15rem !important;
        }
        .item-foundry-sheet,
        .monster-foundry-sheet {
            background: #e8e3d4;
            border: 2px solid #111;
            border-radius: 0;
            box-shadow: 0 2px 12px rgba(17, 17, 17, 0.18);
            padding: 0;
            overflow: hidden;
        }
        .item-title-bar {
            align-items: center;
            background: #050505;
            color: #f8f4ea;
            display: grid;
            grid-template-columns: 68px minmax(0, 1fr);
            min-height: 68px;
        }
        .item-title-bar h2 {
            color: #f8f4ea;
            font-size: 2rem;
            margin: 0;
            text-align: center;
        }
        .item-title-bar p {
            color: #cfc6b5;
            font-size: 0.82rem;
            font-weight: 700;
            margin-top: 2px;
            text-align: center;
            text-transform: uppercase;
        }
        .item-icon-box {
            align-items: center;
            align-self: stretch;
            background: #211827;
            border-right: 2px solid #111;
            color: #f3e9ff;
            display: flex;
            font-size: 2rem;
            font-weight: 900;
            justify-content: center;
        }
        .treasure-item-banner {
            align-items: center;
            background: #050505;
            border: 2px solid #111;
            color: #f8f4ea;
            cursor: pointer;
            display: grid;
            gap: 12px;
            grid-template-columns: 54px minmax(0, 1fr);
            margin: 12px 0 6px 0;
            min-height: 62px;
            overflow: hidden;
        }
        .treasure-item-details {
            margin: 12px 0 6px 0;
        }
        .treasure-item-details > summary {
            display: block;
            list-style: none;
        }
        .treasure-item-details > summary::-webkit-details-marker {
            display: none;
        }
        .treasure-item-details > summary .treasure-item-banner {
            margin: 0;
        }
        .treasure-item-details > summary:hover .treasure-item-banner {
            filter: brightness(1.08);
        }
        .treasure-item-full-sheet {
            margin: 8px 0 16px 0;
        }
        .treasure-item-icon {
            align-items: center;
            align-self: stretch;
            background: rgba(255, 255, 255, 0.08);
            border-right: 2px solid rgba(255, 255, 255, 0.18);
            display: flex;
            justify-content: center;
        }
        .treasure-symbol {
            display: block;
            height: 34px;
            position: relative;
            width: 34px;
        }
        .treasure-symbol,
        .treasure-symbol::before,
        .treasure-symbol::after,
        .treasure-symbol i,
        .treasure-symbol i::before,
        .treasure-symbol i::after {
            box-sizing: border-box;
        }
        .treasure-symbol::before,
        .treasure-symbol::after,
        .treasure-symbol i,
        .treasure-symbol i::before,
        .treasure-symbol i::after {
            content: "";
            display: block;
            position: absolute;
        }
        .treasure-symbol-sword::before {
            background: #f8f4ea;
            border-radius: 3px;
            height: 31px;
            left: 17px;
            top: 0;
            transform: rotate(45deg);
            transform-origin: center;
            width: 5px;
        }
        .treasure-symbol-sword::after {
            background: #f8f4ea;
            height: 5px;
            left: 9px;
            top: 22px;
            transform: rotate(45deg);
            width: 20px;
        }
        .treasure-symbol-sword i {
            background: #f8f4ea;
            border-radius: 2px;
            height: 10px;
            left: 6px;
            top: 26px;
            transform: rotate(45deg);
            width: 5px;
        }
        .treasure-symbol-wand::before {
            background: #f8f4ea;
            border-radius: 3px;
            height: 31px;
            left: 16px;
            top: 4px;
            transform: rotate(45deg);
            width: 4px;
        }
        .treasure-symbol-wand::after,
        .treasure-symbol-wand i::before,
        .treasure-symbol-wand i::after {
            background: #f8f4ea;
            border-radius: 999px;
            height: 4px;
            width: 4px;
        }
        .treasure-symbol-wand::after {
            left: 5px;
            top: 5px;
        }
        .treasure-symbol-wand i::before {
            left: 25px;
            top: 2px;
        }
        .treasure-symbol-wand i::after {
            left: 27px;
            top: 24px;
        }
        .treasure-symbol-shield::before {
            border: 4px solid #f8f4ea;
            border-radius: 15px 15px 18px 18px;
            clip-path: polygon(50% 0, 92% 12%, 88% 58%, 50% 100%, 12% 58%, 8% 12%);
            height: 31px;
            left: 5px;
            top: 1px;
            width: 24px;
        }
        .treasure-symbol-shield::after {
            background: #f8f4ea;
            height: 20px;
            left: 16px;
            top: 7px;
            width: 3px;
        }
        .treasure-symbol-armor::before {
            border: 4px solid #f8f4ea;
            border-radius: 3px 3px 8px 8px;
            height: 26px;
            left: 7px;
            top: 7px;
            width: 20px;
        }
        .treasure-symbol-armor::after {
            border-bottom: 7px solid #f8f4ea;
            border-left: 7px solid transparent;
            border-right: 7px solid transparent;
            height: 0;
            left: 10px;
            top: 1px;
            width: 14px;
        }
        .treasure-symbol-potion::before {
            border: 4px solid #f8f4ea;
            border-radius: 14px 14px 17px 17px;
            height: 25px;
            left: 7px;
            top: 9px;
            width: 20px;
        }
        .treasure-symbol-potion::after {
            border: 3px solid #f8f4ea;
            border-bottom: 0;
            height: 10px;
            left: 12px;
            top: 1px;
            width: 10px;
        }
        .treasure-symbol-scroll::before,
        .treasure-symbol-scroll::after {
            border: 4px solid #f8f4ea;
            border-radius: 999px;
            height: 14px;
            width: 27px;
        }
        .treasure-symbol-scroll::before {
            left: 3px;
            top: 6px;
        }
        .treasure-symbol-scroll::after {
            left: 3px;
            top: 19px;
        }
        .treasure-symbol-scroll i {
            background: #f8f4ea;
            height: 18px;
            left: 10px;
            top: 12px;
            width: 16px;
        }
        .treasure-symbol-treasure::before {
            border: 4px solid #f8f4ea;
            border-radius: 3px;
            height: 22px;
            left: 4px;
            top: 12px;
            width: 28px;
        }
        .treasure-symbol-treasure::after {
            border: 4px solid #f8f4ea;
            border-bottom: 0;
            border-radius: 14px 14px 0 0;
            height: 14px;
            left: 8px;
            top: 3px;
            width: 20px;
        }
        .treasure-symbol-basic::before {
            border-bottom: 26px solid #f8f4ea;
            border-left: 14px solid transparent;
            border-right: 14px solid transparent;
            height: 0;
            left: 3px;
            top: 5px;
            width: 28px;
        }
        .treasure-symbol-basic::after {
            background: #050505;
            height: 22px;
            left: 16px;
            top: 8px;
            transform: rotate(28deg);
            width: 3px;
        }
        .treasure-symbol-relic::before {
            background: #f8f4ea;
            height: 30px;
            left: 15px;
            top: 2px;
            width: 5px;
        }
        .treasure-symbol-relic::after {
            background: #f8f4ea;
            height: 5px;
            left: 7px;
            top: 11px;
            width: 21px;
        }
        .treasure-symbol-relic i {
            background: #f8f4ea;
            height: 5px;
            left: 6px;
            top: 29px;
            width: 23px;
        }
        .treasure-symbol {
            background-position: center;
            background-repeat: no-repeat;
            background-size: 34px 34px;
        }
        .treasure-symbol::before,
        .treasure-symbol::after,
        .treasure-symbol i,
        .treasure-symbol i::before,
        .treasure-symbol i::after {
            display: none;
        }
        .treasure-symbol-armor {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%23f8f4ea' stroke-linecap='round' stroke-linejoin='round' stroke-width='4'%3E%3Cpath d='M18 10h28l7 12-8 8v26H19V30l-8-8z'/%3E%3Cpath d='M24 13c2 7 6 11 8 11s6-4 8-11'/%3E%3Cpath d='M25 31h14M25 39h14M25 47h14'/%3E%3C/svg%3E");
        }
        .treasure-symbol-basic {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%23f8f4ea' stroke-linecap='round' stroke-linejoin='round' stroke-width='4'%3E%3Cpath d='M15 19h34l4 11-21 24L11 30z'/%3E%3Cpath d='M15 19l17 35 17-35M11 30h42M24 19l-4 11M40 19l4 11'/%3E%3C/svg%3E");
        }
        .treasure-symbol-potion {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%23f8f4ea' stroke-linecap='round' stroke-linejoin='round' stroke-width='4'%3E%3Cpath d='M25 7h14v12l9 12c8 11 1 24-16 24S8 42 16 31l9-12z'/%3E%3Cpath d='M24 8h16M22 36c7 4 17 4 24 0'/%3E%3Cpath d='M26 20h12'/%3E%3C/svg%3E");
        }
        .treasure-symbol-relic {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%23f8f4ea' stroke-linecap='round' stroke-linejoin='round' stroke-width='4'%3E%3Cpath d='M32 8v48M18 22h28'/%3E%3Cpath d='M17 56h30M24 56V36h16v20'/%3E%3Cpath d='M21 15h22'/%3E%3C/svg%3E");
        }
        .treasure-symbol-scroll {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%23f8f4ea' stroke-linecap='round' stroke-linejoin='round' stroke-width='4'%3E%3Cpath d='M18 12h31c5 0 8 3 8 8s-3 8-8 8H18c-5 0-8-3-8-8s3-8 8-8z'/%3E%3Cpath d='M18 28h31c5 0 8 3 8 8s-3 8-8 8H18'/%3E%3Cpath d='M18 12c5 0 8 3 8 8s-3 8-8 8-8-3-8-8 3-8 8-8z'/%3E%3Cpath d='M18 28c5 0 8 3 8 8s-3 8-8 8'/%3E%3C/svg%3E");
        }
        .treasure-symbol-shield {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%23f8f4ea' stroke-linecap='round' stroke-linejoin='round' stroke-width='4'%3E%3Cpath d='M32 7l22 8v17c0 15-8 23-22 29C18 55 10 47 10 32V15z'/%3E%3Cpath d='M32 13v42M17 22h30'/%3E%3C/svg%3E");
        }
        .treasure-symbol-sword {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%23f8f4ea' stroke-linecap='round' stroke-linejoin='round' stroke-width='4'%3E%3Cpath d='M48 6L24 34'/%3E%3Cpath d='M18 40L8 54M14 58l12-12'/%3E%3Cpath d='M18 34l12 12M13 39l12 12'/%3E%3Cpath d='M43 11l6 6'/%3E%3C/svg%3E");
        }
        .treasure-symbol-treasure {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%23f8f4ea' stroke-linecap='round' stroke-linejoin='round' stroke-width='4'%3E%3Cpath d='M13 25h38v28H13z'/%3E%3Cpath d='M18 25c0-9 6-15 14-15s14 6 14 15'/%3E%3Cpath d='M13 35h38M32 35v18'/%3E%3Cpath d='M29 43h6'/%3E%3C/svg%3E");
        }
        .treasure-symbol-wand {
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' fill='none' stroke='%23f8f4ea' stroke-linecap='round' stroke-linejoin='round' stroke-width='4'%3E%3Cpath d='M18 50L50 18'/%3E%3Cpath d='M45 13l8 8'/%3E%3Cpath d='M17 17v8M13 21h8M45 43v8M41 47h8M31 8v6M28 11h6'/%3E%3C/svg%3E");
        }
        .treasure-item-banner-text {
            min-width: 0;
            padding: 8px 12px 8px 0;
        }
        .treasure-item-banner h3 {
            border: 0;
            color: #f8f4ea;
            font-size: 1.15rem;
            line-height: 1.15;
            margin: 0;
            overflow-wrap: anywhere;
            padding: 0;
            text-transform: none;
        }
        .treasure-item-banner p {
            color: #d7cebd;
            font-size: 0.78rem;
            font-weight: 800;
            margin: 4px 0 0 0;
            overflow-wrap: anywhere;
            text-transform: uppercase;
        }
        .treasure-glow-poor {
            border-color: #6f2f20;
            box-shadow: 0 0 14px rgba(111, 47, 32, 0.74), inset 0 0 18px rgba(111, 47, 32, 0.3);
        }
        .treasure-glow-normal {
            border-color: #050505;
            box-shadow: 0 0 14px rgba(5, 5, 5, 0.84), inset 0 0 18px rgba(0, 0, 0, 0.34);
        }
        .treasure-glow-fabulous {
            border-color: #7b3fb6;
            box-shadow: 0 0 15px rgba(123, 63, 182, 0.8), inset 0 0 18px rgba(123, 63, 182, 0.3);
        }
        .treasure-glow-legendary {
            border-color: #9d812e;
            box-shadow: 0 0 16px rgba(157, 129, 46, 0.82), inset 0 0 18px rgba(157, 129, 46, 0.3);
        }
        .monster-icon-box {
            background: #2b1b19;
            color: #ffe8dc;
        }
        .item-sheet-tabs {
            align-items: center;
            background: #eee9dc;
            border-bottom: 2px solid #111;
            display: flex;
            gap: 28px;
            min-height: 48px;
            padding: 0 26px;
        }
        .item-sheet-tabs span {
            color: #1d1915;
            font-size: 1.1rem;
            font-weight: 850;
        }
        .item-sheet-tabs .active {
            border-bottom: 3px solid #111;
            padding-bottom: 2px;
        }
        .item-sheet-body,
        .monster-sheet-body {
            display: grid;
            gap: 8px;
            grid-template-columns: 1fr 1fr;
            padding: 8px;
        }
        .item-panel,
        .monster-panel {
            background:
                linear-gradient(rgba(255, 255, 255, 0.4), rgba(255, 255, 255, 0.12)),
                #e5dfcf;
            border: 2px solid #111;
            min-height: 126px;
            padding: 8px;
        }
        .monster-panel-combat,
        .monster-panel-abilities {
            min-height: 180px;
        }
        .monster-panel-attacks,
        .monster-panel-traits,
        .monster-panel-description,
        .monster-panel-source {
            grid-column: span 2;
        }
        .item-panel-details,
        .item-panel-description,
        .item-panel-properties,
        .item-panel-source {
            grid-column: span 2;
        }
        .item-panel-description {
            min-height: 150px;
        }
        .item-panel h3,
        .monster-panel h3 {
            border: 0;
            color: #0f0d0b;
            font-size: 0.9rem;
            margin: 0 0 8px 0;
            padding: 0;
            text-transform: uppercase;
        }
        .item-panel p,
        .monster-panel p {
            line-height: 1.45;
            margin: 0 0 8px 0;
        }
        .spell-effect-tag {
            background: #efe3f8;
            border: 1px solid #8c5fa8;
            border-radius: 999px;
            color: #3f2457;
            display: inline-block;
            font-size: 0.76rem;
            font-weight: 850;
            line-height: 1.1;
            margin: 2px 4px 2px 0;
            padding: 3px 8px;
            vertical-align: baseline;
            white-space: normal;
        }
        .item-field-row {
            align-items: center;
            display: grid;
            gap: 10px;
            grid-template-columns: minmax(82px, 0.48fr) minmax(0, 1fr);
            margin-bottom: 5px;
        }
        .item-field-row span,
        .item-property-row span {
            font-weight: 800;
        }
        .item-field-row strong {
            background: rgba(255, 255, 255, 0.45);
            border: 1px solid rgba(17, 17, 17, 0.08);
            border-radius: 3px;
            font-size: 0.95rem;
            line-height: 1.25;
            min-height: 26px;
            padding: 4px 8px;
            overflow-wrap: anywhere;
        }
        .monster-text-row {
            background: rgba(255, 255, 255, 0.45);
            border: 1px solid rgba(17, 17, 17, 0.08);
            border-radius: 3px;
            line-height: 1.42;
            margin-bottom: 6px;
            padding: 7px 9px;
            overflow-wrap: anywhere;
        }
        .item-property-row {
            align-items: center;
            display: grid;
            gap: 10px;
            grid-template-columns: minmax(0, 1fr) 20px;
            margin-bottom: 8px;
        }
        .item-property-row i {
            background: rgba(255, 255, 255, 0.8);
            border: 1px solid #777;
            display: block;
            height: 18px;
            width: 18px;
        }
        .muted {
            color: #71685f;
        }
        @media (max-width: 900px) {
            .quick-grid,
            .item-grid,
            .stat-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }
            .item-title-bar {
                grid-template-columns: 56px minmax(0, 1fr);
            }
            .item-title-bar h2 {
                font-size: 1.45rem;
            }
            .treasure-item-banner {
                grid-template-columns: 44px minmax(0, 1fr);
            }
            .treasure-item-banner h3 {
                font-size: 1rem;
            }
            .item-sheet-body,
            .monster-sheet-body {
                grid-template-columns: 1fr;
            }
            .item-panel,
            .monster-panel,
            .item-panel-details,
            .item-panel-description,
            .item-panel-source,
            .monster-panel-attacks,
            .monster-panel-traits,
            .monster-panel-description,
            .monster-panel-source {
                grid-column: span 1;
            }
            .item-field-row {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def sidebar_pdf_indexer() -> None:
    st.sidebar.header("PDF Index")
    default_value = str(DEFAULT_PDF) if DEFAULT_PDF.exists() else ""
    pdf_path = st.sidebar.text_input("PDF path", value=default_value)
    uploaded = st.sidebar.file_uploader("Or add a PDF copy", type=["pdf"])
    if uploaded:
        pdf_dir = Path("pdfs")
        pdf_dir.mkdir(exist_ok=True)
        target = pdf_dir / uploaded.name
        target.write_bytes(uploaded.getbuffer())
        pdf_path = str(target)
        st.sidebar.success(f"Ready to index {target.name}")
    if st.sidebar.button("Index PDF", use_container_width=True):
        try:
            count, status = index_pdf(Path(pdf_path))
            st.sidebar.success(f"{status}: {count} chunks")
        except Exception as exc:
            st.sidebar.error(f"Indexing failed: {exc}")
    with connect() as conn:
        docs = conn.execute("SELECT title, path, indexed_at FROM documents ORDER BY title").fetchall()
    if docs:
        st.sidebar.caption("Indexed documents")
        for doc in docs:
            st.sidebar.write(f"{doc['title']}")


def page_generate() -> None:
    st.subheader("Generate")
    creation_type = st.segmented_control(
        "Creation type",
        ["Monster", "Item", "Treasure"],
        default="Monster",
    )
    kind = "treasure" if creation_type == "Treasure" else "item" if creation_type == "Item" else "monster"
    monster_mode = "Generate"
    item_type = ""
    if kind == "monster":
        monster_mode = st.segmented_control(
            "Monster mode",
            ["Generate", "Manual entry"],
            default="Generate",
        )

    if kind == "monster" and monster_mode == "Manual entry":
        render_manual_monster_entry()
    elif kind == "monster":
        selected_tags = st.multiselect(
            "Tags",
            MONSTER_TAGS,
            default=["undead"],
            help="Tags influence names, attacks, traits, and descriptions.",
        )
        prompt = " ".join(selected_tags) or kind
    elif kind == "item":
        foundry_item_types = load_foundry_item_types()
        default_index = foundry_item_types.index("Basic") if "Basic" in foundry_item_types else 0
        item_cols = st.columns([0.4, 0.35, 0.25])
        item_type = item_cols[0].selectbox(
            "Foundry item type",
            foundry_item_types,
            index=default_index,
            help="These item types come from the Shadowdark Foundry system data you provided.",
        )
        quality_options = POTION_QUALITIES if item_profile_key(item_type) == "potion" else ITEM_QUALITIES
        quality_default = "Stable" if item_profile_key(item_type) == "potion" else "Normal"
        item_quality = item_cols[1].selectbox(
            "Item quality",
            quality_options,
            index=quality_options.index(quality_default),
            help="Quality affects value and weapon behavior.",
        )
        item_cursed = item_cols[2].checkbox(
            "Cursed (Replaces Drawbacks)",
            value=False,
            help="Adds a curse. When off, the item is created without a drawback.",
            disabled=is_basic_treasure_type(item_type),
        )
        selected_weapon_base = {}
        selected_weapon_base_name = ""
        selected_armor_base = {}
        selected_armor_base_name = ""
        selected_scroll_wand_base_name = ""
        selected_treasure_category = ""
        if is_basic_treasure_type(item_type):
            treasure_categories = list(TREASURE_CATEGORIES.keys())
            treasure_category_key = "item_treasure_category"
            if (
                treasure_category_key not in st.session_state
                or st.session_state[treasure_category_key] not in treasure_categories
            ):
                st.session_state[treasure_category_key] = treasure_categories[0]
            treasure_cols = st.columns([0.85, 0.15])
            treasure_cols[1].button(
                D20_BUTTON_LABEL,
                key="roll_treasure_category",
                help="Roll a random treasure category.",
                on_click=roll_session_choice,
                args=(treasure_category_key, treasure_categories),
                use_container_width=True,
            )
            selected_treasure_category = treasure_cols[0].selectbox(
                "Treasure category",
                treasure_categories,
                key=treasure_category_key,
                help="Basic items are treasure: coins, gems, jewelry, relics, art, goods, curiosities, and monster parts.",
            )
        if item_profile_key(item_type) == "weapon":
            weapon_bases = load_foundry_weapon_bases()
            weapon_base_names = [weapon_base_name(base) for base in weapon_bases]
            weapon_base_key = "item_weapon_base_name"
            if weapon_base_key not in st.session_state or st.session_state[weapon_base_key] not in weapon_base_names:
                st.session_state[weapon_base_key] = weapon_base_names[0]
            base_cols = st.columns([0.85, 0.15])
            base_cols[1].button(
                D20_BUTTON_LABEL,
                key="roll_weapon_base",
                help="Roll a random weapon base.",
                on_click=roll_session_choice,
                args=(weapon_base_key, weapon_base_names),
                use_container_width=True,
            )
            selected_weapon_base_name = base_cols[0].selectbox(
                "Weapon base",
                weapon_base_names,
                key=weapon_base_key,
                help="Damage, range, properties, image, and description are built from this weapon.",
            )
            selected_weapon_base = weapon_base_by_display_name(selected_weapon_base_name, weapon_bases)
        if item_profile_key(item_type) == "armor":
            armor_bases = armor_bases_for_quality(item_quality)
            armor_base_names = [armor_base_name(base) for base in armor_bases]
            armor_base_key = "item_armor_base_name"
            if armor_base_names:
                if armor_base_key not in st.session_state or st.session_state[armor_base_key] not in armor_base_names:
                    st.session_state[armor_base_key] = armor_base_names[0]
                armor_cols = st.columns([0.85, 0.15])
                armor_cols[1].button(
                    D20_BUTTON_LABEL,
                    key="roll_armor_base",
                    help="Roll a random armor base.",
                    on_click=roll_session_choice,
                    args=(armor_base_key, armor_base_names),
                    use_container_width=True,
                )
                selected_armor_base_name = armor_cols[0].selectbox(
                    "Armor base",
                    armor_base_names,
                    key=armor_base_key,
                    help="AC, slots, properties, image, and export data are built from this armor.",
                )
                selected_armor_base = armor_base_by_display_name(selected_armor_base_name, armor_bases)
            else:
                st.warning("No armor base JSON files were found.")
        if canonical_item_type(item_type) == SCROLLS_WANDS_TYPE:
            scroll_wand_base_key = "item_scroll_wand_base_name"
            if (
                scroll_wand_base_key not in st.session_state
                or st.session_state[scroll_wand_base_key] not in SCROLLS_WANDS_BASE_TYPES
            ):
                st.session_state[scroll_wand_base_key] = SCROLLS_WANDS_BASE_TYPES[0]
            scroll_wand_cols = st.columns([0.85, 0.15])
            scroll_wand_cols[1].button(
                D20_BUTTON_LABEL,
                key="roll_scroll_wand_base",
                help="Roll scroll or wand.",
                on_click=roll_session_choice,
                args=(scroll_wand_base_key, SCROLLS_WANDS_BASE_TYPES),
                use_container_width=True,
            )
            selected_scroll_wand_base_name = scroll_wand_cols[0].selectbox(
                "Base type",
                SCROLLS_WANDS_BASE_TYPES,
                key=scroll_wand_base_key,
                help="Controls whether this exports as a Foundry Scroll or Wand.",
            )
            if scroll_wand_placeholder(selected_scroll_wand_base_name, item_quality):
                st.markdown(
                    "<p style='color:#b00020;font-weight:800;margin-top:0.25rem;'>"
                    f"{selected_scroll_wand_base_name}s of {item_quality} quality are placeholders for later additions."
                    "</p>",
                    unsafe_allow_html=True,
                )
        prompt = item_type
    else:
        treasure_cols = st.columns([0.18, 0.22, 0.2, 0.2, 0.2])
        treasure_level = treasure_cols[0].number_input("Level", min_value=0, max_value=10, value=3, key="treasure_level")
        treasure_locale = treasure_cols[1].selectbox(
            "Locale",
            list(TREASURE_LOCALE_RULES.keys()),
            index=list(TREASURE_LOCALE_RULES.keys()).index("forest"),
            key="treasure_locale",
        )
        treasure_size = treasure_cols[2].selectbox(
            "Size",
            list(TREASURE_SIZE_RULES.keys()),
            index=list(TREASURE_SIZE_RULES.keys()).index("medium"),
            key="treasure_size",
        )
        treasure_danger = treasure_cols[3].selectbox(
            "Danger",
            list(TREASURE_DANGER_RULES.keys()),
            index=list(TREASURE_DANGER_RULES.keys()).index("normal"),
            key="treasure_danger",
        )
        treasure_type_options = ["Weighted", *TREASURE_CATEGORY_TABLE.keys()]
        treasure_type = treasure_cols[4].selectbox("Type", treasure_type_options, key="treasure_type")
        rarity_cols = st.columns([0.35, 0.65])
        treasure_rarity = rarity_cols[0].selectbox("Rarity", ["Weighted", *ITEM_QUALITIES], key="treasure_rarity")
        prompt = treasure_locale

    if not (kind == "monster" and monster_mode == "Manual entry"):
        query = st.text_input("PDF inspiration query", value=prompt[:80] if prompt else "")
        refs = search_sources(query or prompt, limit=5)
        if refs:
            st.caption("Retrieved page references")
            for ref in refs:
                st.write(f"{ref.document}, page {ref.page}: {ref.summary}")
        else:
            st.info("No PDF references yet. Index a PDF or try a broader query.")

        if kind == "monster":
            cols = st.columns(2)
            level = cols[0].number_input("Level", min_value=0, max_value=20, value=2)
            role = cols[1].selectbox("Role", MONSTER_ROLES, index=MONSTER_ROLES.index("Soldier"))
            name_override = render_name_generator("monster", role, prompt, int(level))
            if st.button("Generate monster", type="primary"):
                set_generated_payload(asdict(generate_monster(prompt, int(level), role, refs, name_override)))
        elif kind == "item":
            name_override = render_name_generator(
                "item",
                item_type,
                prompt,
                quality=item_quality,
                weapon_base=selected_weapon_base,
                treasure_category=selected_treasure_category,
                armor_base=selected_armor_base,
                scroll_wand_base=selected_scroll_wand_base_name,
            )
            if st.button("Generate item", type="primary"):
                set_generated_payload(
                    asdict(
                        generate_item(
                            prompt,
                            item_type,
                            refs,
                            name_override,
                            item_quality,
                            item_cursed,
                            selected_weapon_base_name,
                            selected_treasure_category,
                            selected_armor_base_name,
                            selected_scroll_wand_base_name,
                        )
                    )
                )
        else:
            treasure_input = {
                "level": int(treasure_level),
                "locale": treasure_locale,
                "treasureSize": treasure_size,
                "dangerLevel": treasure_danger,
                "treasureType": "" if treasure_type == "Weighted" else treasure_type,
                "rarity": "" if treasure_rarity == "Weighted" else treasure_rarity,
            }
            if st.button("Generate treasure", type="primary"):
                set_generated_payload(generate_treasure_bundle(treasure_input, refs))

    if "generated" in st.session_state:
        editor_key = f"generated_json_{st.session_state.get('generation_serial', 0)}"
        payload = render_editable_creation_sheet(st.session_state.generated, editor_key)
        cols = st.columns(4)
        if cols[0].button("Save", type="primary", key="generated_save"):
            saved_id = save_creation(payload.get("kind", kind), payload)
            st.success(f"Saved #{saved_id}")
        if payload.get("kind") == "monster":
            if cols[1].button("Save Foundry Actor", key="generated_save_foundry_actor"):
                path = save_foundry_actor_file(payload)
                st.success(f"Saved to {path.resolve()}")
        elif payload.get("kind") == "item":
            if cols[1].button("Save Foundry Item", key="generated_save_foundry_item"):
                path = save_foundry_item_file(payload)
                st.success(f"Saved to {path.resolve()}")
        elif payload.get("kind") == "treasure":
            if cols[1].button("Save Foundry Items", key="generated_save_foundry_treasure"):
                paths = save_foundry_treasure_files(payload)
                st.success(f"Saved {len(paths)} item files to {EXPORT_DIR.resolve()}")
            if cols[2].button("Save One JSON", key="generated_save_foundry_treasure_bundle"):
                path = save_foundry_treasure_bundle_file(payload)
                st.success(f"Saved to {path.resolve()}")
        if cols[3].button("Clear", key="generated_clear"):
            del st.session_state.generated
            st.rerun()


def page_library() -> None:
    st.subheader("Library")
    filter_kind = st.selectbox("Filter", ["all", "monster", "item", "treasure"])
    rows = load_creations(None if filter_kind == "all" else filter_kind)
    if not rows:
        st.info("No saved creations yet.")
        return
    row_by_id = {int(row["id"]): row for row in rows}
    selected = st.selectbox(
        "Saved creations",
        list(row_by_id.keys()),
        format_func=lambda row_id: (
            f"#{row_by_id[row_id]['id']} {row_by_id[row_id]['name']} ({row_by_id[row_id]['kind']})"
        ),
    )
    selected_row = row_by_id[int(selected)]
    payload = json.loads(selected_row["payload"])
    edited = render_editable_creation_sheet(payload, f"saved_json_{selected_row['id']}")
    cols = st.columns(4)
    selected_id = int(selected_row["id"])
    if cols[0].button("Update saved", type="primary", key=f"library_update_{selected_id}"):
        save_creation(edited.get("kind", selected_row["kind"]), edited, selected_row["id"])
        st.success("Updated")
    if edited.get("kind") == "monster":
        if cols[1].button("Save Foundry Actor", key=f"library_save_foundry_actor_{selected_id}"):
            path = save_foundry_actor_file(edited)
            st.success(f"Saved to {path.resolve()}")
        with cols[3].popover("Delete"):
            st.warning(f"Delete {selected_row['name']} from the library?")
            confirmed = st.checkbox(
                "I understand this cannot be undone",
                key=f"library_confirm_delete_{selected_id}",
            )
            if st.button(
                "Delete saved monster",
                disabled=not confirmed,
                key=f"library_delete_{selected_id}",
                type="primary",
            ):
                delete_creation(selected_id)
                st.success("Deleted")
                time.sleep(0.5)
                st.rerun()
    elif edited.get("kind") == "treasure":
        if cols[1].button("Save Foundry Items", key=f"library_save_foundry_treasure_{selected_id}"):
            paths = save_foundry_treasure_files(edited)
            st.success(f"Saved {len(paths)} item files to {EXPORT_DIR.resolve()}")
        if cols[2].button("Save One JSON", key=f"library_save_foundry_treasure_bundle_{selected_id}"):
            path = save_foundry_treasure_bundle_file(edited)
            st.success(f"Saved to {path.resolve()}")
    elif edited.get("kind") == "item":
        if cols[1].button("Save Foundry Item", key=f"library_save_foundry_item_{selected_id}"):
            path = save_foundry_item_file(edited)
            st.success(f"Saved to {path.resolve()}")


def page_house_rules() -> None:
    st.subheader("House Rules")
    with st.form("house_rule_form"):
        title = st.text_input("Title")
        body = st.text_area("Rule text or design note", height=120)
        submitted = st.form_submit_button("Save house rule")
    if submitted and title and body:
        with connect() as conn:
            conn.execute(
                "INSERT INTO house_rules(title, body, created_at) VALUES (?, ?, ?)",
                (title, body, time.time()),
            )
        st.success("Saved")
    with connect() as conn:
        rows = conn.execute("SELECT title, body FROM house_rules ORDER BY id DESC").fetchall()
    for row in rows:
        with st.expander(row["title"]):
            st.write(row["body"])


def page_tables() -> None:
    st.subheader("Random Tables")
    with st.form("table_form"):
        name = st.text_input("Table name")
        entries = st.text_area("Entries, one per line", height=180)
        submitted = st.form_submit_button("Save table")
    if submitted and name and entries:
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO random_tables(name, entries, created_at) VALUES (?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET entries = excluded.entries
                """,
                (name, entries, time.time()),
            )
        st.success("Saved")
    with connect() as conn:
        rows = conn.execute("SELECT name, entries FROM random_tables ORDER BY name").fetchall()
    for row in rows:
        with st.expander(row["name"]):
            st.write(row["entries"])


def page_search() -> None:
    st.subheader("PDF Search")
    query = st.text_input("Search local index")
    if query:
        refs = search_sources(query, limit=10)
        if refs:
            for ref in refs:
                st.write(f"{ref.document}, page {ref.page}: {ref.summary}")
        else:
            st.info("No matches.")
    st.caption(
        "Search results intentionally show page references and short summaries instead of full copied PDF text."
    )


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, layout="wide")
    init_db()
    apply_sheet_styles()
    st.title(APP_TITLE)
    st.caption("Private local monster and item workshop for your own table.")
    sidebar_pdf_indexer()
    page = st.tabs(["Generate", "Library", "House Rules", "Random Tables", "PDF Search"])
    with page[0]:
        page_generate()
    with page[1]:
        page_library()
    with page[2]:
        page_house_rules()
    with page[3]:
        page_tables()
    with page[4]:
        page_search()


if __name__ == "__main__":
    main()
