import { html, raw } from "hono/html";
import { christmasBonuses, rankFrom, setCards, setStage, tradeCards, tradeOffer, type AlbumData } from "./album.ts";
import type { Database, DbMonster } from "./database.ts";
import { itemLink } from "./databaseViews.ts";
import {
  bestiaryTier, MASTERED_STEP, MASTERED_TIER, mapStars, streakBonus, streakLeft, type Bestiary, type BestiaryMonster,
  type JournalData, type JournalRecord, type StarMap, type Stars,
} from "./journal.ts";
import type { Streak, WebRequest } from "./store.ts";
import { CALENDAR } from "./events.ts";
import { count, requestLog } from "./views.ts";

/** The Journal's styles, which the Guild Hall page shares. */
export const JOURNAL_STYLE = `
  .journal-filters { display: flex; flex-wrap: wrap; gap: .25rem; margin: 0 0 1rem; }
  .journal-filters a { padding: .15rem .65rem; border: 1px solid var(--line); border-radius: 999px; font-size: .85rem;
    color: var(--muted); text-decoration: none; }
  .journal-filters a.here { color: var(--accent); border-color: var(--accent); background: var(--soft); }
  .summary { display: grid; gap: .5rem 1.5rem; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); }
  .summary strong { display: block; font: 1.5rem/1.2 var(--serif); color: var(--heading); }
  .badge { font-size: .75rem; font-weight: 600; padding: .05rem .5rem; border-radius: 999px; color: #1d2433;
    background: linear-gradient(180deg, #fff3c4, #f0c060); border: 1px solid #c99a3c; white-space: nowrap; }
  .badge.exalted { color: #fff; background: linear-gradient(180deg, #8d6be0, #5a37b0); border-color: #4a2a98; }
  .areas { display: grid; gap: .25rem 1.5rem; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    list-style: none; margin: 0; padding: 0; }
  .areas li { min-width: 0; }
  .areas .row { justify-content: space-between; }
  .bestiary { display: grid; gap: .6rem; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); list-style: none;
    margin: 0; padding: 0; }
  .bestiary a { display: flex; flex-direction: column; align-items: center; gap: .2rem; height: 100%;
    padding: .6rem .4rem; border: 1px solid var(--line); border-radius: 10px; background: var(--card);
    color: inherit; text-decoration: none; text-align: center; font-size: .85rem; }
  .bestiary a:hover { border-color: var(--gold); }
  .ring { display: grid; place-items: center; width: 76px; height: 76px; border-radius: 50%;
    background: conic-gradient(var(--ring) calc(var(--p) * 1%), var(--raised) 0); }
  .ring > span { display: grid; place-items: center; width: 64px; height: 64px; border-radius: 50%;
    background: var(--card); overflow: hidden; }
  .ring img { max-width: 56px; max-height: 56px; image-rendering: pixelated; }
  .bestiary .unseen img { filter: brightness(0); opacity: .35; }
  @media (prefers-color-scheme: dark) { .bestiary .unseen img { filter: brightness(0) invert(1); opacity: .25; } }
  .bestiary .name { font-weight: 600; line-height: 1.25; }
  .bestiary .unseen .name { color: var(--muted); }
  .tier { color: var(--gold); font-weight: 600; font-size: .78rem; }
  .stars-grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); }
  .stars-grid .card { margin: 0; }
  .lit { font-size: 1.3rem; letter-spacing: .1rem; color: var(--line); }
  .lit .on { color: var(--gold); }
  .star-goals { list-style: none; margin: .5rem 0 0; padding: 0; font-size: .85rem; }
  .star-goals li { margin-bottom: .35rem; }
  .star-goals .row { justify-content: space-between; }
  ul.streaks { list-style: none; margin: 0; padding: 0; }
  ul.streaks li { display: flex; flex-wrap: wrap; gap: .25rem 1rem; align-items: baseline; padding: .4rem 0;
    border-top: 1px solid var(--line); }
  ul.streaks li:first-child { border-top: 0; }
  .album-cards { list-style: none; margin: .5rem 0 0; padding: 0; font-size: .85rem; }
  .album-cards li { display: flex; justify-content: space-between; gap: .5rem; padding: .15rem 0; }
  .album-cards li.missing a { color: var(--muted); }
  .album-cards form, .album-steps form { display: inline; margin: 0; }
  .album-cards input[type=number] { width: 4.5rem; }
  .album-trade { display: flex; flex-wrap: wrap; gap: .35rem; align-items: center; margin: .6rem 0 0;
    font-size: .85rem; }
  .album-steps li { margin-bottom: .35rem; }
`;

// Each countdown shows the time left until its streak lapses, and says so once it has.
const COUNTDOWN_SCRIPT = `const countdowns = document.querySelectorAll("[data-expires]");
const tick = () => countdowns.forEach(el => {
  const left = Math.max(0, Math.floor((Number(el.dataset.expires) - Date.now()) / 1000));
  el.textContent = left ? "lapses in " + Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0") : "lapsed";
});
tick();
setInterval(tick, 1000);`;

export const REGION_NAMES = ["", "Act 1", "Act 2", "Act 3", "Act 4", "Act 5", "Lutie"];

export const JOURNAL_TABS = ["bestiary", "stars", "album"] as const;
export type JournalTab = (typeof JOURNAL_TABS)[number];

/** What the Journal page shows: its tab, and the act it's narrowed to (0 for monsters outside the acts, or the
 * Christmas set), if any. */
export interface JournalView {
  tab: JournalTab;
  act: number | null;
  /** On the Bestiary tab: the act area (its map) the monsters are narrowed to, or for act 0 the elsewhereGroups
   * group (its key), if any. */
  area: string | null;
  /** On the Map Stars tab: every map, the maps not mastered yet, or those in one list across the acts, ordered by the
   * star closest to earned. */
  show: JournalShow;
}

export type JournalShow = "all" | "open" | "closest";
export const JOURNAL_SHOWS: { show: JournalShow; label: string }[] = [{ show: "all", label: "Every map" },
  { show: "open", label: "Not mastered" }, { show: "closest", label: "Closest to a star" }];

const journalHref = (view: JournalView) => `/journal?tab=${view.tab}${view.act === null ? "" : `&act=${view.act}`}${
  view.tab === "stars" && view.show !== "all" ? `&show=${view.show}` : ""}${
  view.tab === "bestiary" && view.area ? `&area=${view.area}` : ""}`;

/** The act areas that have monsters in the bestiary, with their act, map and name. */
export function bestiaryAreas(bestiary: Bestiary, database: Database, act: number | null) {
  return database.acts.filter((a) => act === null || a.act === act).flatMap((a) => a.areas
    .filter(([map]) => bestiary.monsters.some((monster) => monster.maps.includes(map)))
    .map(([map, name]) => ({ act: a.act, map, name })));
}

/** The groups of the monsters outside the acts that have monsters, each with its key and name: each calendar event's,
 * the Memory Rifts' (whose monsters are also in their acts), then the groups deploy/bestiary/build.py tags, then the
 * rest. */
export function elsewhereGroups(bestiary: Bestiary, database: Database) {
  const groups = [...Object.entries(CALENDAR).map(([key, event]) => ({ key, name: event.name })),
    { key: "rifts", name: "Memory Rifts" }, { key: "ventures", name: "Ventures" },
    { key: "instances", name: "Instances" }, { key: "labyrinth", name: "Labyrinth" },
    { key: "side", name: "Side quests" }, { key: "other", name: "Other" }];
  return groups.filter(({ key }) => bestiary.monsters.some((monster) => inGroup(monster, database, key)));
}

/** Whether a monster is in an elsewhereGroups group. */
function inGroup(monster: BestiaryMonster, database: Database, key: string) {
  return key === "rifts" ? database.acts.some((act) => act.rifts.some((map) => monster.maps.includes(map)))
    : inAct(monster, database, 0) && (monster.group ?? "other") === key;
}

/** Whether a monster spawns in the act, or for act 0, in none of the acts. */
function inAct(monster: BestiaryMonster, database: Database, act: number) {
  const acts = monster.maps.map((map) => database.place.get(map)?.act).filter((a) => a);
  return act ? acts.includes(act) : !acts.length;
}

export const percent = (done: number, needed: number) =>
  (needed ? Math.min(100, Math.floor(done * 100 / needed)) : 100);

/** A progress bar, gold once `full`: by default, once `done` reaches `needed`. */
export function meter(done: number, needed: number, label: string, full = done >= needed) {
  const p = percent(done, needed);
  return html`<div class="meter${full ? " full" : ""}" role="img" aria-label="${label}"><span
    style="width: ${p}%"></span></div>`;
}

function devotedBadge(level: number | undefined) {
  return level === 2 ? html`<span class="badge exalted">Exalted</span>`
    : level === 1 ? html`<span class="badge">Devoted</span>` : "";
}

/** The filter links: every act, then the extra choice the tab has. */
function filters(view: JournalView, extra: [number, string]) {
  const choices: [number | null, string][] = [[null, "All"], [1, "Act 1"], [2, "Act 2"], [3, "Act 3"], [4, "Act 4"],
    [5, "Act 5"], extra];
  return html`<nav class="journal-filters" aria-label="Act">${choices.map(([act, label]) => html`<a
    href="${journalHref({ ...view, act, area: null })}"${act === view.act
      ? raw(' class="here" aria-current="page"') : ""}>${label
    }</a>`)}</nav>`;
}

/**
 * The hunting streaks still running, each with its bonus and the time it has left: a countdown, or a fixed time while
 * its character is logged out. A character that logged in since its last save counts down from what it had left.
 */
function streaksCard(stars: Stars, streaks: Streak[], record: JournalRecord, database: Database, nowSeconds: number) {
  const running = streaks.map((streak) => ({ ...streak, left: streakLeft(stars, streak, nowSeconds),
    paused: streak.loggedOut !== null && !streak.online }))
    .filter((streak) => streak.left > 0).sort((a, b) => a.left - b.left);
  return html`<section class="card">
    <h2>Hunting streaks</h2>
    ${running.length ? html`<ul class="streaks">${running.map((streak) => {
      const bonus = streakBonus(stars, streak.kills, (record.devoted.get(streak.map) ?? 0) > 0);
      const left = `${Math.floor(streak.left / 60)}:${String(streak.left % 60).padStart(2, "0")}`;
      return html`<li><strong>${streak.name}</strong>
        <span>${database.mapNames[streak.map] ?? streak.map}</span>
        <span>${count(streak.kills)} kills, +${bonus}% drops</span>
        ${streak.paused ? html`<span class="muted">${left} left, paused while logged out</span>`
          : html`<span class="countdown muted" data-expires="${(nowSeconds + streak.left) * 1000}">lapses in ${
            left}</span>`}</li>`;
    })}</ul>
    <p class="muted">Times count from each character's last save, so a character hunting now may have more time
      left.</p>`
      : html`<p class="muted">No streaks running. Hunt on a map with stars to start one: it lasts an hour after your
        last kill there, not counting time logged out.</p>`}
  </section>`;
}

/**
 * The bestiary's totals, as the game counts them: monsters discovered and mastered, the next milestone and the damage
 * bonus.
 */
function bestiarySummary(bestiary: Bestiary, record: JournalRecord) {
  const { found: discovered, mastered } = record;
  const total = bestiary.monsters.length;
  const milestone = bestiary.foundAt.findIndex((needed) => discovered < needed);
  const damage = Math.floor(mastered / MASTERED_STEP);
  return html`<section class="card">
    <h2>Bestiary</h2>
    <div class="summary">
      <div><strong>${discovered} of ${total}</strong> discovered
        ${meter(discovered, total, `${discovered} of ${total} discovered`)}</div>
      <div><strong>${mastered}</strong> mastered (Mastery I or better)</div>
      <div><strong>+${damage}%</strong> damage against all monsters
        <div class="muted">${MASTERED_STEP - mastered % MASTERED_STEP} more mastered for +${damage + 1}%</div></div>
      <div>${milestone < 0
        ? html`<strong>All milestones</strong> reached`
        : html`<strong>${bestiary.foundAt[milestone] - discovered} more</strong> to discover:
          ${bestiary.foundAt[milestone]} discovered pays ${bestiary.foundMarks[milestone]} Marks`}</div>
    </div>
  </section>`;
}

/** Each act area's regular monsters at Mastery IV, toward Devoted, with its badge once earned. */
function areasCard(bestiary: Bestiary, database: Database, record: JournalRecord, view: JournalView) {
  const { act } = view;
  const top = bestiary.tierNames.length - 1;
  const areas = bestiaryAreas(bestiary, database, act).filter((area) => !view.area || area.map === view.area)
    .map((area) => {
      const regular = bestiary.monsters.filter((monster) => monster.kind === "normal"
        && monster.maps.includes(area.map));
      const done = regular.filter((monster) =>
        bestiaryTier(bestiary, monster, record.kills.get(monster.id) ?? 0).tier === top);
      return { ...area, done: done.length, needed: regular.length };
    }).filter((area) => area.needed);
  if (!areas.length) return "";
  return html`<section class="card">
    <h2>Areas</h2>
    <p class="muted">An area turns Devoted once every regular monster there reaches Mastery IV, which raises the cap on
      your hunting streaks there. Get its bosses and rare spawns to Mastery IV too and it turns Exalted.</p>
    <ul class="areas">${areas.map((area) => html`<li>
      <div class="row"><a href="${journalHref({ ...view, act: area.act, area: area.map })}">${act === null
        ? `Act ${area.act}: ` : ""}${area.name}</a>
        ${devotedBadge(record.devoted.get(area.map))}</div>
      ${meter(area.done, area.needed, `${area.done} of ${area.needed} at Mastery IV`)}
      <div class="muted">${area.done} of ${area.needed} at Mastery IV</div>
    </li>`)}</ul>
  </section>`;
}

/** A monster's tile: its picture in a ring that fills toward the next tier, darkened until it's discovered. */
function monsterTile(bestiary: Bestiary, monster: BestiaryMonster, info: DbMonster | undefined, kills: number) {
  const { tier, next } = bestiaryTier(bestiary, monster, kills);
  const name = info?.name ?? `Monster ${monster.id}`;
  const p = next === null ? 100 : percent(kills, next);
  const { drop, damage, defense, exp } = bestiary.bonuses;
  const bonuses = drop[tier] ? `+${drop[tier]}% drops` + (tier >= MASTERED_TIER
    ? `, +${damage[tier]}% damage, -${defense[tier]}% damage taken, +${exp[tier]}% EXP` : "") : "";
  return html`<li><a href="/database/monsters/${monster.id}"${tier ? "" : raw(' class="unseen"')}>
    <span class="ring" style="--p: ${p}; --ring: ${next === null ? "var(--gold)" : "var(--accent)"}"><span>${
      info?.picture ? html`<img src="/img/monster/${info.picture}.png" alt="" loading="lazy">` : ""}</span></span>
    <span class="name">${name}</span>
    <span class="tier">${bestiary.tierNames[tier]}${monster.kind === "normal" ? ""
      : monster.kind === "boss" ? " · Boss" : " · Rare"}</span>
    <span class="muted">${next === null ? `${count(kills)} kills` : `${kills} / ${next} kills`}</span>
    ${bonuses ? html`<span class="muted">${bonuses}</span>` : ""}
  </a></li>`;
}

function bestiaryTab(bestiary: Bestiary, database: Database, record: JournalRecord, view: JournalView) {
  const shown = bestiary.monsters.filter((monster) => view.area
    ? view.act === 0 ? inGroup(monster, database, view.area) : monster.maps.includes(view.area)
    : view.act === null || inAct(monster, database, view.act))
    .map((monster) => ({ monster, info: database.monster.get(monster.id) }))
    .sort((a, b) => (a.info?.level ?? 0) - (b.info?.level ?? 0)
      || (a.info?.name ?? "").localeCompare(b.info?.name ?? ""));
  // An act narrows to one of its areas, and the monsters outside the acts to one of their groups.
  const narrow = view.act === 0 ? [{ key: null, name: "Everything" }, ...elsewhereGroups(bestiary, database)]
    : view.act ? [{ key: null, name: "Whole act" }, ...bestiaryAreas(bestiary, database, view.act)
      .map(({ map, name }) => ({ key: map, name }))] : [];
  return html`${bestiarySummary(bestiary, record)}
    ${filters(view, [0, "Elsewhere"])}
    ${narrow.length ? html`<nav class="journal-filters" aria-label="${view.act ? "Area" : "Group"}">${narrow.map(({ key,
      name }) => html`<a href="${journalHref({ ...view, area: key })}"${key === view.area
        ? raw(' class="here" aria-current="page"') : ""}>${name}</a>`)}</nav>` : ""}
    ${view.act === 0 ? "" : areasCard(bestiary, database, record, view)}
    <section class="card">
      <h2>Monsters</h2>
      <p class="muted">Kills by any character on your account count here. From Studied on, each tier gives more of the
        monster's drops, and from Mastery I on, more damage to it, less damage from it and more EXP.</p>
      ${shown.length ? html`<ul class="bestiary">${shown.map(({ monster, info }) =>
        monsterTile(bestiary, monster, info, record.kills.get(monster.id) ?? 0))}</ul>`
        : html`<p>No monsters here.</p>`}
    </section>`;
}

/** A map's card: its stars lit or dark, the progress toward each, and the drops they add there; `region` labels it
 * outside its region's section. */
function mapCard(data: Stars, map: StarMap, record: JournalRecord, region = "") {
  const { stars, mastered, drops } = mapStars(data, map, record.stars.get(map.map), record.kills,
    (record.regions >> map.region & 1) === 1);
  const earned = stars.filter((star) => star.earned).length;
  return html`<section class="card">
    <div class="row" style="justify-content: space-between"><h3 style="margin: 0">${map.name}</h3>
      ${mastered ? html`<span class="badge">Mastered</span>` : ""}</div>
    ${region ? html`<div class="muted">${region}</div>` : ""}
    <div class="lit" role="img" aria-label="${earned} of ${stars.length} stars">${stars.map((star) =>
      html`<span${star.earned ? raw(' class="on"') : ""} aria-hidden="true">★</span>`)}</div>
    <ul class="star-goals">${stars.map((star) => html`<li>
      <div class="row"><span>${star.name}</span>
        <span class="muted">${star.earned ? "Earned" : `${star.done} / ${star.needed}`}</span></div>
      ${meter(star.earned ? star.needed : star.done, star.needed,
        star.earned ? `${star.name}: earned` : `${star.name}: ${star.done} of ${star.needed}`, star.earned)}
    </li>`)}</ul>
    <p class="muted" style="margin: .25rem 0 0">${drops ? `+${drops}% drops on this map` : "No drop bonus yet"}</p>
  </section>`;
}

/** How close a map is to its next star: the best share done of a star not earned yet, 0 to 1. */
function closeness(stars: ReturnType<typeof mapStars>["stars"]) {
  return Math.max(0, ...stars.filter((star) => !star.earned).map((star) => star.done / star.needed));
}

function starsTab(data: Stars, record: JournalRecord, view: JournalView) {
  const regions = [1, 2, 3, 4, 5, 6].filter((region) => view.act === null || region === view.act);
  const entries = data.maps.filter((map) => regions.includes(map.region))
    .map((map) => ({ map, ...mapStars(data, map, record.stars.get(map.map), record.kills, false) }));
  const nav = html`${filters(view, [6, "Lutie"])}
    <nav class="journal-filters" aria-label="Show">${JOURNAL_SHOWS.map(({ show, label }) => html`<a
      href="${journalHref({ ...view, show })}"${show === view.show ? raw(' class="here" aria-current="page"') : ""}>${
      label}</a>`)}</nav>`;
  if (view.show === "closest") {
    // One list across the acts, so the map nearest a star comes first wherever it is.
    const open = entries.filter((entry) => !entry.mastered)
      .sort((a, b) => closeness(b.stars) - closeness(a.stars));
    return html`${nav}
      ${open.length ? html`<div class="stars-grid">${open.map(({ map }) =>
        mapCard(data, map, record, view.act === null ? REGION_NAMES[map.region] : ""))}</div>`
        : html`<p class="muted">Every map here is mastered.</p>`}`;
  }
  return html`${nav}
    ${regions.map((region) => {
      const all = entries.filter((entry) => entry.map.region === region);
      if (!all.length) return "";
      const mastered = all.filter((entry) => entry.mastered);
      const maps = (view.show === "all" ? all : all.filter((entry) => !entry.mastered)).map((entry) => entry.map);
      return html`<section>
        <div class="row"><h2>${REGION_NAMES[region]}</h2>
          <span class="muted">${mastered.length} of ${all.length} maps mastered</span>
          ${(record.regions >> region & 1) === 1
            ? html`<span class="badge">Region mastered: +${data.regionDrop}% drops</span>` : ""}
        </div>
        ${maps.length ? html`<div class="stars-grid">${maps.map((map) => mapCard(data, map, record))}</div>`
          : html`<p class="muted">Every map here is mastered.</p>`}
      </section>`;
    })}`;
}

/** The account's card album for the Album tab. */
export interface AlbumView {
  data: AlbumData;
  /** The cards the album holds. */
  held: Set<number>;
  /** The spares a card has taken. */
  taken: (card: number) => number;
  /** The album's cards in the account's Kafra storage, by ID, with how many of each. */
  stored: Map<number, number>;
  /** The foils of the album's cards in the account's Kafra storage, each with its card (#158). */
  foils: Map<number, number>;
  december: boolean;
  /** The account's latest album requests from this tab. */
  requests: WebRequest[];
  /** Whether one of the account's characters is online, so the game applies requests within seconds. */
  online: boolean;
  /** Why the last request was refused, if it was. */
  error: string | null;
  /** How soon the tab reloads to show a request once the game has saved it, or 0. */
  reloadSeconds: number;
}

/** A button that sends an album request with `fields`: link-styled unless `big`. */
function albumButton(fields: Record<string, string | number>, label: string, about = "", big = false) {
  return html`<form method="post" action="/journal/album">${Object.entries(fields).map(([name, value]) =>
    html`<input type="hidden" name="${name}" value="${value}">`)}<button type="submit"${
    big ? "" : raw(' class="link"')}${about ? html` aria-label="${about}"` : ""}>${label}</button></form>`;
}

/** An album request, as text. */
function albumRequestText(database: Database, request: WebRequest) {
  const name = (card: string) => database.item.get(Number(card))?.name ?? `Card ${card}`;
  const [first, second] = request.arg.split(",");
  if (request.kind === "AlbumRegister") return first ? `Register ${name(first)}` : "Register every new card";
  if (request.kind === "AlbumRank") return first ? `Rank up ${name(first)}` : "Rank up with every spare";
  if (request.kind === "AlbumTrade") return `Trade spares for ${name(first)}`;
  return first === "rank3" ? "Salvage all spares of cards at rank 3 or 4" : `Salvage ${second} × ${name(first)}`;
}

/** What `count` spares would do for a card in the album: its rank now, and its rank after taking as many as it still
 * can before rank 3 (F_AlbRankAfter). */
function rankUp(album: AlbumView, card: number, count: number) {
  const taken = album.taken(card);
  const uses = Math.max(0, Math.min(count, album.data.rankSpares[2] - taken));
  return { uses, rank: rankFrom(album.data, taken), after: rankFrom(album.data, taken + uses) };
}

/** The album's totals, then what the cards in Kafra storage could do there and the sets closest to full. */
function albumSummary(album: AlbumView, database: Database) {
  const { data, held, stored } = album;
  const stages = data.sets.map((set) => setStage(set, held));
  const actSets = data.sets.map((set, s) => ({ set, s })).filter(({ set }) => set.act > 0);
  const acts = data.acts.filter((_, a) => actSets.every(({ set, s }) => set.act !== a + 1 || stages[s] >= 4));
  const atRank = (rank: number) => [...held].filter((card) => rankFrom(data, album.taken(card)) === rank).length;
  const [rank3, rank4] = [atRank(3), atRank(4)];
  const foilsReady = [...album.foils].filter(([, card]) => held.has(card) && rankFrom(data, album.taken(card)) === 3);
  const name = (card: number) => database.item.get(card)?.name ?? `Card ${card}`;
  const fresh = [...stored.keys()].filter((card) => !held.has(card));
  const ranking = [...stored].filter(([card]) => held.has(card)).map(([card, n]) => rankUp(album, card, n))
    .filter(({ uses }) => uses > 0);
  const up = ranking.filter(({ rank, after }) => after > rank).length;
  const partway = ranking.length - up;
  const cards = (n: number) => `${n} card${n === 1 ? "" : "s"}`;
  // Only the act sets trade: the Christmas set's cards come only from the event.
  const trades = actSets.flatMap(({ set }) => {
    const offer = tradeOffer(data, set, held, stored);
    return offer ? [{ set, spares: offer.spares }] : [];
  });
  const closest = actSets.filter(({ s }) => stages[s] < 4)
    .map(({ set }) => ({ set, missing: set.regular.filter((card) => !held.has(card)) }))
    .sort((a, b) => a.missing.length - b.missing.length).slice(0, 3);
  const steps = [
    fresh.length ? html`<li><strong>Register:</strong> ${cards(fresh.length)} in your
      Kafra storage ${fresh.length === 1 ? "is" : "are"} new to your album: ${fresh.map(name).sort().join(", ")}.
      ${albumButton({ action: "register" }, fresh.length === 1 ? "Register it" : "Register them all", "", true)}</li>`
      : "",
    ranking.length ? html`<li><strong>Rank up:</strong> spares in your Kafra storage can ${up
      ? `rank up ${cards(up)}${partway ? `, and bring ${partway} more partway to the next rank` : ""}`
      : `bring ${cards(partway)} partway to the next rank`}.
      ${albumButton({ action: "rank" }, "Use them", "Rank up with every spare", true)}</li>` : "",
    foilsReady.length ? html`<li><strong>Rank 4:</strong> foils in your Kafra storage can take
      ${cards(foilsReady.length)} from rank 3 to rank 4: ${foilsReady.map(([foil]) => name(foil)).sort().join(", ")}.
      Each has its button under Foils below.</li>` : "",
    trades.length ? html`<li><strong>Trade:</strong> ${data.trade} spares from one set trade for any regular card of
      that set, and your Kafra storage has enough for ${trades.map(({ set, spares }) => `${set.name} (${spares})`)
        .join(", ")}: pick the card you want in that set's section below.</li>` : "",
    ...closest.map(({ set, missing }) => html`<li><strong>${set.name}</strong> is ${cards(missing.length)} from full:
      ${missing.map(name).join(", ")}.</li>`),
  ].filter((step) => step);
  const total = Object.keys(data.cards).length;
  const full = actSets.filter(({ s }) => stages[s] >= 4).length;
  return html`<section class="card" id="album">
    <h2>Card album</h2>
    ${album.error ? html`<p class="error">${album.error}</p>` : ""}
    <div class="summary">
      <div><strong>${count(held.size)} of ${count(total)}</strong> cards in your album
        ${meter(held.size, total, `${held.size} of ${total} cards`)}</div>
      <div><strong>${full} of ${actSets.length}</strong> act sets full</div>
      <div><strong>${acts.length} of ${data.acts.length}</strong> acts with every set full</div>
      <div><strong>${count(rank3)}</strong> card${rank3 === 1 ? "" : "s"} at rank 3</div>
      <div><strong>${count(rank4)}</strong> card${rank4 === 1 ? "" : "s"} at rank 4</div>
    </div>
    ${steps.length ? html`<h3>Next steps</h3><ul class="album-steps">${steps}</ul>` : ""}
    ${requestLog("Your album requests", album.requests, (request) => albumRequestText(database, request), album.online,
      "Waiting for one of your characters to log in.", "/journal/album/cancel")}
    <p class="muted">The buttons here use the cards in your Kafra storage; the Album Keeper in each camp uses the ones
      you carry. A traded card or Shard Dust goes to the bag of whichever character is online, or the next one to log
      in.</p>
  </section>`;
}

/** The album's cards in Kafra storage: those new to it, and spares of those it holds with what each can still do. */
function albumStorage(album: AlbumView, database: Database) {
  const { data, held, stored } = album;
  const setName = new Map(data.sets.flatMap((set) => setCards(set).map((card) => [card, set.name])));
  const entries = [...stored].map(([card, n]) => ({ card, n, item: database.item.get(card) }))
    .sort((a, b) => (a.item?.name ?? "").localeCompare(b.item?.name ?? ""));
  const line = ({ card, n, item }: (typeof entries)[number], note: string, actions: unknown) => html`<li>
    <span>${item ? itemLink(item) : `Card ${card}`} × ${n}</span><span><span class="muted">${note}</span>
      ${actions}</span></li>`;
  const name = (entry: (typeof entries)[number]) => entry.item?.name ?? `Card ${entry.card}`;
  const salvage = (entry: (typeof entries)[number]) => html`<form method="post" action="/journal/album">
    <input type="hidden" name="action" value="salvage"><input type="hidden" name="card" value="${entry.card}">
    <input type="number" name="count" min="1" max="${entry.n}" value="${entry.n}"
      aria-label="Copies of ${name(entry)} to salvage"><button type="submit" class="link">Salvage</button></form>`;
  const fresh = entries.filter(({ card }) => !held.has(card));
  const spares = entries.filter(({ card }) => held.has(card));
  const spareNote = (card: number, n: number) => {
    const { uses, rank, after } = rankUp(album, card, n);
    return after > rank ? `rank ${rank} to ${after} with ${uses} of them`
      : uses ? `rank ${rank}, partway to ${rank + 1}` : `rank ${rank}`;
  };
  const topSpares = spares.filter(({ card }) => rankFrom(data, album.taken(card)) >= 3)
    .reduce((sum, { n }) => sum + n, 0);
  // A foil works only on a card at rank 3 (0 when it isn't in the album); the rest say why not.
  const foils = [...album.foils].map(([foil, card]) => ({ foil, card, item: database.item.get(foil),
    rank: held.has(card) ? rankFrom(data, album.taken(card)) : 0 }))
    .sort((a, b) => (a.item?.name ?? "").localeCompare(b.item?.name ?? ""));
  const foilNote = (rank: number) => (!rank ? "its card isn't in your album" : rank === 3 ? "rank 3 to 4"
    : rank === 4 ? "its card is already at rank 4" : `its card is at rank ${rank}; rank 3 first`);
  const newNote = (card: number, n: number) =>
    `${setName.get(card) ?? "no set"}${n > 1 ? `, ${n - 1} spare${n === 2 ? "" : "s"} once it's in` : ""}`;
  return html`<section class="card">
    <h2>Cards in Kafra storage</h2>
    <p class="muted">Only cards the album takes. A spare is a copy of a card your album already holds. Spares rank
      their card up to rank 3, trade ${data.trade} at a time for any regular card of their set, or break down into
      Shard Dust. A foil copy then takes a rank 3 card to rank 4.</p>
    <div class="stars-grid">
      <div><h3>New to your album (${fresh.length})</h3>${fresh.length ? html`<ul class="album-cards">${fresh.map(
        (entry) => line(entry, newNote(entry.card, entry.n), albumButton({ action: "register", card: entry.card },
          "Register", `Register ${name(entry)}`)))}</ul>` : html`<p class="muted">None.</p>`}</div>
      <div><h3>Spares (${spares.length})</h3>${spares.length ? html`<ul class="album-cards">${spares.map(
        (entry) => line(entry, spareNote(entry.card, entry.n), html`${rankUp(album, entry.card, entry.n).uses
          ? albumButton({ action: "rank", card: entry.card }, "Rank up", `Rank up ${name(entry)}`) : ""}
          ${salvage(entry)}`))}</ul>` : html`<p class="muted">None.</p>`}</div>
    </div>
    ${foils.length ? html`<h3>Foils (${foils.length})</h3><ul class="album-cards">${foils.map(
      ({ foil, card, item, rank }) => html`<li><span>${item ? itemLink(item) : `Card ${foil}`}</span><span>
        <span class="muted">${foilNote(rank)}</span> ${rank === 3 ? albumButton({ action: "rank", card: foil },
          "Rank up", `Rank up ${database.item.get(card)?.name ?? `Card ${card}`} with its foil`) : ""}</span></li>`)}
      </ul>` : ""}
    ${topSpares ? html`<p>${albumButton({ action: "salvage", card: "rank3" },
      `Salvage all spares of cards at rank 3 or 4 (${topSpares})`, "", true)}</p>` : ""}
  </section>`;
}

/** A set's card: its stage, its bonuses, and each of its cards, held at a rank or missing, with any in storage. */
function albumSetCard(album: AlbumView, set: AlbumData["sets"][number], database: Database) {
  const { data, held, stored } = album;
  const stage = setStage(set, held);
  const have = set.regular.filter((card) => held.has(card)).length;
  const bosses = set.bosses.filter((card) => held.has(card)).length;
  const christmas = set.act === 0 ? christmasBonuses(stage, album.december) : [];
  return html`<section class="card">
    <div class="row" style="justify-content: space-between"><h3 style="margin: 0">${set.name}</h3>
      ${stage === 5 ? html`<span class="badge exalted">Complete</span>`
        : stage === 4 ? html`<span class="badge">Full</span>` : ""}</div>
    <div class="muted">${have} of ${set.regular.length} cards${set.bosses.length ? `, ${bosses} of ${set.bosses.length}
      boss card${set.bosses.length === 1 ? "" : "s"}` : ""}</div>
    ${meter(have, set.regular.length, `${have} of ${set.regular.length} cards`)}
    ${set.act === 0 ? html`<p class="muted" style="margin: .25rem 0">${christmas.length
      ? `${album.december ? "Now, doubled for December" : "Now"}: ${christmas.join(", ")}.`
      : "No bonus yet: it starts at a quarter of its cards."}</p>`
      : html`<p class="muted" style="margin: .25rem 0">Full: ${set.full}${set.complete
        ? `; with its boss cards: ${set.complete}` : ""}. Title: ${set.title}.</p>`}
    <ul class="album-cards">${setCards(set).map((card) => {
      const item = database.item.get(card);
      const n = stored.get(card) ?? 0;
      const boss = set.bosses.includes(card) ? "boss, " : "";
      const status = held.has(card) ? `${boss}rank ${rankFrom(data, album.taken(card))}` : `${boss}missing`;
      return html`<li${held.has(card) ? "" : raw(' class="missing"')}><span>${item ? itemLink(item) : `Card ${card}`
        }</span><span class="muted">${status}${n ? `, ${n} in storage` : ""}</span></li>`;
    })}</ul>
    ${albumTrade(album, set, database)}
  </section>`;
}

/** A set's trade form, once Kafra storage holds enough of its spares: the card to get, missing ones first chosen, and
 * the spares to pay with, chosen so they don't include it. */
function albumTrade(album: AlbumView, set: AlbumData["sets"][number], database: Database) {
  const { data, held, stored } = album;
  const offer = tradeOffer(data, set, held, stored);
  if (!offer) return "";
  const { want, pay } = offer;
  const options = tradeCards(data, set);
  const spares = setCards(set).filter((card) => held.has(card) && stored.has(card));
  const name = (card: number) => database.item.get(card)?.name ?? `Card ${card}`;
  const selected = (yes: boolean) => (yes ? raw(" selected") : "");
  return html`<form method="post" action="/journal/album" class="album-trade">
    <input type="hidden" name="action" value="trade">
    <span>Trade for</span>
    <select name="want" aria-label="Card to get">${options.map((card) => html`<option value="${card}"${
      selected(card === want)}>${name(card)} (${held.has(card) ? `rank ${rankFrom(data, album.taken(card))}`
      : "missing"})</option>`)}</select>
    <span>with</span>
    ${Array.from({ length: data.trade }, (_, i) => html`<select name="spare${i + 1}" aria-label="Spare ${i + 1}">${
      spares.map((card) => html`<option value="${card}"${selected(card === pay[i])}>${name(card)} ×
        ${stored.get(card)}</option>`)}</select>`)}
    <button type="submit">Trade</button>
  </form>`;
}

function albumTab(album: AlbumView, database: Database, view: JournalView) {
  const { data, held } = album;
  const acts = view.act === null ? [1, 2, 3, 4, 5, 0] : [view.act];
  const stages = data.sets.map((set) => setStage(set, held));
  return html`${albumSummary(album, database)}
    ${albumStorage(album, database)}
    ${album.reloadSeconds
      ? html`<script>setTimeout(() => location.reload(), ${album.reloadSeconds * 1000});</script>` : ""}
    ${filters(view, [0, "Christmas"])}
    ${acts.map((act) => {
      const sets = data.sets.map((set, s) => ({ set, s })).filter(({ set }) => set.act === act);
      const info = data.acts[act - 1];
      return html`<section>
        <div class="row"><h2>${info ? `Act ${act}: ${info.name}` : "Christmas"}</h2>
          ${info ? html`<span class="muted">${sets.filter(({ s }) => stages[s] >= 4).length} of ${sets.length} sets
            full; all of them give ${info.bonuses.join(", ")} and the title ${info.title}</span>` : ""}</div>
        <div class="stars-grid">${sets.map(({ set }) => albumSetCard(album, set, database))}</div>
      </section>`;
    })}`;
}

/**
 * The Journal: the account's bestiary, Map Stars and card album, read from the game's records, and its characters'
 * hunting streaks as of their last saves. `album` is only needed on the Album tab.
 */
export function journalPage(journal: JournalData, database: Database, record: JournalRecord, streaks: Streak[],
  view: JournalView, nowSeconds: number, album?: AlbumView) {
  const tab = (name: JournalTab, label: string) => html`<a href="/journal?tab=${name}"${view.tab === name
    ? raw(' class="here" aria-current="page"') : ""}>${label}</a>`;
  return html`<style>${raw(JOURNAL_STYLE)}</style>
    ${streaksCard(journal.stars, streaks, record, database, nowSeconds)}
    <nav class="tabs" aria-label="Journal">${tab("bestiary", "Bestiary")}${tab("stars", "Map Stars")}${
      tab("album", "Album")}</nav>
    ${view.tab === "bestiary" ? bestiaryTab(journal.bestiary, database, record, view)
      : view.tab === "album" ? albumTab(album!, database, view) : starsTab(journal.stars, record, view)}
    <script>${raw(COUNTDOWN_SCRIPT)}</script>`;
}
