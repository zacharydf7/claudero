import { readFileSync } from "node:fs";
import { bitCount } from "./journal.ts";
import type { CharacterQuest, ItemStack } from "./store.ts";

/** A kill a quest counts: how many, of one monster or anything on one map (db/import/quest_db.yml). */
export interface QuestTarget {
  count: number;
  mob?: number;
  map?: string;
}

/** An act quest, from deploy/acts/build.py. */
export interface ActQuest {
  id: number;
  title: string;
  kind: "main" | "side";
  /** For a bounty that can be taken again once a day, the character variable with the day it was last taken or paid. */
  daily: string | null;
  /** Who gives it, and where they stand. */
  giver: string;
  place: string;
  /** Where it takes the player. */
  area: string;
  description: string;
  targets: QuestTarget[];
  /** [item ID, amount] for each item it takes. */
  items: [number, number][];
  /**
   * What it counts in character variables, with what to call the things counted. A counter with bits set keeps one bit
   * per thing found (A1Crates is 15 once all 4 crates are found), so its count is the number of bits.
   */
  counters: { var: string; count: number; label: string; bits: boolean }[];
  /** The jobs its bounty board can give, [how many, of what], by number. The character's are in BOARD_KEYS. */
  jobs?: [number, string][];
  /** For a quest that opens a feature for the whole account, the feature's bit of #Features. */
  feature?: number;
  /** For a quest that isn't part of its act, the part of ActsData's later it's in, or 0 if none. */
  later?: number;
}

/** A slow spawn on one of the act's maps: one the map server keeps respawn times for. */
export interface ActRespawn {
  map: string;
  place: string;
  mob: number;
  amount: number;
  /** How long it takes to come back: [shortest, longest] in minutes. */
  minutes: [number, number];
}

export interface ActsData {
  acts: { act: number; quests: ActQuest[]; respawns: ActRespawn[] }[];
  /** What the Ghostwriter writes besides the acts (npc/custom/ghostwriter.txt), by its number, the act it's in, the quest
   * that has to be finished first, and what all of it costs, if that isn't 1,000,000 zeny times its number. */
  later: { part: number; act: number; name: string; after?: string; cost?: number }[];
}

/** What an act is called: the one after the five is the Unmade (F_ActName in npc/custom/acts.txt). */
export const actName = (act: number) => (act === 6 ? "The Unmade" : `Act ${act}`);

export function loadActs(): ActsData {
  return JSON.parse(readFileSync(new URL("./acts.json", import.meta.url), "utf8"));
}

/** The character variables with the numbers of its bounty jobs, and the kills for each (-1 once it's paid). */
export const BOARD_KEYS = ["A2BountyPick", "A2Bounty"];

/** The zone a quest is listed under: its area without a floor, or "Anywhere" for one that spans the act. */
export const questZone = (area: string) => /^Act \d/.test(area) ? "Anywhere" : area.replace(/ F\d$/, "");

/** The story a quest is one part of ("The Last Shift: Laid to Rest" is part of "The Last Shift"), or null. */
export const questStory = (quest: ActQuest) => /^(.+?): /.exec(quest.title)?.[1] ?? null;

/** How many of an item a character has as the game's quest givers count it (F_Have): in its bag and Kafra storage. */
export const heldAmount = (carried: ItemStack[], stored: ItemStack[], itemId: number) => [...carried, ...stored]
  .filter((stack) => stack.itemId === itemId).reduce((sum, stack) => sum + stack.amount, 0);

/** A character's quest log, with the quests of the features the account has opened as done: its other characters never get
 * them (F_FeatureQuests in npc/custom/under_gardener.txt). */
export function logWithFeatures(quests: ActQuest[], log: CharacterQuest[], features: number): CharacterQuest[] {
  const opened = quests.filter((quest) => (quest.feature ?? 0) & features);
  return [...log.filter((entry) => !opened.some((quest) => quest.id === entry.questId)),
    ...opened.map((quest) => ({ questId: quest.id, state: 2, counts: [] }))];
}

/** Where a character stands on a quest, with what it still needs while the quest is under way. */
export type QuestStatus =
  | { state: "new" }
  | { state: "done" }
  | { state: "active"; kills: { target: QuestTarget; done: number }[]; items: { itemId: number; have: number;
    need: number }[]; counted: { label: string; done: number; count: number }[] };

/**
 * A character's status on a quest, from its quest log and its `numbers` (character variables, by name). Items count as
 * the quest givers count them: in the character's inventory and the account's Kafra storage together (F_Have,
 * npc/custom/fetch.txt).
 */
export function questStatus(quest: ActQuest, log: CharacterQuest | undefined, carried: ItemStack[],
  stored: ItemStack[], numbers: Map<string, number>, board = new Map<string, number[]>()): QuestStatus {
  if (!log) return { state: "new" };
  if (log.state === 2) return { state: "done" };
  return { state: "active", kills: quest.targets.map((target, i) => ({ target, done: Math.min(log.counts[i] ?? 0,
    target.count) })),
    items: quest.items.map(([itemId, need]) => ({ itemId, have: heldAmount(carried, stored, itemId), need })),
    counted: [...quest.counters.map(({ var: name, count, label, bits }) => {
      const value = numbers.get(name) ?? 0;
      return { label, count, done: Math.min(bits ? bitCount(value) : value, count) };
    }), ...(quest.jobs ? board.get(BOARD_KEYS[0]) ?? [] : []).map((job, i) => {
      const [count, label] = quest.jobs![job];
      const kills = board.get(BOARD_KEYS[1])?.[i] ?? 0;
      return { label, count, done: kills < 0 ? count : kills };
    })] };
}
