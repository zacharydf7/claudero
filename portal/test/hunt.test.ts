import assert from "node:assert/strict";
import { test } from "node:test";
import { loadHunt } from "../src/hunt.ts";

test("loadHunt_ShouldReadEveryKindOfItem_WhenCalled", () => {
  const kinds = new Set(loadHunt().items.map((i) => i.kind));
  assert.deepEqual([...kinds].sort(), ["card", "set", "unique"]);
});
