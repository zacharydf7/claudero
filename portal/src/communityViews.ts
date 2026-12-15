import { html } from "hono/html";
import { CALENDAR, type EventState } from "./events.ts";
import type { Issue } from "./issues.ts";
import type { ParagonData } from "./paragon.ts";
import { riftDate } from "./rifts.ts";
import type { ParagonCharacter, ServerCounts, WaystoneRecord } from "./store.ts";
import type { Updates } from "./updates.ts";
import {
  childSections, count, eventsCard, homeTitle, issueList, NOTHING_RECORDED, paragonLadderList, releaseList,
  waystoneList,
} from "./views.ts";

/** How many releases, board items and players from each ranking the Community page shows. */
export const COMMUNITY_RELEASES = 5;
export const COMMUNITY_ISSUES = 6;
export const COMMUNITY_PLAYERS = 3;

/** What the Community page shows. */
export interface CommunityView {
  updates: Updates;
  /** Every board item, the latest activity first. */
  issues: Issue[];
  /** The calendar events, the running ones first, then the rest by when they start. */
  events: { key: string; name: string; state: EventState }[];
  /** The top of the Paragon ladder and of the Waystone clears. */
  ladder: ParagonCharacter[];
  waystones: WaystoneRecord[];
  counts: ServerCounts;
  now: number;
}

/** The pages the Community page links to, each with a line about it: the sections under it first. */
const LINKS = [...childSections("/community"),
  { href: "/records", label: "Ranking", about: "The highest Paragon levels and the best Waystone clears." },
  { href: "/guide", label: "Guide", about: "How the server's own systems work, from your first camp on." },
  { href: "/guide/commands", label: "Commands", about: "The chat commands and what each one does." },
  { href: "/database", label: "Database",
    about: "Every item and monster, with drop chances and where each monster spawns." },
  { href: "/download", label: "Download", about: "The game client and its launcher." },
];

/** The event that's on, or else the next one: its dates, levels, where and rewards. */
function featuredEvent({ key, name, state }: CommunityView["events"][number]) {
  const about = CALENDAR[key];
  return html`<div class="card"><h2>${name}</h2>
    <p><span class="pill ${state.running ? "up" : "muted"}">${state.running ? "On now" : "Coming up"}</span>
      <span class="muted">${state.running ? `Runs until ${riftDate(state.last)}`
        : `Starts ${riftDate(state.from)}`}, for levels ${about.levels[0]} to ${about.levels[1]}.</span></p>
    <p><strong>Where:</strong> ${about.where}.</p>
    <p><strong>Rewards:</strong> ${about.rewards}.</p>
    <div class="actions"><a class="button" href="/events">Your progress</a><a href="/guide/${key}">The guide</a></div>
  </div>`;
}

/** The server's totals. */
function glanceCard(counts: ServerCounts, boardItems: number) {
  const facts: [string, number][] = [["Accounts", counts.accounts], ["Characters", counts.characters],
    ["Board items", boardItems], ["Ventures cleared", counts.ventureClears]];
  return html`<div class="card">${homeTitle("At a glance")}<dl class="facts">${facts.map(([label, n]) =>
    html`<div><dt>${label}</dt><dd>${count(n)}</dd></div>`)}</dl></div>`;
}

/**
 * The Community page: the featured event, the newest releases, the board's latest activity and the top players, with
 * the server's totals, the calendar and links to the pages around them in a side column.
 */
export function communityPage(view: CommunityView, paragon: ParagonData) {
  const featured = view.events[0];
  const latest = view.issues.slice(0, COMMUNITY_ISSUES);
  return html`<div class="with-rail"><div>
    ${featured ? featuredEvent(featured) : ""}
    <div class="card"><h2>Recently released</h2>
      ${view.updates.released.length ? releaseList(view.updates.released.slice(0, COMMUNITY_RELEASES))
        : NOTHING_RECORDED}
      <p class="row" style="margin-bottom: 0;"><a href="/updates">All updates</a></p>
    </div>
    <div class="card"><h2>Board activity</h2>
      ${latest.length ? issueList(latest) : html`<p class="muted">Nothing on the board yet.</p>`}
      <p class="row" style="margin-bottom: 0;"><a href="/board">The whole board</a>
        <a href="/issues/new">Report a bug or ask for a change</a></p>
    </div>
    <div class="card"><h2>Top players</h2>
      <h3>Paragon</h3>${paragonLadderList(view.ladder, paragon)}
      <h3>Waystones</h3>${waystoneList(view.waystones)}
      <p class="row" style="margin-bottom: 0;"><a href="/records">The whole ranking</a></p>
    </div>
  </div>
  <aside class="rail">
    ${glanceCard(view.counts, view.issues.length)}
    ${eventsCard(view.events, view.now)}
    <div class="card">${homeTitle("Useful links")}<ul class="issues">${LINKS.map(({ href, label, about }) =>
      html`<li><a href="${href}">${label}</a><div class="muted">${about}</div></li>`)}</ul></div>
  </aside></div>`;
}
