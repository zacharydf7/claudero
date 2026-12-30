// The Journal's Rifts tab (#299): a search over every Memory Rift's maps, the account's favorites, and a way onto a map for
// the character that's in the game.

import { html, raw } from "hono/html";
import type { Database } from "./database.ts";
import { monsterLink, riftPill, themePill } from "./databaseViews.ts";
import { type FoundRift, riftAccess, type RiftData, riftState, type Theme } from "./rifts.ts";
import type { AccountCharacter, WebRequest } from "./store.ts";

/** How many maps a search shows before "Show all". */
export const RIFTS_SHOWN = 25;
/** How many of a map's monsters its row names. */
const NAMED = 4;

export const RIFTS_STYLE = `
  .rifts td:nth-child(3) { white-space: nowrap; }
  .rifts td form { display: inline; }
  .rifts td:last-child { white-space: nowrap; text-align: right; }
  .rifts .mark { background: none; border: 0; padding: 0 0.5rem; font-size: 1.25rem; line-height: 1; color: var(--muted); }
  .rifts .mark.on { color: var(--gold); }
`;

export interface RiftsView {
  query: string;
  found: FoundRift[];
  /** Whether to list everything that was found. */
  all: boolean;
  /** The account's favorites, as maps. */
  favorites: string[];
  /** The rifts the character can get to (riftReach). */
  reach: number;
  /** The maps that are featured this week. */
  featured: Map<string, Theme>;
  /** The account's character that's in the game, whom "Go there" takes. */
  online: AccountCharacter | null;
  /** The last "Go there", while it's worth mentioning. */
  last: WebRequest | null;
  error: string | null;
}

/** The address of the tab with a search. */
export const riftsHref = (query: string) => `/journal?tab=rifts${query ? `&q=${encodeURIComponent(query)}` : ""}`;

function rows({ maps }: RiftData, db: Database, view: RiftsView, shown: FoundRift[]) {
  const button = (action: string, map: string, label: unknown, extra: Record<string, string>, about = "") => html`<form
    method="post" action="/journal/rifts/${action}">${Object.entries({ map, q: view.query, ...extra }).map(([name, value]) =>
      html`<input type="hidden" name="${name}" value="${value}">`)}${about
      ? html`<button class="mark${extra.on ? "" : " on"}" type="submit" title="${about}" aria-label="${about}">${
        label}</button>`
      : html`<button type="submit">${label}</button>`}</form>`;
  return html`<table class="data rifts"><thead><tr><th>Map</th><th>Level</th><th>Rift</th><th>Monsters</th><th></th>
    <th></th></tr></thead><tbody>${shown.map(({ map, locked, open, theme, monsters }) => {
      const { name, level, finds } = maps[map];
      const marked = view.favorites.includes(map);
      const named = (monsters.length ? monsters : finds.slice(1).map(([monster]): [number, null] => [monster, null]))
        .flatMap(([id, share]) => db.monster.has(id) ? [{ monster: db.monster.get(id)!, share }] : []);
      return html`<tr><td><a href="/database/maps/${map}">${name}</a>${themePill(theme)}</td><td>${level}</td>
        <td>${riftState(db, map)?.owner}</td>
        <td>${named.slice(0, NAMED).map(({ monster, share }, i) => html`${i ? ", " : ""}${monsterLink(monster)}${
          share === null ? "" : html` <span class="muted">${share || "under 1"}%</span>`}`)}${named.length > NAMED
          ? html` <span class="muted">and ${named.length - NAMED} more</span>` : ""}</td>
        <td>${locked ? html`<span class="pill muted">Locked</span>` : riftPill(db, map)}</td>
        <td>${open && view.online ? button("go", map, "Go there", {}) : ""}${marked
          ? button("favorite", map, "★", {}, `Take ${name} off your favorites`)
          : button("favorite", map, "☆", { on: "1" }, `Add ${name} to your favorites`)}</td></tr>`;
    })}</tbody></table>`;
}

/** The tab's body. */
export function riftsTab(data: RiftData, db: Database, view: RiftsView) {
  const { query, found, favorites, online, last, error } = view;
  const shown = view.all ? found : found.slice(0, RIFTS_SHOWN);
  const marked = favorites.map((map) => ({ map, monsters: [], share: 0, theme: view.featured.get(map),
    ...riftAccess(data, db, map, view.reach) }));
  const themes = [...new Set(found.flatMap(({ theme }) => theme ?? []))];
  return html`<style>${raw(RIFTS_STYLE)}</style>
    <div class="card"><h2>What do you have in mind?</h2>
      <form class="codex-search" method="get" action="/journal"><input type="hidden" name="tab" value="rifts">
        <input type="search" name="q" value="${query}" aria-label="Search the Memory Rifts"
          placeholder="A monster, card or place, or try fire demon, mvp, 90-110 or featured"><button type="submit">Search</button></form>
      <p class="muted">Every word has to fit the same monster or place. In the game, <code>@rift</code> finds the same maps.
        ${online ? html`<strong>Go there</strong> takes ${online.name}, who has to be in a camp or a town.`
          : "While one of your characters is in the game, you can send them to a map from here."}</p>
      ${error ? html`<p class="error">${error}</p>` : last ? html`<p${last.state === "refused" ? raw(' class="error"')
        : ""}>${last.state === "pending" ? "Opening the rift…" : last.message}</p>` : ""}</div>
    ${marked.length && !query ? html`<div class="card"><h2>Your favorites</h2>
      ${rows(data, db, view, marked)}</div>` : ""}
    <div class="card"><h2>${query ? html`Maps for “${query}”` : "Open to you this week"}</h2>
      ${found.length ? html`<p class="muted">${found.length === 1 ? "1 map" : `${found.length} maps${query
        ? ", the ones you can get to this week first" : ", the featured ones first"}`}.</p>${themes.length
        ? html`<ul class="muted">${themes.map(({ name, says }) => html`<li><strong>${name}:</strong> ${says}.</li>`)}</ul>`
        : ""}${rows(data, db, view, shown)}${shown.length < found.length
        ? html`<p><a href="${riftsHref(query)}&all=1">Show all ${found.length}</a></p>` : ""}`
        : html`<p>Nothing in any rift fits. Try part of the name, or fewer words.</p>`}</div>`;
}
