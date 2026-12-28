import assert from "node:assert/strict";
import { test } from "node:test";
import { rootOpen, rootReached, rootRecord, rootStarts } from "../src/root.ts";

test("rootRecord_ShouldGiveFloors_WhenGivenTheAccountsBits", () => {
  const numbers = new Map([["#RootBest", [47]], ["#RootTied", [0b10010]], ["#RootLetters", [0b1000000110]]]);
  assert.deepEqual(rootRecord(numbers), { best: 47, lanterns: [15, 45], letters: [5, 10, 45] });
});

test("rootStarts_ShouldOpenEverySecondLandingAndTheAccountsOwn_WhenItHasPassedThem", () => {
  assert.deepEqual(rootStarts({ best: 4, lanterns: [], letters: [] }), [1]);
  assert.deepEqual(rootStarts({ best: 29, lanterns: [5, 25], letters: [] }), [1, 6, 11, 21, 26]);
});

test("rootStarts_ShouldOpenALantern_WhenItIsDeeperThanTheAccountHasFinished", () => {
  assert.deepEqual(rootStarts({ best: 3, lanterns: [15], letters: [] }), [1, 16]);
});

test("rootReached_ShouldBeTheDeepestOfAll_WhenALanternOrLetterIsBelowTheBestFloor", () => {
  assert.equal(rootReached({ best: 7, lanterns: [5], letters: [5] }), 7);
  assert.equal(rootReached({ best: 3, lanterns: [15], letters: [] }), 15);
  assert.equal(rootReached({ best: 3, lanterns: [15], letters: [20] }), 20);
});

test("rootOpen_ShouldReadTheQuestsBit_WhenGivenTheAccountsLegacy", () => {
  assert.equal(rootOpen(new Map()), false);
  assert.equal(rootOpen(new Map([["#UnmadeLegacy", [2048]]])), false);
  assert.equal(rootOpen(new Map([["#UnmadeLegacy", [4096 + 1]]])), true);
});
