// The pages that put things in order from the Storage page (#341): the account's rules and tags with the sort they
// decide, and what could be tidied up.

import { html } from "hono/html";
import { stackCell, stackIcon } from "./accountViews.ts";
import type { BuildGuide } from "./buildGuides.ts";
import type { Database } from "./database.ts";
import { option } from "./databaseViews.ts";
import { growCost } from "./lockers.ts";
import { stacks } from "./movesViews.ts";
import { isSortable, ruleText, SORT_MOST, type Sorted, type SortPlan, TAG_COLORS } from "./sorting.ts";
import { hasRank, type Held, pickAddress, pickIn, type Place, tagsOn, worth } from "./storage.ts";
import type { AccountCharacter, Locker, SortRule, Tag } from "./store.ts";
import { count } from "./views.ts";

/** A tag as a small colored label. */
export const tagLabel = ({ name, color }: Tag) => html`<span class="tag tag-${color}">${name}</span>`;

/** The labels of the tags on a stack. */
export const tagLabels = (tags: Tag[], one: Held) => tagsOn(tags, one).map((tag) => html` ${tagLabel(tag)}`);

/** The names of the account's tags, for the fields that take a tag to suggest. */
export const tagList = (tags: Tag[]) => html`<datalist id="tags">${tags.map(({ name }) =>
  html`<option value="${name}"></option>`)}</datalist>`;

const placeOptions = (places: Place[], picked: string) => places.filter(isSortable).map(({ id, name }) =>
  option(id, name, id === picked));

/** The form that makes a search's finds a rule. */
export const ruleForm = (address: string, places: Place[]) => html`<form method="post" action="/storage/rule"
  class="row move-form"><input type="hidden" name="address" value="${address}"><label>All of these belong in <select
  name="to" required style="width: auto;">${option("", "Pick a place", true)}${placeOptions(places, "")}</select></label>
  <button type="submit">Make it a rule</button><a href="/storage/sorting">Your rules</a></form>`;

/** The stacks a plan moves to one place, or that belong there, in a table. */
const sortedRows = (database: Database, its: Sorted[]) => html`<table class="data"><thead><tr><th></th><th>Item</th>
  <th>Amount</th><th>From</th><th>Why</th></tr></thead><tbody>${its.map(({ one, amount, why }) => html`<tr>${
  stackIcon(database, one.stack)}<td>${stackCell(database, one.stack)}</td><td>${count(amount)}</td>
  <td>${one.place.name}</td><td>${why}</td></tr>`)}</tbody></table>`;

/** What a plan would do, with the button that does it. `what` is the plan's name in the form and `bags` is whether it
 * empties bags. */
function planCard(database: Database, { goes, full, locked, more }: SortPlan, { id, what, bags }:
  { id: string; what: "sort" | "gather"; bags: boolean }) {
  const by = (its: Sorted[]) => [...Map.groupBy(its, ({ to }) => to)];
  return html`${goes.length ? by(goes).map(([to, its]) => html`<details${its.length <= 10 ? html` open` : ""}>
    <summary>${stacks(its.length)} to ${to.name}</summary>${sortedRows(database, its)}</details>`)
    : html`<p>There's nothing to move right now.</p>`}
  ${by(full).map(([to, its]) => html`<details><summary>${stacks(its.length)} ${its.length === 1 ? "belongs" : "belong"} in
    ${to.name}, but ${its.length === 1 ? "doesn't fit there, so it stays" : "don't fit there, so they stay"}</summary>${
    sortedRows(database, its)}</details>`)}
  ${locked ? html`<p class="muted">${stacks(locked)} ${locked === 1 ? "is" : "are"} locked and ${locked === 1 ? "stays"
    : "stay"} where ${locked === 1 ? "it is" : "they are"}.</p>` : ""}
  ${more ? html`<p class="muted">One go moves up to ${count(SORT_MOST)} stacks, so ${count(more)} more ${more === 1
    ? "has" : "have"} to wait for the next one.</p>` : ""}
  ${goes.length ? html`<form method="post" action="/storage/sorting/go" class="row"><input type="hidden" name="plan"
    value="${id}"><input type="hidden" name="what" value="${what}">${bags ? html`<input type="hidden" name="bags"
    value="1">` : ""}<button type="submit">Move ${goes.length === 1 ? "it" : `all ${count(goes.length)}`}</button>
    <span class="muted">You can undo it on the Storage page.</span></form>` : ""}`;
}

/** What the page with the rules and tags shows. */
export interface SortingView {
  rules: SortRule[];
  tags: Tag[];
  builds: BuildGuide[];
  held: Held[];
  places: Place[];
  /** How many of the account's stacks come under each rule, in the rules' order. */
  covered: number[];
  /** What a sort would do now, with its planId, or null before somebody asks. */
  preview: { plan: SortPlan; id: string } | null;
  bags: boolean;
  /** Why the change just sent was refused, or null. */
  error: string | null;
}

function sortCard(database: Database, { preview, bags }: SortingView) {
  return html`<div class="card" id="sort"><h2>Sort now</h2>
    <p>Moves everything in your Kafra storage and lockers to where your rules want it. What no rule covers moves from
      Kafra storage to a locker that's set to take its kind, as Quick Stash would do it. Carts, the Garden Chest and
      locked items stay as they are.</p>
    <form method="get" action="/storage/sorting#sort" class="row"><input type="hidden" name="preview" value="1">
      <label style="margin: 0; font-weight: 400;"><input type="checkbox" name="bags" value="1" style="width: auto;"${
        bags ? html` checked` : ""}> Empty my bags too, as Quick Stash would</label>
      <button type="submit">Show me what would move</button></form>
    ${preview ? planCard(database, preview.plan, { id: preview.id, what: "sort", bags,
}) : ""}</div>`;
}

function rulesCard({ rules, tags, builds, places, covered }: SortingView) {
  const rows = rules.map(({ address, place }, i) => {
    const text = ruleText(address, tags, builds);
    const button = (act: string, label: string, name: string, off = false) => html`<button type="submit" name="do"
      value="${act}" class="link" aria-label="${name} ${text}"${off ? html` disabled` : ""}>${label}</button>`;
    return html`<tr><td>${i + 1}</td><td><a href="${address}">${text}</a></td><td>${count(covered[i])}</td>
      <td><form method="post" action="/storage/rules" class="row"><input type="hidden" name="rule" value="${address}">
        <select name="to" aria-label="Place for ${text}" style="width: auto;">${placeOptions(places, String(place))}
        </select>${button("place", "Save", "Save the place for")}${button("up", "Up", "Move up the rule for", !i)}${
        button("down", "Down", "Move down the rule for", i === rules.length - 1)}${
        button("delete", "Delete", "Delete the rule for")}</form></td>
      </tr>`;
  });
  return html`<div class="card" id="rules"><h2>Your rules</h2>
    <p>A rule says where something belongs, such as Tier 3 uniques or everything you tagged. The first rule that fits
      decides. <code>@stash</code> and the Kafras' Quick Stash go by your rules too, before what each locker is set to
      take.</p>
    ${rows.length ? html`<table class="data"><thead><tr><th></th><th>What</th><th>You have</th><th>Where it belongs</th>
      </tr></thead><tbody>${rows}</tbody></table>` : html`<p class="muted">You don't have any rules yet.</p>`}
    <p>To make one, search the <a href="/storage">Storage page</a> by kind, slot, tier, set, act, tag, build or name.
      Then, below the search, pick where the items belong. Leave the other filters off, since a rule can't use
      them.</p></div>`;
}

function tagsCard({ tags, held }: SortingView) {
  return html`<div class="card" id="tags"><h2>Your tags</h2>
    <p>Tag an item from its details on the <a href="/storage">Storage page</a>, or tick several and tag them together.
      Ticked gear gets the tag on just those copies. Anything else gets it on every stack you have. You can search by a
      tag and make rules for it. Deleting a tag also deletes the rules that use it.</p>
    ${tags.length ? html`<table class="data"><thead><tr><th>Tag</th><th>On</th><th></th></tr></thead><tbody>${
      tags.map((tag) => html`<tr><td>${tagLabel(tag)}</td><td><a href="${pickAddress(pickIn(""), { tag: tag.id })}">${
      stacks(held.filter((one) => one.tags.includes(tag.id)).length)}</a></td><td><form method="post"
      action="/storage/tags" class="row"><input type="hidden" name="tag" value="${tag.id}"><input name="name"
      value="${tag.name}" maxlength="24" required aria-label="New name for ${tag.name}" style="width: 10rem;">
      <select name="color" aria-label="Color of ${tag.name}" style="width: auto;">${TAG_COLORS.map((color, i) =>
      option(String(i), color, i === tag.color))}</select><button type="submit" name="do" value="save" class="link"
      aria-label="Save ${tag.name}">Save</button><button type="submit" name="do" value="delete" class="link"
      aria-label="Delete ${tag.name}">Delete</button></form></td></tr>`)}</tbody></table>`
      : html`<p class="muted">You don't have any tags yet.</p>`}</div>`;
}

export const sortingPage = (database: Database, view: SortingView) => html`<div class="card"><h1>Sorting</h1>
  ${view.error ? html`<p class="error">${view.error}</p>` : ""}
  <p><a href="/storage">Back to your storage</a> · <a href="/storage/cleanup">Clean up</a></p></div>
  ${sortCard(database, view)}${rulesCard(view)}${tagsCard(view)}`;

/** What the page with what could be tidied up shows. */
export interface CleanupView {
  held: Held[];
  places: Place[];
  lockers: Locker[];
  /** What bringing stacks of the same item together would do, and its planId. */
  gather: { plan: SortPlan; id: string };
  chosen: AccountCharacter | null;
  error: string | null;
}

/** The uniques, set pieces and Masterworks the account has more than once, which raise their rank. */
function duplicatesCard(database: Database, { held, chosen }: CleanupView) {
  const extra = [...Map.groupBy(held.filter(({ item, duplicate }) => duplicate && hasRank(item)),
    ({ original }) => original).values()].sort((a, b) => b.length - a.length);
  return html`<div class="card"><h2>Duplicates</h2>
    ${extra.length && chosen ? html`<p>A second copy can raise the item's rank for your whole account. You can also <a
      href="/uniques/merge?char=${chosen.charId}">merge all your spares at once</a>.</p>
      <table class="data"><thead><tr><th></th><th>Item</th><th>Copies</th><th></th></tr></thead><tbody>${
      extra.map((its) => html`<tr>${stackIcon(database, its[0].stack)}<td>${its[0].item!.name}</td><td>${its.length}</td>
        <td><a href="/uniques/rank?char=${chosen.charId}&item=${its[0].original}">Raise its rank</a></td></tr>`)}</tbody>
      </table>`
      : html`<p class="muted">You don't have more than one of any unique, set item or Masterwork.</p>`}</div>`;
}

/** Whether a stack is loot to sell: nothing asks for it, it isn't locked and shops buy it. */
const isSpare = (one: Held) => one.unused && !!one.price && !one.locked;

/** The loot that nothing asks for, worth the most first. */
function unusedCard({ held }: CleanupView) {
  const unused = held.filter(isSpare).sort((a, b) => worth([b]) - worth([a]));
  return html`<div class="card"><h2>Loot without a known use</h2>
    ${unused.length ? html`<p>No quest, recipe, trade, skill or build guide asks for these, as far as this site knows.
      They sell for ${count(worth(unused))} zeny in all.
      <a href="/storage?state=unused&sort=worth">See and sell them</a></p>
      <ul>${unused.slice(0, 10).map((one) => html`<li>${one.item!.name} ×${count(one.stack.amount)} in ${one.place.name}:
        ${count(worth([one]))} zeny</li>`)}${unused.length > 10 ? html`<li>and ${count(unused.length - 10)} more</li>`
        : ""}</ul>` : html`<p class="muted">All the loot you could sell has a known use.</p>`}</div>`;
}

/** How full Kafra storage and each locker are, fullest first, and what would make room. */
function spaceCard({ held, places, lockers, gather }: CleanupView) {
  const rows = places.filter(isSortable).sort((a, b) => b.used / b.slots - a.used / a.slots).map((place) => {
    const unused = held.filter((one) => one.place === place && isSpare(one)).length;
    const joined = gather.plan.goes.filter(({ one }) => one.place === place).length;
    const locker = lockers.find(({ id }) => String(id) === place.id), cost = locker && growCost(locker.slots);
    const room = [joined && html`${stacks(joined)} could join others`,
      unused && html`<a href="/storage?tab=${place.id}&state=unused">${stacks(unused)} without a known use</a>`,
      cost && place.used >= place.slots * .8 && html`<a href="/storage?tab=${place.id}">100 more slots for ${count(cost)}
        zeny</a>`].filter(Boolean);
    return html`<tr><td><a href="/storage?tab=${place.id}">${place.name}</a></td><td>${count(place.used)} of ${
      count(place.slots)}</td><td>${room.map((one, i) => html`${i ? ", " : ""}${one}`)}</td></tr>`;
  });
  return html`<div class="card"><h2>Space</h2><table class="data"><thead><tr><th>Place</th><th>Used</th>
    <th>What would make room</th></tr></thead><tbody>${rows}</tbody></table></div>`;
}

export const cleanupPage = (database: Database, view: CleanupView) => html`<div class="card"><h1>Clean up</h1>
  ${view.error ? html`<p class="error">${view.error}</p>` : ""}
  <p><a href="/storage">Back to your storage</a> · <a href="/storage/sorting">Your rules and tags</a></p></div>
  <div class="card" id="gather"><h2>The same item in two places</h2>
    <p>Brings stacks of the same item in your Kafra storage and lockers together: where a rule wants them or, if none
      does, in a locker that's set to take them. Without one, they join your largest stack.</p>
    ${planCard(database, view.gather.plan, { id: view.gather.id, what: "gather", bags: false })}</div>
  ${duplicatesCard(database, view)}${unusedCard(view)}${spaceCard(view)}`;
