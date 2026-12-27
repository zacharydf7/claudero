import { html, raw } from "hono/html";
import { optionText, slotName } from "./accountViews.ts";
import { type BuildGuide, type BuildPick, type BuildStage, delayCut, dropShare, type FarmRoute, linkReferences,
  skillSteps, slotsToOpen, stageBuild, stageCaps, type StageKey, STAGES, statPoints, STYLES } from "./buildGuides.ts";
import { BANDS, capsFor } from "./calc/benchmark.ts";
import { withSelfBuffs } from "./calc/buffs.ts";
import { EQUIP_BITS } from "./calc/character.ts";
import type { Game } from "./calc/game.ts";
import { LAYERS } from "./calc/layers.ts";
import { ACCOUNT_CAP, computeStatus, STATS } from "./calc/status.ts";
import type { CraftingData } from "./crafting.ts";
import type { Database, DbItem, DbMonster } from "./database.ts";
import { facts, itemIcon, itemLink, monsterLink, option } from "./databaseViews.ts";
import { inline } from "./guides.ts";
import type { ItemRow, ItemUses } from "./items.ts";
import { jobName } from "./jobs.ts";
import { riftState } from "./rifts.ts";
import type { SkillData } from "./skills.ts";
import { classIcon, count } from "./views.ts";

/** What the build pages read besides the guides. */
export type BuildData = { game: Game; database: Database; skills: SkillData; crafting: CraftingData; itemUses: ItemUses;
  /** Whether players can't meet the monster yet. */
  hiddenMonster: (id: number) => boolean };

/** What every character starts with that a guide may still wear (npc/custom/starter_camp.txt). */
const STARTING_KIT = [2393, 2416, 2512, 2628, 5119];
/** The Masterworks no monster drops, then their attuned forms (.MwMonastery and .MwForms in npc/custom/loot.txt). */
const MONASTERY = [67015, 67016, 67017, 67018, 67130, 67131, 67132, 67133, 67134, 67135, 67136, 67137];

const BUILD_STYLE = `
  .build-tags { display: flex; flex-wrap: wrap; gap: .35rem; margin: .5rem 0; }
  .build-gear td { vertical-align: top; }
  .build-gear .why td { padding-top: 0; border-bottom-width: 2px; }
  .build-gear .why div { position: sticky; left: .5rem; max-width: min(75ch, calc(100vw - 5rem)); }
  .build-gear tr:not(.why) td { border-bottom: 0; }
  .build-gear ul { margin: 0; padding-left: 1.1rem; }
`;

/** A guide's text as HTML, with its references linked. */
const written = (text: string, { database, skills }: BuildData) => raw(inline(linkReferences(text, database, skills)));
const items = (texts: string[], data: BuildData) => texts.map((text) => html`<li>${written(text, data)}</li>`);
const list = (texts: string[], data: BuildData) => html`<ul>${items(texts, data)}</ul>`;
const table = (heads: unknown[], rows: unknown, style = "") => html`<div class="wide"><table class="data ${style}">
    <thead><tr>${heads.map((head) => html`<th>${head}</th>`)}</tr></thead><tbody>${rows}</tbody></table></div>`;
const name = (id: number, { database }: BuildData) => {
  const item = database.item.get(id);
  return item ? itemLink(item) : `item ${id} (gone)`;
};
const mapLink = (map: string, { database }: BuildData) => {
  const place = database.place.get(map);
  return place ? html`<a href="/database/maps/${map}">${place.name}</a>` : `map ${map} (gone)`;
};

const draftPill = (guide: BuildGuide) => guide.status === "draft" ? html` <span class="pill muted">Draft</span>` : "";
const tags = (guide: BuildGuide) => html`<div class="build-tags">${[...guide.styles.map((style) => STYLES[style]),
  guide.mode, ...guide.stages.map(({ stage }) => STAGES[stage].name)].map((tag) =>
  html`<span class="pill">${tag}</span>`)}</div>`;

/** The Builds page: the guides a pick keeps, out of `all`. */
export function buildsPage(all: BuildGuide[], pick: BuildPick, found: BuildGuide[]) {
  const classes = [...new Set(all.flatMap((guide) => guide.classes))];
  return html`<style>${raw(BUILD_STYLE)}</style><div class="card">
    <p class="muted"><a href="/guide">Guide</a></p>
    <h1>Builds</h1>
    <p>Complete plans for one way to play a class, from the first level on: stats, skills, gear, cards, where to level and
      what to farm. They give away what you'd otherwise find out yourself. Most damage and defense bonuses have a limit,
      and the builds stay within them: <a href="/guide/caps">see the limits</a>.</p>
    <form method="get" class="row">
      <select name="class" aria-label="Class" style="width: auto;">${option("", "Any class", false)}${classes.map((id) =>
        option(String(id), jobName(id), pick.classId === id))}</select>
      <select name="stage" aria-label="Stage" style="width: auto;">${option("", "Any stage", false)}${
        Object.entries(STAGES).map(([key, stage]) => option(key, stage.name, pick.stage === key))}</select>
      <select name="style" aria-label="Playstyle" style="width: auto;">${option("", "Any playstyle", false)}${
        Object.entries(STYLES).map(([key, label]) => option(key, label, pick.style === key))}</select>
      <input name="q" value="${pick.search}" placeholder="A build, item, card or skill" aria-label="Search for"
        style="flex: 1; width: auto;">
      <button type="submit">Search</button>
    </form>
  </div>
  ${found.length ? found.map((guide) => html`<a class="card character" href="/guide/builds/${guide.slug}">
      <h2>${guide.classes.map(classIcon)}${guide.name}${draftPill(guide)}</h2>
      ${tags(guide)}
      <p class="muted">Built around ${guide.focus}. ${guide.purpose}. ${guide.play} to play. Gear is ${guide.gearing.toLowerCase()}.</p>
    </a>`) : html`<div class="card"><p class="muted">No build matches. More classes are on the way.</p></div>`}`;
}

/** The monster that drops an item most in the open world, or in the rifts if no other does, and its fullest map. */
function bestDropper(item: DbItem, { database, hiddenMonster }: BuildData) {
  const inRift = (map: string) => riftState(database, map) !== null;
  const found = (item.drops ?? []).flatMap(([id, chance]) => {
    const monster = database.monster.get(id);
    if (!monster || hiddenMonster(id)) return [];
    const [map, amount] = monster.maps.find(([place]) => !inRift(place)) ?? monster.maps[0] ?? [];
    return map ? [{ monster, chance, map, rift: inRift(map), rate: chance * Math.max(amount!, 1) }] : [];
  });
  return found.sort((a, b) => Number(a.rift) - Number(b.rift) || b.rate - a.rate)[0];
}

const sourceText = ({ how, where, note, marks, zeny }: ItemRow) => [`${how}, ${where}`, marks && `${count(marks)} Marks`,
  zeny && `${count(zeny)} zeny`, note].filter(Boolean).join(", ");

/** Where an item comes from: its best monster and its first shops, crafts and quests. Empty if nothing gives it. */
export function itemOrigins(id: number, guide: BuildGuide, data: BuildData): unknown[] {
  const item = data.database.item.get(id);
  if (!item) return [];
  if (guide.given[id]) return [written(guide.given[id], data)];
  if (STARTING_KIT.includes(id)) return ["The kit you start with"];
  if (data.crafting.salvage.bases.includes(id)) return ["Any monster, with random bonuses"];
  if (MONASTERY.includes(id)) return [html`The chest in the Fallen Monastery (<a href="/guide/ventures">Ventures</a>)`];
  if (data.crafting.salvage.masterworks.includes(id)) {
    return [html`Monsters of level 45 to 64 (boots) or 65 and up (the rest): one piece of gear in ten is a <a
      href="/guide/masterworks">Masterwork</a> instead`];
  }
  const best = bestDropper(item, data);
  return [...best ? [html`${monsterLink(best.monster)} (${best.chance}%), ${mapLink(best.map, data)}`] : [],
    ...(data.itemUses.sources[id] ?? []).slice(0, 2).map(sourceText)];
}

function gearTable(guide: BuildGuide, stage: BuildStage, data: BuildData) {
  const { database } = data;
  const heads = ["Slot", "Item", "Cards", "Refine and bonuses", "Where to get it"];
  return table(heads, stage.gear.map(({ slot, item, budget, cards = [], refine, rolls = [], why, cap }) => {
      const worn = database.item.get(item)!;
      const toOpen = slotsToOpen(worn, cards);
      const amounts = [...new Set(cards)].map((card) => [card, cards.filter((other) => other === card).length]);
      return html`<tr><td>${slotName(EQUIP_BITS[slot])}</td>
        <td>${itemIcon(worn)} <strong>${itemLink(worn)}</strong>${budget
          ? html`<div class="muted">Until then: ${name(budget, data)}</div>` : ""}</td>
        <td>${amounts.length ? html`<ul>${amounts.map(([card, n]) =>
          html`<li>${n > 1 ? `${n} × ` : ""}${name(card, data)}</li>`)}</ul>` : "—"}${toOpen
          ? html`<div class="muted">Open ${toOpen} ${toOpen > 1 ? "slots" : "slot"} with Socket Shards</div>` : ""}</td>
        <td>${refine ? html`+${refine}` : ""}${rolls.length ? html`<ul>${rolls.map(([id, least]) =>
          html`<li>${optionText(database, id, least)} or better</li>`)}</ul>` : refine ? "" : "—"}</td>
        <td>${[item, ...budget ? [budget] : []].map((id, i) => html`<div${i ? raw(' class="muted"') : ""}>${
          i ? html`${database.item.get(id)?.name}: ` : ""}${itemOrigins(id, guide, data).map((origin, n) =>
            html`${n ? "; " : ""}${origin}`)}</div>`)}</td></tr>
        <tr class="why"><td colspan="5"><div>${written(why, data)}${cap
          ? html` <strong>Limit:</strong> ${written(cap, data)}` : ""}</div></td></tr>`;
    }), "build-gear");
}

/** How many kills a drop takes on average. */
const expectedKills = (chance: number) => count(Math.max(1, Math.round(100 / chance)));

function farmRow({ monster: id, map, items, tip }: FarmRoute, level: number, data: BuildData) {
  const monster: DbMonster | undefined = data.database.monster.get(id);
  if (!monster) return html`<tr><td colspan="4">monster ${id} (gone)</td></tr>`;
  const amount = monster.maps.find(([place]) => place === map)?.[1];
  const share = dropShare(level - monster.level);
  return html`<tr><td>${items.map((item, i) => html`${i ? ", " : ""}${name(item, data)}`)}</td>
    <td>${monsterLink(monster)}<div class="muted">Level ${monster.level}</div></td>
    <td>${mapLink(map, data)}<div class="muted">${amount} at a time</div></td>
    <td>${items.map((item) => {
      const chance = monster.drops.find(([drop]) => drop === item)?.[1];
      const unique = monster.rolls.some(([drop, , scripted]) => drop === item && scripted);
      return html`<div>${chance === undefined ? "No longer drops"
        : `${chance}%, about ${expectedKills(chance)} kills${share < 100 && !unique
          ? `, or ${expectedKills(chance * share / 100)} at level ${level}` : ""}`}</div>`;
    })}<div class="muted">${written(tip, data)}</div></td></tr>`;
}

function stageSection(guide: BuildGuide, stage: BuildStage, data: BuildData) {
  const { game } = data;
  const status = computeStatus(game, withSelfBuffs(game, stageBuild(game, guide, stage)));
  const { name: title, about } = STAGES[stage.stage];
  return html`<h2 id="stage">${title}: ${about}</h2>
    <p>${written(stage.intro, data)}</p>
    <h3>Gear at level ${stage.level}</h3>
    ${gearTable(guide, stage, data)}
    <p>Bonuses to look for on anything you find, best first:</p>
    <ol>${items(stage.effects, data)}</ol>
    <h3>What it adds up to</h3>
    <p>This counts the gear above with its cards and refines, each random bonus at the lowest value listed, and your own
      buffs.</p>
    ${facts([["Max HP", count(status.maxHp)], ["Max SP", count(status.maxSp)], ["ASPD", Math.floor(status.aspd)],
      ["Flee", count(status.flee)],
      ["After Skill Delay", `−${Math.round(delayCut(game, stage, status))}% on ${data.skills.skills[stage.attack]}`]])}
    ${table(["Bonus", "This gear", `Limit at level ${stage.level}`],
      stageCaps(game, guide, stage).map(({ layer, value, cap }) => html`<tr><td>${layer.label}</td>
        <td>${Math.round(value)}%${value >= cap ? html` <strong>(at the limit)</strong>` : ""}</td>
        <td>${cap}%</td></tr>`))}
    <h3>Where to level and what for</h3>
    ${table(["Level", "Where", "Goal", "You get"],
      stage.roadmap.map(({ levels: [from, to], where, goal, why, upgrade, spike }) => html`<tr><td>${from}–${to}</td>
        <td>${written(where, data)}</td>
        <td>${written(goal, data)}<div class="muted">${written(why, data)}</div></td>
        <td>${upgrade ? written(upgrade, data) : "—"}${spike
          ? html` <span class="pill up">Power spike</span>` : ""}</td></tr>`))}
    ${stage.farming.length ? html`<h3>Farming</h3>
    <p>Kills are averages before Item Find, map stars and hunting streaks, which bring them down. Except for uniques,
      drop chances also fall the further a monster's level is from yours: to 90% of normal at 4 levels apart, and down to
      half at 16 or more.</p>
    ${table(["For", "Monster", "Where", "Chance"], stage.farming.map((route) => farmRow(route, stage.level, data)))}` : ""}`;
}

/** One build guide, with the gear, roadmap and farming of the stage asked for, or its first. */
export function buildPage(guide: BuildGuide, asked: StageKey | null, data: BuildData) {
  const stage = guide.stages.find((s) => s.stage === asked) ?? guide.stages[0];
  const stats = STATS.filter((stat) => guide.statsWhy[stat]);
  return html`<style>${raw(BUILD_STYLE)}</style><div class="card guide">
    <p class="muted"><a href="/guide">Guide</a> › <a href="/guide/builds">Builds</a></p>
    <h1>${guide.classes.map(classIcon)}${guide.name}${draftPill(guide)}</h1>
    ${tags(guide)}
    ${guide.status === "draft" ? html`<p class="muted">This build is a draft: its numbers come from the game's data and
      damage formula, but nobody has played it from start to finish yet.</p>` : ""}
    <p>${written(guide.pitch, data)}</p>
    ${facts([["Classes", guide.classes.map(jobName).join(", then ")], ["Built around", guide.focus],
      ["Good for", guide.purpose], ["To play", guide.play], ["To gear", guide.gearing],
      ["Budget", guide.budget], ["Checked", guide.checked]])}
    <p><strong>Who it's for:</strong> ${written(guide.audience, data)}</p>
    <h3>Strengths</h3>${list(guide.strengths, data)}
    <h3>Weaknesses</h3>${list(guide.weaknesses, data)}

    <h2>How to play it</h2>
    <ol>${items(guide.rotation, data)}</ol>

    <h2>Stats</h2>
    ${table(["Level", ...stats.map((stat) => stat.toUpperCase()), "Points"], guide.stages.map((s) => html`<tr>
      <td>${s.level}</td>${stats.map((stat) => html`<td>${s.stats[stat] ?? 1}</td>`)}
      <td>${count(statPoints(s.stats))} of ${count(data.game.data.statPoints[s.level - 1])}</td></tr>`))}
    ${list(stats.map((stat) => `**${stat.toUpperCase()}:** ${guide.statsWhy[stat]}`), data)}
    ${list(guide.breakpoints, data)}

    <h2>Skills</h2>
    <p>In the order to learn them. Quests give a few points more, so you may be ahead of the job levels here.</p>
    ${guide.classes.map((job) => html`<h3>${jobName(job)}</h3>
      ${table(["Skill", "Level", "By job level", "Why"], skillSteps(guide).filter((step) => step.job === job)
        .map(({ skill, to, jobLevel, why }) => html`<tr><td>${written(`{skill:${skill}}`, data)}</td><td>${to}</td>
          <td>${jobLevel}</td><td>${written(why, data)}</td></tr>`))}`)}
    <p><strong>Skipped:</strong> ${written(guide.skipped, data)}</p>
    <h3>Skills from gear</h3>${list(guide.granted, data)}
  </div>
  <div class="card guide">
    <nav class="tabs" aria-label="Stage">${guide.stages.map(({ stage: key }) => html`<a
      href="/guide/builds/${guide.slug}?stage=${key}#stage"${key === stage.stage
        ? raw(' class="here" aria-current="page"') : ""}>${STAGES[key].name}</a>`)}</nav>
    ${stageSection(guide, stage, data)}
  </div>
  <div class="card guide">
    <h2>Potions and other supplies</h2>${list(guide.consumables, data)}
    <h2>Account progress that helps</h2>${list(guide.progress, data)}
    <h2>Playing as a pair</h2><p>${written(guide.duo, data)}</p>
  </div>`;
}

const JOB_GUNSLINGER = 24;
/** The classes besides the third and fourth ones that put as many points into a stat as those. The expanded Super
 * Novice does too, but its name in the job list is the ordinary one's. */
const RAISED = [4215, 4211, 4212, 4239, 4240, 4218];

/** The limits page: the most each kind of bonus counts for, by level. */
export function capsPage({ game, skills }: BuildData) {
  const caps = BANDS.map(({ minLevel }) => capsFor(minLevel));
  const { statCap: base } = skills.jobs[JOB_GUNSLINGER], { statCap: raised } = skills.jobs[RAISED[0]];
  return html`<div class="card guide">
    <p class="muted"><a href="/guide">Guide</a> › <a href="/guide/builds">Builds</a></p>
    <h1>Limits</h1>
    <p>Most kinds of damage and defense bonus from gear and cards stop counting at a limit. Some limits rise as you level.
      What goes over one is wasted, so spread your bonuses across kinds. Your character's Build check shows how close you are.</p>
    <h2>Bonuses from gear and cards</h2>
    ${table(["From level", ...BANDS.map(({ minLevel }) => minLevel)], LAYERS.map(({ key, label }) => html`<tr>
      <td>${label}</td>${caps.map((cap) => html`<td>${cap[key]}%</td>`)}</tr>`))}
    <h2>Everything else</h2>
    <ul>
      <li><strong>Account bonuses</strong> (mastery, albums, Ascendancy and so on): ${ACCOUNT_CAP}% damage and
        ${ACCOUNT_CAP}% survival (Max HP and damage taken together). Rebirth's Max HP and Ascendancy keystones count on
        top: see <a href="/guide/lasting">Lasting bonuses</a>.</li>
      <li><strong>Stats you put points into:</strong> ${base} for most classes, and ${raised} for third and fourth classes
        and for these: ${RAISED.map(jobName).join(", ")}, Expanded Super Novice. Gear goes on top.</li>
      <li><strong>ASPD:</strong> ${game.data.battle.max_aspd}.</li>
    </ul>
  </div>`;
}

/** A page of the Database, with the builds that use what it shows. */
export function withBuilds(view: unknown, builds: BuildGuide[] | undefined) {
  return html`${view}${builds ? html`<div class="card"><h2>Used in these builds</h2>
    <ul class="files">${builds.map(({ slug, name: title }) => html`<li><a
      href="/guide/builds/${slug}">${title}</a></li>`)}</ul></div>` : ""}`;
}
