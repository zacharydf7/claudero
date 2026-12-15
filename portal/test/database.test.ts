import assert from "node:assert/strict";
import { test } from "node:test";
import { type DbItem, searchByEffect, searchByName } from "../src/database.ts";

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
