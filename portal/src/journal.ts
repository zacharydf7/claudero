import { readFileSync } from "node:fs";
import type { Streak } from "./store.ts";

/** A monster the bestiary lists (npc/custom/bestiary_spawns.txt), with the maps it spawns on. */
export interface BestiaryMonster {
  id: number;
  kind: "normal" | "boss" | "rare";
  maps: string[];
  /** For the filters of the monsters outside the acts: the calendar event's key, or "ventures", "instances",
   * "labyrinth" or "side" (quests), after the script that spawns it (deploy/bestiary/build.py); none for the rest. */
  group?: string;
  /** A calendar event's boss, which takes the event's counts for each tier. */
  event?: boolean;
  /** How few of its best map's monsters it is, 1 to 3, if that's few: the counts for its tiers follow. */
  scarce?: 1 | 2 | 3;
  /** The branches that can call it up: Dead and Elite Dead Branches, or Bloody ones (npc/custom/branches.txt). */
  branch?: "normal" | "mvp";
}

/** The bestiary's monsters, with its tiers, bonuses and milestones from npc/custom/bestiary.txt. */
export interface Bestiary {
  /** The kills for each tier, Discovered to Mastery IV, and the same for scarce monsters, for bosses, rare spawns and the
   * scarcest, and for a calendar event's bosses. */
  tiers: number[];
  halfTiers: number[];
  quarterTiers: number[];
  bossTiers: number[];
  eventTiers: number[];
  /** Each tier's name, Undiscovered first. */
  tierNames: string[];
  /** Each tier's bonuses against its monster, in percent: more of its drops, more damage to it, less from it, more
   * EXP, more elite spawns. */
  bonuses: { drop: number[]; damage: number[]; defense: number[]; exp: number[]; elite: number[] };
  /** Monsters discovered for each milestone, and the Marks each pays. */
  foundAt: number[];
  foundMarks: number[];
  /** One elite in this many calls up an Echo of a boss on an Exalted map (#292). */
  echoChance: number;
  /** The Dead, Elite Dead and Bloody Branch (#294): the item, its drop chance out of 10000, and how many levels from its
   * user's the monster it calls up can be. */
  branches: { item: number; chance: number; levels: number }[];
  monsters: BestiaryMonster[];
}

/** A map with stars (npc/custom/stars_maps.txt): what each of its stars needs. */
export interface StarMap {
  map: string;
  name: string;
  /** 1 to 5 for the acts, 6 for Lutie, 7 for Emberfall, 8 for the Glassfall, 9 for the Tidefall and 10 for Soulfall (the act areas a
   * quest unlocks). */
  region: number;
  /** Kills for the Hunter star. */
  hunt: number;
  chests: number;
  /** The monsters the Bestiary star counts, the bosses the Conqueror star needs, and the quests the Chronicler star
   * needs. */
  monsters: number[];
  bosses: number[];
  quests: number[];
  /** A Memory Rift map's level: its monsters' average, which the game's rift menu is ordered by. */
  level?: number;
}

/** The maps with stars, with the stars' goals, drop bonuses and hunting streaks from npc/custom/stars.txt. */
export interface Stars {
  /** Elite kills for the Elite Slayer star, and bestiary kills of each monster for the Bestiary star. */
  elites: number;
  bestiary: number;
  /** How much the stars raise every drop on their map, in percent: each star, Conqueror on top, mastery, the
   * region's. */
  drop: number;
  conquerorDrop: number;
  masteredDrop: number;
  regionDrop: number;
  /** How much more EXP the Chronicler star gives on its map, in percent. */
  exp: number;
  /** Kills for each 1% of a hunting streak, its cap (higher on a Devoted area), and how long it lasts after a kill. */
  streakStep: number;
  streakMax: number;
  streakMaxDevoted: number;
  streakHold: number;
  /** For the monster pages' chances: the most card luck adds, in percent, the Shrine of Plenty's drop blessing, in
   * percent, and the cap on a drop's chance out of 10000 (unless it starts higher). */
  cardLuckMax: number;
  shrineDrop: number;
  dropCap: number;
  /** The titles of the maps' quests, by ID. */
  quests: Record<number, string>;
  /** The regions' names, by number, and the numbers of those that are Memory Rifts: each rift is a region of its own. */
  regions: Record<number, string>;
  rifts: number[];
  maps: StarMap[];
}

export interface JournalData {
  bestiary: Bestiary;
  stars: Stars;
}

/** deploy/bestiary/build.py and deploy/stars/build.py write bestiary.json and stars.json. */
export function loadJournal(): JournalData {
  const read = (name: string) => JSON.parse(readFileSync(new URL(name, import.meta.url), "utf8"));
  return { bestiary: read("./bestiary.json"), stars: read("./stars.json") };
}

/** Tiers from here on (Mastery I) count as mastered, and every this many mastered add +1% damage against all. */
export const MASTERED_TIER = 3;
export const MASTERED_STEP = 50;

/** What the kills a monster's tiers take depend on. */
type Counted = Pick<BestiaryMonster, "kind" | "event" | "scarce">;

/** The kills each of a monster's tiers takes, Discovered to Mastery IV. */
export const bestiarySteps = (bestiary: Bestiary, monster: Counted) =>
  monster.event ? bestiary.eventTiers : monster.kind !== "normal" ? bestiary.bossTiers :
    [bestiary.tiers, bestiary.halfTiers, bestiary.quarterTiers, bestiary.bossTiers][monster.scarce ?? 0];

/** The tier a monster's kills reach (0 undiscovered to Mastery IV), and the kills the next tier takes, if any. */
export function bestiaryTier(bestiary: Bestiary, monster: Counted, kills: number) {
  const steps = bestiarySteps(bestiary, monster);
  const tier = steps.filter((needed) => kills >= needed).length;
  return { tier, next: steps[tier] ?? null };
}

/** The star names, in the order of #StarGot_<map>'s bits, but for the one that isn't a star: MASTERED. */
export const STAR_NAMES = ["Hunter", "Elite Slayer", "Explorer", "Bestiary", "Conqueror", "", "Chronicler"];
/** #StarGot_<map>'s bit for a map the account has mastered. */
const MASTERED = 1 << 5;

/** An account's Map Stars progress on one map, from its account variables (npc/custom/stars.txt). */
export interface StarProgress {
  kills: number;
  elites: number;
  /** A bit per chest ever opened. */
  chests: number;
  /** A bit per star earned, in STAR_NAMES' order, plus MASTERED. */
  got: number;
}

/** An account's bestiary and Map Stars records (npc/custom/bestiary.txt and stars.txt). */
export interface JournalRecord {
  /** Kills of each monster, by monster id (#BestKill). */
  kills: Map<number, number>;
  /** Monsters discovered and mastered, as the game counts them (#BestFound and #BestMastered). */
  found: number;
  mastered: number;
  /** The act areas the account made Devoted (1) or Exalted (2), by map (#BestDevoted_<map>). */
  devoted: Map<string, number>;
  stars: Map<string, StarProgress>;
  /** A bit per region mastered (#StarRegions). */
  regions: number;
  /** The most vows kept while beating each boss in the Reckoning Ring, by monster id (#ReckonBest, which counts from 1). */
  vows: Map<number, number>;
  /** The quests each of the account's characters has finished. */
  quests: Set<number>[];
}

/** An account variable's row in acc_reg_num. */
export interface AccountVariable {
  key: string;
  index: number;
  value: number;
}

const STAR_FIELDS = { Kill: "kills", Elite: "elites", Chest: "chests", Got: "got" } as const;

/** The record the account's bestiary and Map Stars variables make up, with the quests its characters have finished. */
export function journalRecord(variables: AccountVariable[], quests: Set<number>[] = []): JournalRecord {
  const record: JournalRecord = { kills: new Map(), found: 0, mastered: 0, devoted: new Map(), stars: new Map(),
    regions: 0, vows: new Map(), quests };
  for (const { key, index, value } of variables) {
    const star = /^#Star(Kill|Elite|Chest|Got)_(.+)$/.exec(key);
    if (key === "#BestKill") record.kills.set(index, value);
    else if (key === "#ReckonBest") record.vows.set(index, value - 1);
    else if (key === "#BestFound") record.found = value;
    // The game counts #BestMastered's size: its last index plus one.
    else if (key === "#BestMastered") record.mastered = Math.max(record.mastered, index + 1);
    else if (key === "#StarRegions") record.regions = value;
    else if (key.startsWith("#BestDevoted_")) record.devoted.set(key.slice("#BestDevoted_".length), value);
    else if (star) {
      const progress = record.stars.get(star[2]) ?? { kills: 0, elites: 0, chests: 0, got: 0 };
      progress[STAR_FIELDS[star[1] as keyof typeof STAR_FIELDS]] = value;
      record.stars.set(star[2], progress);
    }
  }
  return record;
}

export const bitCount = (bits: number) => bits.toString(2).replaceAll("0", "").length;

/** How many stars the account has earned on a map. */
export const starsEarned = (progress: StarProgress | undefined) => bitCount((progress?.got ?? 0) & ~MASTERED);

/**
 * Each star of the map that it has, with the account's progress toward it and whether it's earned, the bonuses the
 * earned ones give, whether the map is mastered, and the quests the character with the most of them done has left for
 * the Chronicler star. A map mastered before it had one of its stars stays mastered.
 */
export function mapStars(data: Stars, map: StarMap, record: JournalRecord) {
  const progress = record.stars.get(map.map);
  const { kills } = record;
  const got = progress?.got ?? 0;
  const left = record.quests.map((finished) => map.quests.filter((id) => !finished.has(id)))
    .reduce((least, quests) => (quests.length < least.length ? quests : least), map.quests);
  const counts = [
    [progress?.kills ?? 0, map.hunt],
    // As in F_StarCount: little on a map without monsters for the Bestiary star can be an elite.
    [progress?.elites ?? 0, map.monsters.length ? data.elites : 0],
    [bitCount(progress?.chests ?? 0), map.chests],
    [map.monsters.filter((id) => (kills.get(id) ?? 0) >= data.bestiary).length, map.monsters.length],
    [map.bosses.filter((id) => (kills.get(id) ?? 0) > 0).length, map.bosses.length],
    [0, 0],
    [map.quests.length - left.length, map.quests.length],
  ];
  const stars = STAR_NAMES.map((name, i) => ({ name, done: Math.min(counts[i][0], counts[i][1]), needed: counts[i][1],
    earned: (got >> i & 1) === 1 })).filter((star) => star.needed > 0);
  const mastered = (got & MASTERED) > 0;
  const earned = stars.filter((star) => star.earned).length;
  const has = (name: string) => stars.some((star) => star.name === name && star.earned);
  const drops = data.drop * earned + (has("Conqueror") ? data.conquerorDrop : 0) + (mastered ? data.masteredDrop : 0)
    + ((record.regions >> map.region & 1) === 1 ? data.regionDrop : 0);
  const exp = has("Chronicler") ? data.exp : 0;
  return { stars, mastered, drops, exp, questsLeft: exp ? [] : left.map((id) => data.quests[id]) };
}

/**
 * The seconds a hunting streak has left, from its character's last save: it counts down while the character plays and
 * holds still while it's logged out.
 */
export function streakLeft(data: Stars, streak: Streak, nowSeconds: number) {
  const until = streak.loggedOut ? streak.loggedOut.getTime() / 1000 : nowSeconds;
  return Math.floor(streak.last.getTime() / 1000 + data.streakHold - until);
}

/** How many act areas the account made Devoted, and how many of those it made Exalted too. */
export function devotedCounts(record: JournalRecord) {
  const levels = [...record.devoted.values()];
  return { devoted: levels.filter((level) => level >= 1).length, exalted: levels.filter((level) => level >= 2).length };
}

/** A hunting streak's drop bonus, in percent, from its kills: capped higher on an act area the account made Devoted. */
export function streakBonus(data: Stars, kills: number, devoted: boolean) {
  return Math.min(Math.floor(kills / data.streakStep), devoted ? data.streakMaxDevoted : data.streakMax);
}
