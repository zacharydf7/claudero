import { readFileSync } from "node:fs";

export type AdventureItem = { id: number; name: string };
/** A Venture, as deploy/adventure/build.py reads it from its scripts. */
export type Venture = {
  id: number;
  name: string;
  /** The NPC that opens it, where it stands, and its place's name ("the Market Square"). */
  npc: string;
  map: string;
  x: number;
  y: number;
  place: string;
  /** The act whose camp the entrance is in, or null for the Market Square. */
  act: number | null;
  /** A Normal run's levels and recommended power, or null for a Venture that's only run at a Waystone tier. */
  levels: [number, number] | null;
  power: number | null;
  /** The waypoint the entrance asks the account to have found first, if it asks for one. */
  waypoint: { var: string; bit: number; name: string } | null;
  length: string;
  knownFor: string;
  /** What it favors: crowds, single targets, moving. */
  style: string;
  uniques: AdventureItem[];
  /** The unique only an Empowered run's boss leaves. */
  chase: AdventureItem;
  /** What each of the five stars asks for. */
  stars: string[];
  /** Its boss's monster ID. */
  boss: number;
};
export type AdventureData = { ventures: Venture[] };

export function loadAdventures(): AdventureData {
  return JSON.parse(readFileSync(new URL("./adventures.json", import.meta.url), "utf8")) as AdventureData;
}
