import assert from "node:assert/strict";
import { test } from "node:test";
import { indexDatabase, type DbMonster } from "../src/database.ts";
import {
  alsoFound, dropRows, itemFind, lootChance, monsterRecord, monsterYou, rollChance, sureCards, type DropBonuses,
} from "../src/drops.ts";
import { journalRecord, loadJournal, type JournalData } from "../src/journal.ts";
import type { AccountCharacter, Streak } from "../src/store.ts";

// A Plant boss on a rift map and on Greenwood Road. It drops a card, Jellopy twice, an exclusive unique and an MVP
// prize.
const MONSTER: DbMonster = { id: 1002, name: "Poring", level: 1, hp: 50, sp: 0, exp: 2, jobExp: 1, attack: [7, 10],
  defense: 0, magicDefense: 5, stats: [1, 1, 1, 0, 6, 30], range: 1, element: "Water", elementLevel: 1, race: "Plant",
  size: "Medium", kind: "normal", speed: 400, class: "Boss",
  drops: [[909, 84], [61000, 1], [4001, 0.1], [607, 5, 1]],
  rolls: [[909, 5000], [61000, 100, 1], [4001, 10], [909, 5000]],
  maps: [["a1_rift3", 70], ["a1_fild01", 20]] };
const DB = indexDatabase({ items: [{ id: 4001, name: "Poring Card", type: "Card", weight: 1, description: [] },
  { id: 909, name: "Jellopy", type: "Etc", weight: 1, description: [] },
  { id: 61000, name: "Poring Crown", type: "Armor", weight: 1, description: [] },
  { id: 607, name: "Yggdrasil Berry", type: "Healing", weight: 1, description: [] }],
monsters: [MONSTER], maps: [], options: {}, mapNames: {}, acts: [], bandRifts: [], riftWeekly: 10 });
const NONE: DropBonuses = { itemFind: 0, lootFind: 0, bestiary: 0, stars: 0, streak: null, shrine: null };

test("rollChance_ShouldAddTheBonusesThenMultiplyByCardLuck_WhenGivenBoth", () => {
  assert.equal(rollChance(100, 150, 100, 9000), 300);
  assert.equal(rollChance(10, 120, 50, 9000), 18);
});

test("rollChance_ShouldStopAtTheCap_WhenTheRollStartsBelowIt", () => {
  assert.equal(rollChance(5000, 200, 0, 9000), 9000);
  assert.equal(rollChance(9500, 200, 0, 9000), 10000);
});

test("lootChance_ShouldRoundDownWithNoCap_WhenGivenABonus", () => {
  assert.equal(lootChance(33, 150), 49);
  assert.equal(lootChance(8000, 200), 10000);
});

test("itemFind_ShouldAddTheRacesAndTheClasses_WhenGivenDropFind", () => {
  const dropFind = Array(26).fill(0);
  dropFind[3] = 5;  // Plant
  dropFind[20] = 1; // Normal
  dropFind[21] = 2; // Boss
  assert.equal(itemFind(dropFind, MONSTER), 7);
  assert.equal(itemFind(dropFind, { ...MONSTER, class: undefined }), 6);
  assert.equal(itemFind([], MONSTER), 0);
});

test("monsterRecord_ShouldReadEachVariable_WhenGivenTheAccountsVariables", () => {
  const record = monsterRecord(1002, [{ key: "#Drop_1002", index: 909, value: 3 },
    { key: "#DropX_1002", index: 909, value: 25000 }, { key: "#BestSlain", index: 1002, value: 40 },
    { key: "#BestSlain", index: 1063, value: 9 }, { key: "#CardLuck", index: 4001, value: 500 },
    { key: "#Drop_1063", index: 909, value: 8 }, { key: "#Loot_1002", index: 60001, value: 2 },
    { key: "#DropM_1002", index: 607, value: 1 }, { key: "#EliteSlain", index: 1002, value: 6 },
    { key: "#EliteSlain", index: 1063, value: 2 }]);
  assert.deepEqual(record, { slain: 40, elites: 6, drops: new Map([[909, 3]]), expected: new Map([[909, 2.5]]),
    prizes: new Map([[607, 1]]), loot: new Map([[60001, 2]]), cardLuck: new Map([[4001, 500]]) });
});

test("dropRows_ShouldWorkOutEachRowsChance_WhenGivenACharacter", () => {
  const record = monsterRecord(1002, [{ key: "#CardLuck", index: 4001, value: 500 },
    { key: "#Drop_1002", index: 909, value: 7 }, { key: "#DropX_1002", index: 909, value: 60000 },
    { key: "#DropM_1002", index: 607, value: 1 }, { key: "#Drop_1002", index: 607, value: 4 }]);
  const rows = dropRows(DB, MONSTER, record, { ...NONE, itemFind: 10, lootFind: 30, bestiary: 10 }, 200, 9000);
  // Jellopy's two rolls at 60% each; the unique at 1.4%, with the loot script's Item Find; the card at 0.18%, with
  // 50% card luck; the MVP prize as listed, counting only the prizes.
  assert.deepEqual(rows.map((row) => [Math.round(row.chance! * 10000), row.luck, row.dropped, row.expected]),
    [[8400, 0, 7, 6], [140, 0, 0, 0], [18, 50, 0, 0], [500, 0, 1, null]]);
  assert.equal(dropRows(DB, MONSTER, record, null, 200, 9000)[0].chance, null);
});

test("alsoFound_ShouldListTheExtraLootMostFirst_WhenGivenARecord", () => {
  const record = monsterRecord(1002, [{ key: "#Drop_1002", index: 909, value: 7 },
    { key: "#Loot_1002", index: 909, value: 1 }, { key: "#Loot_1002", index: 60022, value: 5 }]);
  assert.deepEqual(alsoFound(record), [[60022, 5], [909, 1]]);
});

// Greenwood Road has stars, and the account earned its Hunter star. Suyin keeps a 100-kill streak on the rift map.
const GAME = loadJournal();
const JOURNAL: JournalData = { bestiary: { ...GAME.bestiary, monsters: [] },
  stars: { ...GAME.stars, maps: [{ map: "a1_fild01", name: "Greenwood Road", region: 1, hunt: 500, chests: 1,
    monsters: [], bosses: [], quests: [] }] } };
const NOW = Date.UTC(2026, 11, 15, 12) / 1000;
const SUYIN: AccountCharacter = { charId: 150000, name: "Suyin", classId: 4010, baseLevel: 99, jobLevel: 70, zeny: 0,
  map: "a1_rift3", online: true, power: 2450, stats: [1, 1, 1, 1, 1, 1],
  traits: [0, 0, 0, 0, 0, 0], maxHp: 1, maxSp: 1, statusPoints: 0, traitPoints: 0, skillPoints: 0, changeLevel: 0,
  strokes: 0, playMinutes: 0, baseExp: 0, jobExp: 0, look: { sex: "F", hair: 1, hairColor: 0, clothesColor: 0,
    riding: false, top: 0, middle: 0, bottom: 0 } };
const STREAK: Streak = { name: "Suyin", map: "a1_rift3", kills: 100, last: new Date((NOW - 600) * 1000),
  loggedOut: null, online: true };

function youFor(askedMap: string | null) {
  return monsterYou(DB, MONSTER, { journal: JOURNAL, journalRecord: journalRecord([
    { key: "#StarGot_a1_fild01", index: 0, value: 1 }, { key: "#BestKill", index: 1002, value: 30 },
    { key: "#ReckonBest", index: 1002, value: 1 }]),
  record: monsterRecord(1002, []), copies: new Map(), streaks: [STREAK], characters: [SUYIN], character: SUYIN, dropFind: [],
  lootFind: 0, askedMap, shrineEnd: NOW + 600, nowSeconds: NOW });
}

test("sureCards_ShouldCountTowardTheNextOfEach_WhenGivenACardWithBothCopies", () => {
  const copies = new Map([[74001, { card: 4001, rank: 4 }], [84001, { card: 4001, rank: 5 }],
    [74002, { card: 4002, rank: 4 }]]);
  const bestiary = { ...GAME.bestiary, sureFoil: 250, sureElite: 75 };
  assert.deepEqual(sureCards(bestiary, MONSTER, copies, 2600, 80), [
    { card: 74001, elite: false, done: 100, needed: 2500 }, { card: 84001, elite: true, done: 5, needed: 75 }]);
  // A boss takes a tenth of the kills, and has no elite card.
  copies.delete(84001);
  const boss = { ...bestiary, monsters: [{ id: 1002, kind: "boss" as const, maps: [] }] };
  assert.deepEqual(sureCards(boss, MONSTER, copies, 60, 0), [{ card: 74001, elite: false, done: 60, needed: 250 }]);
  // One that spawns in crowds takes as many as a regular monster.
  const crowd = { ...bestiary, monsters: [{ ...boss.monsters[0], crowd: true }] };
  assert.equal(sureCards(crowd, MONSTER, copies, 60, 0)[0].needed, 2500);
  assert.deepEqual(sureCards(bestiary, MONSTER, new Map(), 60, 0), []);
});

test("monsterYou_ShouldPickTheMapWhereDropsRiseMost_WhenNoMapIsAsked", () => {
  const you = youFor(null);
  assert.equal(you.map, "a1_fild01");
  assert.deepEqual(you.bonuses, { itemFind: 0, lootFind: 0, bestiary: GAME.bestiary.bonuses.drop[2], stars: 4,
    streak: null, shrine: { percent: 10, left: 600 } });
  assert.equal(you.slain, 30);
  assert.equal(you.tier, "Studied");
  assert.equal(you.vows, 0);
});

test("monsterYou_ShouldCountTheCharactersStreak_WhenGivenItsMap", () => {
  const you = youFor("a1_rift3");
  assert.equal(you.map, "a1_rift3");
  assert.equal(you.bonuses!.stars, 0);
  assert.deepEqual(you.bonuses!.streak, { percent: 2, kills: 100, left: 3000, paused: false });
});
