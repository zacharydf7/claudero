import { html, raw } from "hono/html";
import { heldAmount } from "./acts.ts";
import { ACTS_STYLE, questList, respawnRow, statusOf, type QuestView } from "./actsViews.ts";
import type { Database } from "./database.ts";
import { itemLink, monsterLink } from "./databaseViews.ts";
import { albumHas, CALENDAR, eventState, type EventData, type EventsData } from "./events.ts";
import { JOURNAL_STYLE, meter, percent } from "./journalViews.ts";
import { RESPAWN_SCRIPT } from "./respawnViews.ts";
import { riftDate } from "./rifts.ts";
import type { AccountCharacter, RespawnTimer } from "./store.ts";
import { count } from "./views.ts";

// The Christmas items and bosses Santa Claus counts (npc/custom/christmas.txt): candy canes pay for his shop, five
// Krampus Horns buy Krampus's Bell, and the two bosses each earn a Guild Hall trophy (hall.txt).
const CANDY_CANE = 60016;
const KRAMPUS_HORN = 60021;
const HORNS_FOR_BELL = 5;
const XMAS_TROPHIES = [31064, 31065];

const EVENTS_STYLE = `
  .album { columns: 2; margin: .2rem 0 .4rem; }
  @media (max-width: 640px) { .album { columns: 1; } }
`;

/** What the Events page shows: the character whose progress it shows, its data and the account's. */
export interface EventsView extends QuestView {
  characters: AccountCharacter[];
  /** The account's kills of each monster (its bestiary). */
  kills: Map<number, number>;
  /** The account's variables the events keep (#XmasPresent, the album's #AlbC), by name. */
  accountNumbers: Map<string, number[]>;
  /** The dead monsters from the events' slow spawns, the soonest back first. */
  respawns: RespawnTimer[];
  /** The items that end with an event and that the account keeps in Kafra storage, a Storehouse tab or a locker. */
  kept: number[];
}

const eventsHref = (charId: number) => `/events?char=${charId}`;

/** A Unix time's date in the game's calendar (UTC), as a number like 20261215, as gettime(DT_YYYYMMDD) gives it. */
export const gameDay = (now: number) => Number(new Date(now * 1000).toISOString().slice(0, 10).replaceAll("-", ""));

const have = (view: EventsView, itemId: number) => heldAmount(view.carried, view.stored, itemId);

/** Whether the account's album holds a card. */
const inAlbum = (data: EventsData, view: EventsView) => (card: number) =>
  albumHas(view.accountNumbers.get("#AlbC") ?? [], data.cardRanges, card);

const albumCards = (event: EventData) => [...event.album.regular, ...event.album.boss];

/** Whether the account has killed a Christmas boss, which earns its Guild Hall trophy. */
const trophyEarned = (view: EventsView, mob: number) => Boolean(view.kills.get(mob));

/** How much of Christmas the character has finished: Santa's quests, the album set's cards and the trophies. */
function christmasCompletion(event: EventData, data: EventsData, view: EventsView, name: string) {
  const cards = albumCards(event);
  const done = event.quests.filter((quest) => statusOf(quest, view).state === "done").length
    + cards.filter(inAlbum(data, view)).length + XMAS_TROPHIES.filter((mob) => trophyEarned(view, mob)).length;
  const total = event.quests.length + cards.length + XMAS_TROPHIES.length;
  const label = `${percent(done, total)}% done`;
  return html`<p><strong>${name}: ${label}</strong> <span class="muted">${done} of ${total} in all, counting Santa's
    quests plus the account's album set cards and trophies</span></p>${meter(done, total, label)}`;
}

/** The Christmas album set, card by card, with the ones the account's album holds marked. */
function albumLine(event: EventData, data: EventsData, view: EventsView, database: Database) {
  const held = inAlbum(data, view);
  const cards = albumCards(event);
  const regular = event.album.regular.filter(held).length;
  const boss = event.album.boss.filter(held).length;
  return html`<li><strong>Christmas album set:</strong> ${regular} of ${event.album.regular.length} cards, ${boss} of
    ${event.album.boss.length} boss cards.
    <ul class="album">${cards.map((card) => {
      const item = database.item.get(card);
      return html`<li${held(card) ? raw(' class="up"') : ""}>${item ? itemLink(item) : `Card ${card}`}${held(card)
        ? " (in your album)" : ""}</li>`;
    })}</ul></li>`;
}

function trophyLine(view: EventsView, database: Database) {
  return html`<li><strong>Guild Hall trophies:</strong> ${XMAS_TROPHIES.map((mob, i) => {
    const monster = database.monster.get(mob);
    const earned = trophyEarned(view, mob);
    return html`${i ? ", " : ""}${monster ? monsterLink(monster) : `Monster ${mob}`}
      <span class="${earned ? "up" : "muted"}">${earned ? "earned" : "not yet"}</span>`;
  })}.</li>`;
}

/**
 * What the character can only get while Christmas runs: Santa's quests, and the items only he and the Workshop Elf
 * give, marked once the character or any of the account's storage has one.
 */
function endsWithEvent(event: EventData, view: EventsView, database: Database, running: boolean) {
  const name = view.character?.name;
  if (!name) return "";
  const done = event.quests.filter((quest) => statusOf(quest, view).state === "done");
  return html`<section class="card"><h2>Ends with the event</h2>
    <ul class="progress">
      <li><strong>Santa's quests:</strong> ${done.length} of ${event.quests.length} done by ${name}${done.length
        ? html` (${done.map((quest) => quest.title).join(", ")})` : ""}.</li>
      <li><strong>Only from Santa and the Workshop Elf:</strong>
        <ul class="album">${CALENDAR[event.key].ends.map((itemId) => {
          const item = database.item.get(itemId);
          const held = have(view, itemId) > 0 || view.kept.includes(itemId);
          return html`<li${held ? raw(' class="up"') : ""}>${item ? itemLink(item) : `Item ${itemId}`}${held
            ? ` (${name} or storage has one)` : ""}</li>`;
        })}</ul></li>
    </ul>
    <p class="muted">${running ? "Santa's quests and shop and the Elf's crafting stop when December ends and come back next December."
      : html`Santa's quests and shop and the Elf's crafting come back next December. Until then, Santa and the <a href="/relics">Relics page</a> trade
        leftover candy canes for Shard Dust.`} Everything else, from Lutie's monsters and their drops to
      the album and the trophies, stays all year.</p>
  </section>`;
}

/**
 * Christmas: Santa's quests for the character while it runs, what the account has of the event, what ends with it,
 * and the respawns of its maps, which stay open all year.
 */
function christmas(event: EventData, data: EventsData, view: EventsView, database: Database, running: boolean,
  now: number) {
  const name = view.character?.name;
  const taken = view.accountNumbers.get("#XmasPresent")?.[0] === gameDay(now);
  const item = (itemId: number) => {
    const found = database.item.get(itemId);
    return found ? itemLink(found) : `item ${itemId}`;
  };
  const horns = have(view, KRAMPUS_HORN);
  const account = running ? html`
    <li><strong>Today's present:</strong> ${taken ? html`<span class="up">taken</span>. Santa has another tomorrow.`
      : "waiting for you at Santa's."}</li>
    ${name ? html`<li><strong>${item(CANDY_CANE)}:</strong> ${count(have(view, CANDY_CANE))} on ${name} and in Kafra
      storage.</li>
    <li><strong>${item(KRAMPUS_HORN)}:</strong> ${count(horns)} of ${HORNS_FOR_BELL} on ${name} and in Kafra storage,
      ${horns >= HORNS_FOR_BELL ? "enough for Krampus's Bell from Santa"
        : "to trade with Santa for Krampus's Bell"}.</li>`
      : ""}` : "";
  return html`
    ${running ? html`<section class="card"><h2>Santa's quests</h2>${questList(event.quests, view, database)}</section>`
      : ""}
    <section class="card"><h2>Your account</h2>
      <ul class="progress">${account}${albumLine(event, data, view, database)}${trophyLine(view, database)}</ul>
      <p class="muted">${running ? "The present, the album and the trophies count for the whole account. "
        : "Santa's quests and the daily present come back with the event; the album and the trophies stay. "}Everything
        here is as the game last saved it.</p>
    </section>
    ${endsWithEvent(event, view, database, running)}
    <section class="card"><h2>Respawns</h2>
      <table class="data"><thead><tr><th>Monster</th><th>Where</th><th>Comes back in</th><th>Now</th></tr></thead>
        <tbody>
        ${event.respawns.map((spawn) => respawnRow(null, spawn, view.respawns, database))}</tbody></table>
      <p class="muted">The event's monsters that take 5 minutes or more to come back. A server restart brings them all
        back.</p>
      <script>${raw(RESPAWN_SCRIPT)}</script></section>`;
}

/** Each calendar event: whether it's running and till when, or when it starts, and the chosen character's progress. */
export function eventsPage(data: EventsData, database: Database, view: EventsView, now: number) {
  const charId = view.character?.charId;
  return html`<style>${raw(JOURNAL_STYLE)}${raw(ACTS_STYLE)}${raw(EVENTS_STYLE)}</style>
    ${data.events.map((event) => {
      const about = CALENDAR[event.key];
      const state = eventState(about.month, now);
      return html`<section class="card">
        <h2>${about.name} ${state.running
          ? html`<span class="pill up">On until ${riftDate(state.last)}</span>`
          : html`<span class="pill muted">Starts ${riftDate(state.from)}</span>`}</h2>
        <p>Levels ${about.levels[0]}–${about.levels[1]}, in ${about.where}. The
          <a href="/guide/${event.key}">${about.name} guide</a> explains how it works.</p>
        ${view.characters.length ? html`<nav class="journal-filters" aria-label="Character">${
          view.characters.map((ch) => html`<a href="${eventsHref(ch.charId)}"${ch.charId === charId
            ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>`
          : html`<p class="muted">Make a character in the game to follow its quests here.</p>`}
        ${state.running && view.character && event.key === "christmas"
          ? christmasCompletion(event, data, view, view.character.name) : ""}
      </section>
      ${event.key === "christmas" ? christmas(event, data, view, database, state.running, now) : ""}`;
    })}`;
}
