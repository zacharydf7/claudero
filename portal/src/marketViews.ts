import { html } from "hono/html";
import { stackCell, stackIcon } from "./accountViews.ts";
import type { Database } from "./database.ts";
import type { AccountCharacter, Listing, Sale } from "./store.ts";
import { count, time } from "./views.ts";

/** The most of a character's sales its page shows, besides those whose zeny waits at the clerk. */
export const SALES_SHOWN = 20;

/** How long a listing has left, such as "6d 3h", "5h" or "under an hour", at `now` (seconds since the epoch). */
export function timeLeft(expires: Date, now: number) {
  const hours = Math.floor((expires.getTime() / 1000 - now) / 3600);
  if (hours < 1) return "under an hour";
  return hours >= 24 ? `${Math.floor(hours / 24)}d ${hours % 24}h` : `${hours}h`;
}

const stallName = (listing: Listing) => listing.sign || `${listing.seller}'s Stall`;

/** The Market page: every stall's listings, or with `search` the listings with it in their item's name. */
export function marketPage(database: Database, listings: Listing[], search: string, now: number) {
  const wanted = search.toLowerCase();
  const matching = wanted ? listings.filter((listing) =>
    (database.item.get(listing.stack.itemId)?.name ?? "").toLowerCase().includes(wanted)) : listings;
  const stalls = Map.groupBy(matching, (listing) => listing.charId);
  return html`<div class="card">
    <h1>Market</h1>
    <p class="muted">What players have on sale in the Market Square. To buy, visit the seller's stall there, or browse
      every seller at the Consignment Clerk. Get there from any camp's Market Porter, or type @market. To sell, hand
      your items to the Consignment Clerk.</p>
    <form method="get" action="/market" class="row">
      <input name="q" value="${search}" placeholder="Part of a name" aria-label="Item name"
        style="flex: 1; width: auto;">
      <button type="submit">Search</button>
    </form>
    ${!listings.length ? html`<p class="muted">Nobody has anything on sale right now.</p>`
      : !matching.length ? html`<p class="muted">Nothing on sale has "${search}" in its name.</p>` : ""}
  </div>
  ${[...stalls.values()].map((stall) => html`<div class="card">
    <h2>${stallName(stall[0])}</h2>
    ${stall[0].sign ? html`<p class="muted">${stall[0].seller}</p>` : ""}
    <table class="data"><thead><tr><th></th><th>Item</th><th>Left</th><th>Zeny each</th><th>Time left</th></tr></thead>
      <tbody>${stall.map((listing) => html`<tr>${stackIcon(database, listing.stack)}
        <td>${stackCell(database, listing.stack)}</td><td>${count(listing.stack.amount)}</td>
        <td>${count(listing.price)}</td><td>${timeLeft(listing.expires, now)}</td></tr>`)}</tbody>
    </table>
  </div>`)}`;
}

/** The character page's Market stall card: its listings, with forms to lower a price or take a listing back, what
 * waits at the clerk, and its latest sales. Empty for a character that has never sold anything. */
export function marketCard(character: AccountCharacter, database: Database, listings: Listing[], sales: Sale[],
  now: number) {
  if (!listings.length && !sales.length) return "";
  const action = `/characters/${character.charId}/market`;
  const onSale = listings.filter((listing) => listing.onSale);
  const back = listings.filter((listing) => !listing.onSale);
  const waiting = sales.filter((sale) => sale.waiting).reduce((sum, sale) => sum + sale.zeny, 0);
  const itemName = (itemId: number) => database.item.get(itemId)?.name ?? `Item ${itemId}`;
  return html`<div class="card" id="market">
    <h2>Market stall</h2>
    <p class="muted">${character.name}'s listings at the Market Square's Consignment Clerk. You can lower a price or
      take a listing back here; to raise a price, see the clerk. A listing you take back waits at the clerk with your
      sales' zeny until you collect it.</p>
    ${onSale.length ? html`<table class="data"><thead><tr><th></th><th>Item</th><th>Left</th><th>Zeny each</th>
      <th>Time left</th><th></th></tr></thead><tbody>
      ${onSale.map((listing) => html`<tr>${stackIcon(database, listing.stack)}
        <td>${stackCell(database, listing.stack)}</td><td>${count(listing.stack.amount)}</td>
        <td><form method="post" action="${action}" class="row">
          <input type="hidden" name="do" value="lower"><input type="hidden" name="listing" value="${listing.id}">
          <input type="number" name="price" value="${listing.price}" min="1" max="${listing.price}" required
            aria-label="New price for each ${itemName(listing.stack.itemId)}" style="width: 9em;">
          <button type="submit">Lower</button>
        </form></td>
        <td>${timeLeft(listing.expires, now)}</td>
        <td><form method="post" action="${action}">
          <input type="hidden" name="do" value="back"><input type="hidden" name="listing" value="${listing.id}">
          <button type="submit">Take back</button>
        </form></td></tr>`)}
    </tbody></table>` : html`<p class="muted">Nothing on sale.</p>`}
    ${back.length || waiting ? html`<h3>Waiting at the Consignment Clerk</h3>
      <ul>${waiting ? html`<li>${count(waiting)} zeny from sales</li>` : ""}${back.map((listing) =>
        html`<li>${stackCell(database, listing.stack)}${listing.stack.amount > 1
          ? ` x ${count(listing.stack.amount)}` : ""}</li>`)}</ul>` : ""}
    ${sales.length ? html`<h3>Sales</h3>
      <table class="data"><thead><tr><th>Sold</th><th>Item</th><th>Amount</th><th>Buyer</th><th>Zeny</th></tr></thead>
        <tbody>${sales.map((sale) => html`<tr><td>${time(sale.sold)}</td><td>${itemName(sale.itemId)}</td>
          <td>${count(sale.amount)}</td><td>${sale.buyer}</td><td>${count(sale.zeny)}${sale.waiting
            ? html` <span class="muted">(at the clerk)</span>` : ""}</td></tr>`)}</tbody>
      </table>` : ""}
  </div>`;
}
