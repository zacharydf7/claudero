import assert from "node:assert/strict";
import { test } from "node:test";
import { type DbItem, loadDatabase, searchByEffect, searchByName } from "../src/database.ts";
import { monsterPage } from "../src/databaseViews.ts";

const NAMES = ["Little Poring Card", "Poring Card", "Poring", "Drops Card"].map((name) => ({ name }));

test("searchByName_ShouldPutExactThenStartingMatchesFirst_WhenGivenPartOfAName", () => {
  assert.deepEqual(searchByName(NAMES, " PORING ").map((i) => i.name), ["Poring", "Poring Card", "Little Poring Card"]);
});

test("searchByName_ShouldFindNothing_WhenGivenAnEmptySearch", () => {
  assert.deepEqual(searchByName(NAMES, "  "), []);
});

const item = (name: string, description: string[]) => ({ id: 1, name, type: "Weapon", weight: 1, description }) as DbItem;
const ITEMS = [item("Headsman's Axe", ["^C47A00Enables Bash Lv 10^000000", "^C47A00Bash damage +100%^000000", "STR +5"]),
  item("Basher", ["^C47A00Bashing damage +5%^000000"]), item("Aegis", ["Magnum   Break damage +10%", "(Bash) +1"])];

test("searchByEffect_ShouldFindWholeWordsWithTheirLines_WhenGivenAnEffect", () => {
  assert.deepEqual(searchByEffect(ITEMS, "bash"), [{ item: ITEMS[2], lines: ["(Bash) +1"] },
    { item: ITEMS[0], lines: ["Enables Bash Lv 10", "Bash damage +100%"] }]);
});

test("searchByEffect_ShouldMatchThePhrase_WhenGivenSeveralWords", () => {
  assert.deepEqual(searchByEffect(ITEMS, " magnum break ").map((found) => found.lines), [["Magnum   Break damage +10%"]]);
  assert.deepEqual(searchByEffect(ITEMS, "damage bash"), []);
});

test("searchByEffect_ShouldMatchRegexCharactersLiterally_WhenGivenThem", () => {
  assert.deepEqual(searchByEffect(ITEMS, "+100%").map((found) => found.lines), [["Bash damage +100%"]]);
  assert.deepEqual(searchByEffect(ITEMS, "(Bash)").map((found) => found.item.name), ["Aegis"]);
  assert.deepEqual(searchByEffect(ITEMS, "[.*"), []);
});

test("searchByEffect_ShouldFindNothing_WhenGivenAnEmptySearch", () => {
  assert.deepEqual(searchByEffect(ITEMS, "  "), []);
});

test("monsterPage_ShouldMarkItsZonesOnTheMinimap_WhenItKeepsToPartsOfAMap", () => {
  const db = loadDatabase();
  const slime = { ...db.monster.get(31117)!, maps: [["a1_fild01", 10]] as [string, number][],
    zones: { a1_fild01: [[10, 20, 9, 5, 8], [30, 30, 0, 0, 1]] as [number, number, number, number, number][] } };
  const body = String(monsterPage(db, slime));
  // Greenwood Road is 280 by 400 cells, so its minimap leaves 60 cells empty on each side, and y runs up from the
  // bottom.
  assert.match(body, /<svg viewBox="0 0 400 400"/);
  assert.match(body, /<rect x="61" y="374" width="19" height="11" opacity="0.75"/);
  assert.match(body, /<circle cx="90.5" cy="369.5"/);
  assert.match(body, /\(1 more spawns anywhere on the map\)/);
});

test("monsterPage_ShouldLoadItsMinimapsOnlyOnceOpened_WhenItHasZonesOnManyMaps", () => {
  const db = loadDatabase();
  // Green Plants have zones on dozens of the Memory Rifts' maps.
  const body = String(monsterPage(db, db.monster.get(1080)!));
  assert.match(body, /<summary>Show the \d+ maps<\/summary><template><div class="spawn-maps"><figure/);
  assert.match(body, /<script>document\.getElementById\("spawn-fold"\)\.addEventListener\("toggle"/);
});

test("monsterPage_ShouldShowNoMinimap_WhenItSpawnsAllOverItsMaps", () => {
  const db = loadDatabase();
  assert.doesNotMatch(String(monsterPage(db, { ...db.monster.get(31117)!, zones: undefined })), /<svg viewBox/);
});
