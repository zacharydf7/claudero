import { readFileSync } from "node:fs";

/** A node on the Paragon board: its text (%d is its bonus), what each point adds and the most points it takes. */
export type ParagonNode = { text: string; step: number; max: number };
/**
 * deploy/paragon/build.py writes it to paragon.json from npc/custom/paragon.txt: the level cap, the base level Paragon
 * levels count from and how many base levels each takes (`from`, `every`), whether resets cost Marks after the free
 * ones (`fees`, 0 or 1), and the five paths and their nodes, five to a path in path order.
 */
export type ParagonData = {
  cap: number; from: number; every: number; fees: number; paths: string[]; nodes: ParagonNode[];
};

export function loadParagon(): ParagonData {
  return JSON.parse(readFileSync(new URL("./paragon.json", import.meta.url), "utf8")) as ParagonData;
}

/** The base level that brings the Paragon level after `level` (F_ParagonSettle in paragon.txt). */
export function nextLevelAt(data: ParagonData, level: number): number {
  return data.from + (level + 1) * data.every;
}

/** The first fourth class's id (jobs.ts). Fourth classes level to 275; every other class stops at base level 200. */
const FIRST_FOURTH_CLASS = 4252;

/** The highest Paragon level the class reaches (F_Paragon in paragon.txt). */
export function topLevel(data: ParagonData, classId: number): number {
  return classId >= FIRST_FOURTH_CLASS ? data.cap : Math.min(data.cap, Math.floor((200 - data.from) / data.every));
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
