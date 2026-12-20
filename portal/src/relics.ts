import { readFileSync } from "node:fs";
import { runMinutes, type Runs } from "./calc/runs.ts";

/** An item and how many of it. */
type Cost = [item: number, amount: number];
/** Something the guide trades relics for. `base` is the plain item it's made from, which must be in the bag. */
export type RelicReward = { id: number; price: Cost[]; base?: number };
/**
 * One Memory Instance, as deploy/relics/build.py writes it to relics.json from npc/custom/relics.txt: the guide who
 * opens it and trades its relics, its last boss and that boss's level, its name in the log of clear times (`run`), what
 * each clear pays everyone inside and the chest adds for a Fortune charge, the relics with their Shard Dust and how many
 * a clear brings a player alone near the boss's level, the guide's rewards, and the Hatter's hats.
 */
export type RelicInstance = {
  instance: string; guide: string; boss: number; bossLevel: number; run: string; pays: Cost; chest: number;
  relics: { id: number; dust: number; perClear: number }[]; rewards: RelicReward[];
  hats: { id: number; price: Cost[]; zeny: number; camp: string }[];
};

export const loadRelics = (): RelicInstance[] =>
  JSON.parse(readFileSync(new URL("./relics.json", import.meta.url), "utf8")) as RelicInstance[];

/** Clears a player alone needs for a price, without the boss's chest. */
export const relicClears = (data: RelicInstance, price: Cost[]): number =>
  Math.ceil(Math.max(...price.map(([id, amount]) => amount / data.relics.find((relic) => relic.id === id)!.perClear)));

/** Hours those clears take, at the instance's logged length. */
export const relicHours = (data: RelicInstance, runs: Runs, price: Cost[]): number =>
  relicClears(data, price) * runMinutes(runs, data.run) / 60;

/** The most Shard Dust trades the portal sends at once, for one relic. */
export const MAX_RELIC_TRADE = 30000;

/** Whether a web request's kind is one the Relics page sends. */
export const isRelicTrade = (kind: string) => kind === "RelicBuy" || kind === "RelicDust";
