// Measures every mythic (mythics.ts) and writes mythics.json beside it, with the items it measured. Reads
// benchmarks.json, which report.ts writes. Takes a few minutes; run it after changing a mythic, the uniques, the caps or
// the calculator, or opening a band.
//   node src/calc/mythicReport.ts

import { writeFileSync } from "node:fs";
import { readJson } from "./benchmark.ts";
import { Game } from "./game.ts";
import { mythicPowers, MYTHICS } from "./mythics.ts";

const game = Game.load();
const powers = mythicPowers(game, readJson("./benchmarks.json"))
  .map((row) => ({ ...row, ratio: Math.round(row.ratio * 100) / 100 }));
writeFileSync(new URL("mythics.json", import.meta.url), JSON.stringify({ powers,
  items: Object.fromEntries(MYTHICS.map(({ item }) => [item, game.item(item)])) }, null, 1) + "\n");
for (const { item, band, ratio } of powers) console.log(`${game.item(item).name}, ${band}: ${ratio} times`);
