import { readFileSync } from "node:fs";
import { runMinutes, type Runs } from "./calc/runs.ts";
import type { ItemStack } from "./store.ts";

/** An item and how many of it. */
type Cost = [item: number, amount: number];
/** Something the guide trades relics for. `base` is the plain item it's made from, which must be in the bag. */
export type RelicReward = { id: number; price: Cost[]; base?: number };
/**
 * One Memory Instance, as deploy/relics/build.py writes it to relics.json from npc/custom/relics.txt: the guide who
 * opens it and trades its relics, its last boss and that boss's level, its name in the log of clear times (`run`), what
 * each clear pays everyone inside and the chest adds for a Fortune charge, the relics with their Shard Dust and how many
 * a clear brings a player alone near the boss's level, the guide's rewards, the Hatter's hats, and the boots its guide
 * upgrades.
 */
export type RelicInstance = {
  instance: string; guide: string; boss: number; bossLevel: number; run: string; pays: Cost; chest: number;
  relics: { id: number; dust: number; perClear: number }[]; rewards: RelicReward[];
  hats: { id: number; price: Cost[]; zeny: number; camp: string }[]; boots?: RelicBoots;
};

/**
 * The Temporal Boots' ladder (npc/custom/temporal_boots.txt): the plain pair, its six stats without and with a card
 * slot, then the enchants, four tiers for each kind, and the powers that follow the fourth tier.
 */
export type RelicBoots = {
  base: number; forms: number[]; slotted: number[]; stats: string[]; formPrice: Cost; swapPrice: Cost; slotPrice: Cost;
  kinds: string[]; enchants: number[]; enchantPrices: Cost[]; finals: number[]; finalPrice: Cost;
};

/** An upgrade the guide can give a pair: the rung and pick F_WebRelicBoots takes, what it adds, and its price. */
export type BootsUpgrade = { rung: number; pick: number; item: number; price: Cost };

/** Whether an item is a pair the guide upgrades. */
export const isBoots = (boots: RelicBoots, item: number) =>
  item === boots.base || boots.forms.includes(item) || boots.slotted.includes(item);

/** The upgrades a pair can take now, as F_BootsRung decides them. `cards` holds its enchants from the third slot on. */
export function bootsUpgrades(boots: RelicBoots, { itemId, cards }: Pick<ItemStack, "itemId" | "cards">): BootsUpgrade[] {
  const slotted = boots.slotted.includes(itemId);
  const form = (slotted ? boots.slotted : boots.forms).indexOf(itemId);
  const stats = boots.stats.map((_, pick) => ({ rung: 1, pick, item: (slotted ? boots.slotted : boots.forms)[pick],
    price: form < 0 ? boots.formPrice : boots.swapPrice })).filter(({ pick }) => pick !== form);
  if (form < 0) return stats;
  const tiers = boots.enchantPrices.length;
  const at = boots.enchants.indexOf(cards[3]);
  const next = Math.min(at < 0 ? 0 : at % tiers + 1, tiers - 1);
  return [...stats,
    ...(slotted ? [] : [{ rung: 2, pick: 0, item: boots.slotted[form], price: boots.slotPrice }]),
    ...boots.kinds.map((_, pick) => ({ rung: 3, pick, item: boots.enchants[pick * tiers + next],
      price: boots.enchantPrices[next] })).filter(({ item }) => item !== cards[3]),
    ...(at % tiers === tiers - 1 ? boots.finals.map((item, pick) => ({ rung: 4, pick, item, price: boots.finalPrice }))
      .filter(({ item }) => item !== cards[2]) : [])];
}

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

/** The Christmas event's Candy Cane, with the Shard Dust Santa gives for one while his shop is closed ($@CaneDust in
 * npc/custom/christmas.txt). */
export const CANDY_CANE = { id: 60016, dust: 1 };

/** Whether a web request's kind is one the Relics page sends. */
export const isRelicTrade = (kind: string) => ["RelicBuy", "RelicDust", "RelicBoots", "CaneDust"].includes(kind);
