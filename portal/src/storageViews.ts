// The Storage page (#341): everything an account owns in one list, with its places, search, filters and saved searches.
// movesViews.ts has what moves items. A locker's tab also has its settings.

import { html, raw } from "hono/html";
import {
  accountTabs, buyCard, lockerCard, lockerRequestText, optionText, slotCards, stackCell, stackIcon,
} from "./accountViews.ts";
import { wornName } from "./craftingViews.ts";
import { type Database, effectPattern } from "./database.ts";
import { itemIcon, marked, option, pager } from "./databaseViews.ts";
import { GARDEN_CHEST, nextLocker } from "./lockers.ts";
import { canMove, stackName } from "./moves.ts";
import { actText, canRule, ruleAddress } from "./sorting.ts";
import { ruleForm, tagLabels, tagList } from "./sortingViews.ts";
import {
  besideChoice, details, itemPanel, latestMoves, moveBar, type MovesView, type NoRoom, noRoom, SCRIPT, sideBySide,
  stacks, tick,
} from "./movesViews.ts";
import {
  type Found, hasRank, type Held, isNarrowed, KINDS, PER_PAGE, pickAddress, SEARCHED, setNames, SORTS, SPOTS, STATES,
  storagePick, type StoragePick, tagsOn, worth,
} from "./storage.ts";
import type { BuildGuide } from "./buildGuides.ts";
import type { AccountCharacter, Locker, SavedSearch, Tag, WebRequest } from "./store.ts";
import { UNIQUE_TIERS } from "./uniques.ts";
import { count, requestLog } from "./views.ts";

/** What the Storage page shows. */
export interface StorageView extends MovesView {
  /** The page's address, whose tab is a place's id, "" for every place or "new" for buying a locker. */
  pick: StoragePick;
  /** Everything in them, and what the pick finds. */
  held: Held[];
  found: Found[];
  saved: SavedSearch[];
  tags: Tag[];
  builds: BuildGuide[];
  lockers: Locker[];
  marks: number;
  /** The character to raise a rank with, if the account has any. */
  chosen: AccountCharacter | null;
  /** An item's rank, for one that has ranks. */
  rank: (id: number) => number;
  /** The locker changes sent to the game, and whether it's applying each one now. */
  requests: WebRequest[];
  applying: (request: WebRequest) => boolean;
  /** Why the change just sent was refused, or the move that needs more room than there is. */
  error: string | null;
  short: NoRoom | null;
  /** Seconds after which the page reloads, while a change is settling, or 0. */
  reloadSeconds: number;
}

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
function searchForm({ pick, characters, tags, builds }: StorageView, database: Database) {
  const choose = (name: string, label: string, any: string, choices: { value: string; label: string }[],
    picked: string) => html`<select name="${name}" aria-label="${label}" style="width: auto;">${any
    ? option("", any, false) : ""}${choices.map((one) => option(one.value, one.label, one.value === picked))}</select>`;
  const zeny = (name: string, label: string, value: number | null) => html`<input name="${name}" value="${value ?? ""}"
    inputmode="numeric" aria-label="${label}" size="8" style="width: auto;">`;
  return html`<form method="get" action="/storage">
    ${pick.tab ? html`<input type="hidden" name="tab" value="${pick.tab}">` : ""}
    ${pick.beside ? html`<input type="hidden" name="beside" value="${pick.beside}">` : ""}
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
      ${pick.beside ? "" : choose("view", "View", "", [{ value: "", label: "As a list" },
        { value: "grid", label: "As icons" }], pick.grid ? "grid" : "")}
      ${tags.length ? choose("tag", "Tag", "Any tag", tags.map(({ id, name }) => ({ value: String(id),
        label: `Tagged ${name}` })), String(pick.tag)) : ""}
      ${choose("set", "Set", "Any set", setNames(database).map((name) => ({ value: name, label: name })), pick.set)}
      ${choose("act", "Act", "From anywhere", database.acts.map(({ act }) => ({ value: String(act),
        label: `Loot ${actText(act)}` })), String(pick.act))}
      ${choose("build", "Build guide", "Any build", builds.map(({ slug, name }) => ({ value: slug,
        label: `For the build ${name}` })), pick.build)}
      ${isNarrowed(pick) ? html`<a href="${pickAddress({ ...storagePick(() => undefined), tab: pick.tab,
        sort: pick.sort, grid: pick.grid, beside: pick.beside })}">Clear</a>` : ""}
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
const marks = ({ stack, locked, moving, junk }: Held) => [stack.equip && "worn", stack.favorite && "favorite",
  stack.rental && "rented", locked && "locked", junk && "junk", moving && "on its way"].filter(Boolean).join(", ");

const price = ({ price: each, stack }: Held) => !each ? "nothing"
  : stack.amount > 1 ? `${count(each)} each, ${count(each * stack.amount)} in all` : count(each);

/** A stack's rank and, when the account has another copy, the link to raise it, for an item that has ranks. */
function ranks({ chosen, rank }: StorageView, { item, original, duplicate }: Held) {
  if (!hasRank(item)) return "";
  const own = rank(original);
  return html`${own ? html` <span class="badge">Rank ${own}</span>` : ""}${duplicate && chosen
    ? html` <a class="muted" href="/uniques/rank?char=${chosen.charId}&item=${original}">Raise its rank</a>` : ""}`;
}

function list(view: StorageView, database: Database, shown: Found[]) {
  const { pick, tags } = view, pattern = effectPattern(pick.search);
  const part = (one: Held) => (canMove(one) && one.stack.amount > 1 ? html`<label class="part">Amount <input type="number"
    form="move" name="amount-${stackName(one)}" min="1" max="${one.stack.amount}" value="${one.stack.amount}"></label>`
    : "");
  return html`<table class="data ticks"><thead><tr><th><input type="checkbox" form="move" data-every hidden
    aria-label="Tick everything on this page"></th><th></th><th>Item</th>${pick.tab ? "" : html`<th>Where</th>`}
    <th>Amount</th><th>Sells for</th><th></th></tr></thead><tbody>${shown.map(({ one, lines }) => html`<tr>
      <td>${tick(database, pick, one, "move")}</td>${stackIcon(database, one.stack)}
      <td>${stackCell(database, one.stack)}${ranks(view, one)}${marks(one)
        ? html` <span class="muted">(${marks(one)})</span>` : ""}${tagLabels(tags, one)}${pattern ? lines.map((line) =>
        html`<div class="muted">${marked(line, pattern)}</div>`) : ""}</td>
      ${pick.tab ? "" : html`<td><a href="${pickAddress(pick, { tab: one.place.id })}">${one.place.name}</a></td>`}
      <td>${count(one.stack.amount)}${part(one)}</td><td>${price(one)}</td><td><a href="${details(pick, one)}"
        aria-label="Details of ${wornName(database, one.stack)}">Details</a></td></tr>`)}</tbody></table>`;
}

/** What an icon's tooltip says about its stack besides its name and where it is, a line each: what the list shows. */
function tooltip(database: Database, { one, lines }: Found, tags: Tag[]) {
  const { stack } = one, own = tagsOn(tags, one).map(({ name }) => name);
  const cards = slotCards(stack).map((id) => database.item.get(id)?.name ?? "a card");
  const state = [!stack.identified && "unidentified", stack.broken && "broken", marks(one)].filter(Boolean).join(", ");
  return [...cards.length ? [`With ${cards.join(", ")}`] : [], ...state ? [state[0].toUpperCase() + state.slice(1)] : [],
    ...stack.options.map(([id, value]) => optionText(database, id, value)),
    ...stack.ancient ? [`Ancient: ${optionText(database, ...stack.ancient)}`] : [], ...lines,
    ...own.length ? [`Tagged ${own.join(", ")}`] : [], `Sells for ${price(one)}`];
}

/** A stack as an icon with its amount or refine: a box to tick for the form with the ID `form` or, for one that has to
 * stay, a link to its details. */
function icon(database: Database, { pick, tags }: StorageView, found: Found, form: string) {
  const { stack, item, place } = found.one;
  const name = `${wornName(database, stack)}${stack.amount > 1 ? ` ×${count(stack.amount)}` : ""}, ${place.name}`;
  const corner = stack.amount > 1 ? count(stack.amount) : stack.refine ? `+${stack.refine}` : "";
  const title = [name, ...tooltip(database, found, tags)].join("\n");
  const picture = html`${item ? itemIcon(item) : ""}${corner ? html`<span>${corner}</span>` : ""}`;
  return canMove(found.one) ? html`<label${pick.beside ? raw(` draggable="true"`) : ""} title="${title}">${
    tick(database, pick, found.one, form)}${picture}</label>`
    : html`<a class="stays" href="${details(pick, found.one)}" aria-label="${name}" title="${title}">${picture}</a>`;
}

/** What the pick finds in the open place, or in all of them. */
function results(view: StorageView, database: Database) {
  const { places, held, found } = view;
  const place = places.find(({ id }) => id === view.pick.tab), beside = places.find(({ id }) => id === view.pick.beside);
  if (place && beside) {
    return sideBySide(database, view.pick, [place, beside], found, (one, form) => icon(database, view, one, form));
  }
  const there = place ? held.filter((one) => one.place === place) : held;
  const nothing = there.length ? `Nothing in ${place?.name ?? "your storage, lockers, bags or carts"} matches.`
    : place ? `${place.name} is empty.` : "You don't have any items yet.";
  if (!found.length) return html`<p class="muted">${nothing}</p>`;
  const pages = Math.ceil(found.length / PER_PAGE), pick = { ...view.pick, page: Math.min(view.pick.page, pages) };
  const links = pager(pick.page, pages, (page) => pickAddress(pick, { page }));
  const shown = found.slice((pick.page - 1) * PER_PAGE, pick.page * PER_PAGE);
  const icons = html`<div class="items">${shown.map((one) => icon(database, { ...view, pick }, one, "move"))}</div>`;
  return html`<p class="muted">${isNarrowed(pick)
    ? `${count(found.length)} of ${stacks(there.length)} ${found.length === 1 ? "matches" : "match"}`
    : stacks(there.length)}. A shop would pay ${count(worth(found.map(({ one }) => one)))} zeny for ${found.length === 1
    ? "it" : "them"}.</p>${links}${pick.grid ? icons : list(view, database, shown)}${links}${
    moveBar(pick, places, found)}`;
}

export function storagePage(view: StorageView, database: Database) {
  const { pick, places, held, lockers, characters, tags } = view;
  const locker = lockers.find(({ id }) => String(id) === pick.tab);
  const one = held.find((each) => stackName(each) === pick.item);
  const waiting = (request: WebRequest) => (request.charId
    ? `Waiting for ${characters.find((ch) => ch.charId === request.charId)?.name ?? "that character"} to log in.`
    : "Waiting for one of your characters to log in.");
  return html`<div class="card">
    <h1>Storage</h1>
    ${accountTabs("storage")}
    ${placeLinks(view)}
    <p><a href="/storage/sorting">Sort by your rules</a> · <a href="/storage/cleanup">Clean up</a> · <a
      href="/storage/selling">Your junk list, and what you can buy back</a></p>${tagList(tags)}
  </div>
  ${view.error || view.short || view.requests.length || view.moves.length ? html`<div class="card" id="requests">${
    view.error ? html`<p class="error">${view.error}</p>` : ""}${view.short ? noRoom(view.short) : ""}${
    latestMoves(database, view)}${requestLog("Locker changes", view.requests, (request) =>
    lockerRequestText(view, request), view.applying, waiting, "/storage/cancel")}</div>` : ""}
  ${one ? itemPanel(database, pick, places, held, one, tags, ranks(view, one)) : ""}
  ${pick.tab === "new" ? buyCard(view) : html`${locker && locker.id !== GARDEN_CHEST ? lockerCard(view, locker) : ""}
  <div class="card">
    ${locker?.id === GARDEN_CHEST ? html`<p class="muted">Your <a href="/journal?tab=almanac&view=garden">garden's</a>
      harvests go here. Take them out in the greenhouse, from Fennel in the Market Square or with @locker. Quests,
      recipes, trades and Restock count them where they are.</p>` : ""}
    ${searchForm(view, database)}
    ${savedSearches(view)}
    ${canRule(pick) ? ruleForm(ruleAddress(pick), places) : ""}
    ${pick.tab ? besideChoice(pick, places) : ""}
    ${results(view, database)}
    <script>${raw(SCRIPT)}</script>
    ${characters.some(({ online }) => online) ? html`<p class="muted">The game saves an online character's bag and cart
      every few minutes, so the newest changes can be missing.</p>` : ""}
  </div>`}
  ${view.reloadSeconds ? html`<script>${raw(`setInterval(() => {
    // Not while somebody is ticking items or filling in a field.
    if (!document.querySelector('input[name="stack"]:checked') && !document.activeElement.matches("input, select")) {
      location.reload();
    }
  }, ${view.reloadSeconds * 1000});`)}</script>` : ""}`;
}
