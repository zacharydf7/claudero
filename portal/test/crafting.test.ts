import assert from "node:assert/strict";
import { test } from "node:test";
import { craftedRange, loadCrafting, poolShares, type AffixFamily, type CraftingData } from "../src/crafting.ts";

const family = (name: string, options: number[], weight: number, ranges = [10, 20, 0, 0, 0, 0, 0, 0]): AffixFamily =>
  ({ name, options, weights: [weight, ...Array(10).fill(0)], ranges, exclusive: false, skill: false });
// In pool 0, A is three times as likely as B, and C never rolls.
const DATA: CraftingData = { ...loadCrafting(),
  families: [family("B", [3], 1), family("A", [1, 2], 3), family("C", [4], 0)] };

const near = (actual: number, expected: number) => assert.ok(Math.abs(actual - expected) < 1e-9, `${actual}`);

test("poolShares_ShouldShareByWeightLikeliestFirst_WhenGivenNoCatalyst", () => {
  const { families, options } = poolShares(DATA, 0);
  assert.deepEqual(families.map((share) => [share.family.name, share.share, share.withCatalyst]),
    [["A", 0.75, 0.75], ["B", 0.25, 0.25]]);
  assert.deepEqual(options, []);
});

test("poolShares_ShouldPickOneRollInThreeFromTheGroupsRolledOptions_WhenGivenACatalyst", () => {
  // Option 4 is C's, which pool 0 never rolls, so only 2 and 3 are open.
  const { families, options } = poolShares(DATA, 0, [2, 3, 4]);
  near(families[0].withCatalyst, 1 / 6 + 0.75 * 2 / 3);
  near(families[1].withCatalyst, 1 / 6 + 0.25 * 2 / 3);
  assert.deepEqual(options.map((entry) => entry.option), [2, 3]);
  near(options[0].share, 0.375);
  near(options[0].withCatalyst, 1 / 6 + 0.375 * 2 / 3);
});

test("poolShares_ShouldLeaveTheSharesAlone_WhenGivenACatalystThePoolDoesntRoll", () => {
  const { families, options } = poolShares(DATA, 0, [4]);
  assert.deepEqual(options, []);
  assert.deepEqual(families.map((share) => share.withCatalyst), [0.75, 0.25]);
});

test("craftedRange_ShouldRunFromTheMiddleToAQuarterPastTheTop_WhenGivenATier", () => {
  assert.deepEqual(craftedRange(family("A", [1], 1, [0, 0, 10, 20, 0, 0, 0, 0]), 2), [15, 25]);
  assert.deepEqual(craftedRange(family("A", [1], 1, [1, 2, 0, 0, 0, 0, 0, 0]), 1), [2, 3]);
});
