export const SPELLCASTER_CLASS_IDS = {
  "Priest": "Compendium.shadowdark.classes.Item.oZWzXx1WRLg286zD",
  "Seer": "Compendium.shadowdark.classes.Item.xdjod5gPhNPIkLth",
  "Witch": "Compendium.shadowdark.classes.Item.KGnBAFiTiLHZJUND",
  "Wizard": "Compendium.shadowdark.classes.Item.035nuVkU9q2wtMPs"
};

export const SCROLL_QUALITY_TIERS = {
  "Poor": [
    1,
    3
  ],
  "Normal": [
    1,
    2
  ],
  "Fabulous": [
    2,
    3
  ],
  "Legendary": [
    4,
    5
  ]
};

export const WAND_QUALITY_TIERS = {
  "Poor": [
    1,
    3
  ],
  "Fabulous": [
    1,
    2
  ],
  "Legendary": [
    3,
    4
  ]
};

export const POOR_SPELL_CURSES = {
  "1": [
    [
      "Arcane Backlash",
      "Raw magic burns through the caster, dealing 1d4 damage."
    ],
    [
      "Static Charge",
      "The caster crackles with stray power. The next creature to touch them before their next rest takes 1 damage."
    ],
    [
      "Flash of Light",
      "A harsh flash erupts from the item, revealing hidden creatures within near range."
    ],
    [
      "Elemental Residue",
      "For 1 hour, the caster visibly glows, smokes, frosts over, sparks, or sheds harmless ash."
    ],
    [
      "Crooked Syllable",
      "For 1d4 rounds, the caster's voice echoes at the wrong time. They cannot speak quietly or remain unnoticed while speaking."
    ],
    [
      "Sour Magic",
      "All mundane food and drink carried by the caster spoils immediately."
    ]
  ],
  "2": [
    [
      "Spell Echo",
      "At the start of the caster's next turn, the spell casts itself again at a random valid target."
    ],
    [
      "Wild Targeting",
      "The spell ignores the chosen target and affects a random valid creature within near range."
    ],
    [
      "Mana Leak",
      "Until the caster completes a rest, they cannot activate magic items."
    ],
    [
      "Arcane Noise",
      "A thunderous crack rings out to far distance, likely alerting nearby creatures."
    ],
    [
      "Dimensional Slip",
      "The caster teleports 1d6 squares in a random direction. If the space is unsafe, they land in the nearest open space."
    ],
    [
      "Hungry Rune",
      "The caster must immediately destroy or abandon one carried item. If they cannot or refuse, they take 1d6 damage."
    ]
  ],
  "3": [
    [
      "Reverse Effect",
      "The magic twists its intent. A beneficial spell targets an enemy if possible; a harmful spell targets an ally if possible."
    ],
    [
      "Spell Drain",
      "The item spends 1 additional charge. If it is a scroll or has no charges left, it is consumed."
    ],
    [
      "Temporal Stutter",
      "The caster slips out of rhythm with time and loses their next action."
    ],
    [
      "Arcane Sickness",
      "For 1 hour, the caster has disadvantage on spellcasting checks."
    ],
    [
      "Summoning Error",
      "A small extraplanar nuisance appears and follows the caster until their next rest, making stealth impossible while it remains nearby."
    ],
    [
      "Magic Inversion",
      "The item warps. The GM replaces its spell with another spell of the same tier."
    ],
    [
      "Drain Vitality",
      "The caster loses 1 point of Strength until their next rest."
    ],
    [
      "Ruptured Conduit",
      "The item explodes and is destroyed. All creatures within close range take 1d6 damage."
    ],
    [
      "Arcane Corruption",
      "Until their next rest, the caster gains a visible magical mutation such as glowing eyes, floating hair, smoking footprints, a spectral voice, or a flickering shadow."
    ],
    [
      "Soul Soot",
      "Until their next rest, the caster's shadow moves a heartbeat late. They have disadvantage on checks to hide, disguise themself, or pass unnoticed in bright light."
    ]
  ]
};

export const TREASURE_QUALITY_RULES = {
  "Poor": {
    "descriptors": [
      "Bent",
      "Muddy",
      "Cracked",
      "Dusty",
      "Chipped",
      "Scuffed",
      "Simple"
    ],
    "value": [
      1,
      40
    ]
  },
  "Normal": {
    "descriptors": [
      "Fine",
      "Polished",
      "Ceremonial",
      "Ancient",
      "Rare",
      "Dwarven",
      "Elven"
    ],
    "value": [
      40,
      80
    ]
  },
  "Fabulous": {
    "descriptors": [
      "Radiant",
      "Gilded",
      "Glittering",
      "Life-Sized",
      "Giant",
      "Intricate"
    ],
    "value": [
      80,
      200
    ]
  },
  "Legendary": {
    "descriptors": [
      "Flawless",
      "Dazzling",
      "Unique",
      "Lost",
      "Ancient",
      "Royal",
      "Sacred"
    ],
    "value": [
      250,
      700
    ]
  }
};

export const TREASURE_CATEGORIES = {
  "Coins": {
    "objects": [
      "pouch of copper coins",
      "moldy wooden coin box",
      "oak lockbox of silver",
      "small chest of gold"
    ],
    "materials": [
      "copper",
      "silver",
      "gold"
    ],
    "details": [
      "dark finger oils",
      "old mint marks",
      "frayed drawstrings",
      "a cracked brass latch"
    ],
    "origins": [
      "borderland trade",
      "a forgotten tax caravan",
      "a buried strongbox",
      "a ruined counting house"
    ],
    "value": [
      1,
      250
    ]
  },
  "Gemstones": {
    "objects": [
      "emerald chip",
      "sapphire fragment",
      "ruby",
      "diamond",
      "black pearl",
      "opal"
    ],
    "materials": [
      "emerald",
      "sapphire",
      "ruby",
      "diamond",
      "pearl",
      "opal"
    ],
    "details": [
      "a smoky inner flaw",
      "a cold gleam",
      "knife-cut facets",
      "a luminous sheen"
    ],
    "origins": [
      "deep dwarven mines",
      "ancient riverbeds",
      "a noble jeweler's hand",
      "a monster-haunted cavern"
    ],
    "value": [
      10,
      720
    ]
  },
  "Jewelry": {
    "objects": [
      "scarab pin",
      "necklace",
      "circlet",
      "ring",
      "pendant",
      "torc",
      "locket"
    ],
    "materials": [
      "gold",
      "silver",
      "mithral",
      "ivory",
      "jade"
    ],
    "details": [
      "pearl studs",
      "ruby chips",
      "emerald inlays",
      "sapphire settings"
    ],
    "origins": [
      "lost human courts",
      "elven workshops",
      "dwarven vault-smiths",
      "a funerary treasure hoard"
    ],
    "value": [
      10,
      360
    ]
  },
  "Art Objects": {
    "objects": [
      "golden bowl",
      "ancient vase",
      "oil painting",
      "tapestry",
      "stained glass panel",
      "sculpture",
      "statue"
    ],
    "materials": [
      "gold leaf",
      "painted clay",
      "dyed wool",
      "colored glass",
      "marble",
      "bronze"
    ],
    "details": [
      "saints in procession",
      "coiling dragons",
      "crowned kings",
      "angels and demons",
      "mythic beasts"
    ],
    "origins": [
      "a temple atelier",
      "a fallen palace",
      "an old royal commission",
      "a city swallowed by war"
    ],
    "value": [
      15,
      360
    ]
  },
  "Religious Relics": {
    "objects": [
      "holy symbol",
      "censer",
      "idol figure",
      "bundle of sacred candles",
      "shrine bell",
      "votive plaque"
    ],
    "materials": [
      "silver",
      "bronze",
      "ivory",
      "jade",
      "gold"
    ],
    "details": [
      "Madeera's sunburst",
      "Ramlaat's stern sigil",
      "Gede's funerary marks",
      "Memnon's flame",
      "Shune's smiling mask"
    ],
    "origins": [
      "pilgrim shrines",
      "a sealed reliquary",
      "a roadside chapel",
      "a cult strongroom"
    ],
    "value": [
      50,
      840
    ]
  },
  "Luxury Goods": {
    "objects": [
      "silk robes",
      "silk slippers",
      "spidersilk cloak",
      "ivory dice",
      "bestiary",
      "masterwork lyre",
      "game pieces"
    ],
    "materials": [
      "silk",
      "spidersilk",
      "ivory",
      "vellum",
      "polished wood",
      "silver"
    ],
    "details": [
      "careful stitching",
      "tiny carved faces",
      "dyed threadwork",
      "gilded page edges"
    ],
    "origins": [
      "merchant princes",
      "elven clothiers",
      "courtly workshops",
      "a vanished noble house"
    ],
    "value": [
      20,
      250
    ]
  },
  "Curiosities": {
    "objects": [
      "meteorite fragment",
      "amber-preserved creature",
      "clockwork toy",
      "strange egg",
      "taxidermied beast",
      "exotic monster part"
    ],
    "materials": [
      "iron stone",
      "amber",
      "brass",
      "shell",
      "preserved hide",
      "bone"
    ],
    "details": [
      "unnatural weight",
      "frozen motion",
      "minute gears",
      "odd speckling",
      "careful taxidermy"
    ],
    "origins": [
      "monster-haunted wilderness",
      "a traveling collector",
      "a ruined observatory",
      "a forbidden cabinet"
    ],
    "value": [
      25,
      360
    ]
  },
  "Monster Components": {
    "objects": [
      "dragon scale",
      "unicorn horn",
      "griffon egg",
      "cockatrice egg",
      "basilisk egg",
      "minotaur hoof",
      "wyvern specimen"
    ],
    "materials": [
      "scale",
      "horn",
      "shell",
      "hoof",
      "preserved flesh",
      "bone"
    ],
    "details": [
      "old alchemical scoring",
      "a musky smell",
      "careful wrapping",
      "a faint natural iridescence"
    ],
    "origins": [
      "dangerous hunts",
      "a ranger's cache",
      "an alchemist's commission",
      "a lair picked clean"
    ],
    "value": [
      25,
      120
    ]
  }
};
