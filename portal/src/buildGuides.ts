import { readdirSync, readFileSync } from "node:fs";
import { attackIsRanged } from "./calc/battle.ts";
import { capsFor, skillDelay } from "./calc/benchmark.ts";
import { atLevel, type Game } from "./calc/game.ts";
import { LAYERS, type Layer, layerValues } from "./calc/layers.ts";
import { type Build, computeStatus, type Slot, type Stat, STATS, type Status } from "./calc/status.ts";
import type { Database, DbItem } from "./database.ts";
import { type SkillData, statCost } from "./skills.ts";

/** The stages a guide can have, in order: the story, each area after it, and the furthest areas, from level 200 on. */
export const STAGES = { beginner: "Beginner", intermediate: "Intermediate", advanced: "Advanced", third: "Third class",
  emberfall: "Emberfall", glassfall: "Glassfall", tidefall: "Tidefall", soulfall: "Soulfall", skyfall: "Skyfall",
  forge: "Forge's Heart", endgame: "Endgame" };
export type StageKey = keyof typeof STAGES;

export const STYLES = { melee: "Melee", ranged: "Ranged", caster: "Caster", summoner: "Summoner", support: "Support",
  tank: "Tank", hybrid: "Hybrid" };
export type Style = keyof typeof STYLES;

/**
 * A guide's written fields take the guides' Markdown, plus {item:909}, {monster:1002}, {map:a1_fild03} and {skill:516}
 * for the current name of one, linked to its page if it has one.
 */
type Text = string;

/** A piece of gear with its cards, refine, re-forge step and random bonuses. */
export type Piece = {
  item: number;
  /** A card for each slot the item should have. Slots it lacks take Socket Shards. */
  cards?: number[];
  refine?: number;
  /** The gear step to re-forge it to: 1 for Emberfall, 2 for Glassfall and so on (db/gear_steps.yml). */
  step?: number;
  /** The random bonuses to look for, best first: each option and the least of it worth keeping. */
  rolls?: [option: number, least: number][];
};

/** What to wear in one slot, and why. */
export type GearRow = Piece & {
  slot: Slot;
  /** An easier item that still works. */
  budget?: number;
  /** What changes in the slot once everything is maxed. */
  best?: Partial<Piece>;
  why: Text;
  /** What a cap changed about this choice. */
  cap?: Text;
};

export type RoadStep = { levels: [number, number]; where: Text; goal: Text; why: Text; upgrade?: Text;
  /** A step after which the build is much stronger. */
  spike?: true };

/** Where to farm: a monster on a map, for some of what it drops. */
export type FarmRoute = { monster: number; map: string; items: number[]; tip: Text };

export type BuildStage = {
  stage: StageKey;
  /** The last stage it covers, when the same gear lasts for more than one. */
  through?: StageKey;
  /** What it covers, such as "Act 1". */
  covers: string;
  /** The character its gear is planned for. */
  level: number;
  jobLevel: number;
  job: number;
  /** The skill it mostly attacks with. */
  attack: number;
  /** The stats to have put points into by then. */
  stats: Partial<Record<Stat, number>>;
  /** Whether to reset the stats when the stage starts, so they may be lower than the last stage's. */
  reset?: true;
  intro: Text;
  gear: GearRow[];
  effects: Text[];
  /** What to upgrade next on the way to the maxed gear, best first. */
  upgrades?: Text[];
  roadmap: RoadStep[];
  farming: FarmRoute[];
};

export type BuildGuide = {
  slug: string;
  name: string;
  /** A draft hasn't been reviewed yet. */
  status: "draft" | "published";
  /** The day it was last checked against the game's data. */
  checked: string;
  /** The classes it goes through, first to last. */
  classes: number[];
  /** The class it's reborn as, if it is. It learns the skills of the class before it again, from nothing. */
  reborn?: number;
  /** Where its items come from that the game's data doesn't say, by item ID. */
  given: Record<string, Text>;
  styles: Style[];
  focus: string;
  purpose: string;
  mode: string;
  budget: string;
  play: string;
  gearing: string;
  pitch: Text;
  audience: Text;
  strengths: Text[];
  weaknesses: Text[];
  statsWhy: Partial<Record<Stat, Text>>;
  breakpoints: Text[];
  /** The order to learn skills in, class by class: each to a level, with why. */
  skillOrder: { job: number; skill: number; to: number; why: Text }[];
  skipped: Text;
  rotation: Text[];
  granted: Text[];
  consumables: Text[];
  progress: Text[];
  duo: Text;
  stages: BuildStage[];
};

/** A stage's name, such as "Emberfall to Tidefall" for one that covers several. */
export const stageName = ({ stage, through }: Pick<BuildStage, "stage" | "through">) =>
  STAGES[stage] + (through ? ` to ${STAGES[through]}` : "");

const STAGE_KEYS = Object.keys(STAGES) as StageKey[];
/** Every stage that one stage of a guide covers, in order. */
export const stagesCovered = ({ stage, through = stage }: Pick<BuildStage, "stage" | "through">) =>
  STAGE_KEYS.slice(STAGE_KEYS.indexOf(stage), STAGE_KEYS.indexOf(through) + 1);

export function loadBuildGuides(): BuildGuide[] {
  const folder = new URL("./builds/", import.meta.url);
  return readdirSync(folder).filter((file) => file.endsWith(".json"))
    .map((file) => ({ slug: file.slice(0, -5), ...JSON.parse(readFileSync(new URL(file, folder), "utf8")) }));
}

const REFERENCE = /\{(item|monster|map|skill):(\w+)\}/g;
export type Reference = { kind: "item" | "monster" | "map" | "skill"; id: string };

/** Every string in a guide. */
function* texts(value: unknown): Generator<string> {
  if (typeof value === "string") yield value;
  else if (value && typeof value === "object") for (const inner of Object.values(value)) yield* texts(inner);
}

/** Everything a guide names in its fields, and in its texts or only some of them. */
export function references(guide: BuildGuide, written: unknown = guide): Reference[] {
  const found = new Map<string, Reference>();
  const add = (kind: Reference["kind"], id: string | number) => found.set(`${kind}:${id}`, { kind, id: String(id) });
  for (const text of texts(written)) {
    for (const [, kind, id] of text.matchAll(REFERENCE)) add(kind as Reference["kind"], id);
  }
  for (const { skill } of guide.skillOrder) add("skill", skill);
  for (const { gear, farming } of guide.stages) {
    for (const { item, budget, cards = [], best } of gear) {
      for (const id of [item, budget, ...cards, best?.item, ...best?.cards ?? []]) if (id) add("item", id);
    }
    for (const { monster, map, items } of farming) {
      add("monster", monster);
      add("map", map);
      for (const id of items) add("item", id);
    }
  }
  return [...found.values()];
}

/** The name of something a guide refers to, and its page; undefined if it's gone from the game's data. */
export function resolve(reference: Reference, database: Database, skills: SkillData):
  { name: string; href?: string } | undefined {
  const { kind, id } = reference;
  if (kind === "skill") return skills.skills[id] ? { name: skills.skills[id] } : undefined;
  const entry = kind === "item" ? database.item.get(Number(id)) : kind === "monster" ? database.monster.get(Number(id))
    : database.place.get(id);
  return entry && { name: entry.name, href: `/database/${kind}s/${id}` };
}

/** A guide's text as Markdown, with a link in place of each reference. */
export function linkReferences(text: string, database: Database, skills: SkillData) {
  return text.replace(REFERENCE, (_, kind, id) => {
    const found = resolve({ kind, id }, database, skills);
    if (!found) return `${kind} ${id} (gone)`;
    return found.href ? `[${found.name}](${found.href})` : found.name;
  });
}

export type BuildPick = { classId: number | null; stage: StageKey | null; style: Style | null; search: string };

/** The guides a pick keeps. A search looks at their names and at what they name. */
export function pickBuilds(guides: BuildGuide[], pick: BuildPick, database: Database, skills: SkillData) {
  const wanted = pick.search.toLowerCase();
  return guides.filter((guide) => (pick.classId === null || guide.classes.includes(pick.classId))
    && (!pick.stage || guide.stages.some((stage) => stagesCovered(stage).includes(pick.stage!)))
    && (!pick.style || guide.styles.includes(pick.style))
    && (!wanted || [guide.name, guide.focus, ...references(guide).map((r) => resolve(r, database, skills)?.name ?? "")]
      .some((name) => name.toLowerCase().includes(wanted))));
}

/** The guides that use each item, monster and map, by its page. What only the reasons name may be there to avoid. */
export function buildMentions(guides: BuildGuide[], database: Database, skills: SkillData) {
  const mentions = new Map<string, BuildGuide[]>();
  const used = (guide: BuildGuide) => references(guide, [guide.consumables, guide.stages.map(({ roadmap }) =>
    roadmap.map(({ where, goal, upgrade }) => [where, goal, upgrade]))]);
  for (const guide of guides) for (const reference of used(guide)) {
    const href = resolve(reference, database, skills)?.href;
    if (href) mentions.set(href, [...mentions.get(href) ?? [], guide]);
  }
  return mentions;
}

/** The classes whose skills a character of the guide has as `job`: the ones so far, less the one rebirth takes back. */
export function learnedClasses({ classes, reborn }: BuildGuide, job: number) {
  const soFar = classes.slice(0, classes.indexOf(job) + 1);
  return reborn && soFar.includes(reborn) ? soFar.filter((_, i) => classes[i + 1] !== reborn) : soFar;
}

/** The skill order with the skill points each step takes, and the job level it's done by at a point a level. */
export function skillSteps(guide: BuildGuide) {
  const levels = new Map<number, number>(), spent = new Map<number, number>();
  return guide.skillOrder.map((step) => {
    if (step.job === guide.reborn && !spent.has(step.job)) {
      const kept = learnedClasses(guide, step.job);
      for (const { job, skill } of guide.skillOrder) if (!kept.includes(job)) levels.delete(skill);
    }
    const from = levels.get(step.skill) ?? 0;
    levels.set(step.skill, step.to);
    spent.set(step.job, (spent.get(step.job) ?? 0) + step.to - from);
    return { ...step, from, jobLevel: spent.get(step.job)! + 1 };
  });
}

/** The level each skill has at a stage, by skill ID: the skill order as far as its job level goes. */
export function stageSkills(guide: BuildGuide, { job, jobLevel }: BuildStage) {
  const learned = learnedClasses(guide, job);
  const skills = new Map<number, number>();
  for (const step of skillSteps(guide)) {
    if (!learned.includes(step.job)) continue;
    const short = step.job === job ? Math.max(0, step.jobLevel - jobLevel) : 0;
    if (step.to - short > step.from) skills.set(step.skill, step.to - short);
  }
  return skills;
}

/** A stage with every slot's gear maxed. */
export const maxed = (stage: BuildStage): BuildStage =>
  ({ ...stage, gear: stage.gear.map(({ best, ...row }) => ({ ...row, ...best })) });

/** A stage's character for the calculator, with the least of each random bonus the guide asks for. */
export function stageBuild(game: Game, guide: BuildGuide, stage: BuildStage): Build {
  const { job, level, jobLevel, stats, gear } = stage;
  return { job, baseLevel: level, jobLevel,
    stats: Object.fromEntries(STATS.map((stat, i) => [stat, stats[stat] ?? (i < 6 ? 1 : 0)])) as Build["stats"],
    skills: Object.fromEntries([...stageSkills(guide, stage)].map(([id, lv]) => [game.skills.get(id)!.name, lv])),
    equipment: gear.map(({ slot, item, cards = [], refine = 0, step, rolls = [] }) =>
      ({ slot, item, cards, refine, step, options: rolls.map(([id, value]) => ({ id, value })) })) };
}

/** How much of its main attack's After Skill Delay a stage's character cuts, in %. Nothing for an attack without one. */
export function delayCut(game: Game, { attack }: BuildStage, status: Status) {
  const data = game.skills.get(attack)!, full = atLevel(data.delay, 10, 0);
  return full ? 100 - 100 * skillDelay(data, 10, status) / full : undefined;
}

export type CapRow = { layer: Layer; value: number; cap: number };

/** What a stage's gear and cards add up to in each damage and reduction layer they touch, and the cap at its level. */
export function stageCaps(game: Game, guide: BuildGuide, stage: BuildStage): CapRow[] {
  const status = computeStatus(game, stageBuild(game, guide, stage));
  // By the main attack: one can count as melee with a gun in hand.
  const ranged = attackIsRanged(game, status, game.skills.get(stage.attack)!.name);
  const values: Record<string, number> = { ...layerValues(status),
    range: status.bonuses.get(ranged ? "bLongAtkRate" : "bShortAtkRate") };
  const caps = capsFor(stage.level);
  return LAYERS.map((layer) => ({ layer, value: values[layer.key] ?? 0, cap: caps[layer.key] }))
    .filter(({ value }) => value > 0);
}

/** The status points a stage's stats cost. Traits have points of their own. */
export function statPoints(stats: BuildStage["stats"]) {
  return STATS.slice(0, 6).reduce((sum, stat) =>
    sum + Array.from({ length: (stats[stat] ?? 1) - 1 }, (_, i) => statCost(i + 1)).reduce((a, b) => a + b, 0), 0);
}

/** The status points rebirth gives (npc/custom/rebirth.txt). */
const REBORN_POINTS = 100;

/** The status points a stage's character has to spend. */
export const pointsAt = (game: Game, { classes, reborn }: BuildGuide, { level, job }: BuildStage) =>
  game.data.statPoints[level - 1] + (reborn && classes.indexOf(job) >= classes.indexOf(reborn) ? REBORN_POINTS : 0);

/** How many more card slots than it comes with an item needs for its cards. */
export const slotsToOpen = (item: DbItem, cards: number[] = []) => Math.max(0, cards.length - (item.slots ?? 0));
