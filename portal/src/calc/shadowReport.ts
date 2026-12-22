// Measures every shadow set (shadow.ts) and writes shadow.json beside it, with the items it measured. Reads
// benchmarks.json, which report.ts writes. Takes a few minutes; run it after changing a shadow set, the charms' bonuses,
// the caps or the calculator.
//   node src/calc/shadowReport.ts

import { writeFileSync } from "node:fs";
import { readJson } from "./benchmark.ts";
import { Game } from "./game.ts";
import { SHADOW_SETS, shadowPowers } from "./shadow.ts";

const game = Game.load();
const powers = shadowPowers(game, readJson("./benchmarks.json"))
  .map((row) => ({ ...row, ratio: Math.round(row.ratio * 100) / 100 }));
writeFileSync(new URL("shadow.json", import.meta.url), JSON.stringify({ powers,
  items: Object.fromEntries(SHADOW_SETS.flatMap(({ items }) => items).map((item) => [item, game.item(item)])) }, null,
  1) + "\n");
for (const { set, job, ratio, even } of powers) {
  console.log(`${set}, ${job}: ${ratio} times its charms, ${even === null ? "never even" : `even at +${even}`}`);
}
