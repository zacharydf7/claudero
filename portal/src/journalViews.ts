import { html, raw } from "hono/html";
import type { Database, DbMonster } from "./database.ts";
import {
  bestiaryTier, MASTERED_STEP, MASTERED_TIER, mapStars, streakBonus, type Bestiary, type BestiaryMonster,
  type JournalData, type JournalRecord, type StarMap, type Stars,
} from "./journal.ts";
import type { Streak } from "./store.ts";
import { count } from "./views.ts";

/** The Journal's styles, which the Guild Hall page shares. */
export const JOURNAL_STYLE = `
  .journal-filters { display: flex; flex-wrap: wrap; gap: .25rem; margin: 0 0 1rem; }
  .journal-filters a { padding: .15rem .65rem; border: 1px solid var(--line); border-radius: 999px; font-size: .85rem;
    color: var(--muted); text-decoration: none; }
  .journal-filters a.here { color: var(--accent); border-color: var(--accent); background: var(--soft); }
  .meter { height: 7px; border-radius: 4px; background: var(--raised); overflow: hidden; margin: .3rem 0; }
  .meter span { display: block; height: 100%; background: linear-gradient(90deg, #2c62bd, #4f8ee6); }
  .meter.full span { background: linear-gradient(90deg, #b07812, #f0c060); }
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
  .countdown { font-variant-numeric: tabular-nums; font-weight: 600; }
`;

// Each countdown shows the time left until its streak lapses, and says so once it has.
const COUNTDOWN_SCRIPT = `const countdowns = document.querySelectorAll("[data-expires]");
const tick = () => countdowns.forEach(el => {
  const left = Math.max(0, Math.floor((Number(el.dataset.expires) - Date.now()) / 1000));
  el.textContent = left ? "lapses in " + Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0") : "lapsed";
});
tick();
setInterval(tick, 1000);`;

const REGION_NAMES = ["", "Act 1", "Act 2", "Act 3", "Act 4", "Act 5", "Lutie"];

export type JournalTab = "bestiary" | "stars";

/** What the Journal page shows: its tab, and the act it's narrowed to (0 for monsters outside the acts), if any. */
export interface JournalView {
  tab: JournalTab;
  act: number | null;
  /** On the Bestiary tab: the act area (its map) the monsters are narrowed to, if any. */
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
  const running = streaks.map((streak) => {
    const until = streak.loggedOut ? streak.loggedOut.getTime() / 1000 : nowSeconds;
    return { ...streak, left: Math.floor(streak.last.getTime() / 1000 + stars.streakHold - until),
      paused: streak.loggedOut !== null && !streak.online };
  }).filter((streak) => streak.left > 0).sort((a, b) => a.left - b.left);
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
        bestiaryTier(bestiary, "normal", record.kills.get(monster.id) ?? 0).tier === top);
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
  const { tier, next } = bestiaryTier(bestiary, monster.kind, kills);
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
  const shown = bestiary.monsters.filter((monster) => view.area ? monster.maps.includes(view.area)
    : view.act === null || inAct(monster, database, view.act))
    .map((monster) => ({ monster, info: database.monster.get(monster.id) }))
    .sort((a, b) => (a.info?.level ?? 0) - (b.info?.level ?? 0)
      || (a.info?.name ?? "").localeCompare(b.info?.name ?? ""));
  return html`${bestiarySummary(bestiary, record)}
    ${filters(view, [0, "Elsewhere"])}
    ${view.act ? html`<nav class="journal-filters" aria-label="Area">${[{ map: null, name: "Whole act" },
      ...bestiaryAreas(bestiary, database, view.act)].map(({ map, name }) => html`<a
      href="${journalHref({ ...view, area: map })}"${map === view.area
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

/**
 * The Journal: the account's bestiary and Map Stars, read from the game's records, and its characters' hunting
 * streaks as of their last saves.
 */
export function journalPage(journal: JournalData, database: Database, record: JournalRecord, streaks: Streak[],
  view: JournalView, nowSeconds: number) {
  const tab = (name: JournalTab, label: string) => html`<a href="/journal?tab=${name}"${view.tab === name
    ? raw(' class="here" aria-current="page"') : ""}>${label}</a>`;
  return html`<style>${raw(JOURNAL_STYLE)}</style>
    ${streaksCard(journal.stars, streaks, record, database, nowSeconds)}
    <nav class="tabs" aria-label="Journal">${tab("bestiary", "Bestiary")}${tab("stars", "Map Stars")}</nav>
    ${view.tab === "bestiary" ? bestiaryTab(journal.bestiary, database, record, view)
      : starsTab(journal.stars, record, view)}
    <script>${raw(COUNTDOWN_SCRIPT)}</script>`;
}
