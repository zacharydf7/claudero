// The loot filters of npc/custom/commands.txt (@lootfilter, #249): each account has its own, and each character uses
// one.
import { readFileSync } from "node:fs";
import type { Database } from "./database.ts";
import type { LootFilter } from "./store.ts";

/** The most filters an account can make. */
export const MAX_LOOT_FILTERS = 10;
/** The most bonuses a filter's keep list holds: LOOT_KEEP_MOST in src/map/pc.cpp. */
export const MAX_LOOT_KEEP = 20;
/** The highest least value a bonus can ask for: an option's value is a 16-bit number. */
export const MAX_LOOT_KEEP_LEAST = 32767;
/** The most item settings a filter holds: LOOT_ITEM_MOST in src/map/pc.cpp. */
export const MAX_LOOT_ITEMS = 50;
/** The most of an item to keep, as many as a stack holds (.KeepUpTo in npc/custom/commands.txt). */
export const MAX_LOOT_HELD = 30000;
/** How many bonuses a piece of a kind needs to be kept when none is enough: LOOT_KEEP_NONE in src/map/pc.cpp. */
export const KEEP_NONE = 9;

/** The kinds of gear with their own settings, as Loot<key>Keep and Loot<key>Rest name them. */
export const GEAR_KINDS = [{ key: "Gear", label: "Loot gear" }, { key: "Charm", label: "Charms" },
  { key: "Masterwork", label: "Masterworks" }, { key: "Other", label: "Other gear" }];
/** The choices for which pieces of a kind to keep, by the fewest bonuses they have. */
export const GEAR_KEEP = new Map([[0, "Keep all"], [1, "Keep 1+ bonuses"], [2, "Keep 2+ bonuses"],
  [3, "Keep 3+ bonuses"], [4, "Keep 4+ bonuses"], [KEEP_NONE, "Keep none"]]);
/** What happens to the pieces that aren't kept, as Loot<key>Rest numbers it. */
export const GEAR_REST = ["Turn into Shard Dust", "Leave on the ground", "Hide"];
/** What an item setting does with the item, as LootItemDo numbers it. */
export const ITEM_DO = ["Pick up", "Hide", "Sell for half price"];

/** A bonus on a filter's keep list (#187): its option, and the least value a piece needs, 0 for any. */
export type LootKeepEntry = { option: number; least: number };
/** A bonus the keep list can take: its name, such as "Cart Cannon damage", the shorter one its group's list gives it,
 * such as "Damage", and the lowercase text a search looks through. */
export type LootKeepChoice = { option: number; name: string; label: string; search: string };
/** The bonuses of one skill, or of one family of the others. */
export type LootKeepGroup = { name: string; skill: boolean; choices: LootKeepChoice[] };
/** What to do with an item, or with a whole group of them (id 1 or 2), beyond the first `keep`. */
export type LootItemEntry = { id: number; does: number; keep: number };
/** An item or group a filter can have a setting for, and whether shops buy it. */
export type LootItemChoice = { id: number; name: string; sells: boolean };

/** The groups of items that have a setting of their own: monster materials and other consumables. */
export const ITEM_GROUPS = [1, 2];

export interface LootSettings {
  /** For each of GEAR_KINDS, the fewest bonuses that keep a piece, and what GEAR_REST does with the others. */
  gear: { keep: number; rest: number }[];
  /** Whether finished uniques and logged set items are salvaged. */
  uniques: boolean;
  /** Whether pieces the player clicks are kept as they are. */
  clicked: boolean;
  keepList: LootKeepEntry[];
  items: LootItemEntry[];
}

/** A filter's settings from the text the game saves them as (loot_filter's settings, F_LootSave). */
export function parseLootSettings(text: string): LootSettings {
  const values = new Map<string, number>();
  for (const entry of text ? text.split(",") : []) {
    const [key, index, value] = entry.split(":");
    values.set(`${key}:${index}`, Number(value));
  }
  const at = (key: string, index = 0) => values.get(`${key}:${index}`) ?? 0;
  // Both lists end at the first 0.
  const ids = (key: string) => {
    const found: number[] = [];
    while (at(key, found.length)) found.push(at(key, found.length));
    return found;
  };
  return {
    gear: GEAR_KINDS.map(({ key }) => ({ keep: at(`Loot${key}Keep`), rest: at(`Loot${key}Rest`) })),
    uniques: at("LootUnique") !== 0,
    clicked: at("LootClickKeep") !== 0,
    keepList: ids("LootKeepOpt").map((option, i) => ({ option, least: at("LootKeepMin", i) })),
    items: ids("LootItemId").map((id, i) =>
      ({ id, does: at("LootItemDo", i) % 4, keep: Math.floor(at("LootItemDo", i) / 4) })),
  };
}

/** The text F_LootLoad reads `settings` from. */
export function lootSettingsText({ gear, uniques, clicked, keepList, items }: LootSettings): string {
  const values: [string, number, number][] = [
    ...gear.flatMap(({ keep, rest }, i): [string, number, number][] =>
      [[`Loot${GEAR_KINDS[i].key}Keep`, 0, keep], [`Loot${GEAR_KINDS[i].key}Rest`, 0, rest]]),
    ["LootUnique", 0, Number(uniques)], ["LootClickKeep", 0, Number(clicked)],
    ...keepList.flatMap(({ option, least }, i): [string, number, number][] =>
      [["LootKeepOpt", i, option], ["LootKeepMin", i, least]]),
    ...items.flatMap(({ id, does, keep }, i): [string, number, number][] =>
      [["LootItemId", i, id], ["LootItemDo", i, keep * 4 + does]]),
  ];
  return values.filter(([, , value]) => value).map((value) => value.join(":")).join(",");
}

/** The items a filter can have a setting for (deploy/loot_filter.py), after the two groups. Items that share a name get
 * their ID after it. */
export function loadLootItems(database: Database): LootItemChoice[] {
  const data: { items: number[]; unsold: number[] } =
    JSON.parse(readFileSync(new URL("./lootFilter.json", import.meta.url), "utf8"));
  const unsold = new Set(data.unsold);
  const items = data.items.flatMap((id) => database.item.get(id) ?? [])
    .map(({ id, name }) => ({ id, name, sells: !unsold.has(id) }));
  const uses = new Map<string, number>();
  for (const { name } of items) uses.set(name, (uses.get(name) ?? 0) + 1);
  return [{ id: 1, name: "All monster materials", sells: true }, { id: 2, name: "All other consumables", sells: true },
    ...items.map((item) => (uses.get(item.name)! > 1 ? { ...item, name: `${item.name} (${item.id})` } : item))
      .sort((a, b) => a.name.localeCompare(b.name))];
}

/** Whether a filter can have `name`: 1 to 24 characters the game's font shows, without the : that splits its menus or
 * the ^ that starts a color code. */
const nameOk = (name: string) => /^[\x20-\x39\x3b-\x5d\x5f-\x7e]{1,24}$/.test(name);

/** The name a form gives a filter, or why the account can't use it. `own` is the filter being renamed. */
export function lootFilterName(value: unknown, filters: LootFilter[], own?: LootFilter): { name: string } | string {
  const name = typeof value === "string" ? value.trim() : "";
  if (!nameOk(name)) return "Names are 1 to 24 letters, digits, spaces or punctuation marks, without : or ^.";
  if (filters.some((filter) => filter !== own && filter.name.toLowerCase() === name.toLowerCase())) {
    return `You already have a filter called ${name}.`;
  }
  return { name };
}

/** The rows of a filter's table of items: the groups, picked up until they're set, and then the items it lists. */
export const lootItemRows = (items: LootItemEntry[]): LootItemEntry[] => [
  ...ITEM_GROUPS.map((group) => items.find(({ id }) => id === group) ?? { id: group, does: 0, keep: 0 }),
  ...items.filter(({ id }) => !ITEM_GROUPS.includes(id))];

const words = (query: string) => query.toLowerCase().split(/\s+/).filter(Boolean);
/** `found` with the ones whose name starts with the query first. */
const startsFirst = <T extends { name: string }>(found: T[], query: string) => {
  const starts = ({ name }: T) => name.toLowerCase().startsWith(query.trim().toLowerCase());
  return [...found.filter(starts), ...found.filter((choice) => !starts(choice))];
};

/** The items whose name has every word of a search, none for an empty one. The groups always have a row already. */
export function findLootItems(items: LootItemChoice[], query: string) {
  const asked = words(query);
  return asked.length ? startsFirst(items.filter(({ id, name }) =>
    !ITEM_GROUPS.includes(id) && asked.every((word) => name.toLowerCase().includes(word))), query) : [];
}

/** The bonuses that have every word of a search, by group. An empty search finds every group but the skills. */
export function findLootBonuses(groups: LootKeepGroup[], query: string): LootKeepGroup[] {
  const asked = words(query);
  if (!asked.length) return groups.filter(({ skill }) => !skill);
  const found = groups.map((group) =>
    ({ ...group, choices: group.choices.filter(({ search }) => asked.every((word) => search.includes(word))) }));
  return startsFirst(found.filter(({ choices }) => choices.length), query);
}

const wholeNumber = (value: unknown, blank: number | null = null) =>
  (value === "" ? blank : typeof value === "string" && /^\d+$/.test(value) ? Number(value) : null);
const INVALID = "That change isn't valid. Reload the page and try again.";

/**
 * A filter's settings after one of its page's forms, or why they can't change. `form.do` picks the form: "gear" sets
 * everything about gear but the keep list, "items" the item settings and "keep" the keep list. The last two carry a
 * value for each row the page showed, and can take the row `form.remove` away and add the item or bonus `form.add`.
 */
export function lootSettingsChange(settings: LootSettings, bonuses: LootKeepGroup[], items: LootItemChoice[],
  form: Record<string, unknown>): LootSettings | string {
  const [add, remove] = [form.add, form.remove].map((id) => wholeNumber(id));
  if (form.do === "gear") {
    const gear = GEAR_KINDS.flatMap(({ key }) => {
      const [keep, rest] = [form[`keep-${key}`], form[`rest-${key}`]].map((value) => wholeNumber(value));
      return keep !== null && GEAR_KEEP.has(keep) && rest !== null && rest in GEAR_REST ? [{ keep, rest }] : [];
    });
    if (gear.length < GEAR_KINDS.length) return INVALID;
    return { ...settings, gear, uniques: form.uniques === "1", clicked: form.clicked === "1" };
  }
  if (form.do === "keep") {
    const keepList: LootKeepEntry[] = [];
    for (const entry of settings.keepList.filter(({ option }) => option !== remove)) {
      // An empty minimum is any value. A bonus added since the page was opened isn't in the form, and stays as it is.
      const least = wholeNumber(form[`least-${entry.option}`] ?? `${entry.least}`, 0);
      if (least === null || least > MAX_LOOT_KEEP_LEAST) {
        return `Minimum values are whole numbers from 0 to ${MAX_LOOT_KEEP_LEAST.toLocaleString("en-US")}.`;
      }
      keepList.push({ option: entry.option, least });
    }
    if (add !== null && !keepList.some(({ option }) => option === add)) {
      if (!bonuses.some(({ choices }) => choices.some(({ option }) => option === add))) return INVALID;
      keepList.push({ option: add, least: 0 });
    }
    return keepList.length > MAX_LOOT_KEEP ? `The keep list holds at most ${MAX_LOOT_KEEP} bonuses.`
      : { ...settings, keepList };
  }
  if (form.do === "items") {
    const rows = lootItemRows(settings.items).filter(({ id }) => id !== remove).map((entry) => ({ id: entry.id,
      does: wholeNumber(form[`does-${entry.id}`] ?? `${entry.does}`),
      keep: wholeNumber(form[`keep-${entry.id}`] ?? `${entry.keep}`) }));
    if (add !== null && !rows.some(({ id }) => id === add)) rows.push({ id: add, does: wholeNumber(form.as), keep: 0 });
    const changed: LootItemEntry[] = [];
    for (const { id, does, keep } of rows) {
      const saved = settings.items.find((entry) => entry.id === id);
      // A setting nobody changed stays, even for an item that has since left the list or stopped selling.
      if (saved && saved.does === does && saved.keep === keep) {
        changed.push(saved);
        continue;
      }
      const item = items.find((choice) => choice.id === id);
      if (!item || does === null || !(does in ITEM_DO)) return INVALID;
      if (does === 2 && !item.sells) return `Shops don't buy ${item.name}, so it can't be sold.`;
      if (keep === null || keep > MAX_LOOT_HELD) {
        return `You can keep from 0 to ${MAX_LOOT_HELD.toLocaleString("en-US")} of an item first.`;
      }
      // Picking all of it up has nothing to keep first, and is what a group does without a setting.
      if (does || !ITEM_GROUPS.includes(id)) changed.push({ id, does, keep: does ? keep : 0 });
    }
    return changed.length > MAX_LOOT_ITEMS ? `A filter holds at most ${MAX_LOOT_ITEMS} item settings.`
      : { ...settings, items: changed };
  }
  return INVALID;
}
