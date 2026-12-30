import { html, raw } from "hono/html";
import { actName } from "./acts.ts";
import {
  type AlbumCopy, bossKind, cardBonusTexts, christmasBonuses, copyName, isRiftSet, mvpCard, rankFrom, setCards, setCount,
  setGives, setStage, topRank, tradeCards, tradeOffer, type AlbumData,
} from "./album.ts";
import type { Database } from "./database.ts";
import { itemLink, monsterLink, riftPill } from "./databaseViews.ts";
import {
  bestiarySteps, bestiaryTier, devotedCounts, MASTERED_STEP, MASTERED_TIER, mapStars, streakBonus, streakLeft,
  type Bestiary, type BestiaryMonster, type JournalData, type JournalRecord, type StarMap, type Stars,
} from "./journal.ts";
import type { BestiaryEvent, Streak, WebRequest } from "./store.ts";
import { CALENDAR } from "./events.ts";
import { riftClosed, riftState } from "./rifts.ts";
import { collectionsHref } from "./riftsViews.ts";
import { count, requestLog, switchInput, switchRules, time } from "./views.ts";

/** The Journal's styles, which other pages share. */
export const JOURNAL_STYLE = `
  .summary { display: grid; gap: .5rem 1.5rem; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); }
  .summary strong { display: block; font: 1.5rem/1.2 var(--serif); color: var(--heading); }
  .badge { font-size: .75rem; font-weight: 600; padding: .05rem .5rem; border-radius: 999px; color: #1d2433;
    background: linear-gradient(180deg, #fff3c4, #f0c060); border: 1px solid #c99a3c; white-space: nowrap; }
  .badge.exalted { color: #fff; background: linear-gradient(180deg, #8d6be0, #5a37b0); border-color: #4a2a98; }
  .areas { display: grid; gap: .25rem 1.5rem; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    list-style: none; margin: 0; padding: 0; }
  .areas li { min-width: 0; }
  .areas .row { justify-content: space-between; }
  .fold > summary { cursor: pointer; }
  .fold > summary h2 { display: inline; }
  .fold[id] { scroll-margin-top: calc(var(--bar-h) + .5rem); }
  .fold[open] > summary { margin-bottom: .5rem; }
  .codex-search { display: flex; flex-wrap: wrap; gap: .5rem; margin: 0 0 1rem; }
  .codex-search input[type="search"] { flex: 1 1 200px; }
  .monster-panel .row { justify-content: space-between; }
  .monster-panel form { display: inline; margin: 0; }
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
  .pills { display: flex; flex-wrap: wrap; gap: .25rem; }
  .pills label { margin: 0; padding: .15rem .65rem; border: 1px solid var(--line); border-radius: 999px;
    font-size: .85rem; font-weight: 400; color: var(--muted); cursor: pointer; }
  .album-views { margin: 0 0 1rem; }
  .binder-sets { margin-bottom: .75rem; }
  .binder-sets .pills { margin-top: .5rem; }
  .binder-bar { display: flex; flex-wrap: wrap; justify-content: space-between; gap: .5rem; margin-bottom: .75rem; }
  .binder-body { display: grid; grid-template-columns: minmax(0, 1fr) 280px; gap: 1rem; align-items: start; }
  .spread-head { display: grid; grid-template-columns: auto 1fr auto; gap: .75rem; align-items: center;
    margin-bottom: .6rem; }
  .spread-head h3 { margin: 0; }
  .page-turn { display: flex; align-items: center; justify-content: center; width: 2.4rem; height: 2.4rem; margin: 0;
    border: 1px solid var(--line); border-radius: 999px; font-size: 1.5rem; cursor: pointer; }
  .pages { display: grid; grid-template-columns: 1fr 1fr; gap: 1.25rem; padding: .9rem; border-radius: 10px;
    background: var(--raised); box-shadow: inset 0 0 0 1px var(--line); }
  ol.page { display: grid; grid-template-columns: repeat(3, 1fr); gap: .5rem; list-style: none; margin: 0;
    padding: 0; }
  .sleeve, .empty-sleeve { position: relative; display: flex; flex-direction: column; align-items: center; gap: .15rem;
    aspect-ratio: 5 / 9; padding: .3rem; border: 1px solid var(--line); border-radius: 6px; background: var(--card);
    overflow: hidden; color: var(--text); text-decoration: none; }
  .empty-sleeve { border-style: dashed; background: none; }
  .sleeve img { display: block; width: 100%; height: auto; border-radius: 3px; }
  .sleeve:not(.held) img { filter: grayscale(1) opacity(.22); }
  .sleeve:not(.held) .sleeve-name { color: var(--muted); }
  .sleeve.boss { border-color: #c99a3c; box-shadow: inset 0 0 0 1px #f0c060; }
  .sleeve.picked { outline: 2px solid var(--accent); outline-offset: 1px; }
  .sleeve-name { font-size: .72rem; line-height: 1.15; text-align: center; }
  .pips { font-size: .62rem; letter-spacing: .12em; color: var(--accent); }
  .foil::after { content: ""; position: absolute; inset: 0; pointer-events: none; mix-blend-mode: screen;
    background: linear-gradient(115deg, transparent 30%, rgb(255 255 255 / 45%) 45%, rgb(120 220 255 / 35%) 50%,
      rgb(255 170 255 / 35%) 55%, transparent 70%) 0 0 / 250% 100%; animation: foil-shine 3.5s linear infinite; }
  @keyframes foil-shine { from { background-position: 100% 0; } to { background-position: -150% 0; } }
  @media (prefers-reduced-motion: reduce) { .foil::after { animation: none; background-position: 40% 0; } }
  .ribbon { position: absolute; top: .45rem; right: -1.7rem; padding: 0 1.8rem; transform: rotate(35deg);
    font-size: .6rem; font-weight: 700; color: #1d2433; background: linear-gradient(90deg, #7fd8ff, #f7a8ff); }
  .elite { box-shadow: 0 0 0 2px #ff9a3c, 0 0 8px rgb(255 140 40 / 60%); }
  .elite .ribbon { background: linear-gradient(90deg, #ffc46b, #ff7a45); }
  #binder-held:checked ~ * .sleeve:not(.held), #binder-missing:checked ~ * .sleeve.held,
    #binder-foil:checked ~ * .sleeve:not(.foil), #binder-elite:checked ~ * .sleeve:not(.elite) { opacity: .15; }
  .binder-card .art-frame { position: relative; max-width: 240px; margin: 0 auto .5rem; border-radius: 6px;
    overflow: hidden; }
  .binder-card .art-frame img { display: block; width: 100%; height: auto; }
  .binder-card h3 { margin: 0; }
  .binder-card h4 { margin: .8rem 0 .3rem; font-size: .9rem; }
  ol.binder-ranks, ul.binder-drops { margin: 0; padding-left: 1.1rem; font-size: .85rem; }
  ol.binder-ranks { list-style: none; padding: 0; }
  ol.binder-ranks li.here { padding: 0 .3rem; border-radius: 4px; color: var(--heading); background: var(--soft); }
  .binder-card form { margin: .3rem 0 0; }
  @media (max-width: 900px) { .binder-body { grid-template-columns: 1fr; } }
  @media (max-width: 600px) { .pages { grid-template-columns: 1fr; } }
`;

// Each countdown shows the time left until its streak lapses, and says so once it has.
const COUNTDOWN_SCRIPT = `const countdowns = document.querySelectorAll("[data-expires]");
const tick = () => countdowns.forEach(el => {
  const left = Math.max(0, Math.floor((Number(el.dataset.expires) - Date.now()) / 1000));
  el.textContent = left ? "lapses in " + Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0") : "lapsed";
});
tick();
setInterval(tick, 1000);`;

export const JOURNAL_TABS = ["bestiary", "stars", "album", "rifts", "almanac", "root", "hall"] as const;
export type JournalTab = (typeof JOURNAL_TABS)[number];
/** The tabs that a feature's quest opens. */
export type FeatureTab = Extract<JournalTab, "rifts" | "almanac" | "root" | "hall">;

/** What the Journal page shows: its tab, and the act it's narrowed to (0 for monsters outside the acts, or the
 * Christmas set), if any. */
export interface JournalView {
  tab: JournalTab;
  /** The tabs of features the account has opened: the rifts' search (#299), the garden's Almanac (#242), the World
   * Root's and the Proving Hall's. */
  open: FeatureTab[];
  act: number | null;
  /** On the Bestiary tab: the act area (its map) the monsters are narrowed to, or for act 0 one of the elsewhereKeys,
   * if any. */
  area: string | null;
  /** On the Map Stars tab: every map, the maps not mastered yet, or the maps with a star left to earn in one list
   * across the acts, ordered by the star closest to earned. */
  show: JournalShow;
  /** On the Album tab: the card the binder's panel shows, if one is picked (#137). */
  card: number | null;
  /** On the Bestiary tab (#163): the tier and kind of the monsters shown, the search on their names, their order, and
   * the monster the details panel shows, if one is picked. */
  state: CodexState;
  kind: CodexKind;
  search: string;
  sort: CodexSort;
  monster: number | null;
}

export type JournalShow = "all" | "open" | "closest";
export const JOURNAL_SHOWS: { show: JournalShow; label: string }[] = [{ show: "all", label: "Every map" },
  { show: "open", label: "Not mastered" }, { show: "closest", label: "Closest to a star" }];

/** The Bestiary's filters by tier (Mastered is Mastery I or better) and by kind, and its orders (#163). Discovered and
 * Studied keep the tiers past them too, as each map's count of discovered monsters does (#333). */
export const CODEX_STATES = [{ state: "all", label: "Every tier" }, { state: "undiscovered", label: "Undiscovered" },
  { state: "discovered", label: "Discovered" }, { state: "studied", label: "Studied" },
  { state: "mastered", label: "Mastered" }] as const;
export type CodexState = (typeof CODEX_STATES)[number]["state"];
export const CODEX_KINDS = [{ kind: "all", label: "Every kind" }, { kind: "boss", label: "Bosses" },
  { kind: "rare", label: "Rare spawns" }] as const;
export type CodexKind = (typeof CODEX_KINDS)[number]["kind"];
export const CODEX_SORTS = [{ sort: "level", label: "Level" }, { sort: "name", label: "Name" },
  { sort: "closest", label: "Closest to the next tier" }, { sort: "kills", label: "Most kills" }] as const;
export type CodexSort = (typeof CODEX_SORTS)[number]["sort"];

const journalHref = (view: JournalView) => `/journal?tab=${view.tab}${view.act === null ? "" : `&act=${view.act}`}${
  view.tab === "stars" && view.show !== "all" ? `&show=${view.show}` : ""}${
  view.tab === "bestiary" ? `${view.area ? `&area=${view.area}` : ""}${view.state === "all" ? ""
    : `&state=${view.state}`}${view.kind === "all" ? "" : `&kind=${view.kind}`}${view.search
    ? `&q=${encodeURIComponent(view.search)}` : ""}${view.sort === "level" ? "" : `&sort=${view.sort}`}${
    view.monster === null ? "" : `&monster=${view.monster}`}` : ""}`;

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

/** Each Memory Rift with its Map Stars region, its name and its maps. */
function rifts(stars: Stars) {
  return stars.rifts.map((region) => ({ key: `rift${region}`, region, name: stars.regions[region],
    maps: stars.maps.filter((map) => map.region === region) }));
}

/** What the monsters outside the acts can be narrowed to: a group of elsewhereGroups, one Memory Rift, or one of the
 * rifts' maps. */
export function elsewhereKeys({ bestiary, stars }: JournalData, database: Database) {
  return [...elsewhereGroups(bestiary, database).map((group) => group.key),
    ...rifts(stars).flatMap((rift) => [rift.key, ...rift.maps.map((map) => map.map)])];
}

/** Whether a monster is in an elsewhereGroups group. */
function inGroup(monster: BestiaryMonster, database: Database, key: string) {
  return key === "rifts" ? monster.maps.some((map) => riftState(database, map))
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

/** The filter links: every act, then the extra choices the tab has. */
function filters(view: JournalView, ...extra: [number, string][]) {
  const choices: [number | null, string][] = [[null, "All"], [1, "Act 1"], [2, "Act 2"], [3, "Act 3"], [4, "Act 4"],
    [5, "Act 5"], ...extra];
  return html`<nav class="journal-filters" aria-label="Act">${choices.map(([act, label]) => html`<a
    href="${journalHref({ ...view, act, area: null })}"${act === view.act
      ? raw(' class="here" aria-current="page"') : ""}>${label
    }</a>`)}</nav>`;
}

/**
 * The hunting streaks still running, folded, each with its bonus and the time it has left: a countdown, or a fixed time while
 * its character is logged out. A character that logged in since its last save counts down from what it had left.
 */
function streaksCard(stars: Stars, streaks: Streak[], record: JournalRecord, database: Database, nowSeconds: number) {
  const running = streaks.map((streak) => ({ ...streak, left: streakLeft(stars, streak, nowSeconds),
    paused: streak.loggedOut !== null && !streak.online }))
    .filter((streak) => streak.left > 0).sort((a, b) => a.left - b.left);
  return html`<details class="card fold">
    <summary><h2>Hunting streaks</h2> <span class="muted">${running.length} running</span></summary>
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
  </details>`;
}

/**
 * The bestiary's totals, as the game counts them: monsters discovered and mastered, the next milestone, the damage
 * bonus and the act areas Devoted and Exalted.
 */
function bestiarySummary(bestiary: Bestiary, record: JournalRecord) {
  const { found: discovered, mastered } = record;
  const total = bestiary.monsters.length;
  const milestone = bestiary.foundAt.findIndex((needed) => discovered < needed);
  const damage = Math.floor(mastered / MASTERED_STEP);
  const { devoted, exalted } = devotedCounts(record);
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
      <div><strong>${devoted}</strong> ${devoted === 1 ? "area" : "areas"} Devoted (${exalted} Exalted)</div>
    </div>
  </section>`;
}

/** The kills a monster still needs for Mastery IV: none once it has it. */
function killsToTop(bestiary: Bestiary, record: JournalRecord, monster: BestiaryMonster) {
  const steps = bestiarySteps(bestiary, monster);
  return Math.max(0, steps[steps.length - 1] - (record.kills.get(monster.id) ?? 0));
}

/** The monsters still short of Mastery IV, with the kills each needs, closest first. */
function closestToTop(bestiary: Bestiary, record: JournalRecord, monsters: BestiaryMonster[]) {
  return monsters.map((monster) => ({ monster, left: killsToTop(bestiary, record, monster) })).filter((t) => t.left)
    .sort((a, b) => a.left - b.left);
}

/**
 * An act area's regular monsters, which all need Mastery IV for Devoted, and its bosses and rare spawns, which all
 * need it too for Exalted, with how many of each have it.
 */
function areaMastery(bestiary: Bestiary, record: JournalRecord, map: string) {
  const here = bestiary.monsters.filter((monster) => monster.maps.includes(map));
  const regular = here.filter((monster) => monster.kind === "normal");
  const rare = here.filter((monster) => monster.kind !== "normal");
  const done = (monsters: BestiaryMonster[]) =>
    monsters.filter((monster) => !killsToTop(bestiary, record, monster)).length;
  return { regular, done: done(regular), needed: regular.length, rare, rareDone: done(rare) };
}

/** How many monsters an area's guide names to hunt next. */
const GUIDE_TARGETS = 5;

/**
 * An act area's guide (#163): its progress toward Devoted and Exalted, what each gives there, and the monsters to
 * hunt next, those closest to Mastery IV first: its regular monsters until it's Devoted, then its bosses and rare
 * spawns.
 */
function areaGuide(bestiary: Bestiary, stars: Stars, database: Database, record: JournalRecord, view: JournalView,
  area: ReturnType<typeof bestiaryAreas>[number]) {
  const { regular, done, needed, rare, rareDone } = areaMastery(bestiary, record, area.map);
  const goal = done < needed ? regular : rare;
  // An area stays Devoted or Exalted when it gains a monster later. With its bosses and rare spawns done first, the last
  // regular monster turns it Exalted right away.
  const level = record.devoted.get(area.map) ?? 0;
  const next = level >= (rare.length ? 2 : 1) ? "" : level === 1 || goal === rare ? ", for Exalted"
    : rare.length && rareDone === rare.length ? ", for Devoted and Exalted" : ", for Devoted";
  const targets = closestToTop(bestiary, record, goal).slice(0, GUIDE_TARGETS);
  const bosses = rare.some((monster) => monster.kind === "boss");
  const rares = rare.some((monster) => monster.kind === "rare");
  return html`<section class="card">
    <div class="row"><h2>${actName(area.act)}: ${area.name}</h2> ${devotedBadge(record.devoted.get(area.map))}</div>
    <div class="summary">
      <div><strong>${done} of ${needed}</strong> regular monsters at Mastery IV, for Devoted
        ${meter(done, needed, `${done} of ${needed} regular monsters at Mastery IV`)}</div>
      ${rare.length ? html`<div><strong>${rareDone} of ${rare.length}</strong> bosses and rare spawns at Mastery IV${
        level === 2 ? "" : "; Exalted needs the regular monsters too"} ${meter(rareDone, rare.length,
          `${rareDone} of ${rare.length} bosses and rare spawns at Mastery IV`)}</div>` : ""}
    </div>
    <p class="muted">Once this area turns Devoted, hunting streaks here reach +${stars.streakMaxDevoted}% instead of
      +${stars.streakMax}%${rares ? "," : " and"} elites come 100% more often${rares
        ? " and rare spawns return in half the time" : ""}.${rare.length ? html` Once it turns Exalted, elites come
      200% more often and roll at least two modifiers, and about 1 in ${bestiary.echoChance} of those you kill here
      calls up an Echo of one of this area's ${bosses ? "bosses" : "rare spawns"}.`
      : " It has no bosses or rare spawns, so Devoted is as far as it goes."}</p>
    <h3>Hunt next${targets.length ? next : ""}</h3>
    ${targets.length ? html`<ul class="star-goals">${targets.map(({ monster, left }) => html`<li><a
      href="${panelHref(view, monster.id)}">${monsterName(database, monster.id)}</a>${monster.kind === "normal" ? ""
      : monster.kind === "boss" ? " (boss)" : " (rare spawn)"}: ${count(left)} more ${left === 1 ? "kill" : "kills"}
      for Mastery IV</li>`)}</ul>`
      : html`<p>Every monster here is at Mastery IV.</p>`}
  </section>`;
}

/** Each act area's regular monsters at Mastery IV, toward Devoted, with its badge once earned: folded until an act is
 * picked, as every act's areas make a long list. */
function areasCard(bestiary: Bestiary, database: Database, record: JournalRecord, view: JournalView) {
  const { act } = view;
  const areas = bestiaryAreas(bestiary, database, act)
    .map((area) => ({ ...area, ...areaMastery(bestiary, record, area.map) })).filter((area) => area.needed);
  if (!areas.length) return "";
  const devoted = areas.filter((area) => record.devoted.get(area.map)).length;
  return html`<details class="card fold"${act === null ? "" : raw(" open")}>
    <summary><h2>Areas</h2> <span class="muted">${devoted} of ${areas.length} Devoted</span></summary>
    <p class="muted">An area turns Devoted once every regular monster there reaches Mastery IV, which raises the cap on
      your hunting streaks there. Get its bosses and rare spawns to Mastery IV too and it turns Exalted.</p>
    <ul class="areas">${areas.map((area) => html`<li>
      <div class="row"><a href="${journalHref({ ...view, act: area.act, area: area.map })}">${act === null
        ? `${actName(area.act)}: ` : ""}${area.name}</a>
        ${devotedBadge(record.devoted.get(area.map))}</div>
      ${meter(area.done, area.needed, `${area.done} of ${area.needed} at Mastery IV`)}
      <div class="muted">${area.done} of ${area.needed} at Mastery IV</div>
    </li>`)}</ul>
  </details>`;
}

/** What a bestiary tier gives against its monster, or "" for nothing. */
function tierBonusText(bestiary: Bestiary, tier: number) {
  const { drop, damage, defense, exp, elite } = bestiary.bonuses;
  return drop[tier] ? `+${drop[tier]}% drops` + (tier >= MASTERED_TIER
    ? `, +${damage[tier]}% damage, -${defense[tier]}% damage taken, +${exp[tier]}% EXP` : "")
    + (elite[tier] ? `, +${elite[tier]}% elite spawns` : "") : "";
}

/** The link that opens a monster's details panel and keeps the page's filters. */
const panelHref = (view: JournalView, monster: number) => `${journalHref({ ...view, monster })}#monster`;

/** A monster's tile, which opens its details panel and keeps the page's filters: its picture in a ring that fills
 * toward the next tier, darkened until it's discovered. */
function monsterTile(bestiary: Bestiary, database: Database, record: JournalRecord, view: JournalView,
  monster: BestiaryMonster) {
  const info = database.monster.get(monster.id);
  const kills = record.kills.get(monster.id) ?? 0;
  const href = panelHref(view, monster.id);
  const { tier, next } = bestiaryTier(bestiary, monster, kills);
  const name = info?.name ?? `Monster ${monster.id}`;
  const p = next === null ? 100 : percent(kills, next);
  const bonuses = tierBonusText(bestiary, tier);
  return html`<li><a href="${href}"${tier ? "" : raw(' class="unseen"')}>
    <span class="ring" style="--p: ${p}; --ring: ${next === null ? "var(--gold)" : "var(--accent)"}"><span>${
      info?.picture ? html`<img src="/img/monster/${info.picture}.png" alt="" loading="lazy">` : ""}</span></span>
    <span class="name">${name}</span>
    <span class="tier">${bestiary.tierNames[tier]}${monster.kind === "normal" ? ""
      : monster.kind === "boss" ? " · Boss" : " · Rare"}</span>
    <span class="muted">${next === null ? `${count(kills)} kills` : `${kills} / ${next} kills`}</span>
    ${bonuses ? html`<span class="muted">${bonuses}</span>` : ""}
  </a></li>`;
}

/** Which tiers each CODEX_STATES filter keeps. */
const STATE_TIERS: Record<CodexState, (tier: number) => boolean> = { all: () => true,
  undiscovered: (tier) => tier === 0, discovered: (tier) => tier >= 1, studied: (tier) => tier >= 2,
  mastered: (tier) => tier >= MASTERED_TIER };

/**
 * The monsters the Bestiary shows: those of the act, area or group picked, then of the tier and kind picked and whose
 * names hold the search, in the order picked. Closest to the next tier goes by how far each monster is through its
 * current step, then by the kills it still needs; monsters at the top tier come last.
 */
function codexMonsters({ bestiary, stars }: JournalData, database: Database, record: JournalRecord,
  view: JournalView) {
  const wanted = view.search.toLowerCase();
  const { area } = view;
  const group = view.act === 0 && elsewhereGroups(bestiary, database).some(({ key }) => key === area);
  const maps = rifts(stars).find((rift) => rift.key === area)?.maps.map((map) => map.map) ?? [area];
  const shown = bestiary.monsters.filter((monster) => area
    ? group ? inGroup(monster, database, area) : monster.maps.some((map) => maps.includes(map))
    : view.act === null || inAct(monster, database, view.act))
    .filter((monster) => view.kind === "all" || monster.kind === view.kind)
    .map((monster) => {
      const info = database.monster.get(monster.id);
      const kills = record.kills.get(monster.id) ?? 0;
      const { tier, next } = bestiaryTier(bestiary, monster, kills);
      const from = bestiarySteps(bestiary, monster)[tier - 1] ?? 0;
      return { monster, name: info?.name ?? "", level: info?.level ?? 0, kills, tier,
        progress: next === null ? -1 : (kills - from) / (next - from), left: next === null ? 0 : next - kills };
    })
    .filter((m) => STATE_TIERS[view.state](m.tier) && m.name.toLowerCase().includes(wanted));
  const byLevel = (a: (typeof shown)[number], b: (typeof shown)[number]) => a.level - b.level
    || a.name.localeCompare(b.name);
  return shown.sort(view.sort === "name" ? (a, b) => a.name.localeCompare(b.name)
    : view.sort === "kills" ? (a, b) => b.kills - a.kills || byLevel(a, b)
    : view.sort === "closest" ? (a, b) => b.progress - a.progress || a.left - b.left || byLevel(a, b)
    : byLevel).map((m) => m.monster);
}

/** The Bestiary's tier and kind filters, and the search box with the order. */
function codexControls(view: JournalView) {
  const pill = (label: string, picked: boolean, change: Partial<JournalView>) => html`<a
    href="${journalHref({ ...view, ...change })}"${picked ? raw(' class="here" aria-current="page"') : ""}>${label
    }</a>`;
  const kept: [string, string | number | null][] = [["tab", "bestiary"], ["act", view.act], ["area", view.area],
    ["state", view.state === "all" ? null : view.state], ["kind", view.kind === "all" ? null : view.kind]];
  return html`<nav class="journal-filters" aria-label="Tier">${CODEX_STATES.map(({ state, label }) =>
      pill(label, state === view.state, { state }))}</nav>
    <nav class="journal-filters" aria-label="Kind">${CODEX_KINDS.map(({ kind, label }) =>
      pill(label, kind === view.kind, { kind }))}</nav>
    <form class="codex-search" method="get" action="/journal">
      ${kept.filter(([, value]) => value !== null).map(([name, value]) => html`<input type="hidden" name="${name}"
        value="${value}">`)}
      <input type="search" name="q" value="${view.search}" placeholder="Search by name" aria-label="Search by name">
      <select name="sort" aria-label="Order">${CODEX_SORTS.map(({ sort, label }) => html`<option value="${sort}"${
        sort === view.sort ? raw(" selected") : ""}>${label}</option>`)}</select>
      <button type="submit">Show</button>
    </form>`;
}

/** How many of a monster's other maps, and of the other monsters of its act areas, its details panel lists. */
const PANEL_MAPS = 10;
const PANEL_NEIGHBORS = 8;

/**
 * A monster's details (#163): its tiers with the kills and bonuses of each, the account's kills, where it spawns, and
 * the other monsters of its act areas.
 */
function monsterPanel(bestiary: Bestiary, database: Database, record: JournalRecord, view: JournalView,
  monster: BestiaryMonster, home: BestiaryHome) {
  const info = database.monster.get(monster.id);
  const kills = record.kills.get(monster.id) ?? 0;
  const { tier, next } = bestiaryTier(bestiary, monster, kills);
  const areas = database.acts.flatMap((a) => a.areas.filter(([map]) => monster.maps.includes(map))
    .map(([map, name]) => ({ act: a.act, map, name })));
  // The rifts open this week come first.
  const later = (map: string) => Number(riftClosed(database, map));
  const elsewhere = monster.maps.filter((map) => !areas.some((area) => area.map === map))
    .sort((a, b) => later(a) - later(b));
  const neighbors = bestiary.monsters.filter((other) => other.id !== monster.id
    && areas.some((area) => other.maps.includes(area.map)))
    .sort((a, b) => (database.monster.get(a.id)?.level ?? 0) - (database.monster.get(b.id)?.level ?? 0));
  const close = { ...view, monster: null };
  const pinned = home.pins.includes(monster.id);
  const full = !pinned && home.pins.length >= PIN_LIMIT;
  return html`<section class="card monster-panel" id="monster">
    <div class="row"><h2>${info ? monsterLink(info) : `Monster ${monster.id}`}</h2>
      <span>${full ? "" : html`<form method="post" action="/journal/pin"><input type="hidden" name="monster"
        value="${monster.id}"><input type="hidden" name="pin" value="${pinned ? 0 : 1}"><input type="hidden"
        name="back" value="${journalHref(view)}"><button type="submit" class="link">${pinned ? "Unpin" : "Pin"
        }</button></form>`}
        <a href="${journalHref(close)}">Close</a></span></div>
    <p>${bestiary.tierNames[tier]}${monster.kind === "normal" ? "" : monster.kind === "boss" ? " boss" : " rare spawn"},
      ${count(kills)} ${kills === 1 ? "kill" : "kills"}${next === null ? "."
        : `: ${count(next - kills)} more for ${bestiary.tierNames[tier + 1]}.`}</p>
    ${full ? html`<p class="muted">You've pinned ${PIN_LIMIT} monsters. Unpin one to pin this one.</p>` : ""}
    <ol class="binder-ranks">${bestiarySteps(bestiary, monster).map((needed, i) => {
      const bonuses = tierBonusText(bestiary, i + 1);
      return html`<li${i + 1 === tier ? raw(' class="here"') : ""}><strong>${bestiary.tierNames[i + 1]}</strong>
        (${count(needed)} ${needed === 1 ? "kill" : "kills"}): ${bonuses || "no bonus"}</li>`;
    })}</ol>
    <h3>Where it spawns</h3>
    ${areas.length || elsewhere.length ? html`<ul class="binder-drops">${areas.map((area) => html`<li><a
      href="${journalHref({ ...close, act: area.act, area: area.map })}">${actName(area.act)}: ${area.name}</a></li>`)}${
      elsewhere.slice(0, PANEL_MAPS).map((map) => {
        const name = database.mapNames[map] ?? map;
        return html`<li>${riftState(database, map) ? html`<a href="${journalHref({ ...close, act: 0, area: map })}">${
          name}</a>${riftPill(database, map)}` : name}</li>`;
      })}${elsewhere.length > PANEL_MAPS
        ? html`<li class="muted">and ${elsewhere.length - PANEL_MAPS} more ${elsewhere.length - PANEL_MAPS === 1 ? "map"
          : "maps"}</li>` : ""}</ul>`
      : html`<p class="muted">It doesn't spawn naturally on any map: it comes from an event, a quest or an
        instance.</p>`}
    ${neighbors.length ? html`<h3>Also in these areas</h3>
      <ul class="bestiary">${neighbors.slice(0, PANEL_NEIGHBORS).map((other) =>
        monsterTile(bestiary, database, record, view, other))}</ul>${neighbors.length > PANEL_NEIGHBORS
        ? html`<p class="muted">Plus ${neighbors.length - PANEL_NEIGHBORS} more: pick an area above to see its
          monsters.</p>` : ""}` : ""}
  </section>`;
}

/** The account's own Bestiary data for the tab's front page (#163): its newest progress, newest first, and the
 * monsters it pinned, in the order pinned. */
export interface BestiaryHome {
  log: BestiaryEvent[];
  pins: number[];
}

/** The most monsters an account can pin; how many the front page lists before the fold, how many it shows as closest to
 * their next tier, and how many of the act bosses not discovered yet its goals name. */
export const PIN_LIMIT = 5;
export const FRONT_MONSTERS = 24;
const CLOSEST_SHOWN = 5;
const GOAL_BOSSES = 3;

const monsterName = (database: Database, monster: number) =>
  database.monster.get(monster)?.name ?? `Monster ${monster}`;

/**
 * The front page's goals: the act area closest to Devoted, with its regular monster closest to Mastery IV, and the act
 * bosses not discovered yet, lowest level first.
 */
function goalsCard(bestiary: Bestiary, database: Database, record: JournalRecord, view: JournalView) {
  const kills = (monster: BestiaryMonster) => record.kills.get(monster.id) ?? 0;
  const level = (monster: BestiaryMonster) => database.monster.get(monster.id)?.level ?? 0;
  const area = bestiaryAreas(bestiary, database, null).filter((a) => !record.devoted.get(a.map))
    .map((a) => ({ ...a, ...areaMastery(bestiary, record, a.map) })).filter((a) => a.needed)
    .sort((a, b) => b.done / b.needed - a.done / a.needed)[0];
  const next = area && closestToTop(bestiary, record, area.regular)[0];
  const bosses = bestiary.monsters.filter((monster) => monster.kind === "boss" && !inAct(monster, database, 0)
    && bestiaryTier(bestiary, monster, kills(monster)).tier === 0).sort((a, b) => level(a) - level(b));
  const named = bosses.slice(0, GOAL_BOSSES);
  const rest = bosses.length - named.length;
  return html`<section class="card">
    <h2>Goals</h2>
    <ul class="star-goals">
      <li>${area ? html`<div class="row"><span>Closest to Devoted: <a href="${journalHref({ ...view, act: area.act,
        area: area.map })}">${actName(area.act)}: ${area.name}</a></span><span>${area.done} of ${area.needed}</span></div>
        ${meter(area.done, area.needed, `${area.done} of ${area.needed} at Mastery IV`)}
        ${next ? html`<div class="muted">Next: <a href="${panelHref(view, next.monster.id)}">${monsterName(database,
          next.monster.id)}</a>, ${count(next.left)} more ${next.left === 1 ? "kill" : "kills"} for Mastery IV.</div>`
          : ""}` : "Every act area is Devoted."}</li>
      <li>${bosses.length ? html`${bosses.length} act ${bosses.length === 1 ? "boss" : "bosses"} not discovered yet:
        ${named.map((boss, i) => html`${i === 0 ? "" : i === named.length - 1 && !rest ? " and " : ", "}<a
          href="${panelHref(view, boss.id)}">${monsterName(database, boss.id)}</a>`)}${rest ? ` and ${rest} more`
          : ""}.` : "Every act boss is discovered."}</li>
    </ul>
  </section>`;
}

/** The monsters the account pinned, if any. */
function pinsCard(bestiary: Bestiary, database: Database, record: JournalRecord, view: JournalView,
  home: BestiaryHome) {
  const pinned = home.pins.flatMap((id) => bestiary.monsters.filter((monster) => monster.id === id));
  if (!pinned.length) return "";
  return html`<section class="card">
    <h2>Pinned</h2>
    <ul class="bestiary">${pinned.map((monster) => monsterTile(bestiary, database, record, view, monster))}</ul>
  </section>`;
}

/** The discovered monsters closest to their next tier. */
function closestCard(journal: JournalData, database: Database, record: JournalRecord, view: JournalView) {
  const { bestiary } = journal;
  const close = codexMonsters(journal, database, record, { ...view, sort: "closest" }).filter((monster) => {
    const { tier, next } = bestiaryTier(bestiary, monster, record.kills.get(monster.id) ?? 0);
    return tier > 0 && next !== null;
  }).slice(0, CLOSEST_SHOWN);
  if (!close.length) return "";
  return html`<section class="card">
    <h2>Closest to the next tier</h2>
    <ul class="bestiary">${close.map((monster) => monsterTile(bestiary, database, record, view, monster))}</ul>
  </section>`;
}

/** The account's newest bestiary progress, folded: the tiers its characters reached and the areas they turned Devoted or
 * Exalted. */
function recentCard(bestiary: Bestiary, database: Database, view: JournalView, home: BestiaryHome) {
  const areaName = (map: string) => database.acts.flatMap((a) => a.areas).find(([m]) => m === map)?.[1]
    ?? database.mapNames[map] ?? map;
  return html`<details class="card fold">
    <summary><h2>Recent progress</h2></summary>
    ${home.log.length ? html`<ul class="streaks">${home.log.map((event) => html`<li><strong>${event.character}</strong>
      <span>${event.monster ? html`${event.tier === 1 ? "discovered" : "brought"} <a
        href="${panelHref(view, event.monster)}">${monsterName(database, event.monster)}</a>${event.tier === 1 ? ""
        : ` to ${bestiary.tierNames[event.tier]}`}` : `turned ${areaName(event.map)} ${event.tier === 2 ? "Exalted"
        : "Devoted"}`}</span>
      <span class="muted">${time(event.at)}</span></li>`)}</ul>`
      : html`<p class="muted">Nothing yet. New discoveries, new tiers and areas turned Devoted or Exalted show up
        here.</p>`}
  </details>`;
}

/** A Memory Rift's maps with their levels: the ones it opens onto this week first, then by level. */
function riftMaps(database: Database, maps: StarMap[]) {
  return maps.map((map) => ({ map, level: map.level ?? 0, later: Number(riftClosed(database, map.map)) }))
    .sort((a, b) => a.later - b.later || a.level - b.level || a.map.name.localeCompare(b.map.name));
}

/** The Memory Rifts' part of the Bestiary (#319): the rifts to pick from, then the picked one's maps, each with how
 * many of its monsters the account has discovered and mastered. */
function riftsCard({ bestiary, stars }: JournalData, database: Database, record: JournalRecord, view: JournalView) {
  const all = rifts(stars);
  const rift = all.find(({ key, maps }) => key === view.area || maps.some((map) => map.map === view.area));
  if (!rift && view.area !== "rifts") return "";
  const monsters = (map: string) => {
    const here = bestiary.monsters.filter((monster) => monster.maps.includes(map));
    const tiers = here.map((monster) => bestiaryTier(bestiary, monster, record.kills.get(monster.id) ?? 0).tier);
    return { total: here.length, found: tiers.filter((tier) => tier > 0).length,
      mastered: tiers.filter((tier) => tier >= MASTERED_TIER).length };
  };
  const progress = (map: string) => {
    const { total, found, mastered } = monsters(map);
    return html`${meter(found, total, `${found} of ${total} discovered`, mastered === total)}
      <div class="muted">${found} of ${total} discovered, ${mastered} mastered${riftPill(database, map)}</div>`;
  };
  const item = ({ map, level }: ReturnType<typeof riftMaps>[number]) => html`<li>
    <div class="row"><a href="${journalHref({ ...view, area: map.map })}">${map.name}</a>
      <span class="muted">Level ${level}</span></div>
    ${progress(map.map)}</li>`;
  const maps = rift ? riftMaps(database, rift.maps) : [];
  const open = maps.filter((map) => !map.later);
  const closed = maps.filter((map) => map.later);
  const picked = maps.find(({ map }) => map.map === view.area);
  return html`<nav class="journal-filters" aria-label="Memory Rift">${all.map(({ key, name }) => html`<a
      href="${journalHref({ ...view, area: key })}"${key === rift?.key ? raw(' class="here" aria-current="page"') : ""}>${
      name}</a>`)}</nav>
    ${!rift ? "" : picked ? html`<section class="card">
      <div class="row"><h2>${picked.map.name}</h2> <span class="muted">Level ${picked.level}</span></div>
      ${progress(picked.map.map)}
      <p class="muted"><a href="${journalHref({ ...view, area: rift.key })}">${rift.name}: every map</a> · <a
        href="/database/maps/${picked.map.map}">The map in the Database</a></p>
    </section>` : html`<section class="card">
      <h2>${rift.name}</h2>
      <p class="muted">Pick a map to see only its monsters. The whole rift's are listed below the maps.</p>
      <ul class="areas">${open.map(item)}</ul>
      ${closed.length ? html`<details><summary>${count(closed.length)} ${closed.length === 1 ? "map" : "maps"} closed this
        week</summary><ul class="areas">${closed.map(item)}</ul></details>` : ""}
    </section>`}`;
}

function bestiaryTab(journal: JournalData, database: Database, record: JournalRecord, view: JournalView,
  home: BestiaryHome) {
  const { bestiary, stars } = journal;
  const shown = codexMonsters(journal, database, record, view);
  const picked = bestiary.monsters.find((monster) => monster.id === view.monster);
  const area = view.act ? bestiaryAreas(bestiary, database, view.act).find((a) => a.map === view.area) : undefined;
  // With no act, tier, kind or search picked, the tab opens on the account's goals, pins and progress.
  const front = view.act === null && view.state === "all" && view.kind === "all" && !view.search;
  // It lists every monster, so all but the first ones are folded there, to keep what's below them in reach.
  const open = front ? FRONT_MONSTERS : shown.length;
  const tiles = (monsters: BestiaryMonster[]) => html`<ul class="bestiary">${monsters.map((monster) =>
    monsterTile(bestiary, database, record, view, monster))}</ul>`;
  // An act narrows to one of its areas, and the monsters outside the acts to one of their groups.
  const narrow = view.act === 0 ? [{ key: null, name: "Everything" }, ...elsewhereGroups(bestiary, database)]
    : view.act ? [{ key: null, name: "Whole act" }, ...bestiaryAreas(bestiary, database, view.act)
      .map(({ map, name }) => ({ key: map, name }))] : [];
  // One rift, or one of its maps, is inside the Memory Rifts' group.
  const group = view.act === 0 && view.area && !narrow.some(({ key }) => key === view.area) ? "rifts" : view.area;
  return html`${bestiarySummary(bestiary, record)}
    ${filters(view, [6, actName(6)], [0, "Elsewhere"])}
    ${narrow.length ? html`<nav class="journal-filters" aria-label="${view.act ? "Area" : "Group"}">${narrow.map(({ key,
      name }) => html`<a href="${journalHref({ ...view, area: key })}"${key === group
        ? raw(' class="here" aria-current="page"') : ""}>${name}</a>`)}</nav>` : ""}
    ${view.act === 0 ? riftsCard(journal, database, record, view) : ""}
    ${front ? html`${goalsCard(bestiary, database, record, view)}${pinsCard(bestiary, database, record, view, home)}${
      closestCard(journal, database, record, view)}` : ""}
    ${view.act === 0 ? "" : area ? areaGuide(bestiary, stars, database, record, view, area)
      : areasCard(bestiary, database, record, view)}
    ${picked ? monsterPanel(bestiary, database, record, view, picked, home) : ""}
    <section class="card">
      <h2>Monsters</h2>
      <p class="muted">Kills by any character on your account count here. From Studied on, each tier gives more of the
        monster's drops, and from Mastery I on, more damage to it, less damage from it and more EXP. Pick a monster to
        see its tiers and where it spawns, or to pin it to the top of this page. Monsters that give no EXP, such as Red
        Plants, aren't listed.</p>
      ${codexControls(view)}
      ${shown.length ? tiles(shown.slice(0, open)) : html`<p>No monsters here.</p>`}
      ${shown.length > open ? html`<details><summary>Show the other ${count(shown.length - open)}</summary>${
        tiles(shown.slice(open))}</details>` : ""}
    </section>
    ${front ? recentCard(bestiary, database, view, home) : ""}`;
}

/** A map's card: its stars lit or dark, the progress toward each, and the drops they add there; `region` labels it
 * outside its region's section. A rift's map says its level and whether it's open too. */
function mapCard(data: Stars, database: Database, map: StarMap, record: JournalRecord, region = "") {
  const { stars, mastered, drops, exp, questsLeft } = mapStars(data, map, record);
  const earned = stars.filter((star) => star.earned).length;
  return html`<section class="card">
    <div class="row" style="justify-content: space-between"><h3 style="margin: 0">${map.name}</h3>
      ${mastered ? html`<span class="badge">Mastered</span>` : ""}</div>
    ${region ? html`<div class="muted">${region}</div>` : ""}
    ${data.rifts.includes(map.region) ? html`<div class="muted">Level ${map.level}${riftPill(database, map.map)}</div>` : ""}
    <div class="lit" role="img" aria-label="${earned} of ${stars.length} stars">${stars.map((star) =>
      html`<span${star.earned ? raw(' class="on"') : ""} aria-hidden="true">★</span>`)}</div>
    <ul class="star-goals">${stars.map((star) => html`<li>
      <div class="row"><span>${star.name}</span>
        <span class="muted">${star.earned ? "Earned" : `${star.done} / ${star.needed}`}</span></div>
      ${meter(star.earned ? star.needed : star.done, star.needed,
        star.earned ? `${star.name}: earned` : `${star.name}: ${star.done} of ${star.needed}`, star.earned)}
    </li>`)}</ul>
    ${questsLeft.length ? html`<details class="muted"><summary>Quests left: ${questsLeft.length}</summary>${
      questsLeft.join(", ")}</details>` : ""}
    <p class="muted" style="margin: .25rem 0 0">${drops ? `+${drops}% drops${exp ? ` and +${exp}% EXP` : ""} on this map`
      : "No drop bonus yet"}</p>
  </section>`;
}

/** How close a map is to its next star: the best share done of a star not earned yet, 0 to 1. */
function closeness(stars: ReturnType<typeof mapStars>["stars"]) {
  return Math.max(0, ...stars.filter((star) => !star.earned).map((star) => star.done / star.needed));
}

/** Each Memory Rift's stars at a glance, since their maps are too many to list with the acts'. */
function riftStarsCard(data: Stars, entries: ({ map: StarMap } & ReturnType<typeof mapStars>)[], view: JournalView) {
  return html`<section class="card">
    <h2>Memory Rifts</h2>
    <p class="muted">Rift maps have stars too, and each rift counts as a region of its own.</p>
    <ul class="areas">${rifts(data).filter((rift) => rift.maps.length).map(({ region, name, maps }) => {
      const all = entries.filter(({ map }) => map.region === region);
      const total = all.reduce((sum, { stars }) => sum + stars.length, 0);
      const earned = all.reduce((sum, { stars }) => sum + stars.filter((star) => star.earned).length, 0);
      return html`<li><div class="row"><a href="${journalHref({ ...view, act: region })}">${name}</a></div>
        ${meter(earned, total, `${earned} of ${total} stars`)}
        <div class="muted">${count(earned)} of ${count(total)} stars, ${all.filter(({ mastered }) => mastered).length} of ${
          maps.length} maps mastered</div></li>`;
    })}</ul>
  </section>`;
}

function starsTab(data: Stars, database: Database, record: JournalRecord, view: JournalView) {
  const isRift = (region: number | null) => region !== null && data.rifts.includes(region);
  const names = Object.entries(data.regions).map(([region, name]): [number, string] => [Number(region), name]);
  const link = ([region, name]: [number, string]) => html`<a href="${journalHref({ ...view, act: region })}"${
    region === view.act ? raw(' class="here" aria-current="page"') : ""}>${name}</a>`;
  const entries = data.maps.filter((map) => view.act === null || map.region === view.act)
    .map((map) => ({ map, ...mapStars(data, map, record) }));
  const nav = html`${filters(view, ...names.filter(([region]) => region > 5 && !isRift(region)))}
    <nav class="journal-filters" aria-label="Memory Rift">${names.filter(([region]) => isRift(region)).map(link)}</nav>
    <nav class="journal-filters" aria-label="Show">${JOURNAL_SHOWS.map(({ show, label }) => html`<a
      href="${journalHref({ ...view, show })}"${show === view.show ? raw(' class="here" aria-current="page"') : ""}>${
      label}</a>`)}</nav>`;
  if (view.show === "closest") {
    // One list across the acts, so the map nearest a star comes first wherever it is. A rift's map joins it while the
    // rift opens onto it, once something there counts toward a star.
    const unearned = entries.filter((entry) => entry.stars.some((star) => !star.earned));
    const open = unearned.filter((entry) => !isRift(entry.map.region)
      || (closeness(entry.stars) > 0 && !riftClosed(database, entry.map.map)))
      .sort((a, b) => closeness(b.stars) - closeness(a.stars));
    return html`${nav}
      ${open.length ? html`<div class="stars-grid">${open.map(({ map }) =>
        mapCard(data, database, map, record, view.act === null ? data.regions[map.region] : ""))}</div>`
        : html`<p class="muted">${isRift(view.act) && unearned.length
          ? "No stars are in progress on this rift's open maps."
          : "Every star here is earned."}</p>`}`;
  }
  return html`${nav}
    ${view.act === null ? riftStarsCard(data, entries, view) : ""}
    ${names.map(([region, name]) => {
      const all = entries.filter((entry) => entry.map.region === region);
      if (!all.length || (view.act === null && isRift(region))) return "";
      const mastered = all.filter((entry) => entry.mastered);
      const left = (view.show === "all" ? all : all.filter((entry) => !entry.mastered)).map((entry) => entry.map);
      const maps = isRift(region) ? riftMaps(database, left).map(({ map }) => map) : left;
      return html`<section>
        <div class="row"><h2>${name}</h2>
          <span class="muted">${mastered.length} of ${all.length} maps mastered</span>
          ${(record.regions >> region & 1) === 1
            ? html`<span class="badge">Region mastered: +${data.regionDrop}% drops</span>` : ""}
        </div>
        ${maps.length ? html`<div class="stars-grid">${maps.map((map) => mapCard(data, database, map, record))}</div>`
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
  /** The album's cards in the account's Kafra storage and lockers, by ID, with how many of each. */
  stored: Map<number, number>;
  /** The foils and elite cards of the album's cards in the account's Kafra storage and lockers, by ID (#158). */
  copies: Map<number, AlbumCopy>;
  /** The album's cards that have an elite version, so can reach rank 5. */
  elites: Set<number>;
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
  return first === "rank3" ? "Salvage all spares of cards at rank 3 or higher" : `Salvage ${second} × ${name(first)}`;
}

/** What `count` spares would do for a card in the album: its rank now, and its rank after taking as many as it still
 * can before rank 3 (F_AlbRankAfter). */
function rankUp(album: AlbumView, card: number, count: number) {
  const taken = album.taken(card);
  const uses = Math.max(0, Math.min(count, album.data.rankSpares[2] - taken));
  return { uses, rank: rankFrom(album.data, taken), after: rankFrom(album.data, taken + uses) };
}

/** The album's totals, then what the stored cards could do there and the sets closest to full. */
function albumSummary(album: AlbumView, database: Database) {
  const { data, held, stored } = album;
  const stages = data.sets.map((set) => setStage(set, held));
  const actSets = data.sets.map((set, s) => ({ set, s })).filter(({ set }) => set.act > 0);
  const acts = data.acts.filter((_, a) => actSets.every(({ set, s }) => set.act !== a + 1 || stages[s] >= 4));
  const atRank = (rank: number) => [...held].filter((card) => rankFrom(data, album.taken(card)) === rank).length;
  const [rank3, rank4, rank5] = [atRank(3), atRank(4), atRank(5)];
  const copiesReady = [...album.copies].filter(([, { card, rank }]) => held.has(card)
    && rankFrom(data, album.taken(card)) === rank - 1);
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
      storage and lockers ${fresh.length === 1 ? "is" : "are"} new to your album: ${fresh.map(name).sort().join(", ")}.
      ${albumButton({ action: "register" }, fresh.length === 1 ? "Register it" : "Register them all", "", true)}</li>`
      : "",
    ranking.length ? html`<li><strong>Rank up:</strong> spares in your storage and lockers can ${up
      ? `rank up ${cards(up)}${partway ? `, and bring ${partway} more partway to the next rank` : ""}`
      : `bring ${cards(partway)} partway to the next rank`}.
      ${albumButton({ action: "rank" }, "Use them", "Rank up with every spare", true)}</li>` : "",
    copiesReady.length ? html`<li><strong>Ranks 4 and 5:</strong> foils and elite cards in your storage and lockers can
      rank up ${cards(copiesReady.length)}: ${copiesReady.map(([copy]) => name(copy)).sort().join(", ")}. Each has its
      button under Foils and elite cards below.</li>` : "",
    trades.length ? html`<li><strong>Trade:</strong> ${data.trade} spares from one set trade for any regular card of
      that set, and you have enough stored for ${trades.map(({ set, spares }) => `${set.name} (${spares})`)
        .join(", ")}: pick the card you want in that set's section below.</li>` : "",
    ...closest.map(({ set, missing }) => html`<li><strong>${set.name}</strong> is ${cards(missing.length)} from full:
      ${missing.map(name).join(", ")}.</li>`),
  ].filter((step) => step);
  const total = Object.keys(data.cards).length;
  const full = (rifts: boolean) => {
    const sets = actSets.filter(({ set }) => isRiftSet(data, set) === rifts);
    return `${sets.filter(({ s }) => stages[s] >= 4).length} of ${sets.length}`;
  };
  return html`<section class="card" id="album">
    <h2>Card album</h2>
    ${album.error ? html`<p class="error">${album.error}</p>` : ""}
    <div class="summary">
      <div><strong>${count(held.size)} of ${count(total)}</strong> cards in your album
        ${meter(held.size, total, `${held.size} of ${total} cards`)}</div>
      <div><strong>${full(false)}</strong> area sets full</div>
      <div><strong>${full(true)}</strong> Rift Collections full</div>
      <div><strong>${acts.length} of ${data.acts.length}</strong> acts with every set full</div>
      <div><strong>${count(rank3)}</strong> card${rank3 === 1 ? "" : "s"} at rank 3</div>
      <div><strong>${count(rank4)}</strong> card${rank4 === 1 ? "" : "s"} at rank 4</div>
      <div><strong>${count(rank5)}</strong> card${rank5 === 1 ? "" : "s"} at rank 5</div>
    </div>
    ${steps.length ? html`<h3>Next steps</h3><ul class="album-steps">${steps}</ul>` : ""}
    ${requestLog("Your album requests", album.requests, (request) => albumRequestText(database, request), album.online,
      "Waiting for one of your characters to log in.", "/journal/album/cancel")}
    <p class="muted">The buttons here use the cards in your Kafra storage and lockers; the Album Keeper in each camp uses
      the ones you carry. A traded card or Shard Dust goes to the bag of whichever character is online, or the next one
      to log in.</p>
  </section>`;
}

/** The album's cards in Kafra storage and the lockers: those new to it, and spares of those it holds with what each can
 * still do. */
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
  // A copy works only on a card at the rank below the one it gives (0 when it isn't in the album); the rest say why not.
  const copies = [...album.copies].map(([copy, { card, rank: to }]) => ({ copy, card, to, item: database.item.get(copy),
    rank: held.has(card) ? rankFrom(data, album.taken(card)) : 0 }))
    .sort((a, b) => (a.item?.name ?? "").localeCompare(b.item?.name ?? ""));
  const copyNote = (rank: number, to: number) => (!rank ? "its card isn't in your album"
    : rank === to - 1 ? `rank ${rank} to ${to}` : rank >= to ? `its card is already at rank ${rank}`
    : `its card is at rank ${rank}; rank ${to - 1} first`);
  const newNote = (card: number, n: number) =>
    `${setName.get(card) ?? "no set"}${n > 1 ? `, ${n - 1} spare${n === 2 ? "" : "s"} once it's in` : ""}`;
  return html`<section class="card">
    <h2>Cards in storage and lockers</h2>
    <p class="muted">Only cards the album takes. A spare is a copy of a card your album already holds. Spares rank
      their card up to rank 3, trade ${data.trade} at a time for any regular card of their set, or break down into
      Shard Dust. A foil copy then takes a rank 3 card to rank 4, and an elite copy a rank 4 card to rank 5.</p>
    <div class="stars-grid">
      <div><h3>New to your album (${fresh.length})</h3>${fresh.length ? html`<ul class="album-cards">${fresh.map(
        (entry) => line(entry, newNote(entry.card, entry.n), albumButton({ action: "register", card: entry.card },
          "Register", `Register ${name(entry)}`)))}</ul>` : html`<p class="muted">None.</p>`}</div>
      <div><h3>Spares (${spares.length})</h3>${spares.length ? html`<ul class="album-cards">${spares.map(
        (entry) => line(entry, spareNote(entry.card, entry.n), html`${rankUp(album, entry.card, entry.n).uses
          ? albumButton({ action: "rank", card: entry.card }, "Rank up", `Rank up ${name(entry)}`) : ""}
          ${salvage(entry)}`))}</ul>` : html`<p class="muted">None.</p>`}</div>
    </div>
    ${copies.length ? html`<h3>Foils and elite cards (${copies.length})</h3><ul class="album-cards">${copies.map(
      ({ copy, card, to, item, rank }) => html`<li><span>${item ? itemLink(item) : `Card ${copy}`}</span><span>
        <span class="muted">${copyNote(rank, to)}</span> ${rank === to - 1 ? albumButton({ action: "rank", card: copy },
          "Rank up", `Rank up ${database.item.get(card)?.name ?? `Card ${card}`} with its ${copyName(to)}`) : ""}
        </span></li>`)}
      </ul>` : ""}
    ${topSpares ? html`<p>${albumButton({ action: "salvage", card: "rank3" },
      `Salvage all spares of cards at rank 3 or higher (${topSpares})`, "", true)}</p>` : ""}
  </section>`;
}

/** A set's card: its stage, its bonuses, and each of its cards, held at a rank or missing, with any in storage. There
 * are so many Rift Collections that theirs are folded away. */
function albumSetCard(album: AlbumView, set: AlbumData["sets"][number], database: Database) {
  const { data, held, stored } = album;
  const stage = setStage(set, held);
  const have = set.regular.filter((card) => held.has(card)).length;
  const christmas = set.act === 0 ? christmasBonuses(stage, album.december) : [];
  const cards = html`<ul class="album-cards">${setCards(set).map((card) => {
    const item = database.item.get(card);
    const n = stored.get(card) ?? 0;
    const boss = set.bosses.includes(card) ? `${bossKind(data, set)}, ` : "";
    const status = held.has(card) ? `${boss}rank ${rankFrom(data, album.taken(card))}` : `${boss}missing`;
    return html`<li${held.has(card) ? "" : raw(' class="missing"')}><span>${item ? itemLink(item) : `Card ${card}`
      }</span><span class="muted">${status}${n ? `, ${n} stored` : ""}</span></li>`;
  })}</ul>`;
  return html`<section class="card">
    <div class="row" style="justify-content: space-between"><h3 style="margin: 0">${set.name}</h3>
      ${stage === 5 ? html`<span class="badge exalted">Complete</span>`
        : stage === 4 ? html`<span class="badge">Full</span>` : ""}</div>
    <div class="muted">${setCount(data, set, held)}</div>
    ${meter(have, set.regular.length, `${have} of ${set.regular.length} cards`)}
    ${set.act === 0 ? html`<p class="muted" style="margin: .25rem 0">${christmas.length
      ? `${album.december ? "Now, doubled for December" : "Now"}: ${christmas.join(", ")}.`
      : "No bonus yet: it starts at a quarter of its cards."}</p>`
      : html`<p class="muted" style="margin: .25rem 0">${setGives(data, set)}</p>`}
    ${isRiftSet(data, set) ? html`<details><summary>Its cards</summary>${cards}</details>` : cards}
    ${albumTrade(album, set, database)}
  </section>`;
}

/** A set's trade form, once enough of its spares are stored: the card to get, missing ones first chosen, and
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

/** The cards on a binder page and on a spread (#137): two pages of 3 × 3 sleeves. */
const PAGE_SLEEVES = 9;
const SPREAD_SLEEVES = 2 * PAGE_SLEEVES;

/** One spread of the binder: a set's cards, or as many as fit, or a run of the cards in no set, by name. */
interface Spread {
  title: string;
  /** The tab it's under: an act or a heading after the acts, 0 for Christmas or OTHER_CARDS for the cards in no set. */
  tab: number;
  cards: number[];
  set?: AlbumData["sets"][number];
}

/** The binder's spreads: each act's sets in order, the Christmas set, then the cards in no set, by name. */
function binderSpreads(data: AlbumData, database: Database): Spread[] {
  const name = (card: number) => database.item.get(card)?.name ?? `Card ${card}`;
  const sets = [...data.sets.filter((set) => set.act > 0), ...data.sets.filter((set) => set.act === 0)];
  const inSets = new Set(data.sets.flatMap(setCards));
  const others = Object.keys(data.cards).map(Number).filter((card) => !inSets.has(card))
    .sort((a, b) => name(a).localeCompare(name(b)));
  const runs = (cards: number[]) => Array.from({ length: Math.ceil(cards.length / SPREAD_SLEEVES) }, (_, i) =>
    cards.slice(i * SPREAD_SLEEVES, (i + 1) * SPREAD_SLEEVES));
  return [...sets.flatMap((set) => runs(setCards(set)).map((cards, i, { length }) => (
    { title: length > 1 ? `${set.name} (${i + 1} of ${length})` : set.name, tab: set.act, cards, set }))),
    ...runs(others).map((cards) => (
      { title: `Other cards: ${name(cards[0])} to ${name(cards[cards.length - 1])}`, tab: OTHER_CARDS, cards }))];
}

/** The binder tab of the cards in no set. */
const OTHER_CARDS = -1;

/** The album's headings by number: each act's, then the headings after the acts, for the sets in no act. */
const albumHeadings = (data: AlbumData): [number, string][] => [
  ...data.acts.map((_, a): [number, string] => [a + 1, actName(a + 1)]),
  ...data.groups.map((name, g): [number, string] => [data.acts.length + g + 1, name])];

const binderTabs = (data: AlbumData): [number, string][] => [...albumHeadings(data), [0, "Christmas"],
  [OTHER_CARDS, "Other cards"]];
const BINDER_FILTERS: [string, string][] = [["all", "All"], ["held", "Collected"], ["missing", "Missing"],
  ["foil", "Foil"], ["elite", "Elite"]];

/** A card's sleeve: its art and name, and its rank as pips, or a silhouette of its art when the album lacks it. A
 * link to the card's panel, which the page's script loads in place. `boss` is the set's bossKind for a boss card. */
function binderSleeve(album: AlbumView, database: Database, card: number, boss: string, picked: boolean) {
  const item = database.item.get(card);
  const name = item?.name ?? `Card ${card}`;
  const rank = album.held.has(card) ? rankFrom(album.data, album.taken(card)) : 0;
  const ranks = topRank(album.data, album.elites, card);
  const classes = ["sleeve", rank ? "held" : "", boss ? "boss" : "", rank >= 4 ? "foil" : "", rank === 5 ? "elite" : "",
    picked ? "picked" : ""].filter((c) => c);
  return html`<li><a class="${classes.join(" ")}" href="/journal?tab=album&card=${card}#binder" data-card="${card}">${
    item?.art ? html`<img src="/img/card/${item.art}.webp" alt="" width="150" height="200" loading="lazy">` : ""}<span
    class="sleeve-name">${name}</span>${rank ? html`<span class="pips" role="img" aria-label="rank ${rank}">${
    "●".repeat(rank)}${"○".repeat(ranks - rank)}</span>` : html`<span class="visually-hidden">, missing</span>`}${
    boss ? html`<span class="visually-hidden">, ${boss} card</span>` : ""}${
    rank >= 4 ? html`<span class="ribbon">${rank === 5 ? "Elite" : "Foil"}</span>` : ""}</a></li>`;
}

/** A spread: its heading with the arrows to the spread before and after it, and its two pages of sleeves. */
function binderSpread(album: AlbumView, database: Database, spreads: Spread[], i: number, view: JournalView) {
  const { title, tab, cards, set } = spreads[i];
  const { data, held } = album;
  const turn = (to: number, label: string, arrow: string) => html`<label for="spread-${
    (to + spreads.length) % spreads.length}" class="page-turn ${arrow === "‹" ? "prev" : "next"}"
    title="${label}"><span aria-hidden="true">${arrow}</span><span class="visually-hidden">${label}</span></label>`;
  const all = set ? setCards(set) : cards;
  const have = all.filter((card) => held.has(card)).length;
  const page = (from: number) => {
    const on = cards.slice(from, from + PAGE_SLEEVES);
    return html`<ol class="page">${on.map((card) => binderSleeve(album, database, card,
      set?.bosses.includes(card) ? bossKind(data, set) : "", card === view.card))}${
      Array.from({ length: PAGE_SLEEVES - on.length },
        () => html`<li class="empty-sleeve" aria-hidden="true"></li>`)}</ol>`;
  };
  const where = tab === OTHER_CARDS ? "Cards in no set"
    : albumHeadings(data).find(([key]) => key === tab)?.[1] ?? "Christmas";
  return html`<div class="pane spread" id="spread-${i}-pane">
    <div class="spread-head">${turn(i - 1, "Previous spread", "‹")}<div><h3>${title}</h3><span class="muted">${where}
      · spread ${i + 1} of ${spreads.length} · ${have} of ${all.length} cards</span>${meter(have, all.length,
      `${have} of ${all.length} cards`)}</div>${turn(i + 1, "Next spread", "›")}</div>
    <div class="pages">${page(0)}${page(PAGE_SLEEVES)}</div>
    ${set ? html`<p class="muted">${set.act ? setGives(data, set) : `Title: ${set.title}.`}${
      isRiftSet(data, set) && view.open.includes("rifts")
        ? html` <a href="${collectionsHref(set)}">Where its cards drop</a>` : ""}</p>` : ""}
  </div>`;
}

/**
 * The selected card's panel (#137): its art, set and rank, what it gives the album at each rank, where it drops, how
 * many are stored of it and its foil or elite card, and the buttons that register or rank it up. Empty `card`
 * gives the hint shown before one is picked.
 */
export function binderPanel(album: AlbumView, database: Database, card: number | null) {
  if (card === null) {
    return html`<p class="muted">Pick a card to see what it gives at each rank, where it drops and how many you
      have stored.</p>`;
  }
  const { data, held, stored } = album;
  const item = database.item.get(card);
  const name = item?.name ?? `Card ${card}`;
  const set = data.sets.find((s) => setCards(s).includes(card));
  const has = held.has(card);
  const taken = album.taken(card);
  const rank = has ? rankFrom(data, taken) : 0;
  const top = topRank(data, album.elites, card);
  const n = stored.get(card) ?? 0;
  // Spares take a card to rank 3, then a foil and an elite card each take it a rank higher (F_AlbCopyRank).
  const spareTop = 3;
  const copy = [...album.copies].find(([, c]) => c.card === card && c.rank === rank + 1)?.[0];
  const copyKind = copyName(rank + 1);
  const kind = set?.bosses.includes(card) ? `${bossKind(data, set)} card` : mvpCard(data, card) ? "MVP card" : "";
  const heading = set && (albumHeadings(data).find(([key]) => key === set.act)?.[1] ?? "Christmas");
  const where = [set ? `${set.name} set, ${heading}` : "In no set", kind,
    has ? `rank ${rank} of ${top}` : "missing"].filter((part) => part).join(" · ");
  const copies = (k: number) => `${k} ${k === 1 ? "copy" : "copies"}`;
  const next = !has
    ? html`<p>${n ? `${copies(n)} in your storage and lockers.` : "None in your storage or lockers."}</p>${n
      ? albumButton({ action: "register", card, back: card }, "Register it", `Register ${name}`, true) : ""}`
    : rank < spareTop
      ? html`<p>${n ? `${n} ${n === 1 ? "spare" : "spares"} in your storage and lockers.`
        : "No spares in your storage or lockers."} Rank ${rank + 1} takes ${data.rankSpares[rank] - taken} more.</p>${n
        ? albumButton({ action: "rank", card, back: card }, "Rank up", `Rank up ${name}`, true) : ""}`
      : rank < top
        ? html`<p>${copy ? `Its ${copyKind} is in your storage or a locker.`
          : `${copyKind === "foil" ? "A foil" : "An elite"} copy takes it to rank ${rank + 1}.`}</p>${copy
          ? albumButton({ action: "rank", card: copy, back: card }, `Rank up with the ${copyKind}`,
            `Rank up ${name} with its ${copyKind}`, true)
          : ""}`
        : html`<p>At rank ${top}, the highest.${n ? ` ${n} ${n === 1 ? "spare" : "spares"} in your storage and lockers,
          to trade or salvage in the List view.` : ""}</p>`;
  const drops = (item?.drops ?? []).slice(0, 5).flatMap(([id, chance]) => {
    const monster = database.monster.get(id);
    return monster ? [html`<li>${monsterLink(monster)} <span class="muted">${chance}%</span></li>`] : [];
  });
  return html`<div class="binder-card">
    ${item?.art ? html`<div class="art-frame${rank >= 4 ? " foil" : ""}${rank === 5 ? " elite" : ""}"><img
      src="/img/card/${item.art}.webp" alt=""
      width="300" height="400"></div>` : ""}
    <h3>${item ? itemLink(item) : name}</h3>
    <p class="muted">${where}</p>
    <h4>Its album bonus</h4>
    <ol class="binder-ranks">${Array.from({ length: top }, (_, r) => html`<li${r + 1 === rank ? raw(' class="here"')
      : ""}><strong>Rank ${r + 1}${r + 1 > spareTop ? ` (${copyName(r + 1)})` : ""}:</strong> ${
      cardBonusTexts(data, card, r + 1).join(", ")}</li>`)}</ol>
    <h4>Dropped by</h4>
    ${drops.length ? html`<ul class="binder-drops">${drops}</ul>`
      : html`<p class="muted">No monster on the maps drops it.</p>`}
    <h4>Your copies</h4>
    ${next}
  </div>`;
}

/** The binder (#137): each set's spreads, then the cards in no set, with act tabs, the Rift Collections' names and
 * filters as radios that work without the page's script, and the selected card's panel beside it. It opens on the
 * selected card's spread, else the first of the act picked, else the first. */
function albumBinder(album: AlbumView, database: Database, view: JournalView) {
  const spreads = binderSpreads(album.data, database);
  const opened = Math.max(0, view.card !== null ? spreads.findIndex((s) => s.cards.includes(view.card!))
    : spreads.findIndex((s) => s.tab === (view.act ?? 1)));
  const ids = spreads.map((_, i) => `spread-${i}`);
  const filterIds = BINDER_FILTERS.map(([key]) => `binder-${key}`);
  const firstOf = (tab: number) => spreads.findIndex((s) => s.tab === tab);
  // Each spread's act tab shows as picked while the spread is open.
  const tabRules = spreads.map((s, i) => `#spread-${i}:checked ~ * .binder-tab-${s.tab} { border-color: var(--accent);
    background: var(--soft); }`).join("\n");
  return html`<section class="card binder" id="binder">
    <style>${raw(switchRules([...ids, ...filterIds]))}${raw(tabRules)}</style>
    ${BINDER_FILTERS.map(([key], i) => switchInput("binder-filter", `binder-${key}`, i === 0))}
    ${spreads.map((_, i) => switchInput("spread", `spread-${i}`, i === opened))}
    <div>
      <div class="binder-bar">
        <div class="pills">${binderTabs(album.data).filter(([tab]) => firstOf(tab) >= 0).map(([tab, label]) =>
          html`<label for="spread-${firstOf(tab)}" class="binder-tab-${tab}">${label}</label>`)}</div>
        <div class="pills">${BINDER_FILTERS.map(([key, label]) => html`<label for="binder-${key}">${label}</label>`)}
        </div>
      </div>
      <details class="binder-sets"><summary>Open a Rift Collection</summary><div class="pills">${album.data.sets
        .filter((set) => isRiftSet(album.data, set)).map((set) => html`<label for="spread-${
          spreads.findIndex((s) => s.set === set)}">${set.name}</label>`)}</div></details>
      <div class="binder-body">
        <div>${spreads.map((_, i) => binderSpread(album, database, spreads, i, view))}</div>
        <aside id="binder-panel" aria-live="polite">${binderPanel(album, database, view.card)}</aside>
      </div>
    </div>
    <script>${raw(BINDER_SCRIPT)}</script>
  </section>`;
}

// The binder's page script (#137): a sleeve loads its card's panel in place (only the last one clicked shows, and a
// failed load or a lapsed sign-in follows the sleeve's link instead), the arrow keys turn the spreads, and the spread
// open stays open through the reloads album requests send, unless the address picks a card. Without it, sleeves are
// links and the arrows labels.
const BINDER_SCRIPT = `(() => {
  const binder = document.getElementById("binder");
  const panel = document.getElementById("binder-panel");
  if (!new URLSearchParams(location.search).has("card")) {
    const saved = document.getElementById(sessionStorage.getItem("albumSpread") || "");
    if (saved && saved.name === "spread") saved.checked = true;
  }
  binder.addEventListener("change", (e) => {
    if (e.target.name === "spread") sessionStorage.setItem("albumSpread", e.target.id);
  });
  let clicks = 0;
  binder.addEventListener("click", async (e) => {
    const sleeve = e.target.closest("a.sleeve");
    if (!sleeve || e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    const click = ++clicks;
    binder.querySelector("a.sleeve.picked")?.classList.remove("picked");
    sleeve.classList.add("picked");
    let response;
    try { response = await fetch("/journal/album/card/" + sleeve.dataset.card); } catch { response = null; }
    if (click !== clicks) return;
    if (!response || !response.ok || response.redirected) { location.href = sleeve.href; return; }
    const text = await response.text();
    if (click === clicks) panel.innerHTML = text;
  });
  document.addEventListener("keydown", (e) => {
    if ((e.key !== "ArrowLeft" && e.key !== "ArrowRight") || e.target.closest("input, select, textarea")
      || binder.offsetParent === null) return;
    const open = binder.querySelector("input[name=spread]:checked");
    binder.querySelector("#" + open.id + "-pane .page-turn." + (e.key === "ArrowLeft" ? "prev" : "next")).click();
  });
})();`;

// Keeps the Binder or List view picked across reloads (#137), as the Crafting page's workbench does; an address that
// picks a card opens the binder.
const ALBUM_VIEW_SCRIPT = `(() => {
  const list = document.getElementById("album-list");
  if (localStorage.getItem("albumView") === list.id && !new URLSearchParams(location.search).has("card")) {
    list.checked = true;
  }
  for (const id of ["album-binder", "album-list"]) {
    document.getElementById(id).addEventListener("change", () => localStorage.setItem("albumView", id));
  }
})();`;

function albumTab(album: AlbumView, database: Database, view: JournalView) {
  const { data, held } = album;
  const headings = albumHeadings(data);
  const acts = view.act === null ? [...headings.map(([act]) => act), 0] : [view.act];
  const stages = data.sets.map((set) => setStage(set, held));
  return html`${albumSummary(album, database)}
    ${album.reloadSeconds
      ? html`<script>setTimeout(() => location.reload(), ${album.reloadSeconds * 1000});</script>` : ""}
    <style>${raw(switchRules(["album-binder", "album-list"]))}</style>
    ${switchInput("album-view", "album-binder", true)}${switchInput("album-view", "album-list", false)}
    <div>
    <div class="pills album-views"><label for="album-binder">Binder</label><label for="album-list">List</label></div>
    <div class="pane" id="album-binder-pane">${albumBinder(album, database, view)}</div>
    <div class="pane" id="album-list-pane">
    ${albumStorage(album, database)}
    ${filters(view, ...headings.slice(data.acts.length), [0, "Christmas"])}
    ${acts.map((act) => {
      const sets = data.sets.map((set, s) => ({ set, s })).filter(({ set }) => set.act === act);
      const info = data.acts[act - 1];
      const full = sets.filter(({ s }) => stages[s] >= 4).length;
      return html`<section>
        <div class="row"><h2>${info ? `${actName(act)}: ${info.name}`
          : headings.find(([key]) => key === act)?.[1] ?? "Christmas"}</h2>
          ${info ? html`<span class="muted">${full} of ${sets.length} sets full; all of them give ${
            info.bonuses.join(", ")} and the title ${info.title}</span>`
          : act ? html`<span class="muted">${full} of ${sets.length} sets full; they belong to no act</span>` : ""}
          ${isRiftSet(data, sets[0].set) && view.open.includes("rifts")
            ? html`<a href="${collectionsHref()}">Where their cards drop</a>` : ""}
        </div>
        <div class="stars-grid">${sets.map(({ set }) => albumSetCard(album, set, database))}</div>
      </section>`;
    })}
    </div></div>
    <script>${raw(ALBUM_VIEW_SCRIPT)}</script>`;
}

/** The Journal around one tab's `body`: the account's hunting streaks as of its characters' last saves, and the tabs,
 * with those of the features in `open` (riftsTab in riftsViews.ts, almanacTab in gardenViews.ts, rootTab in rootViews.ts,
 * hallTab in hallViews.ts). */
export function journalFrame(journal: JournalData, database: Database, record: JournalRecord, streaks: Streak[],
  shown: { tab: JournalTab; open: FeatureTab[] }, nowSeconds: number, body: unknown) {
  const tab = (name: JournalTab, label: string) => html`<a href="/journal?tab=${name}"${shown.tab === name
    ? raw(' class="here" aria-current="page"') : ""}>${label}</a>`;
  return html`<style>${raw(JOURNAL_STYLE)}</style>
    <nav class="tabs" aria-label="Journal">${tab("bestiary", "Bestiary")}${tab("stars", "Map Stars")}${
      tab("album", "Album")}${shown.open.includes("rifts") ? tab("rifts", "Rifts") : ""}${
      shown.open.includes("almanac") ? tab("almanac", "Almanac") : ""}${
      shown.open.includes("root") ? tab("root", "World Root") : ""}${
      shown.open.includes("hall") ? tab("hall", "Proving Hall") : ""}</nav>
    ${body}
    ${streaksCard(journal.stars, streaks, record, database, nowSeconds)}
    <script>${raw(COUNTDOWN_SCRIPT)}</script>`;
}

/**
 * The Journal's first three tabs: the account's bestiary, Map Stars and card album, read from the game's records.
 * `album` is only needed on the Album tab.
 */
export function journalPage(journal: JournalData, database: Database, record: JournalRecord, streaks: Streak[],
  view: JournalView, nowSeconds: number, home: BestiaryHome, album?: AlbumView) {
  return journalFrame(journal, database, record, streaks, view, nowSeconds, view.tab === "bestiary"
    ? bestiaryTab(journal, database, record, view, home)
    : view.tab === "album" ? albumTab(album!, database, view) : starsTab(journal.stars, database, record, view));
}
