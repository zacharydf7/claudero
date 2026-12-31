import { html, raw } from "hono/html";
import { accountTabs, optionText } from "./accountViews.ts";
import type { AffixFamily } from "./crafting.ts";
import type { Database } from "./database.ts";
import { itemIcon } from "./databaseViews.ts";
import { findLootBonuses, findLootItems, GEAR_KEEP, GEAR_KINDS, GEAR_REST, ITEM_DO, ITEM_GROUPS, type LootItemChoice,
  lootItemRows, type LootKeepChoice, type LootKeepGroup, type LootSettings, MAX_LOOT_FILTERS, MAX_LOOT_HELD,
  MAX_LOOT_ITEMS, MAX_LOOT_KEEP, MAX_LOOT_KEEP_LEAST, parseLootSettings } from "./lootFilter.ts";
import type { AccountCharacter, LootFilter } from "./store.ts";

/** A skill bonus's text: the skill, and what the bonus changes. */
const SKILL_BONUS =
  /^(.+?) (damage|healing|amount|fixed cast time|cast time|after-cast delay|cooldown|SP cost) [+-]n%$/;

/** The part of each text the others don't share, by words: "Fire" and "Wind" of "ATK +n% against Fire monster" and "ATK
 * +n% against Wind monster". */
function ownWords(texts: string[]) {
  const split = texts.map((text) => text.split(/\s+/));
  const shared = (at: (words: string[], i: number) => string) => {
    let i = 0;
    while (i < Math.min(...split.map((words) => words.length)) - 1
      && split.every((words) => at(words, i) === at(split[0], i))) i++;
    return i;
  };
  const start = shared((words, i) => words[i]);
  const end = shared((words, i) => words[words.length - 1 - i]);
  return split.map((words) => words.slice(start, words.length - end).join(" "));
}

/** Every bonus in bonuses.txt's families, which is every bonus gear can have, for the keep list: the families with one
 * bonus together, then each of the others, and then each skill by name. */
export function lootKeepGroups(database: Database, families: AffixFamily[]): LootKeepGroup[] {
  const general: LootKeepGroup = { name: "General", skill: false, choices: [] };
  const others: LootKeepGroup[] = [];
  const skills = new Map<string, LootKeepGroup>();
  // A family's name without what's in parentheses or after a colon, such as "Damage against a race (+n%)". The flat
  // and the percentage bonus to HP, SP, ATK and MATK need the % to tell them apart.
  const short = (name: string) => name.replace(/( \(|: ).*/, "");
  const shared = (name: string) => families.filter((family) => short(family.name) === short(name)).length > 1;
  const add = (group: LootKeepGroup, option: number, label: string, name: string) => group.choices.push(
    { option, label, name, search: `${group.name} ${name} ${optionText(database, option, "n")}`.toLowerCase() });
  for (const { name, options, skill } of families) {
    const texts = options.map((option) => optionText(database, option, "n"));
    if (skill) {
      for (const [i, text] of texts.entries()) {
        const [, of, what] = SKILL_BONUS.exec(text) ?? [];
        if (!of) {
          add(general, options[i], text, text);
          continue;
        }
        if (!skills.has(of)) skills.set(of, { name: of, skill, choices: [] });
        add(skills.get(of)!, options[i], what[0].toUpperCase() + what.slice(1), `${of} ${what}`);
      }
    } else if (options.length === 1) {
      const label = short(name) + (shared(name) && name.endsWith("%)") ? " %" : "");
      add(general, options[0], label, label);
    } else {
      const labels = ownWords(texts);
      const stats = name.startsWith(labels.join(", "));
      const group = { name: stats ? "Stats" : short(name), skill, choices: [] };
      for (const [i, label] of labels.entries()) {
        add(group, options[i], label, stats ? label : `${group.name}: ${label}`);
      }
      others.push(group);
    }
  }
  return [general, ...others, ...[...skills.values()].sort((a, b) => a.name.localeCompare(b.name))];
}

const options = (choices: Iterable<[number, string]>, picked: number) => [...choices].map(([value, label]) =>
  html`<option value="${value}"${value === picked ? raw(" selected") : ""}>${label}</option>`);

/** A filter's settings in a line, such as "Filters loot gear, charms · 3 item settings". */
function summary({ gear, uniques, keepList, items }: LootSettings) {
  const kinds = GEAR_KINDS.filter((_, i) => gear[i].keep).map(({ label }) => label.toLowerCase());
  const parts = [kinds.length ? `Filters ${kinds.join(", ")}` : uniques ? "" : "Keeps all gear",
    uniques ? "Salvages uniques and set items at rank 5 or higher" : "",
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
      ${check("uniques", uniques, "Salvage uniques and set items at rank 5 or higher for Shard Dust, instead of keeping "
        + "them for more ranks")}
      ${check("clicked", clicked, "Always keep what I click myself, without salvaging or selling it")}
      <button type="submit">Save</button>
    </form>
  </div>`;
}

/** What the search boxes of a filter's page look for, and what `as` picks for adding an item, if anything has. */
export type LootSearch = { item: string; bonus: string; as?: number };

/** The most items, and the most skills or families of bonuses, a search shows. */
const ITEMS_SHOWN = 30;
const GROUPS_SHOWN = 15;

/** A search box whose results the page shows in the element `results`, where SEARCH_SCRIPT renews them as it's typed
 * in. Its button searches without scripts. */
const searchRow = (name: string, results: string, query: string, placeholder: string, label: string) => html`
  <input type="search" name="${name}" value="${query}" placeholder="${placeholder}" aria-label="${label}"
    autocomplete="off" data-results="${results}" style="flex: 1 1 260px; width: auto;">
  <button type="submit">Search</button>`;

/** The start of a form whose rows have their own buttons: Enter presses a form's first button, so this one saves. */
const formStart = (kind: string) => html`<input type="hidden" name="do" value="${kind}">
  <button type="submit" style="display: none;"></button>`;

const more = (found: number, shown: number, what: string) =>
  (found > shown ? html`<p class="muted">Showing the first ${shown} of ${found} ${what}. Type more of the name to
    narrow it down.</p>` : "");

/** The button that adds what a search found, off for what the filter already has. */
const pick = (id: number, set: boolean, label: unknown, look = "pick") =>
  html`<button class="${look}" name="add" value="${id}"${set ? raw(" disabled") : ""}>${label}${
    set ? " ✓" : ""}</button>`;

function itemResults(database: Database, { items }: LootSettings, choices: LootItemChoice[], query: string) {
  const found = findLootItems(choices, query);
  if (!found.length) return query.trim() ? html`<p class="muted">Nothing found. Gear, cards and treasure keys
    don't have item settings.</p>` : "";
  return html`<div class="picks">${found.slice(0, ITEMS_SHOWN).map(({ id, name, sells }) =>
    pick(id, items.some((entry) => entry.id === id), html`${itemIcon(database.item.get(id)!)} ${name}`,
      sells ? "pick" : "pick unsold"))}</div>
    ${more(found.length, ITEMS_SHOWN, "items")}`;
}

function itemsCard(action: string, database: Database, settings: LootSettings, choices: LootItemChoice[],
  { item: query, as }: LootSearch, error: string | null) {
  const choice = new Map(choices.map((item) => [item.id, item]));
  const row = ({ id, does, keep }: LootSettings["items"][number]) => {
    const { name, sells } = choice.get(id) ?? { name: `Item ${id}`, sells: false };
    const item = database.item.get(id);
    return html`<tr><td class="pic">${item ? itemIcon(item) : ""}</td><td>${name}</td>
      <td><select name="does-${id}" aria-label="What to do with ${name}" style="min-width: 8.5em;">${
        options([...ITEM_DO.entries()].filter(([value]) => sells || value !== 2 || does === 2), does)}</select></td>
      <td><input type="number" name="keep-${id}" value="${keep}" min="0" max="${MAX_LOOT_HELD}" required
        aria-label="How many ${name} to keep first" style="width: 5.5em;"></td>
      <td>${ITEM_GROUPS.includes(id) ? "" : html`<button name="remove" value="${id}"
        aria-label="Remove ${name}">Remove</button>`}</td></tr>`;
  };
  return html`<div class="card" id="items">
    <h2>Potions, materials and other loot</h2>
    <p class="muted">Everything is picked up unless you change it here. The first two rows set a whole group, and an
      item you add follows its own row instead. To keep some, say how many: the filter hides or sells the rest once you
      carry that many. Cards, treasure keys and whatever your open quests ask for are always picked up.</p>
    <form method="post" action="${action}">
      ${formStart("items")}
      <div style="overflow-x: auto;"><table class="data">
        <thead><tr><th></th><th>Item</th><th>What happens</th><th>Keep first</th><th></th></tr></thead>
        <tbody>${lootItemRows(settings.items).map(row)}</tbody></table></div>
      <p class="actions"><button type="submit">Save</button>
        <span class="muted">${settings.items.length} of ${MAX_LOOT_ITEMS} settings used</span></p>
      ${problem(error)}
      <h3>Add items</h3>
      <div class="row">
        ${searchRow("item", "item-results", query, "Search items, such as Jellopy", "Search items to add")}
        <label class="row" style="margin: 0;">Add as <select name="as" style="width: auto;">${
          options(ITEM_DO.entries(), as ?? settings.items.at(-1)?.does ?? 1)}</select></label>
      </div>
      <div id="item-results" class="results" aria-live="polite">${
        itemResults(database, settings, choices, query)}</div>
    </form>
  </div>`;
}

function bonusResults({ keepList }: LootSettings, groups: LootKeepGroup[], query: string) {
  const found = findLootBonuses(groups, query);
  if (!found.length) return html`<p class="muted">No bonus has that name.</p>`;
  return html`${found.slice(0, GROUPS_SHOWN).map(({ name, choices }) => html`<div class="pick-group"><b>${name}</b>
    <div>${choices.map(({ option, label }) =>
      pick(option, keepList.some((entry) => entry.option === option), label))}</div></div>`)}
    ${more(found.length, GROUPS_SHOWN, "skills or kinds of bonuses")}`;
}

function keepCard(action: string, database: Database, settings: LootSettings, groups: LootKeepGroup[],
  { bonus: query }: LootSearch, error: string | null) {
  const { keepList } = settings;
  const named = new Map(groups.flatMap(({ choices }) => choices).map((choice): [number, LootKeepChoice] =>
    [choice.option, choice]));
  return html`<div class="card" id="keep">
    <h2>Keep list</h2>
    <p class="muted">Loot gear, charms, Masterworks and other gear with a bonus on this list are picked up, whatever the
      setting for their kind says. Leave a minimum empty to keep any value. For bonuses that lower something,
      such as cast time, SP cost or damage from monsters, the minimum is how much they lower it by.</p>
    <form method="post" action="${action}">
      ${formStart("keep")}
      ${keepList.length ? html`<table class="data">
        <thead><tr><th>Bonus</th><th>Minimum</th><th></th></tr></thead><tbody>
        ${keepList.map(({ option, least }) => {
          const name = named.get(option)?.name ?? optionText(database, option, "n");
          return html`<tr><td>${name}</td>
            <td><input type="number" name="least-${option}" value="${least || ""}" min="0" max="${MAX_LOOT_KEEP_LEAST}"
              placeholder="Any" aria-label="Minimum ${name}" style="width: 7em;"></td>
            <td><button name="remove" value="${option}" aria-label="Remove ${name}">Remove</button></td></tr>`;
        })}
      </tbody></table>` : ""}
      <p class="actions">${keepList.length ? html`<button type="submit">Save</button>` : ""}
        <span class="muted">${keepList.length} of ${MAX_LOOT_KEEP} bonuses used</span></p>
      ${problem(error)}
      <h3>Add bonuses</h3>
      <div class="row">
        ${searchRow("bonus", "bonus-results", query, "Search bonuses, or type a skill's name", "Search bonuses to add")}
      </div>
      <div id="bonus-results" class="results" aria-live="polite">${bonusResults(settings, groups, query)}</div>
    </form>
  </div>`;
}

// Shows a search box's results while it's typed in, from the page the search leads to, and leaves them scrolled where
// they were when a button in the form loads the page again.
const SEARCH_SCRIPT = `for (const input of document.querySelectorAll("input[data-results]")) {
  const results = document.getElementById(input.dataset.results);
  results.scrollTop = sessionStorage.getItem(results.id);
  sessionStorage.removeItem(results.id);
  let latest = 0;
  input.form.addEventListener("submit", () => {
    latest++;
    sessionStorage.setItem(results.id, results.scrollTop);
  });
  input.addEventListener("input", () => {
    const mine = ++latest;
    setTimeout(async () => {
      if (mine !== latest) return;
      const found = location.pathname + "?" + new URLSearchParams({ [input.name]: input.value });
      let response;
      try { response = await fetch(found); } catch { response = null; }
      if (mine !== latest) return;
      if (!response || !response.ok || response.redirected) { location.href = found; return; }
      const page = new DOMParser().parseFromString(await response.text(), "text/html");
      if (mine === latest) results.replaceChildren(...page.getElementById(results.id).childNodes);
    }, 200);
  });
}`;

/** One loot filter, with a form for each part of it. `error` says why the last change was refused, by the buttons of the
 * card whose `form` asked for it. */
export function lootFilterPage(filter: LootFilter, characters: AccountCharacter[], database: Database,
  bonuses: LootKeepGroup[], items: LootItemChoice[], search: LootSearch,
  error: { form: string; message: string } | null) {
  const action = `/lootfilters/${filter.id}`;
  const settings = parseLootSettings(filter.settings);
  const names = users(filter, characters);
  const errorIn = (form: string) => (error?.form === form ? error.message : null);
  return html`<div class="card">
    <p class="muted"><a href="/lootfilters">Loot filters</a></p>
    <h1>${filter.name}${filter.isDefault ? html` <span class="pill">Default</span>` : ""}</h1>
    ${problem(["items", "keep"].includes(error?.form ?? "") ? null : error?.message ?? null)}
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
  ${itemsCard(action, database, settings, items, search, errorIn("items"))}
  ${keepCard(action, database, settings, bonuses, search, errorIn("keep"))}
  <script>${raw(SEARCH_SCRIPT)}</script>`;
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
