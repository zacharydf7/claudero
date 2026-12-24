import assert from "node:assert/strict";
import { test } from "node:test";
import { atlasOffer, atlasPoints, atlasProgress, branchTaken, loadAtlas, treeAfter } from "../src/atlas.ts";
import { journalRecord, loadJournal } from "../src/journal.ts";
import type { WebRequest } from "../src/store.ts";

const DATA = loadAtlas();
const { stars: STARS } = loadJournal();
const progress = (fields = {}) => ({ open: true, tree: 0, stars: 0, tier: 0, guardians: 0, ...fields });
const request = (kind: WebRequest["kind"], node: number, state: WebRequest["state"] = "pending"): WebRequest =>
  ({ id: 1, charId: 0, kind, arg: String(node), createdAt: new Date(0), state, message: "", doneAt: null });

test("loadAtlas_ShouldGiveFiveWholeTextsToEachBranch_WhenCalled", () => {
  assert.equal(DATA.nodes.length, DATA.branches.length * 5);
  for (const { name, text } of DATA.nodes) assert.match(text, /^[A-Z].*\.$/, name);
});

test("atlasProgress_ShouldCountStarsButNotMasteryPayouts_WhenGivenTheAccountsVariables", () => {
  const [first, second] = STARS.maps.map(({ map }) => map);
  const journal = journalRecord([{ key: `#StarGot_${first}`, index: 0, value: 127 },
    { key: `#StarGot_${second}`, index: 0, value: 3 }]);
  const numbers = new Map([["#WayOpen", [1]], ["#AtlasTree", [33]], ["#WayBest", [12]], ["#WayGuardian", [2]]]);
  assert.deepEqual(atlasProgress(DATA, STARS, numbers, journal),
    { open: true, tree: 33, stars: 8, tier: 12, guardians: 1 });
});

test("atlasPoints_ShouldRoundEachSourceDown_WhenGivenLeftovers", () => {
  assert.equal(atlasPoints(DATA, progress({ stars: 74, tier: 7, guardians: 2 })), 2 + 3 + 2);
});

test("atlasPoints_ShouldStopShortOfTheWholeTree_WhenEverythingIsDone", () => {
  const all = progress({ stars: STARS.maps.length * 6, tier: 20, guardians: DATA.guardians.length });
  assert.equal(atlasPoints(DATA, all), DATA.most);
  assert.ok(DATA.most < DATA.nodes.length);
});

test("branchTaken_ShouldCountOnlyItsBranch_WhenTheTreeHoldsOthers", () => {
  assert.deepEqual([0, 1, 5].map((branch) => branchTaken(0b111 | 1 << 5 | 31 << 25, branch)), [3, 1, 5]);
});

test("treeAfter_ShouldApplyTheOldestFirst_WhenGivenANodeTakenAndGivenBack", () => {
  // Newest first, as the store gives them.
  assert.equal(treeAfter(1, [request("AtlasDrop", 1), request("AtlasTake", 1), request("AtlasTake", 5)]), 1 | 1 << 5);
  assert.equal(treeAfter(1, [request("AtlasTake", 1), request("AtlasDrop", 1)]), 3);
  assert.equal(treeAfter(1, [request("AtlasTake", 1, "refused")]), 1);
});

test("atlasOffer_ShouldOfferTheNextNodeAndTheLastOne_WhenPointsAndMarksAreThere", () => {
  const offers = (fields: object, marks: number, tree: number) =>
    [0, 1, 2, 3].map((node) => atlasOffer(DATA, progress(fields), tree, marks, node));
  assert.deepEqual(offers({ tier: 6 }, 20, 3), [null, "AtlasDrop", "AtlasTake", null]);
  assert.deepEqual(offers({ tier: 4 }, 19, 3), [null, null, null, null]);
  assert.deepEqual(offers({ tier: 6, open: false }, 20, 3), [null, null, null, null]);
});
