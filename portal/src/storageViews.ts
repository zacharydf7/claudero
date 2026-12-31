// The Storage page (#341): everything an account owns in one list, with its places, search, filters and saved searches.
// A locker's tab also has its settings.

import { html } from "hono/html";
import {
  accountTabs, buyCard, lockerCard, lockerRequestText, optionText, slotCards, stackCell, stackIcon,
} from "./accountViews.ts";
import { wornName } from "./craftingViews.ts";
import { type Database, effectPattern } from "./database.ts";
import { itemIcon, marked, option, pager } from "./databaseViews.ts";
import { GARDEN_CHEST, nextLocker } from "./lockers.ts";
import {
  type Found, hasRank, type Held, isNarrowed, KINDS, PER_PAGE, pickAddress, type Place, SEARCHED, SORTS, SPOTS, STATES,
  storagePick, type StoragePick,
} from "./storage.ts";
import type { AccountCharacter, Locker, SavedSearch, WebRequest } from "./store.ts";
import { UNIQUE_TIERS } from "./uniques.ts";
import { count, requestLog } from "./views.ts";

/** What the Storage page shows. */
export interface StorageView {
  /** The page's address, whose tab is a place's id, "" for every place or "new" for buying a locker. */
  pick: StoragePick;
  places: Place[];
  /** Everything in them, and what the pick finds. */
  held: Held[];
  found: Found[];
  saved: SavedSearch[];
  lockers: Locker[];
  marks: number;
  characters: AccountCharacter[];
  /** The character to raise a rank with, if the account has any. */
  chosen: AccountCharacter | null;
  /** An item's rank, for one that has ranks. */
  rank: (id: number) => number;
  /** The locker changes sent to the game, and whether it's applying each one now. */
  requests: WebRequest[];
  applying: (request: WebRequest) => boolean;
  /** Why the change just sent was refused. */
  error: string | null;
}

const stacks = (n: number) => `${count(n)} ${n === 1 ? "stack" : "stacks"}`;
const worth = (held: Held[]) => held.reduce((sum, { price, stack }) => sum + price * stack.amount, 0);

/** How full a place is, as "412 / 600" with a bar that turns amber near the end and red at it. */
function fill(used: number, slots: number) {
  const state = used >= slots ? " out" : used >= slots * .9 ? " near" : "";
  const width = Math.min(100, Math.round(used * 100 / slots));
  return html`<span class="muted"><span class="meter${state}" aria-hidden="true"><span
    style="width: ${width}%"></span></span>${count(used)} / ${count(slots)}</span>`;
}

/** The account's places, each with how full it is and what its items would sell for. */
function placeLinks({ pick, places, held, lockers }: StorageView) {
  const inPlace = Map.groupBy(held, ({ place }) => place);
  const link = (tab: string, name: string, more: unknown = "") => html`<a href="${pickAddress(pick, { tab })}"${
    tab === pick.tab ? html` class="here" aria-current="page"` : ""}>${name}${more}</a>`;
  return html`<nav class="places" aria-label="Places">${link("", "Everything",
    html`<span class="muted">${stacks(held.length)}<br>worth ${count(worth(held))} zeny</span>`)}${places.map((place) =>
    link(place.id, place.name, html`${fill(place.used, place.slots)}<span class="muted">worth ${
      count(worth(inPlace.get(place) ?? []))} zeny</span>`))}${nextLocker(lockers) === null ? ""
    : link("new", "Buy a locker")}
  </nav>`;
}

/** The search and filters, which look in the place that's open. */
function searchForm({ pick, characters }: StorageView) {
  const choose = (name: string, label: string, any: string, choices: { value: string; label: string }[],
    picked: string) => html`<select name="${name}" aria-label="${label}" style="width: auto;">${any
    ? option("", any, false) : ""}${choices.map((one) => option(one.value, one.label, one.value === picked))}</select>`;
  const zeny = (name: string, label: string, value: number | null) => html`<input name="${name}" value="${value ?? ""}"
    inputmode="numeric" aria-label="${label}" size="8" style="width: auto;">`;
  return html`<form method="get" action="/storage">
    ${pick.tab ? html`<input type="hidden" name="tab" value="${pick.tab}">` : ""}
    <div class="row"><input name="q" value="${pick.search}" aria-label="Search"
      placeholder="Part of a name, or whole words from an effect" style="flex: 1; width: auto; min-width: 12rem;">
      ${choose("in", "Where to look", "", SEARCHED, pick.searched)}
      <button type="submit">Search</button></div>
    <div class="row" style="margin-top: .5rem;">
      ${choose("kind", "Kind", "Every kind", KINDS, pick.kind)}
      ${choose("slot", "Slot", "Any slot", SPOTS, pick.slot)}
      ${choose("tier", "Tier", "Any tier", UNIQUE_TIERS.map((name, i) => ({ value: String(i + 1),
        label: `Tier ${i + 1}, ${name}` })), String(pick.tier))}
      ${choose("state", "Condition", "Any condition", STATES, pick.state)}
      ${characters.length ? choose("wearer", "Who can wear it", "Any character", characters.map(({ charId, name }) =>
        ({ value: String(charId), label: `${name} can wear it` })), String(pick.wearer)) : ""}
      <label style="margin: 0; font-weight: 400;">Sells for ${zeny("from", "The least it sells for", pick.from)} to ${
        zeny("to", "The most it sells for", pick.to)} zeny each</label>
      ${choose("sort", "Order", "", SORTS, pick.sort)}
      ${choose("view", "View", "", [{ value: "", label: "As a list" }, { value: "grid", label: "As icons" }],
        pick.grid ? "grid" : "")}
      ${isNarrowed(pick) ? html`<a href="${pickAddress({ ...storagePick(() => undefined), tab: pick.tab,
        sort: pick.sort, grid: pick.grid })}">Clear</a>` : ""}
    </div>
  </form>`;
}

/** The searches the account saved, and a form that saves the one on the page. */
function savedSearches({ pick, saved }: StorageView) {
  const canSave = isNarrowed(pick);
  return saved.length || canSave ? html`<div class="row saved" style="margin-top: .75rem;">
    ${saved.length ? html`<span class="muted">Saved:</span>` : ""}
    ${saved.map(({ name, address }) => html`<span class="pill"><a href="${address}">${name}</a>
      <form method="post" action="/storage/saved/delete" style="display: inline;"><input type="hidden" name="name"
        value="${name}"><button type="submit" class="link" aria-label="Delete the search ${name}">×</button>
      </form></span>`)}
    ${canSave ? html`<form method="post" action="/storage/saved" class="row"><input type="hidden" name="address"
      value="${pickAddress(pick)}"><input name="name" maxlength="40" required placeholder="A name for this search"
      aria-label="A name for this search" style="width: auto;"><button type="submit">Save</button></form>` : ""}
  </div>` : "";
}

/** What sets a stack apart besides what's on the item, such as "worn, favorite". */
const marks = ({ stack }: Held) => [stack.equip && "worn", stack.favorite && "favorite", stack.rental && "rented"]
  .filter(Boolean).join(", ");

const price = ({ price: each, stack }: Held) => !each ? "nothing"
  : stack.amount > 1 ? `${count(each)} each, ${count(each * stack.amount)} in all` : count(each);

function list(view: StorageView, database: Database, shown: Found[]) {
  const { pick, chosen, rank } = view, pattern = effectPattern(pick.search);
  const ranks = ({ item, original, duplicate }: Held) => {
    if (!hasRank(item)) return "";
    const own = rank(original);
    return html`${own ? html` <span class="badge">Rank ${own}</span>` : ""}${duplicate && chosen
      ? html` <a class="muted" href="/uniques/rank?char=${chosen.charId}&item=${original}">Raise its rank</a>` : ""}`;
  };
  return html`<table class="data"><thead><tr><th></th><th>Item</th>${pick.tab ? "" : html`<th>Where</th>`}<th>Amount</th>
    <th>Sells for</th></tr></thead><tbody>${shown.map(({ one, lines }) => html`<tr>${stackIcon(database, one.stack)}
      <td>${stackCell(database, one.stack)}${ranks(one)}${marks(one) ? html` <span class="muted">(${marks(one)})</span>`
        : ""}${pattern ? lines.map((line) => html`<div class="muted">${marked(line, pattern)}</div>`) : ""}</td>
      ${pick.tab ? "" : html`<td><a href="${pickAddress(pick, { tab: one.place.id })}">${one.place.name}</a></td>`}
      <td>${count(one.stack.amount)}</td><td>${price(one)}</td></tr>`)}</tbody></table>`;
}

/** What an icon's tooltip says about its stack besides its name and where it is, a line each: what the list shows. */
function tooltip(database: Database, { one, lines }: Found) {
  const { stack } = one;
  const cards = slotCards(stack).map((id) => database.item.get(id)?.name ?? "a card");
  const state = [!stack.identified && "unidentified", stack.broken && "broken", marks(one)].filter(Boolean).join(", ");
  return [...cards.length ? [`With ${cards.join(", ")}`] : [], ...state ? [state[0].toUpperCase() + state.slice(1)] : [],
    ...stack.options.map(([id, value]) => optionText(database, id, value)),
    ...stack.ancient ? [`Ancient: ${optionText(database, ...stack.ancient)}`] : [], ...lines, `Sells for ${price(one)}`];
}

const icons = (database: Database, shown: Found[]) => html`<div class="items">${shown.map((found) => {
  const { stack, item, place } = found.one;
  const name = `${wornName(database, stack)}${stack.amount > 1 ? ` ×${count(stack.amount)}` : ""}, ${place.name}`;
  const corner = stack.amount > 1 ? count(stack.amount) : stack.refine ? `+${stack.refine}` : "";
  return html`<a href="/database/items/${stack.itemId}" aria-label="${name}"
    title="${[name, ...tooltip(database, found)].join("\n")}">${item ? itemIcon(item) : ""}${
    corner ? html`<span>${corner}</span>` : ""}</a>`;
})}</div>`;

/** What the pick finds in the open place, or in all of them. */
function results(view: StorageView, database: Database) {
  const { places, held, found } = view;
  const place = places.find(({ id }) => id === view.pick.tab);
  const there = place ? held.filter((one) => one.place === place) : held;
  const nothing = there.length ? `Nothing in ${place?.name ?? "your storage, lockers, bags or carts"} matches.`
    : place ? `${place.name} is empty.` : "You don't have any items yet.";
  if (!found.length) return html`<p class="muted">${nothing}</p>`;
  const pages = Math.ceil(found.length / PER_PAGE), pick = { ...view.pick, page: Math.min(view.pick.page, pages) };
  const links = pager(pick.page, pages, (page) => pickAddress(pick, { page }));
  const shown = found.slice((pick.page - 1) * PER_PAGE, pick.page * PER_PAGE);
  return html`<p class="muted">${isNarrowed(pick)
    ? `${count(found.length)} of ${stacks(there.length)} ${found.length === 1 ? "matches" : "match"}`
    : stacks(there.length)}. A shop would pay ${count(worth(found.map(({ one }) => one)))} zeny for ${found.length === 1
    ? "it" : "them"}.</p>${links}${pick.grid ? icons(database, shown) : list(view, database, shown)}${links}`;
}

export function storagePage(view: StorageView, database: Database) {
  const { pick, lockers, characters } = view;
  const locker = lockers.find(({ id }) => String(id) === pick.tab);
  const waiting = (request: WebRequest) => (request.charId
    ? `Waiting for ${characters.find((ch) => ch.charId === request.charId)?.name ?? "that character"} to log in.`
    : "Waiting for one of your characters to log in.");
  return html`<div class="card">
    <h1>Storage</h1>
    ${accountTabs("storage")}
    ${placeLinks(view)}
  </div>
  ${view.error || view.requests.length ? html`<div class="card" id="requests">${view.error
    ? html`<p class="error">${view.error}</p>` : ""}${requestLog("Locker changes", view.requests,
      (request) => lockerRequestText(view, request), view.applying, waiting, "/storage/cancel")}</div>` : ""}
  ${pick.tab === "new" ? buyCard(view) : html`${locker && locker.id !== GARDEN_CHEST ? lockerCard(view, locker) : ""}
  <div class="card">
    ${locker?.id === GARDEN_CHEST ? html`<p class="muted">Your <a href="/journal?tab=almanac&view=garden">garden's</a>
      harvests go here. Take them out in the greenhouse, from Fennel in the Market Square or with @locker. Quests,
      recipes, trades and Restock count them where they are.</p>` : ""}
    ${searchForm(view)}
    ${savedSearches(view)}
    ${results(view, database)}
    ${characters.some(({ online }) => online) ? html`<p class="muted">The game saves an online character's bag and cart
      every few minutes, so the newest changes can be missing.</p>` : ""}
  </div>`}`;
}
