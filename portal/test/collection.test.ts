import assert from "node:assert/strict";
import { test } from "node:test";
import { Game } from "../src/calc/game.ts";
import { runScript } from "../src/calc/script.ts";
import { collectionItems, inCollection, rankLines, shownCopy } from "../src/collection.ts";
import { loadCrafting, ownedCopies, uniqueRank } from "../src/crafting.ts";
import { loadDatabase } from "../src/database.ts";
import type { ItemStack } from "../src/store.ts";
import { loadUniques } from "../src/uniques.ts";

const [DATA, DB, UNIQUES] = [loadCrafting(), loadDatabase(), loadUniques()];
const STACK: ItemStack = { itemId: 61010, amount: 1, equip: 0, identified: true, refine: 0, step: 0, broken: false,
  cards: [0, 0, 0, 0], options: [], uniqueId: "0", favorite: false, rental: false, locks: 0, moved: -1 };
const copiesOf = (...items: ItemStack[]) => ownedCopies(DATA, DB, UNIQUES, [{ where: "Kay's bag", items }], []);
const list = (items: ItemStack[], ranks: number[], unique: number[], set: number[], hidden: number[] = []) =>
  collectionItems(DATA, DB, UNIQUES, copiesOf(...items), (id) => uniqueRank(DATA, ranks, id), { unique, set },
    (id) => hidden.includes(id));

test("collectionItems_ShouldReadTheCollectorsRecord_WhenGivenItsWords", () => {
  // Bits 0 and 2 of the first word, bit 0 of the second, 31 to a word, and the third set piece.
  const items = list([], [], [5, 1], [4]);
  assert.deepEqual(items.filter(({ found }) => found).map(({ id }) => id), [61001, 61003, 61032, 62003]);
  assert.equal(items.length, UNIQUES.uniques.length + Object.keys(UNIQUES.setTiers).length + 19);
});

test("collectionItems_ShouldCountAMasterworkByItsCopiesAndRank_WhenNothingLogsIt", () => {
  const ranks = Array(6003).fill(0);
  ranks[6002] = 7;
  // An attuned Windstep Boots counts for the Masterwork it was attuned from.
  const items = list([{ ...STACK, itemId: 67103 }], ranks, [], []);
  assert.deepEqual(items.filter(({ found }) => found).map(({ id, copies, rank }) => [id, copies, rank]),
    [[67001, 1, 0], [67002, 0, 7]]);
});

test("collectionItems_ShouldLeaveOutWhatNobodyCanGet_WhenTheAccountDoesNotHaveIt", () => {
  const ids = (items: ItemStack[]) => list(items, [], [], [], [61010]).map(({ id }) => id);
  assert.ok(!ids([]).includes(61010));
  assert.ok(ids([STACK]).includes(61010));
});

test("inCollection_ShouldKeepWhatThePickAsksFor_WhenGivenEachFilter", () => {
  const items = list([STACK], [], [1], []);
  const picked = (pick: object) => items.filter((item) =>
    inCollection(UNIQUES, { show: "", kind: "", tier: 0, slot: "", wearer: "", ...pick }, item));
  assert.deepEqual(picked({ show: "owned" }).map(({ id }) => id), [61010]);
  assert.deepEqual(picked({ show: "found" }).map(({ id }) => id), [61001, 61010]);
  assert.equal(picked({ show: "missing" }).length, items.length - 2);
  const keeps = (pick: object, id: number) => picked(pick).some((item) => item.id === id);
  // A Tier 2 set piece, a Tier 3 garment for everybody, a Tier 1 ring and a Knight's lance.
  const [PIECE, DRAPE, RING, LANCE] = [62059, 61543, 61010, 61587];
  const tier = UNIQUES.setTiers[PIECE];
  assert.deepEqual([PIECE, DRAPE].map((id) => keeps({ kind: "set", tier }, id)), [true, false]);
  assert.ok(!keeps({ kind: "set", tier: tier + 1 }, PIECE));
  assert.deepEqual([DRAPE, RING].map((id) => keeps({ slot: "garment" }, id)), [true, false]);
  assert.deepEqual([LANCE, DRAPE].map((id) => keeps({ wearer: "Wizard" }, id)), [false, true]);
  assert.ok(keeps({ wearer: "Knight" }, LANCE));
});

test("rankLines_ShouldNameTheNextRankThatChangesEachLine_WhenAmountsRound", () => {
  const lines = rankLines(DATA, DB, { ...STACK, itemId: 62059 }, 9);
  assert.deepEqual(lines, [{ now: "Max HP +9%", rank: 13, next: "Max HP +10%" },
    { now: "", rank: 10, next: "All stats +1" }]);
  assert.deepEqual(rankLines(DATA, DB, { ...STACK, itemId: 62059 }, 12).at(-1),
    { now: "All stats +1", rank: 15, next: "All stats +2" });
});

test("rankLines_ShouldFollowARuleOfItsOwn_WhenAUniqueHasOne", () => {
  const line = (itemId: number, refine: number, rank: number, start: string) =>
    rankLines(DATA, DB, { ...STACK, itemId, refine }, rank).find(({ now }) => now.startsWith(start))!;
  // The Fair Copy at +15 and rank 5: 247% of 8, 16 and 40.
  assert.match(line(61722, 15, 5, "Use the same skill").now,
    /it does 20% more damage each time \(40% more at rank 5\), up to \+99%/);
  // Hand-Me-Down's limit grows too.
  assert.match(line(61762, 15, 5, "You grow into a fight").now, / 9\.9% more damage, up to \+49%/);
  const closer = line(61767, 0, 3, "Each new kind");
  assert.equal(closer.rank, 4);
  assert.match(closer.next, /^A step closer to what it does at rank 5/);
  assert.match(line(61767, 0, 4, "Each new kind").next, /^The full rank 5 effect/);
  // ATK and MATK percentages stop counting at 40.
  assert.match(line(61543, 15, 12, "For each monster").now, /ATK and MATK \+[\d.]+% \(up to \+40%\)/);
  // The Platform Shoes' damage doesn't grow with refining and ranks like other bonuses: only its limit does, past 5.
  const shoes = line(61769, 0, 12, "You do 3% more damage");
  assert.deepEqual([shoes.now.slice(-4), shoes.rank, shoes.next.slice(-4)], ["+37%", 13, "+38%"]);
});

test("rankLines_ShouldHaveACopysRolledBonuses_WhenItsRanksRaiseThem", () => {
  // A roll of 24 ATK (option 17) on a Trophy Hunter's Crest.
  const lines = rankLines(DATA, DB, { ...STACK, itemId: 61203, refine: 10, options: [[17, 24]] }, 0);
  assert.deepEqual(lines.find(({ now }) => now === "ATK +48"), { now: "ATK +48", rank: 1, next: "ATK +49" });
});

test("ownRules_ShouldReachTheirLimitSoonerUpToRank5_WhenTheItemsScriptRuns", () => {
  const at = (id: number, name: string, set: string, refine = 0) => [0, 1, 5, 6].map((rank) =>
    runScript(`${set}; ${Game.load().items.get(id)!.script}`, { refine, baseLevel: 275, jobLevel: 60, jobId: 0,
      params: {}, skills: {}, equipRefines: {}, equipIds: {}, wornIds: [id], jobIds: {}, rankOf: () => rank })
      .bonuses.find((bonus) => bonus.name === name)!.args.slice(name === "bCrowdRate" ? 0 : -1).join("/"));
  assert.deepEqual(at(61203, "bAddRace", "@trophy = 4"), ["8", "8", "16", "16"]);
  assert.deepEqual(at(61543, "bAtkRate", "@horde = 5"), ["10", "11", "16", "16"]);
  assert.deepEqual(at(61543, "bSubRace", "@horde = 4"), ["4", "4", "8", "8"]);
  assert.deepEqual(at(61722, "bSkillAtk", "@faircopies = 2"), ["16", "17", "32", "32"]);
  assert.deepEqual(at(61722, "bSkillAtk", "@faircopies = 5", 15), ["40", "44", "56", "56"]);
  assert.deepEqual(at(61767, "bAddClass", "@charge61767 = 2"), ["10", "11", "20", "20"]);
  assert.deepEqual(at(61769, "bCrowdRate", "@x = 0"), ["10/30", "9/30", "5/30", "5/31"]);
});

test("rankLines_ShouldCountTheCopysRefine_WhenItsRefined", () => {
  const first = (refine: number) => rankLines(DATA, DB, { ...STACK, refine }, 5)[0].now;
  assert.equal(first(0), "HP and SP recovery +110%");
  assert.equal(first(10), "HP and SP recovery +220%");
});

test("shownCopy_ShouldPickTheWornOneThenTheMostRefined_WhenThereAreSeveral", () => {
  const [plain, refined, worn] = [STACK, { ...STACK, refine: 9 }, { ...STACK, equip: 16 }];
  assert.equal(shownCopy(copiesOf(plain, refined, worn)).stack, worn);
  assert.equal(shownCopy(copiesOf(plain, refined)).stack, refined);
});
