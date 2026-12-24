import { html, raw } from "hono/html";
import { accountTabs, optionText } from "./accountViews.ts";
import type { AffixFamily } from "./crafting.ts";
import type { Database } from "./database.ts";
import { GEAR_KEEP, GEAR_KINDS, GEAR_REST, ITEM_DO, type LootItemChoice, type LootItemEntry,
  type LootKeepChoice, type LootSettings, MAX_LOOT_FILTERS, MAX_LOOT_HELD, MAX_LOOT_ITEMS, MAX_LOOT_KEEP,
  MAX_LOOT_KEEP_LEAST, parseLootSettings } from "./lootFilter.ts";
import type { AccountCharacter, LootFilter } from "./store.ts";
import { count } from "./views.ts";

/** A bonus as the game words it, with n for its value, such as "Cart Cannon damage +n%". */
const bonusName = (database: Database, option: number) => optionText(database, option, "n");

/** Every bonus in bonuses.txt's families, which is every bonus gear can have, by name, for the keep list's search box.
 * Two bonuses can share a name, like a race's and an element's "ATK +n% against Undead monster", so a shared name gets
 * its family's after it. */
export function lootKeepChoices(database: Database, families: AffixFamily[]): LootKeepChoice[] {
  const named = families.flatMap((family) => family.options.map((option) =>
    ({ option, name: bonusName(database, option), family: family.name.replace(/ \([^)]*\)$/, "") })));
  const uses = new Map<string, number>();
  for (const { name } of named) uses.set(name, (uses.get(name) ?? 0) + 1);
  return named.map(({ option, name, family }) => ({ option, name: uses.get(name)! > 1 ? `${name} (${family})` : name }))
    .sort((a, b) => a.name.localeCompare(b.name));
}

const options = (choices: Iterable<[number, string]>, picked: number) => [...choices].map(([value, label]) =>
  html`<option value="${value}"${value === picked ? raw(" selected") : ""}>${label}</option>`);

/** What an item setting does, such as "Sell for half price, after keeping 50". */
const itemText = ({ does, keep }: LootItemEntry) =>
  `${ITEM_DO[does]}${keep ? `, after keeping ${count(keep)}` : ""}`;

/** A filter's settings in a line, such as "Filters loot gear, charms · 3 item settings". */
function summary({ gear, uniques, keepList, items }: LootSettings) {
  const kinds = GEAR_KINDS.filter((_, i) => gear[i].keep).map(({ label }) => label.toLowerCase());
  const parts = [kinds.length ? `Filters ${kinds.join(", ")}` : uniques ? "" : "Keeps all gear",
    uniques ? "Salvages rank 5 uniques and logged set items" : "",
    items.length ? `${items.length} item setting${items.length === 1 ? "" : "s"}` : "",
    keepList.length ? `${keepList.length} bonus${keepList.length === 1 ? "" : "es"} on the keep list` : ""];
  return parts.filter(Boolean).join(" · ");
}

/** The names of the characters that use a filter. */
const users = (filter: LootFilter, characters: AccountCharacter[]) =>
  characters.filter((character) => filter.characters.includes(character.charId)).map(({ name }) => name).join(", ");

const problem = (error: string | null) => (error ? html`<p class="error">${error}</p>` : "");

/** A select that has a character use one of the account's filters. */
const filterSelect = (filters: LootFilter[], character: AccountCharacter) => html`<select
  name="filter-${character.charId}" aria-label="${character.name}'s loot filter" style="max-width: 22em;">${options(
    filters.map((filter): [number, string] => [filter.id, filter.name]),
    filters.find((filter) => filter.characters.includes(character.charId))?.id ?? 0)}</select>`;

/** The account's loot filters, with a form to make one and another for which one each character uses. */
export function lootFiltersPage(filters: LootFilter[], characters: AccountCharacter[], error: string | null) {
  return html`<div class="card">
    ${accountTabs("filters")}
    <h1>Loot filters</h1>
    ${problem(error)}
    <p>A loot filter decides which of the loot monsters drop your characters pick up. The rest can turn into Shard Dust,
      sell for half of what a shop would pay, stay on the ground or be hidden from you. Each character uses one filter, and several can
      share one. In the game, <code>@lootfilter</code> changes the filter you're using or switches to another.</p>
    <table class="data"><thead><tr><th>Filter</th><th>What it does</th><th>Used by</th></tr></thead><tbody>
      ${filters.map((filter) => html`<tr><td><a href="/lootfilters/${filter.id}">${filter.name}</a>${filter.isDefault
        ? html` <span class="pill">Default</span>` : ""}</td>
        <td>${summary(parseLootSettings(filter.settings))}</td>
        <td>${users(filter, characters) || html`<span class="muted">Nobody</span>`}</td></tr>`)}
    </tbody></table>
    <p class="muted">New characters start on the default filter.</p>
  </div>
  <div class="card" id="new">
    <h2>New filter</h2>
    ${filters.length < MAX_LOOT_FILTERS ? html`<form method="post" action="/lootfilters" class="row">
      <input name="name" maxlength="24" placeholder="Name, such as Endgame" required aria-label="Name"
        style="flex: 1 1 200px;">
      <select name="from" aria-label="Start from" style="flex: 1 1 200px;">${options([
        [0, "Start by picking up everything"],
        ...filters.map((filter): [number, string] => [filter.id, `Start as a copy of ${filter.name}`])], 0)}</select>
      <button type="submit">Create</button>
    </form>` : html`<p class="muted">You have ${MAX_LOOT_FILTERS} filters, the most an account can have. Delete one to
      make room.</p>`}
  </div>
  ${characters.length ? html`<div class="card" id="characters">
    <h2>Your characters</h2>
    <form method="post" action="/lootfilters/use">
      <table class="data"><thead><tr><th>Character</th><th>Filter</th></tr></thead><tbody>
        ${characters.map((character) => html`<tr><td>${character.name}</td>
          <td>${filterSelect(filters, character)}</td></tr>`)}
      </tbody></table>
      <p class="actions"><button type="submit">Save</button></p>
    </form>
  </div>` : ""}`;
}

/** The character page's card, which picks the character's filter. */
export function lootFilterCard(character: AccountCharacter, filters: LootFilter[]) {
  const used = filters.find((filter) => filter.characters.includes(character.charId));
  return html`<div class="card" id="lootfilter">
    <h2>Loot filter</h2>
    <p class="muted">What ${character.name} does with the loot monsters drop. <a href="/lootfilters">See all your
      filters</a>${used ? html`, or <a href="/lootfilters/${used.id}">edit ${used.name}</a>` : ""}.</p>
    <form method="post" action="/lootfilters/use" class="row">
      <input type="hidden" name="back" value="${character.charId}">
      ${filterSelect(filters, character)}
      <button type="submit">Use this filter</button>
    </form>
  </div>`;
}

function gearCard(action: string, { gear, uniques, clicked }: LootSettings) {
  const check = (name: string, on: boolean, label: string) => html`<label><input type="checkbox" name="${name}"
    value="1"${on ? raw(" checked") : ""}> ${label}</label>`;
  return html`<div class="card" id="gear">
    <h2>Gear</h2>
    <p class="muted">Loot gear is the Normal, Magic and Rare gear monsters drop, and other gear is the rest, rare
      official drops included. Mythics and refined or carded gear are always picked up. There's no getting salvaged gear
      back.</p>
    <form method="post" action="${action}" class="checks">
      <input type="hidden" name="do" value="gear">
      <table class="data"><thead><tr><th>Kind</th><th>Keep</th><th>The rest</th></tr></thead><tbody>
        ${GEAR_KINDS.map(({ key, label }, i) => html`<tr><td>${label}</td>
          <td><select name="keep-${key}" aria-label="${label} to keep">${options(GEAR_KEEP, gear[i].keep)}</select></td>
          <td><select name="rest-${key}" aria-label="The rest of the ${label.toLowerCase()}">${
            options(GEAR_REST.entries(), gear[i].rest)}</select></td></tr>`)}
      </tbody></table>
      ${check("uniques", uniques, "Salvage uniques at rank 5 and set items the Collector has already logged, for Shard Dust")}
      ${check("clicked", clicked, "Always keep what I click myself, without salvaging or selling it")}
      <button type="submit">Save</button>
    </form>
  </div>`;
}

function itemsCard(action: string, { items }: LootSettings, choices: LootItemChoice[]) {
  const name = new Map(choices.map((choice) => [choice.id, choice.name]));
  return html`<div class="card" id="items">
    <h2>Potions, materials and other loot</h2>
    <p class="muted">Everything is picked up unless you set it here. All monster materials and All other consumables each
      set a whole group at once, and an item's own setting overrides its group's. To keep some first, say how many:
      once you carry that many, the filter hides or sells the rest. Cards, treasure keys, coins and whatever your open quests ask for are always picked up.</p>
    ${items.length ? html`<table class="data"><thead><tr><th>Item</th><th>What happens</th><th></th></tr></thead><tbody>
      ${items.map((entry) => html`<tr><td>${name.get(entry.id) ?? `Item ${entry.id}`}</td><td>${itemText(entry)}</td>
        <td><form method="post" action="${action}"><input type="hidden" name="do" value="unitem">
          <button type="submit" name="id" value="${entry.id}">Remove</button></form></td></tr>`)}
    </tbody></table>` : ""}
    <form method="post" action="${action}" class="row" style="margin-top: 1rem;">
      <input type="hidden" name="do" value="item">
      <input type="search" name="item" list="loot-items" placeholder="Search items, or type All" required
        aria-label="Item" style="flex: 1 1 260px;">
      <datalist id="loot-items">${choices.map((choice) => html`<option value="${choice.name}">`)}</datalist>
      <select name="does" aria-label="What to do with it" style="width: auto;">${options(ITEM_DO.entries(), 1)}</select>
      <label style="margin: 0;">Keep first <input type="number" name="keep" value="0" min="0" max="${MAX_LOOT_HELD}"
        required style="width: 7em;"></label>
      <button type="submit">Set</button>
    </form>
    <p class="muted">Up to ${MAX_LOOT_ITEMS} settings. Setting an item again replaces its setting.</p>
  </div>`;
}

function keepCard(action: string, database: Database, { keepList }: LootSettings, choices: LootKeepChoice[]) {
  return html`<div class="card" id="keep">
    <h2>Keep list</h2>
    <p class="muted">Loot gear, charms, Masterworks and other gear with a bonus on this list are picked up, whatever the
      setting for their kind says. Each bonus can have a minimum value, or 0 for any value. The list holds up to
      ${MAX_LOOT_KEEP} bonuses.</p>
    ${keepList.length ? html`<table class="data"><thead><tr><th>Bonus</th><th>Minimum</th><th></th></tr></thead><tbody>
      ${keepList.map((entry) => html`<tr><td>${bonusName(database, entry.option)}</td>
        <td>${entry.least ? count(entry.least) : "Any"}</td>
        <td><form method="post" action="${action}"><input type="hidden" name="do" value="unkeep">
          <button type="submit" name="option" value="${entry.option}">Remove</button></form></td></tr>`)}
    </tbody></table>` : ""}
    <form method="post" action="${action}" class="row" style="margin-top: 1rem;">
      <input type="hidden" name="do" value="keep">
      <input type="search" name="bonus" list="loot-bonuses" placeholder="Search bonuses" required
        aria-label="Bonus to keep" style="flex: 1 1 260px;">
      <datalist id="loot-bonuses">${choices.map((choice) => html`<option value="${choice.name}">`)}</datalist>
      <input type="number" name="least" value="0" min="0" max="${MAX_LOOT_KEEP_LEAST}" required
        aria-label="Minimum value" style="width: 7em;">
      <button type="submit">Add</button>
    </form>
  </div>`;
}

/** One loot filter, with a form for each part of it. `error` says why the last change was refused. */
export function lootFilterPage(filter: LootFilter, characters: AccountCharacter[], database: Database,
  bonuses: LootKeepChoice[], items: LootItemChoice[], error: string | null) {
  const action = `/lootfilters/${filter.id}`;
  const settings = parseLootSettings(filter.settings);
  const names = users(filter, characters);
  return html`<div class="card">
    <p class="muted"><a href="/lootfilters">Loot filters</a></p>
    <h1>${filter.name}${filter.isDefault ? html` <span class="pill">Default</span>` : ""}</h1>
    ${problem(error)}
    <p>${names ? `Used by ${names}. Changes reach the game within a few seconds.`
      : "None of your characters use this filter."}</p>
    <form method="post" action="${action}" class="row">
      <input type="hidden" name="do" value="name">
      <input name="name" value="${filter.name}" maxlength="24" required aria-label="Name" style="width: 16em;">
      <button type="submit">Rename</button>
    </form>
    ${filter.isDefault ? html`<p class="muted">This is the default filter, which new characters start on. To delete it,
      make another one the default first.</p>` : html`<div class="actions">
      <form method="post" action="${action}"><button type="submit" name="do" value="default">Make it the
        default</button></form>
      <form method="post" action="${action}"><button type="submit" name="do" value="delete">Delete</button></form>
    </div>`}
  </div>
  ${gearCard(action, settings)}
  ${itemsCard(action, settings, items)}
  ${keepCard(action, database, settings, bonuses)}`;
}

/** The page that asks before a filter is deleted. */
export function lootFilterDeletePage(filter: LootFilter, characters: AccountCharacter[], fallback: LootFilter) {
  const names = users(filter, characters);
  return html`<div class="card"><h2>Delete ${filter.name}?</h2>
    <p>${names ? `${names} will use ${fallback.name}, your default filter, instead.`
      : "None of your characters use it."}</p>
    <form method="post" action="/lootfilters/${filter.id}" class="actions">
      <input type="hidden" name="do" value="delete"><input type="hidden" name="confirm" value="1">
      <button type="submit">Delete it</button> <a href="/lootfilters/${filter.id}">Never mind</a>
    </form>
  </div>`;
}
