import assert from "node:assert/strict";
import { test } from "node:test";
import {
  barrowRounds, bookTiers, compostLots, crossChance, eastOf, gardenLevel, gardenOpen, gardenRequest, giantChance, growHours,
  grownBy, likesMet, loadGarden, nextPlot, parentsOf, perfectHarvest, plantTier, type GardenRecord, type PlantRecord, type Plot,
} from "../src/garden.ts";

const DATA = loadGarden();
const idOf = (name: string) => DATA.plants.find((plant) => plant.name === name)!.id;
const [TWINWORT, KITWEED, RUMPROOT, JELLYCAP, SYRUPCANE] = ["Twinwort", "Kitweed", "Rumproot", "Jellycap", "Syrupcane"]
  .map(idOf);
const NOW = 1_800_000_000;
/** The east house before The Lodgers, and after it with Box beside plot 2. */
const [CLOSED, OPEN] = [new Map(), new Map([["#Features", [9]], ["#BoxAt", [3]]])].map((numbers) => eastOf(DATA, numbers));

const plot = (fields: Partial<Plot>): Plot => ({ plot: 2, plant: 0, compost: 0, ripe: 0, rest: 0, water: false, beside: [],
  lastPlant: 0, lastCompost: 0, tended: 0, ...fields });
const record = (fields: Partial<PlantRecord>): PlantRecord => ({ plant: TWINWORT, known: 0, notBeside: 0, notCompost: 0,
  notRest: 0, harvests: 0, perfect: 0, ...fields });

test("plantTier_ShouldClimbWithLikesThenPerfectHarvests_WhenGivenARecord", () => {
  assert.equal(plantTier(DATA, undefined), 0);
  assert.equal(plantTier(DATA, record({ known: 7 })), 0);
  assert.equal(plantTier(DATA, record({ harvests: 1, known: 6 })), 1);
  assert.deepEqual([0, 2, 3, 10, 25, 49, 50, 80].map((perfect) => plantTier(DATA, record({ harvests: 90, known: 7,
    perfect }))), [2, 2, 3, 4, 5, 5, 6, 6]);
  assert.equal(bookTiers(DATA, [record({ harvests: 1 }), record({ plant: KITWEED, harvests: 3, known: 7, perfect: 3 })]), 4);
});

test("likesMet_ShouldGiveABitForEachLike_WhenGivenAPlot", () => {
  // Twinwort likes Cooking beside it, scraps and no rest.
  assert.equal(likesMet(DATA, plot({ plant: TWINWORT, compost: 5, beside: [KITWEED, RUMPROOT] })), 7);
  assert.equal(likesMet(DATA, plot({ plant: TWINWORT, compost: 1, beside: [KITWEED], rest: 12 })), 0);
  // A lodger is a neighbor for everyone.
  assert.equal(likesMet(DATA, plot({ plant: TWINWORT, compost: 1, beside: [0], rest: 12 })), 1);
});

test("perfectHarvest_ShouldGrowWithTheAccountsLevelFrom100_WhenGivenCharacters", () => {
  assert.equal(gardenLevel([20, 45]), 100);
  assert.equal(gardenLevel([20, 200]), 200);
  assert.equal(perfectHarvest(14, 200, 0), 14);
  assert.equal(perfectHarvest(14, 200, 50), 21);
  assert.equal(perfectHarvest(21, 100, 0), 11);
});

test("nextPlot_ShouldAskForMoreEachTimeUntilEveryPlotIsClear_WhenGivenThePlots", () => {
  assert.deepEqual(nextPlot(DATA, 4, 1, CLOSED), { tiers: 12, harvests: 2, zeny: 5000 });
  assert.deepEqual(nextPlot(DATA, 7, 9, CLOSED), { tiers: 48, harvests: 0, zeny: 80000 });
  assert.equal(nextPlot(DATA, 8, 0, CLOSED), null);
  assert.deepEqual(nextPlot(DATA, 9, 0, OPEN), { tiers: 72, harvests: 8, zeny: 180000 });
  assert.equal(nextPlot(DATA, 16, 0, OPEN), null);
});

test("eastOf_ShouldNameEachLodgersPlot_WhenTheEastHouseIsOpen", () => {
  assert.deepEqual([CLOSED.open, CLOSED.lodgers.size], [false, 0]);
  assert.deepEqual([...OPEN.lodgers], [[DATA.rules.plotDeep, "Cog"], [DATA.rules.plotLoam, "Wick"], [2, "Box"]]);
  assert.equal(eastOf(DATA, new Map([["#Features", [9]]])).lodgers.size, 2);
});

test("giantChance_ShouldGrowWithEachMissUntilItIsCertain_WhenTheFirstGiantIsGrown", () => {
  const chance = (features: number, misses: number) => giantChance(DATA, new Map([["#Features", [features]],
    ["#GiantMisses", [misses]]]));
  assert.deepEqual([chance(3, 0), chance(7, 0), chance(7, 1), chance(7, 38), chance(7, 39)], [100, 2, 2.25, 11.5, 100]);
});

// Twinwort beside a Kitweed that likes it back, both tended, in a garden whose Mastery II plants add 15%.
const ROUND = 43200;
const START = 41_667 * ROUND;
const pair = () => ({ plots: [
  plot({ plot: 2, plant: TWINWORT, compost: 5, ripe: START, beside: [RUMPROOT, KITWEED], tended: 1, water: true }),
  plot({ plot: 3, plant: KITWEED, compost: 5, ripe: START + 1, beside: [TWINWORT], tended: 2 })],
plants: [TWINWORT, KITWEED].map((plant) => record({ plant, harvests: 20, known: 7, perfect: 10 })), giants: [] });

test("barrowRounds_ShouldPickAndReplantTwiceADay_WhenTheGardenIsLeftAloneForAWeek", () => {
  const { plots, points, coal, picked } = barrowRounds(DATA, pair(), { plots: 4, coal: 40, round: START - 5 },
    CLOSED, [0, 0, 0, 0, 0, 1000], 200, START + 14 * ROUND - 1);
  // Both like scraps and no rest, so each ripens between two rounds: 14 harvests, and 13 for the one that wasn't ripe.
  assert.equal(coal, 40 - 27);
  assert.equal(points[5], 1000 - 27 * DATA.rules.compostNeed[5]!);
  assert.deepEqual(plots.map(({ ripe, water }) => [ripe, water]), Array(2).fill([START + 13 * ROUND + 8 * 3600, false]));
  // Twinwort's first harvest had its neighbor and water. After that Kitweed isn't the neighbor it likes, and nobody waters.
  const [white, needle] = [DATA.plants[TWINWORT - 1].harvest[0], DATA.plants[KITWEED - 1].harvest[1]];
  assert.ok(Math.abs(picked.get(white[0])! - white[1] * 1.15 * (1 + 13 * .75)) < 1e-9);
  assert.ok(Math.abs(picked.get(needle[0])! - needle[1] * 1.15 * 13 * .9) < 1e-9);
});

test("barrowRounds_ShouldLeaveThePlantsWaiting_WhenCoalOrCompostRunsOut", () => {
  const week = START + 14 * ROUND;
  const noCoal = barrowRounds(DATA, pair(), { plots: 4, coal: 3, round: START - 5 }, CLOSED, [0, 0, 0, 0, 0, 1000], 200, week);
  assert.equal(noCoal.coal, 0);
  assert.equal(noCoal.points[5], 1000 - 3 * DATA.rules.compostNeed[5]!);
  assert.ok(noCoal.plots.every((one) => one.ripe < week));
  const noCompost = barrowRounds(DATA, pair(), { plots: 4, coal: 40, round: START - 5 }, CLOSED, [], 200, week);
  assert.deepEqual([noCompost.coal, noCompost.picked.size], [40, 0]);
  const locked = barrowRounds(DATA, pair(), { plots: 0, coal: 0, round: 0 }, CLOSED, [], 200, week);
  assert.deepEqual(locked.plots, pair().plots);
});

test("barrowRounds_ShouldKeepALodgerBesideThePlant_WhenItTendsThePlotOfOne", () => {
  const { plotLoam, loamMore } = DATA.rules;
  const { plots, picked } = barrowRounds(DATA, { ...pair(), plots: [plot({ plot: plotLoam, plant: TWINWORT, compost: 5,
    ripe: START, beside: [0], tended: 1 })] }, { plots: 4, coal: 40, round: START - 5 }, OPEN, [0, 0, 0, 0, 0, 1000], 200,
  START + 2 * ROUND - 1);
  assert.deepEqual(plots[0].beside, [0]);
  const [item, amount] = DATA.plants[TWINWORT - 1].harvest[0];
  // Everything but water, twice, with the Loam plot's 25% on top.
  assert.ok(Math.abs(picked.get(item)! - 2 * amount * 1.15 * .9 * (100 + loamMore) / 100) < 1e-9);
});

test("gardenOpen_ShouldReadTheGardensBit_WhenGivenTheAccountsFeatures", () => {
  assert.equal(gardenOpen(new Map()), false);
  assert.equal(gardenOpen(new Map([["#Features", [2]]])), false);
  assert.equal(gardenOpen(new Map([["#Features", [3]]])), true);
});

test("grownBy_ShouldFindItsPlant_WhenGivenAMaterial", () => {
  assert.deepEqual(grownBy(DATA, 510).map((plant) => plant.name), ["Twinwort"]);
  assert.deepEqual(grownBy(DATA, 7126).map((plant) => plant.name), ["Jellycap"]);
  assert.deepEqual(grownBy(DATA, 909), []);
});

test("parentsOf_ShouldGiveBothParents_WhenGivenACross", () => {
  assert.deepEqual(parentsOf(DATA, DATA.plants[SYRUPCANE - 1])!.map((plant) => plant.id), [TWINWORT, JELLYCAP]);
  assert.equal(parentsOf(DATA, DATA.plants[JELLYCAP - 1]), null);
  assert.deepEqual([TWINWORT, JELLYCAP, SYRUPCANE].map((id) => growHours(DATA, DATA.plants[id - 1])), [8, 8, 20]);
});

test("crossChance_ShouldGrowWithEachMissAfterTheFirstCross_WhenGivenTheRecord", () => {
  assert.equal(crossChance(DATA, [record({}), record({ plant: JELLYCAP })], 0), 100);
  const found = [record({}), record({ plant: SYRUPCANE })];
  assert.deepEqual([0, 1, 4, 9, 20].map((misses) => crossChance(DATA, found, misses)), [10, 20, 50, 100, 100]);
});

test("gardenRequest_ShouldGiveTheGamesRequest_WhenGivenEachForm", () => {
  const garden: GardenRecord = { plots: [plot({}), plot({ plot: 3, plant: TWINWORT, ripe: NOW - 1 })],
    plants: [record({}), record({ plant: KITWEED })], giants: [] };
  const lots = compostLots(DATA, [0, 4, 10]);
  const ask = (form: Record<string, string>) => gardenRequest(DATA, garden, lots, form, NOW);
  assert.deepEqual(ask({ do: "plant", plot: "2", plant: String(KITWEED), compost: "2" }),
    { kind: "Garden", arg: `plant,2,${KITWEED},2` });
  assert.deepEqual(ask({ do: "water" }), { kind: "Garden", arg: "water,0" });
  assert.deepEqual(ask({ do: "pick", plot: "3", which: "1" }), { kind: "Garden", arg: "pick,3,1" });
  assert.deepEqual(ask({ do: "pick", plot: "3", which: "-1" }), { kind: "Garden", arg: "pick,3,-1" });
  assert.deepEqual(ask({ do: "rest", plot: "3", hours: "24" }), { kind: "Garden", arg: "rest,3,24" });
  assert.deepEqual(ask({ do: "tend", plot: "3", which: "2" }), { kind: "Garden", arg: "tend,3,2" });
  assert.deepEqual(ask({ do: "tend", plot: "3", which: "0" }), { kind: "Garden", arg: "tend,3,0" });
  assert.deepEqual(ask({ do: "coal" }), { kind: "Garden", arg: "coal,0" });
});

test("gardenRequest_ShouldRefuse_WhenGivenAFormTheGardenCannotDo", () => {
  const garden: GardenRecord = { plots: [plot({}), plot({ plot: 3, plant: TWINWORT, ripe: NOW + 60 }),
    plot({ plot: 6, plant: TWINWORT, ripe: NOW, rest: 12 })], plants: [record({})], giants: [] };
  const lots = compostLots(DATA, [0, 4, 10]);
  for (const [form, why] of [
    [{ do: "plant", plot: "2", plant: String(TWINWORT), compost: "1" }, /out of metal compost/],
    [{ do: "plant", plot: "2", plant: String(KITWEED), compost: "0" }, /isn't valid/],
    [{ do: "plant", plot: "3", plant: String(TWINWORT), compost: "0" }, /isn't valid/],
    [{ do: "plant", plot: "5", plant: String(TWINWORT), compost: "0" }, /isn't valid/],
    [{ do: "pick", plot: "3", which: "0" }, /isn't ripe/],
    [{ do: "pick", plot: "6", which: "2" }, /isn't valid/],
    [{ do: "rest", plot: "6", hours: "24" }, /isn't valid/],
    [{ do: "tend", plot: "6", which: "3" }, /isn't valid/],
    [{ do: "tend", plot: "2", which: "0" }, /isn't valid/],
    [{ do: "dig", plot: "6" }, /isn't valid/],
  ] as [Record<string, string>, RegExp][]) {
    assert.match(gardenRequest(DATA, garden, lots, form, NOW) as string, why, JSON.stringify(form));
  }
});
