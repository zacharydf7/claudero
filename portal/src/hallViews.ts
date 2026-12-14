import { html, raw } from "hono/html";
import type { Database } from "./database.ts";
import { itemIcon, itemLink } from "./databaseViews.ts";
import {
  bonusesAt, donations, levelText, MAX_LEVEL, STOREHOUSE, weeklyMaterial, type HallData,
} from "./hall.ts";
import { JOURNAL_STYLE, meter } from "./journalViews.ts";
import type { HallRecord, ItemStack, WebRequest } from "./store.ts";
import { count, time } from "./views.ts";

const STYLE = `
  .hall-grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    margin-bottom: 1rem; }
  .hall-grid .card { margin: 0; }
  .hall-grid ul { margin: .4rem 0 0; padding-left: 1.1rem; font-size: .85rem; }
  .donate form { margin: 0; }
  ul.hall-log { list-style: none; margin: .5rem 0 0; padding: 0; font-size: .9rem; }
  ul.hall-log li { display: flex; flex-wrap: wrap; gap: .25rem 1rem; align-items: baseline; padding: .3rem 0;
    border-top: 1px solid var(--line); }
  ul.hall-log form { margin: 0; }
`;

/** The donation that `request` (arg "<building>,<item>") asked for, as text. */
function donationText(data: HallData, database: Database, request: WebRequest) {
  const [building, item] = request.arg.split(",").map(Number);
  const what = item ? database.item.get(item)?.name ?? `item ${item}` : "every material it takes";
  return `${data.names[building] ?? "A building"}: ${what}`;
}

/**
 * The latest donations: what the game said about each, or that it's waiting. While no character is online, a waiting
 * one can be taken back.
 */
function donationLog(data: HallData, database: Database, requests: WebRequest[], online: boolean) {
  if (!requests.length) return "";
  return html`<h3>Your donations</h3>
    <ul class="hall-log">${requests.map((request) => html`<li>
      <span>${donationText(data, database, request)}</span>
      ${request.state === "pending"
        ? online
          ? html`<span class="muted">Sent: the game applies it in a few seconds.</span>`
          : html`<span class="muted">Waiting for one of your characters to log in.</span>
            <form method="post" action="/hall/cancel"><input type="hidden" name="request" value="${request.id}">
              <button type="submit" class="link" aria-label="Take back ${donationText(data, database, request)}">Take
                back</button></form>`
        : html`<span class="${request.state === "done" ? "notice" : "error"}">${request.message}</span>
          <span class="muted">${time(request.createdAt)}</span>`}
    </li>`)}</ul>`;
}

/** A building's card: its level, its Supplies toward the next, that level's bonuses and every bonus so far. */
function buildingCard(data: HallData, hall: HallRecord, building: number) {
  const level = hall.levels[building];
  const cost = data.costs[level];
  const sofar = bonusesAt(data, building, level);
  return html`<section class="card">
    <h3>${data.names[building]}</h3>
    <div><strong>Level ${level}</strong> of ${MAX_LEVEL}</div>
    ${level < MAX_LEVEL
      ? html`${meter(hall.supplies[building], cost, `${count(hall.supplies[building])} of ${count(cost)} Supplies`)}
        <div class="muted">${count(hall.supplies[building])} / ${count(cost)} Supplies to level ${level + 1}</div>
        <p>Next: ${levelText(data, building, level + 1)}.</p>`
      : html`${meter(1, 1, "The highest level")}<p class="muted">The highest level.</p>`}
    ${sofar.length ? html`<div class="muted">So far:</div><ul>${sofar.map((text) => html`<li>${text}</li>`)}</ul>` : ""}
  </section>`;
}

/** The Donate card: the chosen building's materials in the account's storage, each with a button that gives it. */
function donateCard(data: HallData, database: Database, storage: ItemStack[], weekly: number, building: number,
  requests: WebRequest[], online: boolean) {
  const offer = donations(data, building, storage, weekly);
  const total = offer.reduce((sum, donation) => sum + donation.supplies, 0);
  const button = (item: number, label: string, about = "") => html`<form method="post" action="/hall/donate">
    <input type="hidden" name="building" value="${building}"><input type="hidden" name="item" value="${item}">
    <button type="submit"${about ? html` aria-label="${about}"` : ""}>${label}</button></form>`;
  return html`<section class="card donate" id="donate">
    <h2>Donate from storage</h2>
    <p class="muted">The hall takes materials from your account's Kafra storage, never from a character's bag, and a
      donation takes all you have of that material. Each material feeds one building; the Storehouse also takes any
      other building's, at half its worth. Close your storage in the game before you donate.</p>
    <nav class="journal-filters" aria-label="Building">${data.names.map((name, b) => html`<a
      href="/hall?building=${b}#donate"${b === building ? raw(' class="here" aria-current="page"') : ""}>${name}</a>`)}
    </nav>
    ${offer.length
      ? html`<table class="data">
          <thead><tr><th></th><th>Material</th><th>In storage</th><th>Supplies</th><th></th></tr></thead>
          <tbody>${offer.map((donation) => {
            const item = database.item.get(donation.item);
            const name = item?.name ?? `Item ${donation.item}`;
            return html`<tr><td class="pic">${item ? itemIcon(item) : ""}</td>
              <td>${item ? itemLink(item) : name}${donation.item === weekly
                ? html` <span class="badge">Double this week</span>` : ""}${donation.half
                ? html` <span class="muted">(half)</span>` : ""}</td>
              <td>${count(donation.amount)}</td><td>${count(donation.supplies)}</td>
              <td>${button(donation.item, "Donate", `Donate ${name}`)}</td></tr>`;
          })}</tbody>
        </table>
        ${offer.length > 1 ? button(0, `Donate everything (${count(total)} Supplies)`) : ""}`
      : html`<p class="muted">Your Kafra storage has nothing the ${data.names[building]} takes.${building === STOREHOUSE
        ? "" : " The Storehouse takes every material, other buildings' at half their worth."}</p>`}
    ${donationLog(data, database, requests, online)}
  </section>`;
}

/** The trophy room: each boss's statue, darkened until the account has it, with where it's found and its bonus. */
function trophyCard(data: HallData, database: Database, have: boolean[]) {
  const earned = have.filter(Boolean).length;
  return html`<section class="card">
    <h2>Trophy room</h2>
    <p>You have <strong>${earned} of ${data.trophies.length}</strong> trophies. Each adds +1% damage against its boss's
      race, or +2% for an MVP, and every ${data.trophyStep} trophies add another +1% against all bosses:
      <strong>+${Math.floor(earned / data.trophyStep)}%</strong> so far.</p>
    <ul class="bestiary">${data.trophies.map((trophy, i) => {
      const info = database.monster.get(trophy.mob);
      const bonus = info ? `+${info.kind === "mvp" ? 2 : 1}% damage against ${info.race} monsters` : "";
      return html`<li><a href="/database/monsters/${trophy.mob}"${have[i] ? "" : raw(' class="unseen"')}>
        <span class="ring" style="--p: ${have[i] ? 100 : 0}; --ring: var(--gold)"><span>${info?.picture
          ? html`<img src="/img/monster/${info.picture}.png" alt="" loading="lazy">` : ""}</span></span>
        <span class="name">${info?.name ?? `Monster ${trophy.mob}`}</span>
        <span class="tier">${have[i] ? "Earned" : "Not yet"}</span>
        <span class="muted">${trophy.where[0].toUpperCase()}${trophy.where.slice(1)}</span>
        ${bonus ? html`<span class="muted">${bonus}</span>` : ""}
      </a></li>`;
    })}</ul>
  </section>`;
}

/**
 * The Guild Hall page: the account's buildings, this week's material, donations from its Kafra storage to the chosen
 * `building`, and its trophies. `have` says which of the trophy room's bosses the account has. With `reloadSeconds`,
 * the page reloads itself after that long, to show a donation once the game has applied and saved it.
 */
export function hallPage(data: HallData, database: Database, hall: HallRecord, have: boolean[], storage: ItemStack[],
  requests: WebRequest[], online: boolean, building: number, nowSeconds: number, reloadSeconds: number,
  error: string | null = null) {
  const weekly = weeklyMaterial(data, nowSeconds);
  const item = database.item.get(weekly.item);
  return html`<style>${raw(JOURNAL_STYLE)}${raw(STYLE)}</style>
    ${error ? html`<p class="error">${error}</p>` : ""}
    <section class="card">
      <h2>This week's request</h2>
      <p>${item ? html`${itemIcon(item)} ${itemLink(item)}` : `Item ${weekly.item}`} counts double, at the
        Quartermaster and here, until ${time(new Date(weekly.ends * 1000))}.</p>
    </section>
    <div class="hall-grid">${data.names.map((_, b) => buildingCard(data, hall, b))}</div>
    ${donateCard(data, database, storage, weekly.item, building, requests, online)}
    ${trophyCard(data, database, have)}
    ${reloadSeconds ? html`<script>setTimeout(() => location.reload(), ${reloadSeconds * 1000});</script>` : ""}`;
}
