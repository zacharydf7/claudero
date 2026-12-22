import assert from "node:assert/strict";
import { test } from "node:test";
import {
  bestiaryTier, journalRecord, mapStars, streakBonus, type Bestiary, type StarMap, type Stars,
} from "../src/journal.ts";

const BESTIARY: Bestiary = { tiers: [1, 25, 100, 250, 500, 1000], bossTiers: [1, 3, 10, 25, 50, 100],
  eventTiers: [1, 2, 5, 10, 15, 25],
  tierNames: ["Undiscovered", "Discovered", "Studied", "Mastery I", "Mastery II", "Mastery III", "Mastery IV"],
  bonuses: { drop: [], damage: [], defense: [], exp: [], elite: [] }, foundAt: [], foundMarks: [], monsters: [] };
// Each number different, so a mix-up shows.
const STARS: Stars = { elites: 10, bestiary: 50, drop: 4, conquerorDrop: 5, masteredDrop: 10, regionDrop: 2,
  streakStep: 50, streakMax: 15, streakMaxDevoted: 25, streakHold: 3600, cardLuckMax: 200, shrineDrop: 10,
  dropCap: 9000, maps: [] };
const ROAD: StarMap = { map: "a1_fild01", name: "Greenwood Road", region: 1, hunt: 500, chests: 2,
  monsters: [1002, 1007], bosses: [1063] };

test("bestiaryTier_ShouldReachEachTierAtItsKills_WhenGivenARegularMonster", () => {
  const normal = { kind: "normal" } as const;
  assert.deepEqual(bestiaryTier(BESTIARY, normal, 0), { tier: 0, next: 1 });
  assert.deepEqual(bestiaryTier(BESTIARY, normal, 24), { tier: 1, next: 25 });
  assert.deepEqual(bestiaryTier(BESTIARY, normal, 250), { tier: 4, next: 500 });
  assert.deepEqual(bestiaryTier(BESTIARY, normal, 5000), { tier: 6, next: null });
});

test("bestiaryTier_ShouldUseTheShorterSteps_WhenGivenABossOrRareSpawn", () => {
  assert.deepEqual(bestiaryTier(BESTIARY, { kind: "boss" }, 10), { tier: 3, next: 25 });
  assert.deepEqual(bestiaryTier(BESTIARY, { kind: "rare" }, 100), { tier: 6, next: null });
});

test("bestiaryTier_ShouldUseTheEventSteps_WhenGivenAnEventBoss", () => {
  assert.deepEqual(bestiaryTier(BESTIARY, { kind: "boss", event: true }, 10), { tier: 4, next: 15 });
  assert.deepEqual(bestiaryTier(BESTIARY, { kind: "boss", event: true }, 25), { tier: 6, next: null });
});

test("journalRecord_ShouldFileEachVariable_WhenGivenEveryKind", () => {
  const record = journalRecord([{ key: "#BestKill", index: 1002, value: 30 }, { key: "#BestFound", index: 0, value: 7 },
    { key: "#BestMastered", index: 0, value: 1002 }, { key: "#BestMastered", index: 4, value: 1031 },
    { key: "#BestDevoted_a1_fild01", index: 0, value: 2 }, { key: "#StarKill_a1_fild01", index: 0, value: 500 },
    { key: "#StarElite_a1_fild01", index: 0, value: 3 }, { key: "#StarChest_a1_fild01", index: 0, value: 1 },
    { key: "#StarGot_a1_fild01", index: 0, value: 0b101 }, { key: "#StarRegions", index: 0, value: 0b10 },
    { key: "#ReckonBest", index: 31596, value: 3 }]);
  assert.deepEqual(record, { kills: new Map([[1002, 30]]), found: 7, mastered: 5, devoted: new Map([["a1_fild01", 2]]),
    stars: new Map([["a1_fild01", { kills: 500, elites: 3, chests: 1, got: 0b101 }]]), regions: 0b10,
    vows: new Map([[31596, 2]]) });
});

test("mapStars_ShouldCountProgressTowardEachStar_WhenGivenTheAccountsRecords", () => {
  const kills = new Map([[1002, 50], [1007, 49], [1063, 1]]);
  const { stars, mastered, drops } = mapStars(STARS, ROAD, { kills: 900, elites: 4, chests: 0b10, got: 0b10001 },
    kills, false);
  assert.deepEqual(stars.map((star) => [star.name, star.done, star.needed, star.earned]), [
    ["Hunter", 500, 500, true], ["Elite Slayer", 4, 10, false], ["Explorer", 1, 2, false], ["Bestiary", 1, 2, false],
    ["Conqueror", 1, 1, true]]);
  assert.equal(mastered, false);
  assert.equal(drops, 4 * 2 + 5);
});

test("mapStars_ShouldAddTheMasteryAndRegionBonuses_WhenEveryStarIsEarned", () => {
  const { stars, mastered, drops } = mapStars(STARS, { ...ROAD, chests: 0, bosses: [] },
    { kills: 0, elites: 0, chests: 0, got: 0b1011 }, new Map(), true);
  assert.deepEqual(stars.map((star) => star.name), ["Hunter", "Elite Slayer", "Bestiary"]);
  assert.equal(mastered, true);
  assert.equal(drops, 4 * 3 + 10 + 2);
});

test("streakBonus_ShouldStopAtTheCap_WhenGivenManyKills", () => {
  assert.equal(streakBonus(STARS, 149, false), 2);
  assert.equal(streakBonus(STARS, 5000, false), 15);
  assert.equal(streakBonus(STARS, 5000, true), 25);
});
