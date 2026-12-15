import assert from "node:assert/strict";
import { test } from "node:test";
import { optionText, slotCards, slotName } from "../src/accountViews.ts";
import { indexDatabase } from "../src/database.ts";

const STACK = { itemId: 1201, amount: 1, equip: 0, identified: true, refine: 0, broken: false, cards: [0, 0, 0, 0],
  options: [] as [number, number][], uniqueId: "0", favorite: false, rental: false, locks: 0 };

test("slotName_ShouldSayBothHands_WhenGivenATwoHandedWeapon", () => {
  assert.equal(slotName(0x22), "Both hands");
});

test("slotName_ShouldJoinTheSlots_WhenGivenAHeadgearCoveringTwo", () => {
  assert.equal(slotName(0x300), "Upper headgear and middle headgear");
});

test("slotCards_ShouldListNoCards_WhenGivenAForgedWeapon", () => {
  assert.deepEqual(slotCards({ ...STACK, cards: [0xff, 0x0103, 150000, 0] }), []);
});

test("slotCards_ShouldListNoCards_WhenGivenAPetEgg", () => {
  assert.deepEqual(slotCards({ ...STACK, cards: [0x0100, 1002, 0, 0] }), []);
});

test("slotCards_ShouldSkipEmptySlots_WhenGivenCards", () => {
  assert.deepEqual(slotCards({ ...STACK, cards: [4001, 0, 4001, 0] }), [4001, 4001]);
});

test("slotName_ShouldNameTheShadowSlot_WhenGivenShadowGear", () => {
  assert.equal(slotName(0x10000), "Shadow armor");
});

test("optionText_ShouldFillInTheValue_WhenGivenAPercentOption", () => {
  const database = indexDatabase({ items: [], monsters: [], maps: [], options: { 9: "MaxHP +%d%%" },
    mapNames: {}, acts: [], riftWeekly: 10 });
  assert.equal(optionText(database, 9, 12), "MaxHP +12%");
  assert.equal(optionText(database, 77, 3), "Bonus 77: 3");
});
