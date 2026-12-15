import { html, raw } from "hono/html";
import { optionText, slotCards, slotName, slotOrder } from "./accountViews.ts";
import {
  craftChoices, craftedRange, dropRange, fusionRecipe, haveIn, isTrade, materialIds, POOLS, poolShares, pullCost,
  refineTry, reviewGear, salvageAll, salvageYield, shardTrade, type AffixFamily, type CraftChoices, type CraftingData,
  type GearReview,
} from "./crafting.ts";
import type { Database } from "./database.ts";
import { holdingPlaces, itemIcon, itemLink } from "./databaseViews.ts";
import { JOURNAL_STYLE } from "./journalViews.ts";
import type { AccountCharacter, ItemHolding, ItemStack, WebRequest } from "./store.ts";
import { count, requestLog } from "./views.ts";

const STYLE = `
  .picker { display: grid; gap: .5rem 1rem; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
    align-items: end; margin-bottom: 1rem; }
  .picker label { margin: 0 0 .25rem; }
  .arsenal { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); }
  .arsenal section { border: 1px solid var(--line); border-radius: 8px; padding: .6rem .8rem; }
  .arsenal h3 { margin: 0; font-size: 1rem; }
  .arsenal p { margin: 0; }
  .arsenal ul { margin: .4rem 0 0; padding-left: 1.1rem; font-size: .9rem; }
  form.gear-act { display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; margin: .5rem 0 0; }
  form.gear-act label { display: flex; gap: .4rem; align-items: center; margin: 0; font-weight: 400;
    flex-basis: 100%; }
  form.gear-act input[type=checkbox] { width: auto; }
  ul.carried { list-style: none; margin: .5rem 0 0; padding: 0; }
  ul.carried li { display: flex; flex-wrap: wrap; gap: .25rem 1rem; align-items: center; padding: .3rem 0;
    border-top: 1px solid var(--line); }
  ul.carried form { margin: 0; }
`;

// Ammunition and costumes (rAthena's EQP_ bits), which the Artisan's menu leaves out.
const NOT_CRAFTED = 0x8000 | 0x400 | 0x800 | 0x1000 | 0x2000;

/** The gear, tier and catalyst the bonus table shows: an item ID, "offering" for the offering of zeny, or null. */
export interface CraftingPick {
  pool: number;
  tier: number;
  catalyst: number | "offering" | null;
}

const percent = (share: number) => `${(share * 100).toFixed(1)}%`;

const itemName = (db: Database, id: number) => db.item.get(id)?.name ?? `item ${id}`;

/** "a" or "an" before `name`. */
const article = (name: string) => (/^[aeiou]/i.test(name) ? "an" : "a");

/** Each material with how many the account has and where; catalysts only once it has some. */
function materialsCard(data: CraftingData, db: Database, holdings: ItemHolding[] | null) {
  if (!holdings) {
    return html`<div class="card"><h2>Your materials</h2><p class="muted"><a href="/login">Sign in</a> to see how many
      shards, catalysts, stones and Essences you have, and where.</p></div>`;
  }
  const held = (id: number) => holdings.filter((holding) => holding.itemId === id);
  const total = (id: number) => held(id).reduce((sum, holding) => sum + holding.amount, 0);
  const items = materialIds(data).filter((id) => total(id) > 0 || !data.catalysts.some(([catalyst]) => catalyst === id))
    .flatMap((id) => db.item.get(id) ?? []);
  return html`<div class="card"><h2>Your materials</h2>
    <p class="muted">Counts are as the game last saved them. Catalysts show once you have one.</p>
    <table class="data"><thead><tr><th></th><th>Material</th><th>You have</th><th>Where</th></tr></thead>
      <tbody>${items.map((item) => html`<tr><td class="pic">${itemIcon(item)}</td><td>${itemLink(item)}</td>
        <td>${total(item.id) ? count(total(item.id)) : html`<span class="muted">None</span>`}</td>
        <td>${holdingPlaces(held(item.id))}</td></tr>`)}</tbody></table></div>`;
}

const tierText = (data: CraftingData, tier: number) => {
  const [from, to] = [data.tierPrices[tier - 2], data.tierPrices[tier - 1]];
  return `Tier ${tier}: ${from === undefined ? `under ${count(to)} zeny` : to === undefined
    ? `${count(from)} zeny and up` : `${count(from)} to ${count(to - 1)} zeny`}`;
};

const rangeText = ([low, high]: [number, number]) => `${count(low)} to ${count(high)}`;
/** A family's range column: none for a bonus without a value, such as the weapon element. */
const rangeCell = (family: AffixFamily, tier: number, range: [number, number]) =>
  html`<td>${dropRange(family, tier)[1] ? rangeText(range) : "—"}</td>`;

/** A share with the catalyst, marked up or down from the share without it. */
const changed = (share: number, withCatalyst: number) => html`<td class="${withCatalyst > share ? "up"
  : withCatalyst < share ? "down" : ""}">${percent(withCatalyst)}</td>`;

/** The bonuses a kind of gear rolls at a tier, with a catalyst's effect on the odds when one is picked. The form keeps
 * the Arsenal's character, `charId`. */
function bonusesCard(data: CraftingData, db: Database, pick: CraftingPick, charId: number | null) {
  const group = pick.catalyst === "offering" ? data.offering.options
    : data.catalysts.find(([id]) => id === pick.catalyst)?.[1] ?? [];
  const { families, options } = poolShares(data, pick.pool, group);
  const catalyst = pick.catalyst === null ? null : pick.catalyst === "offering" ? "the offering"
    : `the ${db.item.get(pick.catalyst)?.name ?? "catalyst"}`;
  const option = (value: string | number, label: string, selected: boolean) =>
    html`<option value="${value}"${selected ? " selected" : ""}>${label}</option>`;
  return html`<div class="card" id="bonuses"><h2>Bonuses by gear</h2>
    <p>The bonuses each kind of gear rolls, and how likely each is as an item's first bonus. A base item's tier comes
      from its shop price and sets the ranges. Monsters' drops roll in the drop range; shards roll from its middle to a
      quarter past its top. Later bonuses roll the same way among the ones the item doesn't have yet.</p>
    <form class="picker" method="get" action="/crafting#bonuses">
      ${charId === null ? "" : html`<input type="hidden" name="char" value="${charId}">`}
      <div><label for="pool">Gear</label><select id="pool" name="pool">${POOLS.map((name, pool) =>
        option(pool, name, pool === pick.pool))}</select></div>
      <div><label for="tier">Tier</label><select id="tier" name="tier">${[1, 2, 3, 4].map((tier) =>
        option(tier, tierText(data, tier), tier === pick.tier))}</select></div>
      <div><label for="catalyst">Catalyst</label><select id="catalyst" name="catalyst">
        ${option("", "None", pick.catalyst === null)}
        ${data.catalysts.map(([id]) => option(id, db.item.get(id)?.name ?? `Item ${id}`, id === pick.catalyst))}
        ${option("offering", "An offering of zeny", pick.catalyst === "offering")}
      </select></div>
      <div><button type="submit">Show</button></div>
    </form>
    ${catalyst === null ? "" : options.length
      ? html`<p>With ${catalyst}, one new bonus in three comes from its group, and it's used up whatever the bonus turns
          out to be.${pick.catalyst === "offering"
            ? ` At tier ${pick.tier} the offering costs ${count(data.offering.prices[pick.tier - 1])} zeny.` : ""}</p>
        <table class="data"><thead><tr><th>Its group's bonuses on this gear, at shard values</th><th>Chance</th><th>With
          ${catalyst}</th></tr></thead>
          <tbody>${options.map((entry) => html`<tr>
            <td>${optionText(db, entry.option, rangeText(craftedRange(entry.family, pick.tier)))}</td>
            <td>${percent(entry.share)}</td>${changed(entry.share, entry.withCatalyst)}</tr>`)}</tbody></table>`
      : html`<p class="error">This gear rolls none of ${catalyst}'s bonuses, so the Artisan won't offer it.</p>`}
    <table class="data"><thead><tr><th>Bonus</th><th>Chance</th>${options.length
        ? html`<th>With ${catalyst}</th>` : ""}<th>Drop range</th><th>From shards</th></tr></thead>
      <tbody>${families.map(({ family, share, withCatalyst }) => html`<tr>
        <td>${family.name}${family.skill ? html` <span class="muted">(your class line's skills only)</span>`
          : family.exclusive ? html` <span class="muted">(one per item)</span>` : ""}</td>
        <td>${percent(share)}</td>${options.length ? changed(share, withCatalyst) : ""}
        ${rangeCell(family, pick.tier, dropRange(family, pick.tier))}
        ${rangeCell(family, pick.tier, craftedRange(family, pick.tier))}
      </tr>`)}</tbody></table></div>`;
}

/**
 * The chosen character's arsenal: the account's characters to pick from (`characters`), what `character` wears and its
 * latest shard trades and refines (`requests`).
 */
export interface ArsenalView {
  characters: AccountCharacter[];
  character: AccountCharacter | null;
  inventory: ItemStack[];
  requests: WebRequest[];
}

const pickQuery = (pick: CraftingPick) =>
  `pool=${pick.pool}&tier=${pick.tier}${pick.catalyst === null ? "" : `&catalyst=${pick.catalyst}`}`;

/** The refine level's chance as the Refiner rolls it, with the Guild Hall's bonus. */
const refineOdds = (data: CraftingData, level: number, hallBonus: number) =>
  level <= data.refine.safe ? "Always" : `${Math.min(100, data.refine.chance[level] + hallBonus)}%`;

/** What the Artisan can do next for a worn item, in the shard menu's order. */
export function nextSteps(data: CraftingData, db: Database, stack: ItemStack, review: GearReview, hallBonus: number) {
  const name = (id: number) => itemName(db, id);
  // The Artificer's shards, in its menu's order: Awakening, Growth, Ascension, Turmoil, Radiant, Corruption, Socket.
  const shard = (index: number) => name(data.materials.shards[index]);
  const steps: string[] = [];
  const held = review.bonuses.length;
  if (review.corruption) steps.push("It's corrupted, so no shard or Essence will change it again.");
  else if (review.fixed) {
    steps.push(`Its power is set, so most shards won't take to it: a ${shard(5)} still works${review.unique
      ? `, and a ${shard(4)} rerolls its bonuses within their ranges` : ""}.`);
  } else if (held === 0) steps.push(`${shard(0)}: adds its first bonus.`);
  else if (held === 1) steps.push(`${shard(1)}: adds a second bonus.`);
  else if (held < 4) steps.push(`${shard(2)}: adds a ${held === 2 ? "third" : "fourth"} bonus.`);
  else {
    steps.push(`It has all 4 bonuses: a ${shard(3)} swaps one for a new one, and a ${shard(4)} rerolls every value.`);
  }
  if (!review.corruption && review.canSocket) steps.push(`A ${shard(6)} opens another card slot.`);
  const refine = db.item.get(stack.itemId)?.refineable ? refineTry(data, stack.refine, false, hallBonus) : null;
  if (refine) {
    steps.push(`Refining to +${refine.to}: ${refine.chance === 100 ? "always works" : `${refine.chance}% chance`}, `
      + `with ${refineCost(data, db, refine)}.`);
  }
  return steps;
}

/** The stones and zeny a refine try takes, as text. */
function refineCost(data: CraftingData, db: Database, { stones, zeny }: { stones: number[]; zeny: number }) {
  const parts = stones.flatMap((n, tier) => {
    const stone = itemName(db, data.materials.stones[tier]);
    return n ? [n === 1 ? `a ${stone}` : `${n} ${stone}s`] : [];
  });
  return `${parts.join(", ")} and ${count(zeny)} zeny`;
}

/** The hidden fields that name a worn item for a refine: its character, slots, item, level and unique ID. */
const refineFields = (charId: number, stack: ItemStack) => html`<input type="hidden" name="char" value="${charId}">
  <input type="hidden" name="slots" value="${stack.equip}"><input type="hidden" name="item" value="${stack.itemId}">
  <input type="hidden" name="level" value="${stack.refine}"><input type="hidden" name="uid" value="${stack.uniqueId}">`;

/** A worn item's Refine buttons: one level, with a Warding Seal to risk when it can fail, and to the safe level in
 * one go when it's two or more short of it. */
function refineForm(data: CraftingData, db: Database, stack: ItemStack, charId: number, hallBonus: number) {
  const one = refineTry(data, stack.refine, false, hallBonus);
  if (!db.item.get(stack.itemId)?.refineable || !one) return "";
  const go = refineTry(data, stack.refine, true, hallBonus);
  return html`<form method="post" action="/crafting/refine" class="gear-act">${refineFields(charId, stack)}
    ${one.chance < 100 ? html`<label><input type="checkbox" name="seal" value="1"> Use a
      ${itemName(db, data.materials.seal)} if it fails</label>` : ""}
    <button type="submit">Refine to +${one.to}</button>
    ${go ? html`<button type="submit" name="go" value="1">To +${go.to} in one go</button>
      <span class="muted">${refineCost(data, db, go)}</span>` : ""}</form>`;
}

/** The hidden fields for a card pull: the worn item's character, slots, item and unique ID, and the quick fee shown,
 * which also fixes the safe one. */
const pullFields = (charId: number, stack: ItemStack, quick: number) => html`<input type="hidden" name="char"
  value="${charId}"><input type="hidden" name="slots" value="${stack.equip}"><input type="hidden" name="item"
  value="${stack.itemId}"><input type="hidden" name="uid" value="${stack.uniqueId}"><input type="hidden" name="quick"
  value="${quick}">`;

/** A worn item's buttons that pull its cards out, safe or quick, each with its fee at the character's level. */
function pullForm(data: CraftingData, db: Database, stack: ItemStack, character: AccountCharacter) {
  const cost = pullCost(data, db, stack, character.baseLevel);
  if (!cost) return "";
  return html`<form method="post" action="/crafting/pull" class="gear-act">
    ${pullFields(character.charId, stack, cost.quick)}
    <button type="submit" name="safe" value="1">Pull ${cost.count === 1 ? "its card" : `its ${cost.count} cards`}
      safely</button> <span class="muted">${count(cost.safe)} zeny</span>
    <button type="submit">Quick pull</button> <span class="muted">${count(cost.quick)} zeny</span></form>`;
}

const ORDINALS = ["1st", "2nd", "3rd", "4th", "5th"];

/** The hidden fields for a shard spent on a worn item: its character, slots, item, unique ID and bonuses, and the lock
 * and offering prices shown. */
const craftFields = (charId: number, stack: ItemStack, choices: CraftChoices) => html`<input type="hidden" name="char"
  value="${charId}"><input type="hidden" name="slots" value="${stack.equip}"><input type="hidden" name="item"
  value="${stack.itemId}"><input type="hidden" name="uid" value="${stack.uniqueId}"><input type="hidden" name="options"
  value="${stack.options.flat().join(",")}"><input type="hidden" name="lockPrice" value="${choices.lockPrice ?? ""}">
  <input type="hidden" name="offerPrice" value="${choices.offering ?? ""}">`;

/**
 * A worn item's shard buttons, one for each shard that works on it now with how many `character`'s bag holds, and
 * the bonus lock and catalyst to pick first when they apply. `have` counts a catalyst in the bag and Kafra storage.
 */
function craftForm(data: CraftingData, db: Database, stack: ItemStack, character: AccountCharacter,
  inventory: ItemStack[], have: (id: number) => number) {
  const choices = craftChoices(data, db, stack, have);
  if (!choices?.shards.length) return "";
  const bag = (id: number) => inventory.filter((s) => s.itemId === id && !s.equip).reduce((n, s) => n + s.amount, 0);
  const id = `craft-${stack.equip}`;
  return html`<form method="post" action="/crafting/craft" class="gear-act">${craftFields(character.charId, stack,
    choices)}
    ${choices.lockPrice === null ? "" : html`<label for="${id}-lock">Lock a bonus so a
      ${itemName(db, data.materials.shards[3])} or ${itemName(db, data.materials.shards[4])} leaves it alone
      (${count(choices.lockPrice)} zeny)</label><select id="${id}-lock"
      name="lock"><option value="-1">No lock</option>${stack.options.map(([option, value], i) =>
        html`<option value="${i}">The ${ORDINALS[i]} bonus: ${optionText(db, option, value)}</option>`)}</select>`}
    ${choices.catalysts.length || choices.offering !== null ? html`<label for="${id}-catalyst">Catalyst, for a shard
      that adds or swaps a bonus</label><select id="${id}-catalyst" name="catalyst">
      <option value="-1">No catalyst</option>${choices.catalysts.map((i) => html`<option value="${i}">${itemName(db,
        data.catalysts[i][0])} (you have ${count(have(data.catalysts[i][0]))})</option>`)}${choices.offering === null
        ? "" : html`<option value="${data.catalysts.length}">An offering of ${count(choices.offering)} zeny</option>`}
      </select>` : ""}
    ${choices.shards.map((shard) => {
      const name = itemName(db, shard);
      return html`<button type="submit" name="shard" value="${shard}"${bag(shard) ? "" : raw(" disabled")}>Use
        ${article(name)} ${name}</button> <span class="muted">${count(bag(shard))} in the bag</span>`;
    })}</form>`;
}

/** A worn item's card: its tier, rarity, card slots, bonuses (each with the best shards give), next steps and the
 * forms that work on it. */
function gearCard(data: CraftingData, db: Database, stack: ItemStack, character: AccountCharacter,
  inventory: ItemStack[], have: (id: number) => number, hallBonus: number) {
  const item = db.item.get(stack.itemId);
  const review = reviewGear(data, db, stack);
  const held = review.bonuses.length;
  const about = [review.fixed ? "Set power" : `Tier ${review.tier}`,
    review.fixed ? null : held === 0 ? "Normal" : held <= 2 ? "Magic" : "Rare",
    item?.slots ? `${slotCards(stack).length} of ${item.slots} card slots filled` : null].filter(Boolean).join(" · ");
  return html`<section>
    <p class="muted">${slotName(stack.equip)}</p>
    <h3>${item ? itemIcon(item) : ""} ${stack.refine ? `+${stack.refine} ` : ""}${item ? itemLink(item)
      : `Item ${stack.itemId}`}</h3>
    <p class="muted">${about}</p>
    ${held || review.corruption ? html`<ul>${review.bonuses.map(({ option, value, best }) => html`<li>${optionText(db,
      option, value)}${best === null ? "" : html` <span class="muted">(shards: up to ${count(best)})</span>`}</li>`)}
      ${review.corruption ? html`<li class="down">${optionText(db, ...review.corruption)}</li>` : ""}</ul>` : ""}
    <ul>${nextSteps(data, db, stack, review, hallBonus).map((step) => html`<li>${step}</li>`)}</ul>
    ${refineForm(data, db, stack, character.charId, hallBonus)}
    ${pullForm(data, db, stack, character)}
    ${craftForm(data, db, stack, character, inventory, have)}
  </section>`;
}

/**
 * The chosen character's worn gear, each piece with what the Artisan can do next, counting materials in `holdings`;
 * a sign-in prompt for a visitor.
 */
function arsenalCard(data: CraftingData, db: Database, pick: CraftingPick, arsenal: ArsenalView | null,
  holdings: ItemHolding[], hallBonus: number) {
  if (!arsenal) {
    return html`<div class="card" id="arsenal"><h2>Arsenal</h2><p class="muted"><a href="/login">Sign in</a> to see
      each of your characters' gear and what the Artisan can do for it next.</p></div>`;
  }
  const { characters, character, inventory } = arsenal;
  const worn = inventory.filter((stack) => stack.equip & ~NOT_CRAFTED)
    .sort((a, b) => slotOrder(a.equip) - slotOrder(b.equip));
  return html`<div class="card" id="arsenal"><h2>Arsenal</h2>
    ${characters.length ? html`<nav class="journal-filters" aria-label="Character">${characters.map((ch) =>
      html`<a href="${`/crafting?char=${ch.charId}&${pickQuery(pick)}#arsenal`}"${ch.charId === character?.charId
        ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>`
      : html`<p class="muted">Make a character in the game to see its gear here.</p>`}
    ${character ? worn.length
      ? html`<p class="muted">What ${character.name} wears, as the game last saved it. Next to each bonus, "shards: up
          to" is the best value a shard can roll for it at the item's tier.</p>
        <div class="arsenal">${worn.map((stack) => gearCard(data, db, stack, character, inventory,
          haveIn(holdings, character), hallBonus))}</div>`
      : html`<p class="muted">${character.name} isn't wearing anything the Artisan works on.</p>` : ""}
  </div>`;
}

/**
 * What a crafting request asked for, as text: a trade (arg "<shard>,<amount>", as shardTrade takes them), a refine
 * (arg "<slots>,<item>,<level>,<seal>,<go>,<unique ID>", as F_WebRefine takes them), a fusion (F_WebFuse), a card
 * pull (F_WebPullCards), a salvage (F_WebSalvage, F_WebSalvageOne) or a shard spent on gear (F_WebCraft).
 */
function requestText(data: CraftingData, db: Database, request: WebRequest) {
  if (request.kind === "Craft") {
    const [, item, , shard, lock, catalyst] = request.arg.split(",").map(Number);
    const catalystName = itemName(db, data.catalysts[catalyst]?.[0] ?? 0);
    const added = catalyst === data.catalysts.length ? "an offering"
      : catalyst >= 0 ? `${article(catalystName)} ${catalystName}` : "";
    return `Use ${article(itemName(db, shard))} ${itemName(db, shard)} on the ${itemName(db, item)}`
      + `${lock >= 0 ? `, locking its ${ORDINALS[lock]} bonus` : ""}${added ? `, with ${added}` : ""}`;
  }
  if (request.kind === "Salvage") {
    const [most, items, dust] = request.arg.split(",").map(Number);
    return `${SALVAGE_CHOICES.find(([max]) => max === most)?.[1] ?? `Salvage everything with up to ${most} bonuses`}: `
      + `${count(items)} ${items === 1 ? "item" : "items"} for ${count(dust)} Shard Dust`;
  }
  if (request.kind === "SalvageOne") {
    const [item, ...options] = request.arg.split(",").map(Number);
    return `Salvage the ${itemName(db, item)} (${bonusCount(options.length / 2)})`;
  }
  if (request.kind === "Fuse") {
    const [item, card1, card2, card3, refine] = request.arg.split(",").map(Number);
    const recipe = fusionRecipe(data, db, { itemId: item, amount: 1, equip: 0, identified: true, refine,
      broken: false, cards: [card1, card2, card3, 0], options: [], uniqueId: "0", favorite: false, rental: false,
      locks: 0 });
    return `Fuse the ${refine ? `+${refine} ` : ""}${itemName(db, item)}`
      + (recipe ? ` into ${itemName(db, recipe.item)}` : " with its cards");
  }
  if (request.kind === "PullCards") {
    const [, item, , safe] = request.arg.split(",");
    return `Pull the cards out of the ${itemName(db, Number(item))} with a ${safe === "1" ? "safe" : "quick"} pull`;
  }
  if (request.kind === "Refine") {
    const [, item, level, seal, go] = request.arg.split(",").map(Number);
    return `Refine the +${level} ${itemName(db, item)} to +${go ? data.refine.safe : level + 1}`
      + (go ? " in one go" : seal ? `, risking a ${itemName(db, data.materials.seal)}` : "");
  }
  const [shard, amount] = request.arg.split(",").map(Number);
  const trade = isTrade(request.kind) ? shardTrade(data, request.kind, shard, amount) : null;
  if (!trade) return `A trade the Artisan no longer makes (${request.arg})`;
  return `${count(amount)} ${itemName(db, trade.get)}${amount === 1 ? "" : "s"} for ${count(trade.cost)} `
    + `${itemName(db, trade.give)}${trade.give === data.materials.dust ? "" : "s"}`;
}

/** The Trade card: forms that trade `character`'s Shard Dust for shards and its shards up the line. */
function tradeCard(data: CraftingData, db: Database, character: AccountCharacter) {
  const name = (id: number) => itemName(db, id);
  const { line, cost } = data.tradeUp;
  const form = (kind: string, label: string, options: unknown) => html`<form method="post" action="/crafting/trade"
    class="picker"><input type="hidden" name="char" value="${character.charId}">
    <input type="hidden" name="kind" value="${kind}">
    <div><label for="${kind}-shard">${label}</label><select id="${kind}-shard" name="shard">${options}</select></div>
    <div><label for="${kind}-amount">How many to get</label><input id="${kind}-amount" name="amount" type="number"
      min="1" max="${data.tradeMost}" value="1" required></div>
    <div><button type="submit">Trade</button></div></form>`;
  return html`<div class="card" id="trade"><h2>Trade shards</h2>
    <p>The Artisan trades Shard Dust for shards, and ${cost} of a shard for one of the next kind up. Trades sent from
      here use ${character.name}'s bag: the game makes each within seconds while ${character.name} is online, or when
      ${character.name} next logs in. It takes the dust or shards from the bag first, then from Kafra storage, and puts
      the new shards in the bag.</p>
    ${form("ShardBuy", "Shard Dust for", data.dustPrices.map(([id, price]) =>
      html`<option value="${id}">${name(id)}: ${count(price)} dust each</option>`))}
    ${form("ShardUp", "Trade up", line.slice(0, -1).map((id, i) =>
      html`<option value="${id}">${cost} ${name(id)}s for 1 ${name(line[i + 1])}</option>`))}
  </div>`;
}

/** The Salvager's bulk choices: the most bonuses an item may have, and the choice's words. */
const SALVAGE_CHOICES: [number, string][] = [[0, "Salvage all plain gear"],
  [2, "Salvage all plain and Magic gear (up to 2 bonuses)"], [5, "Salvage all gear, Rare included"]];

/** A salvage to send: everything carried with at most `most` bonuses, or one carried item, and the dust it gives. */
export type SalvagePick = { most: number; stacks: ItemStack[]; dust: number } | { stack: ItemStack; dust: number };

const bonusCount = (n: number) => (n ? `${n} ${n === 1 ? "bonus" : "bonuses"}` : "no bonuses");

/** The hidden fields for a salvage: the most bonuses, with the count and dust shown, or one item by its bonuses. */
function salvageFields(charId: number, pick: SalvagePick) {
  const fields = "most" in pick ? { most: pick.most, items: pick.stacks.length, dust: pick.dust }
    : { item: pick.stack.itemId, options: pick.stack.options.flat().join(",") };
  return Object.entries({ char: charId, ...fields }).map(([name, value]) =>
    html`<input type="hidden" name="${name}" value="${value}">`);
}

/** A carried item for salvage: its name, whether it's unidentified, and its number of bonuses. */
const salvageText = (db: Database, stack: ItemStack) => `${itemName(db, stack.itemId)}${stack.identified ? ""
  : " (unidentified)"}, ${bonusCount(stack.options.length)}`;

/**
 * The Salvage card: the Salvager's bulk choices for what `character` carries, each with how many items it takes and
 * the dust they give, and each item it takes, to salvage one at a time.
 */
function salvageCard(data: CraftingData, db: Database, character: AccountCharacter, inventory: ItemStack[]) {
  const bulk = SALVAGE_CHOICES
    .map(([most, label]) => ({ label, pick: { most, ...salvageAll(data, db, inventory, most) } }))
    .filter(({ pick }) => pick.stacks.length);
  const single = inventory.flatMap((stack) => {
    const dust = salvageYield(data, db, stack);
    return dust ? [{ stack, dust }] : [];
  });
  const form = (pick: SalvagePick, button: string) => html`<form method="post" action="/crafting/salvage"
    class="gear-act">${salvageFields(character.charId, pick)}<button type="submit">${button}</button>`;
  return html`<div class="card" id="salvage"><h2>Salvage</h2>
    <p>The Artisan turns gear and charms dropped by monsters into Shard Dust. Each item gives its tier times (1 + its
      number of bonuses). A Masterwork gives twice that, but only when salvaged on its own, never in bulk. Anything
      worn, marked as a favorite, refined, carded or rented is left alone. Each salvage asks first, since salvaged
      items can't be gotten back.</p>
    ${single.length ? html`${bulk.map(({ label, pick }) => html`${form(pick, label)} <span class="muted">
        ${count(pick.stacks.length)} ${pick.stacks.length === 1 ? "item" : "items"}, ${count(pick.dust)} dust</span>
        </form>`)}
      <details><summary>One item at a time (${single.length})</summary><ul class="carried">${single.map((pick) =>
        html`<li><span>${salvageText(db, pick.stack)}: ${count(pick.dust)} dust</span>${form(pick, "Salvage")}</form>
        </li>`)}</ul></details>`
      : html`<p class="muted">Nothing ${character.name} carries can be salvaged.</p>`}
  </div>`;
}

/**
 * The page that asks before a salvage, which can't be undone: the items `pick` takes from `character`'s bag and the
 * dust they give. Its button sends the salvage again, confirmed.
 */
export function salvageConfirmPage(db: Database, character: AccountCharacter, pick: SalvagePick) {
  const stacks = "most" in pick ? pick.stacks : [pick.stack];
  return html`<div class="card"><h2>Salvage for Shard Dust?</h2>
    <p>Salvaging takes ${stacks.length === 1 ? "this item" : `these ${stacks.length} items`} from ${character.name}'s
      bag for ${count(pick.dust)} Shard Dust. There's no getting ${stacks.length === 1 ? "it" : "them"} back.</p>
    <ul>${stacks.map((stack) => html`<li>${salvageText(db, stack)}</li>`)}</ul>
    <form method="post" action="/crafting/salvage" class="actions">${salvageFields(character.charId, pick)}
      <input type="hidden" name="confirm" value="1">
      <button type="submit">Salvage</button>
      <a href="${`/crafting?char=${character.charId}#salvage`}">Never mind</a></form></div>`;
}

/**
 * The Card fusion card: the items `character` carries that match a recipe, each with a button that fuses it, and the
 * Card Fuser's recipes.
 */
function fusionCard(data: CraftingData, db: Database, character: AccountCharacter, inventory: ItemStack[]) {
  const fusable = inventory.flatMap((stack) => {
    const recipe = fusionRecipe(data, db, stack);
    return recipe ? [{ stack, recipe }] : [];
  });
  return html`<div class="card" id="fusion"><h2>Card fusion</h2>
    <p>Socket a recipe's cards into a plain weapon or piece of armor (no bonuses) in order, starting from its first
      slot, and leave its other slots empty. Carry it rather than wear it, and it can fuse into the recipe's item,
      keeping its refine.</p>
    ${fusable.length ? html`<ul class="carried">${fusable.map(({ stack, recipe }) => html`<li>
      <span>${stack.refine ? `+${stack.refine} ` : ""}${itemName(db, stack.itemId)}: becomes
        ${itemName(db, recipe.item)}</span>
      <form method="post" action="/crafting/fuse"><input type="hidden" name="char" value="${character.charId}">
        <input type="hidden" name="item" value="${stack.itemId}"><input type="hidden" name="refine"
          value="${stack.refine}">${stack.cards.slice(0, 3).map((card, i) =>
          html`<input type="hidden" name="card${i + 1}" value="${card}">`)}
        <button type="submit">Fuse</button></form></li>`)}</ul>`
      : html`<p class="muted">Nothing ${character.name} carries matches a recipe yet.</p>`}
    <details><summary>The recipes</summary><ul>${data.fusion.recipes.map((recipe) => html`<li>
      ${itemName(db, recipe.item)}: ${recipe.cards.filter(Boolean).map((card) => itemName(db, card)).join(", ")} in
      ${article(recipe.familyName)} ${recipe.familyName}</li>`)}</ul></details>
  </div>`;
}

/**
 * The page that asks before a quick card pull, which can crumble the cards or destroy the item: `stack`, worn by
 * `character`, with the fees `cost` gives. Its buttons send the quick pull, or a safe one instead.
 */
export function pullConfirmPage(data: CraftingData, db: Database, character: AccountCharacter, stack: ItemStack,
  cost: { quick: number; safe: number }) {
  const name = itemName(db, stack.itemId);
  return html`<div class="card"><h2>Pull the cards quickly?</h2>
    <p>A quick pull out of ${character.name}'s ${name} costs ${count(cost.quick)} zeny. ${data.fusion.crumble}% of the
      time the cards crumble, and ${data.fusion.break}% of the time the ${name} is destroyed, though the cards come out
      whole. A safe pull costs ${count(cost.safe)} zeny and always works.</p>
    <form method="post" action="/crafting/pull" class="actions">${pullFields(character.charId, stack, cost.quick)}
      <input type="hidden" name="confirm" value="1">
      <button type="submit">Quick pull</button>
      <button type="submit" name="safe" value="1">Safe pull</button>
      <a href="${`/crafting?char=${character.charId}#arsenal`}">Never mind</a></form></div>`;
}

/**
 * The page that asks before a refine try that destroys the item if it fails: `stack`, worn by `character`, refined one
 * level with the chance `refine` gives. Its buttons send the try as it is, or risking a Warding Seal.
 */
export function refineConfirmPage(data: CraftingData, db: Database, character: AccountCharacter, stack: ItemStack,
  refine: { to: number; chance: number }) {
  const name = itemName(db, stack.itemId);
  const seal = itemName(db, data.materials.seal);
  return html`<div class="card"><h2>Refine without a seal?</h2>
    <p>Taking ${character.name}'s +${stack.refine} ${name} to +${refine.to} works ${refine.chance}% of the time. If it
      fails, the ${name} is destroyed. With a ${seal} risked on it, a failure uses up the seal instead and the ${name}
      stays +${stack.refine}.</p>
    <form method="post" action="/crafting/refine" class="actions">${refineFields(character.charId, stack)}
      <input type="hidden" name="confirm" value="1">
      <button type="submit">Refine without a seal</button>
      <button type="submit" name="seal" value="1">Risk a ${seal}</button>
      <a href="${`/crafting?char=${character.charId}#arsenal`}">Never mind</a></form></div>`;
}

/**
 * The page that asks before a Corruption Shard, which no shard can undo: `stack`, worn by `character`, with the
 * choices it was shown.
 */
export function corruptConfirmPage(data: CraftingData, db: Database, character: AccountCharacter, stack: ItemStack,
  choices: CraftChoices) {
  const name = itemName(db, stack.itemId);
  const shard = itemName(db, data.materials.shards[5]);
  return html`<div class="card"><h2>Corrupt the ${name}?</h2>
    <p>Corruption is a gamble. ${character.name}'s ${name} might come out stronger than any shard could make it, come
      out cursed, or not change at all, and whatever happens, no shard or Essence will ever change it again.</p>
    <form method="post" action="/crafting/craft" class="actions">${craftFields(character.charId, stack, choices)}
      <input type="hidden" name="confirm" value="1">
      <button type="submit" name="shard" value="${data.materials.shards[5]}">Use ${article(shard)} ${shard}</button>
      <a href="${`/crafting?char=${character.charId}#arsenal`}">Never mind</a></form></div>`;
}

/** Each refine level's chance, with the account's Guild Hall bonus added (0 for a visitor), stone and fee. */
function refiningCard(data: CraftingData, db: Database, hallBonus: number | null) {
  const { chance, stoneTier, fee, safe } = data.refine;
  return html`<div class="card" id="refining"><h2>Refining</h2>
    <p>Up to +${safe} always works, and the Artisan can take an item there in one go. Past that, a failure breaks the
      item, unless you risk a Warding Seal: then the seal is used up and the item keeps its level. ${hallBonus === null
        ? "Your Guild Hall's refine bonus adds to each chance."
        : hallBonus ? `Your Guild Hall adds ${hallBonus}% to each chance, as shown.` : ""} On a unique or mythic, each
      level also adds a tenth of every bonus.</p>
    <table class="data"><thead><tr><th>Level</th><th>Chance</th><th>Tempering Stone</th><th>Fee</th></tr></thead>
      <tbody>${chance.slice(1).map((_, i) => {
        const level = i + 1;
        const stone = db.item.get(data.materials.stones[stoneTier[level]]);
        const odds = refineOdds(data, level, hallBonus ?? 0);
        return html`<tr><td>+${level}</td><td>${odds}</td>
          <td>${stone ? itemLink(stone) : ""}</td><td>${count(fee * level * level)} zeny</td></tr>`;
      })}</tbody></table></div>`;
}

/**
 * The crafting hub: the account's materials (`holdings`), a character's arsenal, crafting requests and shard trades
 * (`arsenal`), the bonuses the picked gear rolls, and the refining odds with the account's Guild Hall refine bonus
 * (`hallBonus`); the account's parts are null for a visitor. `error` says why a request was refused. With
 * `reloadSeconds`, the page reloads itself after that long, to show a request once the game has applied and saved it.
 */
export function craftingPage(data: CraftingData, db: Database, pick: CraftingPick, holdings: ItemHolding[] | null,
  arsenal: ArsenalView | null, hallBonus: number | null, reloadSeconds = 0, error: string | null = null) {
  return html`<style>${raw(JOURNAL_STYLE)}${raw(STYLE)}</style>
    ${error ? html`<p class="error">${error}</p>` : ""}
    <p>The Artisan in every camp does this work; the <a href="/guide/crafting">Crafting guide</a> explains each
      step.</p>
    ${materialsCard(data, db, holdings)}
    ${arsenalCard(data, db, pick, arsenal, holdings ?? [], hallBonus ?? 0)}
    ${arsenal?.character && arsenal.requests.length ? html`<div class="card" id="requests">${requestLog(
      "Sent to the game", arsenal.requests, (request) => requestText(data, db, request), arsenal.character.online,
      `Waiting for ${arsenal.character.name} to log in.`, "/crafting/cancel")}</div>` : ""}
    ${arsenal?.character ? tradeCard(data, db, arsenal.character) : ""}
    ${arsenal?.character ? fusionCard(data, db, arsenal.character, arsenal.inventory) : ""}
    ${arsenal?.character ? salvageCard(data, db, arsenal.character, arsenal.inventory) : ""}
    ${bonusesCard(data, db, pick, arsenal?.character?.charId ?? null)}
    ${refiningCard(data, db, hallBonus)}
    ${reloadSeconds ? html`<script>setTimeout(() => location.reload(), ${reloadSeconds * 1000});</script>` : ""}`;
}
