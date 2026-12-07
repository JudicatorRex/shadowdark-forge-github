export default {
  "size": {
    "small": {
      "count": [
        1,
        2
      ],
      "quality_shift": -1,
      "magic_bonus": -10
    },
    "medium": {
      "count": [
        2,
        4
      ],
      "quality_shift": 0,
      "magic_bonus": 0
    },
    "large": {
      "count": [
        4,
        7
      ],
      "quality_shift": 0,
      "magic_bonus": 6
    },
    "hoard": {
      "count": [
        8,
        12
      ],
      "quality_shift": 0,
      "magic_bonus": 10
    }
  },
  "danger": {
    "safe": {
      "quality_shift": -1,
      "magic_bonus": -8,
      "curse_chance": 0.02
    },
    "normal": {
      "quality_shift": 0,
      "magic_bonus": 0,
      "curse_chance": 0.06
    },
    "dangerous": {
      "quality_shift": 0,
      "magic_bonus": 6,
      "curse_chance": 0.12
    },
    "deadly": {
      "quality_shift": 0,
      "magic_bonus": 10,
      "curse_chance": 0.2
    }
  },
  "category": {
    "basic": {
      "item_type": "Basic",
      "base_weight": 100,
      "level_sensitivity": 0
    },
    "weapon": {
      "item_type": "Weapon",
      "base_weight": 28,
      "level_sensitivity": 0.25
    },
    "potion": {
      "item_type": "Potion",
      "base_weight": 22,
      "level_sensitivity": 0.35
    },
    "scroll": {
      "item_type": "Scrolls & Wands",
      "base_weight": 10,
      "level_sensitivity": 0.65,
      "scroll_wand_base": "Scroll"
    },
    "wand": {
      "item_type": "Scrolls & Wands",
      "base_weight": 4,
      "level_sensitivity": 0.8,
      "scroll_wand_base": "Wand"
    },
    "armor": {
      "item_type": "Armor",
      "base_weight": 3,
      "level_sensitivity": 0.5
    }
  },
  "bands": [
    {
      "max_level": 1,
      "magic_bonus": -20,
      "quality": {
        "Poor": 48,
        "Normal": 50,
        "Fabulous": 2,
        "Legendary": 0
      }
    },
    {
      "max_level": 3,
      "magic_bonus": 0,
      "quality": {
        "Poor": 32,
        "Normal": 65,
        "Fabulous": 3,
        "Legendary": 0
      }
    },
    {
      "max_level": 6,
      "magic_bonus": 22,
      "quality": {
        "Poor": 22,
        "Normal": 68,
        "Fabulous": 10,
        "Legendary": 0
      }
    },
    {
      "max_level": 9,
      "magic_bonus": 45,
      "quality": {
        "Poor": 14,
        "Normal": 68,
        "Fabulous": 17,
        "Legendary": 1
      }
    },
    {
      "max_level": 10,
      "magic_bonus": 55,
      "quality": {
        "Poor": 10,
        "Normal": 69,
        "Fabulous": 20,
        "Legendary": 1
      }
    },
    {
      "max_level": 99,
      "magic_bonus": 55,
      "quality": {
        "Poor": 10,
        "Normal": 69,
        "Fabulous": 20,
        "Legendary": 1
      }
    }
  ],
  "locales": {
    "forest": {
      "category_multipliers": {
        "basic": 1.25,
        "potion": 1.35,
        "scroll": 1.05,
        "wand": 0.9,
        "armor": 0.8
      },
      "treasure_categories": {
        "Monster Components": 1.65,
        "Curiosities": 1.45,
        "Luxury Goods": 1.2,
        "Religious Relics": 1.1,
        "Coins": 0.75,
        "Art Objects": 0.75
      }
    },
    "dungeon": {
      "category_multipliers": {
        "basic": 1.05,
        "scroll": 1.15,
        "wand": 1.1,
        "armor": 1.1,
        "weapon": 1.1
      },
      "treasure_categories": {
        "Religious Relics": 1.45,
        "Art Objects": 1.25,
        "Coins": 1.15,
        "Jewelry": 1.15
      }
    },
    "swamp": {
      "category_multipliers": {
        "basic": 1.15,
        "potion": 1.35,
        "armor": 0.8,
        "weapon": 0.9
      },
      "treasure_categories": {
        "Monster Components": 1.6,
        "Curiosities": 1.4,
        "Gemstones": 0.85,
        "Art Objects": 0.75
      }
    },
    "mountain": {
      "category_multipliers": {
        "basic": 1.05,
        "armor": 1.25,
        "weapon": 1.2,
        "potion": 0.85
      },
      "treasure_categories": {
        "Gemstones": 1.6,
        "Coins": 1.25,
        "Jewelry": 1.2,
        "Monster Components": 1.15
      }
    },
    "urban": {
      "category_multipliers": {
        "basic": 1.35,
        "curio": 1.3,
        "potion": 0.95,
        "armor": 0.9,
        "weapon": 0.9
      },
      "treasure_categories": {
        "Jewelry": 1.6,
        "Coins": 1.5,
        "Luxury Goods": 1.45,
        "Art Objects": 1.3,
        "Monster Components": 0.55
      }
    },
    "desert": {
      "category_multipliers": {
        "basic": 1.2,
        "weapon": 1.05,
        "potion": 1.1,
        "scroll": 0.95,
        "wand": 0.8,
        "armor": 0.75
      },
      "treasure_categories": {
        "Gemstones": 1.35,
        "Jewelry": 1.3,
        "Religious Relics": 1.2,
        "Coins": 1.15,
        "Monster Components": 0.8,
        "Luxury Goods": 0.75
      }
    },
    "coast": {
      "category_multipliers": {
        "basic": 1.25,
        "weapon": 1.05,
        "potion": 1.1,
        "scroll": 0.95,
        "wand": 0.85,
        "armor": 0.75
      },
      "treasure_categories": {
        "Coins": 1.35,
        "Gemstones": 1.25,
        "Jewelry": 1.2,
        "Luxury Goods": 1.15,
        "Art Objects": 0.85,
        "Religious Relics": 0.85
      }
    },
    "arctic": {
      "category_multipliers": {
        "basic": 1.1,
        "weapon": 1.15,
        "potion": 1,
        "scroll": 0.9,
        "wand": 0.8,
        "armor": 1
      },
      "treasure_categories": {
        "Gemstones": 1.35,
        "Monster Components": 1.25,
        "Coins": 0.9,
        "Luxury Goods": 0.75,
        "Art Objects": 0.7
      }
    },
    "cavern": {
      "category_multipliers": {
        "basic": 1.15,
        "weapon": 1.15,
        "potion": 0.9,
        "scroll": 0.9,
        "wand": 0.85,
        "armor": 1.05
      },
      "treasure_categories": {
        "Gemstones": 1.75,
        "Coins": 1.2,
        "Monster Components": 1.2,
        "Curiosities": 1.15,
        "Luxury Goods": 0.65
      }
    },
    "crypt": {
      "category_multipliers": {
        "basic": 1.2,
        "weapon": 1.1,
        "potion": 0.85,
        "scroll": 1.2,
        "wand": 0.95,
        "armor": 1.05
      },
      "treasure_categories": {
        "Religious Relics": 1.75,
        "Jewelry": 1.3,
        "Coins": 1.25,
        "Art Objects": 1.15,
        "Monster Components": 0.85,
        "Luxury Goods": 0.75
      }
    },
    "temple": {
      "category_multipliers": {
        "basic": 1.25,
        "weapon": 0.85,
        "potion": 1.05,
        "scroll": 1.25,
        "wand": 0.9,
        "armor": 0.85
      },
      "treasure_categories": {
        "Religious Relics": 2,
        "Art Objects": 1.35,
        "Coins": 1.2,
        "Jewelry": 1.15,
        "Monster Components": 0.55
      }
    },
    "battlefield": {
      "category_multipliers": {
        "basic": 1,
        "weapon": 1.7,
        "potion": 0.85,
        "scroll": 0.75,
        "wand": 0.55,
        "armor": 1.35
      },
      "treasure_categories": {
        "Coins": 1.25,
        "Jewelry": 1.05,
        "Religious Relics": 1,
        "Monster Components": 0.8,
        "Luxury Goods": 0.65,
        "Art Objects": 0.65
      }
    },
    "feywild": {
      "category_multipliers": {
        "basic": 1.2,
        "weapon": 0.85,
        "potion": 1.35,
        "scroll": 1.15,
        "wand": 1.15,
        "armor": 0.7
      },
      "treasure_categories": {
        "Curiosities": 1.6,
        "Luxury Goods": 1.35,
        "Jewelry": 1.25,
        "Monster Components": 1.15,
        "Coins": 0.7,
        "Art Objects": 0.85
      }
    }
  }
};
