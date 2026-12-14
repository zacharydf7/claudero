import assert from "node:assert/strict";
import { test } from "node:test";
import { loadAdventures } from "../src/adventures.ts";

test("loadAdventures_ShouldReadEveryVentureWithFiveStars_WhenCalled", () => {
  const ventures = loadAdventures().ventures;
  assert.ok(ventures.length >= 5);
  for (const venture of ventures) assert.equal(venture.stars.length, 5, venture.name);
});
