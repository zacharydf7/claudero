import assert from "node:assert/strict";
import { test } from "node:test";
import {
  bookTiers, compostLots, gardenLevel, gardenOpen, gardenRequest, grownBy, likesMet, loadGarden, nextPlot, perfectHarvest,
  plantsToFind, plantTier, type GardenRecord, type PlantRecord, type Plot,
} from "../src/garden.ts";

const DATA = loadGarden();
const idOf = (name: string) => DATA.plants.find((plant) => plant.name === name)!.id;
const [TWINWORT, KITWEED, RUMPROOT] = ["Twinwort", "Kitweed", "Rumproot"].map(idOf);
const NOW = 1_800_000_000;

const plot = (fields: Partial<Plot>): Plot => ({ plot: 2, plant: 0, compost: 0, ripe: 0, rest: 0, water: false, beside: [],
  lastPlant: 0, lastCompost: 0, ...fields });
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
});

test("perfectHarvest_ShouldGrowWithTheAccountsLevelFrom100_WhenGivenCharacters", () => {
  assert.equal(gardenLevel([20, 45]), 100);
  assert.equal(gardenLevel([20, 200]), 200);
  assert.equal(perfectHarvest(14, 200, 0), 14);
  assert.equal(perfectHarvest(14, 200, 50), 21);
  assert.equal(perfectHarvest(21, 100, 0), 11);
});

test("nextPlot_ShouldAskForMoreEachTimeUntilEveryPlotIsClear_WhenGivenThePlots", () => {
  assert.deepEqual(nextPlot(DATA, 4, 1), { tiers: 12, harvests: 2, zeny: 5000 });
  assert.deepEqual(nextPlot(DATA, 7, 9), { tiers: 48, harvests: 0, zeny: 80000 });
  assert.equal(nextPlot(DATA, 8, 0), null);
});

test("gardenOpen_ShouldReadTheGardensBit_WhenGivenTheAccountsFeatures", () => {
  assert.equal(gardenOpen(new Map()), false);
  assert.equal(gardenOpen(new Map([["#Features", [2]]])), false);
  assert.equal(gardenOpen(new Map([["#Features", [3]]])), true);
});

test("grownBy_ShouldFindOnlyPlantsThatCanBeFound_WhenGivenAMaterial", () => {
  assert.deepEqual(grownBy(DATA, 510).map((plant) => plant.name), ["Twinwort"]);
  assert.deepEqual(grownBy(DATA, 7126), []);  // Jellycap grows wild
  assert.equal(plantsToFind(DATA).length, 12);
});

test("gardenRequest_ShouldGiveTheGamesRequest_WhenGivenEachForm", () => {
  const garden: GardenRecord = { plots: [plot({}), plot({ plot: 3, plant: TWINWORT, ripe: NOW - 1 })],
    plants: [record({}), record({ plant: KITWEED })] };
  const lots = compostLots(DATA, [0, 4, 10]);
  const ask = (form: Record<string, string>) => gardenRequest(DATA, garden, lots, form, NOW);
  assert.deepEqual(ask({ do: "plant", plot: "2", plant: String(KITWEED), compost: "2" }),
    { kind: "Garden", arg: `plant,2,${KITWEED},2` });
  assert.deepEqual(ask({ do: "water" }), { kind: "Garden", arg: "water,0" });
  assert.deepEqual(ask({ do: "pick", plot: "3", which: "1" }), { kind: "Garden", arg: "pick,3,1" });
  assert.deepEqual(ask({ do: "pick", plot: "3", which: "-1" }), { kind: "Garden", arg: "pick,3,-1" });
  assert.deepEqual(ask({ do: "rest", plot: "3", hours: "24" }), { kind: "Garden", arg: "rest,3,24" });
});

test("gardenRequest_ShouldRefuse_WhenGivenAFormTheGardenCannotDo", () => {
  const garden: GardenRecord = { plots: [plot({}), plot({ plot: 3, plant: TWINWORT, ripe: NOW + 60 }),
    plot({ plot: 6, plant: TWINWORT, ripe: NOW, rest: 12 })], plants: [record({})] };
  const lots = compostLots(DATA, [0, 4, 10]);
  for (const [form, why] of [
    [{ do: "plant", plot: "2", plant: String(TWINWORT), compost: "1" }, /out of metal compost/],
    [{ do: "plant", plot: "2", plant: String(KITWEED), compost: "0" }, /isn't valid/],
    [{ do: "plant", plot: "3", plant: String(TWINWORT), compost: "0" }, /isn't valid/],
    [{ do: "plant", plot: "5", plant: String(TWINWORT), compost: "0" }, /isn't valid/],
    [{ do: "pick", plot: "3", which: "0" }, /isn't ripe/],
    [{ do: "pick", plot: "6", which: "2" }, /isn't valid/],
    [{ do: "rest", plot: "6", hours: "24" }, /isn't valid/],
    [{ do: "dig", plot: "6" }, /isn't valid/],
  ] as [Record<string, string>, RegExp][]) {
    assert.match(gardenRequest(DATA, garden, lots, form, NOW) as string, why, JSON.stringify(form));
  }
});
