import assert from "node:assert/strict";
import { test } from "node:test";
import { loadActs, logWithFeatures } from "../src/acts.ts";

test("logWithFeatures_ShouldEndAFeaturesQuestsForEveryCharacter_WhenTheAccountOpenedIt", () => {
  const quests = loadActs().acts[0].quests;
  const log = [{ questId: 90001, state: 1, counts: [3] }, { questId: 98002, state: 1, counts: [] }];
  assert.deepEqual(logWithFeatures(quests, log, 0), log);
  assert.deepEqual(logWithFeatures(quests, log, 1), [log[0],
    ...[98001, 98002, 98003, 98004, 98005].map((questId) => ({ questId, state: 2, counts: [] }))]);
});
