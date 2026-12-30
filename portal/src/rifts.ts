import { readFileSync } from "node:fs";
import { actName } from "./acts.ts";
import type { Database } from "./database.ts";
import { hasFeature } from "./garden.ts";

const WEEK = 604800;
// The rotation's weeks start on Monday at 00:00 UTC: 1 January 1970 was a Thursday (npc/custom/rifts.txt).
const SHIFT = 3 * 86400;
const weekOf = (ms: number) => Math.floor((ms / 1000 + SHIFT) / WEEK);
const weekStart = (week: number) => new Date((week * WEEK - SHIFT) * 1000);

/**
 * Whose Memory Rift leads to a map ("Act 1" or "The Tidefall"), and whether it's open: always (a rift with no more maps
 * than open each week), until a Monday, or from one.
 */
export type RiftState = { owner: string }
  & ({ open: "always" } | { open: "now"; until: Date } | { open: "later"; from: Date });

/** Whether a map is a rift's that isn't open this week. */
export const riftClosed = (db: Database, map: string) => riftState(db, map)?.open === "later";

/** The rift state of a map at `now`, or null if no Memory Rift leads there. */
export function riftState(db: Database, map: string, now = Date.now()): RiftState | null {
  const pools = [...db.acts.map(({ act, rifts }) => ({ owner: actName(act), rifts })),
    ...db.bandRifts.map(({ name, rifts }) => ({ owner: name, rifts }))];
  for (const { owner, rifts } of pools) {
    const place = rifts.indexOf(map);
    if (place < 0) continue;
    const shown = Math.min(db.riftWeekly, rifts.length);
    if (shown === rifts.length) return { owner, open: "always" };
    // As rifts.txt opens them: week w opens the `shown` maps from (w * riftWeekly) on, wrapping around the rift's list.
    const isOpen = (week: number) => (((place - week * db.riftWeekly) % rifts.length) + rifts.length) % rifts.length
      < shown;
    let week = weekOf(now);
    if (isOpen(week)) {
      while (isOpen(week + 1)) week++;
      return { owner, open: "now", until: weekStart(week + 1) };
    }
    while (!isOpen(week)) week++;
    return { owner, open: "later", from: weekStart(week) };
  }
  return null;
}

/** A date as "Dec 21", in UTC like the rotation. */
export const riftDate = (date: Date) => date.toLocaleDateString("en-US", { month: "short", day: "numeric",
  timeZone: "UTC" });

/**
 * A rift map as the search knows it: its name, its rift's number in the game, its level, and what finds it: for each
 * monster its share of the map in percent and the words for it, and first, with 0 for the monster, the map's own names.
 */
export type RiftMap = {
  name: string; rift: number; level: number; finds: [monster: number, share: number, words: string][];
};
/** Every rift map (deploy/rifts.py), and the most favorites an account can have. */
export type RiftData = { favorites: number; maps: Record<string, RiftMap> };
export const loadRifts = (): RiftData => JSON.parse(readFileSync(new URL("./rifts.json", import.meta.url), "utf8"));

/** Something in Mind opens the search, in the game and here (npc/custom/rift_search.txt). */
const RIFT_FEATURE = 128;
export const riftsOpen = (numbers: Map<string, number[]>) => hasFeature(numbers, RIFT_FEATURE);

/** The character's variable with a bit for each rift they can get to, which the game keeps for us (F_RiftsReached). */
export const REACH_KEY = "RiftReach";
/** What a character has reached who hasn't been in the game since: Act 1's rift. */
const FIRST_RIFT = 1 << 1;
export const riftReach = (arrays: Map<string, number[]>) => arrays.get(REACH_KEY)?.[0] ?? FIRST_RIFT;

/** The words of a search without a plural's s or anything that isn't a letter or a digit, and its levels ("90-110"). */
function riftWords(text: string) {
  const words: string[] = [];
  let levels = [0, Infinity];
  for (const typed of text.toLowerCase().split(/\s+/)) {
    const range = /^([1-9]\d*)-([1-9]\d*)?$/.exec(typed.replace(/[^\w-]/g, ""));
    if (range) levels = [Number(range[1]), Number(range[2] ?? Infinity)];
    const word = range ? "" : typed.replace(/[^a-z0-9]/g, "").replace(/(?<=...)s$/, "");
    if (word) words.push(word);
  }
  return { words, levels };
}

/**
 * A map a search found: the monsters it was found by, the most numerous first, whether the character can't get to its
 * rift yet, and whether they can get to the map this week.
 */
export interface FoundRift {
  map: string; monsters: [monster: number, share: number][]; share: number; locked: boolean; open: boolean;
}

/** Whether a character with that reach (riftReach) can't get to a map's rift, and whether they can go there now. */
export function riftAccess({ maps }: RiftData, db: Database, map: string, reach: number, now = Date.now()) {
  const locked = !(reach & 1 << maps[map].rift);
  return { locked, open: !locked && riftState(db, map, now)?.open !== "later" };
}

/**
 * The rift maps a search finds, as @rift finds them in the game (F_RiftFind in npc/custom/rift_search.txt): those the
 * character can get to this week first, then those with more of it, then those nearer to their level. Without a word
 * or a level, it's where they can go.
 */
export function riftSearch(data: RiftData, db: Database, text: string,
  { level, reach }: { level: number; reach: number }, now = Date.now()): FoundRift[] {
  const { maps } = data;
  const { words, levels: [from, to] } = riftWords(text);
  const all = !words.length && !from;
  return Object.entries(maps).flatMap(([map, rift]) => {
    const { locked, open } = riftAccess(data, db, map, reach, now);
    const by = words.length ? rift.finds.filter(([, , found]) => words.every((word) => ` ${found}`.includes(` ${word}`)))
      : [];
    if (rift.level < from || rift.level > to || (words.length && !by.length) || (all && !open)) return [];
    return [{ map, locked, open, share: by.reduce((sum, [, share]) => sum + share, 0),
      monsters: by.flatMap(([monster, share]): [number, number][] => monster ? [[monster, share]] : []) }];
  }).sort((a, b) => Number(b.open) - Number(a.open) || b.share - a.share
    || Math.abs(maps[a.map].level - level) - Math.abs(maps[b.map].level - level));
}
