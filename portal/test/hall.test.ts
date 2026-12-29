import assert from "node:assert/strict";
import { test } from "node:test";
import { hallBests, hallOpen, hallRecord, loadHall } from "../src/hall.ts";
import type { AccountCharacter } from "../src/store.ts";

test("hallRecord_ShouldGiveEachTrialsFavor_WhenGivenTheAccountsBits", () => {
  const numbers = new Map([["#HallBest", [235]], ["#HallFav", [0b10000001]], ["#HallCourses", [3]]]);
  assert.deepEqual(hallRecord(loadHall(), numbers), { best: 235, courses: 3,
    favors: [true, false, false, false, false, false, false, true] });
});

test("hallBests_ShouldListTheHeaviestFirst_WhenSomeHaveNeverWon", () => {
  const characters = ["Never", "Light", "Heavy"].map((name) => ({ name }) as AccountCharacter);
  assert.deepEqual(hallBests(characters, [0, 100, 235]).map(({ character }) => character.name), ["Heavy", "Light"]);
});

test("hallOpen_ShouldReadTheQuestsBit_WhenGivenTheAccountsLegacy", () => {
  assert.equal(hallOpen(new Map()), false);
  assert.equal(hallOpen(new Map([["#UnmadeLegacy", [8388608]]])), false);
  assert.equal(hallOpen(new Map([["#UnmadeLegacy", [16777216 + 1]]])), true);
});
