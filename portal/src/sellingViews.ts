// The pages that sell from the Storage page (#341): what a sale takes before somebody confirms it, and the junk list with
// what can still be bought back.

import { html, raw } from "hono/html";
import { stackCell, stackIcon } from "./accountViews.ts";
import { wornName } from "./craftingViews.ts";
import type { Database } from "./database.ts";
import { itemIcon, option } from "./databaseViews.ts";
import { GARDEN_CHEST } from "./lockers.ts";
import { timeLeft } from "./marketViews.ts";
import { lineText, moveZeny, type Picked, stackName } from "./moves.ts";
import { stacks } from "./movesViews.ts";
import { BUYBACK_HOURS, BUYBACK_SALES, SALE_MOST, type SalePlan, saleTotal, soldLines } from "./selling.ts";
import type { Held, Place } from "./storage.ts";
import type { ItemMove, SellChoice } from "./store.ts";
import { count, time } from "./views.ts";

/** Where a sale's zeny goes, or a buyback's comes from. */
const purse = (label: string, bank: boolean) => html`<label>${label} <select name="bank" style="width: auto;">${
  option("", "The character I'm playing", !bank)}${option("1", "My bank", bank)}</select></label>`;

/** Room above a heading that follows a table. */
const SPACED = raw(' style="margin-top: 1.5rem;"');

/** What a sale would take. */
export interface SaleView {
  plan: SalePlan;
  choice: SellChoice;
  /** The Storage page's address to go back to. */
  address: string;
  /** How many stacks more than SALE_MOST were asked for. */
  over: number;
  /** Why it has to be confirmed again, or null. */
  error: string | null;
}

/** A sale's stacks in a table, each with the field that sends it along and, for one that needs a second yes, why. */
function saleRows(database: Database, picked: (Picked & { why?: string })[]) {
  return html`<table class="data"><thead><tr><th></th><th></th><th>Item</th><th>From</th><th>Amount</th><th>Zeny</th></tr>
    </thead><tbody>${picked.map(({ one, amount, why }) => { const name = stackName(one); return html`<tr><td>${why
      ? html`<input type="checkbox" name="sure" value="${name}" data-zeny="${one.price * amount}"
        aria-label="Sell ${wornName(database, one.stack)}">`
      : html`<input type="hidden" name="stack" value="${name}">`}<input type="hidden" name="amount-${name}"
      value="${amount}"></td>${stackIcon(database, one.stack)}<td>${stackCell(database, one.stack)}${why
      ? html` <span class="muted">(${why})</span>` : ""}</td><td>${one.place.name}</td><td>${count(amount)}${
      amount < one.stack.amount ? ` of ${count(one.stack.amount)}` : ""}</td><td>${count(one.price * amount)}</td>
    </tr>`; })}</tbody></table>`;
}

/** What a sale leaves where it is, a line for each reason. */
const stays = ({ locked, carded, unsold }: SalePlan) => [
  locked && html`${stacks(locked)} ${locked === 1 ? "is" : "are"} locked. Unlock ${locked === 1 ? "it" : "them"} first to
    sell ${locked === 1 ? "it" : "them"}.`,
  carded && html`${carded === 1 ? "One piece has" : `${count(carded)} pieces have`} cards in ${carded === 1 ? "it"
    : "them"}. Take the cards out first, at the Artisan or on the <a href="/crafting">Crafting page</a>, or tick the gear
    yourself on the <a href="/storage">Storage page</a> to sell it with its cards.`,
  unsold && html`${stacks(unsold)} can't be sold, because shops don't buy ${unsold === 1 ? "it" : "them"}.`]
  .filter(Boolean);

/** The page that asks whether to sell what was picked. */
export function salePage(database: Database, { plan, choice, address, over, error }: SaleView) {
  const { sure, asks } = plan, total = saleTotal(sure), left = stays(plan);
  return html`<div class="card"><h1>Sell these?</h1>
    ${error ? html`<p class="error">${error}</p>` : ""}
    ${over ? html`<p>A sale takes up to ${SALE_MOST} stacks. ${count(over)} more ${over === 1 ? "stack has"
      : "stacks have"} to wait for the next one.</p>` : ""}
    <form method="post" action="/storage/sell/confirm"><input type="hidden" name="address" value="${address}">
      ${sure.length ? html`<h2>${stacks(sure.length)}, for ${count(total)} zeny</h2>${saleRows(database, sure)}` : ""}
      ${asks.length ? html`<h2${SPACED}>What needs its own tick</h2><p>Tick what you want to sell. Anything you don't tick
        stays.</p>${saleRows(database, asks)}` : ""}
      ${left.length ? html`<h2${SPACED}>What stays</h2><ul>${left.map((line) => html`<li>${line}</li>`)}</ul>` : ""}
      <p>${purse("The zeny goes to", choice.bank)}</p>
      <p><label><input type="checkbox" name="junk" value="1" style="width: auto;"> Put these items on my junk list, to
        sell them all with one button next time</label></p>
      <div class="row"><button type="submit" data-sell="${total}">${sure.length ? `Sell for ${count(total)} zeny`
        : "Sell what's ticked"}</button><a href="${address}">Never mind</a></div>
    </form>
    <p class="muted">That's what shops in town pay. If the character you're playing has Overcharge, it's more. The game
      makes the sale a few seconds after you confirm, once one of your characters is online. To sell from a bag or
      cart, the character carrying it has to be online in a town or camp. You can <a href="/storage/selling#sold">buy it
      back</a> for ${BUYBACK_HOURS} hours.</p>
    <script>${raw(SCRIPT)}</script></div>`;
}

/** What the selling page shows. */
export interface SellingView {
  /** The items on the junk list, and what the account has of them. */
  junk: number[];
  held: Held[];
  choice: SellChoice;
  /** The sales something can be bought back from, latest first, and the moves that wait. */
  sales: ItemMove[];
  waiting: ItemMove[];
  places: Place[];
  /** Why the change just sent was refused, or null. */
  error: string | null;
  /** In seconds since the epoch. */
  now: number;
}

/** The junk list, with a button that sells everything on it. */
function junkCard(database: Database, { junk, held, choice }: SellingView) {
  const own = Map.groupBy(held.filter((one) => one.junk), ({ original }) => original);
  const have = [...own.values()].flat();
  const rows = junk.map((id) => ({ id, name: database.item.get(id)?.name ?? `Item ${id}`, its: own.get(id) ?? [] }))
    .sort((a, b) => a.name.localeCompare(b.name));
  return html`<div class="card" id="junk"><h2>Your junk list</h2>
    <p>One button sells everything on it, from all your storages, lockers, bags and carts. You see the list and the total
      before anything sells. Put an item on the list from its details on the <a href="/storage">Storage page</a>, or
      while you sell it.</p>
    ${have.length ? html`<form method="post" action="/storage/sell"><input type="hidden" name="address"
      value="/storage?state=junk"><button type="submit" name="all" value="1">Sell all your junk: ${
      stacks(have.length)}</button></form>` : junk.length ? html`<p class="muted">You don't have any of it right now.</p>`
      : ""}
    ${rows.length ? html`<table class="data"><thead><tr><th></th><th>Item</th><th>You have</th><th></th></tr></thead>
      <tbody>${rows.map(({ id, name, its }) => html`<tr><td>${database.item.has(id) ? itemIcon(database.item.get(id)!)
        : ""}</td><td><a href="/database/items/${id}">${name}</a></td><td>${count(its.reduce((sum, { stack }) =>
        sum + stack.amount, 0))}</td><td><form method="post" action="/storage/junk"><input type="hidden" name="item"
        value="${id}"><button type="submit" class="link" aria-label="Take ${name} off the list">Take it off</button>
        </form></td></tr>`)}</tbody></table>` : html`<p class="muted">It's empty.</p>`}
    <form method="post" action="/storage/junk" class="row"${SPACED}><button type="submit"
      name="valuables" value="1" class="pick">Add every valuable</button><span
      class="muted">Valuables, such as Stolen Silverware, are only good for selling.</span></form>
    <h3>What needs its own tick</h3>
    <p>Uniques, set items, Masterworks, cards, and gear that's refined or has cards in it sell only if you tick each one
      before you confirm. The same goes for anything that sells for more than the price below. Selling everything at once
      skips gear with cards in it. You can't sell locked items here.</p>
    <form method="post" action="/storage/selling/above" class="row"><label>More than <input name="above"
      value="${choice.above}" inputmode="numeric" size="10" style="width: auto;" required></label> zeny each
      <button type="submit">Save</button></form></div>`;
}

/** What the account can still buy back, a sale at a time or a stack at a time. */
function soldCard(database: Database, { sales, waiting, places, choice, now }: SellingView) {
  const open = sales.map((sale) => ({ sale, lines: soldLines(sale, waiting) })).filter(({ lines }) => lines.length);
  const ends = (sale: ItemMove) => new Date(sale.doneAt!.getTime() + BUYBACK_HOURS * 3_600_000);
  return html`<div class="card" id="sold"><h2>Buy something back</h2>
    <p>For ${BUYBACK_HOURS} hours, you can buy back what you sold here for the zeny you got. The list holds your last ${
      BUYBACK_SALES} sales, up to ${SALE_MOST} stacks in all. When it's full, the oldest drop off.</p>
    ${open.length ? html`<form method="post" action="/storage/buyback">
      <div class="row"><label>Put it <select name="to" style="width: auto;">${option("", "back where it was", true)}${
        places.filter(({ id }) => id !== String(GARDEN_CHEST)).map(({ id, name }) => option(id, `in ${name}`, false))}
        </select></label>${purse("The zeny comes from", choice.bank)}</div>
      ${open.map(({ sale, lines }) => html`<h3>${time(sale.doneAt!)}, for ${count(moveZeny(sale))} zeny <span
        class="muted">(${timeLeft(ends(sale), now)} left)</span></h3>
        <table class="data"><tbody>${lines.map((line) => {
          const text = lineText(database, { ...line, amount: line.kept });
          return html`<tr><td>${text}</td><td>${count(line.kept * line.price)} zeny</td><td><button type="submit"
            class="link" name="buy" value="${sale.id}.${line.line}" aria-label="Buy back ${text}">Buy back</button></td>
            </tr>`; })}</tbody></table>${lines.length > 1 ? html`<p><button type="submit" name="buy"
          value="${sale.id}" class="pick">Buy all ${count(lines.length)} back for ${count(lines.reduce((sum, line) =>
          sum + line.kept * line.price, 0))} zeny</button></p>` : ""}`)}</form>`
      : html`<p class="muted">There's nothing to buy back right now.</p>`}</div>`;
}

export const sellingPage = (database: Database, view: SellingView) => html`<div class="card"><h1>Selling</h1>
  <p><a href="/storage">Back to your storage</a></p>${view.error ? html`<p class="error">${view.error}</p>` : ""}</div>${
  junkCard(database, view)}${soldCard(database, view)}`;

/** Keeps the Sell button's total in step with what's ticked. */
const SCRIPT = `(() => {
  const button = document.querySelector("[data-sell]"), boxes = [...document.querySelectorAll('input[name="sure"]')];
  const renew = () => {
    const ticked = boxes.filter((box) => box.checked);
    const total = ticked.reduce((sum, box) => sum + Number(box.dataset.zeny), Number(button.dataset.sell));
    button.disabled = !total;
    button.textContent = total ? "Sell for " + total.toLocaleString("en-US") + " zeny" : "Sell what's ticked";
  };
  for (const box of boxes) box.addEventListener("change", renew);
  renew();
})();`;
