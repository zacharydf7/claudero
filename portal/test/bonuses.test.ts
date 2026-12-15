import assert from "node:assert/strict";
import { test } from "node:test";
import {
  bonusTotals, hallBonuses, legacyBonuses, legacyNeed, legacyNext, legacyReward, loadBonuses, masteryBonuses,
  masteryLines, parseBonus,
} from "../src/bonuses.ts";
import { loadHall } from "../src/hall.ts";

const DATA = loadBonuses();

test("parseBonus_ShouldReadEitherWording_WhenGivenAnAmountBeforeOrAfterTheName", () => {
  assert.deepEqual(parseBonus("STR +3"), { label: "STR", percent: false, amount: 3 });
  assert.deepEqual(parseBonus("+3% ATK"), { label: "ATK", percent: true, amount: 3 });
  assert.deepEqual(parseBonus("-2% cast time"), { label: "Cast time", percent: true, amount: -2 });
  assert.deepEqual(parseBonus("Damage and magic damage against Boss monsters +5%"),
    { label: "Damage against bosses", percent: true, amount: 5 });
  assert.equal(parseBonus("Weapon can't break"), null);
});

test("bonusTotals_ShouldSumEachBonusAndCreditEachSource_WhenGivenSources", () => {
  assert.deepEqual(bonusTotals([{ name: "A", texts: ["STR +2", "Max HP +3%", "the title Legend"] },
    { name: "B", texts: ["+1 STR", "STR +1", "Max HP +1", "LUK +0"] }]), [
    { label: "STR", percent: false, amount: 4, parts: [{ name: "A", amount: 2 }, { name: "B", amount: 2 }] },
    { label: "Max HP", percent: true, amount: 3, parts: [{ name: "A", amount: 3 }] },
    { label: "Max HP", percent: false, amount: 1, parts: [{ name: "B", amount: 1 }] },
  ]);
});

test("bonusTotals_ShouldMergeTheSameBonusAndSpreadAllStats_WhenGivenDifferentWordings", () => {
  const totals = bonusTotals([{ name: "A", texts: ["All stats +1", "STR +1", "Ranged physical damage +3%",
    "Damage taken -3%", "experience from monsters +10%", "Physical damage against bosses +6%"] },
  { name: "B", texts: ["Ranged damage +2%", "-1% damage taken from monsters", "EXP +2%", "+2% potion healing",
    "HP from healing items +5%", "Damage against bosses +1%", "+2% HP and SP regen", "SP regen +3%"] }]);
  assert.deepEqual(totals.map((total) => [total.label, total.amount]), [["STR", 2], ["AGI", 1], ["VIT", 1],
    ["INT", 1], ["DEX", 1], ["LUK", 1], ["Ranged damage", 5], ["Damage taken from monsters", -4], ["EXP", 12],
    ["Physical damage against bosses", 6], ["HP from healing items", 7], ["SP from healing items", 2],
    ["Damage against bosses", 1], ["HP regen", 2], ["SP regen", 5]]);
});

test("masteryBonuses_ShouldAddOnlyThePlainPerks_WhenGivenThirdRanks", () => {
  // Knight's and Monk's third ranks: movement speed is a plain bonus, Monk's spirit spheres aren't.
  const ranks = Array(18).fill(0);
  ranks[0] = 3;
  ranks[7] = 3;
  assert.deepEqual(masteryBonuses(DATA, ranks), ["Max HP +6%", "movement speed +10%", "ASPD +6%"]);
});

test("hallBonuses_ShouldAddTheTrophyRoom_WhenGivenTrophies", () => {
  const hall = loadHall();
  // A step of trophies gives damage against bosses +1%; the Forge's first level gives STR +1.
  assert.deepEqual(hallBonuses(hall, [1, 0, 0, 0, 0], hall.trophyStep * 2 + 1),
    ["+1 STR", "Damage against bosses +2%"]);
});

test("legacyNeed_ShouldGrowWithTheLevelUntil100_WhenGivenALevel", () => {
  assert.deepEqual([1, 4, 100, 150].map(legacyNeed), [500, 4000, 500000, 500000]);
});

test("legacyReward_ShouldFollowTheCycleAndTheMilestones_WhenGivenALevel", () => {
  assert.deepEqual([1, 2, 8, 12, 7, 17, 10, 110, 115, 120, 210].map((level) => legacyReward(DATA, level)),
    ["EXP +1%", "STR +1", "AGI +1", "VIT +1", "Movement speed +1%", "HP and SP regen +1%",
      "Damage against all monsters +2%", "EXP +1%", "", "Item Find +1%", ""]);
  assert.deepEqual(legacyNext(DATA, 105), { level: 110, reward: "EXP +1%" });
  assert.equal(legacyNext(DATA, 200), null);
});

test("legacyBonuses_ShouldListWhatTheLevelGives_WhenGivenALevel", () => {
  assert.deepEqual(legacyBonuses(DATA, 0), []);
  // Level 12: the first cycle, levels 11 and 12 of the second, and the first milestone.
  assert.deepEqual(legacyBonuses(DATA, 12), ["EXP +2%", "STR +1", "AGI +1", "VIT +1", "Max HP +1%", "Max SP +1%",
    "Item Find +1%", "Damage against bosses +1%", "Movement speed +1%", "Healing received from skills +1%",
    "Damage against all monsters +2%"]);
  // Level 120 has every milestone, and EXP and Item Find from level 110 and 120.
  const legend = legacyBonuses(DATA, 120);
  for (const text of ["EXP +11%", "STR +4", "LUK +3", "Item Find +16%", "Damage against bosses +15%",
    "HP and SP regen +10%", "Critical +2", "MATK +2%", "All stats +1", "the title Legend"]) {
    assert.ok(legend.includes(text), text);
  }
});

test("masteryLines_ShouldGiveEachLinesBonusInTheKeepersOrder_WhenGivenRanks", () => {
  const ranks = Array(18).fill(0);
  ranks[0] = 2;
  ranks[17] = 3;
  const lines = masteryLines(DATA, ranks);
  assert.deepEqual(lines[0], { name: "Knight", rank: 2, bonus: "Max HP +6%", perk: "movement speed +10%",
    most: "Max HP +6%" });
  assert.equal(lines[6].name, "Dancer");
  assert.equal(lines[6].bonus, "SP cost of skills -6%");
  assert.equal(lines[1].bonus, null);
});
