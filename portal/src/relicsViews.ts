// The Relics page (#193): each Memory Instance's relics an account holds, what the camp guides trade them for, and the
// trades sent to the game.

import { html, raw } from "hono/html";
import { hasOwnTimes, MIN_CLEARS, type Runs } from "./calc/runs.ts";
import { haveIn } from "./crafting.ts";
import type { Database } from "./database.ts";
import { holdingPlaces, itemIcon, itemLink } from "./databaseViews.ts";
import { JOURNAL_STYLE } from "./journalViews.ts";
import { bootsUpgrades, CANDY_CANE, MAX_RELIC_TRADE, type RelicBoots, relicClears, relicHours, type RelicInstance }
  from "./relics.ts";
import type { AccountCharacter, ItemHolding, ItemStack, WebRequest } from "./store.ts";
import { count, requestLog } from "./views.ts";

/** What a signed-in account's page shows: its relics and reward bases, the character that trades, the Temporal Boots
 * it wears, and whether Candy Canes trade for Shard Dust now. */
export type RelicsView = { holdings: ItemHolding[]; characters: AccountCharacter[]; character: AccountCharacter | null;
  requests: WebRequest[]; boots: ItemStack | null; canes: boolean };

/** What each rung of the boots' ladder adds. */
const RUNGS = ["", "Stat", "Card slot", "Enchant", "Power"];

/** The exchange. `view` is null for a visitor. `error` says why a request was refused. */
export function relicsPage(data: RelicInstance[], db: Database, runs: Runs, view: RelicsView | null, reloadSeconds = 0,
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
  // Hours only from an instance's own clears, since they differ a lot in length.
  const effort = (instance: RelicInstance, price: [number, number][]) => {
    const clears = `${relicClears(instance, price)} clears`;
    if (!hasOwnTimes(runs, instance.run)) return clears;
    const hours = relicHours(instance, runs, price);
    return `${clears}, ${hours < 10 ? hours.toFixed(1) : Math.round(hours)} hours`;
  };
  const trade = (kind: string, fields: unknown, button: string) => html`<form method="post" action="/relics/trade"
    class="picker"><input type="hidden" name="char" value="${character!.charId}">
    <input type="hidden" name="kind" value="${kind}">${fields}
    <div><button type="submit">${button}</button></div></form>`;
  const card = (instance: RelicInstance) => html`<div class="card" id="${instance.run}"><h2>${instance.instance}</h2>
    <p>Every clear pays each player ${instance.pays[1]} ${name(instance.pays[0])}. The ${instance.guide} opens it and
      trades its relics.</p>
    <table class="data"><thead><tr><th></th><th>Relic</th><th>A clear brings</th><th>Shard Dust for one</th>
      ${view ? html`<th>Where yours are</th>` : ""}</tr></thead><tbody>
      ${instance.relics.map((relic) => {
        const held = view?.holdings.filter((holding) => holding.itemId === relic.id) ?? [];
        return html`<tr><td class="pic">${icon(relic.id)}</td><td>${link(relic.id)}</td>
          <td>About ${relic.perClear.toFixed(1)}</td><td>${relic.dust}</td>
          ${view ? html`<td>${held.length ? holdingPlaces(held) : html`<span class="muted">None</span>`}</td>` : ""}
        </tr>`;
      })}</tbody></table>
    <table class="data"><thead><tr><th></th><th>Reward</th><th>Price</th><th>Solo clears and hours</th>
      ${character ? html`<th></th>` : ""}</tr></thead><tbody>
      ${instance.rewards.map((reward) => html`<tr><td class="pic">${icon(reward.id)}</td><td>${link(reward.id)}</td>
        <td>${needs(reward.price)}${reward.base ? html`<p class="muted">And a plain ${link(reward.base)} in the bag:
          no refine, cards or bonuses.</p>` : ""}</td>
        <td>${effort(instance, reward.price)}</td>
        ${character ? html`<td>${reward.price.every(([id, amount]) => have(id) >= amount)
          && (!reward.base || inBag(reward.base))
          ? trade("RelicBuy", html`<input type="hidden" name="item" value="${reward.id}">`, "Trade")
          : html`<span class="muted">Not enough yet</span>`}</td>` : ""}</tr>`)}
      ${instance.hats.map((hat) => html`<tr><td class="pic">${icon(hat.id)}</td><td>${link(hat.id)}</td>
        <td>${needs(hat.price)}<p class="muted">And ${count(hat.zeny)} zeny, at the Hatter in ${hat.camp}.</p></td>
        <td>${effort(instance, hat.price)}</td>${character ? html`<td></td>` : ""}</tr>`)}
    </tbody></table>${instance.boots ? ladder(instance, instance.boots) : ""}</div>`;
  const ladder = (instance: RelicInstance, boots: RelicBoots) => {
    const rungs: [string, [number, number][]][] = [["A stat for a plain pair", [boots.formPrice]],
      ["Changing the stat", [boots.swapPrice]], ["A card slot", [boots.slotPrice]],
      ...boots.enchantPrices.map((price, i): [string, [number, number][]] => [`Enchant, tier ${i + 1}`, [price]]),
      ["A power, after tier 4", [boots.finalPrice]]];
    const worn = view?.boots;
    const level = db.item.get(boots.forms[0])?.level ?? 0;
    return html`<h3>Upgrading Temporal Boots</h3>
      <p>The ${instance.guide} takes a worn pair up one step at a time. Nothing breaks, and the pair keeps its refine
        level, card and bonuses.</p>
      <table class="data"><thead><tr><th>Step</th><th>Price</th><th>Solo clears and hours</th></tr></thead><tbody>
        ${rungs.map(([step, price]) => html`<tr><td>${step}</td><td>${needs(price)}</td>
          <td>${effort(instance, price)}</td></tr>`)}</tbody></table>
      ${character && worn?.itemId === boots.base && character.baseLevel < level ? html`<p class="muted">Boots with a stat
        need base level ${level} to wear, so ${character.name} can't upgrade them yet.</p>`
        : character && worn ? html`<p>${character.name} wears ${link(worn.itemId)}${worn.cards.slice(2).filter(Boolean)
        .map((id, i) => html`${i ? " and " : ", with "}${link(id)}`)}.</p>
        ${trade("RelicBoots", html`<input type="hidden" name="uid" value="${worn.uniqueId}">
          <div><label for="boots-upgrade">Upgrade</label><select id="boots-upgrade" name="upgrade">${
          bootsUpgrades(boots, worn).map(({ rung, pick, item, price: [relic, amount] }) =>
            html`<option value="${rung},${pick}">${RUNGS[rung]}: ${rung === 3
              ? `${boots.kinds[pick]}, tier ${boots.enchants.indexOf(item) % boots.enchantPrices.length + 1} (${name(item)})`
              : name(item)}, for ${count(amount)} ${name(relic)}</option>`)
          }</select></div>`, "Upgrade")}`
        : character ? html`<p class="muted">Put a pair on to upgrade it here.</p>` : ""}`;
  };
  return html`<style>${raw(JOURNAL_STYLE)}</style>
    ${error ? html`<p class="error">${error}</p>` : ""}
    <p>Each Memory Instance pays its own relics at every clear. The guide who opens it trades them for the rewards below,
      one of them a unique found nowhere else. The <a href="/guide/relics">Relics guide</a> explains the runs.</p>
    <div class="card"><h2>Trading</h2>
      ${!view ? html`<p class="muted"><a href="/login">Sign in</a> to see your relics and trade them.</p>`
        : view.characters.length ? html`<nav class="journal-filters" aria-label="Character">${view.characters.map((ch) =>
          html`<a href="/relics?char=${ch.charId}"${ch.charId === character?.charId
            ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>`
        : html`<p class="muted">Make a character in the game to trade relics here.</p>`}
      ${character ? html`<p class="muted">Trades sent from here use ${character.name}'s bag, Kafra storage and bought
        lockers, and put the reward in the bag. The game makes each within seconds while ${character.name} is online, or
        when ${character.name} next logs in.</p>
      <h3>Trade for Shard Dust</h3>${trade("RelicDust", html`
        <div><label for="dust-relic">Relic</label><select id="dust-relic" name="item">${data.map((instance) =>
          html`<optgroup label="${instance.instance}">${instance.relics.map((relic) =>
            html`<option value="${relic.id}">${name(relic.id)}: ${relic.dust} dust each</option>`)}</optgroup>`)}
          ${view!.canes ? html`<optgroup label="Christmas"><option value="${CANDY_CANE.id}">${name(CANDY_CANE.id)}: ${
            CANDY_CANE.dust} dust each (you have ${count(have(CANDY_CANE.id))})</option></optgroup>` : ""}</select>
        </div>
        <div><label for="dust-amount">How many</label><input id="dust-amount" name="amount" type="number" min="1"
          max="${MAX_RELIC_TRADE}" value="1" required></div>`, "Trade")}` : ""}
      <p class="muted">In the tables below, what a clear brings is the average for a player alone, within 3 levels of the
        instance's last boss and without its locked chest. Bosses drop less the further your level is from theirs, down
        to half from 16 levels away; what the clear itself pays stays the same. The number of clears for each reward
        comes from those averages. The hours come from how long runs on this server usually take, and appear once an
        instance has ${MIN_CLEARS} clears here.</p>
    </div>
    ${data.map(card)}
    ${character && view!.requests.length ? html`<div class="card" id="requests">${requestLog("Relic trades",
      view!.requests, (request) => tradeText(data, name, request), character.online,
      `Waiting for ${character.name} to log in.`, "/relics/cancel")}</div>` : ""}
    ${reloadSeconds ? html`<script>setTimeout(() => location.reload(), ${reloadSeconds * 1000});</script>` : ""}`;
}

function tradeText(data: RelicInstance[], name: (id: number) => string, request: WebRequest) {
  const [item, amount, pick] = request.arg.split(",").map(Number);
  if (request.kind === "CaneDust") return `${count(item * CANDY_CANE.dust)} Shard Dust for ${count(item)} ${name(CANDY_CANE.id)}`;
  if (request.kind === "RelicBuy") return name(item);
  if (request.kind === "RelicBoots") {
    const boots = data.find((instance) => instance.boots)!.boots!;
    return `Temporal Boots: ${["", boots.stats[pick], "a card slot", boots.kinds[pick], name(boots.finals[pick])][amount]}`;
  }
  const dust = data.flatMap((instance) => instance.relics).find((relic) => relic.id === item)?.dust ?? 0;
  return `${count(amount * dust)} Shard Dust for ${count(amount)} ${name(item)}`;
}
