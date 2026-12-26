import { html, raw } from "hono/html";
import { actName } from "./acts.ts";
import type { Database } from "./database.ts";
import { monsterLink } from "./databaseViews.ts";
import type { WikiPage } from "./wiki.ts";
import { WIKI_KINDS, type WikiKind } from "./wiki.ts";
import { type MapFacts, pickEntries, searchWiki, type WikiEntry, type WikiIndex, type WikiPick } from
  "./wikiIndex.ts";
import { JOURNAL_STYLE } from "./journalViews.ts";
import { waitText } from "./respawnViews.ts";

const WIKI_STYLE = `
  .wiki-list { list-style: none; margin: 0; padding: 0; }
  .wiki-list > li { padding: .45rem 0; border-bottom: 1px solid var(--line); }
  .wiki-list > li:last-child { border-bottom: 0; }
`;

const TELL_US = html`<a href="/issues/new">Tell us on the board</a>`;

const wikiHref = (pick: WikiPick, change: Partial<WikiPick>) => {
  const { act, kind, search } = { ...pick, ...change };
  const query = new URLSearchParams();
  if (act !== null) query.set("act", String(act));
  if (kind) query.set("kind", kind);
  if (search) query.set("q", search);
  return query.size ? `/wiki?${query}` : "/wiki";
};

const link = (href: string, here: boolean, label: unknown) =>
  html`<a href="${href}"${here ? raw(' class="here" aria-current="page"') : ""}>${label}</a>`;

const row = (entry: WikiEntry, more: unknown = "") => html`<li><a href="${entry.href}"><strong>${entry.title}</strong></a>${
  entry.written ? html` <span class="badge">Walkthrough</span>` : ""}
  <div class="muted">${entry.note}${more}</div></li>`;

const listCard = (title: string, entries: WikiEntry[]) => entries.length ? html`<section class="card"><h2>${title}</h2>
  <ul class="wiki-list">${entries.toSorted((a, b) => a.order - b.order).map((entry) => row(entry))}</ul></section>` : "";

/** What a pick without a search lists: an act by kind, or a kind by act. */
function listing(index: WikiIndex, pick: WikiPick, acts: number[]) {
  const entries = pickEntries(index.entries, pick);
  if (!entries.length) return html`<section class="card"><p class="muted">Nothing here yet.</p></section>`;
  if (pick.act === null) {
    return html`${acts.map((act) => listCard(actName(act), entries.filter((entry) => entry.act === act)))}${
      listCard(pick.kind ? WIKI_KINDS[pick.kind] : "", entries.filter((entry) => entry.act === null))}`;
  }
  const quests = entries.filter(({ kind }) => kind === "quest");
  return html`${listCard("Maps", entries.filter(({ kind }) => kind === "map"))}
    ${listCard("The story", quests.filter(({ main }) => main))}
    ${listCard("Side quests", quests.filter(({ main }) => !main))}
    ${listCard("Bosses", entries.filter(({ kind }) => kind === "boss"))}`;
}

/** The Wiki page: a search, and everything by act and by kind. */
export function wikiIndexPage(index: WikiIndex, database: Database, pick: WikiPick) {
  const acts = database.acts.map(({ act }) => act);
  const found = searchWiki(index, pick);
  const kinds = Object.entries(WIKI_KINDS) as [WikiKind, string][];
  return html`<style>${raw(JOURNAL_STYLE)}${raw(WIKI_STYLE)}</style>
    <section class="card">
      <form class="codex-search" method="get" action="/wiki">
        ${pick.act === null ? "" : html`<input type="hidden" name="act" value="${pick.act}">`}
        ${pick.kind ? html`<input type="hidden" name="kind" value="${pick.kind}">` : ""}
        <input type="search" name="q" value="${pick.search}" placeholder="Search by quest, map, boss, person or item"
          aria-label="Search the Wiki">
        <button type="submit">Search</button>
      </form>
      <nav class="journal-filters" aria-label="Act">${link(wikiHref(pick, { act: null }), pick.act === null, "Every act")}${
        acts.map((act) => link(wikiHref(pick, { act }), act === pick.act, actName(act)))}</nav>
      <nav class="journal-filters" aria-label="Kind">${link(wikiHref(pick, { kind: null }), pick.kind === null, "Everything")}${
        kinds.map(([kind, label]) => link(wikiHref(pick, { kind }), kind === pick.kind, label))}</nav>
    </section>
    ${pick.search ? html`<section class="card">${found.length ? html`<ul class="wiki-list">${found.map(({ entry, spoiler }) =>
      row(entry, spoiler ? ". The match is in a spoiler there." : ""))}</ul>` : html`<p class="muted">Nothing here
        matches “${pick.search}”.</p>`}
      <p><a href="/database?${new URLSearchParams({ q: pick.search })}">Search the Database for “${pick.search}”</a></p>
    </section>`
    : pick.act === null && pick.kind === null ? html`${database.acts.map(({ act, areas }) => {
      const listed = index.entries.filter((entry) => entry.act === act);
      const count = (kind: WikiKind) => listed.filter((entry) => entry.kind === kind).length;
      return html`<a class="card character" href="/wiki?act=${act}"><h2>${actName(act)}: ${areas[0][1]}</h2>
        <p class="muted">${count("map")} maps, ${count("quest")} quests and ${count("boss")} bosses</p></a>`;
    })}${index.pages.filter(({ kind }) => kind !== "map").map((page) => html`<a class="card character"
      href="/wiki/${page.slug}"><h2>${page.title}</h2><p class="muted">${raw(page.summary)}</p></a>`)}`
    : listing(index, pick, acts)}
    <p class="muted">Something missing or wrong? ${TELL_US}.</p>`;
}

/** What the game's data says about a page's maps. */
function mapFacts(index: WikiIndex, { places, levels: [from, to], bosses, quests, act }: MapFacts, database: Database) {
  const isBoss = new Set(bosses.map(({ monster }) => monster.id));
  return html`<h2 id="facts">Monsters, bosses and quests</h2>
    <p>Apart from bosses, the monsters here are level ${from === to ? from : `${from} to ${to}`}.</p>
    ${places.map((place) => html`<h3>${place.name}</h3>
      <p class="muted">${place.power === null ? "" : `Recommended power ${place.power}. `}<a
        href="/database/maps/${place.map}">See the map in the Database</a>.</p>
      <ul>${place.monsters.map(([id, amount]) => ({ amount, monster: database.monster.get(id)! }))
        .filter(({ monster }) => !isBoss.has(monster.id)).map(({ amount, monster }) => html`<li>${amount} ×
          ${monsterLink(monster)}, level ${monster.level}</li>`)}</ul>`)}
    ${bosses.length ? html`<h3>Bosses</h3><ul>${bosses.map(({ monster, amount, place, respawn }) => html`<li>${
      amount > 1 ? `${amount} × ` : ""}${monsterLink(monster)},
      level ${monster.level}${places.length > 1 ? `, in ${place.name}` : ""}${respawn
        ? `. Comes back ${waitText(respawn)} after it dies.` : ""}
      </li>`)}</ul>` : ""}
    ${quests.length ? html`<h3>Quests</h3><ul>${quests.map((quest) => html`<li><a href="${index.quests.get(quest.id)
      ?? `/quests?${new URLSearchParams({ act: String(act), q: quest.title })}`}">${quest.title}</a>, from ${quest.giver} in ${
      quest.place}</li>`)}</ul>` : ""}`;
}

/** One page of the Wiki. The switch at the top shows all its spoilers. */
export function wikiPage(entry: WikiPage, index: WikiIndex, database: Database) {
  const about = index.facts.get(entry);
  const place = about ? { href: `/wiki?act=${about.act}`, label: actName(about.act) }
    : { href: `/wiki?kind=${entry.kind}`, label: WIKI_KINDS[entry.kind] };
  return html`<div class="card guide wiki">
    <p class="muted"><a href="/wiki">Wiki</a> › <a href="${place.href}">${place.label}</a></p>
    <h1>${entry.title}</h1>
    ${entry.updated ? html`<p class="muted">Last updated ${entry.updated}. Something missing or wrong? ${TELL_US}.</p>
      <nav class="contents" aria-label="Contents"><strong>Contents</strong>
        <ol>${entry.sections.filter(({ level }) => level === 2).map(({ id, title }) => html`<li><a href="#${id}">${
          raw(title)}</a></li>`)}${about ? html`<li><a href="#facts">Monsters, bosses and quests</a></li>` : ""}</ol></nav>
      ${/class="spoiler/.test(entry.html) ? html`<p class="muted">Answers stay hidden until you click them. They're in
        boxes marked “Spoiler” or under gray bars.</p>
        <label class="all-spoilers"><input type="checkbox"> Show every spoiler on this page</label>` : ""}
      ${raw(entry.html)}`
    : html`<p>There's no walkthrough for this place yet. Everything below comes straight from the game's data.</p>`}
    ${about ? mapFacts(index, about, database) : ""}
  </div>`;
}

/** A page of the Database, with where the Wiki links to it. */
export function withMentions(view: unknown, index: WikiIndex, href: string) {
  const found = index.mentions.get(href);
  return html`${view}${found ? html`<div class="card"><h2>In the Wiki</h2><ul class="files">${found.map((place) =>
    html`<li><a href="${place.href}">${place.title}</a></li>`)}</ul></div>` : ""}`;
}
