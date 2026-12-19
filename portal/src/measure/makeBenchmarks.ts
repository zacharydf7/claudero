// Makes a band's benchmark characters on the test server (deploy/testserver.sh), for playtests: each class's fresh or
// invested build from benchmarks.json (report.ts writes it), as "<class> F<band>" or "<class> I<band>". Each has its
// own account, which logs in as bench<id> with the password "tester", and starts in Prontera; the accounts are GMs, so
// @warp reaches the band's maps. Capped builds raise their layers with bonuses no item carries, so they stay in the
// calculator.
//   node src/measure/makeBenchmarks.ts <band> [fresh|invested] [class]
// It talks to the test server's database on 127.0.0.1:3308 and never touches the live server.

import { readFileSync } from "node:fs";
import { BANDS, type Benchmark } from "../calc/benchmark.ts";
import { Game } from "../calc/game.ts";
import { createCharacter } from "./bench.ts";
import { openTestDb } from "./harness.ts";

/** Benchmark characters for playtests take IDs from here up, by their place in benchmarks.json. */
const FIRST_ID = 2_200_000;

async function main([bandKey, kind = "invested", job]: string[]): Promise<void> {
  const band = BANDS.find((b) => b.key === bandKey);
  if (!band || !["fresh", "invested"].includes(kind)) {
    console.error(`Usage: node src/measure/makeBenchmarks.ts <${BANDS.map((b) => b.key).join("|")}> `
      + "[fresh|invested] [class]");
    process.exitCode = 1;
    return;
  }
  const game = Game.load();
  const benchmarks: Benchmark[] = JSON.parse(readFileSync(new URL("../calc/benchmarks.json", import.meta.url), "utf8"));
  const db = await openTestDb();
  try {
    for (const [index, benchmark] of benchmarks.entries()) {
      if (benchmark.band !== band.key || benchmark.kind !== kind || (job && benchmark.job !== job)) continue;
      const id = FIRST_ID + index;
      const name = `${benchmark.job.replaceAll("_", " ")} ${kind[0].toUpperCase()}${BANDS.indexOf(band) + 1}`;
      await createCharacter(db, game, id, benchmark.build, name);
      console.log(`${name}: log in as bench${id}`);
    }
  } finally {
    await db.end();
  }
}

if (import.meta.main) await main(process.argv.slice(2));
