// The Uniques page: every unique with its effect and bonuses, the skills it supports and its price, the shadow gear
// sets, an account's spare uniques and set pieces that can raise a rank, and the pages that ask before either is spent.

import { html, raw } from "hono/html";
import { optionText } from "./accountViews.ts";
import { UNIQUE_RANKS } from "./calc/status.ts";
import { canKnot, canRank, knotKey, type OwnedCopy, spareKey } from "./crafting.ts";
import { DATABASE_RESULTS, descriptionLine, itemIcon, itemLink, option } from "./databaseViews.ts";
import type { Database, DbItem } from "./database.ts";
import type { AccountCharacter } from "./store.ts";
import {
  ENDGAME_TIER, type ShadowSet, type Synergy, UNIQUE_TIERS, type UniqueData, type UniquePick, type UniqueRow,
} from "./uniques.ts";
import { count } from "./views.ts";

/** Where a unique comes from besides the monsters on its database page, and its price. */
function price(row: UniqueRow, canBuy: boolean) {
  if (row.exclusive) return html`<span class="muted">Exclusive, not sold</span>`;
  if (!row.price) return html`<span class="muted">Not sold</span>`;
  return html`${count(row.price)} Marks${canBuy && row.tier >= ENDGAME_TIER
    ? html`<br><a href="/uniques/buy?item=${row.id}">Buy</a>` : ""}`;
}

/** The shadow gear sets, each piece with its bonuses and price, and for an `account` its rank and a Buy link. */
function shadowSets(sets: (ShadowSet & { pieces: DbItem[] })[], account: UniquesAccount | null) {
  return html`<div class="card"><h2>Shadow gear</h2>
    <p>Shadow gear goes in the shadow slots and grows stronger with each refine level. Elites, mini-bosses and MVPs drop
      the pieces (the <a href="/guide/loot">Loot guide</a> has the chances), and the Cash Shop and this page sell
      them.</p>
    <table class="data"><thead><tr><th></th><th>Piece</th><th>Set</th><th>Price</th></tr></thead>
    <tbody>${sets.flatMap((set) => set.pieces.map((item) => html`<tr><td class="pic">${itemIcon(item)}</td>
      <td><strong>${itemLink(item)}</strong>${rankBadge(account?.rank(item.id))}
        <div class="desc">${item.description.map(descriptionLine)}</div></td>
      <td>${set.name}</td><td>${count(set.price)} Marks${account
        ? html`<br><a href="/uniques/buy?item=${item.id}">Buy</a>` : ""}</td></tr>`))}</tbody></table></div>`;
}

/** What a signed-in account's Uniques page adds: its Marks, the synergies it has found, an item's rank by ID, the character
 * the game raises ranks with and its Deepwood Knots, and every unique and set piece the account has. */
export interface UniquesAccount {
  marks: number;
  synergies: Synergy[];
  rank: (id: number) => number;
  characters: AccountCharacter[];
  character: AccountCharacter | null;
  knots: number;
  copies: OwnedCopy[];
}

/** An item's rank, when the account has raised it. */
const rankBadge = (rank = 0) => rank ? html` <span class="badge">Rank ${rank}</span>` : "";

/** What sets one copy apart: its own bonuses, and its card slots if it has more than its original. */
const copyBonuses = (db: Database, { stack, unique }: OwnedCopy) => {
  const slots = stack.itemId === unique ? 0 : db.item.get(stack.itemId)?.slots;
  return [...slots ? [`${slots} card ${slots === 1 ? "slot" : "slots"}`] : [],
    ...stack.options.map(([option, value]) => optionText(db, option, value))];
};

/** The page with an account's copies of a unique or set piece, for a character to raise its rank with. */
const copiesLink = (character: AccountCharacter, unique: number) =>
  `/uniques/rank?char=${character.charId}&item=${unique}`;

/** The uniques and set pieces an account owns, each once, from A to Z, with its `knots` Deepwood Knots counted in. */
function ownedItems(db: Database, copies: OwnedCopy[], knots: number) {
  const owned = Map.groupBy(copies, ({ unique }) => unique);
  return [...owned].map(([id, of]) => ({ id, item: db.item.get(id), rank: of[0].rank - 1, dust: of[0].dust,
    copies: of.reduce((sum, copy) => sum + copy.count, 0), spare: of.some(canRank),
    ready: of.some(canRank) || canKnot(of[0]) && knots >= of[0].knots }))
    .sort((a, b) => (a.item?.name ?? "").localeCompare(b.item?.name ?? "", "en-US"));
}

/** What a copy has to be to raise a rank. */
const UNUSABLE = "A copy has to be identified, and one that's worn, marked as a favorite, refined, re-forged, carded or "
  + "rented is never used up.";

/** What the account owns, with how many copies of each: the ones with a copy to use up, then the rest, folded. */
function rankCard(db: Database, { characters, character, copies, knots }: UniquesAccount) {
  const owned = ownedItems(db, copies, knots);
  const table = (items: typeof owned) => html`<table class="data">
    <thead><tr><th></th><th>Item</th><th>Copies</th><th>Next rank</th><th></th></tr></thead>
    <tbody>${items.map(({ id, item, rank, dust, copies: n, spare, ready }) => html`<tr>
      <td class="pic">${item ? itemIcon(item) : ""}</td>
      <td><strong>${item ? itemLink(item) : `Item ${id}`}</strong>${rankBadge(rank)}</td>
      <td>${count(n)}</td>
      <td>${rank < UNIQUE_RANKS.most ? `Rank ${rank + 1}, ${count(dust)} Shard Dust` : "At its highest rank"}</td>
      <td><a href="${copiesLink(character!, id)}">${spare ? "Pick a copy" : ready ? "Use knots" : "See copies"}</a></td>
      </tr>`)}</tbody>
    </table>`;
  const [ready, rest] = [owned.filter((item) => item.ready), owned.filter((item) => !item.ready)];
  return html`<div class="card" id="ranks"><h2>Rank up your uniques and sets</h2>
    <p>Every unique and set piece has a rank for your whole account, from 0 to ${UNIQUE_RANKS.most}. A spare copy and
      some Shard Dust raise it by one. Each rank raises the item's own bonuses on any copy your characters wear:
      by ${UNIQUE_RANKS.bonus}% on uniques and shadow gear, and by ${UNIQUE_RANKS.set}% on other set pieces.
      ${knots ? `For a unique, Deepwood Knots can take the copy's place, and you have ${count(knots)}.` : ""} The
      <a href="/guide/loot">Loot guide</a> has the details. Pick the character to do it with: the game raises
      the rank within seconds while they're online, or when they next log in.</p>
    ${characters.length ? html`<nav class="journal-filters" aria-label="Character">${characters.map((ch) =>
      html`<a href="${`/uniques?char=${ch.charId}#ranks`}"${ch.charId === character?.charId
        ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>` : ""}
    ${!character ? html`<p class="muted">Make a character in the game first.</p>`
      : ready.length ? html`<h3>You have a spare or enough knots for these</h3>${table(ready)}`
      : html`<p class="muted">You have no copy that can raise a rank now. ${UNUSABLE} Items at rank ${
        UNIQUE_RANKS.most} can't go any higher.</p>`}
    ${rest.length ? html`<details><summary>${count(rest.length)} you can't rank up now</summary>${
      table(rest)}</details>` : ""}
    </div>`;
}

/** An enabler's name, linked to its item, or to a set's first piece. */
const enablerLink = ({ enabler, name }: Synergy) => html`<a href="/database/items/${enabler}">${name}</a>`;

/** The synergies the account has found. */
function synergyCard(db: Database, found: Synergy[]) {
  return html`<div class="card" id="synergies"><h2>Synergies you've found</h2>
    <p>Some items teach you another class's skill, and others make that skill strong. The first time one of your characters
      wears both, the pair is logged here for your whole account. The Wiki lists <a href="/wiki/synergies">every
      synergy</a>, if you don't mind spoilers.</p>
    ${found.length ? html`<ul>${found.map((pair) => {
      const item = db.item.get(pair.item);
      return html`<li>${enablerLink(pair)} + ${item ? itemLink(item) : `Item ${pair.item}`}: ${pair.skills.join(", ")}</li>`;
    })}</ul>` : html`<p class="muted">None yet.</p>`}</div>`;
}

/** The page with every copy of a unique or set piece the account has, to pick the one to use up for its next rank.
 * `copies` are its copies, at least one, and `knots` the Deepwood Knots `character` can spend. */
export function uniqueCopiesPage(db: Database, character: AccountCharacter, copies: OwnedCopy[], knots: number) {
  const [{ unique, rank, dust, bonus }] = copies;
  const item = db.item.get(unique);
  return html`<div class="card"><h2>Your copies of ${item?.name ?? `item ${unique}`}</h2>
    ${item ? html`<div class="desc">${item.description.map(descriptionLine)}</div>` : ""}
    <p>${rank > UNIQUE_RANKS.most ? `It's at rank ${UNIQUE_RANKS.most}, the highest there is.`
      : `It's at rank ${rank - 1}. Rank ${rank} uses up one copy and ${count(dust)} Shard Dust, and brings its rank bonus `
        + `to ${bonus}% on every copy your characters wear.${
          copies.some(canRank) ? "" : ` None of these can raise it. ${UNUSABLE}`}`}</p>
    ${knots && canKnot(copies[0]) ? html`<p>Or it takes ${count(copies[0].knots)} Deepwood Knots in the copy's place, and
      you have ${count(knots)}.${knots >= copies[0].knots ? html` <a href="${`/uniques/rank?char=${character.charId}&spare=${
        encodeURIComponent(knotKey(copies[0]))}`}">Use knots</a>` : ""}</p>` : ""}
    <table class="data"><thead><tr><th>Its own bonuses</th><th>Where</th><th></th></tr></thead>
    <tbody>${copies.map((copy) => html`<tr>
      <td>${!copy.stack.identified ? html`<span class="muted">Unknown</span>` : copyBonuses(db, copy).length
        ? copyBonuses(db, copy).map((line) => html`<div>${line}</div>`) : html`<span class="muted">None</span>`}</td>
      <td>${copy.count > 1 ? `${count(copy.count)} alike, in ` : ""}${copy.places.join(", ")}</td>
      <td>${canRank(copy) ? html`<a href="${`/uniques/rank?char=${character.charId}&spare=${
        encodeURIComponent(spareKey(copy))}`}">Use this one</a>` : html`<span class="muted">${copy.note}</span>`}</td>
      </tr>`)}</tbody></table>
    <p><a href="${`/uniques?char=${character.charId}#ranks`}">Back to the uniques</a></p></div>`;
}

/** The page that asks before a spare, or Deepwood Knots in its place if `byKnots`, are used up for a rank. `dust` is the
 * Shard Dust `character` can spend. */
export function uniqueRankPage(db: Database, character: AccountCharacter, spare: OwnedCopy, byKnots: boolean,
  dust: number) {
  const bonuses = byKnots ? [] : copyBonuses(db, spare);
  const item = db.item.get(spare.unique);
  return html`<div class="card"><h2>Raise the ${item?.name ?? `item ${spare.unique}`} to rank ${spare.rank}?</h2>
    <p>This uses up ${byKnots ? `${count(spare.knots)} Deepwood Knots` : `the spare copy from ${spare.places[0]}`} for good.
      It also costs ${count(spare.dust)} Shard Dust, and you have ${count(dust)}. That brings its
      rank bonus to ${spare.bonus}% on every copy your characters wear.
      The game does it within seconds while ${character.name} is online, or when ${character.name} next logs in.</p>
    ${bonuses.length ? html`<p>Its bonuses: ${bonuses.join(", ")}</p>` : ""}
    ${dust < spare.dust ? html`<p class="muted">You need ${count(spare.dust - dust)} more Shard Dust.</p>`
      : html`<form method="post" action="/uniques/rank" class="actions">
        <input type="hidden" name="char" value="${character.charId}">
        <input type="hidden" name="spare" value="${byKnots ? knotKey(spare) : spareKey(spare)}">
        <button type="submit">Use ${byKnots ? "them" : "it"} up</button></form>`}
    <p><a href="${copiesLink(character, spare.unique)}">Back to your copies</a></p></div>`;
}

/** The list of uniques, then the shadow gear sets. `account` is null for a visitor. */
export function uniquesPage(data: UniqueData, db: Database, pick: UniquePick, rows: UniqueRow[],
  shadow: (ShadowSet & { pieces: DbItem[] })[], account: UniquesAccount | null) {
  // Everything a class can wear of one tier, which no other choice narrows down.
  const most = pick.wearer && pick.tier ? rows.length : DATABASE_RESULTS;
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
      <select name="wearer" aria-label="Who can wear it" style="width: auto;">${option("", "Any wearer", !pick.wearer)}
        ${data.wearers.map((name) => option(name, `${name} can wear`, pick.wearer === name))}</select>
      <button type="submit">Show</button>
    </form>
    <p class="muted">${rows.length === 0 ? `No uniques match${shadow.length ? ", but some shadow gear does" : ""}.`
      : rows.length > most ? `${count(rows.length)} uniques match. Showing the first ${most}: `
        + "pick a tier or class, or search, to narrow it down."
      : `${count(rows.length)} ${rows.length === 1 ? "unique matches" : "uniques match"}.`}
      ${account ? ` You have ${count(account.marks)} Marks.` : ""}</p>
  </div>
  ${account ? html`${rankCard(db, account)}${synergyCard(db, account.synergies)}` : ""}
  ${rows.length ? html`<div class="card"><table class="data">
    <thead><tr><th></th><th>Unique</th><th>Skills</th><th>Price</th></tr></thead>
    <tbody>${rows.slice(0, most).map((row) => html`<tr><td class="pic">${itemIcon(row.item)}</td>
      <td><strong>${itemLink(row.item)}</strong>${rankBadge(account?.rank(row.id))}
        <div class="desc">${row.item.description.map(descriptionLine)}</div></td>
      <td>${row.skills.length ? row.skills.join(", ") : html`<span class="muted">Any</span>`}
        ${row.synergies.length ? html`<div>As ${pick.wearer}, pairs with: <label class="spoiler"><input type="checkbox"
          aria-label="Show the spoiler"><span>${row.synergies.map((pair) => pair.name).join(", ")}</span></label></div>`
        : ""}</td>
      <td>${price(row, account !== null)}</td></tr>`)}</tbody></table></div>` : ""}
  ${shadow.length ? shadowSets(shadow, account) : ""}`;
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
