import { html, raw } from "hono/html";
import { optionText } from "./accountViews.ts";
import {
  craftedRange, dropRange, materialIds, POOLS, poolShares, type AffixFamily, type CraftingData,
} from "./crafting.ts";
import type { Database } from "./database.ts";
import { holdingPlaces, itemIcon, itemLink } from "./databaseViews.ts";
import type { ItemHolding } from "./store.ts";
import { count } from "./views.ts";

const STYLE = `
  .picker { display: grid; gap: .5rem 1rem; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
    align-items: end; margin-bottom: 1rem; }
  .picker label { margin: 0 0 .25rem; }
`;

/** The gear, tier and catalyst the bonus table shows: an item ID, "offering" for the offering of zeny, or null. */
export interface CraftingPick {
  pool: number;
  tier: number;
  catalyst: number | "offering" | null;
}

const percent = (share: number) => `${(share * 100).toFixed(1)}%`;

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

/** The bonuses a kind of gear rolls at a tier, with a catalyst's effect on the odds when one is picked. */
function bonusesCard(data: CraftingData, db: Database, pick: CraftingPick) {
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
      <tbody>${chance.slice(1).map((base, i) => {
        const level = i + 1;
        const stone = db.item.get(data.materials.stones[stoneTier[level]]);
        const odds = level <= safe ? "Always" : `${Math.min(100, base + (hallBonus ?? 0))}%`;
        return html`<tr><td>+${level}</td><td>${odds}</td>
          <td>${stone ? itemLink(stone) : ""}</td><td>${count(fee * level * level)} zeny</td></tr>`;
      })}</tbody></table></div>`;
}

/**
 * The crafting hub: the account's materials (`holdings`, null for a visitor), the bonuses the picked gear rolls, and
 * the refining odds with the account's Guild Hall refine bonus (`hallBonus`, null for a visitor).
 */
export function craftingPage(data: CraftingData, db: Database, pick: CraftingPick, holdings: ItemHolding[] | null,
  hallBonus: number | null) {
  return html`<style>${raw(STYLE)}</style>
    <p>The Artisan in every camp does this work; the <a href="/guide/crafting">Crafting guide</a> explains each
      step.</p>
    ${materialsCard(data, db, holdings)}
    ${bonusesCard(data, db, pick)}
    ${refiningCard(data, db, hallBonus)}`;
}
