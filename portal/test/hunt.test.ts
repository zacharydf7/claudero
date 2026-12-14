import assert from "node:assert/strict";
import { test } from "node:test";
import { loadHunt, searchHunt, type HuntData, type HuntItem } from "../src/hunt.ts";

const item = (name: string): HuntItem => ({ id: 0, name, kind: "card" });
const DATA: HuntData = {
  tiers: [""], items: [item("Little Poring Card"), item("Poring Card"), item("Poring"), item("Drops Card")],
};

test("searchHunt_ShouldPutExactThenStartingMatchesFirst_WhenGivenPartOfAName", () => {
  assert.deepEqual(searchHunt(DATA, " PORING ").map((i) => i.name), ["Poring", "Poring Card", "Little Poring Card"]);
});

test("searchHunt_ShouldFindNothing_WhenGivenAnEmptySearch", () => {
  assert.deepEqual(searchHunt(DATA, "  "), []);
});

test("loadHunt_ShouldReadEveryKindOfItem_WhenCalled", () => {
  const kinds = new Set(loadHunt().items.map((i) => i.kind));
  assert.deepEqual([...kinds].sort(), ["card", "set", "unique"]);
});
