import {
  TREASURE_CATEGORIES, TREASURE_QUALITY_RULES, SPELLCASTER_CLASS_IDS,
  SCROLL_QUALITY_TIERS, WAND_QUALITY_TIERS, POOR_SPELL_CURSES
} from "./rules.mjs";

const ID = "shadowdark-forge";
const bands = { Poor: [1, 40], Normal: [40, 80], Fabulous: [80, 200], Legendary: [250, 700] };
const types = ["Weapon", "Armor", "Basic", "Scroll", "Wand", "Potion"];
const roll = (min, max) => min + Math.floor(Math.random() * (max - min + 1));
const pick = values => values.length ? values[roll(0, values.length - 1)] : null;
const kind = entry => entry.type.toLowerCase();
const typed = (entries, type) => entries.filter(entry => kind(entry) === type.toLowerCase());
const escape = value => foundry.utils.escapeHTML(String(value));
const nativeType = type => ["Basic", "Scroll", "Wand"].includes(type);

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

export async function generate(entries, type, quality, base) {
  const gp = roll(...TREASURE_QUALITY_RULES[quality].value);
  if (type === "Basic") return treasure(quality, base, gp);
  if (type === "Scroll" || type === "Wand") return spellItem(entries, type, quality, gp);
  const options = bases(entries, type, quality);
  const template = options.find(entry => entry === base) ?? pick(options);
  if (!template) throw new Error(`No ${type.toLowerCase()} templates in the Shadowdark compendiums.`);
  const document = await template.pack.getDocument(template._id);
  const { name, img, system, flags } = document.toObject();
  const item = { name, type: document.type, img, system, flags };
  system.cost = { gp, sp: 0, cp: 0 };
  if (type === "Armor") {
    const field = /shield/i.test(name) ? "bonus" : "base";
    const adjustment = quality === "Poor" ? -1 : quality === "Fabulous" && !/mithral/i.test(name) ? 1 : 0;
    if (typeof system.ac?.[field] === "number") system.ac[field] += adjustment;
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
      <button type="button" data-roll><i class="fa-solid fa-dice-d20"></i> Roll</button>
      <div data-preview role="status"></div>
      <button type="button" data-create disabled>Create Item</button>
    `;
    const type = panel.querySelector("[name=type]");
    const quality = panel.querySelector("[name=quality]");
    const base = panel.querySelector("[name=base]");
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
      options = type.value === "Basic" ? Object.keys(TREASURE_CATEGORIES)
        : nativeType(type.value) ? [] : bases(entries, type.value, quality.value);
      base.replaceChildren(new Option("Random", ""));
      options.forEach((entry, index) => base.add(new Option(entry.name ?? entry, index)));
    };
    type.onchange = quality.onchange = refresh;
    base.onchange = reset;
    refresh();
    const run = async action => {
      for (const control of [type, quality, base, rollButton, create]) control.disabled = true;
      try {
        await action();
      } catch (error) {
        preview.textContent = error.message;
      } finally {
        for (const control of [type, quality, base, rollButton]) control.disabled = false;
        create.disabled = !pending;
      }
    };
    rollButton.onclick = () => run(async () => {
      reset();
      pending = await generate(entries, type.value, quality.value, options[base.value]);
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
