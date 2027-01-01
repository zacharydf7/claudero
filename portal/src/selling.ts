// Selling from the Storage page (#341): what a sale takes, what it asks about again and what it leaves alone, and how to
// buy something back. The game makes both as moves (npc/custom/moves.txt), to and from the hidden storage SOLD.

import { slotCards } from "./accountViews.ts";
import { headline } from "./databaseSearch.ts";
import { GARDEN_CHEST } from "./lockers.ts";
import { type Picked, placeNumber, SOLD } from "./moves.ts";
import { hasRank, type Held, KAFRA_SLOTS, type Place } from "./storage.ts";
import type { ItemMove, MoveLine, NewMove, SellChoice } from "./store.ts";

/** How long what's sold can be bought back, in hours, and how many of the latest sales ($@SoldHours and $@SoldSales). */
export const BUYBACK_HOURS = 24;
export const BUYBACK_SALES = 100;

/** The most stacks one sale takes: as many as SOLD holds. */
export const SALE_MOST = KAFRA_SLOTS;

/** The highest price a sale can ask again above: the most zeny there can be (MAX_ZENY in src/common/mmo.hpp). */
export const MAX_ZENY = 2_147_483_647;

/** How an account sells until it picks something else. */
export const SELL_CHOICE: SellChoice = { bank: false, above: 100_000 };

/** Why a sale asks again before it takes a stack, or "". */
export function askedWhy({ item, stack, price }: Held, above: number) {
  const line = headline(item);
  return hasRank(item) ? (/ Masterwork$/.test(line) ? "a Masterwork" : /Set: /.test(line) ? "a set item" : "a unique")
    : item?.type === "Card" ? "a card" : slotCards(stack).length ? "has cards in it"
    : stack.refine ? `refined to +${stack.refine}`
    : price > above ? `sells for more than ${above.toLocaleString("en-US")} each` : "";
}

/** A sale before somebody confirms it: what just goes, what it asks about again and why, and how many stacks stay: the
 * locked ones, those with cards and those no shop buys. */
export interface SalePlan {
  sure: Picked[];
  asks: (Picked & { why: string })[];
  locked: number;
  carded: number;
  unsold: number;
}

/** What a sale of the picked stacks would take. A sale in `bulk` leaves out gear with cards in it. */
export function planSale(picked: Picked[], above: number, bulk: boolean): SalePlan {
  const plan: SalePlan = { sure: [], asks: [], locked: 0, carded: 0, unsold: 0 };
  for (const each of picked) {
    const why = askedWhy(each.one, above);
    if (each.one.locked) plan.locked++;
    else if (!each.one.price) plan.unsold++;
    else if (bulk && slotCards(each.one.stack).length) plan.carded++;
    else if (why) plan.asks.push({ ...each, why });
    else plan.sure.push(each);
  }
  return plan;
}

/** What shops pay for some stacks, without anybody's Overcharge. */
export const saleTotal = (picked: Picked[]) => picked.reduce((sum, { one, amount }) => sum + one.price * amount, 0);

/** The moves that sell the picked stacks: one for each character whose bag or cart they're in, and one for the rest. */
export function salesOf(picked: Picked[], bank: boolean): NewMove[] {
  return [...Map.groupBy(picked, ({ one }) => one.place.charId ?? 0)].map(([charId, its]) => ({ charId, undoes: 0, bank,
    lines: its.map(({ one: { place, stack }, amount }, line) =>
      ({ line, from: placeNumber(place), to: SOLD, stack: stack.key!, amount })) }));
}

/** The stacks of a sale that can still be bought back, given the account's waiting moves. */
export const soldLines = (sale: ItemMove, waiting: ItemMove[]): MoveLine[] => sale.lines.filter(({ line, kept }) =>
  kept && !waiting.some((move) => move.undoes === sale.id && move.lines.some((one) => one.line === line)));

/** The move that buys `lines` of a sale back, to `target` or, for null, to where they were. What came out of the Garden
 * Chest, which only the garden fills, goes to Kafra storage. */
export const buyBack = (sale: ItemMove, lines: MoveLine[], target: Place | null, bank: boolean): NewMove => ({
  charId: target ? target.charId ?? 0 : sale.charId, undoes: sale.id, bank, lines: lines.map((sold) => ({ line: sold.line,
    from: SOLD, to: target ? placeNumber(target) : sold.from === GARDEN_CHEST ? 0 : sold.from, stack: sold.stack,
    amount: sold.kept })) });
