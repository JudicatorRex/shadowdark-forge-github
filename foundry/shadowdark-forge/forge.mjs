import {
  TREASURE_CATEGORIES, TREASURE_QUALITY_RULES, SPELLCASTER_CLASS_IDS,
  SCROLL_QUALITY_TIERS, WAND_QUALITY_TIERS, POOR_SPELL_CURSES
} from "./rules.mjs";
import gear from "./gear-rules.mjs";

const ID = "shadowdark-forge";
const bands = { Poor: [1, 40], Normal: [40, 80], Fabulous: [80, 200], Legendary: [250, 700] };
const types = ["Weapon", "Armor", "Basic", "Scroll", "Wand", "Potion"];
const roll = (min, max) => min + Math.floor(Math.random() * (max - min + 1));
const pick = values => values.length ? values[roll(0, values.length - 1)] : null;
const kind = entry => entry.type.toLowerCase();
const typed = (entries, type) => entries.filter(entry => kind(entry) === type.toLowerCase());
const escape = value => foundry.utils.escapeHTML(String(value));
const nativeType = type => ["Basic", "Scroll", "Wand", "Potion"].includes(type);
const potionQualities = ["Stable", "Unstable"];

function paragraphs(...parts) {
  return parts.filter(Boolean).map(part => `<p>${escape(part)}</p>`).join("");
}

function potion(quality) {
  if (!potionQualities.includes(quality)) throw new Error("Choose Stable or Unstable.");
  const unstable = quality === "Unstable";
  const item = nativeItem("Potion", roll(...bands[unstable ? "Poor" : "Normal"]));
  const [unidentifiedName, appearance] = pick(gear.POTION_UNIDENTIFIED_TRAITS);
  const benefit = !unstable || roll(1, 4) > 1 ? pick(gear.POTION_BENEFITS) : null;
  const curse = unstable ? pick(gear.POTION_CURSES) : "";
  item.name = benefit?.name ?? "Unstable Potion";
  Object.assign(item.system, {
    description: paragraphs(benefit?.text, curse && `Curse: ${curse}`),
    class: [], tier: 1, range: "", duration: { type: "", value: 1 },
    magicItem: true, isAmmunition: false, spellName: "",
    slots: { free_carry: 0, per_slot: 1, slots_used: 0.5 }
  });
  const healing = /^(\d*)d(\d+)$/.exec(benefit?.healing ?? "");
  item.flags["shadowdark-extras"] = {
    unidentified: true, unidentifiedName, unidentifiedDescription: paragraphs(appearance),
    spellDamage: healing ? {
      enabled: true, damageType: "Healing", formulaType: "basic",
      numDice: Number(healing[1] || 1), dieType: `d${healing[2]}`, bonus: 0
    } : { enabled: false }
  };
  return item;
}

function armor(item, quality, cursed) {
  const { name, system } = item;
  const shield = /shield/i.test(name);
  const mithral = /mithral/i.test(name);
  const drawbackRefs = Object.values(gear.ARMOR_BASE_PROPERTY_RULES).flatMap(rule => rule.refs);
  const key = name.toLowerCase().replace(/\s+/g, " ").trim();
  const required = gear.ARMOR_BASE_PROPERTY_RULES[key === "chain mail" ? "chainmail" : key];
  system.properties = [...new Set([
    ...(system.properties ?? []).filter(ref => !drawbackRefs.includes(ref)),
    ...(mithral ? [] : required?.refs ?? [])
  ])];
  const field = shield ? "modifier" : "base";
  const fine = ["Fabulous", "Legendary"].includes(quality);
  const adjustment = quality === "Poor" ? -1 : fine && (shield || !mithral) ? 1 : 0;
  if (adjustment && Number.isFinite(system.ac?.[field])) system.ac[field] += adjustment;
  const feature = fine ? pick(gear.ARMOR_FEATURES) : "";
  const benefit = quality === "Legendary" ? pick(gear.ARMOR_BENEFITS) : "";
  const curse = cursed ? pick(gear.ARMOR_CURSES) : "";
  item.name = quality === "Poor" ? `Battered ${name}` : quality === "Fabulous" ? `Masterwork ${name}`
    : quality === "Legendary" ? `Storied ${name}` : name;
  system.description = paragraphs(
    feature ? `The ${name.toLowerCase()} bears ${feature}.`
      : quality === "Poor" ? `The ${name.toLowerCase()} shows dents and old repairs.` : `A serviceable ${name.toLowerCase()} with plain fittings.`,
    benefit, curse && `Curse: ${curse}`
  );
  system.magicItem = Boolean(benefit || curse);
}

function weapon(item, quality, cursed, sundering) {
  const { name, system } = item;
  const tier = gear.naming[quality];
  const base = name.toLowerCase();
  let detail = `A plain ${base} with a grip worn smooth from use.`;
  let benefit = "";
  let bonus = 0;
  if (quality === "Poor") {
    item.name = `${pick(tier.adjectives)} ${name}`;
    detail = `The ${base} shows signs of rough use. The grip shifts a little when held.`;
    const dice = ["d4", "d6", "d8", "d10", "d12"];
    for (const hand of ["oneHanded", "twoHanded"]) {
      const current = system.damage?.[hand];
      const index = dice.indexOf(String(current).replace(/^1/, ""));
      if (index > 0) system.damage[hand] = current.replace(dice[index], dice[index - 1]);
    }
  } else if (quality === "Fabulous" || quality === "Legendary") {
    if (quality === "Fabulous") {
      const material = pick(tier.materials);
      item.name = `${material} ${name}`;
      detail = `The ${base} is finished in ${material.toLowerCase()}, with a fine maker's mark near the grip.`;
    } else {
      item.name = `${pick(tier.proper_names)}, the ${name}`;
      detail = `An old ${base} whose maker's mark has been rubbed away by generations of hands.`;
    }
    bonus = quality === "Legendary" || roll(1, 4) > 1 ? 1 : 0;
    if (quality === "Legendary" || !bonus) benefit = pick(gear.magic.weapon_benefit);
  }
  system.properties = (system.properties ?? []).filter(value => !sundering.has(String(value).toLowerCase()));
  if (bonus) {
    system.bonuses ??= {};
    system.bonuses.damageBonus = bonus;
    if (system.damage) system.damage.bonus = bonus;
  }
  const curse = cursed ? pick(gear.magic.weapon_curse) : "";
  system.description = paragraphs(detail, benefit, curse && `Curse: ${curse}`);
  system.magicItem = Boolean(benefit || bonus || curse);
}

function nativeItem(type, gp) {
  const registered = game.documentTypes.Item.find(value => value.toLowerCase() === type.toLowerCase());
  if (!registered) throw new Error(`This Shadowdark system version does not register the ${type} item type.`);
  return {
    type: registered,
    system: { cost: { gp, sp: 0, cp: 0 }, quantity: 1, isPhysical: true, canBeEquipped: false },
    flags: {}
  };
}

function treasure(quality, category, gp) {
  const item = nativeItem("Basic", gp);
  category = Object.hasOwn(TREASURE_CATEGORIES, category) ? category : pick(Object.keys(TREASURE_CATEGORIES));
  const rules = TREASURE_CATEGORIES[category];
  const object = pick(rules.objects);
  const title = object.replace(/\b[a-z]/g, letter => letter.toUpperCase());
  const condition = {
    Poor: "It bears the scuffs and scratches of hard use.",
    Normal: "It has been kept in good condition.",
    Fabulous: "The workmanship holds up even on close inspection.",
    Legendary: "It looks like the sort of piece once kept under lock and key."
  };
  item.name = quality === "Normal" ? title : `${pick(TREASURE_QUALITY_RULES[quality].descriptors)} ${title}`;
  Object.assign(item.system, {
    description: `<p>${escape(title)}. ${condition[quality]}</p>`,
    treasure: true, category: "basic", treasureCategory: category, currency: "gp", value: gp, rarity: quality
  });
  return item;
}

async function catalog() {
  const packs = game.packs.filter(pack => pack.documentName === "Item" && pack.metadata.packageName === "shadowdark");
  const indexes = await Promise.all(packs.map(async pack => {
    const index = await pack.getIndex({ fields: ["system.tier", "system.class", "system.treasure"] });
    return Array.from(index.values(), entry => ({ ...entry, pack }));
  }));
  return indexes.flat();
}

function bases(entries, type, quality) {
  const results = typed(entries, type);
  if (type === "Armor" && ["Poor", "Normal"].includes(quality)) {
    return results.filter(entry => !/mithral/i.test(entry.name));
  }
  return results;
}

export async function generate(entries, type, quality, base, cursed = false) {
  if (type === "Potion") return potion(quality);
  const gp = roll(...TREASURE_QUALITY_RULES[quality].value);
  if (type === "Basic") return treasure(quality, base, gp);
  if (type === "Scroll" || type === "Wand") return spellItem(entries, type, quality, gp);
  const options = bases(entries, type, quality);
  const template = options.find(entry => entry === base) ?? pick(options);
  if (!template) throw new Error(`No ${type.toLowerCase()} templates in the Shadowdark compendiums.`);
  const document = await template.pack.getDocument(template._id);
  const { name, img, system, flags } = document.toObject();
  const item = { name, type: document.type, img, system, flags };
  system.cost = { gp: type === "Weapon" ? roll(...gear.ITEM_QUALITY_PRICE_RANGES[quality]) : gp, sp: 0, cp: 0 };
  if (type === "Armor") armor(item, quality, cursed);
  if (type === "Weapon") {
    const sundering = new Set(["sundering"]);
    for (const entry of typed(entries, "Property").filter(entry => /^sundering$/i.test(entry.name))) {
      sundering.add(entry._id.toLowerCase());
      sundering.add(`Compendium.${entry.pack.collection}.Item.${entry._id}`.toLowerCase());
    }
    weapon(item, quality, cursed, sundering);
  }
  return item;
}

async function spellItem(entries, type, quality, gp) {
    const item = nativeItem(type, gp);
    const { system } = item;
    const tiers = type === "Scroll" ? SCROLL_QUALITY_TIERS : WAND_QUALITY_TIERS;
    if (!tiers[quality]) throw new Error("Normal wands are reserved for later additions.");
    const [min, max] = tiers[quality];
    const source = pick(typed(entries, "Spell").filter(entry =>
      entry.system?.tier >= min && entry.system.tier <= max && eligibleClasses(entry.system.class).length
    ));
    if (!source) throw new Error("No eligible spells in the Shadowdark compendiums.");
    const spell = await source.pack.getDocument(source._id);
    Object.assign(system, {
      spellName: spell.name, spellImg: spell.img, tier: spell.system.tier, range: spell.system.range,
      duration: foundry.utils.deepClone(spell.system.duration),
      class: eligibleClasses(spell.system.class), description: spell.system.description ?? "",
      magicItem: true, isAmmunition: false, predefinedEffects: ""
    });
    item.name = `${type} of ${spell.name}`;
    if (quality === "Poor") {
      const tier = Number(system.tier);
      const [name, drawback] = pick(POOR_SPELL_CURSES[tier]);
      system.description += `<p><strong>${escape(name)} (DC ${6 + tier * 3}).</strong> ${escape(drawback)}</p>`;
    }
    if (type === "Wand") {
      const charges = quality === "Legendary" ? pick([1, 1, 1, 1, 2, 3]) : roll(1, quality === "Poor" ? 3 : 6);
      item.flags["shadowdark-extras"] = { wandUses: { enabled: true, current: charges, max: charges } };
      system.lost = false;
    }
  return item;
}

function eligibleClasses(classes) {
  const ids = Object.values(SPELLCASTER_CLASS_IDS);
  const values = typeof classes === "string" ? [classes] : Array.from(classes ?? []);
  return [...new Set(values.map(value =>
    ids.find(id => id === value || id.endsWith(`.${value}`))
    ?? Object.entries(SPELLCASTER_CLASS_IDS).find(([name]) => name.toLowerCase() === String(value).toLowerCase())?.[1]
  ).filter(Boolean))];
}

Hooks.once("ready", () => {
  if (!game.user.isGM || game.system.id !== "shadowdark") return;
  game.modules.get(ID).api = { open };
  game.settings.registerMenu(ID, "generator", {
    name: "Shadowdark Forge", label: "Open Item Generator", icon: "fa-solid fa-dice-d20",
    type: ForgeWindow, restricted: true
  });
});

let windowInstance;
function open() {
  return (windowInstance ??= new ForgeWindow()).render({ force: true });
}

class ForgeWindow extends foundry.applications.api.ApplicationV2 {
  static DEFAULT_OPTIONS = {
    id: ID, classes: [ID], window: { title: "Shadowdark Forge" }, position: { width: 480 }
  };

  async _renderHTML() {
    const entries = await catalog();
    const panel = document.createElement("section");
    panel.innerHTML = `
      <label>Item type <select name="type">${types.map(type => `<option>${type}</option>`).join("")}</select></label>
      <label>Quality <select name="quality">${Object.keys(bands).map(quality => `<option ${quality === "Normal" ? "selected" : ""}>${quality}</option>`).join("")}</select></label>
      <label>Base <select name="base"></select></label>
      <label>Curse <input name="cursed" type="checkbox"></label>
      <button type="button" data-roll><i class="fa-solid fa-dice-d20"></i> Roll</button>
      <div data-preview role="status"></div>
      <button type="button" data-create disabled>Create Item</button>
    `;
    const type = panel.querySelector("[name=type]");
    const quality = panel.querySelector("[name=quality]");
    const base = panel.querySelector("[name=base]");
    const cursed = panel.querySelector("[name=cursed]");
    const preview = panel.querySelector("[data-preview]");
    const create = panel.querySelector("[data-create]");
    const rollButton = panel.querySelector("[data-roll]");
    let options;
    let pending;
    const reset = () => {
      pending = null;
      preview.textContent = "";
      create.disabled = true;
    };
    const refresh = () => {
      reset();
      cursed.closest("label").hidden = !["Armor", "Weapon"].includes(type.value);
      options = type.value === "Basic" ? Object.keys(TREASURE_CATEGORIES)
        : nativeType(type.value) ? [] : bases(entries, type.value, quality.value);
      base.replaceChildren(new Option("Random", ""));
      options.forEach((entry, index) => base.add(new Option(entry.name ?? entry, index)));
    };
    type.onchange = () => {
      const qualities = type.value === "Potion" ? potionQualities : Object.keys(bands);
      quality.replaceChildren(...qualities.map(value => new Option(value)));
      quality.value = type.value === "Potion" ? "Stable" : "Normal";
      cursed.checked = false;
      refresh();
    };
    quality.onchange = refresh;
    cursed.onchange = reset;
    base.onchange = reset;
    refresh();
    const run = async action => {
      for (const control of [type, quality, base, cursed, rollButton, create]) control.disabled = true;
      try {
        await action();
      } catch (error) {
        preview.textContent = error.message;
      } finally {
        for (const control of [type, quality, base, cursed, rollButton]) control.disabled = false;
        create.disabled = !pending;
      }
    };
    rollButton.onclick = () => run(async () => {
      reset();
      pending = await generate(entries, type.value, quality.value, options[base.value], cursed.checked);
      const description = new DOMParser().parseFromString(pending.system.description ?? "", "text/html").body.textContent;
      preview.innerHTML = `<strong>${escape(pending.name)}</strong><p>${pending.system.cost.gp} gp</p><p>${escape(description)}</p>`;
    });
    create.onclick = () => run(async () => {
      const item = await foundry.documents.Item.implementation.create(pending);
      if (!item) throw new Error("Foundry did not create the item.");
      pending = null;
      preview.textContent = `Created ${item.name}.`;
      item.sheet?.render({ force: true });
    });
    return panel;
  }

  _replaceHTML(result, content) {
    content.replaceChildren(result);
  }
}
