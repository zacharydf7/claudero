import assert from "node:assert/strict";
import { test } from "node:test";
import { searchByName } from "../src/database.ts";

const NAMES = ["Little Poring Card", "Poring Card", "Poring", "Drops Card"].map((name) => ({ name }));

test("searchByName_ShouldPutExactThenStartingMatchesFirst_WhenGivenPartOfAName", () => {
  assert.deepEqual(searchByName(NAMES, " PORING ").map((i) => i.name), ["Poring", "Poring Card", "Little Poring Card"]);
});

test("searchByName_ShouldFindNothing_WhenGivenAnEmptySearch", () => {
  assert.deepEqual(searchByName(NAMES, "  "), []);
});
