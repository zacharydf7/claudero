import assert from "node:assert/strict";
import { test } from "node:test";
import { loadParagon, resetCost, topLevel } from "../src/paragon.ts";

// 2026-12-14 12:00 UTC is a Monday, in the game's week number 2972 (weeks start on Monday at midnight UTC).
const MONDAY_NOON = Date.UTC(2026, 11, 14, 12) / 1000;

test("topLevel_ShouldStopAt50OnAThirdClassAndReachTheCapOnAFourth_WhenGivenAClass", () => {
  const data = loadParagon();
  // Rune Knight, Rebellion, Dragon Knight, Night Watch and Spirit Handler.
  assert.deepEqual([4054, 4215, 4252, 4306, 4308].map((classId) => topLevel(data, classId)),
    [50, 50, data.cap, data.cap, data.cap]);
});

test("resetCost_ShouldBeFree_WhenGivenFewerThanFiveResets", () => {
  assert.equal(resetCost({ resets: 4, paid: 0, week: 0 }, MONDAY_NOON), 0);
});

test("resetCost_ShouldAdd25ForEachPaidReset_WhenGivenThisWeeksCount", () => {
  assert.equal(resetCost({ resets: 7, paid: 2, week: 2972 }, MONDAY_NOON), 100);
});

test("resetCost_ShouldStartOver_WhenGivenLastWeeksCount", () => {
  assert.equal(resetCost({ resets: 7, paid: 2, week: 2971 }, MONDAY_NOON), 50);
});

test("resetCost_ShouldKeepThisWeeksCount_WhenGivenSundayNight", () => {
  // Sunday night is still week 2971.
  assert.equal(resetCost({ resets: 7, paid: 2, week: 2971 }, MONDAY_NOON - 13 * 3600), 100);
});
