import { readFileSync } from "node:fs";

/** A node on the Paragon board: its text (%d is its bonus), what each point adds and the most points it takes. */
export type ParagonNode = { text: string; step: number; max: number };
/**
 * deploy/paragon/build.py writes it to paragon.json from npc/custom/paragon.txt: the level cap, the XP that level costs
 * are a share of, whether resets cost Marks after the free ones (`fees`, 0 or 1), and the five paths and their nodes,
 * five to a path in path order.
 */
export type ParagonData = { cap: number; base: number; fees: number; paths: string[]; nodes: ParagonNode[] };

export function loadParagon(): ParagonData {
  return JSON.parse(readFileSync(new URL("./paragon.json", import.meta.url), "utf8")) as ParagonData;
}

/** The Paragon XP from the start to the level: level n costs (10 + n)% of the base (F_ParagonTotal in paragon.txt). */
export function paragonTotal(data: ParagonData, level: number): number {
  return Math.floor(data.base * (10 * level + (level * (level + 1)) / 2) / 100);
}

/** The XP from the level before to the level (F_ParagonNeed). */
export function paragonNeed(data: ParagonData, level: number): number {
  return Math.floor(data.base * (10 + level) / 100);
}

/**
 * The level the character's Paragon XP has reached. The game raises the stored level only on a kill or @paragon
 * (F_ParagonSettle in paragon.txt), so XP from anything else can sit past it until then.
 */
export function paragonLevel(data: ParagonData, level: number, xp: number): number {
  let reached = level;
  while (reached < data.cap && xp >= paragonTotal(data, reached + 1)) reached++;
  return reached;
}

/** Resets the game gives for free before they cost Marks (F_ParagonRespecCost in paragon.txt). */
export const FREE_RESETS = 5;

/**
 * What resetting the character's points costs in Marks at `nowSeconds`, as F_ParagonRespecCost works it out: free
 * for the first resets, then 50 Marks and 25 more for each paid reset that week. The game's weeks start on Monday
 * at midnight UTC.
 */
export function resetCost(c: { resets: number; paid: number; week: number }, nowSeconds: number): number {
  if (c.resets < FREE_RESETS) return 0;
  const week = Math.floor((nowSeconds + 3 * 86400) / 604800);
  return 50 + 25 * (c.week === week ? c.paid : 0);
}

/** A node's text for the points spent on it, as the board in the game shows it. */
export function nodeText(node: ParagonNode, points: number): string {
  return node.text.replace("%d", String(points * node.step));
}
