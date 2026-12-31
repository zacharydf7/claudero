// An account's collection of uniques, set pieces and Masterworks, for the Uniques page: what the Collector has logged
// (npc/custom/collections.txt), each item's rank, and what its ranks give now and next.

import { optionText } from "./accountViews.ts";
import { rankItem, rankStats, UNIQUE_RANKS } from "./calc/status.ts";
import {
  type CraftingData, effectText, itemTier, type OwnedCopy, ownEffects, refinedOption, reviewGear,
} from "./crafting.ts";
import { type Database, type DbItem, plainLine } from "./database.ts";
import { SLOTS } from "./databaseSearch.ts";
import type { ItemStack } from "./store.ts";
import { canWear, type UniqueData } from "./uniques.ts";

/** The first unique and set piece the Collector's bit fields count from ($@CollFirst), 31 to a word. */
const FIRST = { unique: 61001, set: 62001 };
const WORD = 31;

export type CollectionKind = "unique" | "set" | "masterwork";

/** An item of the collection: the set it belongs to ("" for none), its rank, how many copies the account has, and
 * whether it has ever had one. A Masterwork isn't logged, so only a copy or a rank tells. */
export interface CollectionItem {
  id: number;
  item: DbItem;
  kind: CollectionKind;
  set: string;
  tier: number;
  rank: number;
  copies: number;
  found: boolean;
}

/** What the collection page shows: `show` is "found", "missing", "owned" or "" for all, and the rest is "" or 0 for
 * any. */
export interface CollectionPick { show: string; kind: string; tier: number; slot: string; wearer: string }

/** The set a set piece belongs to, from the first line of its description, or "" for anything else. */
export const setOf = (item: DbItem | undefined) => /Set: (.+)$/.exec(plainLine(item?.description[0] ?? ""))?.[1] ?? "";

const isLogged = (words: number[], bit: number) => (words[Math.trunc(bit / WORD)] ?? 0) >> bit % WORD & 1;

/** Every unique, set piece and Masterwork, in the order of their IDs, without the ones nobody can get yet (`isHidden`)
 * and the account doesn't have. `rankOf` gives an item's rank, and `logged` has the words of #CollU and #CollS. */
export function collectionItems(data: CraftingData, db: Database, { uniques, setTiers }: UniqueData, copies: OwnedCopy[],
  rankOf: (id: number) => number, logged: { unique: number[]; set: number[] },
  isHidden: (id: number) => boolean): CollectionItem[] {
  const owned = new Map<number, number>();
  for (const { unique, count } of copies) owned.set(unique, (owned.get(unique) ?? 0) + count);
  const masterworks = [...new Set(data.salvage.masterworks.map(rankItem))];
  const all: [CollectionKind, number, number][] = [
    ...uniques.map(({ id, tier }): [CollectionKind, number, number] => ["unique", id, tier]),
    ...Object.entries(setTiers).map(([id, tier]): [CollectionKind, number, number] => ["set", Number(id), tier]),
    ...masterworks.map((id): [CollectionKind, number, number] => ["masterwork", id, itemTier(data, db, id, 0)])];
  return all.flatMap(([kind, id, tier]) => {
    const item = db.item.get(id);
    if (!item) return [];
    const rank = rankOf(id), have = owned.get(id) ?? 0;
    const found = rank > 0 || have > 0 || kind !== "masterwork" && !!isLogged(logged[kind], id - FIRST[kind]);
    if (!found && isHidden(id)) return [];
    return [{ id, item, kind, set: kind === "set" ? setOf(item) : "", tier, rank, copies: have, found }];
  });
}

/** Whether an item goes in a slot and somebody can wear it, "" for any of either. A set piece and a Masterwork pass for
 * any wearer: only a unique's are known. */
export function isFor({ uniques }: UniqueData, item: DbItem, slot: string, wearer: string) {
  const unique = wearer ? uniques.find(({ id }) => id === item.id) : undefined;
  return (!slot || !!SLOTS.find(({ value }) => value === slot)?.keeps(item)) && (!unique || canWear(unique, wearer));
}

/** Whether the page shows an item. */
export const inCollection = (data: UniqueData, { show, kind, tier, slot, wearer }: CollectionPick,
  one: CollectionItem) => (!show || (show === "owned" ? one.copies > 0 : one.found === (show === "found")))
  && (!kind || one.kind === kind) && (!tier || one.tier === tier) && isFor(data, one.item, slot, wearer);

/** One thing an item's ranks raise: what it is at its rank and at the next one that changes it. */
export interface RankLine { now: string; rank: number; next: string }

/** How many ranks ahead to look for a change: 1 in 1% steps shows within 100. */
const AHEAD = 100;

/** The copy of an item to show its rank lines for: the one that's worn or, of the others, refined the most. */
export const shownCopy = (copies: OwnedCopy[]) => copies.toSorted((a, b) =>
  Number(!!b.stack.equip) - Number(!!a.stack.equip) || b.stack.refine - a.stack.refine)[0];

/** How a line says that it has a rank rule of its own: what it does at rank 5, which each rank before it comes closer
 * to, and, for a bonus that doesn't grow with the others, what the ranks past 5 do to its limit. */
const AT_FULL = new RegExp(`\\bat rank ${UNIQUE_RANKS.full}\\b`);
const PAST_FULL = `. Each rank past ${UNIQUE_RANKS.full} adds 1% to that limit`;

/** The lines of a copy of a unique, set piece or Masterwork that its ranks raise, as they are at `rank` with that copy's
 * refine and gear step: its own effects, its rolled bonuses, and the All stats its ranks give from 10 on. Lines that
 * don't count on it now are left out, and an item the database doesn't have gives none. */
export function rankLines(data: CraftingData, db: Database, stack: ItemStack, rank: number): RankLine[] {
  const item = db.item.get(stack.itemId);
  if (!item) return [];
  const at = (of: number) => {
    const { scale, rolledScale } = reviewGear(data, db, stack, Infinity, of);
    const own = ownEffects(data, item, scale || 100, stack.refine).filter(({ on }) => on).map((effect) =>
      ({ raised: effect.parts.some((part) => typeof part !== "string"), text: effectText(effect) }));
    const more = own.some(({ text }) => text.includes(PAST_FULL)) ? Math.max(0, of - UNIQUE_RANKS.full) : 0;
    return [...own.map(({ raised, text }) => ({ raised, text: text.replace(PAST_FULL, "")
      .replace(/(?<=up to \+)\d+/, (most) => String(Number(most) + more)) })),
      ...stack.options.map(([option, value]) =>
        ({ raised: false, text: optionText(db, option, refinedOption(data, rolledScale, option, value)) }))];
  };
  const lines = at(rank).map(({ raised, text }) => ({ raised, now: text, rank: 0, next: "" }));
  for (let of = rank + 1; of <= rank + AHEAD && lines.some((line) => !line.rank); of++) {
    for (const [i, { text }] of at(of).entries()) {
      const line = lines[i], changes = text !== line.now, closer = of <= UNIQUE_RANKS.full && AT_FULL.test(line.now);
      if (line.rank || !changes && !closer) continue;
      line.rank = of;
      const step = of === UNIQUE_RANKS.full ? `The full rank ${of} effect`
        : `A step closer to what it does at rank ${UNIQUE_RANKS.full}`;
      line.next = [...closer ? [step] : [], ...changes ? [text] : []].join(". ");
    }
  }
  const stats = rankStats(rank);
  return [...lines.filter((line) => line.raised || line.rank).map(({ raised, ...line }) => line),
    { now: stats ? `All stats +${stats}` : "", rank: UNIQUE_RANKS.full * (stats + 2), next: `All stats +${stats + 1}` }];
}
