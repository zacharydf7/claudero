import { html, raw } from "hono/html";
import { lookPicture, optionText, slotCards, slotName, slotOrder } from "./accountViews.ts";
import {
  amountText, catalystGroup, catalystKey, catalystThirds, craftChoices, craftedRange, dropRange, ELEMENTS, entryBonuses,
  fuseChoices, gearStepName, haveIn, isTrade, materialGroups, materialIds, originalOf, POOLS, poolShares, craftTrade,
  ownEffects, pullCost, refinedOption, refineGain, refinerGoods, refineTry, reviewGear, salvageAll, salvageYield,
  tierStones, uniqueRank, type TradeKind,
  type AffixFamily, type CatalystChoice, type CraftChoices, type CraftingData, type CraftOffer, type EffectPart,
  effectText, type FuseChoices, type FusePlace, type FuseSource, type GearEffect, type GearReview, gearTotals,
  reforgeReview, type ReforgeReview, type Wearer,
} from "./crafting.ts";
import { BANDS } from "./calc/benchmark.ts";
import { growsByRankAlone } from "./calc/status.ts";
import { MARKS, MARKS_SOURCES, type MarksSource, savedMarks } from "./calc/marks.ts";
import { savedMaterials } from "./calc/pace.ts";
import type { Database, DbItem } from "./database.ts";
import { facts, holdingPlaces, itemIcon, itemLink } from "./databaseViews.ts";
import { meter } from "./journalViews.ts";
import { jobName } from "./jobs.ts";
import type { LooksData } from "./looks.ts";
import type { AccountCharacter, ItemHolding, ItemStack, WebRequest } from "./store.ts";
import { isRankRequest, rankRequestText } from "./uniquesViews.ts";
import { count, requestLog, switchInput, switchRules } from "./views.ts";

const STYLE = `
  .picker { display: grid; gap: .5rem 1rem; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
    align-items: end; margin-bottom: 1rem; }
  .picker label { margin: 0 0 .25rem; }
  form.gear-act { display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; margin: .5rem 0 0; }
  ul.carried { list-style: none; margin: .5rem 0 0; padding: 0; }
  ul.carried li { display: flex; flex-wrap: wrap; gap: .25rem 1rem; align-items: center; padding: .3rem 0;
    border-top: 1px solid var(--line); }
  ul.carried form { margin: 0; }
  ul.pouch { display: flex; flex-wrap: wrap; gap: .5rem; list-style: none; margin: 0 0 .5rem; padding: 0; }
  ul.pouch li { display: flex; flex-direction: column; align-items: center; gap: .1rem; min-width: 6rem; flex: 1;
    max-width: 8rem; padding: .4rem .3rem; border: 1px solid var(--line); border-radius: 8px; background: var(--raised);
    font-size: .8rem; text-align: center; line-height: 1.2; }
  ul.pouch strong { font-size: 1rem; }
  .bench { display: grid; gap: 1rem; grid-template-columns: minmax(200px, 17rem) 1fr; align-items: start; }
  .bench h3, .bench h4 { margin: 0 0 .4rem; }
  .bench h4 { margin-top: .8rem; font-size: .95rem; }
  .bench-list ul { list-style: none; margin: 0; padding: 0; }
  .bench-list label, .tiles label { display: flex; gap: .5rem; align-items: center; margin: 0 0 .35rem;
    padding: .4rem .55rem; border: 1px solid var(--line); border-radius: 8px; font-weight: 400; cursor: pointer;
    background: var(--card); }
  .bench-list label > span { display: flex; flex-direction: column; }
  .bench-cols { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; align-items: start; }
  .bench-item, .bench-jobs { border: 1px solid var(--line); border-radius: 8px; padding: .7rem .9rem; }
  .bench-title { display: flex; gap: .6rem; align-items: center; }
  .bench-title .db-icon { width: 48px; height: 48px; image-rendering: pixelated; }
  p.tags { display: flex; flex-wrap: wrap; gap: .3rem; margin: .3rem 0 0; }
  .tag { font-size: .75rem; padding: .05rem .55rem; border-radius: 999px; background: var(--soft);
    color: var(--heading); white-space: nowrap; }
  ul.bonus-list, ul.bench-cards, ul.spend { list-style: none; margin: 0; padding: 0; }
  ul.bonus-list li { display: grid; grid-template-columns: 1fr auto; gap: .1rem .5rem; padding: .35rem 0;
    border-top: 1px solid var(--line); }
  ul.bonus-list .meter { grid-column: 1 / -1; }
  .refined { color: var(--muted); font-size: .85em; white-space: nowrap; }
  ul.bench-cards li { padding: .25rem 0; border-top: 1px solid var(--line); }
  .tiles { display: grid; gap: .4rem; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
    margin-bottom: .6rem; }
  .tiles label { margin: 0; }
  form.job { display: flex; flex-wrap: wrap; gap: .5rem; align-items: center; }
  form.job > label, form.job > select, form.job > table { flex-basis: 100%; margin: 0; }
  form.job label.check { display: flex; gap: .4rem; align-items: center; font-weight: 400; }
  form.job input[type=checkbox] { width: auto; }
  table.review { border-collapse: collapse; background: var(--raised); border-radius: 8px; }
  table.review th, table.review td { padding: .3rem .6rem; vertical-align: top; text-align: left; }
  table.review th { color: var(--muted); font-weight: 400; white-space: nowrap; }
  .tab-strip { grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); }
  .tab-strip label { justify-content: center; }
  .tab-strip.equip-strip { grid-template-columns: 1fr 1fr; }
  .doll { display: grid; grid-template-columns: auto 140px auto; gap: .5rem; align-items: center;
    justify-content: center; }
  .doll ul { display: grid; gap: .35rem; }
  .doll .look { float: none; margin: 0; }
  .doll label, .doll .slot { width: 3rem; height: 3rem; margin: 0; padding: 0; justify-content: center;
    display: flex; align-items: center; border: 1px solid var(--line); border-radius: 8px; }
  .doll .slot { border-style: dashed; color: var(--muted); }
  .gear-totals { margin-top: 1rem; }
  ul.totals { list-style: none; margin: 0 0 .6rem; padding: 0; columns: 15rem; }
  @media (max-width: 1000px) { .bench, .bench-cols { grid-template-columns: 1fr; } }
`;

// The paper doll's slots (rAthena's EQP_ bits), down its left side and then its right, around the character as the
// game's equipment window places them.
const DOLL_SIDES = [[0x100, 0x200, 0x1, 0x2, 0x8], [0x4, 0x10, 0x20, 0x40, 0x80]];
// The same for its shadow gear tab.
const SHADOW_SIDES = [[0x20000, 0x40000, 0x10000], [0x80000, 0x100000, 0x200000]];
const BOTH_HANDS = 0x22;

// Keeps the List or Paper doll view and the doll's tab picked across the page's reloads, which every job sends: the
// server never sees the switches. Without scripts the page opens on the list.
const EQUIP_VIEW_SCRIPT = `(() => {
  for (const [key, ids] of [["equipView", ["equip-list", "equip-doll"]], ["dollView", ["doll-gear", "doll-shadow"]]]) {
    if (localStorage.getItem(key) === ids[1]) document.getElementById(ids[1]).checked = true;
    for (const id of ids) document.getElementById(id).addEventListener("change", () => localStorage.setItem(key, id));
  }
})();`;

// Ammunition and costumes (rAthena's EQP_ bits), which the Artisan's menu leaves out.
const NOT_CRAFTED = 0x8000 | 0x400 | 0x800 | 0x1000 | 0x2000;

/** The gear, tier and catalyst the bonus table shows: an item ID, "offering" for the offering of zeny, or null. `second`
 * is the item ID of the catalyst used with it. */
export interface CraftingPick {
  pool: number;
  tier: number;
  catalyst: number | "offering" | null;
  second: number | null;
}

const percent = (share: number) => `${(share * 100).toFixed(1)}%`;

const itemName = (db: Database, id: number) => db.item.get(id)?.name ?? `item ${id}`;

/** "a" or "an" before `name`. */
const article = (name: string) => (/^[aeiou]/i.test(name) ? "an" : "a");

/** The material pouch, folded until opened: each material with how many the account has, and where on request;
 * catalysts only once it has some. */
function materialsCard(data: CraftingData, db: Database, holdings: ItemHolding[] | null) {
  if (!holdings) {
    return html`<div class="card"><h2>Material pouch</h2><p class="muted"><a href="/login">Sign in</a> to see how many
      shards, catalysts, stones and Essences you have, and where.</p></div>`;
  }
  const held = (id: number) => holdings.filter((holding) => holding.itemId === id);
  const total = (id: number) => held(id).reduce((sum, holding) => sum + holding.amount, 0);
  const items = materialIds(data).filter((id) => total(id) > 0 || !data.catalysts.some(([catalyst]) => catalyst === id))
    .flatMap((id) => db.item.get(id) ?? []);
  return html`<div class="card"><h2>Material pouch</h2>
    <details><summary>Your shards, Essences, stones and catalysts</summary>
    ${materialGroups(data).map(([title, ids]) => {
      const shown = items.filter((item) => ids.includes(item.id));
      return shown.length ? html`<h3>${title}</h3><ul class="pouch">${shown.map((item) => html`<li>${itemIcon(item)}
        <span>${item.name}</span><strong>${count(total(item.id))}</strong></li>`)}</ul>` : "";
    })}
    <details><summary>Where they are</summary>
    <p class="muted">Counts are as the game last saved them. Catalysts show once you have one.</p>
    <table class="data"><thead><tr><th></th><th>Material</th><th>You have</th><th>Where</th></tr></thead>
      <tbody>${items.map((item) => html`<tr><td class="pic">${itemIcon(item)}</td><td>${itemLink(item)}</td>
        <td>${total(item.id) ? count(total(item.id)) : html`<span class="muted">None</span>`}</td>
        <td>${holdingPlaces(held(item.id))}</td></tr>`)}</tbody></table></details></details></div>`;
}

/** Where each refining material comes from and about how many an hour of ordinary kills gives, by area. */
function supplyCard(db: Database) {
  const rows = savedMaterials().filter((row) => row.needPerHour > 0);
  const items = [...new Set(rows.map((row) => row.item))];
  const bands = BANDS.filter((band) => rows.some((row) => row.band === band.key));
  return html`<div class="card"><h2>Where refining materials come from</h2>
    <p>Monsters that give experience drop Warding Seals and the Tempering Stones up to the one for their level, or all
      five once you've beaten the Valkyrie Queen. The monsters of Emberfall and every area after it drop their own
      area's stone too. The table estimates how many an hour of fighting each area's ordinary monsters gives a character
      with typical gear for it, without any Item Find. Act instance chests can also hold Warding Seals, the act's own
      stone and the one below it. Mini-bosses and MVPs drop Warding Seals and those areas' stones far more often, and
      elites drop more Warding Seals.</p>
    <p>The Refiners, the Artisan and this page's Trade tab sell any of them for Shard Dust, and buy your spares for half
      the price, rounded down.</p>
    <table class="data"><thead><tr><th></th><th>Material</th>${bands.map((band) => html`<th>${band.name}</th>`)}
      <th>Refiner's price</th></tr></thead><tbody>
      ${items.map((id) => {
        const item = db.item.get(id);
        const own = rows.filter((row) => row.item === id);
        return item ? html`<tr><td class="pic">${itemIcon(item)}</td><td>${itemLink(item)}</td>
          ${bands.map((band) => html`<td>${own.find((row) => row.band === band.key)?.incomePerHour.toFixed(1)
            ?? "—"}</td>`)}
          <td>${own[0].dust} dust</td></tr>` : "";
      })}</tbody></table></div>`;
}

const tierText = (data: CraftingData, tier: number) => {
  if (tier > 4) {
    const [from, to] = [data.tierLevels[tier - 5], data.tierLevels[tier - 4]];
    return `Tier ${tier}: needs level ${to === undefined ? `${from} or more` : `${from} to ${to - 1}`}`;
  }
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

/** The bonuses a kind of gear rolls at a tier, with one or two catalysts' effect on the odds when they're picked, for
 * the Arsenal's character, which the form keeps, or for any class. */
function bonusesCard(data: CraftingData, db: Database, pick: CraftingPick, character: AccountCharacter | null) {
  const at = (id: number | "offering" | null) => data.catalysts.findIndex(([item]) => item === id);
  const [first, second] = [at(pick.catalyst), at(pick.second)];
  const group = pick.catalyst === "offering" ? second < 0 ? data.offering.options : null
    : first < 0 ? [] : catalystGroup(data, first, second);
  const thirds = second < 0 ? 1 : catalystThirds(first, second);
  const { families, options } = poolShares(data, pick.pool, group ?? [], thirds, character?.classId ?? null);
  // A Skill Catalyst's group (#183) rolls only the character's class line's options, so which of them it rolls, and
  // how likely each is, depend on the class: the tables leave its odds out for a visitor.
  const classed = !character && !!group?.length && group.every((id) => data.skillOptions[id]);
  const named = (id: number) => db.item.get(id)?.name ?? "catalyst";
  const catalyst = pick.catalyst === null ? null : pick.catalyst === "offering" ? "the offering"
    : second < 0 ? `the ${named(pick.catalyst)}` : first === second ? `two ${named(pick.catalyst)}s`
    : `the ${named(pick.catalyst)} and the ${named(pick.second!)}`;
  const chance = thirds === 2 ? "two new bonuses in three" : "one new bonus in three";
  const used = second < 0 ? "it's used up" : "they're used up";
  const option = (value: string | number, label: string, selected: boolean) =>
    html`<option value="${value}"${selected ? " selected" : ""}>${label}</option>`;
  return html`<section id="bonuses"><h2 class="visually-hidden">Bonuses by gear</h2>
    <p>The bonuses each kind of gear rolls, and how likely each is as an item's first bonus. A base item's tier sets
      the ranges: gear that needs level ${data.tierLevels[1]} or more is tier 6, gear that needs level
      ${data.tierLevels[0]} or more is tier 5, and other gear's shop price sets its tier from 1 to 4. The character's
      level caps the tier that bonuses roll at: ${data.rollLevels.map((top, i) => `tier ${i + 1} up to level ${top}`)
        .join(", ")}, and tier 6 above that. Monsters' drops roll in the drop range; shards roll from its middle to a
      quarter past its top. Later bonuses roll the same way among the ones the item doesn't have yet.${character
        ? ` The chances are for ${character.name}, ${article(jobName(character.classId))} ${jobName(character.classId)}.`
        : ""}</p>
    <form class="picker" method="get" action="/crafting#more"><input type="hidden" name="tab" value="bonuses">
      ${character ? html`<input type="hidden" name="char" value="${character.charId}">` : ""}
      <div><label for="pool">Gear</label><select id="pool" name="pool">${POOLS.map((name, pool) =>
        option(pool, name, pool === pick.pool))}</select></div>
      <div><label for="tier">Tier</label><select id="tier" name="tier">${[1, 2, 3, 4, 5, 6].map((tier) =>
        option(tier, tierText(data, tier), tier === pick.tier))}</select></div>
      <div><label for="catalyst">Catalyst</label><select id="catalyst" name="catalyst">
        ${option("", "None", pick.catalyst === null)}
        ${data.catalysts.map(([id]) => option(id, db.item.get(id)?.name ?? `Item ${id}`, id === pick.catalyst))}
        ${option("offering", "An offering of zeny", pick.catalyst === "offering")}
      </select></div>
      <div><label for="second">Second catalyst</label><select id="second" name="second">
        ${option("", "None", pick.second === null)}
        ${option("same", "Another of the same", pick.second !== null && first === second)}
        ${data.catalysts.slice(ELEMENTS, ELEMENTS + 10).map(([id]) => option(id, db.item.get(id)?.name ?? `Item ${id}`,
          id === pick.second && first !== second))}
      </select></div>
      <div><button type="submit">Show</button></div>
    </form>
    ${catalyst === null ? "" : !group
      ? html`<p class="error">Those two don't go together. A second catalyst has to be another of the same, or an
          element's with a Skill Catalyst.</p>`
      : options.length && classed
      ? html`<p>With ${catalyst}, ${chance} ${thirds === 2 ? "are" : "is"} for one of your class line's
          skills${second < 0 || thirds === 2 ? "" : " of that element"}, and ${used} whatever the bonus turns out to be.
          Which bonuses you can get depends on your class, so sign in to see the odds.</p>`
      : options.length
      ? html`<p>With ${catalyst}, ${chance} ${thirds === 2 ? "come" : "comes"} from ${second < 0 ? "its" : "their"} group,
          and ${used} whatever the bonus turns out to be.${pick.catalyst === "offering"
            ? ` At tier ${pick.tier} the offering costs ${count(data.offering.prices[pick.tier - 1])} zeny.` : ""}</p>
        <table class="data"><thead><tr><th>${second < 0 ? "Its" : "Their"} group's bonuses on this gear, at shard values</th><th>Chance</th><th>With
          ${catalyst}</th></tr></thead>
          <tbody>${options.map((entry) => html`<tr>
            <td>${optionText(db, entry.option, rangeText(craftedRange(entry.family, pick.tier)))}</td>
            <td>${percent(entry.share)}</td>${changed(entry.share, entry.withCatalyst)}</tr>`)}</tbody></table>`
      : html`<p class="error">This gear can't roll a bonus from ${catalyst}${character ? ` for ${character.name}` : ""}, so
          the Artisan won't offer it.</p>`}
    <table class="data"><thead><tr><th>Bonus</th><th>Chance</th>${options.length && !classed
        ? html`<th>With ${catalyst}</th>` : ""}<th>Drop range</th><th>From shards</th></tr></thead>
      <tbody>${families.map(({ family, share, withCatalyst }) => html`<tr>
        <td>${family.name}${family.skill ? html` <span class="muted">(your class line's skills only)</span>`
          : family.exclusive ? html` <span class="muted">(one per item)</span>` : ""}</td>
        <td>${percent(share)}</td>${options.length && !classed ? changed(share, withCatalyst) : ""}
        ${rangeCell(family, pick.tier, dropRange(family, pick.tier))}
        ${rangeCell(family, pick.tier, craftedRange(family, pick.tier))}
      </tr>`)}</tbody></table></section>`;
}

/** What re-forging depends on beside the item: whether the character has opened the third-class areas (the Valkyrie
 * Queen's quest), and the account's best gear step by kind of slot (gearKind). */
export interface ForgeState { opened: boolean; best: number[] }

/**
 * The chosen character's arsenal: the account's characters to pick from (`characters`), what `character` wears and its
 * latest shard trades and refines (`requests`).
 */
export interface ArsenalView {
  characters: AccountCharacter[];
  character: AccountCharacter | null;
  inventory: ItemStack[];
  requests: WebRequest[];
  /** How many times in a row refining each worn item, by unique ID, has failed. */
  fails: Map<string, number>;
  forge: ForgeState;
  /** The account's Marks. */
  marks: number;
  /** The account's rank for each unique (#UniqueRank). */
  ranks: number[];
  /** The site's character pictures, for the paper doll. */
  looks: LooksData;
  /** The pick of three waiting for the character's choice, or null. */
  offer: CraftOffer | null;
}

const pickQuery = (pick: CraftingPick) =>
  `pool=${pick.pool}&tier=${pick.tier}${pick.catalyst === null ? "" : `&catalyst=${pick.catalyst}`}${
    pick.second === null ? "" : `&second=${pick.second === pick.catalyst ? "same" : pick.second}`}`;

/** The refine level's chance as the Refiner rolls a first try. */
const refineOdds = (data: CraftingData, level: number) =>
  level <= data.refine.safe ? "Always" : `${data.refine.chance[level]}%`;

/** Which worn item the workbench opens on (its equip slot bits), which of its jobs, and which tab under it shows:
 * the page's gear, job and tab query, each falling back to the first. */
export interface BenchView {
  gear: number | null;
  job: string | null;
  tab: string | null;
}

/** A link back to a worn item's job on the workbench. */
const benchLink = (charId: number, stack: ItemStack, job: string) =>
  `/crafting?char=${charId}&gear=${stack.equip}&job=${job}#arsenal`;

const rarity = (held: number) => (held === 0 ? "Normal" : held <= 2 ? "Magic" : "Rare");

/** How close a worn item's bonuses come, on average, to the best a shard rolls them (GearReview), as a word; null when
 * no bonus has a best to compare with. */
export function bonusQuality(review: GearReview) {
  const rated = review.bonuses.flatMap(({ value, best }) => (best ? [Math.min(1, value / best)] : []));
  if (!rated.length) return null;
  const share = rated.reduce((sum, part) => sum + part, 0) / rated.length;
  return share >= 0.9 ? "Excellent" : share >= 0.7 ? "Good" : share >= 0.4 ? "Fair" : "Low";
}

/** A worn item's name with its refine and the band it was re-forged to. */
export const wornName = (db: Database, stack: ItemStack) =>
  `${stack.refine ? `+${stack.refine} ` : ""}${itemName(db, stack.itemId)}${stack.step
    ? ` (${gearStepName(stack.step)})` : ""}`;

/** What raises a worn item's bonuses: refining, re-forging and the account's rank for it, those it has. Refining and
 * re-forging do nothing for a set piece that isn't shadow gear (`refines` false). The British list format leaves
 * out the comma before "and", as the rest of the site does. */
const gainSource = ({ refine, step }: ItemStack, refines: boolean, rank: number) =>
  new Intl.ListFormat("en-GB").format([refines && refine ? "refining" : "", refines && step ? "re-forging" : "",
    rank ? `rank ${rank}` : ""].filter(Boolean));

/** What `source` adds to an amount, after it, such as "(+3 from refining)" or "(+32% from refining)"; nothing when it
 * adds none. */
const refineShare = (gain: number, percent: boolean, source: string) =>
  gain ? html` <span class="refined">(${gain > 0 ? "+" : ""}${gain}${percent ? "%" : ""} from ${source})</span>` : "";

/** A rolled option's text at its refined value, with what refining adds. */
function optionLine(data: CraftingData, db: Database, review: GearReview, option: number, value: number,
  source: string) {
  const refined = refinedOption(data, review.rolledScale, option, value);
  return html`${optionText(db, option, refined)}${refineShare(refined - value,
    db.options[option]?.includes("%d%%") ?? false, source)}`;
}

/** An own effect's text (ownEffects), each amount refining raises shown refined with what refining adds. */
const effectLine = ({ when, parts }: GearEffect, source: string) => [when, ...parts.map((part) =>
  typeof part === "string" ? part : html`${amountText(part)}${refineShare(part.gain, part.percent, source)}`)];

/** A worn item's own effects, and its cards', which go by the item's refine. */
const stackEffects = (data: CraftingData, db: Database, stack: ItemStack, scale: number, wearer: Wearer) =>
  [db.item.get(stack.itemId)].flatMap((item) => item ? ownEffects(data, item, scale, stack.refine, wearer) : []);
const cardEffects = (data: CraftingData, card: DbItem, stack: ItemStack, wearer: Wearer) =>
  ownEffects(data, card, 0, stack.refine, wearer);

/** Everything the worn gear gives, added up: its rolled bonuses, its own effects and its cards', and under those what
 * can't be added up, with the piece it's from. */
function totalsPane(data: CraftingData, db: Database, worn: ItemStack[], reviews: GearReview[], wearer: Wearer) {
  const { totals, others } = gearTotals(worn.flatMap((stack, i) => {
    const { bonuses, corruption, rolledScale, scale } = reviews[i];
    const rolled = [...bonuses.map(({ option, value }) => [option, value]), ...corruption ? [corruption] : []];
    return [
      ...rolled.map(([option, value]) => ({ when: "", on: true,
        parts: [optionText(db, option, refinedOption(data, rolledScale, option, value))] })),
      ...stackEffects(data, db, stack, scale, wearer),
      ...slotCards(stack).flatMap((id) => db.item.get(id) ?? [])
        .flatMap((card) => cardEffects(data, card, stack, wearer)),
    ].map((effect): [string, GearEffect] => [itemName(db, stack.itemId), effect]);
  }));
  return totals.length + others.length ? html`<details class="gear-totals"><summary>Bonuses from everything you're
    wearing, added up</summary><p class="muted">Each piece's bonuses at their refined values, plus its cards' and any set
      bonuses. Effects that can't be added up, such as chances, are listed at the end with the piece they come from. The
      gear's own ATK, MATK and DEF aren't included.</p>
    <ul class="totals">${totals.map((text) => html`<li>${text}</li>`)}</ul>
    <ul class="bonus-list">${others.map(([from, text]) => html`<li><span>${text} <span class="muted">(${from})</span>
      </span></li>`)}</ul></details>` : "";
}

/** The workbench's item column: a worn item's tags, its bonuses against the best a shard rolls (refined, with what
 * refining adds), its own effects, its cards and facts. */
function itemPane(data: CraftingData, db: Database, stack: ItemStack, review: GearReview, wearer: Wearer) {
  const item = db.item.get(stack.itemId);
  const quality = bonusQuality(review);
  const tier = review.rolls === review.tier ? `Tier ${review.tier}`
    : `Tier ${review.tier} (rolls as tier ${review.rolls})`;
  const tags = [review.fixed ? "Set power" : tier, slotName(stack.equip),
    review.fixed ? null : rarity(review.bonuses.length), stack.step ? gearStepName(stack.step) : null,
    review.rank ? `Rank ${review.rank}` : null].filter(Boolean);
  const cards = slotCards(stack).flatMap((id) => db.item.get(id) ?? []);
  const slots = item?.slots ?? 0;
  const effects = stackEffects(data, db, stack, review.scale, wearer);
  const refines = !growsByRankAlone(originalOf(data, stack.itemId), item?.type ?? "");
  const source = gainSource(stack, refines, review.rank);
  return html`<section class="bench-item">
    <div class="bench-title">${item ? itemIcon(item) : ""}<div><h3>${stack.refine ? `+${stack.refine} ` : ""}${item
      ? itemLink(item) : `Item ${stack.itemId}`}</h3>
      <p class="tags">${tags.map((tag) => html`<span class="tag">${tag}</span>`)}</p></div></div>
    <div class="row"><h4>Rolled and fused bonuses</h4>${quality ? html`<span class="tag">Bonus quality: ${
      quality}</span>` : ""}
    </div>
    ${review.bonuses.length || review.corruption ? html`<ul class="bonus-list">${review.bonuses.map(({ option, value,
      best }, i) => html`<li><span>${optionLine(data, db, review, option, value, source)}${i === stack.moved
        ? html` <span class="muted">(moved in)</span>` : ""}</span>${best === null ? ""
        : html`<span class="muted">${review.unique ? "Rolled " : ""}${count(value)}${value > best
          ? `, past the usual best of ${count(best)}` : ` of up to ${count(best)}`}</span>${
          meter(value, best, `${count(value)}, where a shard can roll up to ${count(best)}`)}`}</li>`)}
      ${review.corruption ? html`<li class="down">${optionLine(data, db, review, ...review.corruption,
        source)}</li>` : ""}</ul>`
      : html`<p class="muted">No rolled or fused bonuses.</p>`}
    ${effects.length ? html`<h4>Built-in effects</h4><ul class="bonus-list">${effects.map((effect) =>
      html`<li><span${effect.on ? "" : raw(' class="muted"')}>${effectLine(effect, source)}${effect.on ? ""
        : " (not yet)"}</span></li>`)}</ul>` : ""}
    ${slots ? html`<h4>Card slots (${cards.length} of ${slots})</h4><ul class="bench-cards">${cards.map((card) =>
      html`<li>${itemIcon(card)} ${itemLink(card)} <span class="muted">${cardEffects(data, card, stack, wearer)
        .map((effect) => `${effectText(effect)}${effect.on ? "" : " (not yet)"}`).join(", ")}</span></li>`)}${Array.from({ length: Math.max(0, slots - cards.length) },
      () => html`<li class="muted">Empty slot</li>`)}</ul>` : ""}
    ${facts([["Refine bonus", refineGain(data, db, stack.itemId, stack.refine)],
      ["Refine limit", item?.refineable ? `+${data.refine.chance.length - 1}` : "Can't be refined"],
      ["Weight", item ? count(item.weight) : undefined]])}
  </section>`;
}

/** One material a job takes: its icon and `name`, and the account's count before and after, or that it's short. */
function spend(db: Database, id: number, n: number, have: number, name = itemName(db, id)) {
  const item = db.item.get(id);
  return html`<li>${item ? itemIcon(item) : ""} ${name} ×${n} ${have < n
    ? html`<span class="down">(you have ${count(have)})</span>`
    : html`<span class="muted">(${count(have)} → ${count(have - n)})</span>`}</li>`;
}

/** A job's review: each row's name and what it says. */
const reviewTable = (rows: [string, unknown][]) => html`<table class="review"><tbody>${rows.map(([name, value]) =>
  html`<tr><th scope="row">${name}</th><td>${value}</td></tr>`)}</tbody></table>`;

/** The stones and zeny a refine try takes, as text. */
function refineCost(data: CraftingData, db: Database, { stones, zeny }: { stones: number[]; zeny: number }) {
  const parts = stones.flatMap((n, tier) => {
    const stone = itemName(db, tierStones(data, tier)[0]);
    return n ? [n === 1 ? `a ${stone}` : `${n} ${stone}s`] : [];
  });
  return `${parts.join(", ")} and ${count(zeny)} zeny`;
}

/** The hidden fields that name a worn item for a refine: its character, slots, item, level and unique ID. */
const refineFields = (charId: number, stack: ItemStack) => html`<input type="hidden" name="char" value="${charId}">
  <input type="hidden" name="slots" value="${stack.equip}"><input type="hidden" name="item" value="${stack.itemId}">
  <input type="hidden" name="level" value="${stack.refine}"><input type="hidden" name="uid" value="${stack.uniqueId}">`;

/** Any stone of a tier, as text: past +10 the third-class areas' stones all do. */
function stoneNames(data: CraftingData, db: Database, tier: number) {
  const names = tierStones(data, tier).map((id) => itemName(db, id));
  const others = names.slice(0, -1).map((name) => name.replace(/ Tempering Stone$/, ""));
  return `${others.length ? `${others.join(", ")} or ` : ""}${names.at(-1)}`;
}

/** The refine job: one level's review, with a Warding Seal to use when a failure would cost a level, and a button to
 * the safe level in one go when it's two or more short of it. `one` is the one-level try, after `fails` failures in a
 * row. `have` counts the account's stones and seals. */
function refineJob(data: CraftingData, db: Database, stack: ItemStack, charId: number, have: (id: number) => number,
  one: NonNullable<ReturnType<typeof refineTry>>, fails: number) {
  const go = refineTry(data, stack.refine, true);
  const seal = itemName(db, data.materials.seal);
  const gain = `Its refine bonus becomes ${refineGain(data, db, stack.itemId, one.to)}.`;
  const seals = have(data.materials.seal);
  const drops = one.chance < 100 && one.failsTo < stack.refine;
  const stones = one.stones.flatMap((n, tier) => {
    const ids = tierStones(data, tier);
    return n ? [spend(db, ids[0], n, ids.reduce((sum, id) => sum + have(id), 0), stoneNames(data, db, tier))] : [];
  });
  const odds = one.chance === 100 ? "Always works" : `${one.chance}%`;
  return html`<form method="post" action="/crafting/refine" class="job">${refineFields(charId, stack)}
    ${reviewTable([["Target", wornName(db, stack)], ["Takes", html`<ul class="spend">${stones}</ul>`],
      ["Zeny", `${count(one.zeny)} zeny`],
      ["Chance", fails && one.chance < 100 ? `${odds}, including ${data.refine.pity * fails}% for failing its last ${
        fails === 1 ? "try" : `${fails} tries`}` : odds],
      ["If it works", `It goes to +${one.to}. ${gain}`],
      ...one.chance === 100 ? [] : [["If it fails", `${drops ? `It falls to +${one.failsTo}. With a ${seal} it stays
        +${stack.refine} and the seal is used up.` : `It stays +${stack.refine}.`}${stack.uniqueId === "0" ? ""
        : ` Its next try's chance goes up by ${data.refine.pity}%.`}`] as [string, unknown]]])}
    ${drops ? html`<label class="check"><input type="checkbox" name="seal" value="1"${
      seals && one.to > 10 ? " checked" : ""}> Use a ${seal} if it fails <span class="muted">(you have
      ${count(seals)})</span></label>` : ""}
    <button type="submit">Refine to +${one.to}</button>
    ${go ? html`<button type="submit" name="go" value="1">To +${go.to} in one go</button>
      <span class="muted">${refineCost(data, db, go)}</span>` : ""}</form>`;
}

/** The re-forge job: the step the worn item goes to, its price and what changes, with a button when the character's
 * level and the Valkyrie Queen's defeat (`opened`) allow it. */
function reforgeJob(db: Database, stack: ItemStack, character: AccountCharacter, have: (id: number) => number,
  review: ReforgeReview, opened: boolean) {
  const { to, stones, half, stats, own, bonuses, level } = review;
  const blocked = !opened ? `${character.name} has to beat the Valkyrie Queen in Act 5 first.`
    : character.baseLevel < to.level ? `${to.name} gear takes base level ${to.level}, and ${character.name} is at `
      + `level ${character.baseLevel}.` : "";
  return html`<form method="post" action="/crafting/reforge" class="job"><input type="hidden" name="char"
      value="${character.charId}"><input type="hidden" name="slots" value="${stack.equip}"><input type="hidden"
      name="item" value="${stack.itemId}"><input type="hidden" name="uid" value="${stack.uniqueId}"><input type="hidden"
      name="step" value="${to.step}"><input type="hidden" name="stones" value="${stones}">
    ${reviewTable([["Target", wornName(db, stack)],
      ["Takes", html`<ul class="spend">${spend(db, to.stone, stones, have(to.stone))}</ul>${half ? html`<span
        class="muted">Half price, since your account has already taken gear for this slot that far.</span>` : ""}`],
      ["Zeny", "None"], ["Chance", "Always works"],
      ["Base stats", `ATK, MATK and DEF go from +${stats[0]}% to +${stats[1]}%`],
      ...own ? [["Own bonuses", `Go from ${own[0]}% to ${own[1]}% of their normal values, on top of refining`] as
        [string, unknown]] : [],
      ...bonuses.length ? [["Bonuses", html`<ul class="spend">${bonuses.map(([option, from, value]) => html`<li>${
        optionText(db, option, value)}${value === from ? "" : html` <span class="muted">(currently ${count(from)})</span>`}
        </li>`)}</ul>`] as [string, unknown]] : [],
      ["Keeps", "Its refine level, cards and bonuses"], ["To wear it", `Base level ${level}`]])}
    ${blocked ? html`<p class="down">${blocked}</p>` : ""}
    <button type="submit"${blocked || have(to.stone) < stones ? raw(" disabled") : ""}>Re-forge to ${to.name}</button>
    </form>`;
}

/** A moved bonus to send: which place in the worn `stack` takes which bonus of a carried item. */
export interface FusePick { stack: ItemStack; to: FusePlace; source: FuseSource; bonus: [number, number] }

/** A bonus to move, as the form's choices name it: the carried item, the bonus and all the item's bonuses. */
export const fuseValue = (source: FuseSource, option: number) =>
  `${source.stack.itemId},${option},${entryBonuses(source.stack)}`;

/** The hidden fields that name the worn item a bonus goes into: its character, slots, item, unique ID and bonuses. */
const fuseFields = (charId: number, stack: ItemStack) => html`<input type="hidden" name="char" value="${charId}">
  <input type="hidden" name="slots" value="${stack.equip}"><input type="hidden" name="item" value="${stack.itemId}">
  <input type="hidden" name="uid" value="${stack.uniqueId}"><input type="hidden" name="options"
  value="${stack.options.flat().join(",")}">`;

/** The job that moves a bonus in: the bonuses carried gear could give the item, and where one goes when there's a
 * choice. */
function fuseJob(data: CraftingData, db: Database, stack: ItemStack, character: AccountCharacter,
  have: (id: number) => number, { endgame, price, dust, places, sources }: FuseChoices) {
  const id = `fuse-${stack.equip}`;
  const about = endgame ? "It has room for a bonus of your choosing, and for a second at +20."
    : "It can trade one of its bonuses for one of your choosing, and holds one moved bonus at a time.";
  if (!sources.length) {
    return html`<p>${about} The Artisan takes it from a
      rolled piece in ${character.name}'s bag that goes in the same slot.</p><p class="muted">Nothing
      ${character.name} carries fits: it takes an identified monster drop that has at least 1 bonus and isn't
      refined, re-forged, carded${endgame ? "" : ", corrupted"} or marked as a favorite.</p>`;
  }
  return html`<form method="post" action="/crafting/fuse" class="job">${fuseFields(character.charId, stack)}
    <p>${about}</p>
    <label for="${id}">Bonus to move in</label><select id="${id}" name="bonus">${sources.map((source) =>
      html`<optgroup label="${itemName(db, source.stack.itemId)}">${source.bonuses.map(([option, value]) =>
        html`<option value="${fuseValue(source, option)}">${optionText(db, option, value)}</option>`)}</optgroup>`)}
    </select>
    ${places.length > 1 ? html`<label for="${id}-to">${endgame ? "Fusion slot" : "Bonus to replace"}</label>
      <select id="${id}-to" name="to">${places.map(({ place, held }) => html`<option value="${place}"${held ? ""
        : raw(" selected")}>${held ? `Replace ${optionText(db, ...held)}` : "The empty one"}</option>`)}</select>`
      : html`<input type="hidden" name="to" value="${places[0].place}">`}
    ${reviewTable([["Target", wornName(db, stack)], ["Takes", html`The piece the bonus comes from${dust
      ? html`<ul class="spend">${spend(db, data.materials.dust, dust, have(data.materials.dust))}</ul>` : ""}`],
      ["Zeny", `${count(price)} zeny`], ["Chance", "Always works"],
      ["Outcome", places.length === 1 && places[0].held ? `The bonus replaces ${optionText(db, ...places[0].held)}.`
        : endgame ? "The bonus goes into the unique. Refining doesn't raise it."
          : "The bonus replaces the one you pick."]])}
    <button type="submit"${have(data.materials.dust) < dust ? raw(" disabled") : ""}>Move it</button></form>`;
}

/** The page that asks before a bonus moves, which destroys the carried item `pick` takes it from. */
export function fuseConfirmPage(db: Database, character: AccountCharacter, pick: FusePick,
  { price, dust }: FuseChoices) {
  const { stack, to: { place, held }, source, bonus } = pick;
  return html`<div class="card"><h2>Move it into the ${itemName(db, stack.itemId)}?</h2>
    <p>${optionText(db, ...bonus)} goes into ${character.name}'s ${itemName(db, stack.itemId)} for ${count(price)}
      zeny${dust ? ` and ${count(dust)} Shard Dust` : ""}${held
        ? `, replacing ${optionText(db, ...held)}` : ""}. The piece it comes from is gone for good:</p>
    <ul><li>${itemName(db, source.stack.itemId)} (${source.stack.options.map(([option, value]) =>
      optionText(db, option, value)).join(", ")})</li></ul>
    <form method="post" action="/crafting/fuse" class="actions">${fuseFields(character.charId, stack)}
      <input type="hidden" name="bonus" value="${fuseValue(source, bonus[0])}"><input type="hidden" name="to"
      value="${place}"><input type="hidden" name="confirm" value="1">
      <button type="submit">Move it</button>
      <a href="${benchLink(character.charId, stack, "fuse")}">Never mind</a></form></div>`;
}

/** The hidden fields for a card pull: the worn item's character, slots, item and unique ID, and the quick fee shown,
 * which also fixes the safe one. */
const pullFields = (charId: number, stack: ItemStack, quick: number) => html`<input type="hidden" name="char"
  value="${charId}"><input type="hidden" name="slots" value="${stack.equip}"><input type="hidden" name="item"
  value="${stack.itemId}"><input type="hidden" name="uid" value="${stack.uniqueId}"><input type="hidden" name="quick"
  value="${quick}">`;

/** The card pull job: what each pull costs and risks at the character's level, and a button for each. */
function pullJob(data: CraftingData, db: Database, stack: ItemStack, character: AccountCharacter,
  cost: NonNullable<ReturnType<typeof pullCost>>) {
  return html`<form method="post" action="/crafting/pull" class="job">
    ${pullFields(character.charId, stack, cost.quick)}
    ${reviewTable([["Target", wornName(db, stack)], ["Cards", slotCards(stack).map((card) => itemName(db, card))
      .join(", ")], ["Safe pull", `${count(cost.safe)} zeny, always works`], ["Quick pull", `${count(cost.quick)} zeny.
      ${data.pull.crumble}% of the time the cards crumble.`]])}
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

/** What a shard does to a worn item, for its review. */
export function shardOutcome(data: CraftingData, shard: number, review: GearReview) {
  const [awakening, growth, ascension, turmoil, radiant, corruption] = data.materials.shards;
  const held = review.bonuses.length;
  if (shard === awakening) return "Adds the item's first bonus.";
  if (shard === growth) return "Adds a second bonus.";
  if (shard === ascension) return `Adds a ${held === 2 ? "third" : "fourth"} bonus.`;
  if (shard === turmoil) return "Takes away one bonus at random and adds a new one. A locked bonus stays.";
  if (shard === radiant) {
    return review.unique ? "Rerolls its bonuses within their ranges."
      : "Rerolls the value of every bonus but keeps the bonuses themselves. A locked bonus keeps its value.";
  }
  if (shard === corruption) {
    return "It might come out stronger than any shard could make it, come out cursed, or not change at all. "
      + "Whatever happens, no shard or Essence will ever change it again.";
  }
  return "Opens another card slot.";
}

/** A catalyst choice as its menu shows it: the catalysts, their chance and how many bonuses it's spread over. */
function catalystText(data: CraftingData, db: Database, choice: CatalystChoice, have: (id: number) => number) {
  const [first, second = -1] = choice.catalysts;
  const name = (i: number) => itemName(db, data.catalysts[i][0]);
  const thirds = catalystThirds(first, second);
  return `${second < 0 ? `${name(first)} (you have ${count(have(data.catalysts[first][0]))})`
    : first === second ? `2 ${name(first)}s` : `${name(first)} and ${name(second)}`}: ${thirds} in 3 chance, ${
    choice.options} possible ${choice.options === 1 ? "bonus" : "bonuses"}`;
}

/** The pick of three waiting for `character`'s choice, with a button for each bonus and one for none. */
function offerCard(db: Database, character: AccountCharacter, offer: CraftOffer) {
  const name = itemName(db, offer.item);
  return html`<form method="post" action="/crafting/keep" class="card" id="offer"><h2>Choose a bonus</h2>
    <p>The Artisan found these for ${character.name}'s ${name}. One of them can go in${offer.lost
      ? html`, in place of <strong>${optionText(db, ...offer.lost)}</strong>` : ""}. To add one, wear the ${name} with
      its bonuses unchanged. Until you've chosen, you can't use another shard, set an Essence, move a bonus, attune or
      re-forge.</p>
    <input type="hidden" name="char" value="${character.charId}"><input type="hidden" name="bonuses"
      value="${offer.bonuses.flat().join(",")}">
    <p class="actions">${offer.bonuses.map(([option, value], i) => html`<button type="submit" name="pick"
      value="${i + 1}">${optionText(db, option, value)}</button> `)}<button type="submit" name="pick" value="0">None of
      them, leave it as it is</button></p></form>`;
}

/**
 * A shard's job on a worn item: the bonus lock and the catalysts to pick first when the shard takes them, its review
 * and its buttons, one for a pick of three when it adds or swaps a bonus. `have` counts a shard or catalyst in
 * `character`'s bag and Kafra storage.
 */
function shardJob(data: CraftingData, db: Database, stack: ItemStack, character: AccountCharacter,
  have: (id: number) => number, choices: CraftChoices, review: GearReview, shard: number) {
  const [awakening, growth, ascension, turmoil, radiant, corruption] = data.materials.shards;
  const id = `craft-${stack.equip}-${shard}`;
  const lockPrice = shard === turmoil || shard === radiant ? choices.lockPrice : null;
  const adds = [awakening, growth, ascension, turmoil].includes(shard);
  const catalyst = adds && (choices.catalysts.length > 0 || choices.offering !== null);
  const zeny = [lockPrice === null ? null : `${count(lockPrice)} zeny if you lock a bonus`,
    catalyst && choices.offering !== null ? `${count(choices.offering)} zeny if you make an offering` : null]
    .filter(Boolean);
  const name = itemName(db, shard);
  return html`<form method="post" action="/crafting/craft" class="job">${craftFields(character.charId, stack, choices)}
    <input type="hidden" name="shard" value="${shard}">
    ${lockPrice === null ? "" : html`<label for="${id}-lock">Lock a bonus so the ${name} leaves it alone
      (${count(lockPrice)} zeny)</label><select id="${id}-lock" name="lock"><option value="-1">No lock</option>
      ${stack.options.map(([option, value], i) => html`<option value="${i}">The ${ORDINALS[i]} bonus:
        ${optionText(db, option, value)}</option>`)}</select>`}
    ${catalyst ? html`<label for="${id}-catalyst">Catalyst (optional)</label><select id="${id}-catalyst"
      name="catalyst"><option value="-1">No catalyst</option>${choices.catalysts.map((choice) => html`<option
        value="${catalystKey(choice)}">${catalystText(data, db, choice, have)}</option>`)}
      ${choices.offering === null ? "" : html`<option value="${data.catalysts.length}">An offering of
        ${count(choices.offering)} zeny</option>`}</select>` : ""}
    ${reviewTable([["Target", wornName(db, stack)], ["Takes", html`<ul class="spend">${spend(db, shard, 1,
      have(shard))}</ul>${adds ? html`<span class="muted">Or 3 to choose from three bonuses.${catalyst
        ? " The catalysts you pick are used up too." : ""}</span>` : ""}`],
      ["Zeny", zeny.length ? zeny.join("; ") : "None"],
      ["Chance", shard === corruption ? "A gamble" : "Always works"], ["Outcome", shardOutcome(data, shard, review)]])}
    <button type="submit"${have(shard) ? "" : raw(" disabled")}>Use ${article(name)} ${name}</button>
    ${adds ? html`<button type="submit" name="shards" value="3"${have(shard) >= 3 ? "" : raw(" disabled")}>Use 3 and choose
      from three bonuses</button><span class="muted">With 3 of them, the Artisan finds three bonuses, each with the
      catalysts' chance, and you choose the one that goes in, or none. All 3 are used up either way.</span>` : ""}</form>`;
}

/** A job the workbench offers for a worn item: its key in the page's query, its tile's words and icon, and its pane. */
interface Job {
  key: string;
  label: string;
  icon: number;
  pane: unknown;
}

/** Every job the Artisan can do for a worn item now, with what's in the character's bag (`inventory`): each shard that
 * takes to it, a bonus moved in, a refine, a re-forge and a card pull. */
function jobs(data: CraftingData, db: Database, stack: ItemStack, character: AccountCharacter, inventory: ItemStack[],
  have: (id: number) => number, review: GearReview, fails: number, forge: ForgeState): Job[] {
  const choices = craftChoices(data, db, stack, character.classId, have);
  const list: Job[] = (choices?.shards ?? []).map((shard) => ({ key: String(shard), label: `Use ${itemName(db, shard)}`,
    icon: shard, pane: shardJob(data, db, stack, character, have, choices!, review, shard) }));
  const fuse = fuseChoices(data, db, stack, inventory);
  if (fuse) {
    // An endgame unique's first job, since it takes bonuses no other way.
    list.splice(fuse.endgame ? 0 : list.length, 0, { key: "fuse", label: "Move a bonus into it",
      icon: data.materials.dust, pane: fuseJob(data, db, stack, character, have, fuse) });
  }
  const one = db.item.get(stack.itemId)?.refineable ? refineTry(data, stack.refine, false, fails) : null;
  if (one) {
    list.push({ key: "refine", label: `Refine to +${one.to}`,
      icon: data.materials.stones[data.refine.stoneTier[one.to]],
      pane: refineJob(data, db, stack, character.charId, have, one, fails) });
  }
  const reforge = reforgeReview(data, db, stack, forge.best, review.rank);
  if (reforge) {
    list.push({ key: "reforge", label: `Re-forge to ${reforge.to.name}`, icon: reforge.to.stone,
      pane: reforgeJob(db, stack, character, have, reforge, forge.opened) });
  }
  const cost = pullCost(data, db, stack, character.baseLevel);
  if (cost) {
    list.push({ key: "pull", label: cost.count === 1 ? "Pull its card" : "Pull its cards", icon: slotCards(stack)[0],
      pane: pullJob(data, db, stack, character, cost) });
  }
  return list;
}

/** A worn item's pane on the workbench: the item, and its jobs as tiles with the one picked (`job`, else the first)
 * showing. Gives the pane and its jobs' radio IDs. */
function benchPane(data: CraftingData, db: Database, stack: ItemStack, character: AccountCharacter,
  inventory: ItemStack[], have: (id: number) => number, fails: number, forge: ForgeState,
  review: GearReview, job: string | null, wearer: Wearer) {
  const list = jobs(data, db, stack, character, inventory, have, review, fails, forge);
  const group = `job-${stack.equip}`;
  const on = list.find(({ key }) => key === job) ?? list[0];
  const icon = (id: number) => {
    const item = db.item.get(id);
    return item ? itemIcon(item) : "";
  };
  return {
    ids: list.map(({ key }) => `${group}-${key}`),
    pane: html`<div class="pane" id="gear-${stack.equip}-pane"><div class="bench-cols">${itemPane(data, db, stack,
      review, wearer)}
      <section class="bench-jobs"><h3>Choose a job</h3>
        ${list.length ? html`${list.map((j) => switchInput(group, `${group}-${j.key}`, j === on))}
          <div class="tiles">${list.map((j) => html`<label for="${group}-${j.key}">${icon(j.icon)}
            ${j.label}</label>`)}</div>
          <div class="job-panes">${list.map((j) => html`<div class="pane" id="${group}-${j.key}-pane">${j.pane}</div>`)}
          </div>`
          : html`<p class="muted">The Artisan can't do anything more for this item.</p>`}
        ${review.corruption ? html`<p class="muted">It's corrupted, so no shard or Essence will change it again.</p>`
          : review.fixed ? html`<p class="muted">Its power is set, so most shards won't take to it.</p>` : ""}
      </section></div></div>`,
  };
}

/**
 * The workbench: the account's characters to pick from, the chosen one's worn gear as a list or a paper doll, and the
 * piece picked (`view`) with what the Artisan can do for it, counting materials in `holdings`; a sign-in prompt for a
 * visitor.
 */
function arsenalCard(data: CraftingData, db: Database, pick: CraftingPick, arsenal: ArsenalView | null,
  holdings: ItemHolding[], view: BenchView) {
  if (!arsenal) {
    return html`<div class="card" id="arsenal"><h2>Workbench</h2><p class="muted"><a href="/login">Sign in</a> to see
      each of your characters' gear and what the Artisan can do for it next.</p></div>`;
  }
  const { characters, character, inventory } = arsenal;
  const worn = inventory.filter((stack) => stack.equip & ~NOT_CRAFTED)
    .sort((a, b) => slotOrder(a.equip) - slotOrder(b.equip));
  const on = worn.find((stack) => stack.equip === view.gear) ?? worn[0];
  const have = character ? haveIn(holdings, character) : () => 0;
  const reviews = character ? worn.map((stack) => reviewGear(data, db, stack, character.baseLevel,
    uniqueRank(data, arsenal.ranks, stack.itemId))) : [];
  const wearer: Wearer = { level: character?.baseLevel ?? 0,
    stats: [...character?.stats ?? [], ...character?.traits ?? []],
    worn: worn.flatMap((stack) => {
      const item = db.item.get(originalOf(data, stack.itemId));
      return item ? [{ item, bothHands: (stack.equip & BOTH_HANDS) === BOTH_HANDS }] : [];
    }) };
  const panes = character ? worn.map((stack, i) => benchPane(data, db, stack, character, inventory, have,
    arsenal.fails.get(stack.uniqueId) ?? 0, arsenal.forge, reviews[i], stack === on ? view.job : null, wearer)) : [];
  const ids = ["equip-list", "equip-doll", "doll-gear", "doll-shadow", ...worn.map((stack) => `gear-${stack.equip}`),
    ...panes.flatMap((pane) => pane.ids)];
  // A doll slot picks what's worn there, as the list does; an item that fills two slots shows in both.
  const dollSlot = (bit: number) => {
    const stack = worn.find((s) => s.equip & bit);
    const item = stack && db.item.get(stack.itemId);
    const text = `${slotName(bit)}: ${stack ? wornName(db, stack) : "nothing"}`;
    return html`<li>${stack ? html`<label for="gear-${stack.equip}" title="${text}">${item ? itemIcon(item) : ""}<span
      class="visually-hidden">${text}</span></label>` : html`<span class="slot" title="${text}"><span
      class="visually-hidden">${text}</span></span>`}</li>`;
  };
  const doll = (sides: number[][]) => html`<div class="doll">${sides.map((side, i) => html`${i && character
    ? html`<div>${lookPicture(arsenal.looks, character)}</div>` : ""}<ul>${side.map(dollSlot)}</ul>`)}</div>`;
  return html`<div class="card" id="arsenal"><h2>Workbench</h2>
    ${characters.length ? html`<nav class="journal-filters" aria-label="Character">${characters.map((ch) =>
      html`<a href="${`/crafting?char=${ch.charId}&${pickQuery(pick)}#arsenal`}"${ch.charId === character?.charId
        ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>`
      : html`<p class="muted">Make a character in the game to see its gear here.</p>`}
    ${character ? worn.length
      ? html`<style>${raw(switchRules(ids))}</style>
        <p class="muted">What ${character.name} wears, as the game last saved it. Pick a piece, then a job.</p>
        <div class="bench">${switchInput("equip", "equip-list", true)}${switchInput("equip", "equip-doll", false)}
          ${worn.map((stack) => switchInput("gear", `gear-${stack.equip}`, stack === on))}
          <div class="bench-list"><h3>Equipment</h3>
            <div class="tiles tab-strip equip-strip"><label for="equip-list">List</label><label
              for="equip-doll">Paper doll</label></div>
            <ul class="pane" id="equip-list-pane">${worn.map((stack, i) => {
            const item = db.item.get(stack.itemId);
            const review = reviews[i];
            return html`<li><label for="gear-${stack.equip}">${item ? itemIcon(item) : ""}<span><strong>${wornName(db,
              stack)}</strong><span class="muted">${slotName(stack.equip)} · ${review.fixed ? "Set power"
              : `Tier ${review.tier}`}</span></span></label></li>`;
          })}</ul>
            <div class="pane" id="equip-doll-pane">${switchInput("doll", "doll-gear", true)}${switchInput("doll",
              "doll-shadow", false)}
              <div class="tiles tab-strip equip-strip"><label for="doll-gear">General</label><label
                for="doll-shadow">Shadow</label></div>
              <div><div class="pane" id="doll-gear-pane">${doll(DOLL_SIDES)}</div>
                <div class="pane" id="doll-shadow-pane">${doll(SHADOW_SIDES)}</div></div></div></div>
          <div class="bench-panes">${panes.map((pane) => pane.pane)}</div></div>
        ${totalsPane(data, db, worn, reviews, wearer)}
        <script>${raw(EQUIP_VIEW_SCRIPT)}</script>`
      : html`<p class="muted">${character.name} isn't wearing anything the Artisan works on.</p>` : ""}
  </div>`;
}

/** The tabs under the workbench, each [key, label, content], with the one picked (`tab`, else the first) showing. */
function tabsCard(tabs: [string, string, unknown][], tab: string | null) {
  const on = tabs.find(([key]) => key === tab) ?? tabs[0];
  return html`<div class="card" id="more"><style>${raw(switchRules(tabs.map(([key]) => `tab-${key}`)))}</style>
    ${tabs.map((t) => switchInput("tab", `tab-${t[0]}`, t === on))}
    <div class="tiles tab-strip">${tabs.map(([key, label]) => html`<label for="tab-${key}">${label}</label>`)}</div>
    <div class="tab-panes">${tabs.map(([key, , content]) => html`<div class="pane" id="tab-${key}-pane">${content}
      </div>`)}</div></div>`;
}

/**
 * What a crafting request asked for, as text: a trade (arg "<item>,<amount>", as craftTrade takes them), a unique
 * bought with Marks (arg "<item>,<price>"), a refine
 * (arg "<slots>,<item>,<level>,<seal>,<go>,<unique ID>", as F_WebRefine takes them), a re-forge (F_WebReforge), a
 * moved bonus (F_WebFuse), a card pull (F_WebPullCards), a salvage (F_WebSalvage, F_WebSalvageOne), a shard spent on gear
 * (F_WebCraft) or a choice from a pick of three (F_WebCraftKeep).
 */
function requestText(data: CraftingData, db: Database, request: WebRequest) {
  if (request.kind === "Craft") {
    const [, item, , shardPart, lockPart, catalystPart] = request.arg.split(",");
    const [shard, three] = shardPart.split("*").map(Number);
    const lock = Number(lockPart);
    const [catalyst, second] = catalystPart.split("+").map(Number);
    const some = (i: number) => {
      const name = itemName(db, data.catalysts[i]?.[0] ?? 0);
      return i === data.catalysts.length ? "an offering" : `${article(name)} ${name}`;
    };
    const added = catalyst < 0 ? "" : second === undefined ? some(catalyst)
      : catalyst === second ? `2 ${itemName(db, data.catalysts[catalyst]?.[0] ?? 0)}s` : `${some(catalyst)} and ${some(second)}`;
    const name = itemName(db, shard);
    return `Use ${three ? `3 ${name}s` : `${article(name)} ${name}`} on the ${itemName(db, Number(item))}`
      + `${lock >= 0 ? `, locking its ${ORDINALS[lock]} bonus` : ""}${added ? `, with ${added}` : ""}`
      + (three ? ", to choose from three bonuses" : "");
  }
  if (request.kind === "CraftKeep") {
    const [pick, ...bonuses] = request.arg.split(",").map(Number);
    return pick ? `Choose ${optionText(db, bonuses[2 * pick - 2], bonuses[2 * pick - 1])}`
      : "Choose none of the bonuses the Artisan found";
  }
  if (request.kind === "Fuse") {
    const parts = request.arg.split(",").map(Number);
    // Counted from the end, since requests from before #229 have no bonus to replace.
    const [worn, item, option] = [parts[1], ...parts.slice(-3)];
    const value = Number(request.arg.match(new RegExp(`[, ]${option}:(\\d+) `))?.[1] ?? 0);
    return `Move ${optionText(db, option, value)} from the ${itemName(db, item)} into the ${itemName(db, worn)}`;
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
  if (request.kind === "PullCards") {
    const [, item, , safe] = request.arg.split(",");
    return `Pull the cards out of the ${itemName(db, Number(item))} with a ${safe === "1" ? "safe" : "quick"} pull`;
  }
  if (request.kind === "Refine") {
    const [, item, level, seal, go] = request.arg.split(",").map(Number);
    return `Refine the +${level} ${itemName(db, item)} to +${go ? data.refine.safe : level + 1}`
      + (go ? " in one go" : seal ? ` with a ${itemName(db, data.materials.seal)}` : "");
  }
  if (request.kind === "Reforge") {
    const [, item, , step] = request.arg.split(",").map(Number);
    return `Re-forge the ${itemName(db, item)} to ${gearStepName(step)}`;
  }
  if (isRankRequest(request)) return rankRequestText(db, request);
  const [item, amount] = request.arg.split(",").map(Number);
  if (request.kind === "UniqueBuy") return `${itemName(db, item)} for ${count(amount)} Marks`;
  const trade = isTrade(request.kind) ? craftTrade(data, request.kind, item, amount) : null;
  if (!trade) return `A trade the Artisan no longer makes (${request.arg})`;
  const some = (id: number | null, n: number) => id === null ? `${count(n)} Marks`
    : `${count(n)} ${itemName(db, id)}${n === 1 || id === data.materials.dust ? "" : "s"}`;
  return `${some(trade.get, trade.amount)} for ${some(trade.give, trade.cost)}`;
}

/** The Trade card: forms that trade `character`'s Shard Dust for shards and refining materials, its shards up the line,
 * and its spare refining materials for dust. */
function tradeCard(data: CraftingData, db: Database, character: AccountCharacter) {
  const name = (id: number) => itemName(db, id);
  const { line, cost } = data.tradeUp;
  const form = (kind: TradeKind, label: string, amount: string, options: unknown) => html`<form method="post" action="/crafting/trade"
    class="picker"><input type="hidden" name="char" value="${character.charId}">
    <input type="hidden" name="kind" value="${kind}">
    <div><label for="${kind}-shard">${label}</label><select id="${kind}-shard" name="shard">${options}</select></div>
    <div><label for="${kind}-amount">${amount}</label><input id="${kind}-amount" name="amount" type="number"
      min="1" max="${data.tradeMost}" value="1" required></div>
    <div><button type="submit">Trade</button></div></form>`;
  return html`<section id="trade"><h2 class="visually-hidden">Trade</h2>
    <p>The Artisan trades Shard Dust for shards, Tempering Stones and Warding Seals, trades ${cost} of a shard for one of
      the next kind up, and buys spare stones and seals for half their price in dust. Trades sent from here use ${character.name}'s bag: the game makes each within seconds while ${character.name} is online, or when
      ${character.name} next logs in. It takes what you give from the bag first, then from Kafra storage, and puts
      what you get in the bag.</p>
    ${form("ShardBuy", "Shard Dust for", "How many to get", [["Shards", data.dustPrices], ["Refining",
      refinerGoods(data)]].map(([label, goods]) => html`<optgroup label="${label}">${(goods as [number, number][]).map(
      ([id, price]) => html`<option value="${id}">${name(id)}: ${count(price)} dust each</option>`)}</optgroup>`))}
    ${form("StoneSell", "Sell for Shard Dust", "How many to sell", refinerGoods(data).map(([id, price]) =>
      html`<option value="${id}">${name(id)}: ${count(Math.floor(price / 2))} dust each</option>`))}
    ${form("ShardUp", "Trade up", "How many to get", line.slice(0, -1).map((id, i) =>
      html`<option value="${id}">${cost} ${name(id)}s for 1 ${name(line[i + 1])}</option>`))}
  </section>`;
}

/** The Marks tab: what pays Marks and about how much an hour of hunting in each area, and, for a `character`, the
 * third-class stones it can buy with the account's `marks`. */
function marksCard(data: CraftingData, db: Database, character: AccountCharacter | null, marks: number) {
  const rows = savedMarks();
  const bands = BANDS.filter((band) => rows.some((row) => row.band === band.key));
  const row = (band: string) => rows.find((r) => r.band === band)!;
  const { bandTier, stoneLevel, stoneMarks } = data.refine;
  const sold = data.materials.stones.slice(bandTier).filter((_, i) => character && character.baseLevel >= stoneLevel[i]);
  return html`<section id="marks"><h2 class="visually-hidden">Marks</h2>
    ${character ? html`<p>You have <strong>${count(marks)} Marks</strong>, shared by every character on your account.</p>`
      : ""}
    <p>Hunting pays a steady trickle of Marks. That covers a small purchase, such as a Battle Manual, every few hours while
      you save up for a unique. The table estimates what an hour pays a character with typical gear, averaged over its
      first ${MARKS.hours} hours in the area. It assumes ${MARKS.weekHours} hours of play a week, with every weekly bounty
      finished and every shard and all your salvage dust sold, so you'll earn less if you craft with them. The
      <a href="/uniques">Uniques page</a> sells uniques of Tier 5 or higher and shadow gear pieces, and the
      <a href="/guide/marks">Marks guide</a> has every price.</p>
    <table class="data"><thead><tr><th>Marks an hour</th>${bands.map((band) => html`<th>${band.name}</th>`)}</tr></thead>
      <tbody>${(Object.entries(MARKS_SOURCES) as [MarksSource, string][]).map(([source, label]) =>
        html`<tr><td>${label}</td>${bands.map((band) => html`<td>${row(band.key).sources[source].toFixed(1)}</td>`)}</tr>`)}
        <tr><th scope="row">All together</th>${bands.map((band) => html`<th>${row(band.key).perHour.toFixed(0)}</th>`)}</tr>
        <tr><td>Hours to save up for the most expensive unique the area's monsters drop, with a small purchase every few
          hours</td>${
          bands.map((band) => html`<td>${row(band.key).chase.hours.toFixed(0)}</td>`)}</tr>
      </tbody></table>
    ${character ? html`<h3>Tempering Stones for Marks</h3>
      <p>The Refiner sells an area's stones for ${stoneMarks} Marks each once you've outgrown it:
        ${data.materials.stones.slice(bandTier).map((id, i) => `${i ? ", " : ""}${itemName(db, id)} from level `
          + stoneLevel[i])}.</p>
      ${sold.length ? html`<form method="post" action="/crafting/trade" class="picker">
        <input type="hidden" name="char" value="${character.charId}"><input type="hidden" name="kind" value="StoneMarks">
        <div><label for="StoneMarks-shard">Buy with Marks</label><select id="StoneMarks-shard" name="shard">${sold.map(
          (id) => html`<option value="${id}">${itemName(db, id)}: ${stoneMarks} Marks each</option>`)}</select></div>
        <div><label for="StoneMarks-amount">How many to get</label><input id="StoneMarks-amount" name="amount"
          type="number" min="1" max="${Math.max(1, Math.floor(marks / stoneMarks))}" value="1" required></div>
        <div><button type="submit"${marks < stoneMarks ? " disabled" : ""}>Buy</button></div></form>`
        : html`<p class="muted">${character.name} is level ${character.baseLevel}, so none are for sale yet.</p>`}` : ""}
  </section>`;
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
  return html`<section id="salvage"><h2 class="visually-hidden">Salvage</h2>
    <p>The Artisan turns gear and charms dropped by monsters into Shard Dust. Each item gives its tier times (1 + its
      number of bonuses). A Masterwork gives twice that, but only when salvaged on its own, never in bulk. Anything
      worn, marked as a favorite, refined, re-forged, carded or rented is left alone. Each salvage asks first, since
      salvaged items can't be gotten back.</p>
    ${single.length ? html`${bulk.map(({ label, pick }) => html`${form(pick, label)} <span class="muted">
        ${count(pick.stacks.length)} ${pick.stacks.length === 1 ? "item" : "items"}, ${count(pick.dust)} dust</span>
        </form>`)}
      <details><summary>One item at a time (${single.length})</summary><ul class="carried">${single.map((pick) =>
        html`<li><span>${salvageText(db, pick.stack)}: ${count(pick.dust)} dust</span>${form(pick, "Salvage")}</form>
        </li>`)}</ul></details>`
      : html`<p class="muted">Nothing ${character.name} carries can be salvaged.</p>`}
  </section>`;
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
      <a href="${`/crafting?char=${character.charId}&tab=salvage#more`}">Never mind</a></form></div>`;
}

/**
 * The page that asks before a quick card pull, which can crumble the cards: `stack`, worn by
 * `character`, with the fees `cost` gives. Its buttons send the quick pull, or a safe one instead.
 */
export function pullConfirmPage(data: CraftingData, db: Database, character: AccountCharacter, stack: ItemStack,
  cost: { quick: number; safe: number }) {
  const name = itemName(db, stack.itemId);
  return html`<div class="card"><h2>Pull the cards quickly?</h2>
    <p>A quick pull out of ${character.name}'s ${name} costs ${count(cost.quick)} zeny, and ${data.pull.crumble}% of the
      time the cards crumble. A safe pull costs ${count(cost.safe)} zeny and always works.</p>
    <form method="post" action="/crafting/pull" class="actions">${pullFields(character.charId, stack, cost.quick)}
      <input type="hidden" name="confirm" value="1">
      <button type="submit">Quick pull</button>
      <button type="submit" name="safe" value="1">Safe pull</button>
      <a href="${benchLink(character.charId, stack, "pull")}">Never mind</a></form></div>`;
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
      <a href="${benchLink(character.charId, stack, String(data.materials.shards[5]))}">Never mind</a></form></div>`;
}

/** Each refine level's chance, stones and fee. */
function refiningCard(data: CraftingData, db: Database) {
  const { chance, stoneTier, stoneCount, fee, safe, pity } = data.refine;
  return html`<section id="refining"><h2 class="visually-hidden">Refining</h2>
    <p>Up to +${safe} always works, and the Artisan can take an item there in one go. Past that, a failure takes one
      level off, never below +${safe}, unless you use a Warding Seal: then the seal is used up and the item keeps its
      level. Nothing ever breaks. Each failure in a row adds ${pity}% to the item's next try, until one works.
      On a unique or mythic, each level up to +10 also raises all its bonuses by 10%. Each level past +10 raises its
      own bonuses by 5%, but not its rolled ones.</p>
    <table class="data"><thead><tr><th>Level</th><th>Chance</th><th>Tempering Stones</th><th>Fee</th></tr></thead>
      <tbody>${chance.slice(1).map((_, i) => {
        const level = i + 1;
        const stones = tierStones(data, stoneTier[level]).flatMap((id) => db.item.get(id) ?? []);
        const odds = refineOdds(data, level);
        return html`<tr><td>+${level}</td><td>${odds}</td>
          <td>${stoneCount[level]} × ${stones.map((stone, n) => html`${n ? " or " : ""}${itemLink(stone)}`)}</td>
          <td>${count(fee * level * level)} zeny</td></tr>`;
      })}</tbody></table></section>`;
}

/**
 * The crafting hub: the workbench with a character's gear, its crafting requests (`arsenal`), the account's material
 * pouch (`holdings`), and tabs for shard trades, salvage, the bonuses the picked gear rolls, the refining odds and
 * Marks; the account's parts are null for a visitor. `view` picks the workbench's item and job and the open tab.
 * `error` says why a request was refused. With `reloadSeconds`, the page reloads itself after that long, to show a
 * request once the game has applied and saved it.
 */
export function craftingPage(data: CraftingData, db: Database, pick: CraftingPick, holdings: ItemHolding[] | null,
  arsenal: ArsenalView | null, view: BenchView, reloadSeconds = 0, error: string | null = null) {
  const character = arsenal?.character;
  const tabs: [string, string, unknown][] = [
    ...character ? [["trade", "Trade", tradeCard(data, db, character)] as [string, string, unknown],
      ["salvage", "Salvage", salvageCard(data, db, character, arsenal!.inventory)] as [string, string, unknown]] : [],
    ["bonuses", "Bonuses by gear", bonusesCard(data, db, pick, character ?? null)],
    ["refining", "Refining", html`${refiningCard(data, db)}${supplyCard(db)}`],
    ["marks", "Marks", marksCard(data, db, character ?? null, arsenal?.marks ?? 0)]];
  return html`<style>${raw(STYLE)}</style>
    ${error ? html`<p class="error">${error}</p>` : ""}
    <p>The Artisan in every camp does this work; the <a href="/guide/crafting">Crafting guide</a> explains each
      step.</p>
    ${character && arsenal.offer ? offerCard(db, character, arsenal.offer) : ""}
    ${arsenalCard(data, db, pick, arsenal, holdings ?? [], view)}
    ${character && arsenal.requests.length ? html`<div class="card" id="requests">${requestLog(
      "Crafting activity", arsenal.requests, (request) => requestText(data, db, request), character.online,
      `Waiting for ${character.name} to log in.`, "/crafting/cancel")}</div>` : ""}
    ${materialsCard(data, db, holdings)}
    ${tabsCard(tabs, view.tab)}
    ${reloadSeconds ? html`<script>setTimeout(() => location.reload(), ${reloadSeconds * 1000});</script>` : ""}`;
}
