import { readFileSync } from "node:fs";
import { type Database, type DbItem, effectPattern, plainLine } from "./database.ts";

/** A unique beyond what the item database says: the skills it supports, the classes whose skills they are, its price in
 * Marks when the Cash Shop sells it, and a 1 when only its own monster, quest or exchange gives it. */
export interface UniqueEntry {
  id: number; tier: number; skills: string[]; classes: string[]; price?: number; exclusive?: 1;
}

/** uniques.json, written by deploy/uniques/build.py: the classes with their own skill uniques, and every unique. */
export interface UniqueData { classes: string[]; uniques: UniqueEntry[] }

export const loadUniques = (): UniqueData =>
  JSON.parse(readFileSync(new URL("./uniques.json", import.meta.url), "utf8")) as UniqueData;

/** The tiers' names, from tier 1. */
export const UNIQUE_TIERS = ["Wayfarer", "Veteran", "Heroic", "Legendary", "Celestial"];

/** What to list: one tier's uniques or, at 0, every tier's, for a class ("" for any), and a search. */
export interface UniquePick { tier: number; className: string; search: string }

export type UniqueRow = UniqueEntry & { item: DbItem };

/** The uniques a pick lists, the highest tier first and then by name. The search looks for part of a name or of a
 * supported skill's name, or for whole words in the description. */
export function findUniques(data: UniqueData, db: Database, pick: UniquePick): UniqueRow[] {
  const part = pick.search.toLowerCase();
  const pattern = effectPattern(pick.search);
  return data.uniques.flatMap((unique) => {
    const item = db.item.get(unique.id);
    return item && (!pick.tier || unique.tier === pick.tier)
      && (!pick.className || unique.classes.includes(pick.className))
      && (!pattern || [item.name, ...unique.skills].some((name) => name.toLowerCase().includes(part))
        || item.description.some((line) => pattern.test(plainLine(line)))) ? [{ ...unique, item }] : [];
  }).sort((a, b) => b.tier - a.tier || a.item.name.localeCompare(b.item.name));
}

/** The price of a unique the portal sells, or undefined: a Celestial one that isn't exclusive (F_WebUniqueBuy). */
export const uniquePrice = (data: UniqueData, id: number | null) => {
  const unique = data.uniques.find((entry) => entry.id === id);
  return unique?.tier === UNIQUE_TIERS.length ? unique.price : undefined;
};
