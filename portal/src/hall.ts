// The Proving Hall (npc/custom/proving_hall.txt) as the site knows it: how heavy a trial an account has won, and which
// gods have given it a Favor.

import { readFileSync } from "node:fs";
import type { AccountCharacter } from "./store.ts";

/** A trial, with the god who watches it and the Favor its feat adds. */
export type HallTrial = { name: string; god: string; rule: string; feat: string; favor: { name: string; text: string } };

/** hall.json, from deploy/proving_hall.py. */
export type HallData = { trials: HallTrial[] };

export const loadHall = (): HallData => JSON.parse(readFileSync(new URL("./hall.json", import.meta.url), "utf8"));

/** The account variables hallOpen and hallRecord read. */
export const HALL_KEYS = ["#UnmadeLegacy", "#HallBest", "#HallFav", "#HallCourses"];

/** An account's Proving Hall: the heaviest trial it has won, in percent of the character's own weight, the courses it has
 * finished, and whether it has each trial's Favor. */
export type HallRecord = { best: number; courses: number; favors: boolean[] };

/** A character, with the heaviest trial it has won. */
export type HallBest = { character: AccountCharacter; best: number };

const first = (numbers: Map<string, number[]>, key: string) => numbers.get(key)?.[0] ?? 0;

/** Whether the account has finished Roll Call (99012), which shows it how the Proving Hall works. */
export const hallOpen = (numbers: Map<string, number[]>) => (first(numbers, "#UnmadeLegacy") & 16777216) > 0;

export const hallRecord = ({ trials }: HallData, numbers: Map<string, number[]>): HallRecord => ({
  best: first(numbers, "#HallBest"), courses: first(numbers, "#HallCourses"),
  favors: trials.map((_, i) => (first(numbers, "#HallFav") >> i & 1) > 0) });

/** The characters that have won a trial, the heaviest first. `best` has each one's HallBest. */
export const hallBests = (characters: AccountCharacter[], best: number[]): HallBest[] =>
  characters.map((character, i) => ({ character, best: best[i] })).filter(({ best }) => best > 0)
    .sort((a, b) => b.best - a.best);
