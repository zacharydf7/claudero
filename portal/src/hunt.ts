import { readFileSync } from "node:fs";

/** A hunting map, with its act (for the act maps) and its recommended power when area_power.txt has one. */
export type HuntPlace = { map: string; name: string; act: number | null; power: number | null };
/** A monster that drops the item, at the easiest of the total places it spawns on, easiest first. */
export type HuntMonster = {
  name: string; level: number; chance: number; boss: boolean; places: HuntPlace[]; total: number;
};
/**
 * Drops from any monster of level low to high (999 for no top), or only from elites and bosses when elite is set
 * (shadow set pieces), at the easiest of total places, easiest first.
 */
export type HuntRoll = { low: number; high: number; places: HuntPlace[]; total: number; elite?: boolean };
export type HuntItem = {
  id: number;
  name: string;
  kind: "unique" | "set" | "card";
  tier?: number;
  roll?: HuntRoll;
  monsters?: HuntMonster[];
  /** How the Christmas event's loot drops it, and the event's maps. */
  event?: { text: string; places: HuntPlace[] };
  crafted?: { text: string; place: HuntPlace };
  /** Its price in the Cash Shop, in Marks. */
  marks?: number;
};
/** deploy/hunt/build.py writes it to hunt.json: the tier names by tier, and every item the planner knows. */
export type HuntData = { tiers: string[]; items: HuntItem[] };

export function loadHunt(): HuntData {
  return JSON.parse(readFileSync(new URL("./hunt.json", import.meta.url), "utf8")) as HuntData;
}
