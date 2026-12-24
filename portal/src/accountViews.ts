import { html, raw } from "hono/html";
import { type AffixFamily, gearStepName } from "./crafting.ts";
import type { Database } from "./database.ts";
import { facts, itemIcon, itemLink } from "./databaseViews.ts";
import type { Trade } from "./items.ts";
import { jobName } from "./jobs.ts";
import { bitCount } from "./journal.ts";
import { meter } from "./journalViews.ts";
import { lookPieces, type LooksData } from "./looks.ts";
import { type LootKeepChoice, type LootKeepEntry, MAX_LOOT_KEEP, MAX_LOOT_KEEP_LEAST } from "./lootKeep.ts";
import { expNeeded, jobBonus, openTrees, type PlanStep, type SkillData, skillPlan, type SkillTree, skillTrees, statCost,
  TREE_COLUMNS } from "./skills.ts";
import { GARDEN_CHEST, GEAR_LOCKER, GEAR_LOCKER_SLOTS, growCost, LOCKER_COUNT, LOCKER_GROW, LOCKER_KINDS, LOCKER_MARKS,
  LOCKER_MOST, lockerDefaultName, nextLocker } from "./lockers.ts";
import { MAX_RESTOCK_AMOUNT, restockChoices, type RestockPurchase, restockShown } from "./restock.ts";
import type {
  AccountCharacter, ActProgress, ItemStack, Locker, RestockEntry, VentureRecord, WaystoneProgress, WebRequest,
} from "./store.ts";
import { classIcon, count, earnedStars, huntPlace, requestLog, waystoneText } from "./views.ts";

/** What the account has done, for the Characters page: each part shows once there's something in it. */
export type AccountProgress = {
  acts: ActProgress[];
  ventures: VentureRecord[];
  /** How many Ventures there are, and how many stars they have in all. */
  ventureCount: number;
  starCount: number;
  waystones: WaystoneProgress;
  marks: number;
  playMinutes: number;
};

/** A length of time as days, hours and minutes, such as "2d 5h 12m", like the game's @playtime. */
function playLength(minutes: number) {
  return `${minutes >= 1440 ? `${Math.floor(minutes / 1440)}d ` : ""}${minutes >= 60
    ? `${Math.floor(minutes / 60) % 24}h ` : ""}${minutes % 60}m`;
}

/** Fortune charges gained a day and the most an account banks (F_Fortune in npc/custom/fortune.txt). */
const FORTUNE_DAILY = 6;
const FORTUNE_MOST = 42;

/** The account's Fortune charges at `now`, with those gained since the game last counted them. */
export function fortuneCharges({ charges, day }: WaystoneProgress["fortune"], now: number): number {
  if (!day) return FORTUNE_DAILY;
  const days = Math.max(0, Math.floor(now / 86_400_000) - day);
  return days ? Math.min(FORTUNE_MOST, charges + FORTUNE_DAILY * days) : charges;
}

function progressCard(progress: AccountProgress, database: Database, now: number) {
  const acts = progress.acts.flatMap((p) => {
    const act = database.acts.find((a) => a.act === p.act);
    if (!act) return [];
    const found = act.areas.filter((_, i) => p.reached & (1 << i)).map(([, name]) => name);
    return [html`<li><strong>Act ${p.act}:</strong> ${found.length} of ${act.areas.length} areas found,
      ${bitCount(p.waypoints)} of ${act.waypoints.length} waypoints.
      <span class="muted">${found.join(", ")}</span></li>`];
  });
  const stars = progress.ventures.reduce((sum, record) => sum + bitCount(earnedStars(record)), 0);
  const cleared = progress.ventures.filter((record) => record.clears).length;
  const parts = [...acts,
    stars ? html`<li><strong><a href="/adventures">Ventures</a>:</strong> ${stars} of ${progress.starCount}
      stars, ${cleared} of ${progress.ventureCount} cleared.</li>` : "",
    progress.waystones.bestTier ? html`<li><strong>Waystones:</strong> ${waystoneText(progress.waystones)}.</li>
      <li><strong>Fortune charges:</strong> ${fortuneCharges(progress.waystones.fortune, now)} of
      ${FORTUNE_MOST}${progress.waystones.fortune.saved ? ", saved for later" : ""}. <span class="muted">You gain
      ${FORTUNE_DAILY} a day. Each one doubles a Waystone chest's finds and adds a cache you choose: a weapon, armor, an
      accessory, a charm, a card from the run's monsters or four rarer shards.</span></li>` : "",
    progress.marks ? html`<li><strong>Marks:</strong> ${count(progress.marks)}.</li>` : "",
    progress.playMinutes ? html`<li><strong>Time played:</strong> ${playLength(progress.playMinutes)}.
      <span class="muted">Counts active time since launch on Dec 9, 2026 (estimated through Dec 13),
      deleted characters' time included.</span></li>`
      : ""].filter(Boolean);
  return parts.length ? html`<div class="card"><h2>Your account</h2><ul class="progress">${parts}</ul></div>` : "";
}

// card0 values that mark an item whose card fields hold something other than cards: a forged weapon, a made item and
// a pet egg (rAthena's CARD0_FORGE, CARD0_CREATE and CARD0_PET).
const PET_EGG = 0x0100;
const NOT_CARDS = [0x00ff, 0x00fe, PET_EGG];

// Equipment slots in the equipment window's order, by rAthena's EQP_ bit.
const SLOTS: [number, string][] = [
  [0x100, "Upper headgear"], [0x200, "Middle headgear"], [0x1, "Lower headgear"], [0x10, "Body"], [0x2, "Weapon"],
  [0x20, "Shield"], [0x4, "Garment"], [0x40, "Footgear"], [0x80, "Accessory"], [0x8, "Accessory"],
  [0x8000, "Ammunition"], [0x400, "Costume upper headgear"], [0x800, "Costume middle headgear"],
  [0x1000, "Costume lower headgear"], [0x2000, "Costume garment"], [0x10000, "Shadow armor"],
  [0x20000, "Shadow weapon"], [0x40000, "Shadow shield"], [0x80000, "Shadow footgear"],
  [0x100000, "Shadow accessory"], [0x200000, "Shadow accessory"],
];
const BOTH_HANDS = 0x22;

/** The cards in a stack's slots. */
export function slotCards(stack: ItemStack) {
  return NOT_CARDS.includes(stack.cards[0]) ? [] : stack.cards.filter((card) => card > 0);
}

/** A random option as the game words it, such as "MaxHP +5%", or with a range for `value`, "MaxHP +5-8%". */
export function optionText(database: Database, id: number, value: number | string) {
  const text = database.options[id];
  return text ? text.replace("%d", String(value)).replaceAll("%%", "%") : `Bonus ${id}: ${value}`;
}

/** A bonus as the game words it, with n for its value, such as "Cart Cannon damage +n%". */
const lootKeepName = (database: Database, option: number) => optionText(database, option, "n");

/** Every bonus in bonuses.txt's families, which is every bonus gear can have, by name, for the Loot filter keep list
 * card's search box. Two bonuses can share a name, like a race's and an element's "ATK +n% against Undead monster", so
 * a shared name gets its family's after it. */
export function lootKeepChoices(database: Database, families: AffixFamily[]): LootKeepChoice[] {
  const named = families.flatMap((family) => family.options.map((option) =>
    ({ option, name: lootKeepName(database, option), family: family.name.replace(/ \([^)]*\)$/, "") })));
  const uses = new Map<string, number>();
  for (const { name } of named) uses.set(name, (uses.get(name) ?? 0) + 1);
  return named.map(({ option, name, family }) => ({ option, name: uses.get(name)! > 1 ? `${name} (${family})` : name }))
    .sort((a, b) => a.name.localeCompare(b.name));
}

/** The stacks the game shows: it keeps a hatched pet's egg, marked broken, out of sight. */
function shown(stacks: ItemStack[]) {
  return stacks.filter((stack) => !(stack.broken && stack.cards[0] === PET_EGG));
}

/** The slots an equipped item covers, such as "Both hands" or "Upper headgear and middle headgear". */
export function slotName(equip: number) {
  if ((equip & BOTH_HANDS) === BOTH_HANDS) return "Both hands";
  const names = SLOTS.filter(([bit]) => equip & bit).map(([, name], i) => (i ? name.toLowerCase() : name));
  return names.join(" and ") || "Equipped";
}

export const slotOrder = (equip: number) => SLOTS.findIndex(([bit]) => equip & bit);

/** An item's icon cell. */
export function stackIcon(database: Database, stack: ItemStack) {
  const item = database.item.get(stack.itemId);
  return html`<td class="pic">${item ? itemIcon(item) : ""}</td>`;
}

/** An item with its refine, the band it was re-forged to, cards, random options and state. */
export function stackCell(database: Database, stack: ItemStack) {
  const item = database.item.get(stack.itemId);
  const name = item ? itemLink(item) : `Item ${stack.itemId}`;
  const cards = slotCards(stack).map((id) => database.item.get(id));
  const withCards = cards.length ? html` <span class="muted">with ${cards.map((card, i) =>
    html`${i ? ", " : ""}${card ? itemLink(card) : "a card"}`)}</span>` : "";
  const state = html`${stack.identified ? "" : html` <span class="muted">(unidentified)</span>`}${stack.broken
    ? html` <span class="down">(broken)</span>` : ""}`;
  const options = stack.options.length ? html`<ul class="options">${stack.options.map(([id, value]) =>
    html`<li>${optionText(database, id, value)}</li>`)}</ul>` : "";
  return html`${stack.refine ? `+${stack.refine} ` : ""}${name}${stack.step ? ` (${gearStepName(stack.step)})`
    : ""}${withCards}${state}${options}`;
}

const byName = (database: Database) => (a: ItemStack, b: ItemStack) =>
  (database.item.get(a.itemId)?.name ?? "").localeCompare(database.item.get(b.itemId)?.name ?? "");

function stackTable(database: Database, stacks: ItemStack[]) {
  return html`<table class="data"><thead><tr><th></th><th>Item</th><th>Amount</th></tr></thead><tbody>
    ${[...stacks].sort(byName(database)).map((stack) => html`<tr>${stackIcon(database, stack)}
      <td>${stackCell(database, stack)}</td><td>${count(stack.amount)}</td></tr>`)}
  </tbody></table>`;
}

function accountTabs(here: "characters" | "storage") {
  const tab = (href: string, label: string, name: typeof here) =>
    html`<a href="${href}"${name === here ? html` class="here" aria-current="page"` : ""}>${label}</a>`;
  return html`<nav class="tabs" aria-label="Account">${tab("/characters", "Characters", "characters")}${tab("/storage",
    "Storage", "storage")}<a href="/bonuses">Bonuses</a></nav>`;
}

function where(database: Database, map: string) {
  const place = database.place.get(map);
  return place ? huntPlace(place) : database.mapNames[map] ?? map;
}

/** Where a character's feet are in its picture, which is 140 by 175 pixels: room for a Peco below them and the
 * tallest headgear above. */
const FEET_X = 70;
const FEET_Y = 150;

/** A character drawn as on the character select screen, or nothing if the site has no picture of its class. Screen
 * readers skip it, since the name beside it says whose it is. */
export function lookPicture(looks: LooksData, character: AccountCharacter) {
  const pieces = lookPieces(looks, character.classId, character.look);
  return pieces.length ? html`<div class="look" aria-hidden="true">${pieces.map((piece) =>
    html`<img src="${piece.src}" alt="" style="left: ${FEET_X + piece.left}px; top: ${FEET_Y + piece.top}px">`)}
  </div>` : "";
}

/** How far the character is through its base and job levels, as the game's percent with a bar under each; nothing
 * for a level that's its class's highest. */
function expMeters(data: SkillData, character: AccountCharacter) {
  const rows: [string, number, number | null][] = [
    ["Base", character.baseExp, expNeeded(data, character.classId, "baseExp", character.baseLevel)],
    ["Job", character.jobExp, expNeeded(data, character.classId, "jobExp", character.jobLevel)]];
  return rows.map(([name, exp, needed]) => {
    if (needed === null) return "";
    const label = `${name} EXP ${(Math.floor(exp * 1000 / needed) / 10).toFixed(1)}%`;
    return html`<div class="muted"><span aria-hidden="true">${label}</span>${meter(exp, needed, label)}</div>`;
  });
}

/** The account's characters, each linking to its own page, and what the account has done. */
export function charactersPage(characters: AccountCharacter[], progress: AccountProgress, database: Database,
  looks: LooksData, skills: SkillData, now: number) {
  return html`<div class="card">
    ${accountTabs("characters")}
    <p class="lead">Your account's characters as the game last saved them. The game saves an online character every few
      minutes.</p>
  </div>
  ${characters.length ? html`<div class="grid">${characters.map((c) => html`<a class="card character"
    href="/characters/${c.charId}">
    <h2>${classIcon(c.classId)}${c.name}${c.online ? html` <span class="pill up">Online</span>` : ""}</h2>
    ${lookPicture(looks, c)}
    <p class="muted">${jobName(c.classId)}, level ${c.baseLevel}/${c.jobLevel}${c.power === null ? ""
      : html`<br>Power ${c.power}`}<br>${where(database, c.map)}<br>${count(c.zeny)} zeny${c.playMinutes
      ? html`<br>${playLength(c.playMinutes)} played` : ""}</p>
    ${expMeters(skills, c)}
  </a>`)}</div>` : html`<div class="card"><p>This account has no characters yet.</p></div>`}
  ${progressCard(progress, database, now)}`;
}

/** The stats and then the traits, as F_WebStatUp numbers them (npc/custom/jobmaster.txt). */
export const STAT_NAMES = ["STR", "AGI", "VIT", "INT", "DEX", "LUK", "POW", "STA", "WIS", "SPL", "CON", "CRT"];
const TRAITS_FROM = 6;

/** The stat raises a Raise button offers. */
export const STAT_STEPS = [1, 10];

const raiseForm = (character: AccountCharacter, stat: number) => html`<form method="post"
  action="/characters/${character.charId}/stat" class="raise"><input type="hidden" name="stat" value="${stat}">${
  STAT_STEPS.map((step) => html`<button type="submit" name="amount" value="${step}"
    aria-label="Raise ${STAT_NAMES[stat]} by ${step}">+${step}</button>`)}</form>`;

/** A fourth class's traits and the trait points left, a point each. */
function traitsTable(character: AccountCharacter, cap: number) {
  if (!character.traitPoints && character.traits.every((value) => !value)) return "";
  return html`<h3>Traits</h3>
    <table class="data"><thead><tr><th>Trait</th><th>Base</th><th></th></tr></thead><tbody>${character.traits.map(
      (value, i) => html`<tr><td>${STAT_NAMES[TRAITS_FROM + i]}</td><td>${value}</td><td>${value >= cap
        ? `Maxed at ${cap}` : character.traitPoints ? raiseForm(character, TRAITS_FROM + i) : ""}</td></tr>`)}</tbody>
    </table>
    <p>${count(character.traitPoints)} trait point${character.traitPoints === 1 ? "" : "s"} left to spend.</p>`;
}

/** Each stat with the job level's bonus to it and what raising it costs, and the status points left. */
function statsCard(character: AccountCharacter, data: SkillData) {
  const bonus = jobBonus(data, character.classId, character.jobLevel);
  const cap = data.jobs[character.classId]?.statCap;
  // The game raises a stat as far as the points and the cap allow, so a step needs only the first point affordable.
  const raise = (value: number, i: number) => value < (cap ?? 0) && character.statusPoints >= statCost(value)
    ? raiseForm(character, i) : "";
  return html`<div class="card">
    <h2>Stats</h2>
    <table class="data"><thead><tr><th>Stat</th><th>Base</th><th>Job bonus</th><th>To raise by 1</th><th></th></tr>
      </thead><tbody>${character.stats.map((value, i) => html`<tr><td>${STAT_NAMES[i]}</td><td>${value}</td>
        <td>${bonus[i] ? `+${bonus[i]}` : ""}</td><td>${cap !== undefined && value >= cap ? `Maxed at ${cap}`
          : `${statCost(value)} status points`}</td><td>${raise(value, i)}</td></tr>`)}</tbody></table>
    <p>${count(character.statusPoints)} status point${character.statusPoints === 1 ? "" : "s"} left to spend.</p>
    ${traitsTable(character, data.traitCap)}
    <p class="muted">The job bonus is what job level ${character.jobLevel} adds. Gear and card bonuses aren't shown:
      the game works them out only while the character is online.</p>
  </div>`;
}

/** A tree's skills where the game's skill window puts them, each with its icon and level. While the character has
 * skill points, each skill below its highest level links to learning it with what it needs, which says why not when
 * the game wouldn't let it; a skill it can't learn yet is faded. */
function treeGrid(character: AccountCharacter, data: SkillData, learned: Map<number, number>, tree: SkillTree) {
  const cells = data.cells[tree.classId] ?? {};
  return html`<div class="skill-grid">${tree.skills.map((skill) => {
    // A skill skilltree.json doesn't place yet goes in the grid's next free cell.
    const cell = cells[skill.id];
    const place = cell === undefined ? ""
      : `grid-row: ${Math.floor(cell / TREE_COLUMNS) + 1}; grid-column: ${cell % TREE_COLUMNS + 1}`;
    const plan = skill.level < skill.max ? skillPlan(data, character, learned, skill.id, skill.level + 1)
      : { error: "Learned to its highest level." };
    const kind = `skill-node${skill.level ? " learned" : ""}${skill.level === skill.max ? " full" : ""}${
      "steps" in plan ? "" : " locked"}`;
    const why = "error" in plan ? plan.error : skill.missing.length ? `Needs ${skill.missing.join(", ")}` : "";
    const content = html`<img src="/img/skill/${skill.id}.png" alt="" width="24" height="24">
      <span>${skill.name}</span><span class="skill-level">${skill.level} / ${skill.max}</span>`;
    return character.skillPoints && skill.level < skill.max
      ? html`<a class="${kind}" style="${place}" href="/characters/${character.charId}/learn?skill=${skill.id}"
        title="${why}">${content}</a>`
      : html`<div class="${kind}" style="${place}" title="${why}">${content}</div>`;
  })}</div>`;
}

/** The character's skills, a tab for each skill tree (`view`, the tree's place from 0) and one for a list (`view`
 * "list") with a button by each skill that raises it when it can be, and the skill points left. A tree's tab opens
 * at first: the last one points can go to. */
function skillsCard(character: AccountCharacter, data: SkillData, learned: Map<number, number>, view?: string) {
  const { trees, other } = skillTrees(data, character, learned);
  const { open, needed } = openTrees(data, character, learned);
  const shown = view === "list" ? "list" : trees[Number(view)] ? Number(view) : Math.max(0, open - 1);
  const tab = (key: number | "list", label: string) => html`<a
    href="/characters/${character.charId}?skills=${key}#skills"${key === shown
      ? html` class="here" aria-current="page"` : ""}>${label}</a>`;
  type Row = { id: number; name: string; level: number; max?: number; missing?: string[]; raisable?: boolean };
  const action = (skill: Row) => skill.raisable
    ? html`<form method="post" action="/characters/${character.charId}/skill" class="raise">
      <input type="hidden" name="skill" value="${skill.id}"><button type="submit"
        aria-label="Raise ${skill.name} by 1">+1</button></form>`
    : !skill.level && skill.missing?.length ? `Needs ${skill.missing.join(", ")}` : "";
  const table = (skills: Row[]) => html`<table class="data"><thead><tr><th>Skill</th><th>Level</th><th></th></tr>
    </thead><tbody>${skills.map((skill) => html`<tr${skill.level ? "" : raw(' class="muted"')}><td>${skill.name}</td>
      <td>${skill.level}${skill.max ? ` of ${skill.max}` : ""}</td><td>${action(skill)}</td></tr>`)}</tbody></table>`;
  const earlier = trees.slice(0, open).map((tree) => jobName(tree.classId)).join(" and ");
  return html`<div class="card" id="skills">
    <h2>Skills</h2>
    <p>${count(character.skillPoints)} skill point${character.skillPoints === 1 ? "" : "s"} left to spend.</p>
    ${needed && character.skillPoints ? html`<p class="muted">As in game, the next ${count(needed)}
      point${needed === 1 ? "" : "s"} can go only to ${earlier} skills, and the other trees open after that.</p>` : ""}
    <nav class="tabs" aria-label="Skill trees">${trees.map((tree, i) => tab(i, jobName(tree.classId)))}${tab("list",
      "List")}</nav>
    ${shown === "list" ? html`${trees.map((tree) => html`<h3>${jobName(tree.classId)}</h3>${table(tree.skills)}`)}
      ${other.length ? html`<h3>Other skills</h3>${table(other)}` : ""}`
    : html`${character.skillPoints ? html`<p class="muted">Pick a skill to learn it, along with any skills it needs
        first. Picking a faded skill says why it can't be learned yet.</p>` : ""}${treeGrid(character, data, learned,
        trees[shown])}`}
  </div>`;
}

/** The page that shows which skills learning a skill to a level raises before it's sent to the game, with a link for
 * each other level the character's points reach. */
export function learnConfirmPage(character: AccountCharacter, data: SkillData, learned: Map<number, number>,
  skill: { id: number; name: string; level: number; max: number }, level: number,
  plan: { steps: PlanStep[]; points: number }) {
  const levels = [];
  for (let to = skill.level + 1; to <= skill.max; to++) {
    const reach = skillPlan(data, character, learned, skill.id, to);
    if (!("steps" in reach)) break;
    levels.push([to, reach.points]);
  }
  return html`<div class="card"><h2>Learn ${skill.name} ${level}?</h2>
    ${levels.length > 1 ? html`<nav class="tabs" aria-label="Level">${levels.map(([to, points]) => html`<a
      href="/characters/${character.charId}/learn?skill=${skill.id}&amp;level=${to}"${to === level
        ? html` class="here" aria-current="page"` : ""}>Level ${to} · ${points}
      point${points === 1 ? "" : "s"}</a>`)}</nav>` : ""}
    <table class="data"><thead><tr><th>Skill</th><th>Now</th><th>After</th></tr></thead><tbody>
      ${plan.steps.map((step) => html`<tr><td>${step.name}</td><td>${step.from}</td><td>${step.to}</td></tr>`)}
    </tbody></table>
    <p>This uses ${count(plan.points)} of ${character.name}'s ${count(character.skillPoints)} skill
      point${character.skillPoints === 1 ? "" : "s"}. The game
      raises the skills in this order${character.online ? "" : ` when ${character.name} next logs in`}.</p>
    <form method="post" action="/characters/${character.charId}/learn" class="actions">
      <input type="hidden" name="skill" value="${skill.id}"><input type="hidden" name="level" value="${level}">
      <button type="submit">Learn</button> <a href="/characters/${character.charId}#skills">Never mind</a></form>
  </div>`;
}

/** What each reset, by its number, resets. */
const RESETS = ["", "stats", "skills", "stats and skills"];

/** The Job Master's price for `character` to reset its stats (1), skills (2) or both (3). */
export function resetPrice(data: SkillData, character: AccountCharacter, pick: number) {
  return data.resetCost * character.baseLevel * (pick === 3 ? 2 : 1);
}

function resetCard(character: AccountCharacter, data: SkillData) {
  const price = resetPrice(data, character, 1);
  return html`<div class="card" id="reset">
    <h2>Reset training</h2>
    <p>Like the Job Master, this resets ${character.name}'s stats, skills or both, so the points can be spent
      again. Points from quests come back too, and quest skills and bonuses stay. A stat reset also gives back any
      trait points. At base level ${character.baseLevel}, a stat or skill reset costs ${count(price)} zeny, and
      resetting both costs ${count(2 * price)}. ${character.name} has ${count(character.zeny)} zeny.</p>
    <form method="post" action="/characters/${character.charId}/reset" class="actions">${[1, 2, 3].map((pick) =>
      html`<button type="submit" name="pick" value="${pick}">Reset ${RESETS[pick]}</button>`)}</form>
  </div>`;
}

/** The page that asks before a reset takes the character's zeny. */
export function resetConfirmPage(data: SkillData, character: AccountCharacter, pick: number) {
  return html`<div class="card"><h2>Reset ${character.name}'s ${RESETS[pick]}?</h2>
    <p>This takes ${count(resetPrice(data, character, pick))} zeny from ${character.name} and gives back every
      ${["", "status point", "skill point", "status and skill point"][pick]} it has spent, to spend again.</p>
    <form method="post" action="/characters/${character.charId}/reset" class="actions">
      <input type="hidden" name="pick" value="${pick}"><input type="hidden" name="price"
        value="${resetPrice(data, character, pick)}"><input type="hidden" name="confirm" value="1">
      <button type="submit">Reset</button> <a href="/characters/${character.charId}#reset">Never mind</a></form>
  </div>`;
}

/** "Learn Magnum Break 1 and the skills it needs", for a SkillPlan's "<skill>:<level>,..." with the skill it's for
 * last. */
function learnText(data: SkillData, arg: string) {
  const steps = arg.split(",");
  const [id, level] = steps[steps.length - 1].split(":").map(Number);
  return `Learn ${data.skills[id] ?? `Skill ${id}`} ${level}${steps.length > 1 ? " and the skills it needs" : ""}`;
}

/** The trade the character's materials crate will be for once the game applies the request that waits, 0 for none. */
export function currentCrate(saved: number, requests: WebRequest[]) {
  const waiting = requests.find((request) => request.kind === "Crate" && request.state === "pending");
  return waiting ? Number(waiting.arg) : saved;
}

/** The crafting trade a character's runs give a crate of materials for (#231), and the trades to choose from. */
export type CrateView = { trade: number; trades: Trade[] };

function crateCard(character: AccountCharacter, { trade, trades }: CrateView) {
  return html`<div class="card" id="crate">
    <h2>Materials crate</h2>
    <p class="muted">Pick what ${character.name} crafts, and the chest of every act instance, Venture and Waystone run
      they clear also holds a crate of materials for it. Later acts and higher Waystone tiers give bigger crates. The camp
      guides who take you into the instances can change it too.</p>
    <form method="post" action="/characters/${character.charId}/crate" class="row">
      <select name="trade" aria-label="Materials for">
        <option value="0">No crate</option>
        ${trades.map((entry, i) => html`<option value="${i + 1}"${trade === i + 1 ? raw(" selected") : ""}>${
          entry.name} - ${entry.for}</option>`)}
      </select>
      <button type="submit">Save</button>
    </form>
  </div>`;
}

function requestText(data: SkillData, trades: Trade[], request: WebRequest) {
  const [first, second] = request.arg.split(",").map(Number);
  return request.kind === "StatUp" ? `Raise ${STAT_NAMES[first]} by ${second}`
    : request.kind === "SkillUp" ? `Raise ${data.skills[first] ?? `Skill ${first}`} by 1`
    : request.kind === "SkillPlan" ? learnText(data, request.arg)
    : request.kind === "RestockBuy"
      ? (first ? "Turn on buying from the shops" : "Turn off buying from the shops")
    : request.kind === "LootKeep" ? lootKeepRequestText(request.arg)
    : request.kind === "Repair" ? "Repair broken gear"
    : request.kind === "Crate" ? (first ? `Get a materials crate for ${trades[first - 1].name.toLowerCase()}`
      : "Turn off the materials crate")
    : `Reset ${RESETS[first]} for ${count(second)} zeny`;
}

/** The character's broken gear with a button that repairs all of it, or nothing while none is broken. */
function repairCard(character: AccountCharacter, database: Database, broken: ItemStack[]) {
  return broken.length ? html`<div class="card" id="repair">
    <h2>Broken gear</h2>
    <p>${character.name} can't wear broken gear until it's repaired. The Artisan in every camp repairs it for free, or
      you can do it here.</p>
    ${stackTable(database, broken)}
    <form method="post" action="/characters/${character.charId}/repair" class="actions">
      <button type="submit">Repair all of it</button></form>
  </div>` : "";
}

/** The character's Restock list, with forms to change it, how many of each item `storage` holds (the stacks Restock
 * can take from), and what Restock buys from the shops and the Armory when storage lacks it
 * (`purchases`, null while that's off). */
function restockCard(character: AccountCharacter, database: Database, list: RestockEntry[], inventory: ItemStack[],
  storage: ItemStack[], purchases: RestockPurchase[] | null) {
  const stored = new Map<number, number>();
  for (const stack of storage) stored.set(stack.itemId, (stored.get(stack.itemId) ?? 0) + stack.amount);
  const action = `/characters/${character.charId}/restock`;
  const name = (itemId: number) => database.item.get(itemId)?.name ?? `Item ${itemId}`;
  const amountInput = (field: string, value: number, min: number, label: string) => html`<input type="number"
    name="${field}" value="${value}" min="${min}" max="${MAX_RESTOCK_AMOUNT}" required aria-label="${label}"
    style="width: 7em;">`;
  const choices = restockChoices(database, list, inventory, storage);
  return html`<div class="card" id="restock">
    <h2>Restock</h2>
    <p class="muted">Restock refills each item here to its amount, first from your lockers that take it, then from your
      Kafra storage. Use it in a town or camp: ask a camp Kafra, or type @restock. Quick Stash (also at camp Kafras, or
      @stash) puts away everything but equipped gear, favorites and these amounts. The In storage column
      counts your Kafra storage plus the lockers Restock can take each item from.</p>
    ${list.length ? html`<form method="post" action="${action}">
      <input type="hidden" name="do" value="save">
      <table class="data"><thead><tr><th></th><th>Item</th><th>Keep</th><th>In storage</th></tr></thead><tbody>
        ${[...list].sort((a, b) => name(a.itemId).localeCompare(name(b.itemId))).map((entry) => {
          const item = database.item.get(entry.itemId);
          return html`<tr><td class="pic">${item ? itemIcon(item) : ""}</td>
            <td>${item ? itemLink(item) : name(entry.itemId)}</td>
            <td>${amountInput(`amount-${entry.itemId}`, entry.amount, 0, `How many ${name(entry.itemId)} to keep`)}</td>
            <td>${count(stored.get(entry.itemId) ?? 0)}</td></tr>`;
        })}
      </tbody></table>
      <p class="row"><button type="submit">Save amounts</button>
        <span class="muted">Set an amount to 0 to take that item off the list.</span></p>
    </form>` : html`<p class="muted">${character.name}'s Restock list is empty.</p>`}
    ${choices.length ? html`<form method="post" action="${action}" class="row">
      <input type="hidden" name="do" value="add">
      <select name="item" aria-label="Item to add">${choices.map((item) => html`<option value="${item.id}">${
        item.name}${stored.has(item.id) ? ` (${count(stored.get(item.id)!)} in storage)` : ""}</option>`)}</select>
      ${amountInput("amount", 1, 1, "How many to keep")}
      <button type="submit">Add</button>
    </form>` : ""}
    <form method="post" action="${action}" class="checks">
      <input type="hidden" name="do" value="buy">
      <label><input type="checkbox" name="buy" value="1"${purchases ? raw(" checked") : ""}> Buy what storage lacks from
        the shops</label>
      ${buyingText(purchases)}
      <button type="submit">Save</button>
    </form>
    <form method="post" action="${action}" class="row">
      <input type="hidden" name="do" value="copy">
      <button type="submit">Copy what ${character.name} carries</button>
      <span class="muted">Replaces the list with everything that stacks in ${character.name}'s bag, as the game last
        saved it.</span>
    </form>
  </div>`;
}

/** A LootKeep request, which sends the whole keep list. */
function lootKeepRequestText(arg: string) {
  const bonuses = arg ? arg.split(",").length : 0;
  return bonuses ? `Set the loot filter keep list to ${bonuses} bonus${bonuses === 1 ? "" : "es"}`
    : "Empty the loot filter keep list";
}

/** What the Loot filter keep list card shows: the list as the game will have it, whether a change to it still waits for
 * the game, and the bonuses its search box offers (lootKeepChoices). */
export type LootKeepView = { list: LootKeepEntry[]; waiting: boolean; choices: LootKeepChoice[] };

/** The character's @lootfilter keep list (#187), with a Remove button for each bonus, and a search box to add one. */
function lootKeepCard(character: AccountCharacter, database: Database, { list, waiting, choices }: LootKeepView) {
  const action = `/characters/${character.charId}/lootkeep`;
  return html`<div class="card" id="lootkeep">
    <h2>Loot filter keep list</h2>
    <p class="muted">Area loot, @autoloot, a homunculus that gathers loot for you and clicking loot yourself all keep
      loot gear, charms, Masterworks and other gear with a bonus on this list, whatever ${character.name}'s @lootfilter
      setting for their kind says. Each bonus can have a minimum value, or 0 for any value. The list holds up to
      ${MAX_LOOT_KEEP} bonuses, and you can also change it in the game with @lootfilter's Keep list.</p>
    ${list.length ? html`<table class="data"><thead><tr><th>Bonus</th><th>Minimum</th><th></th></tr></thead><tbody>
      ${list.map((entry) => html`<tr><td>${lootKeepName(database, entry.option)}</td>
        <td>${entry.least ? count(entry.least) : "Any"}</td>
        <td><form method="post" action="${action}"><input type="hidden" name="do" value="remove">
          <button type="submit" name="option" value="${entry.option}">Remove</button></form></td></tr>`)}
    </tbody></table>` : html`<p class="muted">${character.name}'s keep list is empty.</p>`}
    ${waiting ? html`<p class="muted">This includes changes still waiting for the game.</p>` : ""}
    <form method="post" action="${action}" class="row">
      <input type="hidden" name="do" value="add">
      <input type="search" name="bonus" list="lootkeep-bonuses" placeholder="Search bonuses" required
        aria-label="Bonus to keep" style="flex: 1 1 260px;">
      <datalist id="lootkeep-bonuses">${choices.map((choice) => html`<option value="${choice.name}">`)}</datalist>
      <input type="number" name="least" value="0" min="0" max="${MAX_LOOT_KEEP_LEAST}" required
        aria-label="Minimum value" style="width: 7em;">
      <button type="submit">Add</button>
    </form>
  </div>`;
}

/** What Restock's buying from the shops does: what it buys (`purchases`), or null while it's off. */
function buyingText(purchases: RestockPurchase[] | null) {
  if (!purchases) {
    return html`<p class="muted">With this on, Restock buys what your lockers and storage lack, from any NPC shop
      that sells it or, for ammo you've unlocked, from the Armory. It spends the zeny the character carries.</p>`;
  }
  if (!purchases.length) {
    return html`<p class="muted">No shop sells anything on this list.</p>`;
  }
  const [ammo, supplies] = [purchases.filter((p) => p.armory), purchases.filter((p) => !p.armory)];
  const names = (sold: RestockPurchase[]) => sold.map(({ item, price }, i) =>
    html`${i ? ", " : ""}${item.name} (${count(price)} zeny each)`);
  return html`<p class="muted">When your lockers and storage run short, Restock buys
    ${supplies.length ? html`these from the shops: ${names(supplies)}.` : ""}
    ${ammo.length ? html`${supplies.length ? "It also buys these" : "these"} from the Armory, if you've unlocked them
      there: ${names(ammo)}. The higher your Marksman rank, the lower the price.` : ""}</p>`;
}

const KEPT = ["their name", "their scars", "the people they came with"];
const LEFT = ["the orders", "the fear", "whoever they were at the start"];
const HANDS = ["their own", "Svava's", "nobody's"];

/** What the character answered at Reforged's three strokes, for whoever became a fourth class that way. */
function reforgedText(character: AccountCharacter) {
  if (!character.strokes) return "";
  const [kept, left, hand] = [...String(character.strokes)].map((digit) => Number(digit) - 1);
  return html`<p>${character.name} lay down on an anvil in the Forge's Heart and got up again, reforged. They kept
    ${KEPT[kept]}, and left ${LEFT[left]} behind. The hand on the hammer was ${HANDS[hand]}.</p>`;
}

/**
 * A character's facts, the stat and skill changes sent to the game (`requests`), its stats, skills, equipment,
 * inventory, Restock list (`restock`, with the stacks in `storage` it can take from, and `restockBuys`, what it buys
 * from the shops, null while that's off), loot filter keep list (`lootKeep`), materials
 * crate (`crate`), Market stall (`market`, the card from marketCard) and cart, the refusal of a change just sent
 * (`error`), and the skills tab to show (`skillView`).
 */
export function characterPage(character: AccountCharacter, inventory: ItemStack[], cart: ItemStack[],
  database: Database, skills: SkillData, learned: Map<number, number>, looks: LooksData, requests: WebRequest[],
  error: string | null, restock: RestockEntry[], storage: ItemStack[], restockBuys: RestockPurchase[] | null,
  lootKeep: LootKeepView, crate: CrateView, market: unknown, skillView?: string) {
  const equipped = inventory.filter((stack) => stack.equip).sort((a, b) => slotOrder(a.equip) - slotOrder(b.equip));
  const carried = shown(inventory.filter((stack) => !stack.equip));
  return html`<div class="card">
    <p class="muted"><a href="/characters">Characters</a></p>
    ${lookPicture(looks, character)}
    <h1>${classIcon(character.classId)}${character.name}${character.online
      ? html` <span class="pill up">Online</span>` : ""}</h1>
    ${facts([["Class", jobName(character.classId)], ["Base level", character.baseLevel],
      ["Job level", character.jobLevel], ["Power", character.power ?? undefined], ["Zeny", count(character.zeny)],
      ["Where", where(database, character.map)],
      ["Time played", character.playMinutes ? playLength(character.playMinutes) : undefined],
      ["Max HP", count(character.maxHp)], ["Max SP", count(character.maxSp)]])}
    ${expMeters(skills, character)}
    ${reforgedText(character)}
    <p><a href="/characters/${character.charId}/build">Build check</a>: how hard this character hits and how much
      damage it takes, compared with its band's benchmarks.</p>
    <p class="muted">${character.playMinutes ? "Time played counts active time since launch on Dec 9, 2026, estimated "
      + "through Dec 13. " : ""}Everything here is as the game last saved it.</p>
  </div>
  ${error || requests.length ? html`<div class="card" id="requests">${error ? html`<p class="error">${error}</p>` : ""}
    ${requestLog("Sent to the game", requests, (request) => requestText(skills, crate.trades, request),
      character.online, `Waiting for ${character.name} to log in.`, `/characters/${character.charId}/cancel`)}</div>` : ""}
  ${statsCard(character, skills)}
  ${skillsCard(character, skills, learned, skillView)}
  ${resetCard(character, skills)}
  ${repairCard(character, database, shown(inventory).filter((stack) => stack.broken))}
  <div class="card">
    <h2>Equipment</h2>
    ${equipped.length ? html`<table class="data"><thead><tr><th>Slot</th><th></th><th>Item</th></tr></thead><tbody>
      ${equipped.map((stack) => html`<tr><td>${slotName(stack.equip)}</td>${stackIcon(database, stack)}
        <td>${stackCell(database, stack)}</td></tr>`)}
    </tbody></table>` : html`<p class="muted">Nothing equipped.</p>`}
  </div>
  <div class="card">
    <h2>Inventory</h2>
    ${carried.length ? stackTable(database, carried) : html`<p class="muted">The inventory is empty.</p>`}
  </div>
  ${restockCard(character, database, restock, inventory, storage, restockBuys)}
  ${lootKeepCard(character, database, lootKeep)}
  ${crateCard(character, crate)}
  ${market}
  ${shown(cart).length ? html`<div class="card"><h2>Cart</h2>${stackTable(database, shown(cart))}</div>` : ""}`;
}

/** The page that asks before the Restock card's copy replaces the character's list with `list`, again if the bag
 * `changed` since the page last showed it. */
export function restockCopyPage(character: AccountCharacter, database: Database, list: RestockEntry[],
  changed: boolean) {
  return html`<div class="card"><h2>Replace ${character.name}'s Restock list?</h2>
    ${changed ? html`<p class="error">${character.name}'s bag changed since you looked, so check the list again.</p>`
      : ""}
    <p>The list will keep these on hand, in place of what's on it now:</p>
    <ul>${list.map((entry) => html`<li>${database.item.get(entry.itemId)?.name ?? `Item ${entry.itemId}`}
      x${count(entry.amount)}</li>`)}</ul>
    <p class="muted">Quick Stash keeps these amounts in your bag, so take any loot off the list afterward.</p>
    <form method="post" action="/characters/${character.charId}/restock" class="actions">
      <input type="hidden" name="do" value="copy"><input type="hidden" name="confirm" value="1">
      <input type="hidden" name="shown" value="${restockShown(list)}">
      <button type="submit">Replace the list</button> <a href="/characters/${character.charId}#restock">Never mind</a>
    </form>
  </div>`;
}

/** What the Storage page shows. */
export interface StorageView {
  /** The tab: a storage id (0 for Kafra storage, 4 for the Gear Locker, 5 to 9 for the bought lockers and 10 for the Garden
   * Chest), or null for buying a locker. */
  tab: number | null;
  /** The tab's items, and the search that filters them. */
  stored: ItemStack[];
  search: string;
  lockers: Locker[];
  marks: number;
  characters: AccountCharacter[];
  /** The locker changes sent to the game, and whether it's applying each one now. */
  requests: WebRequest[];
  applying: (request: WebRequest) => boolean;
  /** Why the change just sent was refused. */
  error: string | null;
}

/** A locker change sent to the game, as "Add 100 slots to Potions for 1,000,000 zeny from Suyin". */
function lockerRequestText(view: StorageView, request: WebRequest) {
  const [first, ...rest] = request.arg.split(",");
  const id = Number(first);
  const name = view.lockers.find((locker) => locker.id === id)?.name ?? lockerDefaultName(id);
  if (request.kind === "LockerBuy") return `Buy ${lockerDefaultName(id)} for ${LOCKER_MARKS} Marks`;
  if (request.kind === "LockerName") return `Rename ${lockerDefaultName(id)} to "${rest.join(",")}"`;
  if (request.kind === "LockerGrow") {
    const payer = view.characters.find((ch) => ch.charId === request.charId)?.name ?? "a deleted character";
    return `Add 100 slots to ${name} for ${count(growCost(Number(rest[0])) ?? 0)} zeny from ${payer}`;
  }
  const kinds = LOCKER_KINDS.filter((_, k) => Number(rest[0]) & (1 << k));
  return `Have Quick Stash put ${kinds.length ? kinds.join(", ") : "nothing"} in ${name}`;
}

/** A locker's fill, as "120 of 200 slots used" with a meter. */
function lockerFill(used: number, slots: number) {
  const label = `${count(used)} of ${count(slots)} slots used`;
  return html`<div class="muted"><span aria-hidden="true">${label}</span>${meter(used, slots, label)}</div>`;
}

/** A bought locker's settings: its name, the kinds of item Quick Stash puts in it and its slots, each with a form that
 * sends the change to the game. */
function lockerCard(view: StorageView, locker: Locker) {
  const fields = (what: string) => html`<input type="hidden" name="locker" value="${locker.id}">
    <input type="hidden" name="do" value="${what}">`;
  const cost = growCost(locker.slots);
  return html`<div class="card" id="locker">
    <h2>${locker.name}</h2>
    ${lockerFill(view.stored.length, locker.slots)}
    <form method="post" action="/storage/locker" class="row">${fields("name")}
      <input name="name" value="${locker.name}" maxlength="20" required aria-label="Locker name" style="flex: 1; width: auto;">
      <button type="submit">Rename</button>
    </form>
    <h3>What Quick Stash puts here</h3>
    <form method="post" action="/storage/locker" class="checks">${fields("kinds")}
      ${LOCKER_KINDS.map((kind, k) => {
        // Quick Stash fills lockers in order, so an earlier locker that takes this kind gets it first, unless this one
        // already holds the item.
        const first = view.lockers.find((other) => other.id < locker.id && other.kinds & (1 << k))?.name;
        return html`<label><input type="checkbox" name="kind-${k}" value="1"${locker.kinds & (1 << k)
          ? raw(" checked") : ""}> ${kind}${first ? html` <span class="muted">(${first} gets them first, except what
          this locker already holds)</span>` : ""}</label>`;
      })}
      <p class="muted">Supplies are potions, wings, ammo and other usable items. Quick Stash keeps as many as your
        Restock list asks for and puts away the rest.</p>
      <p class="muted">Quests, recipes and trades count the items in your bought lockers too, apart from refined,
        carded, broken or random-option copies. Album card registration still needs them taken out.</p>
      <button type="submit">Save</button>
    </form>
    <h3>Slots</h3>
    ${cost === null ? html`<p class="muted">${locker.name} has ${count(LOCKER_MOST)} slots, the most a locker can have.</p>`
      : !view.characters.length ? html`<p class="muted">A character pays for more slots, so make one first.</p>`
      : html`<form method="post" action="/storage/locker" class="row">${fields("grow")}
          <input type="hidden" name="slots" value="${locker.slots}">
          <select name="char" aria-label="Who pays" style="flex: 1; width: auto; max-width: 100%;">${
            view.characters.map((ch) => html`<option value="${ch.charId}">${ch.name}
            (${count(ch.zeny)} zeny)</option>`)}</select>
          <button type="submit">Add 100 slots for ${count(cost)} zeny</button>
        </form>
        <p class="muted">${count(locker.slots)} to ${count(locker.slots + 100)} slots, paid by the character you pick.
          </p>`}
  </div>`;
}

/** The tab that buys the account's next locker for Marks. */
function buyCard(view: StorageView) {
  const next = nextLocker(view.lockers);
  if (next === null) {
    return html`<div class="card" id="buy"><p class="muted">You have all ${LOCKER_COUNT} lockers.</p></div>`;
  }
  return html`<div class="card" id="buy">
    <h2>Buy a locker</h2>
    <p>A locker holds items for all your characters, like Kafra storage, and opens at camp Kafras or with @locker. It
      starts with 100 slots, and you can add 100 at a time up to ${count(LOCKER_MOST)}: ${count(LOCKER_GROW[0])} zeny the
      first time, then ${LOCKER_GROW.slice(1, -1).map(count).join(", ")} and ${count(LOCKER_GROW.at(-1)!)}. You name it and choose what Quick Stash puts in it. You can have up to ${LOCKER_COUNT}
      lockers.</p>
    <p>Price: <strong>${LOCKER_MARKS} Marks</strong> (you have ${count(view.marks)}).</p>
    ${view.marks < LOCKER_MARKS ? html`<p class="muted">You need ${count(LOCKER_MARKS - view.marks)} more Marks.</p>`
      : html`<form method="post" action="/storage/buy"><input type="hidden" name="locker" value="${next}">
          <button type="submit">Buy ${lockerDefaultName(next)}</button></form>`}
  </div>`;
}

/** The account's storages, each a tab: Kafra storage, the Gear Locker, the bought lockers and the Garden Chest,
 * showing what in the tab matches `view.search`, plus a tab that buys another locker. */
export function storagePage(view: StorageView, database: Database) {
  const { tab, search, lockers } = view;
  const locker = lockers.find((one) => one.id === tab);
  const tabLink = (to: number | null, label: string) => {
    const query = new URLSearchParams({ ...(to !== 0 ? { tab: to === null ? "new" : String(to) } : {}),
      ...(search && to !== null ? { q: search } : {}) });
    return html`<a href="/storage${query.size ? `?${query}` : ""}"${to === tab ? html` class="here" aria-current="page"`
      : ""}>${label}</a>`;
  };
  const stacks = shown(view.stored);
  const wanted = search.trim().toLowerCase();
  const matching = wanted
    ? stacks.filter((stack) => database.item.get(stack.itemId)?.name.toLowerCase().includes(wanted)) : stacks;
  const stackCount = (n: number) => `${count(n)} ${n === 1 ? "stack" : "stacks"}`;
  const place = !tab ? "your Kafra storage" : tab === GEAR_LOCKER ? "the Gear Locker" : locker?.name ?? "this tab";
  const waiting = (request: WebRequest) => (request.charId
    ? `Waiting for ${view.characters.find((ch) => ch.charId === request.charId)?.name ?? "that character"} to log in.`
    : "Waiting for one of your characters to log in.");
  return html`<div class="card">
    <h1>Storage</h1>
    ${accountTabs("storage")}
    <nav class="tabs" aria-label="Storage">${tabLink(0, "Kafra storage")}${tabLink(GEAR_LOCKER,
      "Gear Locker")}${lockers.map((one) => tabLink(one.id, one.name))}${nextLocker(lockers) === null ? ""
      : tabLink(null, "Buy a locker")}</nav>
    ${tab === null ? "" : html`<form method="get" action="/storage" class="row">
      ${tab ? html`<input type="hidden" name="tab" value="${tab}">` : ""}
      <input name="q" value="${search}" placeholder="Part of a name" aria-label="Name" style="flex: 1; width: auto;">
      <button type="submit">Search</button>
    </form>`}
  </div>
  ${view.error || view.requests.length ? html`<div class="card" id="requests">${view.error
    ? html`<p class="error">${view.error}</p>` : ""}${requestLog("Locker changes", view.requests,
      (request) => lockerRequestText(view, request), view.applying, waiting, "/storage/cancel")}</div>` : ""}
  ${tab === null ? buyCard(view) : html`${locker && tab !== GARDEN_CHEST ? lockerCard(view, locker) : ""}<div class="card">
    ${tab === GARDEN_CHEST ? html`<p class="muted">Your <a href="/journal?tab=almanac&view=garden">garden's</a> harvests
      go here. Take them out in the greenhouse, from Fennel in the Market Square or with @locker. Quests, recipes, trades
      and Restock count them where they are.</p>
      ${lockerFill(view.stored.length, locker!.slots)}` : ""}
    ${tab === GEAR_LOCKER ? html`<p class="muted">Quick Stash puts gear here when none of your lockers takes it.</p>
      ${lockerFill(view.stored.length, GEAR_LOCKER_SLOTS)}` : ""}
    ${!stacks.length ? html`<p class="muted">${place[0].toUpperCase()}${place.slice(1)} is empty.</p>`
      : !matching.length ? html`<p class="muted">Nothing in ${place} has "${search}" in its name.</p>`
      : html`<p class="muted">${wanted
        ? `${count(matching.length)} of ${stackCount(stacks.length)} ${matching.length === 1 ? "matches" : "match"}.`
        : `${stackCount(stacks.length)}.`}</p>${stackTable(database, matching)}`}
  </div>`}`;
}
