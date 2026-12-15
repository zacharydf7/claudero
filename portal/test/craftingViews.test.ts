import assert from "node:assert/strict";
import { test } from "node:test";
import { loadCrafting, type GearReview } from "../src/crafting.ts";
import { nextSteps } from "../src/craftingViews.ts";
import { indexDatabase } from "../src/database.ts";

const DATA = loadCrafting();
// The shards and Tempering Stones, by their real IDs, and a refinable cap and an unrefinable ring.
const named = (id: number, name: string, refineable?: true) =>
  ({ id, name, type: "Armor", weight: 1, description: [], ...(refineable ? { refineable } : {}) });
const DB = indexDatabase({ items: [
  named(60001, "Awakening Shard"), named(60002, "Growth Shard"), named(60003, "Ascension Shard"),
  named(60004, "Turmoil Shard"), named(60005, "Radiant Shard"), named(60007, "Corruption Shard"),
  named(60008, "Socket Shard"), named(60051, "Rough Tempering Stone"), named(60052, "Tempering Stone"),
  named(2220, "Cap", true), named(2601, "Ring"),
], monsters: [], maps: [], options: {}, mapNames: {}, acts: [], riftWeekly: 0 });
const CAP = { itemId: 2220, amount: 1, equip: 0x100, identified: true, refine: 0, broken: false, cards: [0, 0, 0, 0],
  options: [] as [number, number][], uniqueId: "0", favorite: false, rental: false, locks: 0 };
const REVIEW: GearReview = { fixed: false, unique: false, tier: 1, bonuses: [], corruption: null, canSocket: false };
const bonuses = (n: number) => Array.from({ length: n }, (_, i) => ({ option: i + 1, value: 1, best: null }));
const ring = (review: Partial<GearReview>) =>
  nextSteps(DATA, DB, { ...CAP, itemId: 2601 }, { ...REVIEW, ...review }, 0);

test("nextSteps_ShouldNameTheShardForTheNextBonus_WhenGivenEachBonusCount", () => {
  assert.deepEqual(ring({}), ["Awakening Shard: adds its first bonus."]);
  assert.deepEqual(ring({ bonuses: bonuses(1) }), ["Growth Shard: adds a second bonus."]);
  assert.deepEqual(ring({ bonuses: bonuses(2) }), ["Ascension Shard: adds a third bonus."]);
  assert.deepEqual(ring({ bonuses: bonuses(3) }), ["Ascension Shard: adds a fourth bonus."]);
  assert.deepEqual(ring({ bonuses: bonuses(4) }),
    ["It has all 4 bonuses: a Turmoil Shard swaps one for a new one, and a Radiant Shard rerolls every value."]);
});

test("nextSteps_ShouldOfferOnlyWhatTakesToSetPower_WhenGivenAUniqueOrAMythic", () => {
  assert.deepEqual(ring({ fixed: true, unique: true, canSocket: true }), ["Its power is set, so most shards won't "
    + "take to it: a Corruption Shard still works, and a Radiant Shard rerolls its bonuses within their ranges.",
  "A Socket Shard opens another card slot."]);
  assert.deepEqual(ring({ fixed: true }), ["Its power is set, so most shards won't take to it: a Corruption Shard "
    + "still works."]);
});

test("nextSteps_ShouldOfferNothingButRefining_WhenGivenACorruptedItem", () => {
  assert.deepEqual(nextSteps(DATA, DB, CAP, { ...REVIEW, corruption: [245, 0], canSocket: true }, 0),
    ["It's corrupted, so no shard or Essence will change it again.",
      "Refining to +1: always works, with a Rough Tempering Stone and 500 zeny."]);
});

test("nextSteps_ShouldGiveTheNextRefinesOddsStoneAndFee_WhenGivenARefinableItem", () => {
  const refine = (refine: number, hallBonus: number) => nextSteps(DATA, DB, { ...CAP, refine }, REVIEW, hallBonus)[1];
  assert.equal(refine(4, 0), "Refining to +5: 75% chance, with a Tempering Stone and 12,500 zeny.");
  assert.equal(refine(4, 30), "Refining to +5: always works, with a Tempering Stone and 12,500 zeny.");
  assert.equal(refine(10, 0), undefined);
});
