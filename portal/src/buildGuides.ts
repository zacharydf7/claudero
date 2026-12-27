import { readdirSync, readFileSync } from "node:fs";
import { attackIsRanged } from "./calc/battle.ts";
import { capsFor, skillDelay } from "./calc/benchmark.ts";
import { atLevel, type Game } from "./calc/game.ts";
import { LAYERS, type Layer, layerValues } from "./calc/layers.ts";
import { type Build, computeStatus, type Slot, type Stat, STATS, type Status } from "./calc/status.ts";
import type { Database, DbItem } from "./database.ts";
import { type SkillData, statCost } from "./skills.ts";

/** The stages every guide is written in, each tied to the acts it covers. */
export const STAGES = {
  beginner: { name: "Beginner", about: "Act 1" },
  intermediate: { name: "Intermediate", about: "Acts 2 and 3" },
  advanced: { name: "Advanced", about: "Acts 4 and 5" },
  endgame: { name: "Endgame", about: "Emberfall and later" },
};
export type StageKey = keyof typeof STAGES;

export const STYLES = { melee: "Melee", ranged: "Ranged", caster: "Caster", summoner: "Summoner", support: "Support",
  tank: "Tank", hybrid: "Hybrid" };
export type Style = keyof typeof STYLES;

/**
 * A guide's written fields take the guides' Markdown, plus {item:909}, {monster:1002}, {map:a1_fild03} and {skill:516}
 * for the current name of one, linked to its page if it has one.
 */
type Text = string;

/** What to wear in one slot, and why. */
export type GearRow = {
  slot: Slot;
  item: number;
  /** An easier item that still works. */
  budget?: number;
  /** A card for each slot the item should have. Slots it lacks take Socket Shards. */
  cards?: number[];
  refine?: number;
  /** The random bonuses to look for, best first: each option and the least of it worth keeping. */
  rolls?: [option: number, least: number][];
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
  /** The character its gear is planned for. */
  level: number;
  jobLevel: number;
  job: number;
  /** The skill it mostly attacks with. */
  attack: number;
  /** The stats to have put points into by then. */
  stats: Partial<Record<Stat, number>>;
  intro: Text;
  gear: GearRow[];
  effects: Text[];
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
    for (const { item, budget, cards = [] } of gear) [item, budget, ...cards].forEach((id) => id && add("item", id));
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
    && (!pick.stage || guide.stages.some(({ stage }) => stage === pick.stage))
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

/** The skill order with the skill points each step takes, and the job level it's done by at a point a level. */
export function skillSteps({ skillOrder }: BuildGuide) {
  const levels = new Map<number, number>(), spent = new Map<number, number>();
  return skillOrder.map((step) => {
    const from = levels.get(step.skill) ?? 0;
    levels.set(step.skill, step.to);
    spent.set(step.job, (spent.get(step.job) ?? 0) + step.to - from);
    return { ...step, from, jobLevel: spent.get(step.job)! + 1 };
  });
}

/** The level each skill has at a stage, by skill ID: the skill order as far as its job level goes. */
export function stageSkills(guide: BuildGuide, { job, jobLevel }: BuildStage) {
  const learned = guide.classes.slice(0, guide.classes.indexOf(job) + 1);
  const skills = new Map<number, number>();
  for (const step of skillSteps(guide)) {
    if (!learned.includes(step.job)) continue;
    const short = step.job === job ? Math.max(0, step.jobLevel - jobLevel) : 0;
    if (step.to - short > step.from) skills.set(step.skill, step.to - short);
  }
  return skills;
}

/** A stage's character for the calculator, with the least of each random bonus the guide asks for. */
export function stageBuild(game: Game, guide: BuildGuide, stage: BuildStage): Build {
  const { job, level, jobLevel, stats, gear } = stage;
  return { job, baseLevel: level, jobLevel,
    stats: Object.fromEntries(STATS.map((stat, i) => [stat, stats[stat] ?? (i < 6 ? 1 : 0)])) as Build["stats"],
    skills: Object.fromEntries([...stageSkills(guide, stage)].map(([id, lv]) => [game.skills.get(id)!.name, lv])),
    equipment: gear.map(({ slot, item, cards = [], refine = 0, rolls = [] }) =>
      ({ slot, item, cards, refine, options: rolls.map(([id, value]) => ({ id, value })) })) };
}

/** How much of its main attack's After Skill Delay a stage's character cuts, in %. */
export function delayCut(game: Game, { attack }: BuildStage, status: Status) {
  const data = game.skills.get(attack)!;
  return 100 - 100 * skillDelay(data, 10, status) / atLevel(data.delay, 10, 0);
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

/** The status points a stage's stats cost. */
export function statPoints(stats: BuildStage["stats"]) {
  return Object.values(stats).reduce((sum, value) =>
    sum + Array.from({ length: value - 1 }, (_, i) => statCost(i + 1)).reduce((a, b) => a + b, 0), 0);
}

/** The share of its drops a monster gives by how many levels it's away from the player (db/re/level_penalty.yml). */
const DROP_STEPS = [[16, 50], [13, 60], [10, 70], [7, 80], [4, 90]];
export const dropShare = (levelsAway: number) => DROP_STEPS.find(([from]) => Math.abs(levelsAway) >= from)?.[1] ?? 100;

/** How many more card slots than it comes with an item needs for its cards. */
export const slotsToOpen = (item: DbItem, cards: number[] = []) => Math.max(0, cards.length - (item.slots ?? 0));
