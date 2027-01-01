import { readFileSync } from "node:fs";

/** An item from the server's databases, with its description from the client. */
export type DbItem = {
  id: number;
  name: string;
  type: string;
  /** The weapon's or ammunition's kind. */
  sub?: string;
  slots?: number;
  buy?: number;
  /** What shops pay for it. */
  sell?: number;
  attack?: number;
  matk?: number;
  defense?: number;
  range?: number;
  weaponLevel?: number;
  level?: number;
  weight: number;
  locations?: string[];
  refineable?: true;
  /** No storage takes it. */
  noStorage?: true;
  /** The client's description, with its ^RRGGBB color codes. */
  description: string[];
  /** The item whose icon (and picture) it shows, under /img. */
  icon?: number;
  picture?: number;
  /** For a card, the card whose full art it shows, under /img/card (#137). */
  art?: number;
  /** [monster ID, chance in percent] for each monster that spawns somewhere and drops it, likeliest first. */
  drops?: [number, number][];
  /** [monster ID, chance in percent, quest title] for each monster that drops it to players on that quest. */
  questDrops?: [number, number, string][];
};

export type DbMonster = {
  id: number;
  name: string;
  level: number;
  hp: number;
  sp: number;
  exp: number;
  jobExp: number;
  attack: [number, number];
  defense: number;
  magicDefense: number;
  /** STR, AGI, VIT, INT, DEX and LUK. */
  stats: number[];
  range: number;
  element: string;
  elementLevel: number;
  race: string;
  size: string;
  kind: "normal" | "boss" | "mvp";
  /** Milliseconds a step takes. */
  speed: number;
  /** [item ID, chance in percent], plus a 1 for an MVP prize: likeliest first, the MVP prizes last. */
  drops: ([number, number] | [number, number, 1])[];
  /** Each roll of its regular drops: [item ID, rate out of 10000], plus a 1 for a unique, which loot.txt rolls instead
   * of the map server. */
  rolls: ([number, number] | [number, number, 1])[];
  /** Its class (Boss, Guardian and so on), when it isn't Normal. */
  class?: string;
  /** [map, how many] for each map it spawns on, most first; 0 for an instance's boss, which its script spawns. */
  maps: [string, number][];
  /** For each map with spawns that keep it to a part of the map, those parts: [x, y, x reach, y reach, how many], the
   * middle cell and how many cells each way from it. */
  zones?: Record<string, [number, number, number, number, number][]>;
  /** The monster whose picture it shows, under /img. */
  picture?: number;
};

export type DbMap = {
  map: string;
  name: string;
  act: number | null;
  power: number | null;
  /** [monster ID, how many], most first. */
  monsters: [number, number][];
  minimap?: string;
  /** Its width and height in cells, on maps with spawn zones. */
  size?: [number, number];
};

/** An act's areas, [map, name] in the order of their bits in #A<act>Reached, its waypoints' maps in the order of
 * their bits in #A<act>Waypoints, its Memory Rift's maps in the order the weekly rotation opens them, and those of
 * them that keep pre-renewal's monsters. */
export type DbAct = {
  act: number;
  areas: [string, string][];
  waypoints: string[];
  rifts: string[];
  classic: string[];
};

/** deploy/database/build.py writes it to database.json. */
export type Database = {
  items: DbItem[];
  monsters: DbMonster[];
  maps: DbMap[];
  /** The client's text for each random option gear can roll, by option ID, with %d for its value. */
  options: Record<string, string>;
  /** The name the client shows for each map, by map. */
  mapNames: Record<string, string>;
  acts: DbAct[];
  /** The third-class bands' Memory Rifts: each band's name and its rift's maps, in the rotation's order. */
  bandRifts: { name: string; rifts: string[] }[];
  /** How many of a rift's maps open each week. */
  riftWeekly: number;
  item: Map<number, DbItem>;
  monster: Map<number, DbMonster>;
  place: Map<string, DbMap>;
};

export function loadDatabase(): Database {
  return indexDatabase(JSON.parse(readFileSync(new URL("./database.json", import.meta.url), "utf8")));
}

/** The database with its lookups by ID and map name. */
export function indexDatabase(data: Omit<Database, "item" | "monster" | "place">): Database {
  return {
    ...data,
    item: new Map(data.items.map((item) => [item.id, item])),
    monster: new Map(data.monsters.map((monster) => [monster.id, monster])),
    place: new Map(data.maps.map((place) => [place.map, place])),
  };
}

/** A race as players know it. */
export const raceName = (race: string) => (/^demihuman$/i.test(race) ? "Demi-Human" : race);

/** An item and the lines of its description that matched a search by effect. */
export type EffectMatch = { item: DbItem; lines: string[] };

/** A description line as plain text, without the client's color codes. */
export const plainLine = (line: string) => line.replace(/\^[0-9a-f]{6}/gi, "");

/** The search's words as one pattern that matches them as whole words, in order, ignoring case; null for no words. */
export function effectPattern(search: string) {
  const words = search.trim().split(/\s+/).filter(Boolean).map((word) => word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  return words.length ? new RegExp(`(?<![\\p{L}\\p{N}])${words.join("\\s+")}(?![\\p{L}\\p{N}])`, "iu") : null;
}

/** The items whose descriptions use the search's words (effectPattern), each with the lines that do, by name. */
export function searchByEffect(items: DbItem[], search: string): EffectMatch[] {
  const pattern = effectPattern(search);
  if (!pattern) return [];
  return items.map((item) => ({ item, lines: item.description.map(plainLine).filter((line) => pattern.test(line)) }))
    .filter((found) => found.lines.length).sort((a, b) => a.item.name.localeCompare(b.item.name));
}

/**
 * The entries whose names contain the search, ignoring case: an exact name first, then names that start with it, then
 * the rest, each group by name.
 */
export function searchByName<T extends { name: string }>(entries: T[], search: string): T[] {
  const wanted = search.trim().toLowerCase();
  if (!wanted) return [];
  const rank = (name: string) => (name === wanted ? 0 : name.startsWith(wanted) ? 1 : 2);
  return entries
    .filter((entry) => entry.name.toLowerCase().includes(wanted))
    .sort((a, b) => rank(a.name.toLowerCase()) - rank(b.name.toLowerCase()) || a.name.localeCompare(b.name));
}
