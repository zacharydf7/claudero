// The Uniques page: every unique with its effect and bonuses, the skills it supports and its price, the shadow gear
// sets, an account's spare uniques and set pieces that can raise a rank, and the pages that ask before either is spent.

import { html, raw } from "hono/html";
import { optionText } from "./accountViews.ts";
import { UNIQUE_RANKS } from "./calc/status.ts";
import { type RankSpare, spareKey } from "./crafting.ts";
import { DATABASE_RESULTS, descriptionLine, itemIcon, itemLink, option } from "./databaseViews.ts";
import type { Database, DbItem } from "./database.ts";
import type { AccountCharacter } from "./store.ts";
import {
  ENDGAME_TIER, type ShadowSet, UNIQUE_TIERS, type UniqueData, type UniquePick, type UniqueRow,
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
      <td><strong>${itemLink(item)}</strong>${rankBadge(account, item.id)}
        <div class="desc">${item.description.map(descriptionLine)}</div></td>
      <td>${set.name}</td><td>${count(set.price)} Marks${account
        ? html`<br><a href="/uniques/buy?item=${item.id}">Buy</a>` : ""}</td></tr>`))}</tbody></table></div>`;
}

/** What a signed-in account's Uniques page adds: its Marks, an item's rank by ID, the character the game raises ranks
 * with, and the spares it can use. */
export interface UniquesAccount {
  marks: number;
  rank: (id: number) => number;
  characters: AccountCharacter[];
  character: AccountCharacter | null;
  spares: RankSpare[];
}

/** An item's rank on the account, when it has raised it. */
const rankBadge = (account: UniquesAccount | null, id: number) =>
  account?.rank(id) ? html` <span class="badge">Rank ${account.rank(id)}</span>` : "";

const spareBonuses = (db: Database, { stack }: RankSpare) =>
  stack.options.map(([option, value]) => optionText(db, option, value)).join(", ");

/** The account's spares, each with where it is and what its next rank takes. */
function rankCard(db: Database, { characters, character, spares }: UniquesAccount) {
  return html`<div class="card" id="ranks"><h2>Rank up your uniques and sets</h2>
    <p>Every unique and set piece has a rank for your whole account, from 0 to ${UNIQUE_RANKS.most}. A spare copy and
      some Shard Dust raise it by one. Each rank raises the item's own bonuses on any copy your characters wear:
      by ${UNIQUE_RANKS.bonus}% on uniques and shadow gear, and by ${UNIQUE_RANKS.set}% on other set pieces. The
      <a href="/guide/loot">Loot guide</a> has the details. Pick the character to do it with: the game raises
      the rank within seconds while they're online, or when they next log in.</p>
    ${characters.length ? html`<nav class="journal-filters" aria-label="Character">${characters.map((ch) =>
      html`<a href="${`/uniques?char=${ch.charId}#ranks`}"${ch.charId === character?.charId
        ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>` : ""}
    ${spares.length ? html`<table class="data"><thead><tr><th></th><th>Spare copy</th><th>Where</th><th>Next rank</th>
      <th></th></tr>
      </thead><tbody>${spares.map((spare) => {
        const item = db.item.get(spare.stack.itemId);
        return html`<tr><td class="pic">${item ? itemIcon(item) : ""}</td>
          <td><strong>${item ? itemLink(item) : `Item ${spare.stack.itemId}`}</strong>
            <div class="desc">${spareBonuses(db, spare)}</div></td>
          <td>${spare.where}</td>
          <td>Rank ${spare.rank}, ${count(spare.dust)} Shard Dust</td>
          <td><a href="${`/uniques/rank?char=${character!.charId}&spare=${encodeURIComponent(spareKey(spare))}`}">Rank
            up</a></td></tr>`;
      })}</tbody></table>`
      : character ? html`<p class="muted">You have no spare that can raise a rank, in storage or on any character. One
        that's unidentified, worn, marked as a favorite, refined, re-forged or carded doesn't count, and neither does one
        already at rank ${UNIQUE_RANKS.most}.</p>` : html`<p class="muted">Make a character in the game first.</p>`}</div>`;
}

/** The page that asks before a spare is used up for a rank. `dust` is the Shard Dust `character` can spend. */
export function uniqueRankPage(db: Database, character: AccountCharacter, spare: RankSpare, dust: number) {
  const item = db.item.get(spare.unique);
  return html`<div class="card"><h2>Raise the ${item?.name ?? `item ${spare.unique}`} to rank ${spare.rank}?</h2>
    <p>This uses up the spare copy from ${spare.where} for good. It also costs ${count(spare.dust)} Shard Dust, and you
      have ${count(dust)}. That brings its rank bonus to ${spare.bonus}% on every copy your characters wear.
      The game does it within seconds while ${character.name} is online, or when ${character.name} next logs in.</p>
    ${spare.stack.options.length ? html`<p>Its bonuses: ${spareBonuses(db, spare)}</p>` : ""}
    ${dust < spare.dust ? html`<p class="muted">You need ${count(spare.dust - dust)} more Shard Dust.</p>`
      : html`<form method="post" action="/uniques/rank" class="actions">
        <input type="hidden" name="char" value="${character.charId}">
        <input type="hidden" name="spare" value="${spareKey(spare)}">
        <button type="submit">Use it up</button></form>`}
    <p><a href="${`/uniques?char=${character.charId}#ranks`}">Back to the uniques</a></p></div>`;
}

/** The list of uniques, then the shadow gear sets. `account` is null for a visitor. */
export function uniquesPage(data: UniqueData, db: Database, pick: UniquePick, rows: UniqueRow[],
  shadow: (ShadowSet & { pieces: DbItem[] })[], account: UniquesAccount | null) {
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
      ${account ? ` You have ${count(account.marks)} Marks.` : ""}</p>
  </div>
  ${account ? rankCard(db, account) : ""}
  ${rows.length ? html`<div class="card"><table class="data">
    <thead><tr><th></th><th>Unique</th><th>Skills</th><th>Price</th></tr></thead>
    <tbody>${rows.slice(0, DATABASE_RESULTS).map((row) => html`<tr><td class="pic">${itemIcon(row.item)}</td>
      <td><strong>${itemLink(row.item)}</strong>${rankBadge(account, row.id)}
        <div class="desc">${row.item.description.map(descriptionLine)}</div></td>
      <td>${row.skills.length ? row.skills.join(", ") : html`<span class="muted">Any</span>`}</td>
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
