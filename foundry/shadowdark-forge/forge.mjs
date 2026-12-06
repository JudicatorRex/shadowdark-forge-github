const ID = "shadowdark-forge";
const bands = { Poor: [1, 40], Normal: [40, 80], Fabulous: [80, 200], Legendary: [250, 700] };
const types = ["Weapon", "Armor", "Basic", "Scroll", "Wand", "Potion"];
const roll = (min, max) => min + Math.floor(Math.random() * (max - min + 1));
const pick = values => values.length ? values[roll(0, values.length - 1)] : null;
const kind = entry => entry.type.toLowerCase();
const typed = (entries, type) => entries.filter(entry => kind(entry) === type.toLowerCase());
const escape = value => foundry.utils.escapeHTML(String(value));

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
  if (type === "Basic") return results.filter(entry => entry.system?.treasure);
  return results;
}

export async function generate(entries, type, quality, base) {
  const options = bases(entries, type, quality);
  const template = options.find(entry => entry === base) ?? pick(options);
  if (!template) throw new Error(`No ${type.toLowerCase()} templates in the Shadowdark compendiums.`);
  const document = await template.pack.getDocument(template._id);
  const { name, img, system, flags } = document.toObject();
  const item = { name, type: document.type, img, system, flags };
  const [low, high] = bands[quality];
  const gp = roll(low, high);
  system.cost = { gp, sp: 0, cp: 0 };
  if (type === "Armor") {
    const field = /shield/i.test(name) ? "bonus" : "base";
    const adjustment = quality === "Poor" ? -1 : quality === "Fabulous" && !/mithral/i.test(name) ? 1 : 0;
    if (typeof system.ac?.[field] === "number") system.ac[field] += adjustment;
  }
  if (type === "Scroll" || type === "Wand") {
    const tiers = type === "Scroll"
      ? { Poor: [1, 3], Normal: [1, 2], Fabulous: [2, 3], Legendary: [4, 5] }
      : { Poor: [1, 3], Fabulous: [1, 2], Legendary: [3, 4] };
    if (!tiers[quality]) throw new Error("Normal wands are reserved for later additions.");
    const [min, max] = tiers[quality];
    const source = pick(typed(entries, "Spell").filter(entry =>
      entry.system?.tier >= min && entry.system.tier <= max && entry.system.class?.length
    ));
    if (!source) throw new Error("No eligible spells in the Shadowdark compendiums.");
    const spell = await source.pack.getDocument(source._id);
    Object.assign(system, {
      spellName: spell.name, spellImg: spell.img, tier: spell.system.tier, range: spell.system.range,
      duration: foundry.utils.deepClone(spell.system.duration),
      class: Array.from(spell.system.class), description: spell.system.description
    });
    item.name = `${type} of ${spell.name}`;
    if (quality === "Poor") {
      const tier = Number(system.tier);
      const drawbacks = [
        "A flare gives away the caster's position.",
        "The caster has disadvantage on spellcasting checks until the end of their next turn.",
        "The caster loses their next action."
      ];
      system.description += `<p><strong>Magical Backlash (DC ${9 + tier * 3} CON).</strong> On a failed check after casting, ${drawbacks[tier - 1].replace(/^./, letter => letter.toLowerCase())}</p>`;
    }
    if (type === "Wand") {
      const charges = quality === "Legendary" ? pick([1, 1, 1, 1, 2, 3]) : roll(1, quality === "Poor" ? 3 : 6);
      item.flags ??= {};
      (item.flags.shadowdark ??= {}).wandUses = { current: charges, max: charges };
    }
  }
  return item;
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
      options = bases(entries, type.value, quality.value);
      base.replaceChildren(new Option("Random", ""));
      options.forEach((entry, index) => base.add(new Option(entry.name, index)));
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
