import assert from "node:assert/strict";
import { test } from "node:test";
import {
  barrowRounds, bookTiers, compostLots, crossChance, gardenLevel, gardenOpen, gardenRequest, gardenState, gatheringHats,
  giantChance, growHours, grownBy, likesMet, loadGarden, nextPlot, parentsOf, perfectHarvest, plantTier, trackRequest,
  visitRequest, type GardenRecord, type PlantRecord, type Plot,
} from "../src/garden.ts";

const DATA = loadGarden();
const idOf = (name: string) => DATA.plants.find((plant) => plant.name === name)!.id;
const [TWINWORT, KITWEED, RUMPROOT, JELLYCAP, SYRUPCANE] = ["Twinwort", "Kitweed", "Rumproot", "Jellycap", "Syrupcane"]
  .map(idOf);
const NOW = 1_800_000_000;
const state = (numbers: Record<string, number[]>) => gardenState(DATA, new Map(Object.entries(numbers)));
/** The east house before The Lodgers, and after it with Box beside plot 2. */
const OPEN_NUMBERS = { "#Features": [9], "#BoxAt": [3] };
const [CLOSED, OPEN] = [{}, OPEN_NUMBERS].map((numbers) => state(numbers).east);
const BENCH = state({}).bench;
/** The show bench with those showpieces on it. */
const shows = (...ids: number[]) => ({ "#Showpieces": [ids.reduce((bits, id) => bits | 1 << id - 1, 0)] });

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
  assert.equal(perfectHarvest(DATA, BENCH, 14, 200, 0), 14);
  assert.equal(perfectHarvest(DATA, BENCH, 14, 200, 50), 21);
  assert.equal(perfectHarvest(DATA, BENCH, 21, 100, 0), 11);
  assert.ok(Math.abs(perfectHarvest(DATA, state(shows(4)).bench, 20, 200, 0) - 22) < 1e-9);
});

test("nextPlot_ShouldAskForMoreEachTimeUntilEveryPlotIsClear_WhenGivenThePlots", () => {
  assert.deepEqual(nextPlot(DATA, 4, 1, CLOSED), { tiers: 12, harvests: 2, zeny: 5000 });
  assert.deepEqual(nextPlot(DATA, 7, 9, CLOSED), { tiers: 48, harvests: 0, zeny: 80000 });
  assert.equal(nextPlot(DATA, 8, 0, CLOSED), null);
  assert.deepEqual(nextPlot(DATA, 9, 0, OPEN), { tiers: 72, harvests: 8, zeny: 180000 });
  assert.equal(nextPlot(DATA, 16, 0, OPEN), null);
});

test("gardenState_ShouldNameEachLodgersPlot_WhenTheEastHouseIsOpen", () => {
  assert.deepEqual([CLOSED.open, CLOSED.lodgers.size], [false, 0]);
  assert.deepEqual([...OPEN.lodgers], [[DATA.rules.plotDeep, "Cog"], [DATA.rules.plotLoam, "Wick"], [2, "Box"]]);
  assert.equal(state({ "#Features": [9] }).east.lodgers.size, 2);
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
plants: [TWINWORT, KITWEED].map((plant) => record({ plant, harvests: 20, known: 7, perfect: 10 })), giants: [], chestCoal: 0 });

/** The garden with a Wheelbarrow that has `scraps` points of its compost, and `more` of the account's variables. */
const barrow = (plots: number, coal: number, round: number, scraps: number, more: Record<string, number[]> = {}) =>
  state({ ...more, "#BarrowPlots": [plots], "#BarrowCoal": [coal], "#BarrowRound": [round],
    "#Compost": [0, 0, 0, 0, 0, scraps] });

test("barrowRounds_ShouldPickAndReplantTwiceADay_WhenTheGardenIsLeftAloneForAWeek", () => {
  const { plots, points, coal, picked } = barrowRounds(DATA, pair(), barrow(4, 40, START - 5, 1000), 200, START + 14 * ROUND - 1);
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
  const noCoal = barrowRounds(DATA, pair(), barrow(4, 3, START - 5, 1000), 200, week);
  assert.equal(noCoal.coal, 0);
  assert.equal(noCoal.points[5], 1000 - 3 * DATA.rules.compostNeed[5]!);
  assert.ok(noCoal.plots.every((one) => one.ripe < week));
  const noCompost = barrowRounds(DATA, pair(), barrow(4, 40, START - 5, 0), 200, week);
  assert.deepEqual([noCompost.coal, noCompost.picked.size], [40, 0]);
  const locked = barrowRounds(DATA, pair(), barrow(0, 0, 0, 0), 200, week);
  assert.deepEqual(locked.plots, pair().plots);
});

test("barrowRounds_ShouldKeepALodgerBesideThePlant_WhenItTendsThePlotOfOne", () => {
  const { plotLoam, loamMore } = DATA.rules;
  const { plots, picked } = barrowRounds(DATA, { ...pair(), plots: [plot({ plot: plotLoam, plant: TWINWORT, compost: 5,
    ripe: START, beside: [0], tended: 1 })] }, barrow(4, 40, START - 5, 1000, OPEN_NUMBERS), 200, START + 2 * ROUND - 1);
  assert.deepEqual(plots[0].beside, [0]);
  const [item, amount] = DATA.plants[TWINWORT - 1].harvest[0];
  // Everything but water, twice, with the Loam plot's 25% on top.
  assert.ok(Math.abs(picked.get(item)! - 2 * amount * 1.15 * .9 * (100 + loamMore) / 100) < 1e-9);
});

test("barrowRounds_ShouldFollowTheShowpieces_WhenTheyStandOnTheBench", () => {
  const rounds = (more: Record<string, number[]>, plots = pair().plots) => barrowRounds(DATA, { ...pair(), plots },
    barrow(4, 40, START - 5, 1000, more), 200, START + 2 * ROUND - 1);
  // Three harvests in two rounds. With the Widow's Lantern the first and third plantings are free, or only the second.
  assert.equal(rounds({}).points[5], 1000 - 3 * DATA.rules.compostNeed[5]!);
  assert.equal(rounds(shows(2)).points[5], 1000 - DATA.rules.compostNeed[5]!);
  assert.equal(rounds({ ...shows(2), "#LanternTurn": [1] }).points[5], 1000 - 2 * DATA.rules.compostNeed[5]!);
  // Plots 2 and 7 touch at a corner.
  const corner = pair().plots.map((one, k) => ({ ...one, plot: [2, 7][k], beside: [] }));
  assert.deepEqual(rounds({}, corner).plots.map((one) => one.beside), [[], []]);
  assert.deepEqual(rounds(shows(3), corner).plots.map((one) => one.beside), [[KITWEED], [TWINWORT]]);
});

test("barrowRounds_ShouldLeaveAShowpieceAlone_WhenItGrowsBesideATendedPlot", () => {
  const lily = plot({ plot: 3, plant: DATA.rules.showPlot + 1, ripe: START, water: true });
  const { plots } = barrowRounds(DATA, { ...pair(), plots: [pair().plots[0], lily] }, barrow(4, 40, START - 5, 1000), 200,
    START + ROUND);
  assert.deepEqual(plots[1], lily);
  assert.deepEqual(plots[0].beside, []);
});

test("barrowRounds_ShouldBurnTheChestsCoalAfterTheTank_WhenTheWheelbarrowHasItsLastSize", () => {
  const garden = { ...pair(), chestCoal: 100 };
  const [full, not] = [16, 12].map((plots) => barrowRounds(DATA, garden, barrow(plots, 1, START - 5, 1000), 200,
    START + 2 * ROUND - 1));
  assert.deepEqual([full.coal, full.points[5]], [0, 1000 - 3 * DATA.rules.compostNeed[5]!]);
  assert.deepEqual([not.coal, not.points[5]], [0, 1000 - DATA.rules.compostNeed[5]!]);
  assert.equal(barrowRounds(DATA, garden, barrow(16, 40, START - 5, 1000), 200, START + ROUND).coal, 40 - 3);
});

test("barrowRounds_ShouldBurnTheCoalItPicks_WhenTheWheelbarrowHasItsLastSizeAndTheChestIsEmpty", () => {
  const ironroot = DATA.plants.find((plant) => plant.harvest.some(([id]) => id === 1003))!;
  const plots = [plot({ plant: ironroot.id, ripe: START, tended: 1 + ironroot.harvest.findIndex(([id]) => id === 1003) })];
  const week = (size: number) => barrowRounds(DATA, { ...pair(), plots }, state({ "#BarrowPlots": [size],
    "#BarrowCoal": [1], "#BarrowRound": [START - 5], "#Compost": Array(6).fill(1000) }), 200, START + 14 * ROUND - 1);
  // The first round takes the tank's only Coal. Without its own, nothing more would grow.
  assert.ok(week(16).plots[0].ripe > START + 12 * ROUND);
  assert.ok(week(16).picked.get(1003)! > 0);
  assert.ok(week(12).plots[0].ripe < START + 5 * ROUND);
});

test("gardenRequest_ShouldRingTheBellTulipOnceADay_WhenAPlantIsStillGrowing", () => {
  const garden: GardenRecord = { plots: [plot({ plant: TWINWORT, ripe: NOW + 60 }), plot({ plot: 3, plant: TWINWORT, ripe: NOW }),
    plot({ plot: 6, plant: DATA.rules.showPlot + 1, ripe: NOW + 60 })], plants: [record({})], giants: [], chestCoal: 0 };
  const ask = (which: number, more: Record<string, number[]>) => gardenRequest(DATA, garden, state(more).bench,
    compostLots(DATA, []), { do: "ring", plot: String(which) }, NOW);
  const today = Math.floor(NOW / 86400);
  assert.deepEqual(ask(2, { ...shows(6), "#BellDay": [today - 1] }), { kind: "Garden", arg: "ring,2" });
  for (const refused of [ask(2, {}), ask(2, { ...shows(6), "#BellDay": [today] }), ask(3, shows(6)), ask(6, shows(6))]) {
    assert.match(refused as string, /isn't valid/);
  }
});

test("gardenState_ShouldListThePlantsSeen_WhenGivenBitsPastThe32nd", () => {
  assert.deepEqual([...state({ "#PlantsSeen": [2 ** 38 + 2 ** 33 + 2] }).seen], [1, 33, 38]);
  assert.equal(state({}).seen.size, 0);
});

test("visitRequest_ShouldPlantOnlyStudiedPlantsInAFreePot_WhenGivenAForm", () => {
  const garden: GardenRecord = { plots: [], giants: [], chestCoal: 0,
    plants: [record({ harvests: 4, known: 7 }), record({ plant: KITWEED, harvests: 4 })] };
  const gate = { door: 0, plant: TWINWORT, ripe: NOW + 60, guest: "", guestId: 0 };
  const gates = [{ ...gate, account: 7, owner: { id: 70, name: "Ada" } },
    { ...gate, account: 8, owner: { id: 80, name: "Ben" }, guest: "Cleo", guestId: 9 }];
  const ask = (form: Record<string, string>, points = [0, 0, 0, 0, 0, 10]) =>
    visitRequest(DATA, garden, gates, compostLots(DATA, points), form, NOW);
  // Bryony's plant doesn't keep the pot from anybody, and a visitor's does.
  assert.deepEqual(ask({ do: "pot", garden: "70", pick: `${TWINWORT}-1` }), { kind: "Garden", arg: `pot,7,${TWINWORT},1` });
  assert.match(ask({ do: "pot", garden: "80", pick: `${TWINWORT}-1` }) as string, /taken/);
  assert.match(ask({ do: "pot", garden: "70", pick: `${TWINWORT}-1` }, []) as string, /out of scraps compost/);
  for (const refused of [{ garden: "90", pick: `${TWINWORT}-1` }, { garden: "70", pick: `${KITWEED}-0` },
    { garden: "70", pick: `${TWINWORT}-9` }, { garden: "70" }]) {
    assert.match(ask({ do: "pot", ...refused } as Record<string, string>) as string, /isn't valid/);
  }
  assert.deepEqual(ask({ do: "empty" }), { kind: "Garden", arg: "empty,0" });
  assert.deepEqual(ask({ do: "door", door: "2" }), { kind: "Garden", arg: "door,2" });
  assert.match(ask({ do: "door", door: "3" }) as string, /isn't valid/);
});

test("gardenOpen_ShouldReadTheGardensBit_WhenGivenTheAccountsFeatures", () => {
  assert.equal(gardenOpen(new Map()), false);
  assert.equal(gardenOpen(new Map([["#Features", [2]]])), false);
  assert.equal(gardenOpen(new Map([["#Features", [3]]])), true);
});

test("gatheringHats_ShouldGiveWhatEachLooksForAndItsCounts_WhenTheAccountHasHadOne", () => {
  const hats = (numbers: Record<string, number[]>) => gatheringHats(DATA, new Map(Object.entries(numbers)))
    .map(({ hat, tracked, kills, lodes }) => [hat, tracked, kills, lodes]);
  assert.deepEqual(hats({ "#GatherTrack": [0, 1033] }), []);
  // The first of its list until the account chooses.
  assert.deepEqual(hats({ "#GatherHats": [1] }), [[60802, 509, 0, 0]]);
  assert.deepEqual(hats({ "#GatherHats": [1], "#GatherTrack": [0, 1033], "#GatherKills": [0, 40], "#GatherLodes": [0, 3] }),
    [[60802, 1033, 40, 3]]);
});

test("trackRequest_ShouldTakeOnlyWhatTheHatLooksFor_WhenGivenAForm", () => {
  const hats = gatheringHats(DATA, new Map([["#GatherHats", [1]]]));
  assert.deepEqual(trackRequest(hats, { trade: "1", item: "1033" }), { kind: "Garden", arg: "track,1,1033" });
  // A rare find, a hat the account hasn't had, and an empty form.
  for (const form of [{ trade: "1", item: "7140" }, { trade: "2", item: "1033" }, {}])
    assert.match(trackRequest(hats, form) as string, /isn't valid/);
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
    plants: [record({}), record({ plant: KITWEED })], giants: [], chestCoal: 0 };
  const lots = compostLots(DATA, [0, 4, 10]);
  const ask = (form: Record<string, string>) => gardenRequest(DATA, garden, BENCH, lots, form, NOW);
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
    plot({ plot: 6, plant: TWINWORT, ripe: NOW, rest: 12 })], plants: [record({})], giants: [], chestCoal: 0 };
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
    assert.match(gardenRequest(DATA, garden, BENCH, lots, form, NOW) as string, why, JSON.stringify(form));
  }
});
