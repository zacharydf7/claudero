import assert from "node:assert/strict";
import { test } from "node:test";
import {
  bonusesAt, donations, hallBonus, levelText, loadHall, storageTabs, trophiesHave, weeklyMaterial, type HallData,
} from "../src/hall.ts";

const STACK = { itemId: 909, amount: 1, equip: 0, identified: true, refine: 0, step: 0, broken: false,
  cards: [0, 0, 0, 0],
  options: [] as [number, number][], uniqueId: "0", favorite: false, rental: false, locks: 0, moved: -1 };
const HALL: HallData = { ...loadHall(), bonuses: ["+# STR", "+#% ATK"],
  levels: [0, 1, 2, 3, 4].map(() => [[[0, 1]], [[1, 2], [0, 1]], [[1, 3]]]),
  materials: [[1002, 0, 5], [909, 4, 1], [938, 2, 25]], weekly: [909, 938],
  trophies: [{ mob: 31002, venture: 0, where: "", race: "Brute", pct: 1 },
    { mob: 31430, venture: 1, where: "", race: "Demon", pct: 2 }] };

test("weeklyMaterial_ShouldPickTheGamesMaterialAndEndOnMonday_WhenGivenAThursday", () => {
  // Thursday 2026-12-24 is in week 2973, counting from Monday 1969-12-29, and 2973 * 7919 is odd.
  const { item, ends } = weeklyMaterial(HALL, Date.UTC(2026, 11, 24, 12) / 1000);
  assert.equal(item, 938);
  assert.equal(new Date(ends * 1000).toISOString(), "2026-12-28T00:00:00.000Z");
});

test("bonusesAt_ShouldSumEachBonusInTheGamesOrder_WhenGivenALevel", () => {
  assert.deepEqual(bonusesAt(HALL, 0, 3), ["+2 STR", "+5% ATK"]);
  assert.equal(levelText(HALL, 0, 2), "+2% ATK, +1 STR");
});

test("hallBonus_ShouldSumTheBonusOverEveryBuildingsLevels_WhenGivenLevels", () => {
  // Levels 1 to 3 of every building give 0, 2 and 3% ATK.
  assert.equal(hallBonus(HALL, [3, 0, 2, 0, 1], 1), 5 + 2);
});

test("donations_ShouldHalveOtherBuildingsMaterialsRoundingUp_WhenGivenTheStorehouse", () => {
  const storage = [{ ...STACK, itemId: 1002, amount: 3 }, { ...STACK, itemId: 1002, amount: 2 },
    { ...STACK, itemId: 909, amount: 7 }, { ...STACK, itemId: 4001, amount: 9 }];
  assert.deepEqual(donations(HALL, 4, storage, 909), [{ item: 909, amount: 7, half: false, supplies: 14 },
    { item: 1002, amount: 5, half: true, supplies: 13 }]);
  assert.deepEqual(donations(HALL, 0, storage, 909), [{ item: 1002, amount: 5, half: false, supplies: 25 }]);
});

test("storageTabs_ShouldSumTheTabBonusUpToThree_WhenGivenAStorehouseLevel", () => {
  const tabs = { ...HALL, tabBonus: 1 };
  assert.deepEqual([0, 1, 2, 3].map((level) => storageTabs(tabs, level)), [0, 0, 2, 3]);
});

test("trophiesHave_ShouldCountKillsAndVenturesWithAllStars_WhenGivenRecords", () => {
  const ventures = [{ venture: 1, stars: 31, clears: 1, bestTime: 0, bestTier: 0 }];
  assert.deepEqual(trophiesHave(HALL, new Map([[31002, 1]]), ventures), [true, true]);
  assert.deepEqual(trophiesHave(HALL, new Map(), [{ ...ventures[0], stars: 15 }]), [false, false]);
});
