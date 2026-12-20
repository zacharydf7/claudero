// How long each kind of run takes, from the clear times the live server logs (deploy/calc/clears.py copies them to
// runs.json). A kind is the run's name in the log: V1Feast, A4Deep or Mem4. The clears known so far don't say how far
// past the run's level the players were, so a median can be shorter than a run at its own level takes.

import { readFileSync } from "node:fs";

/** Seconds of each clear, by kind: those logged, and those known from before the server logged clears. */
export type Runs = { logged: Record<string, number[]>; before: Record<string, number[]> };

/** Clears a kind needs before its own times are used instead of its family's. */
export const MIN_CLEARS = 3;

export const loadRuns = (): Runs => JSON.parse(readFileSync(new URL("./runs.json", import.meta.url), "utf8")) as Runs;

/** The run's family: act instances (A), Ventures (V), Memory Instances (Mem) or Waystones (Way). */
const family = (kind: string) => /^[A-Z][a-z]*/.exec(kind)![0];

function median(values: number[]): number {
  const sorted = [...values].sort((a, b) => a - b);
  const middle = sorted.length >> 1;
  return sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
}

const ownTimes = (runs: Runs, kind: string) => [...(runs.logged[kind] ?? []), ...(runs.before[kind] ?? [])];

/** Whether a kind has the clears for runMinutes to use its own times. */
export const hasOwnTimes = (runs: Runs, kind: string) => ownTimes(runs, kind).length >= MIN_CLEARS;

/** The median minutes of a kind's clears, or of its whole family's while it has fewer than MIN_CLEARS. */
export function runMinutes(runs: Runs, kind: string): number {
  const all = [...Object.entries(runs.logged), ...Object.entries(runs.before)];
  const times = hasOwnTimes(runs, kind) ? ownTimes(runs, kind)
    : all.filter(([name]) => family(name) === family(kind)).flatMap(([, seconds]) => seconds);
  if (!times.length) throw new Error(`No clear of ${kind} or a run like it is known.`);
  return median(times) / 60;
}
