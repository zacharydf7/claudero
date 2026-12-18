import assert from "node:assert/strict";
import { test } from "node:test";
import {
  bonusTotals, boonRewards, collectionBonuses, hallBonuses, legacyBonuses, legacyNeed, legacyNext, legacyReward,
  loadBonuses, marksmanBonuses, marksmanRank, masteryBonuses, masteryLines, parseBonus, trainingBonuses,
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

test("parseBonus_ShouldReadDecimalsAndStatusResistances_WhenGivenTheAlbumsWordings", () => {
  assert.deepEqual(parseBonus("Poison resistance +1.5%"), { label: "Poison resistance", percent: true, amount: 1.5 });
  assert.deepEqual(parseBonus("+20% resistance to Poison"), { label: "Poison resistance", percent: true, amount: 20 });
  assert.deepEqual(parseBonus("HP recovery +3%"), { label: "HP regen", percent: true, amount: 3 });
});

test("bonusTotals_ShouldRoundToTheHundredth_WhenGivenDecimals", () => {
  assert.deepEqual(bonusTotals([{ name: "A", texts: ["Weight limit +0.1", "Weight limit +0.2"] }]).map((t) => t.amount),
    [0.3]);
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

test("masteryBonuses_ShouldAddOnlyThePlainPerks_WhenGivenFourthRanks", () => {
  // Knight's and Monk's fourth ranks: movement speed is a plain bonus, Monk's spirit spheres aren't. Super Novice's
  // third rank has no perk yet.
  const ranks = Array(18).fill(0);
  ranks[0] = 4;
  ranks[7] = 4;
  ranks[16] = 3;
  assert.deepEqual(masteryBonuses(DATA, ranks), ["Max HP +9%", "movement speed +10%", "ASPD +9%", "All stats +15"]);
});

test("hallBonuses_ShouldAddTheTrophyRoomsBossAndRaceBonuses_WhenGivenTrophies", () => {
  // Every two trophies give damage against bosses +1%, and each its boss's race; the Forge's first level gives STR +1.
  const hall = { ...loadHall(), trophyStep: 2, trophies: [
    { mob: 1, venture: 0, where: "", race: "Brute", pct: 1 }, { mob: 2, venture: 0, where: "", race: "Demon", pct: 2 },
    { mob: 3, venture: 0, where: "", race: "Brute", pct: 1 },
    { mob: 4, venture: 0, where: "", race: "Fish", pct: 1 }] };
  assert.deepEqual(hallBonuses(hall, [1, 0, 0, 0, 0], [true, true, true, false]),
    ["+1 STR", "Damage against bosses +1%", "Damage against Brutes +2%", "Damage against Demons +2%"]);
});

test("legacyNeed_ShouldGrowWithTheLevelUntil100_WhenGivenALevel", () => {
  assert.deepEqual([1, 4, 100, 150].map(legacyNeed), [500, 4000, 500000, 500000]);
});

test("legacyReward_ShouldFollowTheCycleAndTheMilestones_WhenGivenALevel", () => {
  assert.deepEqual([1, 2, 8, 12, 7, 17, 10, 102, 106, 112, 109, 110, 150, 200, 300, 301]
    .map((level) => legacyReward(DATA, level)),
  ["EXP +1%", "STR +1", "AGI +1", "VIT +1", "Movement speed +1%", "HP and SP regen +1%",
    "Damage against all monsters +2%", "STR +2", "AGI +2", "VIT +2", "ATK +1% and MATK +1%",
    "Resistance to every element +1%", "Damage against bosses +3%", "All stats +2 and the title Eternal",
    "All stats +3 and the title Undying", ""]);
  assert.deepEqual(legacyNext(DATA, 149), { level: 150, reward: "Damage against bosses +3%" });
  assert.equal(legacyNext(DATA, 300), null);
});

test("legacyBonuses_ShouldListWhatTheLevelGives_WhenGivenALevel", () => {
  assert.deepEqual(legacyBonuses(DATA, 0), []);
  // Level 12: the first cycle, levels 11 and 12 of the second, and the first milestone.
  assert.deepEqual(legacyBonuses(DATA, 12), ["EXP +2%", "STR +1", "AGI +1", "VIT +1", "Max HP +1%", "Max SP +1%",
    "Item Find +1%", "Damage against bosses +1%", "Movement speed +1%", "Healing received from skills +1%",
    "Damage against all monsters +2%"]);
  // Level 120 has every milestone up to 100, and levels 101 to 120 of the second cycle.
  const legend = legacyBonuses(DATA, 120);
  for (const text of ["EXP +12%", "STR +6", "VIT +5", "LUK +3", "Item Find +17%", "Damage against bosses +15%",
    "Resistance to every element +5%", "ATK +2%", "MATK +4%", "Critical +5", "All stats +1", "the title Legend"]) {
    assert.ok(legend.includes(text), text);
  }
  // Level 300 adds the four milestones past 100.
  const undying = legacyBonuses(DATA, 300);
  for (const text of ["Damage against bosses +18%", "Damage against all monsters +25%", "All stats +6",
    "the title Eternal", "the title Undying"]) {
    assert.ok(undying.includes(text), text);
  }
});

test("masteryLines_ShouldGiveEachLinesBonusInTheKeepersOrder_WhenGivenRanks", () => {
  const ranks = Array(18).fill(0);
  ranks[0] = 2;
  ranks[17] = 4;
  const lines = masteryLines(DATA, ranks);
  assert.deepEqual(lines[0], { name: "Knight", rank: 2, bonus: "Max HP +6%", perk: "movement speed +10%",
    most: "Max HP +9%" });
  assert.equal(lines[6].name, "Dancer");
  assert.equal(lines[6].bonus, "SP cost of skills -9%");
  assert.equal(lines[1].bonus, null);
});

test("collectionBonuses_ShouldGiveEachStepsBonus_WhenGivenTheCollectorsCounts", () => {
  assert.deepEqual(collectionBonuses({ uniques: 29, setItems: 7, cards: 50, sets: 2 }),
    ["All stats +2", "ATK +2%", "MATK +2%", "Item Find +6%"]);
});

test("boonRewards_ShouldListOnlyTheFinishedQuests_WhenGivenQuestIds", () => {
  assert.deepEqual(boonRewards(DATA, new Set([92001, 93008, 90001])), ["Max HP +3%", "5 stat points"]);
});

test("trainingBonuses_ShouldGiveNothing_WhenNotTrained", () => {
  assert.deepEqual(trainingBonuses(DATA, 0, 1), []);
});

test("trainingBonuses_ShouldGiveStatsAndFlavorOnce_WhenGivenOneFirstClass", () => {
  assert.deepEqual(trainingBonuses(DATA, 1, 6),
    ["STR +4", "AGI +4", "VIT +2", "INT +1", "DEX +4", "LUK +3", "FLEE +5"]);
});

test("trainingBonuses_ShouldDoubleOnlyTheFlavorBonus_WhenGivenBothFirstClasses", () => {
  assert.deepEqual(trainingBonuses(DATA, 3, 1), ["STR +7", "AGI +2", "VIT +4", "DEX +3", "LUK +2", "Max HP +6%"]);
});

test("marksmanRank_ShouldFollowTheXpEachRankNeeds_WhenGivenMarksmanXp", () => {
  assert.deepEqual([0, 1999, 2000, 25000, 60000, 999999].map((xp) => marksmanRank(DATA, xp)), [1, 1, 2, 4, 5, 5]);
});

test("marksmanBonuses_ShouldAddRangedDamageFromRank2AndHitFromRank4_WhenGivenARank", () => {
  assert.deepEqual(marksmanBonuses(1), []);
  assert.deepEqual(marksmanBonuses(3), ["Ranged damage +2%"]);
  assert.deepEqual(marksmanBonuses(4), ["Ranged damage +3%", "HIT +5"]);
});
