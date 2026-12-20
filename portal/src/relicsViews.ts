// The Relics page (#193): the relics an account holds, what the camp guide trades them for, and the trades sent to the
// game.

import { html, raw } from "hono/html";
import type { Runs } from "./calc/runs.ts";
import { haveIn } from "./crafting.ts";
import type { Database } from "./database.ts";
import { holdingPlaces, itemIcon, itemLink } from "./databaseViews.ts";
import { JOURNAL_STYLE } from "./journalViews.ts";
import { MAX_RELIC_TRADE, type RelicData, relicClears, relicHours } from "./relics.ts";
import type { AccountCharacter, ItemHolding, WebRequest } from "./store.ts";
import { count, requestLog } from "./views.ts";

/** What a signed-in account's page shows: its relics and reward bases, and the character that trades. */
export type RelicsView = { holdings: ItemHolding[]; characters: AccountCharacter[]; character: AccountCharacter | null;
  requests: WebRequest[] };

/** The exchange. `view` is null for a visitor. `error` says why a request was refused. */
export function relicsPage(data: RelicData, db: Database, runs: Runs, view: RelicsView | null, reloadSeconds = 0,
  error: string | null = null) {
  const character = view?.character ?? null;
  const have = view && character ? haveIn(view.holdings, character) : () => 0;
  const inBag = (id: number) => view!.holdings.some((h) =>
    h.itemId === id && h.place === "inventory" && h.character === character!.name);
  const name = (id: number) => db.item.get(id)?.name ?? `Item ${id}`;
  const link = (id: number) => {
    const item = db.item.get(id);
    return item ? itemLink(item) : `Item ${id}`;
  };
  const icon = (id: number) => {
    const item = db.item.get(id);
    return item ? itemIcon(item) : "";
  };
  const needs = (price: [number, number][]) => html`<ul class="files">${price.map(([id, amount]) => html`<li>
    ${link(id)}: ${character ? `${count(Math.min(have(id), amount))} of ` : ""}${count(amount)}</li>`)}</ul>`;
  const effort = (price: [number, number][]) => {
    const clears = relicClears(data, price);
    const hours = relicHours(data, runs, price);
    return `${clears} clears, ${hours < 10 ? hours.toFixed(1) : Math.round(hours)} hours`;
  };
  const trade = (kind: string, fields: unknown, button: string) => html`<form method="post" action="/relics/trade"
    class="picker"><input type="hidden" name="char" value="${character!.charId}">
    <input type="hidden" name="kind" value="${kind}">${fields}
    <div><button type="submit">${button}</button></div></form>`;
  return html`<style>${raw(JOURNAL_STYLE)}</style>
    ${error ? html`<p class="error">${error}</p>` : ""}
    <p>Every clear of ${data.instance} pays each player ${data.pays[1]} ${name(data.pays[0])}, and its bosses drop more.
      The Old Delver in Hunter's Rest takes relics for the rewards below; the <a href="/guide/relics">Relics guide</a>
      explains the run.</p>
    <div class="card"><h2>Your relics</h2>
      ${!view ? html`<p class="muted"><a href="/login">Sign in</a> to see your relics and trade them.</p>`
        : view.characters.length ? html`<nav class="journal-filters" aria-label="Character">${view.characters.map((ch) =>
          html`<a href="/relics?char=${ch.charId}"${ch.charId === character?.charId
            ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>`
        : html`<p class="muted">Make a character in the game to trade relics here.</p>`}
      <table class="data"><thead><tr><th></th><th>Relic</th><th>A clear brings</th><th>Shard Dust for one</th>
        ${view ? html`<th>Where yours are</th>` : ""}</tr></thead><tbody>
        ${data.relics.map((relic) => {
          const held = view?.holdings.filter((holding) => holding.itemId === relic.id) ?? [];
          return html`<tr><td class="pic">${icon(relic.id)}</td><td>${link(relic.id)}</td>
            <td>About ${relic.perClear.toFixed(1)}</td><td>${relic.dust}</td>
            ${view ? html`<td>${held.length ? holdingPlaces(held) : html`<span class="muted">None</span>`}</td>` : ""}
          </tr>`;
        })}</tbody></table>
      <p class="muted">What a clear brings is the average for a player alone, within 3 levels of the boss (level
        ${data.bossLevel}) and without the locked chest. Bosses drop less the further your level is from theirs, down to
        half from 16 levels away; what the clear itself pays stays the same.</p>
      ${character ? html`<h3>Trade for Shard Dust</h3>${trade("RelicDust", html`
        <div><label for="dust-relic">Relic</label><select id="dust-relic" name="item">${data.relics.map((relic) =>
          html`<option value="${relic.id}">${name(relic.id)}: ${relic.dust} dust each</option>`)}</select></div>
        <div><label for="dust-amount">How many</label><input id="dust-amount" name="amount" type="number" min="1"
          max="${MAX_RELIC_TRADE}" value="1" required></div>`, "Trade")}` : ""}
    </div>
    <div class="card" id="rewards"><h2>Rewards</h2>
      ${character ? html`<p class="muted">Trades sent from here use ${character.name}'s bag, Kafra storage and bought
        lockers, and put the reward in the bag. The game makes each within seconds while ${character.name} is online, or
        when ${character.name} next logs in.</p>` : ""}
      <table class="data"><thead><tr><th></th><th>Reward</th><th>Price</th><th>Solo clears and hours</th>
        ${character ? html`<th></th>` : ""}</tr></thead><tbody>
        ${data.rewards.map((reward) => html`<tr><td class="pic">${icon(reward.id)}</td><td>${link(reward.id)}</td>
          <td>${needs(reward.price)}${reward.base ? html`<p class="muted">And a plain ${link(reward.base)} in the bag:
            no refine, cards or bonuses.</p>` : ""}</td>
          <td>${effort(reward.price)}</td>
          ${character ? html`<td>${reward.price.every(([id, amount]) => have(id) >= amount)
            && (!reward.base || inBag(reward.base))
            ? trade("RelicBuy", html`<input type="hidden" name="item" value="${reward.id}">`, "Trade")
            : html`<span class="muted">Not enough yet</span>`}</td>` : ""}</tr>`)}
        <tr><td class="pic">${icon(data.hat.id)}</td><td>${link(data.hat.id)}</td>
          <td>${needs(data.hat.price)}<p class="muted">And ${count(data.hat.zeny)} zeny, at the Hatter in Hunter's
            Rest.</p></td><td>${effort(data.hat.price)}</td>${character ? html`<td></td>` : ""}</tr>
      </tbody></table>
      <p class="muted">Clears are based on the averages under Your relics, and hours on how long runs on this server
        usually take.</p>
    </div>
    ${character && view!.requests.length ? html`<div class="card" id="requests">${requestLog("Relic trades",
      view!.requests, (request) => tradeText(data, name, request), character.online,
      `Waiting for ${character.name} to log in.`, "/relics/cancel")}</div>` : ""}
    ${reloadSeconds ? html`<script>setTimeout(() => location.reload(), ${reloadSeconds * 1000});</script>` : ""}`;
}

function tradeText(data: RelicData, name: (id: number) => string, request: WebRequest) {
  const [item, amount] = request.arg.split(",").map(Number);
  if (request.kind === "RelicBuy") return name(item);
  const dust = data.relics.find((relic) => relic.id === item)?.dust ?? 0;
  return `${count(amount * dust)} Shard Dust for ${count(amount)} ${name(item)}`;
}
