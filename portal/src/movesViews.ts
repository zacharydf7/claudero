// What the Storage page needs to move items (#341): the bar that sends what's ticked somewhere else, two places side by
// side, an item's details with its lock, and the moves that wait or were made.

import { html, raw } from "hono/html";
import { stackCell, stackIcon } from "./accountViews.ts";
import { wornName } from "./craftingViews.ts";
import type { Database } from "./database.ts";
import { option } from "./databaseViews.ts";
import { GARDEN_CHEST } from "./lockers.ts";
import {
  canMove, isBeingMade, isBuyback, isSale, isUndone, LATEST_MOVES, lineResult, lineText, moveText, moveZeny, PAST_MOVES,
  stackName, undoOf, waitsFor,
} from "./moves.ts";
import { tagLabel } from "./sortingViews.ts";
import {
  type Found, hasRank, type Held, isNarrowed, pickAddress, type Place, type StoragePick, tagsOn,
} from "./storage.ts";
import type { AccountCharacter, ItemMove, Tag } from "./store.ts";
import { count, time } from "./views.ts";

export const stacks = (n: number) => `${count(n)} ${n === 1 ? "stack" : "stacks"}`;

/** The hidden fields that bring a form of the Storage page back to `pick`. */
const comeBack = (pick: StoragePick) => html`<input type="hidden" name="address" value="${pickAddress(pick,
  { page: pick.page, item: pick.item })}">`;

/** A list of the places that items can go to, without the one that's `open`. The Garden Chest takes none. */
const placeChoice = (places: Place[], open: string) => html`<select name="to" required aria-label="Where to move them"
  style="width: auto;">${option("", "Pick a place", false)}${places.filter(({ id }) => id !== open
  && id !== String(GARDEN_CHEST)).map(({ id, name }) => option(id, name, false))}</select>`;

/** The address of a stack's details, which open above the list. */
export const details = (pick: StoragePick, one: Held) =>
  `${pickAddress(pick, { page: pick.page, beside: "", item: stackName(one) })}#item`;

/** A stack's box to tick, for the form with the ID `form`, or nothing for one that has to stay. A range or everything
 * on the page leaves a locked one out (SCRIPT). */
export const tick = (database: Database, pick: StoragePick, one: Held, form: string) => (canMove(one)
  ? html`<input type="checkbox" name="stack" value="${stackName(one)}" form="${form}" data-amount="${one.stack.amount}"
    data-details="${details(pick, one)}"${one.locked ? raw(" data-locked") : ""}
    aria-label="Tick ${wornName(database, one.stack)}">` : "");

/** What a form says about what's ticked, starting with `none`. For icons, which can't have fields of their own, it asks
 * how many of a single stack to move and links to its details (SCRIPT). */
const ticked = (none: string, icons: boolean) => html`<span data-picked>${none}</span>${icons
  ? html`<label data-part hidden>How many? <input name="amount" type="number" min="1" disabled></label>
  <a data-details hidden>Details</a>` : ""}`;

/** How many of the stacks a pick found a big move or sale takes, which leaves the locked ones, and how many of those
 * stay. */
function openStacks(found: Found[]) {
  const all = found.filter(({ one }) => canMove(one)), open = all.filter(({ one }) => !one.locked).length;
  return { open, locked: all.length - open };
}

/** The button that moves everything a search or a place has, but for what's locked. */
function moveAll(found: Found[], pick: StoragePick) {
  const { open, locked } = openStacks(found);
  return open ? html`<button type="submit" name="all" value="1" class="pick">Move all ${count(open)}${
    isNarrowed(pick) ? " that match" : ""}</button>${locked ? html`<span class="muted">${count(locked)} locked ${
    locked === 1 ? "item stays" : "items stay"}</span>` : ""}` : "";
}

/** A button that asks whether to sell what its form would move. */
const sellButton = (text: string, all = false) => html`<button type="submit" formaction="/storage/sell" formnovalidate${
  all ? raw(` name="all" value="1" class="pick"`) : ""}>${text}</button>`;

/** The bar under what the pick found that moves, sells or tags what's ticked, or moves or sells all of it. */
export const moveBar = (pick: StoragePick, places: Place[], found: Found[]) => html`<form method="post"
  action="/storage/move" id="move" class="row move-form move-bar">${comeBack(pick)}
  ${ticked("Tick what you want to move, sell or tag.", pick.grid)}${placeChoice(places, pick.tab)}
  <button type="submit">Move</button>${moveAll(found, pick)}<span class="muted">or</span>${sellButton("Sell")}${
    openStacks(found).open ? sellButton(isNarrowed(pick) ? "Sell all that match" : "Sell all", true) : ""}
  <span class="muted">or</span>${tagField()}<button type="submit" formaction="/storage/tag" formnovalidate>Tag</button>
  </form>`;

/** One of two places side by side: what the pick finds in it as icons to tick or to drag to the `other` one. */
function side(database: Database, pick: StoragePick, place: Place, other: Place, found: Found[],
  icon: (found: Found) => unknown) {
  const id = `move-${place.id}`;
  return html`<section class="side" aria-label="${place.name}"><h3><a href="${pickAddress(pick,
    { tab: place.id, beside: "" })}">${place.name}</a> <span class="muted">${count(place.used)} / ${
    count(place.slots)}</span></h3>
    ${other.id === String(GARDEN_CHEST) ? html`<p class="muted">Only your garden's harvests go into the ${
      other.name}.</p>` : html`<form method="post" action="/storage/move" id="${id}" class="row move-form">
      ${comeBack(pick)}<input type="hidden" name="to" value="${other.id}">
      ${ticked("Tick items, or drag them across.", true)}
      <button type="submit">Move to ${other.name}</button>${moveAll(found, pick)}</form>`}
    ${found.length ? html`<div class="items">${found.map((one) => icon(one))}</div>`
      : html`<p class="muted">${isNarrowed(pick) ? "Nothing here matches." : "It's empty."}</p>`}</section>`;
}

/** The open place and the one beside it. `icon` shows a stack, with its box if it can move. */
export function sideBySide(database: Database, pick: StoragePick, places: [Place, Place], found: Found[],
  icon: (found: Found, form: string) => unknown) {
  const inPlace = ({ id }: Place) => found.filter(({ one }) => one.place.id === id);
  return html`<div class="sides">${places.map((place, i) => side(database, pick, place, places[1 - i], inPlace(place),
    (one) => icon(one, `move-${place.id}`)))}</div>`;
}

/** The choice of a place to put beside the open one, or the way back from that. */
export function besideChoice(pick: StoragePick, places: Place[]) {
  if (pick.beside) return html`<p><a href="${pickAddress(pick, { beside: "" })}">Show one place at a time</a></p>`;
  const others = places.filter(({ id }) => id !== pick.tab), asked = new URLSearchParams(pickAddress(pick).split("?")[1]);
  return html`<form method="get" action="/storage" class="row move-form">${[...asked].map(([name, value]) =>
    html`<input type="hidden" name="${name}" value="${value}">`)}<label>Side by side with
    <select name="beside" style="width: auto;">${others.map(({ id, name }) => option(id, name, false))}</select></label>
    <button type="submit" class="pick">Show both</button></form>`;
}

/** The field for a tag's name, which suggests the account's tags (tagList). */
const tagField = (required = false) => html`<input name="name" list="tags" maxlength="24" placeholder="A tag, new or old"
  aria-label="Tag" style="width: 10rem;"${required ? raw(" required") : ""}>`;

/** An item's tags, each with a button that takes it off, and the form that adds one. */
function tagForms(pick: StoragePick, tags: Tag[], one: Held) {
  const own = tagsOn(tags, one);
  const tag = (copies: string, text: string) => html`<button type="submit" name="copies" value="${copies}"
    class="pick">${text}</button>`;
  const form = (fields: unknown) => html`<form method="post" action="/storage/tag" class="row move-form">${
    comeBack(pick)}<input type="hidden" name="stack" value="${stackName(one)}">${fields}</form>`;
  return html`${own.length ? form(html`<span>Tagged</span>${own.map((its) => html`<span>${tagLabel(its)} <button
    type="submit" name="off" value="${its.id}" class="link" aria-label="Remove the tag ${its.name}">Remove</button>
    </span>`)}`) : ""}${form(html`${tagField(true)}${hasRank(one.item)
    ? html`${tag("this", "Tag this copy")}${tag("every", "Tag every copy")}`
    : html`${tag("every", "Tag every copy")}${tag("this", "Tag this one")}`}`)}`;
}

/** A stack's details: where the account has more of it, and what to do with it. `more` links to what else is about it. */
export function itemPanel(database: Database, pick: StoragePick, places: Place[], held: Held[], one: Held,
  tags: Tag[], more: unknown) {
  const { stack, place, price, original, locked } = one, name = wornName(database, stack);
  const alike = held.filter((other) => other.original === original);
  const inPlaces = [...Map.groupBy(alike, (other) => other.place)].map(([{ id, name: where }, of], i) => html`${i ? ", "
    : ""}<a href="${pickAddress(pick, { tab: id, beside: "" })}">${where}</a>${of.length > 1 || of[0].stack.amount > 1
    ? ` ×${count(of.reduce((sum, { stack: { amount } }) => sum + amount, 0))}` : ""}`);
  const lock = (copies: string, text: string) => html`<button type="submit" name="copies" value="${copies}"
    class="pick">${text}</button>`;
  const stays = stack.equip ? "Take it off to move it." : stack.favorite ? "It's a favorite, so it stays in the bag."
    : one.moving ? "It's in a move or sale that's still waiting. Cancel that first to do something else with it." : "";
  return html`<div class="card" id="item"><h2>${name}</h2>
    <table class="data"><tbody><tr>${stackIcon(database, stack)}<td>${stackCell(database, stack)}</td></tr></tbody>
    </table>
    <p>In ${place.name}. ${price ? `A shop pays ${count(price)} zeny${stack.amount > 1
      ? ` each, ${count(price * stack.amount)} for all ${count(stack.amount)}` : ""}.` : "Shops pay nothing for it."}
      ${alike.length > 1 ? html`You have it in: ${inPlaces}.` : stack.amount > 1 ? "That's all you have."
        : "It's the only one you have."}</p>
    <p><a href="/database/items/${stack.itemId}">What it's for and where it comes from</a>${more}</p>
    ${stays ? html`<p class="muted">${stays}</p>` : html`<form method="post" action="/storage/move" class="row move-form">
      ${comeBack({ ...pick, item: "" })}<input type="hidden" name="stack" value="${stackName(one)}">
      ${stack.amount > 1 ? html`<label>Amount <input name="amount" type="number" min="1" max="${stack.amount}"
        value="${stack.amount}" required></label>` : ""}
      ${placeChoice(places, place.id)}<button type="submit">Move</button>${price && !locked ? sellButton("Sell") : ""}
      </form>`}
    <form method="post" action="/storage/lock" class="row move-form">${comeBack(pick)}
      <input type="hidden" name="stack" value="${stackName(one)}">${locked ? html`<span>${locked === "this"
        ? "This copy is locked." : "Every copy is locked."}</span>${lock("", "Unlock")}`
        : hasRank(one.item) ? html`${lock("this", "Lock this copy")}${lock("every", "Lock every copy")}`
        : html`${lock("every", "Lock every copy")}${lock("this", "Lock this one")}`}
      <span class="muted">You can't sell a locked item here. "Move all" and ticking a whole page or range skip it, but
        you can still tick it yourself to move it, or move it from here.</span>
    </form>
    ${tagForms(pick, tags, one)}
    ${price || one.junk ? html`<form method="post" action="/storage/junk" class="row move-form">${comeBack(pick)}
      <input type="hidden" name="item" value="${original}">${one.junk ? html`<span>It's on your <a
        href="/storage/selling#junk">junk list</a>.</span><button type="submit" class="pick">Take it off the
        list</button>`
        : html`<button type="submit" name="junk" value="1" class="pick">Put it on my junk list</button><span
        class="muted">One button sells everything on the <a href="/storage/selling#junk">junk list</a>.</span>`}
    </form>` : ""}
    <p><a href="${pickAddress(pick, { page: pick.page })}">Close</a></p></div>`;
}

/** What a move did or waits for, with its lines when `whole`. */
function moveLine(database: Database, view: MovesView, move: ItemMove, whole: boolean) {
  const { places, characters, moves } = view;
  const sale = isSale(move), buyback = isBuyback(move);
  const text = `${move.undoes && !buyback ? "Undo: " : ""}${moveText(database, move, places)}`;
  const button = (action: string, label: string) => html`<form method="post" action="${action}"><input type="hidden"
    name="move" value="${move.id}"><button type="submit" class="link" aria-label="${label} ${text}">${label}</button>
    </form>`;
  const lines = html`<ul>${move.lines.map((line) => html`<li>${lineText(database, line)}${move.doneAt && lineResult(line)
    ? html` <span class="error">${lineResult(line)}</span>` : ""}</li>`)}</ul>`;
  const all = whole && move.lines.length > 1 ? html`<details><summary>What was in it</summary>${lines}</details>` : "";
  if (!move.doneAt) {
    return html`<li><span>${text}</span><span class="muted">${waitsFor(move, characters)}</span>${
      isBeingMade(move, characters) ? "" : button("/storage/move/cancel", sale || buyback ? "Cancel" : "Take back")}${
      all}</li>`;
  }
  const stayed = move.lines.filter(lineResult), some = stayed.slice(0, 5);
  const why = `${some.map((line) => `${lineText(database, line)} ${lineResult(line)}`).join("; ")}${
    stayed.length > some.length ? `; and ${count(stayed.length - some.length)} more` : ""}`;
  const did = sale ? "sold" : buyback ? "bought back" : "moved";
  const zeny = moveZeny(move), paid = zeny ? ` for ${count(zeny)} zeny${move.bank ? sale ? ", now in your bank"
    : " from your bank" : ""}` : "";
  const back = sale ? move.lines.some(({ kept }) => kept) && html`<a href="/storage/selling#sold">Buy back</a>`
    : isUndone(move, moves) ? html`<span class="muted">Undo sent</span>`
      : undoOf(move) && button("/storage/move/undo", "Undo");
  return html`<li><span>${text}</span>${stayed.length ? html`<span class="error">${
    count(move.lines.length - stayed.length)} of ${stacks(move.lines.length)} ${did} in full${paid}. ${why}.</span>`
    : html`<span class="notice">${did[0].toUpperCase()}${did.slice(1)}${paid}.</span>`}
    <span class="muted">${time(move.doneAt)}</span>${back || ""}${all}</li>`;
}

/** The moves to show, and what puts them in words. */
export interface MovesView { moves: ItemMove[]; places: Place[]; characters: AccountCharacter[] }

/** The moves on the Storage page: what waits, and the latest that were made. */
export const latestMoves = (database: Database, view: MovesView) => (view.moves.length ? html`<h3>Moves and sales</h3>
  <ul class="request-log">${view.moves.map((move) => moveLine(database, view, move, false))}</ul>
  ${view.moves.length > LATEST_MOVES - 1 ? html`<p><a href="/storage/moves">All your moves and sales</a></p>`
    : ""}` : "");

/** Every move of the last 30 days, up to PAST_MOVES of them. */
export const movesPage = (database: Database, view: MovesView) => html`<div class="card"><h1>Your moves and sales</h1>
  <p><a href="/storage">Back to your storage</a></p>
  <p>Your last ${PAST_MOVES} moves and sales from the Storage page, for up to 30 days. Undo returns a move's items to
    where they came from, except any that have changed or gone somewhere else since. Items from the Garden Chest can't go
    back into it. What you sold, you can <a href="/storage/selling#sold">buy back</a> for a day.</p>
  ${view.moves.length ? html`<ul class="request-log">${view.moves.map((move) =>
    moveLine(database, view, move, true))}</ul>` : html`<p class="muted">You haven't moved or sold anything yet.</p>`}
  </div>`;

/** Why a move didn't go to the game: `needs` more slots than `free` in `target`. Its form asks for the same again,
 * with only as many as fit. */
export interface NoRoom { target: Place; needs: number; free: number; address: string; stacks: [string, number][] }

export const noRoom = ({ target, needs, free, address, stacks: asked }: NoRoom) => html`<p class="error">These need ${
  count(needs)} free ${needs === 1 ? "slot" : "slots"} in ${target.name}, and it has ${count(free)}.</p>
  ${free || needs < asked.length ? html`<form method="post" action="/storage/move"><input type="hidden" name="address"
    value="${address}"><input type="hidden" name="to" value="${target.id}">${asked.map(([name, amount]) =>
    html`<input type="hidden" name="stack" value="${name}"><input type="hidden" name="amount-${name}"
      value="${amount}">`)}<button type="submit" name="fitting" value="1">Move as many as fit</button></form>` : ""}`;

/** What the bar's script does: says how many are ticked, ticks ranges with Shift, leaving locked ones out, and asks how
 * many when one stack is ticked beside another place. Dragging moves what's ticked, or the stack that's dragged. */
export const SCRIPT = `(() => {
  const boxes = (form) => [...document.querySelectorAll('input[name="stack"][type="checkbox"]')]
    .filter((box) => box.form === form);
  const renew = (form) => {
    const all = boxes(form), on = all.filter((box) => box.checked), says = form.querySelector("[data-picked]");
    says.dataset.none ??= says.textContent;
    says.textContent = on.length ? on.length + " ticked" : says.dataset.none;
    const part = form.querySelector("[data-part]"), one = on.length === 1 && Number(on[0].dataset.amount) > 1;
    if (part) {
      const field = part.querySelector("input");
      part.hidden = field.disabled = !one;
      if (one) field.max = field.value = on[0].dataset.amount;
      const link = form.querySelector("[data-details]");
      link.hidden = on.length !== 1;
      if (on.length === 1) link.href = on[0].dataset.details;
    }
    const every = document.querySelector("[data-every]");
    if (every?.form === form) every.checked = on.length > 0 && all.every((box) => box.checked || "locked" in box.dataset);
  };
  let last = null, shift = false, dragged = null;
  document.addEventListener("pointerdown", (event) => { shift = event.shiftKey; });
  document.addEventListener("change", ({ target }) => {
    if (target.matches("[data-every]")) {
      for (const box of boxes(target.form)) box.checked = target.checked && !("locked" in box.dataset);
      renew(target.form);
    }
    if (!target.matches('input[name="stack"]')) return;
    const all = boxes(target.form), ends = [all.indexOf(last), all.indexOf(target)].sort((a, b) => a - b);
    if (shift && ends[0] >= 0) {
      for (const box of all.slice(ends[0], ends[1] + 1)) {
        if (box === target || !("locked" in box.dataset)) box.checked = target.checked;
      }
    }
    last = target;
    renew(target.form);
  });
  for (const every of document.querySelectorAll("[data-every]")) every.hidden = false;
  for (const side of document.querySelectorAll(".side")) {
    side.addEventListener("dragstart", (event) => {
      const box = event.target.closest("label")?.querySelector('input[name="stack"]');
      if (!box) return;
      if (!box.checked) for (const one of boxes(box.form)) one.checked = one === box;
      renew(box.form);
      dragged = box.form;
      event.dataTransfer.effectAllowed = "move";
      event.dataTransfer.setData("text/plain", "");
    });
    const here = () => dragged && !side.contains(dragged);
    side.addEventListener("dragover", (event) => {
      if (!here()) return;
      event.preventDefault();
      side.classList.add("over");
    });
    side.addEventListener("dragleave", () => side.classList.remove("over"));
    side.addEventListener("dragend", () => { dragged = null; });
    side.addEventListener("drop", (event) => {
      side.classList.remove("over");
      if (!here()) return;
      event.preventDefault();
      const amount = dragged.querySelector("[data-part]:not([hidden]) input");
      if (amount) amount.select();
      else dragged.requestSubmit();
    });
  }
  // Enter in the field for a tag tags what's ticked. By itself it would press Move, the form's first button.
  document.querySelector(".move-bar [name=name]")?.addEventListener("keydown", (event) => {
    if (event.key !== "Enter") return;
    event.preventDefault();
    event.target.nextElementSibling.click();
  });
  const ticks = document.querySelectorAll('input[name="stack"][type="checkbox"]');
  for (const form of new Set([...ticks].map((box) => box.form))) renew(form);
})();`;
