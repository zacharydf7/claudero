// The Uniques page: every unique with its effect and bonuses, the skills it supports and its price, the shadow gear
// sets, and the page that asks before buying one with Marks.

import { html, raw } from "hono/html";
import { DATABASE_RESULTS, descriptionLine, itemIcon, itemLink } from "./databaseViews.ts";
import type { DbItem } from "./database.ts";
import type { AccountCharacter } from "./store.ts";
import { type ShadowSet, UNIQUE_TIERS, type UniqueData, type UniquePick, type UniqueRow } from "./uniques.ts";
import { count } from "./views.ts";

const option = (value: string, label: string, picked: boolean) =>
  html`<option value="${value}"${picked ? raw(" selected") : ""}>${label}</option>`;

/** Where a unique comes from besides the monsters on its database page, and its price. */
function price(row: UniqueRow, canBuy: boolean) {
  if (row.exclusive) return html`<span class="muted">Exclusive, not sold</span>`;
  if (!row.price) return html`<span class="muted">Not sold</span>`;
  return html`${count(row.price)} Marks${canBuy && row.tier === UNIQUE_TIERS.length
    ? html`<br><a href="/uniques/buy?item=${row.id}">Buy</a>` : ""}`;
}

/** The shadow gear sets, each piece with its bonuses and price. `canBuy` adds a Buy link to each. */
function shadowSets(sets: (ShadowSet & { pieces: DbItem[] })[], canBuy: boolean) {
  return html`<div class="card"><h2>Shadow gear</h2>
    <p>Shadow gear goes in the shadow slots and grows stronger with each refine level. Elites, mini-bosses and MVPs drop
      the pieces (the <a href="/guide/loot">Loot guide</a> has the chances), and the Cash Shop and this page sell
      them.</p>
    <table class="data"><thead><tr><th></th><th>Piece</th><th>Set</th><th>Price</th></tr></thead>
    <tbody>${sets.flatMap((set) => set.pieces.map((item) => html`<tr><td class="pic">${itemIcon(item)}</td>
      <td><strong>${itemLink(item)}</strong><div class="desc">${item.description.map(descriptionLine)}</div></td>
      <td>${set.name}</td><td>${count(set.price)} Marks${canBuy
        ? html`<br><a href="/uniques/buy?item=${item.id}">Buy</a>` : ""}</td></tr>`))}</tbody></table></div>`;
}

/** The list of uniques, then the shadow gear sets. `marks` is the account's balance, or null for a visitor. */
export function uniquesPage(data: UniqueData, pick: UniquePick, rows: UniqueRow[],
  shadow: (ShadowSet & { pieces: DbItem[] })[], marks: number | null) {
  return html`<div class="card">
    <p>Uniques are rare drops that change how you play. Each one's name links to the monsters that drop it. The
      <a href="/guide/loot">Loot guide</a> has the chances, and the <a href="/guide/crafting">Crafting guide</a> explains
      refining and fusion.</p>
    <form method="get" action="/uniques" class="row">
      <input name="q" value="${pick.search}" placeholder="A name, a skill or words from an effect" aria-label="Search for"
        style="flex: 1; width: auto;">
      <select name="tier" aria-label="Tier" style="width: auto;">${option("0", "Every tier", !pick.tier)}
        ${UNIQUE_TIERS.map((name, i) => option(String(i + 1), `Tier ${i + 1}, ${name}`, pick.tier === i + 1))}</select>
      <select name="class" aria-label="Class skills" style="width: auto;">${option("", "Any class", !pick.className)}
        ${data.classes.map((name) => option(name, `${name} skills`, pick.className === name))}</select>
      <button type="submit">Show</button>
    </form>
    <p class="muted">${rows.length === 0 ? `No uniques match${shadow.length ? ", but some shadow gear does" : ""}.`
      : rows.length > DATABASE_RESULTS ? `${count(rows.length)} uniques match. Showing the first ${DATABASE_RESULTS}: `
        + "pick a tier or class, or search, to narrow it down."
      : `${count(rows.length)} ${rows.length === 1 ? "unique matches" : "uniques match"}.`}
      ${marks === null ? "" : ` You have ${count(marks)} Marks.`}</p>
  </div>
  ${rows.length ? html`<div class="card"><table class="data">
    <thead><tr><th></th><th>Unique</th><th>Skills</th><th>Price</th></tr></thead>
    <tbody>${rows.slice(0, DATABASE_RESULTS).map((row) => html`<tr><td class="pic">${itemIcon(row.item)}</td>
      <td><strong>${itemLink(row.item)}</strong><div class="desc">${row.item.description.map(descriptionLine)}</div></td>
      <td>${row.skills.length ? row.skills.join(", ") : html`<span class="muted">Any</span>`}</td>
      <td>${price(row, marks !== null)}</td></tr>`)}</tbody></table></div>` : ""}
  ${shadow.length ? shadowSets(shadow, marks !== null) : ""}`;
}

/** The page that asks which character gets a unique before it's bought for `cost` of the account's `marks`. */
export function uniqueBuyPage(item: DbItem, cost: number, marks: number, characters: AccountCharacter[],
  chosen: AccountCharacter | null) {
  return html`<div class="card"><h2>Buy the ${item.name}?</h2>
    <p>It costs ${count(cost)} Marks, and you have ${count(marks)}. The game puts it in the character's bag within seconds
      while they're online, or when they next log in.</p>
    <div class="desc">${item.description.map(descriptionLine)}</div>
    ${!characters.length ? html`<p class="muted">Make a character in the game first.</p>`
      : marks < cost ? html`<p class="muted">You need ${count(cost - marks)} more Marks.</p>`
      : html`<form method="post" action="/uniques/buy" class="actions"><input type="hidden" name="item" value="${item.id}">
        <input type="hidden" name="price" value="${cost}"><label for="buyer">For</label>
        <select id="buyer" name="char" style="width: auto;">${characters.map((ch) =>
          option(String(ch.charId), ch.name, ch.charId === chosen?.charId))}</select>
        <button type="submit">Buy it</button></form>`}
    <p><a href="/uniques">Back to the uniques</a></p></div>`;
}
