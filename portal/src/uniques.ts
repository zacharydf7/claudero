import { readFileSync } from "node:fs";
import { type Database, type DbItem, effectPattern, plainLine } from "./database.ts";

/** A unique beyond what the item database says: the skills it supports, the classes whose skills they are, its price in
 * Marks when the Cash Shop sells it, and a 1 when only its own monster, quest or exchange gives it. */
export interface UniqueEntry {
  id: number; tier: number; skills: string[]; classes: string[]; price?: number; exclusive?: 1;
}

/** A shadow gear set: its name, its pieces and the price in Marks of each piece. */
export interface ShadowSet { name: string; items: number[]; price: number }

/** uniques.json, written by deploy/uniques/build.py: the classes with their own skill uniques, every unique and the
 * shadow gear sets. */
export interface UniqueData {
  classes: string[];
  uniques: UniqueEntry[];
  shadowSets: ShadowSet[];
  /** Each set piece's tier, by item ID. */
  setTiers: Record<number, number>;
}

export const loadUniques = (): UniqueData =>
  JSON.parse(readFileSync(new URL("./uniques.json", import.meta.url), "utf8")) as UniqueData;

/** The tiers' names, from tier 1. */
export const UNIQUE_TIERS = ["Wayfarer", "Veteran", "Heroic", "Legendary", "Celestial", "Empyrean", "Unwritten"];

/** The first endgame tier: the portal sells its uniques and those above, and the shadow gear sets are of this one. */
export const ENDGAME_TIER = 5;

/** What to list: one tier's uniques or, at 0, every tier's, for a class ("" for any), and a search. */
export interface UniquePick { tier: number; className: string; search: string }

export type UniqueRow = UniqueEntry & { item: DbItem };

/** Whether a search finds an item: part of one of its `names`, or the search's whole words in its description. An
 * empty search finds every item. */
function matches(search: string, item: DbItem, names: string[]) {
  const pattern = effectPattern(search);
  return !pattern || names.some((name) => name.toLowerCase().includes(search.toLowerCase()))
    || item.description.some((line) => pattern.test(plainLine(line)));
}

/** The uniques a pick lists, the highest tier first and then by name. The search looks for part of a name or of a
 * supported skill's name, or for whole words in the description. */
export function findUniques(data: UniqueData, db: Database, pick: UniquePick): UniqueRow[] {
  return data.uniques.flatMap((unique) => {
    const item = db.item.get(unique.id);
    return item && (!pick.tier || unique.tier === pick.tier)
      && (!pick.className || unique.classes.includes(pick.className))
      && matches(pick.search, item, [item.name, ...unique.skills]) ? [{ ...unique, item }] : [];
  }).sort((a, b) => b.tier - a.tier || a.item.name.localeCompare(b.item.name));
}

/** The price of an item the portal sells, or undefined: an endgame unique that isn't exclusive, or a shadow gear set
 * piece (F_WebUniqueBuy). */
export const uniquePrice = (data: UniqueData, id: number | null) => {
  const unique = data.uniques.find((entry) => entry.id === id);
  if (unique) return unique.tier >= ENDGAME_TIER ? unique.price : undefined;
  return data.shadowSets.find((set) => set.items.includes(id ?? 0))?.price;
};

/** The shadow gear sets with their pieces from the item database, leaving out the pieces `hidden` says players can't
 * get. A search keeps the pieces whose name or set's name has it, or whose description has its whole words. */
export function shadowSetRows(data: UniqueData, db: Database, hidden: (id: number) => boolean, search: string) {
  return data.shadowSets.map((set) => ({ ...set, pieces: set.items.flatMap((id) => {
    const item = db.item.get(id);
    return item && !hidden(id) && matches(search, item, [item.name, set.name]) ? [item] : [];
  }) })).filter((set) => set.pieces.length);
}
