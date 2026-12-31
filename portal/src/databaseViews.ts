import { html, raw } from "hono/html";
import { actName } from "./acts.ts";
import { type AlbumData, binderHref } from "./album.ts";
import { type Database, type DbItem, type DbMap, type DbMonster, effectPattern, raceName } from "./database.ts";
import type { RandomGear } from "./crafting.ts";
import {
  type DatabaseFound, type DatabaseKind, type DatabasePick, FILTERS, isFiltered, pickAddress, picksAny,
} from "./databaseSearch.ts";
import { alsoFound, DROPS_COUNTED_FROM, type DropRow, type MonsterYou } from "./drops.ts";
import type { HuntItem } from "./hunt.ts";
import type { ItemRow, ItemUses } from "./items.ts";
import { SHOWN, type ObtainableKind, type Seen } from "./obtainable.ts";
import type { ItemHolding } from "./store.ts";
import { NO_SLOW_SPAWNS, RESPAWN_SCRIPT, respawnStatus, waitText, type SlowSpawns } from "./respawnViews.ts";
import { riftDate, riftState, type RiftState, type Theme } from "./rifts.ts";
import { count, huntPlace, time } from "./views.ts";

/** How many matches a search shows. */
export const DATABASE_RESULTS = 50;

const DATABASE_KINDS: { kind: DatabaseKind; label: string }[] = [
  { kind: "items", label: "Items" }, { kind: "monsters", label: "Monsters" }, { kind: "maps", label: "Maps" }];

const TYPES: Record<string, string> = {
  Healing: "Healing item", Usable: "Usable item", Delayconsume: "Usable item", Etc: "Miscellaneous", Armor: "Armor",
  Weapon: "Weapon", Card: "Card", Petegg: "Pet egg", Petarmor: "Pet armor", Ammo: "Ammunition", Cash: "Cash Shop item",
  ShadowGear: "Shadow gear",
};
const SUBTYPES: Record<string, string> = {
  "1hSword": "One-handed sword", "2hSword": "Two-handed sword", "1hSpear": "One-handed spear",
  "2hSpear": "Two-handed spear", "1hAxe": "One-handed axe", "2hAxe": "Two-handed axe", "2hStaff": "Two-handed staff",
  Musical: "Instrument", Huuma: "Huuma shuriken", Gatling: "Gatling gun", Grenade: "Grenade launcher",
  Throwweapon: "Throwing weapon", Enchant: "Enchantment",
};
const LOCATIONS: Record<string, string> = {
  Head_Top: "Upper headgear", Head_Mid: "Middle headgear", Head_Low: "Lower headgear", Armor: "Armor",
  Right_Hand: "Weapon", Left_Hand: "Shield", Both_Hand: "Both hands", Garment: "Garment", Shoes: "Footgear",
  Both_Accessory: "Accessory", Right_Accessory: "Accessory", Left_Accessory: "Accessory", Ammo: "Ammunition",
  Costume_Head_Top: "Costume upper headgear", Costume_Head_Mid: "Costume middle headgear",
  Costume_Head_Low: "Costume lower headgear", Costume_Garment: "Costume garment", Shadow_Weapon: "Shadow weapon",
  Shadow_Armor: "Shadow armor", Shadow_Shield: "Shadow shield", Shadow_Shoes: "Shadow footgear",
  Shadow_Right_Accessory: "Shadow accessory", Shadow_Left_Accessory: "Shadow accessory",
};
const KINDS = { normal: "", boss: "Boss", mvp: "MVP" };

function itemType(item: DbItem) {
  const type = TYPES[item.type] ?? item.type;
  return item.sub ? `${SUBTYPES[item.sub] ?? item.sub} (${type.toLowerCase()})` : type;
}

/** "Fire 2": a monster's element and its level. */
function element(monster: DbMonster) {
  return `${monster.element} ${monster.elementLevel}`;
}

export function itemIcon(item: DbItem) {
  return item.icon
    ? html`<img class="db-icon" src="/img/item/${item.icon}.png" alt="" width="24" height="24" loading="lazy">`
    : html`<span class="db-icon"></span>`;
}

function monsterPicture(monster: DbMonster, size: "small" | "large") {
  return monster.picture
    ? html`<img class="db-${size}" src="/img/monster/${monster.picture}.png" alt="" loading="lazy">`
    : html`<span class="db-${size}"></span>`;
}

export const itemLink = (item: DbItem) => html`<a href="/database/items/${item.id}">${item.name}</a>`;
export const monsterLink = (monster: DbMonster) => html`<a href="/database/monsters/${monster.id}">${monster.name}</a>`;
const mapLink = (place: DbMap) => html`<a href="/database/maps/${place.map}">${huntPlace(place)}</a>`;

// An event's own monster's or item's pill: whether the event is running, or else whether the entry stays all year.
const EVENT_PILL = { running: "running", open: "over, still here", over: "over" };

function eventPill(seen: Seen) {
  if (!seen.event) return "";
  const { name, state } = seen.event;
  return html` <span class="pill ${state === "over" ? "muted" : "up"}">${name} event ${EVENT_PILL[state]}</span>`;
}

// The note on a page search leaves out, since players can't come across what it shows.
const hiddenNote = (seen: Seen, why: string) =>
  seen.hidden ? html`<p class="muted">${why}, so search leaves it out.</p>` : "";

// A Memory Rift map's pill: whether its act's rift opens onto it this week, or from when.
export function riftPill(db: Database, map: string) {
  const state = riftState(db, map);
  if (!state) return "";
  return state.open === "later" ? html` <span class="pill muted">Opens ${riftDate(state.from)}</span>`
    : html` <span class="pill up">${state.open === "always" ? "Always open" : "Open this week"}</span>`;
}

/** A featured rift map's pill, which says what's different there. */
export const themePill = (theme?: Theme) => theme ? html` <span class="pill" title="Until Monday: ${theme.says}">${
  theme.name}</span>` : "";

/** A monster's pill where a page says what drops an item: whether it's in a rift open this week, or, when it lives only
 * in rifts that are all closed, when the first of them opens. */
export function monsterRiftPill(db: Database, monster: DbMonster) {
  const states = monster.maps.map(([map]) => riftState(db, map));
  const rifts = states.filter((state): state is RiftState => state !== null);
  if (rifts.some((state) => state.open !== "later")) return html` <span class="pill up">In an open rift</span>`;
  if (!rifts.length || rifts.length < states.length) return "";
  const opens = Math.min(...rifts.filter((state): state is RiftState & { open: "later" } => state.open === "later")
    .map((state) => state.from.getTime()));
  return html` <span class="pill muted">Rift opens ${riftDate(new Date(opens))}</span>`;
}

/**
 * One line of a client description: each ^RRGGBB code colors the text after it, and ^000000 goes back to the page's
 * own color. A line that is only a white underscore is the client's way of leaving a blank line.
 */
export function descriptionLine(line: string) {
  if (/^\^ffffff_\^000000$/i.test(line)) return html`<br>`;
  const parts = line.split(/\^([0-9a-fA-F]{6})/);
  let color = "000000";
  const spans: ReturnType<typeof html>[] = [];
  parts.forEach((part, i) => {
    if (i % 2 === 1) color = part.toLowerCase();
    else if (part) spans.push(color === "000000" ? html`${part}` : html`<span style="color: #${color}">${part}</span>`);
  });
  return html`<div>${spans}</div>`;
}

export function facts(rows: [string, unknown][]) {
  return html`<dl class="facts">${rows.filter(([, value]) => value !== undefined && value !== "")
    .map(([label, value]) => html`<div><dt>${label}</dt><dd>${value}</dd></div>`)}</dl>`;
}

/** A choice in a <select>. */
export const option = (value: string, label: string, picked: boolean) =>
  html`<option value="${value}"${picked ? raw(" selected") : ""}>${label}</option>`;

/** The filters of a kind's search, and a level range: a monster's own, or the one an item needs. */
function filterBar(pick: DatabasePick) {
  const level = pick.kind === "items" ? "required level" : "level";
  return html`<div class="row" style="margin-top: .5rem;">
      ${FILTERS[pick.kind].map(({ name, label, any, choices }) => html`<select name="${name}" aria-label="${label}"
        style="width: auto;">${option("", any, false)}${choices.map((choice) =>
          option(choice.value, choice.label, pick.filters.get(name) === choice.value))}</select>`)}
      <label>${pick.kind === "items" ? "Required level" : "Level"}
        <input type="number" name="from" min="0" max="999" value="${pick.from ?? ""}" placeholder="any"
        aria-label="Lowest ${level}" style="width: 5rem;"></label>
      <label>to <input type="number" name="to" min="0" max="999" value="${pick.to ?? ""}" placeholder="any"
        aria-label="Highest ${level}" style="width: 5rem;"></label>
      ${picksAny(pick) ? html`<a href="/database?kind=${pick.kind}">Clear</a>` : ""}
    </div>`;
}

/** The kinds to search and a box for the name; for items, a choice of searching names or effects. The search page
 * passes its `pick`: its tab is the current page, the box holds its search and takes the focus, and the filters show.
 * An entry's page passes none. */
const searchBar = (kind: DatabaseKind, pick?: DatabasePick) => html`<nav class="tabs"
    aria-label="What to search">${DATABASE_KINDS.map((k) => html`<a
      href="/database?kind=${k.kind}${pick?.search ? `&q=${encodeURIComponent(pick.search)}` : ""}"${
      k.kind === kind ? html` class="here" aria-current="${pick ? "page" : "true"}"` : ""}>${k.label}</a>`)}</nav>
    <form method="get" action="/database"><div class="row">
      <input type="hidden" name="kind" value="${kind}">
      <input name="q" value="${pick?.search ?? ""}" placeholder="${kind === "items"
        ? "Part of a name, or whole words from an effect" : "Part of a name"}" aria-label="${
        kind === "items" ? "Search for" : "Name"}" style="flex: 1; width: auto;"${pick ? raw(" autofocus") : ""}>
      ${kind === "items" ? html`<select name="in" aria-label="Search in" style="width: auto;">
        ${option("", "Names", false)}${option("effects", "Effects", !!pick?.effects)}</select>` : ""}
      <button type="submit">Search</button></div>
      ${pick && kind !== "maps" ? filterBar(pick) : ""}
    </form>`;

/** The search bar atop an entry's page, set to the entry's kind. */
const entrySearch = (kind: DatabaseKind) => html`<div class="card">${searchBar(kind)}</div>`;

/** A line with each match of `pattern` marked. */
export function marked(line: string, pattern: RegExp) {
  const parts: (string | ReturnType<typeof html>)[] = [];
  let last = 0;
  for (const match of line.matchAll(new RegExp(pattern.source, "giu"))) {
    parts.push(line.slice(last, match.index), html`<mark>${match[0]}</mark>`);
    last = match.index + match[0].length;
  }
  parts.push(line.slice(last));
  return parts;
}

/** The slots a card goes into or gear is worn on, as "Shield, Garment". */
const slotNames = (item: DbItem) => [...new Set(item.locations?.map((l) => LOCATIONS[l] ?? l))].join(", ");

/** Links to the pages before and after `page`, each at its `address`, when there are more `pages` than one. */
export function pager(page: number, pages: number, address: (page: number) => string) {
  if (pages < 2) return "";
  return html`<nav class="row" aria-label="Result pages">
    ${page > 1 ? html`<a href="${address(page - 1)}">Previous</a>` : ""}
    <span class="muted">Page ${page} of ${pages}</span>
    ${page < pages ? html`<a href="${address(page + 1)}">Next</a>` : ""}</nav>`;
}

/** The search page: a box, the kinds to search, their filters and what matched, a page at a time. Items found by their
 * effects show the lines that matched. */
export function databasePage(db: Database, asked: DatabasePick, found: DatabaseFound,
  seen: (kind: ObtainableKind, id: number) => Seen) {
  const { kind, search } = asked;
  const matches = (found.items ?? found.monsters ?? found.maps ?? []).length;
  const pages = Math.max(1, Math.ceil(matches / DATABASE_RESULTS));
  const pick = { ...asked, page: Math.min(asked.page, pages) };
  const links = pager(pick.page, pages, (page) => pickAddress(pick, page));
  const label = DATABASE_KINDS.find((k) => k.kind === kind)!.label.toLowerCase();
  const pattern = found.lines && effectPattern(search);
  const shown = <T>(entries: T[] | undefined) =>
    (entries ?? []).slice((pick.page - 1) * DATABASE_RESULTS, pick.page * DATABASE_RESULTS);
  const items = shown(found.items);
  const monsters = shown(found.monsters);
  const maps = shown(found.maps);
  return html`<div class="card">
    ${searchBar(kind, pick)}
    ${picksAny(pick)
      ? html`<p class="muted">${matches === 0
          ? search ? `No ${label}${isFiltered(pick) ? " with these filters" : ""} have "${search}" in their ${
            pick.effects ? "effects" : "names"}.` : `No ${label} match these filters.`
          : `${count(matches)} ${matches === 1 ? label.replace(/s$/, "") + " matches" : label + " match"}.`}</p>`
      : html`<p class="muted">Every item players can get, every monster they can meet and every map with monsters:
          stats, the client's descriptions, this server's drop chances and where each monster spawns.</p>`}
  </div>
  ${items.length ? html`<div class="card"><table class="data">
      <thead><tr><th></th><th>Name</th><th>Type</th><th>Required level</th><th>ID</th></tr></thead>
      <tbody>${items.map((item) => html`<tr><td class="pic">${itemIcon(item)}</td>
        <td>${itemLink(item)}${eventPill(seen("items", item.id))}${pattern && found.lines!.get(item.id)!.map((line) =>
          html`<div class="muted">${marked(line, pattern)}</div>`)}</td>
        <td>${itemType(item)}${slotNames(item) ? html`<div class="muted">${slotNames(item)}</div>` : ""}</td>
        <td>${item.level ?? ""}</td><td>${item.id}</td></tr>`)}</tbody></table>${links}</div>` : ""}
  ${monsters.length ? html`<div class="card"><table class="data">
      <thead><tr><th></th><th>Name</th><th>Level</th><th>Element</th><th>Race</th><th>Size</th><th></th></tr></thead>
      <tbody>${monsters.map((monster) => html`<tr>
        <td class="pic">${monsterPicture(monster, "small")}</td>
        <td>${monsterLink(monster)}${eventPill(seen("monsters", monster.id))}</td>
        <td>${monster.level}</td>
        <td>${element(monster)}</td><td>${raceName(monster.race)}</td><td>${monster.size}</td>
        <td>${KINDS[monster.kind]}</td></tr>`)}</tbody></table>${links}</div>` : ""}
  ${maps.length ? html`<div class="card"><table class="data">
      <thead><tr><th>Map</th><th>Act</th><th>Power</th><th>Monsters</th></tr></thead>
      <tbody>${maps.map((place) => html`<tr>
        <td><a href="/database/maps/${place.map}">${place.name}</a>${riftPill(db, place.map)}</td>
        <td>${place.act ?? ""}</td>
        <td>${place.power ?? ""}</td><td>${place.monsters.some(([, n]) => n)
          ? count(place.monsters.reduce((sum, [, n]) => sum + n, 0)) : "Instance"}</td></tr>`)}
      </tbody></table>${links}</div>` : ""}`;
}

/** Where the account keeps an item, as "You have 5: 3 in Kafra storage, 2 on Suyin (1 equipped)". */
function holdingsLine(holdings: ItemHolding[]) {
  // The item and its copies with other card slots come as holdings of their own, so add up those in one place.
  const places = new Map<string, ItemHolding>();
  for (const { place, tab, character, ...holding } of holdings) {
    const key = `${place} ${tab} ${character}`;
    const other = places.get(key);
    places.set(key, { place, tab, character, ...holding, amount: holding.amount + (other?.amount ?? 0),
      equipped: holding.equipped + (other?.equipped ?? 0) });
  }
  const total = holdings.reduce((sum, holding) => sum + holding.amount, 0);
  if (!total) return html`<p class="muted">You have none.</p>`;
  return html`<p><strong>You have ${count(total)}:</strong> ${holdingPlaces([...places.values()])}.
    <span class="muted">Counts are as the game last saved them.</span></p>`;
}

/** Each place in `holdings`, as "3 in Kafra storage, 2 on Suyin (1 equipped)". */
export function holdingPlaces(holdings: ItemHolding[]) {
  const places = holdings.map((h) => {
    const amount = count(h.amount);
    if (h.place === "storage") return html`${amount} in Kafra storage`;
    if (h.place === "locker") return html`${amount} in your locker "${h.locker}"`;
    if (h.place === "cart") return html`${amount} in ${h.character}'s cart`;
    return html`${amount} on ${h.character}${h.equipped ? ` (${count(h.equipped)} equipped)` : ""}`;
  });
  return places.map((place, i) => html`${i ? ", " : ""}${place}`);
}

/** A row's other items, zeny and Marks, as "50 Fluff, 20 Cobweb and 20,000 zeny". */
function costList(db: Database, row: ItemRow) {
  const parts = [...(row.cost ?? []).map(([id, amount]) => {
    const item = db.item.get(id);
    return html`${count(amount)} ${item ? itemLink(item) : `item ${id}`}`;
  }), ...row.zeny ? [html`${count(row.zeny)} zeny`] : [], ...row.marks ? [html`${count(row.marks)} Marks`] : []];
  return parts.map((part, i) => html`${i === 0 ? "" : i === parts.length - 1 ? " and " : ", "}${part}`);
}

function rowFor(db: Database, row: ItemRow) {
  const item = row.item === undefined ? undefined : db.item.get(row.item);
  const what = item ? itemLink(item) : row.name;
  return html`${row.how}${what ? html`: ${what}` : ""}`;
}

const rowWhere = (row: ItemRow) =>
  html`${row.where}${row.note ? html`<br><span class="muted">${row.note}</span>` : ""}`;

/** What in the game asks for the item: quests, crafting, trades and donations. */
function usedFor(db: Database, rows: ItemRow[]) {
  return html`<div class="card">
    <h2>Used for</h2>
    ${rows.length ? html`<table class="data">
        <thead><tr><th>For</th><th>Takes</th><th>Where</th></tr></thead>
        <tbody>${rows.map((row) => {
          const others = costList(db, row);
          return html`<tr><td>${rowFor(db, row)}</td><td>${row.amount === undefined ? "—" : count(row.amount)}${
            others.length ? html`, with ${others}` : ""}</td><td>${rowWhere(row)}</td></tr>`;
        })}</tbody></table>`
      : html`<p class="muted">No quest, crafting job or trade asks for it.</p>`}
  </div>`;
}

/** Where the item comes from besides the monsters' drop lists: quests, shops, crafting and extra loot. */
function obtainedFrom(db: Database, rows: ItemRow[]) {
  return html`<div class="card">
    <h2>Obtained from</h2>
    <table class="data">
      <thead><tr><th>From</th><th>Gives</th><th>Costs</th><th>Where</th></tr></thead>
      <tbody>${rows.map((row) => {
        const costs = costList(db, row);
        return html`<tr><td>${rowFor(db, row)}</td><td>${count(row.amount ?? 1)}</td><td>${costs.length ? costs
          : "—"}</td><td>${rowWhere(row)}</td></tr>`;
      })}</tbody></table>
  </div>`;
}

/**
 * Where to find a unique or set piece, from hunt.json: the level range it drops from and the easiest places for it,
 * the event's maps and drop chances, and the power of the place it's crafted. Its monsters too when the page has no
 * droppers (`dropped` false): a script drop isn't on any drop list. Nothing when it has none of these.
 */
function whereToFind({ roll, event, crafted, monsters: hunted }: HuntItem, dropped: boolean) {
  const monsters = dropped ? undefined : hunted;
  if (!roll && !event && !crafted && !monsters) return "";
  return html`<div class="card">
    <h2>Where to find it</h2>
    ${roll
      ? html`<p>Drops from ${roll.elite ? "elites and bosses" : "any monster"} of level ${roll.low}${roll.high >= 999
          ? " and up" : ` to ${roll.high}`}.
          ${roll.places.length ? "The easiest places for it:" : ""}</p>
        ${roll.places.length
          ? html`<ul class="files">${roll.places.map((place) => html`<li>${huntPlace(place)}</li>`)}</ul>`
          : ""}
        ${roll.total > roll.places.length
          ? html`<p class="muted">And ${roll.total - roll.places.length} more places with stronger monsters.</p>`
          : ""}`
      : ""}
    ${monsters
      ? html`<p>It still drops from these monsters:</p>
        <ul class="files">${monsters.map((monster) => html`<li>
          ${monster.name} (level ${monster.level}${monster.boss ? ", boss" : ""}): ${monster.chance}% each kill,
          ${monster.places.length ? html`in ${monster.places.map(huntPlace).join(", ")}` : "not on any hunting map"}${
            monster.total > monster.places.length
              ? html`, and ${monster.total - monster.places.length} more places` : ""}
        </li>`)}</ul>`
      : ""}
    ${event ? html`<p>${event.text}. Event maps: ${event.places.map(huntPlace).join(", ")}.</p>` : ""}
    ${crafted ? html`<p>${crafted.text}. Where to go: ${huntPlace(crafted.place)}.</p>` : ""}
  </div>`;
}

/** The monsters that drop random gear, such as "Monsters of level 25 to 44, or elites of level 1 to 24". */
export function randomDroppers({ low, high, elites }: RandomGear) {
  const levels = (from: number, to: number | null) => `level ${from} ${to === null ? "and up" : `to ${to}`}`;
  return `Monsters of ${levels(low, high)}${elites ? `, or elites of ${levels(...elites)}` : ""}`;
}

/**
 * An item's page, with what uses it and where it comes from (`uses`), and where to find it when hunt.json knows it
 * (`found`) or monsters drop it at random (`random`); `holdings` says where the signed-in account keeps it, and is null
 * for a visitor. `attuned` is the Masterwork it was attuned from, and `set` the album set it belongs to.
 */
export function itemPage(db: Database, uses: ItemUses, item: DbItem, found: HuntItem | undefined,
  holdings: ItemHolding[] | null, seen: Seen = SHOWN, random?: RandomGear, attuned?: DbItem,
  set?: AlbumData["sets"][number]) {
  const drops: [number, number, string | null][] = [
    ...(item.drops ?? []).map(([id, chance]): [number, number, null] => [id, chance, null]), ...item.questDrops ?? []];
  const droppers = drops.flatMap(([id, chance, quest]) => {
    const monster = db.monster.get(id);
    return monster ? [{ monster, chance, quest }] : [];
  });
  const sources = uses.sources[item.id] ?? [];
  return html`${entrySearch("items")}<div class="card">
    <div class="db-head">
      ${item.picture ? html`<img class="db-picture" src="/img/picture/${item.picture}.webp" alt="">` : itemIcon(item)}
      <div>
        <h1>${item.name}${item.slots ? ` [${item.slots}]` : ""}${eventPill(seen)}</h1>
        <p class="muted">${itemType(item)} · ID ${item.id}</p>
        ${hiddenNote(seen, "Nothing in the game gives this item")}
        ${facts([[item.type === "Card" ? "Goes into" : "Equips on", slotNames(item)],
          ["Album set", set && html`<a href="${binderHref(item.id)}">${set.name}</a>`],
          ["Attack", item.attack], ["Defense", item.defense], ["Weapon level", item.weaponLevel],
          ["Range", item.type === "Weapon" ? item.range : undefined], ["Required level", item.level],
          ["Weight", item.weight], ["Sells for", item.sell ? `${count(item.sell)} zeny` : undefined],
          ["Refinable", item.locations && item.type !== "Card" ? (item.refineable ? "Yes" : "No") : undefined]])}
        ${holdings ? holdingsLine(holdings) : ""}
      </div>
    </div>
    ${item.description.length ? html`<div class="desc">${item.description.map(descriptionLine)}</div>` : ""}
  </div>
  <div class="card">
    <h2>Dropped by</h2>
    ${droppers.length ? html`<table class="data">
        <thead><tr><th></th><th>Monster</th><th>Level</th><th>Chance</th></tr></thead>
        <tbody>${droppers.map(({ monster, chance, quest }) => html`<tr>
          <td class="pic">${monsterPicture(monster, "small")}</td>
          <td>${monsterLink(monster)}${monsterRiftPill(db, monster)}</td><td>${monster.level}</td><td>${chance}%${quest
            ? html` <span class="muted">only while on the quest <em>${quest}</em></span>` : ""}</td></tr>`)}
        </tbody></table>`
      : random || attuned ? "" : html`<p class="muted">No monster on the server's maps has it on its drop list.</p>`}
    ${random ? html`<p>${randomDroppers(random)}${random.elites ? "," : ""} can ${droppers.length ? "also " : ""}drop it,
      often with random bonuses.</p>` : ""}
    ${attuned ? html`<p>You make it by <a href="/guide/crafting#attuning-a-masterwork">attuning</a> the
      ${itemLink(attuned)}.</p>` : ""}
  </div>
  ${found ? whereToFind(found, droppers.length > 0) : ""}
  ${sources.length ? obtainedFrom(db, sources) : ""}
  ${usedFor(db, uses.uses[item.id] ?? [])}`;
}

const monsterHref = (id: number, charId: number | undefined, map: string | null) => {
  const query = new URLSearchParams();
  if (charId) query.set("char", String(charId));
  if (map) query.set("map", map);
  return `/database/monsters/${id}${query.size ? `?${query}` : ""}`;
};

const chanceText = (chance: number) => `${Math.round(chance * 10000) / 100}%`;
const minutesText = (seconds: number) => `${Math.ceil(seconds / 60)} min`;
const expectedText = (expected: number) => expected < 10 ? String(Math.round(expected * 10) / 10)
  : count(Math.round(expected));

// What raises the chosen character's chances at the monster's drops on the chosen map.
function bonusList(db: Database, you: MonsterYou) {
  const bonuses = you.bonuses!;
  const name = you.character!.name;
  const place = you.map ? db.mapNames[you.map] ?? you.map : null;
  const { streak, shrine } = bonuses;
  return html`<ul>
    <li>Item Find from ${name}'s gear: <strong>+${bonuses.itemFind}%</strong></li>
    ${you.tier ? html`<li>Bestiary (${you.tier}): <strong>+${bonuses.bestiary}%</strong></li>` : ""}
    ${place ? html`<li>Map Stars on ${place}: <strong>+${bonuses.stars}%</strong></li>` : ""}
    ${streak ? html`<li>Hunting streak on ${place} (${count(streak.kills)} kills): <strong>+${streak.percent}%</strong>,
      ${streak.paused ? `${minutesText(streak.left)} left, paused while ${name} is logged out`
        : `about ${minutesText(streak.left)} left`}</li>` : ""}
    ${shrine ? html`<li>The Shrine of Plenty's blessing: <strong>+${shrine.percent}%</strong>,
      ${minutesText(shrine.left)} left</li>` : ""}
    <li>Card luck, on each card's row: it grows with each kill that misses the card, up to ${1 + you.cardLuckMax / 100}
      times its chance, and resets when the card drops.</li>
  </ul>`;
}

// The signed-in account's kills of the monster, and what raises a character's chances at its drops on one map.
function yourHunting(db: Database, monster: DbMonster, you: MonsterYou) {
  const charId = you.character?.charId;
  const maps = monster.maps.map(([map]) => map);
  const name = you.character?.name;
  return html`<div class="card">
    <h2>Your hunting</h2>
    ${you.tier ? html`<p>${you.slain ? html`You've defeated <strong>${count(you.slain)}</strong>.`
      : "You haven't defeated one yet."} Bestiary: ${you.tier}.${you.vows === null ? "" : html` Best in the
      <a href="/guide/reckoning">Reckoning Ring</a>: ${you.vows} ${you.vows === 1 ? "vow" : "vows"} kept.`}</p>` : ""}
    ${you.characters.length > 1 ? html`<nav class="journal-filters" aria-label="Character">${you.characters.map((ch) =>
      html`<a href="${monsterHref(monster.id, ch.charId, you.map)}"${ch.charId === charId
        ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>` : ""}
    ${maps.length > 1 ? html`<nav class="journal-filters" aria-label="Map">${maps.map((map) =>
      html`<a href="${monsterHref(monster.id, charId, map)}"${map === you.map
        ? raw(' class="here" aria-current="page"') : ""}>${db.mapNames[map] ?? map}</a>`)}</nav>` : ""}
    ${you.bonuses ? html`<p>What raises ${name}'s chances${you.map ? ` on ${db.mapNames[you.map] ?? you.map}` : ""},
      added together:</p>
      ${bonusList(db, you)}
      <p class="muted">Item Find and streaks are as of ${name}'s last save. Not counted: Bubble Gum,
        the Haunted Woods' Witching Hour and an elite's higher drop rates. Bonuses can't raise a chance past
        ${you.dropCap / 100}%, unless the drop's listed chance is already higher. Item Find from Legacy, the card album,
        mastery and collections isn't in the list above: it raises only the uniques this monster
        drops (their chances on this page include it) and the extra loot every kill rolls.</p>`
      : html`<p class="muted">Make a character in the game to see your chances here.</p>`}
  </div>`;
}

function droppedCell(row: DropRow) {
  return html`${count(row.dropped)}${!row.expected ? "" : html` <span class="muted">(about ${
    expectedText(row.expected)} expected)</span>`}`;
}

// The extra loot that dropped for the account from the monster.
function alsoFoundCard(db: Database, you: MonsterYou) {
  const found = alsoFound(you.record).flatMap(([id, amount]) => {
    const item = db.item.get(id);
    return item ? [{ item, amount }] : [];
  });
  return found.length ? html`<div class="card">
    <h2>Also found</h2>
    <p class="muted">What dropped for you since ${DROPS_COUNTED_FROM} from the extra loot every kill rolls besides the
      drop list, such as shards, keys and uniques. An item on the drop list can drop this way too, and only those
      extra drops count here.</p>
    <table class="data">
      <thead><tr><th></th><th>Item</th><th>Dropped for you</th></tr></thead>
      <tbody>${found.map(({ item, amount }) => html`<tr><td class="pic">${itemIcon(item)}</td><td>${itemLink(item)}</td>
        <td>${count(amount)}</td></tr>`)}</tbody></table>
  </div>` : "";
}

/** A zone that reaches no farther than this from its middle, in cells, shows as a dot, or it would be hard to see. */
const DOT_REACH = 4;
/** A monster with zones on more maps than this, such as the plants in the Memory Rifts, keeps them folded away, and
 * their pictures only load when they're opened. */
const SPAWN_MAPS_OPEN = 6;

/** A minimap with the parts of the map a monster spawns in marked on it, the more monsters to a cell the stronger, and
 * only over ground it can stand on; nothing for a map it spawns all over. `n` is how many of it the map has. */
function spawnMap(monster: DbMonster, place: DbMap, n: number) {
  const zones = monster.zones?.[place.map];
  if (!zones || !place.minimap || !place.size) return "";
  const [width, height] = place.size;
  // The minimap is square, with the map in the middle.
  const side = Math.max(width, height);
  const [left, top] = [(side - width) / 2, (side - height) / 2];
  const shapes = zones.map(([x, y, xReach, yReach, amount]) => ({ x: left + x, y: top + height - 1 - y, xReach, yReach,
    crowding: amount / ((2 * xReach + 1) * (2 * yReach + 1)) }));
  const dots = shapes.filter(({ xReach, yReach }) => xReach <= DOT_REACH && yReach <= DOT_REACH);
  const areas = shapes.filter((shape) => !dots.includes(shape));
  const most = Math.max(...areas.map(({ crowding }) => crowding));
  const anywhere = n - zones.reduce((sum, zone) => sum + zone[4], 0);
  const mask = `walk-${place.map}`;
  return html`<figure class="spawn-map">
    <svg viewBox="0 0 ${side} ${side}" role="img" aria-label="Where ${monster.name} spawns on ${place.name}">
      <mask id="${mask}"><image href="/img/walk/${place.map}.png" width="${side}" height="${side}"/></mask>
      <image href="/img/map/${place.minimap}.webp" width="${side}" height="${side}"/>
      <g mask="url(#${mask})">${areas.map((s) => html`<rect x="${s.x - s.xReach}" y="${s.y - s.yReach}" width="${
        2 * s.xReach + 1}" height="${2 * s.yReach + 1}" opacity="${
        (0.35 + 0.4 * Math.sqrt(s.crowding / most)).toFixed(2)}"/>`)}</g>
      ${dots.map((s) => html`<circle cx="${s.x + 0.5}" cy="${s.y + 0.5}" r="${side / 60}"/>`)}
    </svg>
    <figcaption>${mapLink(place)}${anywhere > 0 ? html` <span class="muted">(${anywhere} more ${
      anywhere === 1 ? "spawns" : "spawn"} anywhere on the map)</span>` : ""}</figcaption>
  </figure>`;
}

/** A monster's page. Signed in, it also shows the account's kills, a character's chances and the account's drops.
 * Each of its `slow` spawns shows how long it takes to come back and whether it's alive now. */
export function monsterPage(db: Database, monster: DbMonster, you: MonsterYou | null = null, seen: Seen = SHOWN,
  slow: SlowSpawns = NO_SLOW_SPAWNS) {
  const drops = monster.drops.flatMap(([id, chance, prize], i) => {
    const item = db.item.get(id);
    return item ? [{ item, chance, prize: prize === 1, row: you?.rows[i] }] : [];
  });
  const chances = Boolean(you?.bonuses);
  const places = monster.maps.flatMap(([map, n]) => {
    const place = db.place.get(map);
    return place ? [{ place, n, spawn: slow.spawns.find((s) => s.map === map && s.mob === monster.id) }] : [];
  });
  const spawnMaps = places.map(({ place, n }) => spawnMap(monster, place, n)).filter(Boolean);
  const spawnGrid = html`<div class="spawn-maps">${spawnMaps}</div>`;
  return html`${entrySearch("monsters")}<div class="card">
    <div class="db-head">
      ${monsterPicture(monster, "large")}
      <div>
        <h1>${monster.name}${eventPill(seen)}</h1>
        <p class="muted">Level ${monster.level} · ${element(monster)} · ${raceName(monster.race)} · ${monster.size}${
          monster.kind === "normal" ? "" : ` · ${KINDS[monster.kind]}`} · ID ${monster.id}</p>
        ${hiddenNote(seen, "This monster doesn't appear anywhere in the game")}
        ${facts([["HP", count(monster.hp)], ["SP", count(monster.sp)], ["Base experience", count(monster.exp)],
          ["Job experience", count(monster.jobExp)], ["Attack", count(monster.attack[0])],
          ["Magic attack", count(monster.attack[1])], ["Defense", monster.defense], ["Magic defense", monster.magicDefense],
          ["Attack range", monster.range], ["Walk speed", `${monster.speed} ms a step`]])}
        ${facts(["STR", "AGI", "VIT", "INT", "DEX", "LUK"].map((stat, i) => [stat, monster.stats[i]]))}
      </div>
    </div>
  </div>
  ${you ? yourHunting(db, monster, you) : ""}
  <div class="card">
    <h2>Drops</h2>
    ${drops.length ? html`<table class="data">
        <thead><tr><th></th><th>Item</th><th>Chance</th>${chances ? html`<th>Your chance</th>` : ""}${you
          ? html`<th>Dropped for you</th>` : ""}</tr></thead>
        <tbody>${drops.map(({ item, chance, prize, row }) => html`<tr><td class="pic">${itemIcon(item)}</td>
          <td>${itemLink(item)}${prize ? html` <span class="muted">(MVP prize)</span>` : ""}</td><td>${chance}%</td>
          ${chances && row?.chance != null ? html`<td>${chanceText(row.chance)}${row.luck
            ? html` <span class="muted">(+${row.luck}% card luck)</span>` : ""}</td>` : ""}
          ${you && row ? html`<td>${droppedCell(row)}</td>` : ""}</tr>`)}</tbody></table>
        ${you ? html`<p class="muted">“Dropped for you” counts drops for every character on the account since
          ${DROPS_COUNTED_FROM}. The expected number uses the same kills and the chances you had at each. An MVP prize
          goes to the MVP and gets no bonus.</p>` : ""}`
      : html`<p class="muted">It has nothing on its drop list.</p>`}
  </div>
  ${you ? alsoFoundCard(db, you) : ""}
  <div class="card">
    <h2>Spawns</h2>
    ${places.length ? html`<ul class="files">${places.map(({ place, n, spawn }) => html`<li>${mapLink(place)}${
        n ? `: ${n} at a time` : ", spawned by the instance"}${spawn ? html` · ${spawn.amount < n
          ? `${spawn.amount} of them ${spawn.amount > 1 ? "come" : "comes"}` : "comes"} back in ${waitText(spawn)} ·
        ${respawnStatus(spawn, slow.timers, slow.themes.get(place.map))}` : ""}${riftPill(db, place.map)}</li>`)}</ul>`
      : html`<p class="muted">It doesn't spawn on the server's maps.</p>`}
    ${spawnMaps.length ? html`<h3>Where to look</h3>
      <p class="muted">On these maps, it spawns in the parts marked in pink. Within each map, the stronger the pink, the
        more crowded that part is. A dot marks a small spot.</p>
      ${spawnMaps.length > SPAWN_MAPS_OPEN ? html`<details id="spawn-fold"><summary>Show the ${
        spawnMaps.length} maps</summary><template>${spawnGrid}</template></details>
        <script>document.getElementById("spawn-fold").addEventListener("toggle", ({ target }) => {
          const maps = target.querySelector("template");
          if (maps) maps.replaceWith(maps.content);
        });</script>` : spawnGrid}` : ""}
    ${places.some(({ spawn }) => spawn) ? html`<script>${raw(RESPAWN_SCRIPT)}</script>` : ""}
  </div>`;
}

// Whose Memory Rift opens onto a map, and when, and whether the map keeps its pre-renewal monsters.
function riftLine(db: Database, map: string) {
  const state = riftState(db, map);
  if (!state) return "";
  const when = state.open === "always" ? "always opens onto it"
    : state.open === "now" ? html`opens onto it until ${time(state.until)}`
    : html`next opens onto it on ${time(state.from)}`;
  const classic = db.acts.some(({ classic }) => classic.includes(map))
    ? " This map keeps its pre-renewal monsters." : "";
  return html`<p>${state.owner}'s Memory Rift ${when}.${classic}</p>`;
}

/** A map's page: its monsters, each of its `slow` spawns with how long it takes to come back and whether it's alive
 * now, its theme while it's featured, and the Rift Collections its cards count toward (mapCollections). */
export function mapPage(db: Database, place: DbMap, slow: SlowSpawns = NO_SLOW_SPAWNS,
  sets: { name: string; cards: number; href: string }[] = []) {
  const theme = slow.themes.get(place.map);
  const monsters = place.monsters.flatMap(([id, n]) => {
    const monster = db.monster.get(id);
    return monster ? [{ monster, n, spawn: slow.spawns.find((s) => s.map === place.map && s.mob === id) }] : [];
  });
  const timed = monsters.some(({ spawn }) => spawn);
  return html`${entrySearch("maps")}<div class="card">
    <div class="db-head">
      ${place.minimap ? html`<img class="db-minimap" src="/img/map/${place.minimap}.webp" alt="">` : ""}
      <div>
        <h1>${place.name}</h1>
        <p class="muted">${[place.act === null ? "" : actName(place.act),
          place.power === null ? "" : `recommended power ${place.power}`, place.map].filter(Boolean).join(" · ")}</p>
        ${riftLine(db, place.map)}
        ${theme ? html`<p><strong>${theme.name}</strong> until Monday: ${theme.says}. Its MVPs and rare monsters are back in
          half the time, and now and then something turns golden (see the
          <a href="/guide/rifts#featured-maps">Memory Rifts guide</a>).</p>` : ""}
        ${sets.length ? html`<p>Its cards count toward your album's
          <a href="/guide/album#rift-collections">Rift Collections</a>: ${sets.map(({ name, cards, href }, i) =>
            html`${i ? ", " : ""}<a href="${href}">${name}</a> (${cards})`)}.</p>` : ""}
      </div>
    </div>
  </div>
  <div class="card">
    <h2>Monsters</h2>
    <table class="data">
      <thead><tr><th></th><th>Monster</th><th>Level</th><th>Element</th><th>How many</th>${timed
        ? html`<th>Comes back in</th><th>Now</th>` : ""}</tr></thead>
      <tbody>${monsters.map(({ monster, n, spawn }) => html`<tr><td class="pic">${monsterPicture(monster, "small")}</td>
        <td>${monsterLink(monster)}${monster.kind === "normal" ? "" : html` <span class="muted">(${
          KINDS[monster.kind]})</span>`}</td><td>${monster.level}</td><td>${element(monster)}</td>
        <td>${n || "The instance's boss"}</td>${!timed ? "" : spawn ? html`<td class="muted">${waitText(spawn)}${
          spawn.amount < n ? ` (${spawn.amount} of them)` : ""}</td>
        <td>${respawnStatus(spawn, slow.timers, theme)}</td>` : html`<td></td><td></td>`}</tr>`)}</tbody>
    </table>
    ${timed ? html`<script>${raw(RESPAWN_SCRIPT)}</script>` : ""}
  </div>`;
}
