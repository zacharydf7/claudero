import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { BANDS } from "../src/calc/benchmark.ts";
import {
  affixPool, canRank, catalystGroup, craftChoices, craftedRange, craftOffer, dropRange, effectText, entryBonuses,
  fuseChoices, gearTotals, loadCrafting, mergePlan, mergeRequests, MOST, openOptions, ownEffects, ownedCopies,
  poolShares, pullCost, refinedOption, reforgeReview, refineGain, refineScale, refineTry, reviewGear, rollTier,
  spareKey, stepValue, salvageAll, salvageYield, scaleAmount, craftTrade, tierStones, uniqueRank, type AffixFamily,
  type CraftingData, type GearEffect, type Wearer,
} from "../src/crafting.ts";
import { type DbItem, indexDatabase, loadDatabase, plainLine } from "../src/database.ts";
import type { ItemStack } from "../src/store.ts";
import { loadUniques } from "../src/uniques.ts";

const family = (name: string, options: number[], weight: number, ranges = [10, 20, 0, 0, 0, 0, 0, 0]): AffixFamily =>
  ({ name, options, weights: [weight, ...Array(10).fill(0)], ranges, exclusive: false, skill: false });
// In pool 0, A is three times as likely as B, and C never rolls.
const DATA: CraftingData = { ...loadCrafting(),
  families: [family("B", [3], 1), family("A", [1, 2], 3), family("C", [4], 0)], skillOptions: {}, socketable: [2201],
  originals: [[680012, 61001]] };
// Sunglasses are tier 1 loot gear; the Stepless Sandals with 2 slots are a copy of the unique 61001. The Veteran's Mail
// needs level 120, so it's tier 5 whatever its price.
const DB = indexDatabase({ items: [
  { id: 2201, name: "Sunglasses", type: "Armor", buy: 400, weight: 1, description: [] },
  { id: 15000, name: "Veteran's Mail", type: "Armor", buy: 400, level: 120, weight: 1, description: [] },
  { id: 61001, name: "Stepless Sandals", type: "Armor", buy: 400, weight: 1, description: [] },
  { id: 680012, name: "Stepless Sandals", type: "Armor", buy: 400, slots: 2, weight: 1, description: [] },
], monsters: [], maps: [], options: {}, mapNames: {}, acts: [], bandRifts: [], riftWeekly: 0 });
const STACK = { itemId: 2201, amount: 1, equip: 0x200, identified: true, refine: 0, step: 0, broken: false,
  cards: [0, 0, 0, 0], options: [] as [number, number][], uniqueId: "0", favorite: false, rental: false, locks: 0,
  moved: -1 };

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

test("poolShares_ShouldPickTwoRollsInThreeFromTheGroup_WhenGivenTwoThirds", () => {
  const { options } = poolShares(DATA, 0, [3], 2);
  near(options[0].withCatalyst, 2 / 3 + 0.25 / 3);
});

test("poolShares_ShouldCountOnlyTheJobsBonuses_WhenGivenAJob", () => {
  // Option 1 rolls only for job 7, and so does all of B.
  const data = { ...DATA, skillLines: [[7]], skillOptions: { 1: [0, 3], 3: [0, -1] } as Record<string, [number, number]> };
  assert.deepEqual(poolShares(data, 0, [1, 2, 3], 1, 8).options.map((entry) => entry.option), [2]);
  assert.deepEqual(poolShares(data, 0, [], 1, 8).families.map((share) => share.share), [1]);
  assert.deepEqual(poolShares(data, 0, [1, 2, 3], 1, 7).options.map((entry) => entry.option), [1, 2, 3]);
});

test("reviewGear_ShouldTierByPriceAndGiveEachBonusItsShardBest_WhenGivenLootGear", () => {
  const review = reviewGear(DATA, DB, { ...STACK, options: [[3, 12], [999, 5]] });
  assert.deepEqual({ ...review, bonuses: undefined }, { fixed: false, unique: false, tier: 1, rolls: 1,
    bonuses: undefined, corruption: null, scale: 0, rolledScale: 0, rank: 0, canSocket: true });
  // B's tier 1 drop range is 10 to 20, so shards reach 25; option 999 is in no family.
  assert.deepEqual(review.bonuses, [{ option: 3, value: 12, best: 25 }, { option: 999, value: 5, best: null }]);
});

test("reviewGear_ShouldRefuseTheSocketShard_WhenGivenForgedGear", () => {
  assert.equal(reviewGear(DATA, DB, { ...STACK, cards: [0x00ff, 0, 0, 0] }).canSocket, false);
});

test("reviewGear_ShouldFollowTheCopyToItsOriginal_WhenGivenACorruptedSocketedUnique", () => {
  const review = reviewGear(DATA, DB, { ...STACK, itemId: 680012, refine: 4, options: [[3, 5], [246, 4]] });
  assert.deepEqual(review, { fixed: true, unique: true, tier: null, rolls: null,
    bonuses: [{ option: 3, value: 5, best: null }], corruption: [246, 4], scale: 140, rolledScale: 140, rank: 0,
    canSocket: false });
});

test("reviewGear_ShouldGiveAUniquesRollsTheTopOfTheirRange_WhenTheyAreItsOwn", () => {
  // STR rolls up to 22 in the first slot and Max HP% up to 24 in the second, where this copy has another bonus.
  const data = { ...DATA, uniqueRolls: { 61001: [[3, 22], [9, 24]] as [number, number][] } };
  const review = reviewGear(data, DB, { ...STACK, itemId: 680012, options: [[3, 21], [14, 5], [246, 4]] });
  assert.deepEqual(review.bonuses, [{ option: 3, value: 21, best: 22 }, { option: 14, value: 5, best: null }]);
});

test("reviewGear_ShouldTierByEquipLevelAndCapTheRollByTheCharactersLevel_WhenGivenLevel120Gear", () => {
  // B's drop range is 40 to 60 at tier 4 and 50 to 80 at tier 5, so shards reach 75 and 100.
  const data = { ...DATA, families: [family("B", [3], 1, [10, 20, 0, 0, 0, 0, 40, 60, 50, 80, 0, 0])] };
  const stack = { ...STACK, itemId: 15000, options: [[3, 50]] as [number, number][] };
  const capped = reviewGear(data, DB, stack, 120);
  assert.deepEqual([capped.tier, capped.rolls, capped.bonuses[0].best], [5, 4, 75]);
  const full = reviewGear(data, DB, stack, 150);
  assert.deepEqual([full.tier, full.rolls, full.bonuses[0].best], [5, 5, 100]);
});

test("rollTier_ShouldCapTheTierByLevel_WhenGivenEachBandsEdges", () => {
  assert.deepEqual([40, 41, 70, 71, 98, 99, 149, 150, 169, 170].map((level) => rollTier(DATA, 6, level)),
    [1, 2, 2, 3, 3, 4, 4, 5, 5, 6]);
  assert.equal(rollTier(DATA, 2, 200), 2);
});

test("rollTier_ShouldOpenTier5_WhenGivenAReforgedItemBelowItsLevel", () => {
  assert.deepEqual([rollTier(DATA, 5, 105), rollTier(DATA, 5, 105, 1), rollTier(DATA, 6, 130, 3)], [4, 5, 5]);
});

// B's drop range is 10 to 20 at tier 1, 50 to 80 at tier 5 and 90 to 120 at tier 6, so Glassfall's is 60 to 90 and
// Tidefall's 70 to 100.
const STEPPED = { ...DATA, families: [family("B", [3], 1, [10, 20, 0, 0, 0, 0, 0, 0, 50, 80, 90, 120])] };

test("reforgeReview_ShouldKeepEachBonussPlaceInTheRange_WhenGivenLootGearAtEachStep", () => {
  const worn = (step: number, value: number) =>
    reforgeReview(STEPPED, DB, { ...STACK, step, options: [[3, value]] }, [])!;
  // 80% of the way up tier 1's range stays 80% of the way up each band's.
  assert.deepEqual(worn(0, 18).bonuses, [[3, 18, 74]]);
  assert.deepEqual(worn(1, 74).bonuses, [[3, 74, 84]]);
  assert.deepEqual(worn(2, 84).bonuses, [[3, 84, 94]]);
  assert.deepEqual([worn(0, 18).stats, worn(2, 84).stats], [[0, 10], [20, 30]]);
  assert.deepEqual([worn(0, 18).to.name, worn(1, 74).to.name, worn(2, 84).to.name],
    ["Emberfall", "Glassfall", "Tidefall"]);
});

test("stepValue_ShouldNeverFallNorPassAShardsBest_WhenGivenValuesOutsideTheRange", () => {
  // A shard's best at tier 1 is 25, halfway past the top, and at Emberfall 100.
  assert.equal(stepValue(STEPPED, 1, 0, 1, 3, 25), 95);
  assert.equal(stepValue(STEPPED, 1, 0, 1, 3, 60), 100);
  assert.equal(stepValue(STEPPED, 1, 0, 1, 3, 130), 130);
  // One below the range grows with its bottom, and an option in no family keeps its value.
  assert.equal(stepValue(STEPPED, 1, 0, 1, 3, 5), 25);
  assert.equal(stepValue(STEPPED, 1, 0, 1, 999, 5), 5);
});

test("reforgeReview_ShouldHalveTheStones_WhenTheAccountHasTakenTheSameSlotThatFar", () => {
  // Headgear without places counts as an accessory, kind 6.
  const price = (best: number[], step = 0) => {
    const { stones, half } = reforgeReview(STEPPED, DB, { ...STACK, step, options: [[3, 12]] }, best)!;
    return [stones, half];
  };
  assert.deepEqual(price([]), [6, false]);
  assert.deepEqual(price([3, 3, 3, 3, 3, 3]), [6, false]);
  const accessory: number[] = [];
  accessory[6] = 1;
  assert.deepEqual(price(accessory), [3, true]);
  assert.deepEqual(price(accessory, 1), [6, false]);
});

test("reforgeReview_ShouldTakeOneStoneFewerIntoSkyfall_WhenTheGiantsFavorTheAccount", () => {
  const favored: number[] = [];
  favored[7] = 1;
  const stones = (step: number, best: number[]) =>
    reforgeReview(STEPPED, DB, { ...STACK, step, options: [[3, 12]] }, best)!.stones;
  assert.deepEqual([stones(4, []), stones(4, favored), stones(3, favored)], [6, 5, 6]);
  favored[6] = 5;
  assert.equal(stones(4, favored), 3);  // the half price stays half of the full one
});

test("reforgeReview_ShouldGiveNothing_WhenTheItemCantBeReforged", () => {
  const review = (itemId: number, step = 0, options: [number, number][] = [[3, 12]], type = "Armor") =>
    reforgeReview(STEPPED, { ...DB, item: new Map(DB.item).set(itemId, { ...DB.item.get(2201)!, id: itemId, type }) },
      { ...STACK, itemId, step, options }, []);
  assert.ok(review(2201));
  assert.equal(review(2201, 10), null, "the last step");
  assert.equal(review(2201, 0, []), null, "no bonus");
  assert.equal(review(2201, 0, [[STEPPED.corruptions[0], 4]]), null, "only a corruption");
  assert.equal(review(2201, 0, [[3, 12]], "Shadowgear"), null, "a charm");
  for (const id of [61001, 62000, 66001]) assert.equal(review(id), null, `set power ${id}`);
});

test("reforgeReview_ShouldStartAtGlassfallAndAddOnlyWhatsNew_WhenGivenACelestialUnique", () => {
  const celestial = { ...DB, item: new Map(DB.item).set(61001, { ...DB.item.get(2201)!, id: 61001, level: 105 }) };
  const worn = { ...STACK, itemId: 61001, refine: 15 };
  const first = reforgeReview(STEPPED, celestial, worn, [])!;
  assert.deepEqual([first.to.step, first.stats, first.own, first.bonuses], [2, [0, 20], [100, 105], []]);
  assert.deepEqual(reforgeReview(STEPPED, celestial, { ...worn, step: 2, options: [[3, 90]] }, [])!.bonuses,
    [[3, 90, 100]]);
  // Refining gives 225% at +15, and a fused bonus never grows with either.
  const review = reviewGear(STEPPED, celestial, { ...worn, step: 2 });
  assert.deepEqual([review.scale, review.rolledScale], [236, 100]);
});

test("reforgeReview_ShouldStartAfterSkyfall_WhenGivenAnEmpyreanUnique", () => {
  const empyrean = { ...DB, item: new Map(DB.item).set(61001, { ...DB.item.get(2201)!, id: 61001, level: 170 }) };
  const worn = { ...STACK, itemId: 61001 };
  const steps = [...Array(6).keys()].map((i) => ({ ...STEPPED.steps[0], step: i + 1 }));
  assert.equal(reforgeReview({ ...STEPPED, steps: steps.slice(0, 5) }, empyrean, worn, []), null);
  assert.equal(reforgeReview({ ...STEPPED, steps }, empyrean, worn, [])!.to.step, 6);
});

test("reforgeReview_ShouldAddOnlyWhatsPastSkyfall_WhenGivenAnEmpyreanUnique", () => {
  const { steps } = loadCrafting();
  const empyrean = { ...DB, item: new Map(DB.item).set(61001, { ...DB.item.get(2201)!, id: 61001, level: 170 }) };
  const { to, stats, own } = reforgeReview({ ...STEPPED, steps }, empyrean, { ...STACK, itemId: 61001 }, [])!;
  assert.deepEqual([to.name, stats, own], ["Forgeheart", [0, 10], [100, 105]]);
});

test("reforgeReview_ShouldFindNoLaterStep_WhenGivenAnUnwrittenUnique", () => {
  const { steps } = loadCrafting();
  const at = (level: number) => {
    const db = { ...DB, item: new Map(DB.item).set(61001, { ...DB.item.get(2201)!, id: 61001, level }) };
    return reforgeReview({ ...STEPPED, steps: steps.slice(0, 7) }, db, { ...STACK, itemId: 61001 }, []);
  };
  assert.deepEqual([at(170)!.to.step, at(200)], [6, null]);
});

test("dropRange_ShouldGrowBothTopTiersAlike_WhenTheStepIsPastTierSixsRange", () => {
  const family = { ranges: [1, 2, 3, 4, 5, 6, 7, 8, 40, 80, 60, 120] } as AffixFamily;
  assert.deepEqual([dropRange(family, 5, 100), dropRange(family, 6, 100)], [[60, 120], [60, 120]]);
  assert.deepEqual([dropRange(family, 5, 125), dropRange(family, 6, 125)], [[65, 130], [65, 130]]);
  assert.deepEqual(dropRange(family, 4, 125), [7, 8]);
});

test("reforgeReview_ShouldScaleTheRollsInsteadOfRewritingThem_WhenGivenAnActUniqueForAnOlderSkill", () => {
  const worn = { ...STACK, itemId: 61001, refine: 10, options: [[3, 15]] as [number, number][] };
  const data = { ...STEPPED, reforged: [61001] };
  const review = reforgeReview(data, DB, worn, [])!;
  assert.deepEqual([review.to.step, review.own, review.bonuses], [1, [100, 110], []]);
  const after = reviewGear(data, DB, { ...worn, step: 1 });
  assert.deepEqual([after.scale, after.rolledScale], [220, 220]);
});

test("fuseChoices_ShouldRaiseTheCapToTheStepsRange_WhenTheUniqueIsReforged", () => {
  const celestial = { ...DB, item: new Map(DB.item).set(61001, { ...DB.item.get(2201)!, id: 61001, level: 105,
    locations: ["Head_Top"] }).set(2201, { ...DB.item.get(2201)!, locations: ["Head_Top"] }) };
  const piece = { ...STACK, equip: 0, options: [[3, 500]] as [number, number][] };
  const value = (step: number) =>
    fuseChoices(STEPPED, celestial, { ...STACK, itemId: 61001, step }, [piece])!.sources[0].bonuses[0][1];
  assert.deepEqual([value(0), value(2), value(3)], [80, 90, 100]);
});

test("scaleAmount_ShouldRoundHalfAwayFromZero_WhenGivenAScale", () => {
  assert.equal(scaleAmount(8, 140), 11);
  assert.equal(scaleAmount(5, 150), 8);
  assert.equal(scaleAmount(-5, 150), -8);
  assert.equal(scaleAmount(80, 140), 112);
});

test("refineScale_ShouldAddTenPercentALevelThenFive_WhenGivenAUniquesLevel", () => {
  assert.deepEqual([0, 1, 10, 11, 15, 20].map((level) => refineScale(DATA, 61001, level)), [0, 110, 200, 205, 225, 250]);
  assert.equal(refineScale(DATA, 2201, 20), 0);
});

test("refinedOption_ShouldRaiseOnlyOptionsRefiningScales_WhenGivenAScale", () => {
  // STR (3) grows with refining; an autospell's chance (233) doesn't.
  assert.equal(refinedOption(DATA, 140, 3, 8), 11);
  assert.equal(refinedOption(DATA, 140, 233, 5), 5);
  assert.equal(refinedOption(DATA, 0, 3, 8), 8);
});

test("reviewGear_ShouldStopRolledBonusesAtTheirMost_WhenGivenAPlus20Unique", () => {
  // An Act unique's rolls have doubled at +10; an endgame unique's fused bonuses never grow.
  const worn = { ...STACK, itemId: 61001, refine: 20 };
  const act = new Map(DB.item).set(61001, { ...DB.item.get(680012)!, id: 61001, level: 30 });
  const endgame = new Map(DB.item).set(61001, { ...DB.item.get(680012)!, id: 61001, level: 105 });
  assert.equal(reviewGear(DATA, { ...DB, item: act }, worn).rolledScale, 200);
  assert.equal(reviewGear(DATA, { ...DB, item: endgame }, worn).rolledScale, 100);
});

test("reviewGear_ShouldAddTheRankToTheGearStep_WhenGivenARankedUnique", () => {
  // A copy with more card slots has its unique's rank, here 3: 6% more, on the doubled bonuses of a +10.
  const ranks = [0, 3];
  assert.equal(uniqueRank(DATA, ranks, 680012), 3);
  assert.equal(uniqueRank(DATA, ranks, 2201), 0);
  const plain = reviewGear(DATA, DB, { ...STACK, itemId: 680012 }, 50, 3);
  assert.deepEqual([plain.scale, plain.rolledScale], [106, 106]);
  assert.equal(reviewGear(DATA, DB, { ...STACK, itemId: 680012, refine: 10 }, 50, 3).scale, 212);
});

test("reviewGear_ShouldRaiseOnlyASetPiecesOwnBonuses_WhenGivenItsRank", () => {
  // A set piece gains 10% a rank and nothing from refining; shadow gear gains a unique's 2%. Past rank 5 it's half.
  const mail = { ...DB.item.get(680012)!, id: 62059, type: "Armor", description: ["^8A2BC2Tier 3 Heroic Set: Hive Warden^000000",
    "Its story.", "^2E8B57Max HP +5%^000000", "^777777Hive Warden's Mail^000000", "^2E8B572 pieces: Max HP +5%, DEF +20^000000"] };
  const db = { ...DB, item: new Map(DB.item).set(62059, mail).set(62047, { ...mail, id: 62047, type: "ShadowGear" }) };
  const review = reviewGear(DATA, db, { ...STACK, itemId: 62059, refine: 7, options: [[3, 5]] }, 50, 5);
  assert.deepEqual([review.scale, review.rolledScale], [150, 0]);
  assert.equal(reviewGear(DATA, db, { ...STACK, itemId: 62047, refine: 7 }, 50, 5).scale, 110);
  assert.deepEqual([62059, 62047].map((itemId) => reviewGear(DATA, db, { ...STACK, itemId }, 50, 8).scale), [165, 113]);
  const data = { ...DATA, refine: { ...DATA.refine, amounts: { 62059: [5] } } };
  assert.deepEqual(ownEffects(data, mail, 150).map(effectText), ["Max HP +8%", "2 pieces: Max HP +5%, DEF +20"]);
  const each = { ...mail, description: ["^8A2BC2Tier 5 Set^000000", "Its story.", "^2E8B57DEF +5 for each refine level^000000"] };
  assert.deepEqual(ownEffects(data, each, 110, 10).map(effectText), ["DEF +55"]);
});

test("ownEffects_ShouldLeaveAPairBonusAsItIs_WhenAMasterworkHasRanks", () => {
  const lines = ownEffects(loadCrafting(), REAL.item.get(67000)!, 150).map(effectText);
  assert.ok(lines.includes("Worn with Forgeheart Ring (any focus): Melee physical damage +5%"), lines.join("\n"));
  assert.ok(lines.includes("Refine +7: Max HP +6%"), lines.join("\n"));
});

test("ownedCopies_ShouldCountCopiesAlikeAndSayWhatKeepsOneFromUse_WhenGivenAnAccountsPlaces", () => {
  const spare = { ...STACK, equip: 0, itemId: 61001 };
  const rolled = { ...spare, options: [[3, 5]] as [number, number][] };
  const bag = [spare, spare, rolled, { ...spare, itemId: 680012 }, { ...spare, equip: 4 }, { ...spare, favorite: true },
    { ...spare, refine: 1, step: 1, rental: true, cards: [4001, 0, 0, 0] }, { ...spare, identified: false },
    { ...spare, itemId: 2201 }];
  // The dust goes by the unique's own tier, not the tier 1 its price gives it.
  const uniques = { classes: [], uniques: [{ id: 61001, tier: 4, skills: [], classes: [] }], wearers: [],
    synergies: [], shadowSets: [], setTiers: { 62059: 3 } };
  const places = [{ where: "Kay's bag", items: bag },
    { where: "Kafra storage", items: [spare, { ...spare, itemId: 62059 }, { ...spare, options: [[4, 1]] as [number, number][] }] }];
  const copies = ownedCopies(DATA, DB, uniques, places, [0, 2]);
  assert.deepEqual(copies.map(({ stack, count, places: where, unique, note, lost }) =>
    [stack.itemId, stack.options.length, count, where.join(", "), unique, note, lost]),
  [[61001, 0, 3, "Kay's bag, Kafra storage", 61001, "", ""], [61001, 1, 1, "Kay's bag", 61001, "", ""],
    [680012, 0, 1, "Kay's bag", 61001, "", "socketed"], [61001, 0, 1, "Kay's bag", 61001, "worn", ""],
    [61001, 0, 1, "Kay's bag", 61001, "a favorite", ""],
    [61001, 0, 1, "Kay's bag", 61001, "carded, rented", "refined to +1, re-forged"],
    [61001, 0, 1, "Kay's bag", 61001, "not identified", ""], [62059, 0, 1, "Kafra storage", 62059, "", ""],
    [61001, 1, 1, "Kafra storage", 61001, "", ""]]);
  assert.deepEqual(copies.filter(canRank).length, 5);
  assert.deepEqual([copies[0], copies[7]].map(({ rank, dust, bonus }) => [rank, dust, bonus]),
    [[3, 240, 6], [1, 60, 10]]);
  // Past rank 5 a rank takes more copies each time, and neither dust nor knots.
  const [past] = ownedCopies(DATA, DB, uniques, places, [0, 7], [0, 2]);
  assert.deepEqual([past.rank, past.needs, past.given, past.dust, past.knots, past.bonus], [8, 3, 2, 0, 0, 13]);
});

test("ownedCopies_ShouldCountAFocusedFormForItsMasterwork_WhenGivenAMasterwork", () => {
  const uniques = { classes: [], uniques: [], wearers: [], synergies: [], shadowSets: [], setTiers: {} };
  const items = [67001, 67103].map((itemId) => ({ ...STACK, equip: 0, itemId }));
  const ranks = Array(6002).fill(0);
  ranks[6001] = 1;
  const copies = ownedCopies(loadCrafting(), REAL, uniques, [{ where: "Kay's bag", items }], ranks);
  // Windstep Boots are tier 3, so rank 2 takes 120 dust, and no knots.
  assert.deepEqual(copies.map(({ unique, tier, rank, dust, knots, bonus, lost }) =>
    [unique, tier, rank, dust, knots, bonus, lost]),
  [[67001, 3, 2, 120, 0, 20, ""], [67001, 3, 2, 120, 0, 20, "attuned"]]);
});

test("ownedCopies_ShouldTellCopiesApartByWhatWouldBeLost_WhenSomebodyWorkedOnThem", () => {
  const plain = { ...STACK, equip: 0, itemId: 61587 };
  const set = { ...plain, itemId: 62059 };
  const masterwork: ItemStack = { ...plain, itemId: 67001, options: [[3, 9]] };
  const curse = loadCrafting().corruptions[0];
  const items: ItemStack[] = [plain, { ...plain, ancient: [3, 5] }, { ...plain, ancient: [3, 6] },
    { ...plain, options: [[curse, 1]] }, { ...plain, options: [[3, 5]] }, set, { ...set, options: [[curse, 1]] },
    masterwork, { ...masterwork, moved: 0 }, { ...masterwork, locks: 2 },
    { ...masterwork, options: [[3, 9], [232, 5]] }];
  const uniques = loadUniques();
  const copies = ownedCopies(loadCrafting(), REAL, uniques, [{ where: "Kay's bag", items }], []);
  assert.deepEqual(copies.map(({ lost }) => lost), ["", "Ancient", "Ancient", "corrupted", "fused", "", "corrupted", "",
    "a moved bonus", "a locked bonus", "an Essence"]);
  // Naming a plain copy never names an Ancient one, or one Ancient copy another.
  assert.equal(new Set(copies.slice(0, 7).map(spareKey)).size, 7);
  const plan = mergePlan(loadCrafting(), REAL, copies, 1, 1e6);
  assert.deepEqual(plan.map(({ unique, used, goes }) => [unique, used, goes.map(({ lost }) => lost)]),
    [[61587, 1, [""]], [62059, 1, [""]], [67001, 1, [""]]]);
});

test("mergePlan_ShouldTakeTheWorstRollsAndKeepSome_WhenGivenSpares", () => {
  const spare = { ...STACK, equip: 0, itemId: 61001 };
  const rolled = (value: number) => ({ ...spare, options: [[3, value]] as [number, number][] });
  const uniques = { classes: [], uniques: [{ id: 61001, tier: 1, skills: [], classes: [] }], wearers: [],
    synergies: [], shadowSets: [], setTiers: {} };
  // Five copies could go, and the worn one and the refined one stay whatever happens.
  const items = [rolled(20), rolled(10), spare, spare, rolled(15), { ...spare, equip: 4 }, { ...spare, refine: 4 }];
  const plan = (rank: number, given: number, keep: number, dust: number) => mergePlan(DATA, DB,
    ownedCopies(DATA, DB, uniques, [{ where: "Kay's bag", items }], [0, rank], [0, given]), keep, dust)
    .map(({ used, goes, from, to, given: left, dust: cost }) =>
      ({ used, goes: goes.map(({ stack }) => stack.options[0]?.[1] ?? 0), from, to, left, cost }));
  assert.deepEqual(plan(5, 0, 1, 0), [{ used: 5, goes: [0, 10, 15, 20], from: 5, to: 7, left: 2, cost: 0 }]);
  // Keeping three leaves four to take, and copies given before count.
  assert.deepEqual(plan(6, 1, 3, 0), [{ used: 4, goes: [0, 10, 15], from: 6, to: 8, left: 0, cost: 0 }]);
  // Ranks 4 and 5 cost 80 and 100 dust; without the second, it stops there.
  assert.deepEqual(plan(3, 0, 1, 180), [{ used: 5, goes: [0, 10, 15, 20], from: 3, to: 7, left: 0, cost: 180 }]);
  assert.deepEqual(plan(3, 0, 1, 179), [{ used: 1, goes: [0], from: 3, to: 4, left: 0, cost: 80 }]);
  assert.deepEqual(plan(3, 0, 1, 79), []);
  assert.deepEqual(plan(5, 0, 7, 0), []);
});

test("mergeRequests_ShouldFitEachRequest_WhenGivenMoreItemsThanOneTakes", () => {
  const plan = Array.from({ length: 60 }, (_, i) =>
    ({ unique: 61001 + i, used: 12, goes: [], from: 5, to: 6, given: 0, dust: 0 }));
  const requests = mergeRequests(plan, 2);
  assert.ok(requests.length > 1 && requests.every((arg) => arg.length <= 255 && arg.startsWith("2,61")));
  assert.deepEqual(requests.flatMap((arg) => arg.split(",").slice(1)), plan.map(({ unique }) => `${unique}:12`));
});

test("ownEffects_ShouldRefineTheAmountsItsBonusesRaise_WhenGivenARefinedUnique", () => {
  const data = { ...DATA, refine: { ...DATA.refine, amounts: { 61001: [80, 2, 20] } } };
  const item = { ...DB.item.get(680012)!, description: ["^1E9E1ETier 1 Wayfarer Unique^000000",
    "^C47A00Mammonite damage +80%^000000", "^C47A00ATK +1 for every 20,000 Zeny you carry, up to 100^000000",
    "^C47A00After-cast delay -2.1 seconds, STR +20, Kills have a 20% chance^000000", "^C47A00LUK +5~10^000000"] };
  assert.deepEqual(ownEffects(data, item, 140).map(({ parts }) => parts), [
    ["Mammonite damage ", { amount: 112, gain: 32, percent: true }],
    ["ATK +1 for every 20,000 Zeny you carry, up to 100"],
    ["After-cast delay -2.1 seconds, STR ", { amount: 28, gain: 8, percent: false }, ", Kills have a 20% chance"]]);
  assert.deepEqual(ownEffects(data, item, 0)[0].parts, ["Mammonite damage +80%"]);
});

test("ownEffects_ShouldRefineATimedBonus_WhenAKillEffectGivesIt", () => {
  const laurel = ownEffects(DATA, REAL.item.get(61208)!, 210, 12).map(effectText);
  assert.deepEqual(laurel, ["All stats +11", "Experience from monsters +21%", "Kills have a 10% chance to give "
    + "Ascendance for 10 seconds: ATK +21%, MATK +21%, ASPD +21% and cast time -21%"]);
});

test("ownEffects_ShouldRefineOnlyTheBonusThatGrows_WhenAnotherGivesTheSameAmount", () => {
  // The Menace's Grin's Perfect Dodge doesn't grow.
  const grin = ownEffects(DATA, REAL.item.get(61542)!, 210, 12).map(effectText);
  assert.equal(grin[0], "STR +42, AGI +32");
  assert.equal(grin.find((line) => /for 3 seconds/.test(line)),
    "Fatal Menace restores 2% of Max HP and gives Perfect Dodge +20 for 3 seconds");
});

test("most_ShouldBeTheHighestCapOfItsLayers_WhenTheCapsAreRead", () => {
  const caps: Record<string, number>[] = JSON.parse(readFileSync(new URL("../src/calc/caps.json", import.meta.url),
    "utf8")).bands.map((band: { caps: Record<string, number> }) => band.caps);
  const most = (...layers: string[]) => Math.max(...caps.flatMap((of) => layers.map((layer) => of[layer])));
  assert.deepEqual(MOST, { attack: most("atkRate", "matkRate"), element: most("subElement"),
    other: most("subRace", "subSize", "subBoss", "melee", "ranged", "magicReduction") });
});

test("ownEffects_ShouldRefineAnAmountWithoutASign_WhenItSaysHowMuchMoreOrLess", () => {
  const lines = (id: number) => ownEffects(DATA, REAL.item.get(id)!, 210, 12).map(effectText);
  // The game counts at most 40% less damage, and this would be 63%.
  assert.ok(lines(61586).includes("When you're hit, a 10% chance to take 40% less damage from bosses for 5 seconds"));
  assert.ok(lines(61199).includes("Reflects 32% of melee damage taken"));
  assert.ok(lines(61026).includes("Healing skills heal 63% more"));
  assert.ok(lines(61511).some((line) => /and you reflect 21% of melee/.test(line)));
  assert.ok(lines(61025).includes("Drains 11% of all damage dealt as HP"));
  assert.ok(lines(61010).includes("Recovers 4% of Max HP and 2% of Max SP every 4 seconds"));
  assert.ok(lines(61338).some((line) => /regenerate 420 HP a second/.test(line)));
  // The game rounds what a level gives, not what each 10 levels do.
  assert.deepEqual(ownEffects(DATA, REAL.item.get(61028)!, 110, 1)[0].parts.slice(0, 2),
    ["All stats ", { amount: 1.1, gain: 0.1, percent: false }]);
  // Refining doesn't scale these cast times, although 50% is also its damage bonus.
  assert.ok(lines(61701).some((line) => /^Each of the four casts 50% faster/.test(line)));
  // Twice 50% is already free.
  assert.ok(lines(61127).includes("Lex Aeterna has no cast time and costs 100% less SP"));
  // Its healing doesn't grow, although its Ignition Break damage +20% does.
  assert.ok(lines(61509).includes("At +15: up to 20%"));
});

test("ownEffects_ShouldStopAtTheMostTheGameCounts_WhenRefiningPassesIt", () => {
  const amounts = (id: number, scale: number) => ownEffects(DATA, REAL.item.get(id)!, scale, 20)
    .flatMap(({ parts }) => parts).filter((part) => typeof part !== "string");
  // Its 50% less damage already passes the 40% that counts, so refining gains nothing.
  assert.deepEqual(amounts(61003, 250).find(({ amount }) => amount === -50), { amount: -50, gain: 0, percent: true });
  assert.deepEqual(amounts(61584, 250).find(({ amount }) => amount === 40), { amount: 40, gain: 20, percent: true });
});

test("ownEffects_ShouldRefineWhatEachChargeGives_WhenGivenAUniqueThatBuildsCharges", () => {
  const line = (id: number, scale: number, refine: number) =>
    ownEffects(DATA, REAL.item.get(id)!, scale, refine).map(effectText).find((text) => /charge|each stack/.test(text));
  assert.equal(line(61015, 210, 12), "Each kill gives a Bloodied charge for 8 seconds, up to 3: Critical +21 per charge");
  assert.equal(line(61508, 225, 15), "At +15: each stack also adds Soul Expansion damage +4.5%");
});

const text = (effects: GearEffect[]) => effects.map((effect) => `${effect.on ? "" : "not yet: "}${effectText(effect)}`);

test("ownEffects_ShouldIncludeWhatItsBaseItemGives_WhenGivenAUnique", () => {
  const data = { ...DATA, refine: { ...DATA.refine, amounts: { 61001: [5, 11, 20] } } };
  const item = { ...DB.item.get(680012)!, description: ["^C2386BTier 6 Empyrean Unique^000000", "None of them stayed.",
    "^C47A00All stats +11^000000", "^2E8B57At +15: 15 seconds^000000", "^777777Holds 1 fused bonus^000000",
    "Damage taken from the Water element -20%", "MDEF +5", "Jobs:^6666CC All except Novice^000000"] };
  assert.deepEqual(text(ownEffects(data, item, 180, 8)),
    ["All stats +20", "not yet: At +15: 15 seconds", "Damage taken from the Water element -36%", "MDEF +9"]);
  assert.equal(ownEffects(data, item, 250, 15)[1].on, true);
});

const SHADOW_SHOES: DbItem = { id: 62048, name: "Warcry Shadow Shoes", type: "ShadowGear", buy: 10, weight: 0,
  refineable: true, description: ["^178C8CTier 5 Celestial Set: Warcry Shadows^000000", "They never step back.",
    "^2E8B57Max HP +100 for each refine level^000000", "^2E8B57ATK +1% for each refine level^000000",
    "^777777Warcry Shadow Armor^000000", "^777777Warcry Shadow Shoes^000000",
    "^2E8B572 pieces: ATK +10%, After-cast delay -5%^000000"] };

const wearer = (...worn: DbItem[]): Wearer =>
  ({ level: 99, stats: [70, 1, 1, 1, 1, 1], worn: worn.map((item) => ({ item, bothHands: false })) });

test("ownEffects_ShouldMultiplyEachLevelsBonusesAndCheckTheSet_WhenGivenShadowGear", () => {
  const armor = { ...SHADOW_SHOES, id: 62047, name: "Warcry Shadow Armor" };
  assert.deepEqual(text(ownEffects(DATA, SHADOW_SHOES, 0, 5, wearer(SHADOW_SHOES))),
    ["Max HP +500", "ATK +5%", "not yet: 2 pieces: ATK +10%, After-cast delay -5%"]);
  assert.deepEqual(text(ownEffects(DATA, SHADOW_SHOES, 0, 0, wearer(SHADOW_SHOES, armor))),
    ["not yet: For each Refine Level: Max HP +100", "not yet: For each Refine Level: ATK +1%",
      "2 pieces: ATK +10%, After-cast delay -5%"]);
});

test("ownEffects_ShouldPutAConditionInFrontOfItsLines_WhenGivenAnOfficialDescription", () => {
  const item = { ...DB.item.get(2201)!, description: ["A mysterious hat.", "_______________________", "MDEF +8",
    "_______________________", "^0000FFRefine Level +5^000000:", "ATK +3", "MATK +3", " ", "HIT +1",
    "^0000FFFor each 2 Refine Levels^000000:", "CRI +2", " ", "^0000FFBase STR at least 70^000000:", "FLEE +5",
    "_______________________", "^0000CCType:^000000 Headgear", "Base Level 60"] };
  assert.deepEqual(text(ownEffects(DATA, item, 0, 4, wearer())), ["MDEF +8", "not yet: Refine Level +5: ATK +3",
    "not yet: Refine Level +5: MATK +3", "HIT +1", "CRI +4", "Base STR at least 70: FLEE +5"]);
});

const REAL = loadDatabase();
const real = (id: number, refine: number, who = wearer(REAL.item.get(id)!)) =>
  text(ownEffects(DATA, REAL.item.get(id)!, 0, refine, who));

test("ownEffects_ShouldGiveEveryBonusItsScriptDoes_WhenGivenTheGamesOwnDescriptions", () => {
  // Ironstride Boots: a Masterwork's bonuses for stats, refine levels and another piece
  const boots = real(67000, 7, wearer(REAL.item.get(67000)!, REAL.item.get(67118)!));
  assert.deepEqual(boots, ["STR +6", "Max HP +300", "Base STR 50: ATK +20", "Base STR 70: ATK +20",
    "not yet: Base STR 90: ATK +5%", "Refine +5: STR +2", "Refine +7: Max HP +4%", "not yet: Refine +9: ATK +20",
    "Worn with Forgeheart Ring (any focus): Melee physical damage +5%"]);
  assert.ok(real(62050, 5).includes("MATK +5% and INT +10"));  // Spellweave Shadow Armor
  // Fang of Dusk, alone and with Fang of Dawn
  assert.match(real(62004, 0).at(-1)!, /^not yet: 2 pieces \(one in each hand, so Assassins only\): Critical \+10/);
  assert.match(real(62004, 0, wearer(REAL.item.get(62004)!, REAL.item.get(62005)!)).at(-1)!, /^2 pieces/);
  // The Grotto set, with one of its pieces in the Moonlit version
  const grotto = [60441, 60445, 60443].map((id) => REAL.item.get(id)!);
  assert.match(real(60441, 0, wearer(...grotto.slice(1))).at(-1)!, /^not yet: Part of the Grotto set/);
  assert.match(real(60441, 0, wearer(...grotto)).at(-1)!, /^Part of the Grotto set/);
  // The Adventurer's Kit, whose two-handed Battle Axe counts for the Shield too
  const kit = [2393, 2416, 2512, 5119, 2628].map((id) => ({ item: REAL.item.get(id)!, bothHands: false }));
  const axe = { item: REAL.item.get(1381)!, bothHands: true };
  assert.match(real(1381, 0, { ...wearer(), worn: [...kit, axe] }).at(-1)!, /^7 pieces: ATK \+5%/);
  assert.match(real(1381, 0, { ...wearer(), worn: [...kit.slice(1), axe] }).at(-1)!, /^not yet: 7 pieces/);
  // The Delver's set, whose second bonus needs all three pieces ambered
  const delver = (...ids: number[]) => real(60490, 0, wearer(...ids.map((id) => REAL.item.get(id)!))).slice(-2)
    .map((line) => !line.startsWith("not yet"));
  assert.deepEqual([delver(60490), delver(60490, 60494, 60492), delver(60493, 60494, 60495)],
    [[false, false], [true, false], [true, true]]);
  // An amount without a sign isn't multiplied, so its condition stays (Cannon Spear).
  assert.ok(real(1435, 10).some((line) => /^For each Refine Level: Increases Damage of Cannon Spear by 3%/.test(line)));
  // Crossroad Grimoire: refining raises what +15 adds too.
  assert.equal(effectText(ownEffects(DATA, REAL.item.get(61634)!, 225, 15).at(-1)!),
    "At +15: Fire and Wind magic damage +34%");
  // Cards, which go by the refine of what they're in: Hardrock Mammoth, Kathryne Keyron, Seyren Windsor and Fanat
  assert.ok(real(4462, 0).includes("not yet: Refine Level +12: DEF +20"));
  assert.equal(real(4159, 8)[2], "not yet: At refine +9 or higher: FLEE +20 more");  // Nine Tail
  assert.deepEqual(real(4366, 5).slice(0, 2), ["Cast time -5%", "Cast time -5%"]);
  assert.ok(real(4358, 10).includes("STR +10"));
  assert.deepEqual(real(4465, 12), ["ATK +10",
    "Refine Level +10: When compounded on a Two-Handed Sword class weapon: ASPD +1",
    "not yet: Refine Level +14: When compounded on a Two-Handed Sword class weapon: ASPD +1"]);
});

test("ownEffects_ShouldLeaveNoAmountOut_WhenGivenEveryItemWithATier", () => {
  const amounts = (lines: string[]) => lines.flatMap((line) => line.match(/[+-]\d[\d,.]*%?/g) ?? []).length;
  for (const item of REAL.item.values()) {
    if (!/^Tier \d/.test(plainLine(item.description[0] ?? ""))
      || !["Weapon", "Armor", "ShadowGear"].includes(item.type)) continue;
    // What it can roll and hold, and the Artisan's note on attuning it, are on the page elsewhere.
    const lines = item.description.slice(2).map(plainLine)
      .filter((line) => !/~|^The Artisan can|^Holds \d/.test(line));
    const shown = ownEffects(DATA, item, 0).map((effect) => effectText({ ...effect, when: "" }));
    const named = lines.map((line) => line.replace(/^(?:At|Refine) \+\d+: /, ""));
    assert.equal(amounts(shown), amounts(named), `${item.id} ${item.name}`);
  }
});

test("gearTotals_ShouldAddUpTheSameBonusesAndKeepTheRest_WhenGivenEveryPiecesEffects", () => {
  const effect = (bonus: string, when = "", on = true): GearEffect => ({ when, parts: [bonus], on });
  const set = effect("ATK +10%, After-cast delay -5%", "2 pieces: ");
  const chance = "Attacks have an 8% chance to run out the guns: ATK +12%";
  assert.deepEqual(gearTotals([["Shoes", effect("Max HP +500")], ["Shoes", set], ["Armor", set],
    ["Armor", effect("MaxHP +100, ATK +3")], ["Hat", effect(chance)], ["Hat", effect("Tier bonus: ATK +5%")],
    ["Hat", effect("After-cast delay +5%")], ["Hat", effect("ATK +3% and INT +2", "Refine +7: ")],
    ["Hat", effect("INT +9", "Refine +9: ", false)], ["Boots", effect("Might focus: ATK +3%")],
    ["Card", effect("LUK and Critical +5")], ["Card", effect("FLEE +20 more", "At refine +9 or higher: ")],
    ["Shield", effect("ATK +1%.")], ["Belt", effect("Melee and ranged physical damage +4%")]]), {
    totals: ["Max HP +600", "ATK +22%", "ATK +3", "INT +2", "LUK +5", "Critical +5", "FLEE +20",
      "Melee physical damage +4%", "Ranged physical damage +4%"], others: [["Hat", chance]] });
});

const WORN = (...bonuses: string[]) =>
  gearTotals(bonuses.map((bonus) => ["Ring", { when: "", parts: [bonus], on: true }]));

test("gearTotals_ShouldGiveEachNameItsShare_WhenGivenALineForSeveral", () => {
  assert.deepEqual(WORN("Cart Cannon damage +105%", "Acidified Zone, Cart Tornado and Cart Cannon damage +84%",
    "Chasing Shot and Hit and Sliding damage +5%, Hack and Slasher damage +3%",
    "ATK +2%, Fire and Dark magic damage +8%", "Max HP and Max SP +15%", "MaxHP +5%", "HP and SP recovery +40%",
    "Magic damage against Undead and Demon monsters +7%", "Damage taken from Fire, Water and Wind attacks -6%",
    "Increases Damage of Comet, Storm Gust and Jack Frost by additional 10%.",
    "Resistance to Stone Curse and Poison +20%", "Damage against Brute monsters and Doram players +4%"), {
    totals: ["Cart Cannon damage +189%", "Acidified Zone damage +84%", "Cart Tornado damage +84%",
      "Chasing Shot damage +5%", "Hit and Sliding damage +5%", "Hack and Slasher damage +3%", "ATK +2%",
      "Fire magic damage +8%", "Dark magic damage +8%", "Max HP +20%", "Max SP +15%", "Natural HP recovery +40%",
      "Natural SP recovery +40%",
      "Magic damage against Undead monsters +7%", "Magic damage against Demon monsters +7%",
      "Damage taken from Fire attacks -6%", "Damage taken from Water attacks -6%", "Damage taken from Wind attacks -6%",
      "Comet damage +10%", "Storm Gust damage +10%", "Jack Frost damage +10%",
      "Resistance to Stone Curse +20%", "Resistance to Poison +20%",
      "Damage against Brute monsters and Doram players +4%"], others: [] });
});

test("gearTotals_ShouldKeepRaceAndElementApart_WhenGivenUndeadMonsters", () => {
  assert.deepEqual(WORN("Damage against Undead monsters +15%", "Damage against Undead and Dark monsters +5%",
    "ATK +7% against Undead monster"), {
    totals: ["Damage against Undead monsters +15%", "Damage against Undead and Dark monsters +5%"],
    others: [["Ring", "ATK +7% against Undead monster"]] });
});

test("gearTotals_ShouldListTheRestOfALine_WhenOnlyItsFirstBonusesCanBeAddedUp", () => {
  const limited = "ATK +10, MATK +10 (up to Base Level 120)";
  assert.deepEqual(WORN("Metallic Sound damage +180%, cooldown -2 seconds", "Metallic Sound damage +7%",
    "Critical +10, ASPD +10%, 8% chance to cast Sonic Blow Lv 5 when attacking", limited), {
    totals: ["Metallic Sound damage +187%", "Critical +10", "ASPD +10%"], others: [
      ["Ring", "Metallic Sound cooldown -2 seconds"], ["Ring", "8% chance to cast Sonic Blow Lv 5 when attacking"],
      ["Ring", limited]] });
});

test("gearTotals_ShouldListEachOne_WhenOnlyTheBestFixedCastingTimeCounts", () => {
  const two = ["Decreases Fixed Casting Time by 70%.", "Decreases Fixed Casting Time by 60%."];
  assert.deepEqual(WORN(...two), { totals: [], others: two.map((text) => ["Ring", text]) });
});

test("gearTotals_ShouldListABonusForEachLevel_WhenItsAmountIsntMultiplied", () => {
  // Cannon Spear: 3% for each refine level, without a sign
  const { totals, others } = gearTotals(ownEffects(DATA, REAL.item.get(1435)!, 0, 10).map((one) => ["Spear", one]));
  assert.ok(totals.includes("Cannon Spear damage +10%"), totals.join());
  assert.ok(others.some(([, text]) => /^For each Refine Level: Increases Damage of Cannon Spear by 3%/.test(text)));
});

test("gearTotals_ShouldAddUpUnderOneName_WhenGivenTheSameBonusWordedInSeveralWays", () => {
  const same = [
    ["Ranged physical damage +35%", "Damage with ranged physical attacks +16%", "Ranged physical damage +10%",
      "Ranged damage +3%", "Long-range damage +1%", "Increases Ranged Physical Damage by 5%."],
    ["Fire magic damage +9%", "Fire magic damage +4%", "Increases Magical Damage with Fire element by 5%."],
    ["Damage taken from Fire attacks -12%", "Fire resistance +2%",
      "Decreases Damage taken from Fire elemental attacks by 5%.", "Decreases Damage taken from Fire elemental by 5%."],
    ["Damage taken from Brute monsters -9%", "Damage taken from Brute monsters -4%",
      "Decreases Damage taken from Brute race by 5%."],
    ["Physical damage against Demi-Human monsters +27%", "ATK +7% against Demihuman monster",
      "Increases Physical Damage against enemies of Demi-Human race by 20%."],
    ["Magic damage against Demi-Human monsters +17%", "Magic damage against Demi-Human monsters +12%",
      "Increases Magical Damage against monsters of Demi-Human race by 5%."],
    ["Cart Cannon damage +124%", "Cart Cannon damage +84%", "Increases Damage of Cart Cannon by 40%."],
    ["Melee physical damage +22%", "Melee damage +4%", "Melee Physical Damage +18%"],
    ["After-cast delay -26%", "After Skill Delay -21%", "after-cast delay -5%"],
    ["Cast time -23%", "Corrupted: Cast time -8%", "Variable Casting Time -5%",
      "Decreases Variable Casting Time by 10%."],
    ["Natural HP recovery +57%", "Natural HP recovery +50%", "HP Recovery +7%"],
    ["SP consumption -57%", "SP cost -15%", "SP costs -35%", "SP Consumption -7%"],
    ["ASPD +15%", "Attack speed +5%", "ASPD +10%"],
    ["Experience from monsters +65%", "Experience +44%", "Experience from monsters +21%"],
    ["Critical +8", "CRIT +6", "Critical +2"],
    ["All stats +3", "All Basic Stats +1", "All stats +2"],
    ["Healing done +12%", "Healing effectiveness +7%", "Heal power +5%"],
    ["Damage taken from Dark attacks -42%", "Damage taken from Shadow attacks -10%",
      "Damage taken from the Dark element -20%", "Shadow damage taken -5%", "Shadow elemental resistance +7%"],
    ["Damage taken from ranged physical attacks -12%", "Received Ranged Physical Damage -7%",
      "Ranged physical damage taken -5%"],
    ["Resistance to Stun +27%", "Stun resistance +7%", "Resistance to Stun +20%"],
    ["Damage taken from monsters -25%", "Damage from monsters -7%", "Damage taken from all monsters -10%",
      "Damage taken from monsters -8%"],
    ["Damage against all monsters +15%", "Damage to monsters +7%", "Damage against all monsters +8%"],
    ["Damage against bosses +9%", "Damage against Boss monsters +5%", "Damage against bosses +4%"],
    ["Damage taken from Demi-Human monsters -9%", "Demihuman monster resistance +4%",
      "Damage taken from Demi-Human monsters -5%"],
    ["Kunai - Rotation damage +9%", "Kunai: Rotation damage +9%"]];
  for (const [total, ...bonuses] of same)
    assert.deepEqual(WORN(...bonuses), { totals: [total], others: [] }, bonuses.join(" | "));
});

test("gearTotals_ShouldAddUpEveryRolledBonus_WhenTwoPiecesHaveTheSame", () => {
  // Chances, a weapon's element, and what happens on a hit or a kill can't be added up; "Undead monster" is both the
  // race and the element.
  const lines = [...new Set(loadCrafting().families.flatMap((one) => one.options).map((option) => REAL.options[option])
    .filter((text) => !/chance|leech|on each kill|Weapon Element|against Undead monster/.test(text))
    .map((text) => text.replace("%d", "7").replaceAll("%%", "%")))];
  assert.ok(lines.length > 500, `${lines.length}`);
  const sums = lines.map((line) => WORN(line, line));
  assert.deepEqual(lines.filter((_, i) => sums[i].others.length || !/14%?$/.test(sums[i].totals.join())), []);
  assert.equal(new Set(sums.map(({ totals }) => totals.join())).size, lines.length);  // no two bonuses share a name
});

test("craftedRange_ShouldRunFromTheMiddleToAQuarterPastTheTop_WhenGivenATier", () => {
  assert.deepEqual(craftedRange(family("A", [1], 1, [0, 0, 10, 20, 0, 0, 0, 0]), 2), [15, 25]);
  assert.deepEqual(craftedRange(family("A", [1], 1, [1, 2, 0, 0, 0, 0, 0, 0]), 1), [2, 3]);
});

test("craftTrade_ShouldPriceTheTrade_WhenGivenATradeTheArtisanMakes", () => {
  const { dust } = DATA.materials;
  const [[shard, price]] = DATA.dustPrices;
  assert.deepEqual(craftTrade(DATA, "ShardBuy", shard, 3), { get: shard, amount: 3, give: dust, cost: price * 3 });
  const [first, second] = DATA.tradeUp.line;
  assert.deepEqual(craftTrade(DATA, "ShardUp", first, 2),
    { get: second, amount: 2, give: first, cost: DATA.tradeUp.cost * 2 });
  // The Refiner sells the Warding Seal for 150 dust and buys it back for half.
  const { seal } = DATA.materials;
  assert.deepEqual(craftTrade(DATA, "ShardBuy", seal, 2), { get: seal, amount: 2, give: dust, cost: 300 });
  assert.deepEqual(craftTrade(DATA, "StoneSell", seal, 2), { get: dust, amount: 150, give: seal, cost: 2 });
  // A third-class area's stones also sell for Marks.
  assert.deepEqual(craftTrade(DATA, "StoneMarks", 60421, 3), { get: 60421, amount: 3, give: null, cost: 36 });
});

test("craftTrade_ShouldRefuse_WhenGivenAnUnknownShardTheLastInTheLineOrABadAmount", () => {
  const [[shard]] = DATA.dustPrices;
  assert.equal(craftTrade(DATA, "ShardBuy", 909, 1), null);
  assert.equal(craftTrade(DATA, "ShardUp", DATA.tradeUp.line.at(-1)!, 1), null);
  assert.equal(craftTrade(DATA, "StoneSell", shard, 1), null);
  assert.equal(craftTrade(DATA, "StoneMarks", DATA.materials.stones[0], 1), null);
  assert.equal(craftTrade(DATA, "ShardBuy", shard, 0), null);
  assert.equal(craftTrade(DATA, "ShardBuy", shard, DATA.tradeMost + 1), null);
  assert.notEqual(craftTrade(DATA, "ShardBuy", shard, DATA.tradeMost), null);
});

test("stoneLevel_ShouldFollowEachThirdClassBand_WhenGivenItsHighestMonsterLevel", () => {
  assert.deepEqual(DATA.refine.stoneLevel, BANDS.slice(5).map((band) => band.maxLevel + 1));
});

test("refineTry_ShouldCountEveryLevelsStonesAndFees_WhenGivenEachKindOfTry", () => {
  // The real table: up to +4 can't fail with 2, 3 and 4 tier 0 stones, +5 takes 2 tier 1 stones at 75%, and +20 is
  // the top.
  assert.deepEqual(refineTry(DATA, 1, true), { to: 4, stones: [9], zeny: 1000 * (4 + 9 + 16), chance: 100,
    failsTo: 1 });
  assert.deepEqual(refineTry(DATA, 4, false), { to: 5, stones: [, 2], zeny: 1000 * 25, chance: 75, failsTo: 4 });
  assert.equal(refineTry(DATA, 9, false, 20)?.chance, 100);
  // Two failures in a row add 5% each, and one more would take the item from +5 to +4.
  assert.deepEqual([refineTry(DATA, 5, false, 2)?.chance, refineTry(DATA, 5, false, 2)?.failsTo], [75, 4]);
});

test("tierStones_ShouldTakeAnyThirdClassAreasStone_WhenGivenTheTierPastPlusTen", () => {
  const { stones } = DATA.materials;
  assert.deepEqual(tierStones(DATA, 4), [stones[4]]);
  assert.deepEqual(tierStones(DATA, DATA.refine.stoneTier[11]), stones.slice(5));
});

test("refineGain_ShouldGiveTheLevelsAtkOrDefAndAUniquesShare_WhenGivenARefinedItem", () => {
  // The real refine table; the Stepless Sandals with 2 slots are a copy of the unique 61001.
  const item = { buy: 10, weight: 1, description: [], refineable: true as const };
  const db = indexDatabase({ items: [{ ...item, id: 1201, name: "Knife", type: "Weapon", weaponLevel: 1 },
    { ...item, id: 1999, name: "Blade", type: "Weapon", weaponLevel: 4 },
    { ...item, id: 2201, name: "Sunglasses", type: "Armor" }, { ...item, id: 680012, name: "Sandals", type: "Armor" },
    SHADOW_SHOES,
    { id: 2202, name: "Glasses", type: "Armor", buy: 10, weight: 1, description: [] }],
  monsters: [], maps: [], options: {}, mapNames: {}, acts: [], bandRifts: [], riftWeekly: 0 });
  assert.equal(refineGain(DATA, db, 1201, 4), "+8 ATK");
  assert.equal(refineGain(DATA, db, 1999, 5), "+35 ATK (up to 14 more a hit)");
  assert.equal(refineGain(DATA, db, 2201, 4), "+4 DEF");
  assert.equal(refineGain(DATA, db, SHADOW_SHOES.id, 4), "Max HP +400, ATK +4%");
  assert.equal(refineGain(DATA, db, 680012, 3),
    "+3 DEF, +30% to its own bonuses (proc and autospell chances stay the same)");
  assert.equal(refineGain(DATA, db, 680012, 20), "+60 DEF, +150% to its own bonuses and +100% to its rolled ones "
    + "(proc and autospell chances stay the same)");
  assert.equal(refineGain(DATA, db, 2201, 0), "");
  assert.equal(refineGain(DATA, db, 2202, 4), "");
});

test("refineTry_ShouldRefuse_WhenGivenTheTopLevelOrAOneGoTryTooCloseToTheSafeLevel", () => {
  assert.equal(refineTry(DATA, 20, false), null);
  assert.equal(refineTry(DATA, 3, true), null);
});

// A Knife and two cards the database knows.
const PULL_DB = indexDatabase({ items: [
  { id: 1201, name: "Knife", type: "Weapon", sub: "Dagger", slots: 3, weight: 1, description: [] },
  { id: 4001, name: "Poring Card", type: "Card", weight: 1, description: [] },
  { id: 4004, name: "Drops Card", type: "Card", weight: 1, description: [] },
], monsters: [], maps: [], options: {}, mapNames: {}, acts: [], bandRifts: [], riftWeekly: 0 });
const KNIFE = { ...STACK, itemId: 1201, equip: 0, cards: [4001, 4004, 4006, 0] };

test("pullCost_ShouldChargePerCardByTheBaseLevelSquared_WhenGivenWornGearWithCards", () => {
  const { extractRate, safeFactor } = loadCrafting().pull;
  // Card 4006 isn't in this database, so it isn't counted as a card.
  assert.deepEqual(pullCost(loadCrafting(), PULL_DB, { ...KNIFE, equip: 2 }, 10),
    { count: 2, quick: 2 * 100 * extractRate, safe: 2 * 100 * extractRate * safeFactor });
  assert.equal(pullCost(loadCrafting(), PULL_DB, { ...KNIFE, cards: [0, 0, 0, 0] }, 10), null);
});

// The real Salvager lists: Sunglasses are tier 1 loot gear, Ironstride Boots a tier 3 Masterwork, and Jellopy isn't
// gear.
const SALVAGE_DB = indexDatabase({ items: [
  { id: 2201, name: "Sunglasses", type: "Armor", buy: 400, weight: 1, description: [] },
  { id: 67000, name: "Ironstride Boots", type: "Armor", buy: 30000, weight: 1, description: [] },
  { id: 909, name: "Jellopy", type: "Etc", buy: 6, weight: 1, description: [] },
], monsters: [], maps: [], options: {}, mapNames: {}, acts: [], bandRifts: [], riftWeekly: 0 });
const CARRIED = { ...STACK, equip: 0, options: [[1, 5], [2, 3]] as [number, number][] };

test("salvageYield_ShouldGiveTheTierTimesOnePlusTheBonuses_WhenGivenCarriedLootGear", () => {
  assert.equal(salvageYield(loadCrafting(), SALVAGE_DB, CARRIED), 3);
  // A Masterwork gives twice that, but never in bulk.
  assert.equal(salvageYield(loadCrafting(), SALVAGE_DB, { ...CARRIED, itemId: 67000 }), 3 * 2 * 3);
  assert.equal(salvageYield(loadCrafting(), SALVAGE_DB, { ...CARRIED, itemId: 67000 }, true), 0);
  // So does its socketed copy with the slot empty (deploy/sockets/build.py).
  assert.equal(salvageYield(loadCrafting(), SALVAGE_DB, { ...CARRIED, itemId: 740001 }), 3 * 2 * 3);
});

test("salvageYield_ShouldGiveNothing_WhenGivenWornFavoriteRefinedCardedRentedOrOtherItems", () => {
  for (const stack of [{ ...CARRIED, equip: 0x200 }, { ...CARRIED, favorite: true }, { ...CARRIED, refine: 1 },
    { ...CARRIED, cards: [4001, 0, 0, 0] }, { ...CARRIED, rental: true }, { ...CARRIED, itemId: 909 }]) {
    assert.equal(salvageYield(loadCrafting(), SALVAGE_DB, stack), 0);
  }
});

test("salvageAll_ShouldTakeItemsUpToTheBonusesButNoMasterworks_WhenGivenABag", () => {
  const plain = { ...CARRIED, options: [] };
  const bag = [CARRIED, plain, { ...plain, itemId: 67000 }, { ...plain, equip: 0x200 }];
  assert.deepEqual(salvageAll(loadCrafting(), SALVAGE_DB, bag, 0), { stacks: [plain], dust: 1 });
  assert.deepEqual(salvageAll(loadCrafting(), SALVAGE_DB, bag, 2), { stacks: [CARRIED, plain], dust: 4 });
});

const POOL_DB = indexDatabase({ items: [
  { id: 1201, name: "Knife", type: "Weapon", sub: "Dagger", locations: ["Right_Hand"], buy: 50, weight: 1,
    description: [] },
  { id: 1601, name: "Rod", type: "Weapon", sub: "Staff", locations: ["Right_Hand"], matk: 30, weight: 1,
    description: [] },
  { id: 1694, name: "Foxtail Model", type: "Weapon", sub: "Staff", locations: ["Right_Hand"], attack: 150, weight: 1,
    description: [] },
  { id: 1701, name: "Bow", type: "Weapon", sub: "Bow", locations: ["Both_Hand"], weight: 1, description: [] },
  { id: 2301, name: "Cotton Shirt", type: "Armor", locations: ["Armor"], weight: 1, description: [] },
  { id: 2601, name: "Ring", type: "Armor", locations: ["Both_Accessory"], weight: 1, description: [] },
  { id: 64101, name: "Faint Fang Charm", type: "ShadowGear", locations: ["Shadow_Weapon"], weight: 0, description: [] },
  { id: 64136, name: "Blazing Star Charm", type: "ShadowGear", locations: ["Shadow_Left_Accessory"], weight: 0,
    description: [] },
], monsters: [], maps: [], options: {}, mapNames: {}, acts: [], bandRifts: [], riftWeekly: 0 });

test("affixPool_ShouldPickThePoolByWeaponTypeSlotOrCharmSlot_WhenGivenGear", () => {
  assert.deepEqual([1201, 1701, 1694, 1601, 2301, 2601, 64101, 64136].map((id) => affixPool(POOL_DB, id)),
    [0, 1, 1, 2, 3, 4, 5, 10]);
});

test("openOptions_ShouldKeepWhatThePoolRollsNotHeldOrBarredByItsFamily_WhenGivenAGroup", () => {
  // C never rolls in pool 0.
  assert.deepEqual(openOptions(DATA, 0, [], [3, 4], 0), [3]);
  assert.deepEqual(openOptions(DATA, 0, [3], [3], 0), []);
  const exclusive = { ...DATA, families: [{ ...family("X", [1, 2], 1), exclusive: true }] };
  assert.deepEqual(openOptions(exclusive, 0, [1], [2], 0), []);
  assert.deepEqual(openOptions(exclusive, 0, [], [2], 0), [2]);
});

test("catalystGroup_ShouldNarrowASkillCatalystToAnElement_WhenGivenTheRealCatalysts", () => {
  const data = loadCrafting();
  const [fire, formless, force, flow] = [60199, 60186, 60406, 60407].map((id) =>
    data.catalysts.findIndex(([item]) => item === id));
  const warlock = 4055;
  const open = (first: number, second: number) => openOptions(data, 0, [], catalystGroup(data, first, second)!, warlock);
  // Fire Bolt, Meteor Storm, Crimson Rock and Hell Inferno's damage, and none of the Knights' or Alchemists' fire.
  assert.deepEqual(open(force, fire).sort((a, b) => a - b), [54, 66, 302, 323]);
  assert.ok(open(flow, fire).every((option) => data.skillOptions[option][1] === 3));
  assert.equal(catalystGroup(data, force, force), data.catalysts[force][1]);
  assert.equal(catalystGroup(data, fire, fire), data.catalysts[fire][1]);
  for (const [first, second] of [[fire, force], [force, flow], [force, formless], [formless, fire]]) {
    assert.equal(catalystGroup(data, first, second), null);
  }
});

test("craftOffer_ShouldReadTheBonusesWithTheirUnsavedZeros_WhenGivenASavedOffer", () => {
  // The last bonus's value is 0, and so is everything about a bonus that goes, so the database holds none of them.
  const saved = [1201, , 2, , , 17, 40, 176] as number[];
  assert.deepEqual(craftOffer(saved), { item: 1201, lost: null, bonuses: [[17, 40], [176, 0]] });
  assert.deepEqual(craftOffer([1201, 2, 1, 9, 3, 17, 40]), { item: 1201, lost: [9, 3], bonuses: [[17, 40]] });
  assert.equal(craftOffer(undefined), null);
  assert.equal(craftOffer([]), null);
});

// Catalyst 909's group is option 3 (family B), 910's is option 4 (C, which pool 0 never rolls), and the offering's is
// option 1 (family A).
const CRAFT_DATA: CraftingData = { ...DATA, catalysts: [[909, [3]], [910, [4]]],
  offering: { options: [1], prices: [100, 200, 300, 400] } };
const WORN_KNIFE = { ...STACK, itemId: 1201, equip: 2 };
const both = (id: number) => (id === 909 || id === 910 ? 1 : 0);

test("craftChoices_ShouldOfferAwakeningAndTheOpenGroups_WhenGivenANormalItem", () => {
  assert.deepEqual(craftChoices(CRAFT_DATA, POOL_DB, WORN_KNIFE, 0, both),
    { shards: [60001, 60007], lockPrice: null, catalysts: [{ catalysts: [0], options: 1 }], offering: 100 });
  assert.deepEqual(craftChoices(CRAFT_DATA, POOL_DB, WORN_KNIFE, 0, () => 0)?.catalysts, []);
});

test("craftChoices_ShouldOfferTwoOfTheSame_WhenGivenTwoOfACatalyst", () => {
  assert.deepEqual(craftChoices(CRAFT_DATA, POOL_DB, WORN_KNIFE, 0, (id) => (id === 909 ? 2 : 0))?.catalysts,
    [{ catalysts: [0], options: 1 }, { catalysts: [0, 0], options: 1 }]);
});

test("craftChoices_ShouldDoubleTheLockAndCloseHeldGroups_WhenGivenAnItemWithTwoBonusesAndALock", () => {
  // The Knife is tier 1, and one lock is on it already.
  assert.deepEqual(craftChoices(CRAFT_DATA, POOL_DB, { ...WORN_KNIFE, options: [[1, 5], [3, 2]], locks: 1 }, 0, both),
    { shards: [60003, 60004, 60005, 60007], lockPrice: 10000, catalysts: [], offering: null });
});

test("craftChoices_ShouldOfferASocketButNoCorruption_WhenGivenSocketableArmorWithFiveBonuses", () => {
  const options: [number, number][] = [[1, 5], [3, 2], [4, 1], [5, 1], [6, 1]];
  assert.deepEqual(craftChoices(CRAFT_DATA, POOL_DB, { ...STACK, equip: 0x10, options }, 0, both)?.shards,
    [60004, 60005, 60008]);
});

test("craftChoices_ShouldOfferARadiantShardUntilEveryRollIsAtItsTop_WhenGivenAUnique", () => {
  // Stepless Sandals roll options 4 (5 to 10), 22 (10 to 20) and 1 (150 to 300); its 2-slot copy rolls the same.
  const sandals = { ...STACK, itemId: 680012, equip: 0x40,
    options: [[4, 10], [22, 12], [1, 300]] as [number, number][] };
  assert.deepEqual(craftChoices(CRAFT_DATA, POOL_DB, sandals, 0, both),
    { shards: [60005, 60007], lockPrice: null, catalysts: [], offering: null });
  assert.deepEqual(craftChoices(CRAFT_DATA, POOL_DB, { ...sandals, options: [[4, 10], [22, 20], [1, 300]] }, 0, both)
    ?.shards, [60007]);
});

test("craftChoices_ShouldGiveNothing_WhenGivenACorruptedItem", () => {
  assert.equal(craftChoices(CRAFT_DATA, POOL_DB, { ...WORN_KNIFE, options: [[245, 1]] }, 0, both), null);
});

// A Celestial unique garment and what could go into it: a plain level 120 garment, and shoes.
const FUSE_DATA: CraftingData = { ...DATA, salvage: { ...DATA.salvage, bases: [2503, 2403], masterworks: [] },
  families: [family("B", [3], 1, [10, 20, 0, 0, 0, 0, 40, 60, 50, 80, 0, 0])] };
const FUSE_DB = indexDatabase({ items: [
  { id: 61503, name: "Shade's Mantle", type: "Armor", level: 105, weight: 1, locations: ["Garment"], description: [] },
  { id: 2503, name: "Muffler", type: "Armor", level: 120, weight: 1, locations: ["Garment"], description: [] },
  { id: 2403, name: "Shoes", type: "Armor", level: 120, weight: 1, locations: ["Shoes"], description: [] },
], monsters: [], maps: [], options: {}, mapNames: {}, acts: [], bandRifts: [], riftWeekly: 0 });
const MANTLE = { ...STACK, itemId: 61503, equip: 0x4 };
const MUFFLER = { ...STACK, itemId: 2503, equip: 0, options: [[3, 95], [999, 1]] as [number, number][] };

test("fuseChoices_ShouldCapTheBonusAtTheTiersBestDrop_WhenGivenAPieceForTheSameSlot", () => {
  // Shards can craft B up to 100 at tier 5, but drops stop at 80. Option 999 is in no family.
  assert.deepEqual(fuseChoices(FUSE_DATA, FUSE_DB, MANTLE, [MUFFLER]),
    { endgame: true, price: FUSE_DATA.lockPrices[4], dust: 0, places: [{ place: 0, held: undefined }],
      sources: [{ stack: MUFFLER, bonuses: [[3, 80]] }] });
});

test("fuseChoices_ShouldLeaveABonusOut_WhenDropsNeverHoldIt", () => {
  const families = FUSE_DATA.families.map((f) => ({ ...f, ranges: f.ranges.map(() => 0) }));
  assert.deepEqual(fuseChoices({ ...FUSE_DATA, families }, FUSE_DB, MANTLE, [MUFFLER])?.sources, []);
});

test("fuseChoices_ShouldLeaveItemsOut_WhenTheyDontFitOrTheSalvagerWouldntTakeThem", () => {
  const bag = [{ ...MUFFLER, itemId: 2403 }, { ...MUFFLER, identified: false }, { ...MUFFLER, favorite: true },
    { ...MUFFLER, refine: 1 }, { ...MUFFLER, options: [] }, MANTLE];
  assert.deepEqual(fuseChoices(FUSE_DATA, FUSE_DB, MANTLE, bag)?.sources, []);
});

test("fuseChoices_ShouldOpenASecondSlot_WhenTheUniqueIsAt20AndTheFirstIsFilled", () => {
  const slots = (refine: number, options: [number, number][]) =>
    fuseChoices(FUSE_DATA, FUSE_DB, { ...MANTLE, refine, options }, [])?.places.map(({ held }) => held);
  assert.deepEqual(slots(19, [[3, 80]]), [[3, 80]]);
  assert.deepEqual(slots(20, []), [undefined]);
  assert.deepEqual(slots(20, [[3, 80]]), [[3, 80], undefined]);
});

test("fuseChoices_ShouldGiveNothing_WhenTheGearIsCorruptedOrHasNoBonusOrSetPower", () => {
  const set = { ...FUSE_DB, item: new Map(FUSE_DB.item).set(62001, { ...FUSE_DB.item.get(2503)!, id: 62001 }) };
  const worn = { ...MUFFLER, equip: 0x4 };
  for (const stack of [{ ...MANTLE, options: [[245, 1]] as [number, number][] }, { ...worn, options: [] },
    { ...worn, options: [[3, 80], [245, 1]] as [number, number][] }, { ...worn, itemId: 62001 }]) {
    assert.equal(fuseChoices(FUSE_DATA, set, stack, [MUFFLER]), null);
  }
});

test("fuseChoices_ShouldOfferEachBonusOrOnlyTheMovedOne_WhenGivenOrdinaryGear", () => {
  const worn = { ...MUFFLER, equip: 0x4, options: [[3, 60], [999, 1]] as [number, number][] };
  const choices = fuseChoices(FUSE_DATA, FUSE_DB, worn, [MUFFLER])!;
  assert.deepEqual([choices.endgame, choices.price, choices.dust],
    [false, FUSE_DATA.lockPrices[4] * FUSE_DATA.move.locks, 5 * FUSE_DATA.move.dust]);
  assert.deepEqual(choices.places, [{ place: 0, held: [3, 60] }, { place: 1, held: [999, 1] }]);
  assert.deepEqual(choices.sources, [{ stack: MUFFLER, bonuses: [[3, 80]] }]);
  assert.deepEqual(fuseChoices(FUSE_DATA, FUSE_DB, { ...worn, moved: 1 }, [])!.places, [{ place: 1, held: [999, 1] }]);
});

test("fuseChoices_ShouldTakeTheStepsTierForTheCapAndTheCost_WhenOrdinaryGearIsReforged", () => {
  // A tier 1 garment, which a re-forge takes to tier 5.
  const cheap = { ...FUSE_DB, item: new Map(FUSE_DB.item).set(2503, { ...FUSE_DB.item.get(2503)!, level: 1, buy: 10 }) };
  const choices = (step: number) => fuseChoices(FUSE_DATA, cheap, { ...MUFFLER, equip: 0x4, step }, [MUFFLER])!;
  assert.deepEqual([choices(0).sources[0].bonuses, choices(0).dust], [[[3, 20]], FUSE_DATA.move.dust]);
  assert.deepEqual([choices(1).sources[0].bonuses, choices(1).dust], [[[3, 80]], 5 * FUSE_DATA.move.dust]);
});

test("fuseChoices_ShouldOfferAnEssencesBonusOnlyToAUnique_WhenNoPoolRollsIt", () => {
  const families = FUSE_DATA.families.map((f) => ({ ...f, weights: f.weights.map(() => 0) }));
  const offered = (worn: typeof MANTLE) => fuseChoices({ ...FUSE_DATA, families }, FUSE_DB, worn, [MUFFLER])!.sources.length;
  assert.deepEqual([offered(MANTLE), offered({ ...MUFFLER, equip: 0x4 })], [1, 0]);
});

test("fuseChoices_ShouldTakeACorruptedPieceOnlyForAUnique_WhenGivenOne", () => {
  const corrupted = { ...MUFFLER, options: [[3, 60], [245, 1]] as [number, number][] };
  assert.equal(fuseChoices(FUSE_DATA, FUSE_DB, MANTLE, [corrupted])!.sources.length, 1);
  assert.equal(fuseChoices(FUSE_DATA, FUSE_DB, { ...MUFFLER, equip: 0x4 }, [corrupted])!.sources.length, 0);
});

test("entryBonuses_ShouldListEachBonusWithATrailingSpace_WhenCalled", () => {
  assert.equal(entryBonuses(MUFFLER), "3:95 999:1 ");
});
