// The Uniques page: every unique with its effect and bonuses, the skills it supports and its price, the shadow gear
// sets, an account's spare uniques and set pieces that can raise a rank, the pages that ask before either is spent, and
// what the account has given for its ranks.

import { html, raw } from "hono/html";
import { optionText } from "./accountViews.ts";
import { rankStats, UNIQUE_RANKS } from "./calc/status.ts";
import { canKnot, canRank, knotKey, type Merge, type OwnedCopy, spareKey } from "./crafting.ts";
import { DATABASE_RESULTS, descriptionLine, itemIcon, itemLink, option } from "./databaseViews.ts";
import { type Database, type DbItem, plainLine } from "./database.ts";
import { SLOTS } from "./databaseSearch.ts";
import type { AccountCharacter, RankEvent, WebRequest } from "./store.ts";
import {
  canWear, ENDGAME_TIER, type ShadowSet, type Synergy, UNIQUE_TIERS, type UniqueData, type UniquePick, type UniqueRow,
} from "./uniques.ts";
import { count, requestLog, time } from "./views.ts";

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
 * the game raises ranks with and its Deepwood Knots, every unique, set piece and Masterwork the account has, and the
 * changes to its ranks that wait for the game. */
export interface UniquesAccount {
  marks: number;
  synergies: Synergy[];
  rank: (id: number) => number;
  characters: AccountCharacter[];
  character: AccountCharacter | null;
  knots: number;
  copies: OwnedCopy[];
  requests: WebRequest[];
}

/** Whether a web request changes a rank. */
export const isRankRequest = ({ kind }: WebRequest) => kind === "UniqueRank" || kind === "UniqueMerge";

/** What a request that changes a rank does: F_WebUniqueRank's "<item>,<rank>,<spare or knots>", or F_WebUniqueMerge's
 * "<keep>,<item>:<copies>,...". */
export function rankRequestText(db: Database, { kind, arg }: WebRequest) {
  const [first, ...rest] = arg.split(",");
  if (kind === "UniqueMerge") {
    const copies = rest.reduce((sum, part) => sum + Number(part.split(":")[1]), 0);
    return `Give the Collector ${count(copies)} spare ${copies === 1 ? "copy" : "copies"} of ${count(rest.length)} ${
      rest.length === 1 ? "item" : "items"}`;
  }
  const name = db.item.get(Number(first))?.name ?? `item ${first}`, rank = Number(rest[0]);
  return rank > UNIQUE_RANKS.full ? `Give a spare copy of the ${name} toward rank ${rank}`
    : `Raise the ${name} to rank ${rank} with ${rest[1] === "knots" ? "Deepwood Knots" : "a spare copy"}`;
}

/** An item's rank, when the account has raised it. */
const rankBadge = (rank = 0) => rank ? html` <span class="badge">Rank ${rank}</span>` : "";

/** What sets one copy apart: its own bonuses, and its card slots if it has more than its original. */
const copyBonuses = (db: Database, { stack, unique }: OwnedCopy) => {
  const slots = stack.itemId === unique ? 0 : db.item.get(stack.itemId)?.slots;
  return [...slots ? [`${slots} card ${slots === 1 ? "slot" : "slots"}`] : [],
    ...stack.options.map(([option, value]) => optionText(db, option, value)),
    ...stack.ancient ? [`Ancient: ${optionText(db, ...stack.ancient)}`] : []];
};

/** The page with an account's copies of an item, for a character to raise its rank with. */
const copiesLink = (character: AccountCharacter, unique: number) =>
  `/uniques/rank?char=${character.charId}&item=${unique}`;

/** The items with a rank that an account owns, each once, from A to Z, with its `knots` Deepwood Knots counted in. One
 * is ready if it has a copy to use up that nobody put anything into, or enough knots. */
function ownedItems(db: Database, copies: OwnedCopy[], knots: number) {
  return [...Map.groupBy(copies, ({ unique }) => unique)].map(([id, of]) => {
    const spare = of.some((copy) => canRank(copy) && !copy.lost);
    return { id, item: db.item.get(id), rank: of[0].rank - 1, next: nextRank(of[0]), spare,
      copies: of.reduce((sum, copy) => sum + copy.count, 0), ready: spare || canKnot(of[0]) && knots >= of[0].knots };
  }).sort((a, b) => (a.item?.name ?? "").localeCompare(b.item?.name ?? "", "en-US"));
}

/** What an item's next rank takes: Shard Dust with a copy or, past the ranks that take any, more copies each time. */
const nextRank = ({ rank, dust, needs, given }: OwnedCopy) => dust ? `Rank ${rank}, ${count(dust)} Shard Dust`
  : `Rank ${rank}, ${count(given)} of ${count(needs)} ${needs === 1 ? "copy" : "copies"}`;

/** What a copy has to be to raise a rank. */
const UNUSABLE = "A copy has to be identified, and one that's worn, marked as a favorite or rented is never used up. If "
  + "it has cards in it, the Artisan has to take them out first.";

/** What the account owns, with how many copies of each: the ones with a copy to use up, then the rest, folded. */
function rankCard(db: Database, { characters, character, copies, knots, requests }: UniquesAccount) {
  const owned = ownedItems(db, copies, knots);
  const table = (items: typeof owned) => html`<table class="data">
    <thead><tr><th></th><th>Item</th><th>Copies</th><th>Next rank</th><th></th></tr></thead>
    <tbody>${items.map(({ id, item, rank, next, copies: n, spare, ready }) => html`<tr>
      <td class="pic">${item ? itemIcon(item) : ""}</td>
      <td><strong>${item ? itemLink(item) : `Item ${id}`}</strong>${rankBadge(rank)}</td>
      <td>${count(n)}</td>
      <td>${next}</td>
      <td><a href="${copiesLink(character!, id)}">${spare ? "Pick a copy" : ready ? "Use knots" : "See copies"}</a></td>
      </tr>`)}</tbody>
    </table>`;
  const [ready, rest] = [owned.filter((item) => item.ready), owned.filter((item) => !item.ready)];
  return html`<div class="card" id="ranks"><h2>Rank up your uniques, sets and Masterworks</h2>
    <p>Every unique, set piece and Masterwork has a rank for your whole account. Up to rank ${UNIQUE_RANKS.full}, a spare
      copy and some Shard Dust raise it by one, and each rank raises the item's own bonuses on any copy your characters
      wear: by ${UNIQUE_RANKS.bonus}% on uniques and shadow gear, and by ${UNIQUE_RANKS.set}% on other set pieces and
      Masterworks. Past that, there's no last rank. Rank 6 takes one copy, rank 7 two and so on, with no dust, and each
      rank adds half as much.
      ${knots ? `For a unique up to rank ${UNIQUE_RANKS.full}, Deepwood Knots can take the copy's place, and you have ${
        count(knots)}.` : ""} The <a href="/guide/loot">Loot guide</a> has the details. Pick the character to do it with:
      the game raises the rank within seconds while they're online, or when they next log in.</p>
    ${characters.length ? html`<nav class="journal-filters" aria-label="Character">${characters.map((ch) =>
      html`<a href="${`/uniques?char=${ch.charId}#ranks`}"${ch.charId === character?.charId
        ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>` : ""}
    ${requestLog("Waiting for the game", requests, (request) => rankRequestText(db, request),
      ({ charId }) => characters.some((ch) => ch.charId === charId && ch.online), ({ charId }) =>
        `Waiting for ${characters.find((ch) => ch.charId === charId)?.name ?? "that character"} to log in.`,
      "/crafting/cancel")}
    ${character ? html`<p><a href="${mergeLink(character)}">Merge all your spares at once</a> ·
      <a href="/uniques/history">What you've given so far</a></p>` : ""}
    ${!character ? html`<p class="muted">Make a character in the game first.</p>`
      : ready.length ? html`<h3>You have a spare or enough knots for these</h3>${table(ready)}`
      : html`<p class="muted">None of your items has an untouched spare now. ${UNUSABLE} ${rest.length
        ? `You can still give up a copy you've refined or worked on: open the rest of your items below and pick See
          copies.` : ""}</p>`}
    ${rest.length ? html`<details><summary>The rest of your items (${count(rest.length)})</summary>${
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

/** The page with every copy of an item the account has, to pick the one to use up for its next rank.
 * `copies` are its copies, at least one, and `knots` the Deepwood Knots `character` can spend. */
export function uniqueCopiesPage(db: Database, character: AccountCharacter, copies: OwnedCopy[], knots: number) {
  const [{ unique, rank, needs, given, dust, bonus }] = copies;
  const item = db.item.get(unique);
  return html`<div class="card"><h2>Your copies of ${item?.name ?? `item ${unique}`}</h2>
    ${item ? html`<div class="desc">${item.description.map(descriptionLine)}</div>` : ""}
    <p>${`It's at rank ${rank - 1}. Rank ${rank} uses up ${dust ? `one copy and ${count(dust)} Shard Dust`
      : needs === 1 ? "one copy" : `${count(needs)} copies, and you've given ${count(given)} so far`}. That brings its `
      + `rank bonus to ${bonus}% on every copy your characters wear${rankStats(rank) > rankStats(rank - 1)
        ? `, and gives whoever wears one All stats +${rankStats(rank)}` : ""}.${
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
        encodeURIComponent(spareKey(copy))}`}">Use this one</a>${copy.lost ? html`<br><span class="muted">${
        copy.lost}</span>` : ""}`
        : html`<span class="muted">${[copy.note, copy.lost].filter(Boolean).join(", ")}</span>`}</td>
      </tr>`)}</tbody></table>
    <p><a href="${`/uniques?char=${character.charId}#ranks`}">Back to the uniques</a></p></div>`;
}

/** The page that asks before a spare, or Deepwood Knots in its place if `byKnots`, are used up for a rank. `dust` is the
 * Shard Dust `character` can spend. */
export function uniqueRankPage(db: Database, character: AccountCharacter, spare: OwnedCopy, byKnots: boolean,
  dust: number) {
  const bonuses = byKnots ? [] : copyBonuses(db, spare);
  const item = db.item.get(spare.unique);
  const more = spare.needs - spare.given - 1;
  return html`<div class="card"><h2>${more ? "Give up a copy of" : "Raise"} the ${item?.name ?? `item ${spare.unique}`} ${
    more ? "toward" : "to"} rank ${spare.rank}?</h2>
    <p>This uses up ${byKnots ? `${count(spare.knots)} Deepwood Knots` : `the spare copy from ${spare.places[0]}`} for good.
      ${spare.dust ? `It also costs ${count(spare.dust)} Shard Dust, and you have ${count(dust)}.` : ""}
      ${more ? `Rank ${spare.rank} takes ${count(more)} more after that.`
        : `That brings its rank bonus to ${spare.bonus}% on every copy your characters wear.`}
      The game does it within seconds while ${character.name} is online, or when ${character.name} next logs in.</p>
    ${bonuses.length ? html`<p>Its bonuses: ${bonuses.join(", ")}</p>` : ""}
    ${spare.lost && !byKnots ? html`<p><strong>You'd lose this with it: ${spare.lost}.</strong></p>` : ""}
    ${dust < spare.dust ? html`<p class="muted">You need ${count(spare.dust - dust)} more Shard Dust.</p>`
      : html`<form method="post" action="/uniques/rank" class="actions">
        <input type="hidden" name="char" value="${character.charId}">
        <input type="hidden" name="spare" value="${byKnots ? knotKey(spare) : spareKey(spare)}">
        <button type="submit">Use ${byKnots ? "them" : "it"} up</button></form>`}
    <p><a href="${copiesLink(character, spare.unique)}">Back to your copies</a></p></div>`;
}

/** What a merge takes: how many copies of each item stay (`keep`), and of which tier (0 for all), slot, kind and wearer
 * ("" for any). The kind is "uniques", "masterworks", a set's name, or "" for uniques and sets. */
export interface MergePick { keep: number; tier: number; slot: string; kind: string; wearer: string }

/** The most copies of each item that the merge page offers to keep. */
export const MERGE_KEEPS = 5;

const mergeLink = (character: AccountCharacter) => `/uniques/merge?char=${character.charId}`;

/** The set a set piece belongs to, from the first line of its description, or "" for anything else. */
const setOf = (item: DbItem | undefined) => /Set: (.+)$/.exec(plainLine(item?.description[0] ?? ""))?.[1] ?? "";

/** Whether a merge is to take copies of an item. Masterworks have to be asked for, since their rolls can be what the
 * player keeps them for. A set piece passes for any wearer: only a unique's are known. */
export function inPick(data: UniqueData, db: Database, { tier, slot, kind, wearer }: MergePick, copy: OwnedCopy) {
  const item = db.item.get(copy.unique);
  const unique = data.uniques.find(({ id }) => id === copy.unique);
  const set = setOf(item);
  const isKind = kind === "masterworks" ? !unique && !set : kind === "uniques" ? !!unique
    : kind ? set === kind : !!unique || !!set;
  return !!item && isKind && (!tier || copy.tier === tier)
    && (!slot || !!SLOTS.find(({ value }) => value === slot)?.keeps(item))
    && (!wearer || !unique || canWear(unique, wearer));
}

/** The page that shows what merging an account's spares would do, before `character` does it. `copies` are all of the
 * account's, `plan` is what the pick comes to, and `dust` the Shard Dust the character can spend. */
export function uniqueMergePage(data: UniqueData, db: Database, character: AccountCharacter, copies: OwnedCopy[],
  pick: MergePick, plan: Merge[], dust: number) {
  const used = plan.reduce((sum, merge) => sum + merge.used, 0), cost = plan.reduce((sum, merge) => sum + merge.dust, 0);
  const sets = [...new Set(copies.map(({ unique }) => setOf(db.item.get(unique))))].filter(Boolean).sort();
  const after = ({ from, to, given }: Merge) => to > from ? `Rank ${from} to ${to}${given
    ? `, and ${count(given)} toward rank ${to + 1}` : ""}` : `${count(given)} toward rank ${to + 1}`;
  return html`<div class="card"><h2>Merge your spares</h2>
    <p>This gives the Collector every spare copy at once, for as many ranks as they and your Shard Dust are worth. It
      starts with the worst rolls, and you decide how many copies of each item stay, counting the ones you wear. It
      leaves alone:</p>
    <ul>
      <li>any copy that's worn, marked as a favorite, unidentified, carded or rented</li>
      <li>any you've had work done on: refined, re-forged, corrupted, attuned, given a card slot or an Essence, or with
        a bonus moved in or locked</li>
      <li>every Ancient one</li>
    </ul>
    <p>It can't tell which rolls you're after, so mark any copy you're saving as a favorite in the game first.
      Masterworks only go if you pick them below.</p>
    <form method="get" action="/uniques/merge" class="row"><input type="hidden" name="char" value="${character.charId}">
      <select name="keep" aria-label="Copies to keep" style="width: auto;">${Array.from({ length: MERGE_KEEPS },
        (_, i) => option(String(i + 1), `Keep ${i + 1} of each`, pick.keep === i + 1))}</select>
      <select name="tier" aria-label="Tier" style="width: auto;">${option("0", "Every tier", !pick.tier)}
        ${UNIQUE_TIERS.map((name, i) => option(String(i + 1), `Tier ${i + 1}, ${name}`, pick.tier === i + 1))}</select>
      <select name="slot" aria-label="Slot" style="width: auto;">${option("", "Any slot", !pick.slot)}
        ${SLOTS.map(({ value, label }) => option(value, label, pick.slot === value))}</select>
      <select name="kind" aria-label="Kind" style="width: auto;">${option("", "Uniques and sets", !pick.kind)}
        ${option("uniques", "Uniques only", pick.kind === "uniques")}
        ${option("masterworks", "Masterworks", pick.kind === "masterworks")}
        ${sets.map((name) => option(name, name, pick.kind === name))}</select>
      <select name="wearer" aria-label="Who can wear it" style="width: auto;">${option("", "Any wearer", !pick.wearer)}
        ${data.wearers.map((name) => option(name, `${name} can wear`, pick.wearer === name))}</select>
      <button type="submit">Show</button></form>
    ${!plan.length ? html`<p class="muted">There's no spare copy to merge${copies.some((copy) =>
      inPick(data, db, pick, copy) && !copy.note && !copy.lost && copy.dust > dust)
      ? ", or not enough Shard Dust for it" : ""}.</p>`
    : html`<table class="data">
      <thead><tr><th></th><th>Item</th><th>Copies</th><th>What goes</th><th>After</th></tr></thead>
      <tbody>${plan.map((merge) => {
        const item = db.item.get(merge.unique);
        return html`<tr><td class="pic">${item ? itemIcon(item) : ""}</td>
          <td><strong>${item ? itemLink(item) : `Item ${merge.unique}`}</strong></td><td>${count(merge.used)}</td>
          <td>${merge.goes.map((copy) => html`<div>${copyBonuses(db, copy).join(", ") || "No bonuses of its own"}
            <span class="muted">(${copy.places.join(", ")})</span></div>`)}</td>
          <td>${after(merge)}${merge.dust
            ? html`<br><span class="muted">${count(merge.dust)} Shard Dust</span>` : ""}</td></tr>`;
      })}</tbody></table>
      <form method="post" action="/uniques/merge" class="actions">
        <input type="hidden" name="char" value="${character.charId}">
        ${Object.entries(pick).map(([name, value]) => html`<input type="hidden" name="${name}" value="${value}">`)}
        <input type="hidden" name="copies" value="${used}">
        <button type="submit">Give up ${count(used)} ${used === 1 ? "copy" : "copies"}${
          cost ? ` and ${count(cost)} Shard Dust` : ""}</button></form>
      <p class="muted">There's no getting them back. The game merges them within seconds while ${character.name} is
        online, or when ${character.name} next logs in.</p>`}
    <p><a href="${`/uniques?char=${character.charId}#ranks`}">Back to the uniques</a></p></div>`;
}

/** What an account has given for its ranks, newest first. */
export function uniqueHistoryPage(db: Database, events: RankEvent[]) {
  return html`<div class="card"><h2>What you've given for your ranks</h2>
    ${events.length ? html`<table class="data">
      <thead><tr><th>When</th><th></th><th>Item</th><th>Given</th><th>Rank</th></tr></thead>
      <tbody>${events.map((event) => {
        const item = db.item.get(event.item);
        const given = [event.copies && `${count(event.copies)} ${event.copies === 1 ? "copy" : "copies"}`,
          event.knots && `${count(event.knots)} Deepwood Knots`, event.dust && `${count(event.dust)} Shard Dust`];
        return html`<tr><td>${time(event.at)}</td><td class="pic">${item ? itemIcon(item) : ""}</td>
          <td><strong>${item ? itemLink(item) : `Item ${event.item}`}</strong></td>
          <td>${given.filter(Boolean).join(", ")}</td>
          <td>${event.to > event.from ? `${event.from} to ${event.to}` : `Toward ${event.to + 1}`}</td></tr>`;
      })}</tbody></table>` : html`<p class="muted">Nothing yet. This list starts with the ranks you raise from
      now on.</p>`}
    <p><a href="/uniques#ranks">Back to the uniques</a></p></div>`;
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
