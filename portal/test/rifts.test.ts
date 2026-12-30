import assert from "node:assert/strict";
import { test } from "node:test";
import { listedRespawns } from "../src/actsViews.ts";
import { indexDatabase, type DbMap, type DbMonster } from "../src/database.ts";
import { itemPage, mapPage, monsterPage } from "../src/databaseViews.ts";
import type { ItemUses } from "../src/items.ts";
import { respawnStatus } from "../src/respawnViews.ts";
import { loadRifts, type RiftData, riftDate, riftReach, riftSearch, riftState, riftThemes, type Theme, THEMES, weekOf }
  from "../src/rifts.ts";

const maps = (act: number, n: number) => Array.from({ length: n }, (_, i) => `a${act}_rift${i}`);
// Act 1's 25 maps open ten at a time, so no map stays open two weeks running; Act 3's 15 overlap by five each week.
// Act 1's map 5 keeps its pre-renewal monsters.
const DB = indexDatabase({ items: [], monsters: [], maps: [], options: {}, mapNames: {}, riftWeekly: 10,
  acts: [{ act: 1, areas: [], waypoints: [], rifts: maps(1, 25), classic: ["a1_rift5"] },
    { act: 3, areas: [], waypoints: [], rifts: maps(3, 15), classic: [] },
    { act: 5, areas: [], waypoints: [], rifts: maps(5, 7), classic: [] }],
  bandRifts: [{ name: "The Tidefall", rifts: ["a3_rift2_00"] }] });
// Tuesday, December 15, 2026: the week from Monday the 14th opens Act 1's maps 0 to 4 and 20 to 24, and Act 3's 5 to
// 14.
const NOW = Date.UTC(2026, 11, 15, 12);
const NO_USES: ItemUses = { uses: {}, sources: {}, trades: [] };

test("riftState_ShouldSayUntilTheNextMonday_WhenGivenAMapOpenOnlyThisWeek", () => {
  assert.deepEqual(riftState(DB, "a1_rift0", NOW), { owner: "Act 1", open: "now", until: new Date(Date.UTC(2026, 11, 21)) });
  assert.deepEqual(riftState(DB, "a3_rift10", NOW), { owner: "Act 3", open: "now", until: new Date(Date.UTC(2026, 11, 21)) });
});

test("riftState_ShouldSayUntilItCloses_WhenGivenAMapOpenNextWeekToo", () => {
  assert.deepEqual(riftState(DB, "a3_rift5", NOW), { owner: "Act 3", open: "now", until: new Date(Date.UTC(2026, 11, 28)) });
});

test("riftState_ShouldSayWhenItOpens_WhenGivenAClosedMap", () => {
  assert.deepEqual(riftState(DB, "a1_rift5", NOW), { owner: "Act 1", open: "later", from: new Date(Date.UTC(2026, 11, 21)) });
  assert.deepEqual(riftState(DB, "a1_rift15", NOW), { owner: "Act 1", open: "later", from: new Date(Date.UTC(2026, 11, 28)) });
});

test("riftState_ShouldSayAlways_WhenGivenAnActWithNoMoreMapsThanOpenEachWeek", () => {
  assert.deepEqual(riftState(DB, "a5_rift3", NOW), { owner: "Act 5", open: "always" });
});

test("riftState_ShouldNameTheBand_WhenGivenAMapInItsRift", () => {
  assert.deepEqual(riftState(DB, "a3_rift2_00", NOW), { owner: "The Tidefall", open: "always" });
});

test("riftState_ShouldReturnNull_WhenGivenAMapNoRiftLeadsTo", () => {
  assert.equal(riftState(DB, "a1_fild01", NOW), null);
});

test("riftDate_ShouldShowTheMonthAndDayInUtc_WhenGivenADate", () => {
  assert.equal(riftDate(new Date(Date.UTC(2026, 11, 21))), "Dec 21");
});

// A monster on two rift maps that drops Jellopy, and the page of the first map.
function riftDb(maps: [string, number][]) {
  const monster: DbMonster = { id: 1063, name: "Lunatic", level: 3, hp: 1, sp: 0, exp: 1, jobExp: 1, attack: [1, 2],
    defense: 0, magicDefense: 0, stats: [1, 1, 1, 1, 1, 1], range: 1, element: "Neutral", elementLevel: 1,
    race: "Brute", size: "Small", kind: "normal", speed: 200, drops: [[909, 50]], rolls: [[909, 5000]], maps };
  const place: DbMap = { map: maps[0][0], name: "Memory Rift: Payon Forest", act: 1, power: 100, monsters: [[1063, 4]] };
  const db = indexDatabase({ ...DB, monsters: [monster], maps: [place],
    items: [{ id: 909, name: "Jellopy", type: "Etc", weight: 1, description: [], drops: [[1063, 50]] }] });
  return { db, monster, place };
}

test("riftPills_ShouldSayWhenTheRiftOpens_WhenGivenAMonsterOnlyInClosedRifts", (t) => {
  t.mock.timers.enable({ apis: ["Date"], now: NOW });
  const { db, monster, place } = riftDb([["a1_rift5", 4], ["a1_rift15", 4]]);
  assert.match(String(itemPage(db, NO_USES, db.item.get(909)!, undefined, null)),
    /Lunatic<\/a> <span class="pill muted">Rift opens Dec 21<\/span>/);
  assert.match(String(monsterPage(db, monster)), /4 at a time <span class="pill muted">Opens Dec 21<\/span>/);
  assert.match(String(mapPage(db, place)),
    /Act 1's Memory Rift next opens onto it on <time datetime="2026-12-21T00:00:00.000Z">[^<]*<\/time>\./);
});

test("riftPills_ShouldSayOpenAndUntilWhen_WhenGivenAMonsterInAnOpenRift", (t) => {
  t.mock.timers.enable({ apis: ["Date"], now: NOW });
  const { db, monster, place } = riftDb([["a1_rift0", 4], ["a1_rift5", 4]]);
  assert.match(String(itemPage(db, NO_USES, db.item.get(909)!, undefined, null)),
    /Lunatic<\/a> <span class="pill up">In an open rift<\/span>/);
  assert.match(String(monsterPage(db, monster)), /4 at a time <span class="pill up">Open this week<\/span>/);
  assert.match(String(mapPage(db, place)),
    /Act 1's Memory Rift opens onto it until <time datetime="2026-12-21T00:00:00.000Z">[^<]*<\/time>\./);
});

test("mapPage_ShouldSayTheMapKeepsItsPreRenewalMonsters_WhenGivenAClassicRiftMap", (t) => {
  t.mock.timers.enable({ apis: ["Date"], now: NOW });
  const note = /This map keeps its pre-renewal monsters\./;
  const classic = riftDb([["a1_rift5", 4]]);
  const renewal = riftDb([["a1_rift0", 4]]);
  assert.match(String(mapPage(classic.db, classic.place)), note);
  assert.doesNotMatch(String(mapPage(renewal.db, renewal.place)), note);
});

test("listedRespawns_ShouldLeaveOutClosedRifts_WhenGivenAnActsSlowSpawns", (t) => {
  t.mock.timers.enable({ apis: ["Date"], now: NOW });
  const spawn = (map: string) => ({ map, place: map, mob: 1002, amount: 1, minutes: [30, 50] as [number, number] });
  assert.deepEqual(listedRespawns([spawn("a1_fild01"), spawn("a1_rift0"), spawn("a1_rift5")], DB).map((s) => s.map),
    ["a1_fild01", "a1_rift0"]);
});

// Four of the maps in DB on NOW: Act 1's map 0 and the Tidefall's are open, and Act 1's maps 5 and 15 aren't.
const RIFTS: RiftData = { favorites: 10, maps: {
  a1_rift15: { name: "Orc Dungeon F1", rift: 1, level: 42, finds: [[0, 101, "orc dungeon f1 orcsdun01"],
    [1152, 90, "orc skeleton undead medium card"]] },
  a1_rift5: { name: "Geffen Field 10", rift: 1, level: 43, finds: [[0, 101, "geffen field 10 geffild10"],
    [1023, 60, "orc warrior demihuman human earth medium card"], [1273, 30, "orc lady demihuman human earth medium card"]] },
  a1_rift0: { name: "Geffen Field 3", rift: 1, level: 20, finds: [[0, 101, "geffen field 3 geffild03"],
    [1023, 5, "orc warrior demihuman human earth medium card"], [1115, 0, "eddga brute fire large mvp card"]] },
  a3_rift2_00: { name: "Glast Heim", rift: 6, level: 100, finds: [[0, 101, "glast heim glchurch"],
    [1115, 1, "eddga brute fire large mvp card"], [1132, 80, "khalitzburg undead shadow large card"]] },
} };
const REACHED = 1 << 1 | 1 << 6;
const [ECHOING, CROWDED, LUCKY] = THEMES;
const found = (text: string, level = 50, reach = REACHED, featured = new Map<string, Theme>()) =>
  riftSearch(RIFTS, DB, text, { level, reach, featured }, NOW);

test("riftSearch_ShouldPutOpenMapsAndThenTheMostOfItFirst_WhenGivenAName", () => {
  assert.deepEqual(found("Orcs").map(({ map, share, open }) => [map, share, open]),
    [["a1_rift0", 5, true], ["a1_rift15", 191, false], ["a1_rift5", 90, false]]);
  assert.deepEqual(found("orc")[2].monsters, [[1023, 60], [1273, 30]]);
});

test("riftSearch_ShouldWantEveryWordInOneMonster_WhenGivenAKind", () => {
  assert.deepEqual(found("fire mvp").map(({ map }) => map), ["a3_rift2_00", "a1_rift0"]);
  assert.deepEqual(found("shadow mvp"), []);
});

test("riftSearch_ShouldKeepToTheLevels_WhenGivenARange", () => {
  assert.deepEqual(found("42-43").map(({ map }) => map), ["a1_rift5", "a1_rift15"]);
  assert.deepEqual(found("90- khalitz").map(({ map }) => map), ["a3_rift2_00"]);
  assert.deepEqual(found("90-110 orc"), []);
  assert.deepEqual(found("90-110, khalitz").map(({ map }) => map), ["a3_rift2_00"]);
});

test("riftSearch_ShouldShowWhatsOpenNearestTheLevelFirst_WhenGivenNothing", () => {
  assert.deepEqual(found("", 90).map(({ map }) => map), ["a3_rift2_00", "a1_rift0"]);
  assert.deepEqual(found(" ", 20).map(({ map }) => map), ["a1_rift0", "a3_rift2_00"]);
});

test("riftSearch_ShouldPutLockedMapsBehindOpenOnes_WhenTheCharacterHasNotReachedTheirRift", () => {
  assert.deepEqual(found("fire mvp", 100, 1 << 1).map(({ map, locked, open }) => [map, locked, open]),
    [["a1_rift0", false, true], ["a3_rift2_00", true, false]]);
  assert.deepEqual(found("", 100, 1 << 1).map(({ map }) => map), ["a1_rift0"]);
});

test("riftThemes_ShouldGiveEachMapItsTheme_WhenGivenThisWeeksMaps", () => {
  assert.deepEqual([...riftThemes(["", "a1_rift0 2,a1_rift5 3", "a3_rift2_00 1"], weekOf(NOW), NOW)],
    [["a1_rift0", CROWDED], ["a1_rift5", LUCKY], ["a3_rift2_00", ECHOING]]);
});

test("riftThemes_ShouldBeEmpty_WhenTheGameHasNotSavedTheNewWeek", () => {
  assert.equal(riftThemes(["", "a1_rift0 2"], weekOf(NOW) - 1, NOW).size, 0);
});

test("respawnStatus_ShouldNotCountTheLiving_WhenGivenACrowdedMap", () => {
  const spawn = { map: "a1_rift0", place: "Wolfrun Hills", mob: 1063, amount: 5, minutes: [15, 20] as [number, number] };
  const dead = Array.from({ length: 6 }, () => ({ map: spawn.map, mobId: spawn.mob, respawnAt: new Date(NOW) }));
  assert.match(String(respawnStatus(spawn, dead, LUCKY)), /0 of 5 alive, next back/);
  assert.match(String(respawnStatus(spawn, dead, CROWDED)), /^Next back <span/);
  assert.match(String(respawnStatus(spawn, [], LUCKY)), /All 5 alive/);
  assert.match(String(respawnStatus(spawn, [], CROWDED)), /All alive/);
});

test("riftSearch_ShouldPutFeaturedMapsFirst_WhenGivenNoWord", () => {
  const featured = new Map([["a1_rift0", CROWDED]]);
  assert.deepEqual(found("", 90, REACHED, featured).map(({ map }) => map), ["a1_rift0", "a3_rift2_00"]);
  assert.deepEqual(found("eddga", 90, REACHED, featured).map(({ map }) => map), ["a3_rift2_00", "a1_rift0"]);
});

test("riftSearch_ShouldKeepToAThemesMaps_WhenGivenItsName", () => {
  const featured = new Map([["a1_rift0", CROWDED], ["a3_rift2_00", ECHOING]]);
  assert.deepEqual(found("crowded", 50, REACHED, featured).map(({ map, theme }) => [map, theme]), [["a1_rift0", CROWDED]]);
  assert.deepEqual(found("Featured eddga", 50, REACHED, featured).map(({ map }) => map), ["a3_rift2_00", "a1_rift0"]);
  assert.deepEqual(found("lucky", 50, REACHED, featured), []);
});

test("riftReach_ShouldBeActOnesRift_WhenTheGameHasNotSavedAny", () => {
  assert.equal(riftReach(new Map()), 1 << 1);
  assert.equal(riftReach(new Map([["RiftReach", [6]]])), 6);
});

test("riftSearch_ShouldFindAMapByItsOwnNames_WhenGivenItsNumberOrItsOldId", () => {
  const { maps } = loadRifts();
  const names = (text: string) => riftSearch(loadRifts(), DB, text, { level: 50, reach: REACHED, featured: new Map() }, NOW)
    .map(({ map }) => maps[map].name);
  assert.deepEqual(names("ra_fild07"), ["Oz Gorge (ra_fild07)"]);
  assert.deepEqual(names("Payon Forest F9"), ["Payon Forest F9"]);
});
