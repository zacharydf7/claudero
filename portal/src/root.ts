// The World Root (npc/custom/world_root.txt) as the site knows it: how deep an account has been, where it hung its
// lanterns and the letters it found there.

import { readFileSync } from "node:fs";
import type { AccountCharacter } from "./store.ts";

/** root.json, from deploy/world_root.py: the grounds, ten floors each in turn, and the letters by landing. */
export type RootData = { grounds: string[]; letters: string[] };

export const loadRoot = (): RootData => JSON.parse(readFileSync(new URL("./root.json", import.meta.url), "utf8"));

/** The account variables rootOpen and rootRecord read. */
export const ROOT_KEYS = ["#UnmadeLegacy", "#RootBest", "#RootTied", "#RootLetters"];
/** Floors between two landings. Every second landing is one to start from. */
export const LANDING_FLOORS = 5;

/** An account's World Root: its deepest floor, the landings with a lantern of its own, and the letters it found, both by
 * floor. */
export type RootRecord = { best: number; lanterns: number[]; letters: number[] };

/** A character, with its deepest floor in a party of each size it has gone down with (RootBest). */
export type RootDepths = { character: AccountCharacter; depths: [players: number, floor: number][] };

const first = (numbers: Map<string, number[]>, key: string) => numbers.get(key)?.[0] ?? 0;
/** The bits that are set in `value`, from bit 0. */
const bits = (value: number) => Array.from({ length: 31 }, (_, bit) => bit).filter((bit) => value >> bit & 1);

/** Whether the account has finished Which Way Is Down (99007), which shows it how the World Root works. */
export const rootOpen = (numbers: Map<string, number[]>) => (first(numbers, "#UnmadeLegacy") & 4096) > 0;

export const rootRecord = (numbers: Map<string, number[]>): RootRecord => ({ best: first(numbers, "#RootBest"),
  lanterns: bits(first(numbers, "#RootTied")).map((bit) => bit * 10 + LANDING_FLOORS),
  letters: bits(first(numbers, "#RootLetters")).map((bit) => bit * LANDING_FLOORS) });

/** The deepest floor the account has been to the end of. Joining a run late can take somebody to a landing below the
 * deepest floor they've finished. */
export const rootReached = ({ best, lanterns, letters }: RootRecord) => Math.max(best, ...lanterns, ...letters);

/** The floors a new run can start from: the first, the one below every second landing passed, and those below the
 * account's lanterns, which can be deeper than it has finished (F_RootSafe). */
export function rootStarts({ best, lanterns }: RootRecord) {
  const every = 2 * LANDING_FLOORS;
  return [0, ...Array.from({ length: Math.floor(best / every) }, (_, i) => (i + 1) * every), ...lanterns]
    .sort((a, b) => a - b).map((floor) => floor + 1);
}

/** The characters that have been down there, deepest first, each with its best floor by party size. */
export const rootDepths = (characters: AccountCharacter[], best: number[][]): RootDepths[] =>
  characters.map((character, i) => ({ character, depths: best[i].map((floor, players): [number, number] =>
    [players, floor]).filter(([, floor]) => floor > 0) })).filter(({ depths }) => depths.length)
    .sort((a, b) => Math.max(...b.depths.map(([, floor]) => floor)) - Math.max(...a.depths.map(([, floor]) => floor)));
