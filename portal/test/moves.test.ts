import assert from "node:assert/strict";
import test from "node:test";
import { lineResult, lineText, lockOf, moveText, planMove, stackName, undoOf, waitsFor } from "../src/moves.ts";
import { type Held, heldStacks, type Place } from "../src/storage.ts";
import type { AccountCharacter, ItemMove, ItemStack, MoveLine } from "../src/store.ts";
import { loadCrafting } from "../src/crafting.ts";
import { loadDatabase } from "../src/database.ts";

const DB = loadDatabase(), CRAFTING = loadCrafting();
const JELLOPY = 909, KNIFE = 1201, FLY_WING = 601;

const stack = (rowId: number, itemId: number, amount = 1, more: Partial<ItemStack> = {}): ItemStack => ({ itemId, amount,
  equip: 0, identified: true, refine: 0, step: 0, broken: false, cards: [0, 0, 0, 0], options: [], uniqueId: "0",
  favorite: false, rental: false, locks: 0, moved: -1, rowId, key: `${itemId}:1:${more.refine ?? 0}`, ...more });
const place = (id: string, items: ItemStack[], slots = 600): Place => ({ id, kind: id.startsWith("bag") ? "bag"
  : id.startsWith("cart") ? "cart" : "storage", name: `[${id}]`, slots, used: items.length,
  charId: Number(id.split("-")[1] ?? 0) || null, items });
const kafra = place("0", [stack(1, JELLOPY, 300), stack(2, KNIFE), stack(3, KNIFE, 1, { refine: 7 }),
  stack(4, FLY_WING, 50)]);
const picks = (from: Place, ...rowIds: number[]) => heldStacks(CRAFTING, DB, [from]).filter(({ stack: { rowId } }) =>
  rowIds.includes(rowId!)).map((one: Held) => ({ one, amount: one.stack.amount }));
const plan = (...args: Parameters<typeof planMove> extends [unknown, ...infer Rest] ? Rest : never) => {
  const made = planMove(DB, ...args);
  assert.ok(typeof made === "object", String(made));
  return made;
};
const line = (more: Partial<MoveLine> = {}): MoveLine => ({ line: 0, from: 0, to: 4, stack: `${JELLOPY}:1:0`,
  amount: 300, moved: 300, reason: 0, price: 0, kept: 0, ...more });
const move = (lines: MoveLine[], more: Partial<ItemMove> = {}): ItemMove => ({ id: 7, charId: 0, undoes: 0, bank: false,
  lines, createdAt: new Date(0), doneAt: new Date(0), waits: 0, ...more });
const suyin = { charId: 1, name: "Suyin", online: false } as AccountCharacter;

test("planMove_ShouldNeedNoSlot_WhenAStackJoinsAnotherOfItsKind", () => {
  const locker = place("4", [stack(1, JELLOPY, 10), stack(2, KNIFE)], 100);
  const { needs, free, moves } = plan(picks(kafra, 1, 2, 4), locker, false);
  // The Jellopies join the ones there. Knives don't stack.
  assert.deepEqual([needs, free], [2, 98]);
  assert.deepEqual(moves[0].lines.map(({ from, to, stack, amount }) => [from, to, stack, amount]),
    [[0, 4, "909:1:0", 300], [0, 4, "1201:1:0", 1], [0, 4, "601:1:0", 50]]);
});

test("planMove_ShouldSayHowMuchRoomItNeeds_WhenThePlaceIsTooFull", () => {
  const small = place("4", [stack(1, JELLOPY, 10)], 2), picked = picks(kafra, 1, 2, 3, 4);
  const { needs, free } = plan(picked, small, false);
  assert.deepEqual([needs, free], [3, 1]);
  // With what fits: the first that needs a slot, and what joins another stack.
  assert.deepEqual(plan(picked, small, true).moves[0].lines.map(({ stack }) => stack), ["909:1:0", "1201:1:0"]);
});

test("planMove_ShouldMakeAMoveForEachCharacter_WhenItsAboutBags", () => {
  const bag = place("bag-1", [stack(1, FLY_WING, 9)]), cart = place("cart-2", [stack(1, FLY_WING, 9)]);
  const { moves } = plan([...picks(bag, 1), ...picks(cart, 1), ...picks(kafra, 1)], place("4", []), false);
  assert.deepEqual(moves.map(({ charId, lines }) => [charId, lines[0].from]), [[1, -2], [2, -1], [0, 0]]);
  // To a bag, a move is about its character.
  assert.deepEqual(plan(picks(kafra, 1), bag, false).moves.map(({ charId, lines }) => [charId, lines[0].to]), [[1, -2]]);
});

test("planMove_ShouldRefuse_WhenTheGameCouldNotDoIt", () => {
  const refused = (from: Place, to: Place) => planMove(DB, picks(from, 1), to, false);
  assert.match(String(refused(place("bag-1", [stack(1, FLY_WING)]), place("bag-2", []))), /straight from \[bag-1\] to/);
  assert.match(String(refused(kafra, place("14", []))), /Garden Chest/);
  assert.match(String(refused(kafra, kafra)), /in \[0\] already/);
  assert.match(String(planMove(DB, [], kafra, false)), /First tick the items/);
});

test("heldStacks_ShouldMarkWhatIsLockedOrOnItsWay_WhenGivenLocksAndMoves", () => {
  const unique = stack(5, KNIFE, 1, { uniqueId: "77" });
  const held = heldStacks(CRAFTING, DB, [place("0", [...kafra.items, unique]), place("4", [stack(1, JELLOPY, 5)])],
    { locks: [{ itemId: JELLOPY, copy: "" }, { itemId: KNIFE, copy: "#77" }, { itemId: KNIFE, copy: "1201:1:7" }],
      waiting: [move([line({ moved: null })], { doneAt: null })] });
  assert.deepEqual(held.map((one) => [stackName(one), one.locked, one.moving]), [["0.1", "every", true],
    ["0.2", "", false], ["0.3", "this", false], ["0.4", "", false], ["0.5", "this", false], ["4.1", "every", false]]);
  assert.equal(lockOf([{ itemId: KNIFE, copy: "#77" }], KNIFE, { ...unique, refine: 9, key: "changed" }), "this");
});

test("undoOf_ShouldSendBackWhatMoved_WhenAMoveIsDone", () => {
  const done = move([line({ moved: 200 }), line({ stack: "1201:1:0", moved: 0, reason: 3 }), line({ from: 14 })]);
  assert.deepEqual(undoOf(done), { charId: 0, undoes: 7, bank: false,
    lines: [{ line: 0, from: 4, to: 0, stack: "909:1:0", amount: 200 }] });
  assert.equal(undoOf(move([line({ moved: 0, reason: 1 })])), null);
});

test("waitsFor_ShouldSayWhy_WhenAMoveHasNotBeenMade", () => {
  const says = (more: Partial<ItemMove>, online: boolean) =>
    waitsFor(move([line({ moved: null })], { doneAt: null, ...more }), [{ ...suyin, online }]);
  assert.equal(says({}, false), "Waiting for one of your characters to log in.");
  assert.equal(says({ charId: 1, waits: 1 }, false), "Waiting for Suyin to log in.");
  assert.equal(says({ charId: 1, waits: 1 }, true), "Waiting for Suyin to be in a town or camp.");
  assert.match(says({ waits: 2 }, true), /close the storage/);
  assert.match(says({ waits: 4 }, true), /finish the conversation/);
  assert.match(says({}, true), /in a few seconds/);
});

test("moveText_ShouldNameWhatWentWhere_WhenGivenAMove", () => {
  const places = [kafra, place("4", []), place("bag-1", [])];
  assert.equal(moveText(DB, move([line()]), places), "Jellopy ×300 from [0] to [4]");
  assert.equal(moveText(DB, move([line({ from: -2 }), line()], { charId: 1 }), places), "2 stacks from 2 places to [4]");
  assert.equal(moveText(DB, move([line({ from: -2, to: 5 })], { charId: 9 }), places),
    "Jellopy ×300 from a bag to Locker 1");
  assert.equal(lineText(DB, line({ stack: "1201:1:7", amount: 1 })), "+7 Knife");
  assert.deepEqual([line(), line({ moved: 20, reason: 1 }), line({ moved: 1, reason: 1 }),
    line({ moved: 0, reason: 4 }), line({ moved: 0, reason: 5 })].map(lineResult),
  ["", "only went through in part, since just 20 were left", "only went through in part, since just 1 was left",
    "was too heavy", "couldn't move because the character had no cart equipped"]);
});
