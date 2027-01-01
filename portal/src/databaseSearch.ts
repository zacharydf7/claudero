// The Database page's search (#251): the filters for items and monsters, and what a search with them finds.

import {
  type Database, type DbItem, type DbMap, type DbMonster, plainLine, raceName, searchByEffect, searchByName,
} from "./database.ts";
import type { ObtainableKind } from "./obtainable.ts";

export type DatabaseKind = "items" | "monsters" | "maps";

/** One filter's choice: its value in the address, its name in the list and what it keeps. */
export interface Choice<T> { value: string; label: string; keeps: (entry: T) => boolean }

/** A filter with its choices. `any` names the choice that keeps everything, whose value is empty. */
interface Filter<T> { name: string; label: string; any: string; choices: Choice<T>[] }

const isType = (item: DbItem, ...types: string[]) => types.includes(item.type.toLowerCase());
export const isCostume = (item: DbItem) => !!item.locations?.[0]?.startsWith("Costume_");
/** Whether an item is a weapon, armor or shadow gear, and not a costume. */
export const isGear = (item: DbItem) => isType(item, "weapon", "armor", "shadowgear") && !isCostume(item);
/** The first line of an item's description, which names a unique's or a set piece's tier. */
export const headline = (item: DbItem | undefined) => plainLine(item?.description[0] ?? "");
/** Whether an item goes into or on one of `places`, a costume's and shadow gear's counting as the ones they stand for. */
const goesOn = (item: DbItem, places: string[]) =>
  !!item.locations?.some((place) => places.includes(place.replace(/^(Costume|Shadow)_/, "")));

const slot = (value: string, label: string, ...places: string[]) =>
  ({ value, label, keeps: (item: DbItem) => goesOn(item, places) });

/** The slots an item can go in. */
export const SLOTS: Choice<DbItem>[] = [
  slot("weapon", "Weapon", "Right_Hand", "Both_Hand", "Weapon"),
  slot("shield", "Shield", "Left_Hand", "Shield"),
  slot("headgear", "Headgear", "Head_Top", "Head_Mid", "Head_Low"),
  slot("upper", "Upper headgear", "Head_Top"),
  slot("middle", "Middle headgear", "Head_Mid"),
  slot("lower", "Lower headgear", "Head_Low"),
  slot("armor", "Armor", "Armor"),
  slot("garment", "Garment", "Garment"),
  slot("footgear", "Footgear", "Shoes"),
  slot("accessory", "Accessory", "Both_Accessory", "Right_Accessory", "Left_Accessory"),
];

/** The kinds of item. */
export const ITEM_TYPES: Choice<DbItem>[] = [
  { value: "card", label: "Cards", keeps: (item) => isType(item, "card") && item.sub !== "Enchant" },
  { value: "gear", label: "All gear", keeps: isGear },
  { value: "weapon", label: "Weapons", keeps: (item) => isType(item, "weapon") },
  { value: "armor", label: "Armor and accessories", keeps: (item) => isType(item, "armor") && !isCostume(item) },
  { value: "unique", label: "Uniques and mythics", keeps: (item) =>
    /^(Tier \d+ \S+ Unique|Mythic)$/.test(headline(item)) },
  { value: "set", label: "Set pieces", keeps: (item) => /^Tier \d+ \S+ Set: /.test(headline(item)) },
  { value: "shadow", label: "Shadow gear", keeps: (item) => isType(item, "shadowgear") },
  { value: "costume", label: "Costumes", keeps: isCostume },
  { value: "consumable", label: "Potions and other consumables", keeps: (item) =>
    isType(item, "healing", "usable", "delayconsume", "cash") },
  { value: "ammo", label: "Ammunition", keeps: (item) => isType(item, "ammo") },
  { value: "pet", label: "Pet eggs and pet armor", keeps: (item) => isType(item, "petegg", "petarmor") },
  { value: "enchantment", label: "Enchantments", keeps: (item) => item.sub === "Enchant" },
  { value: "etc", label: "Materials and other items", keeps: (item) => isType(item, "etc") },
];

const ITEM_FILTERS: Filter<DbItem>[] = [
  { name: "type", label: "Type", any: "Every type", choices: ITEM_TYPES },
  { name: "slot", label: "Slot", any: "Any slot", choices: SLOTS },
];

const named = (names: string[], of: (monster: DbMonster) => string): Choice<DbMonster>[] =>
  names.map((name) => ({ value: name.toLowerCase(), label: name, keeps: (monster) =>
    of(monster).toLowerCase() === name.toLowerCase() }));

const MONSTER_FILTERS: Filter<DbMonster>[] = [
  { name: "rank", label: "Rank", any: "Every rank", choices: [
    { value: "normal", label: "Not a boss", keeps: (monster) => monster.kind === "normal" },
    { value: "boss", label: "Bosses and MVPs", keeps: (monster) => monster.kind !== "normal" },
    { value: "mvp", label: "MVPs", keeps: (monster) => monster.kind === "mvp" },
  ] },
  { name: "race", label: "Race", any: "Every race", choices: named(["Angel", "Brute", "Demi-Human", "Demon", "Dragon",
    "Fish", "Formless", "Insect", "Plant", "Undead"], (monster) => raceName(monster.race)) },
  { name: "element", label: "Element", any: "Every element", choices: named(["Neutral", "Water", "Earth", "Fire", "Wind",
    "Poison", "Holy", "Dark", "Ghost", "Undead"], (monster) => monster.element) },
  { name: "size", label: "Size", any: "Every size", choices: named(["Small", "Medium", "Large"],
    (monster) => monster.size) },
];

/** The filters each kind of search offers. */
export const FILTERS: Record<DatabaseKind, Filter<never>[]> = {
  items: ITEM_FILTERS, monsters: MONSTER_FILTERS, maps: [] };

/** What the address asks for. */
export interface DatabasePick {
  kind: DatabaseKind;
  search: string;
  /** Whether to look for the search's words in items' effects instead of their names. */
  effects: boolean;
  /** The value picked in each filter (FILTERS), by its name; those left at "any" are missing. */
  filters: Map<string, string>;
  /** The lowest and highest level: a monster's own, or the one an item needs. */
  from: number | null;
  to: number | null;
  /** From 1. */
  page: number;
}

/** What a search found: `lines` has the description lines that matched each item found by its effects. */
export interface DatabaseFound { items?: DbItem[]; lines?: Map<number, string[]>; monsters?: DbMonster[]; maps?: DbMap[] }

const level = (value: string | undefined) => (value && /^\d{1,3}$/.test(value) ? Number(value) : null);

/** The pick in an address, given how to read one of its values. Anything it doesn't know counts as not picked. */
export function databasePick(query: (name: string) => string | undefined): DatabasePick {
  const asked = query("kind");
  const kind = asked === "monsters" || asked === "maps" ? asked : "items";
  const filters = new Map<string, string>();
  for (const { name, choices } of FILTERS[kind]) {
    const value = query(name);
    if (value && choices.some((choice) => choice.value === value)) filters.set(name, value);
  }
  return { kind, search: (query("q") ?? "").trim(), effects: kind === "items" && query("in") === "effects", filters,
    from: kind === "maps" ? null : level(query("from")), to: kind === "maps" ? null : level(query("to")),
    page: Math.max(1, level(query("page")) ?? 1) };
}

/** Whether the pick narrows what's listed by more than its search. */
export const isFiltered = (pick: DatabasePick) => pick.filters.size > 0 || pick.from !== null || pick.to !== null;

/** Whether the pick looks for anything: an empty search with no filters lists nothing. */
export const picksAny = (pick: DatabasePick) => !!pick.search || isFiltered(pick);

/** The address of a pick's results, at another page. */
export function pickAddress(pick: DatabasePick, page: number) {
  const query = new URLSearchParams({ kind: pick.kind });
  if (pick.search) query.set("q", pick.search);
  if (pick.effects) query.set("in", "effects");
  for (const [name, value] of pick.filters) query.set(name, value);
  if (pick.from !== null) query.set("from", String(pick.from));
  if (pick.to !== null) query.set("to", String(pick.to));
  if (page > 1) query.set("page", String(page));
  return `/database?${query}`;
}

/** The entries every picked filter keeps, in the pick's level range. */
function narrow<T extends { level?: number }>(entries: T[], filters: Filter<T>[], pick: DatabasePick) {
  const keeps = filters.flatMap(({ name, choices }) => choices.filter(({ value }) => value === pick.filters.get(name)));
  return entries.filter((entry) => keeps.every((choice) => choice.keeps(entry))
    && (entry.level ?? 0) >= (pick.from ?? 0) && (entry.level ?? 0) <= (pick.to ?? Infinity));
}

const byName = <T extends { name: string }>(entries: T[], search: string) =>
  search ? searchByName(entries, search) : entries.toSorted((a, b) => a.name.localeCompare(b.name));

/**
 * What a pick finds, leaving out what `hidden` says players can't come across. `originals` pairs each copy of an item
 * with the item it copies: a copy under the same name, such as a unique with another card slot, is left out too.
 */
export function searchDatabase(db: Database, pick: DatabasePick, hidden: (kind: ObtainableKind, id: number) => boolean,
  originals: Map<number, number>): DatabaseFound {
  if (!picksAny(pick)) return {};
  if (pick.kind === "maps") return { maps: byName(db.maps, pick.search) };
  if (pick.kind === "monsters") {
    return { monsters: byName(narrow(db.monsters.filter(({ id }) => !hidden("monsters", id)), MONSTER_FILTERS, pick),
      pick.search) };
  }
  const items = narrow(db.items.filter(({ id, name }) => !hidden("items", id)
    && db.item.get(originals.get(id) ?? 0)?.name !== name), ITEM_FILTERS, pick);
  if (!pick.effects || !pick.search) return { items: byName(items, pick.search) };
  const found = searchByEffect(items, pick.search);
  return { items: found.map(({ item }) => item), lines: new Map(found.map(({ item, lines }) => [item.id, lines])) };
}
