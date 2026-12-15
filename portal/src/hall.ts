import { readFileSync } from "node:fs";
import type { ItemStack, VentureRecord } from "./store.ts";

/** The Guild Hall's tables (npc/custom/hall.txt and hall_supplies.txt), written by deploy/hall/build.py. */
export interface HallData {
  /** The buildings, by number: 0 is the Forge and 4 the Storehouse. */
  names: string[];
  /** Supplies for each level, 1 to 20. */
  costs: number[];
  /** Each bonus's text, # standing for its amount. */
  bonuses: string[];
  /** The bonus that adds the Storehouse's storage tabs. */
  tabBonus: number;
  /** The refine success bonus (hall.txt sets @HallRefine from it). */
  refineBonus: number;
  /** levels[building][level - 1]: that level's bonuses, as [bonus, amount]. */
  levels: [number, number][][][];
  /** Trophies for each +1% damage against all bosses. */
  trophyStep: number;
  /** The trophy room's bosses, each with where it's found, its race and the damage against that race it gives. A
   * Venture's boss (`venture` > 0) counts once the account has all five of its Venture's stars, the others once the
   * account has killed it. */
  trophies: { mob: number; venture: number; where: string; race: string; pct: number }[];
  /** [item, building, Supplies for one] for each material. */
  materials: [number, number, number][];
  /** The materials the weekly request picks from, in the game's order. */
  weekly: number[];
}

export const STOREHOUSE = 4;
export const MAX_LEVEL = 20;
/** The Storehouse's storage tabs (hall_storage1 to 3, conf/import/inter_server.yml). */
export const STORAGE_TABS = 3;
/** A Venture's stars once all five are earned (#Ven<n>Stars). */
export const ALL_STARS = 31;

export function loadHall(): HallData {
  return JSON.parse(readFileSync(new URL("./hall.json", import.meta.url), "utf8"));
}

const WEEK_SECONDS = 7 * 86400;
// Weeks start on Monday at 00:00 UTC, and 1 January 1970 was a Thursday.
const WEEK_OFFSET = 3 * 86400;

/** This week's requested material, worth double, as F_HallWeekly picks it, and when the week ends. */
export function weeklyMaterial(data: HallData, nowSeconds: number) {
  const week = Math.floor((nowSeconds + WEEK_OFFSET) / WEEK_SECONDS);
  return { item: data.weekly[week * 7919 % data.weekly.length], ends: (week + 1) * WEEK_SECONDS - WEEK_OFFSET };
}

const bonusText = (data: HallData, [bonus, amount]: [number, number]) =>
  data.bonuses[bonus].replace("#", String(amount));

/** A level's bonuses, as text. */
export function levelText(data: HallData, building: number, level: number) {
  return data.levels[building][level - 1].map((bonus) => bonusText(data, bonus)).join(", ");
}

/** Every bonus a building gives at `level`, summed, in the order the game lists them. */
export function bonusesAt(data: HallData, building: number, level: number) {
  const totals = new Map<number, number>();
  for (const parts of data.levels[building].slice(0, level)) {
    for (const [bonus, amount] of parts) totals.set(bonus, (totals.get(bonus) ?? 0) + amount);
  }
  return [...totals].sort((a, b) => a[0] - b[0]).map((bonus) => bonusText(data, bonus));
}

/** One bonus summed over every building at the account's `levels`, as hall.txt adds them up. */
export function hallBonus(data: HallData, levels: number[], bonus: number) {
  return levels.flatMap((level, building) => data.levels[building].slice(0, level).flat())
    .filter(([which]) => which === bonus).reduce((sum, [, amount]) => sum + amount, 0);
}

/** How many of its storage tabs the Storehouse has opened at `level`. */
export function storageTabs(data: HallData, level: number) {
  const tabs = data.levels[STOREHOUSE].slice(0, level).flat().filter(([bonus]) => bonus === data.tabBonus)
    .reduce((sum, [, amount]) => sum + amount, 0);
  return Math.min(tabs, STORAGE_TABS);
}

/** Which of the trophy room's bosses the account has, given its kills and its Venture records (F_TrophyHave). */
export function trophiesHave(data: HallData, kills: Map<number, number>, ventures: VentureRecord[]) {
  return data.trophies.map((trophy) => (trophy.venture
    ? ventures.some((record) => record.venture === trophy.venture && record.stars === ALL_STARS)
    : (kills.get(trophy.mob) ?? 0) > 0));
}

/** A material in storage that a building takes: all of it, worth `supplies`, at half when it's another building's. */
export interface Donation {
  item: number;
  amount: number;
  supplies: number;
  half: boolean;
}

/**
 * What `building` would take from the account's storage, worth most first, counted as F_WebHallDonate counts it: the
 * weekly material at double, and another building's material only at the Storehouse, at half, rounded up per stack.
 */
export function donations(data: HallData, building: number, storage: ItemStack[], weekly: number): Donation[] {
  const amounts = new Map<number, number>();
  for (const stack of storage) amounts.set(stack.itemId, (amounts.get(stack.itemId) ?? 0) + stack.amount);
  return data.materials.flatMap(([item, home, value]) => {
    const amount = amounts.get(item);
    const half = home !== building;
    if (!amount || (half && building !== STOREHOUSE)) return [];
    const worth = (item === weekly ? value * 2 : value) * amount;
    return [{ item, amount, half, supplies: half ? Math.floor((worth + 1) / 2) : worth }];
  }).sort((a, b) => b.supplies - a.supplies || a.item - b.item);
}
