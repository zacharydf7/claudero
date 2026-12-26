// The game data the calculator reads (game.json, written by deploy/calc/build.py from db/re and db/import), with
// lookups by ID and name.

import { readFileSync } from "node:fs";

export type ItemData = {
  id: number;
  aegis: string;
  name: string;
  type: "Weapon" | "Armor" | "Card" | "Ammo" | "Shadowgear";
  subType?: string;
  atk?: number;
  matk?: number;
  def?: number;
  weaponLevel?: number;
  armorLevel?: number;
  slots?: number;
  equipLevel?: number;
  weight?: number;
  range?: number;
  script?: string;
  /** The Aegis name of the item it was copied from, such as a unique with more card slots or a foil's card. */
  original?: string;
  locations?: string[];
  jobs?: string[];
};

/** A monster's attack skill: the % of ATK, or MATK for magic, that each hit deals, and how many land together. */
export type MonsterAttack = { skill: string; level: number; ratio: number; hits: number; magic: boolean;
  ignoreDef: boolean; critical: boolean; element: string };

export type MonsterData = {
  id: number;
  aegis: string;
  name: string;
  size: string;
  race: string;
  element: string;
  elementLevel: number;
  class: string;
  level?: number;
  hp?: number;
  atk?: number;
  matk?: number;
  def?: number;
  mdef?: number;
  res?: number;
  mres?: number;
  str?: number;
  agi?: number;
  vit?: number;
  int?: number;
  dex?: number;
  luk?: number;
  range?: number;
  attackDelay?: number;
  damageTaken?: number;
  raceGroups?: string[];
  modes?: string[];
  mvp?: boolean;
  /** Milliseconds between its Guided Attacks, swings that Flee can't dodge. */
  guidedDelay?: number;
  /** Its attack skills, for ordinary monsters on the acts' maps. */
  attacks?: MonsterAttack[];
  /** Card drops, with mob_db's rate in hundredths of a percent before the server's drop rates. */
  cards?: Array<{ item: number; rate: number }>;
};

type PerLevel<T> = T | T[];

export type SkillData = {
  id: number;
  name: string;
  description: string;
  maxLevel: number;
  type: "Weapon" | "Magic" | "Misc" | "None";
  target: string;
  hits?: PerLevel<number>;
  element?: PerLevel<string>;
  range?: PerLevel<number>;
  cast?: PerLevel<number>;
  fixedCast?: PerLevel<number>;
  delay?: PerLevel<number>;
  cooldown?: PerLevel<number>;
  damageFlags?: string[];
  flags?: string[];
  sp?: PerLevel<number>;
  /** The AP a fourth-class skill spends. */
  ap?: PerLevel<number>;
  weapons?: string[];
  ammo?: string[];
  /** What the caster must have or be in: a cart, a shield, a mado, a stance. */
  state?: string;
  /** Items each use takes or needs. */
  items?: number[];
  /** A ground skill that can't be placed under or beside a monster. */
  noFootSet?: boolean;
  /** A ground skill that strikes what stands on it every interval until it ends, in milliseconds. */
  interval?: number;
  lasts?: PerLevel<number>;
};

export type JobData = {
  id: number;
  name: string;
  bonus?: Array<Record<string, number>>;
  hp?: number[];
  sp?: number[];
  maxBaseLevel?: number;
  maxJobLevel?: number;
  aspd?: Record<string, number>;
  /** Every skill the job can learn, its own and its earlier jobs', with its top level. */
  skills?: Record<string, number>;
  /** The jobs it inherits skills from, which item job lists also name. */
  inherits?: string[];
  /** Each learnable skill's prerequisites: skill name to the level it needs. */
  requires?: Record<string, Record<string, number>>;
  /** The map server's class ID (pc_jobid2mapid), which eaclass() returns. */
  eaclass: number;
  /** The jobs BaseJob and BaseClass read in scripts: its second class part (Knight for a Rune Knight) and first. */
  baseJob: number;
  baseClass: number;
};

/** A third-class band's gear step, as db/gear_steps.yml describes it. */
export type GearStep = { step: number; name: string; level: number; stone: number; stones: number; stats: number;
  range: number; bonus: number };

type GameData = {
  items: ItemData[];
  monsters: MonsterData[];
  skills: SkillData[];
  jobs: JobData[];
  refine: Record<string, Array<{ bonus: number; random: number }>>;
  gearSteps: GearStep[];
  sizeFix: Record<string, [number, number, number]>;
  attributes: Record<string, Record<string, Record<string, number>>>;
  options: Record<string, string>;
  combos: Array<{ items: string[]; script: string }>;
  /** Status points by base level, from level 1. */
  statPoints: number[];
  /** A fourth class's trait points by base level, without the ones the job change gives. */
  traitPoints: number[];
  /** Battle settings by conf name, as max_third_aspd. */
  battle: Record<string, number>;
  loot: LootData;
  /** Every permanent spawn in the custom maps, with its mean respawn delay in milliseconds. */
  spawns: Array<{ map: string; mob: number; count: number; delay: number }>;
  /** The EAJ_ and EAJL_ script constants, for eaclass() checks. */
  scriptConstants: Record<string, number>;
};

/** The drop, Refiner, Shard Broker and Cash Shop settings the pace simulation reads. */
export type LootData = {
  /** loot.txt's OnInit arrays and values, by name without the dot. */
  settings: Record<string, number | number[]>;
  exclusive: number[];
  /** Each unique's skills, by item ID. */
  skills: Record<string, string[]>;
  /** The Venture chase uniques, which only an Empowered run's boss leaves. */
  ventureChase: number[];
  /** Each Venture boss's kind of run, as its clear times are logged, by monster ID. */
  runBosses: Record<string, string>;
  refiner: Record<string, number | number[]>;
  broker: Record<string, number | number[]>;
  /** What else pays Marks, each value as a list, and the album's area sets as their regular cards, each with
   * the monster its bounty hunts. */
  marks: {
    bestiary: Record<"tiers" | "marks" | "foundAt" | "foundMarks" | "area", number[]>;
    album: Record<"card" | "stage" | "tiers" | "act" | "spares", number[]>;
    collection: Record<"each" | "set", number[]>;
    bounties: Record<"levels" | "marks" | "killBounties" | "near", number[]>;
    sets: [number, number][][];
  };
  /** Cash Shop prices in Marks, by item ID. */
  cash: Record<string, number>;
  /** The droppers of each unique on a monster's drop list, with mob_db's rate in hundredths of a percent. */
  drops: Record<string, Array<{ mob: number; rate: number }>>;
  /** The names of loot's etc items: shards, stones, seals and dust. */
  names: Record<string, string>;
};

export const SIZES = ["Small", "Medium", "Large"] as const;

let loaded: Game | undefined;

export class Game {
  readonly data: GameData;
  readonly items = new Map<number, ItemData>();
  readonly itemsByAegis = new Map<string, ItemData>();
  readonly monsters = new Map<number, MonsterData>();
  readonly skills = new Map<number, SkillData>();
  readonly skillsByName = new Map<string, SkillData>();
  readonly jobs = new Map<number, JobData>();
  /** Job IDs by upper-case name (RUNE_KNIGHT), for Job_ constants in scripts. */
  readonly jobIds: Record<string, number> = {};

  constructor(data: GameData) {
    this.data = data;
    for (const item of data.items) {
      this.items.set(item.id, item);
      this.itemsByAegis.set(item.aegis, item);
    }
    for (const monster of data.monsters) this.monsters.set(monster.id, monster);
    for (const skill of data.skills) {
      this.skills.set(skill.id, skill);
      this.skillsByName.set(skill.name, skill);
    }
    for (const job of data.jobs) {
      this.jobs.set(job.id, job);
      this.jobIds[job.name.toUpperCase()] = job.id;
    }
  }

  static load(): Game {
    loaded ??= new Game(JSON.parse(readFileSync(new URL("game.json", import.meta.url), "utf8")) as GameData);
    return loaded;
  }

  item(id: number): ItemData {
    const item = this.items.get(id);
    if (item === undefined) throw new Error(`No item ${id}`);
    return item;
  }

  /** The item a copy was made from (Original in the item database), or the item itself. */
  originalOf(item: ItemData): ItemData {
    return item.original ? this.itemsByAegis.get(item.original)! : item;
  }

  monster(id: number): MonsterData {
    const monster = this.monsters.get(id);
    if (monster === undefined) throw new Error(`No monster ${id}`);
    return monster;
  }

  skill(name: string): SkillData {
    const skill = this.skillsByName.get(name);
    if (skill === undefined) throw new Error(`No skill ${name}`);
    return skill;
  }

  job(id: number): JobData {
    const job = this.jobs.get(id);
    if (job === undefined) throw new Error(`No job ${id}`);
    return job;
  }

  /** The attribute table's damage % for an attack element against a defending element and its level. */
  attribute(attack: string, defense: string, level: number): number {
    return this.data.attributes[String(level)]?.[attack]?.[defense] ?? 100;
  }

  /** Size modifier % for a weapon type against a size. */
  sizeFix(weaponType: string, size: string): number {
    return this.data.sizeFix[weaponType]?.[SIZES.indexOf(size as (typeof SIZES)[number])] ?? 100;
  }

  /** A gear step (db/gear_steps.yml), or nothing for an item that hasn't been re-forged. */
  gearStep(step = 0): GearStep | undefined {
    return this.data.gearSteps[step - 1];
  }

  /** The refine table's entry for a refine level: bonus and random (over-refine) are in hundredths. */
  refineInfo(group: string, refine: number): { bonus: number; random: number } {
    if (refine <= 0) return { bonus: 0, random: 0 };
    const levels = this.data.refine[group] ?? [];
    return levels[Math.min(refine, levels.length) - 1] ?? { bonus: 0, random: 0 };
  }
}

/** A skill_db value for a skill level: per-level lists hold one entry per level, and the last repeats. */
export function atLevel<T>(value: PerLevel<T> | undefined, level: number, fallback: T): T {
  if (value === undefined) return fallback;
  if (!Array.isArray(value)) return value;
  return value[Math.min(level, value.length) - 1] ?? fallback;
}
