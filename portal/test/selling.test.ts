import assert from "node:assert/strict";
import test from "node:test";
import { loadCrafting } from "../src/crafting.ts";
import { loadDatabase } from "../src/database.ts";
import { lineResult, moveText, moveZeny, type Picked, SOLD, undoOf } from "../src/moves.ts";
import { askedWhy, buyBack, planSale, salesOf, saleTotal, SELL_CHOICE, soldLines } from "../src/selling.ts";
import { heldStacks, type Place } from "../src/storage.ts";
import type { ItemMove, ItemStack, MoveLine } from "../src/store.ts";

const DB = loadDatabase(), CRAFTING = loadCrafting();
const JELLOPY = 909, KNIFE = 1201, PORING_CARD = 4001, LOST_EYE = 60763, UNIQUE = 61001, SET_ITEM = 62022,
  MASTERWORK = 67000;

const stack = (rowId: number, itemId: number, more: Partial<ItemStack> = {}): ItemStack => ({ itemId, amount: 1, equip: 0,
  identified: true, refine: 0, step: 0, broken: false, cards: [0, 0, 0, 0], options: [], uniqueId: String(rowId),
  favorite: false, rental: false, locks: 0, moved: -1, rowId, key: `${itemId}:1:${rowId}`, ...more });
const place = (id: string, ...items: ItemStack[]): Place => ({ id, kind: id.startsWith("bag") ? "bag" : "storage",
  name: `[${id}]`, slots: 600, used: items.length, charId: Number(id.split("-")[1] ?? 0) || null, items });
type Rest = Parameters<typeof heldStacks> extends [unknown, unknown, unknown, ...infer More] ? More : never;
const picked = (places: Place[], ...rest: Rest): Picked[] =>
  heldStacks(CRAFTING, DB, places, ...rest).map((one) => ({ one, amount: one.stack.amount }));
const rows = (picks: Picked[]) => picks.map(({ one }) => one.stack.rowId);
const sold = (line: number, more: Partial<MoveLine> = {}): MoveLine => ({ line, from: 4, to: SOLD,
  stack: `${JELLOPY}:1:0`, amount: 50, moved: 50, reason: 0, price: 3, kept: 50, ...more });
const sale = (lines: MoveLine[], more: Partial<ItemMove> = {}): ItemMove => ({ id: 7, charId: 0, undoes: 0, bank: false,
  lines, createdAt: new Date(0), doneAt: new Date(0), waits: 0, ...more });

test("askedWhy_ShouldNameTheReason_WhenAStackNeedsASecondYes", () => {
  const why = (itemId: number, more: Partial<ItemStack> = {}) =>
    askedWhy(picked([place("0", stack(1, itemId, more))])[0].one, SELL_CHOICE.above);
  assert.deepEqual([UNIQUE, SET_ITEM, MASTERWORK, PORING_CARD].map((id) => why(id)),
    ["a unique", "a set item", "a Masterwork", "a card"]);
  assert.equal(why(KNIFE, { refine: 7 }), "refined to +7");
  assert.equal(why(KNIFE, { cards: [PORING_CARD, 0, 0, 0] }), "has cards in it");
  assert.equal(why(LOST_EYE), "sells for more than 100,000 each");
  assert.deepEqual([why(KNIFE), why(JELLOPY, { amount: 30_000 })], ["", ""]);
});

test("planSale_ShouldLeaveWhatMustStay_WhenEverythingIsSoldAtOnce", () => {
  const all = picked([place("0", stack(1, JELLOPY, { amount: 9 }), stack(2, KNIFE), stack(3, KNIFE, { refine: 4 }),
    stack(4, KNIFE, { cards: [PORING_CARD, 0, 0, 0] }), stack(5, KNIFE, { rental: true }),
    stack(6, KNIFE, { bound: 1 }))], { locks: [{ itemId: KNIFE, copy: "#2" }] });
  const { sure, asks, ...left } = planSale(all, SELL_CHOICE.above, true);
  assert.deepEqual([rows(sure), rows(asks)], [[1], [3]]);
  // A rental and what's bound to somebody bring in nothing.
  assert.deepEqual(left, { locked: 1, carded: 1, unsold: 2 });
  // One that somebody ticked asks again instead of staying.
  assert.deepEqual(rows(planSale(all, SELL_CHOICE.above, false).asks), [3, 4]);
});

test("salesOf_ShouldMakeASaleForEachCharacter_WhenBagsAreInIt", () => {
  const all = picked([place("0", stack(1, JELLOPY, { amount: 300 })), place("bag-3", stack(2, KNIFE)),
    place("4", stack(3, KNIFE))]);
  const moves = salesOf([{ ...all[0], amount: 20 }, all[1], all[2]], true);
  assert.deepEqual(moves.map(({ charId, bank, lines }) => [charId, bank, lines.map(({ line, from, to, amount }) =>
    [line, from, to, amount])]), [[0, true, [[0, 0, SOLD, 20], [1, 4, SOLD, 1]]], [3, true, [[0, -2, SOLD, 1]]]]);
  assert.equal(saleTotal([{ ...all[0], amount: 20 }]), 20 * DB.item.get(JELLOPY)!.sell!);
});

test("buyBack_ShouldTakeWhatIsKept_WhenSomeWasBoughtBackAlready", () => {
  const made = sale([sold(0, { kept: 0 }), sold(1, { kept: 20 }), sold(2), sold(3, { from: 14 })]);
  const waiting = sale([sold(2, { from: SOLD, to: 4, moved: null })], { undoes: 7, doneAt: null });
  const lines = soldLines(made, [waiting]);
  assert.deepEqual(lines.map(({ line }) => line), [1, 3]);
  // It keeps the line numbers, which the game finds the prices by. Only the garden fills the Garden Chest.
  assert.deepEqual(buyBack(made, lines, null, false), { charId: 0, undoes: 7, bank: false, lines: [
    { line: 1, from: SOLD, to: 4, stack: "909:1:0", amount: 20 },
    { line: 3, from: SOLD, to: 0, stack: "909:1:0", amount: 50 }] });
  // In a bag, it's about that character.
  const { charId, bank, lines: [one] } = buyBack(made, lines, place("bag-3"), true);
  assert.deepEqual([charId, bank, one.to], [3, true, -2]);
  assert.equal(buyBack(sale([sold(0, { from: -2 })], { charId: 5 }), [sold(0)], null, false).charId, 5);
});

test("moveText_ShouldTellSalesFromMoves_WhenGivenEither", () => {
  const places = [place("0"), place("4")], made = sale([sold(0, { price: 1000 })]);
  assert.equal(moveText(DB, made, places), "Sale: Jellopy ×50 from [4]");
  assert.equal(moveText(DB, sale([sold(0, { from: SOLD, to: 0 })]), places), "Buyback: Jellopy ×50 to [0]");
  assert.equal(moveZeny(made), 50_000);
  assert.equal(undoOf(made), null);
});

test("lineResult_ShouldGiveASalesReason_WhenItDidNotSell", () => {
  const why = (reason: number, more: Partial<MoveLine> = {}) => lineResult(sold(0, { moved: 0, reason, ...more }));
  assert.match(why(2), /can't be sold/);
  assert.match(why(2, { to: 4 }), /can't go there/);
  assert.match(why(6), /more zeny than there's room for/);
  assert.match(why(7, { from: SOLD, to: 4 }), /more zeny than the character or bank/);
});
