// Measures every band (PROGRESSION.md, phase 1): fresh, invested and capped benchmarks for each class, the caps the cap
// rule gives, and each third class's top three skills. Writes caps.json and benchmarks.json beside it, and the caps for
// the game to db/layer_caps.yml, and prints a Markdown report. Takes about an hour.
//   node src/calc/report.ts

import { writeFileSync } from "node:fs";
import {
  ASSUMPTIONS, BANDS, type Benchmark, bandBenchmarks, bandCaps, capBuild, fieldMix, KITS, middleSeconds, power,
  rankSkills, windowMisses,
} from "./benchmark.ts";
import { capsYaml } from "./capsFile.ts";
import { Game } from "./game.ts";
import { LAYERS } from "./layers.ts";

const game = Game.load();
const write = (name: string, data: unknown) => writeFileSync(new URL(name, import.meta.url),
  typeof data === "string" ? data : JSON.stringify(data, null, 1) + "\n");

const benchmarks: Benchmark[] = [];
const caps: Array<{ band: string; name: string; minLevel: number; maxLevel: number; caps: Record<string, number> }> = [];
for (const band of BANDS) {
  const mix = fieldMix(game, game.monster(band.reference));
  const measured = bandBenchmarks(game, band);
  const bandCap = bandCaps(measured, caps.at(-1)?.caps);
  for (const invested of measured.filter((b) => b.kind === "invested")) {
    const build = capBuild(game, invested.build, invested.power.skill, bandCap);
    measured.push({ band: band.key, job: invested.job, kind: "capped", build,
      power: power(game, build, mix, ASSUMPTIONS.accountLayer.capped) });
  }
  benchmarks.push(...measured);
  caps.push({ band: band.key, name: band.name, minLevel: band.minLevel, maxLevel: band.maxLevel, caps: bandCap });
  console.error(`Measured ${band.name}`);
}

write("caps.json", { rule: "1.5 times the band's highest invested value, rounded to the nearest 5", bands: caps });
write("../../../db/layer_caps.yml", capsYaml(caps));
write("benchmarks.json", benchmarks.map((b) => ({ ...b, power: { ...b.power, damage: Math.round(b.power.damage),
  dps: Math.round(b.power.dps), seconds: Math.round(b.power.seconds * 100) / 100,
  ehp: Math.round(b.power.ehp), hitTaken: Math.round(b.power.hitTaken * 10) / 10 } })));

// The report.
const lines: string[] = ["# Phase 1 measurements", ""];
const shown = LAYERS.filter((layer) => caps.some((row) => row.caps[layer.key] > 0));
lines.push("## Caps by band (cap rule)", "", `| Band | Levels | ${shown.map((l) => l.label).join(" | ")} |`,
  `| --- | --- | ${shown.map(() => "---").join(" | ")} |`);
for (const row of caps) {
  lines.push(`| ${row.name} | ${row.minLevel}-${row.maxLevel} | ${shown.map((l) => row.caps[l.key]).join(" | ")} |`);
}
lines.push("", "## Power window", "",
  "Fresh builds against the monsters of the band's entry map, invested and capped builds against those of its last",
  "map: the main action, the mean seconds to kill weighted by how many of each monster spawn, and the hardest average",
  "hit among them as a % of Max HP.", "", "| Band | Middle class, fresh | Middle class, invested |", "| --- | --- | --- |",
  ...BANDS.map((band) => `| ${band.name} | ${middleSeconds(benchmarks, band.key, "fresh").toFixed(1)} s | ` +
    `${middleSeconds(benchmarks, band.key, "invested").toFixed(1)} s |`), "",
  "| Band | Class | Fresh action | Fresh seconds | Fresh hit % | Invested action | Invested seconds | Invested hit % | " +
  "Capped seconds | Misses |",
  "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |");
for (const band of BANDS) {
  for (const kit of KITS[band.classes]) {
    const get = (kind: string) => benchmarks.find((b) => b.band === band.key && b.job === kit.job && b.kind === kind);
    const [fresh, invested, capped] = [get("fresh"), get("invested"), get("capped")];
    if (!fresh || !invested || !capped) continue;
    const misses = [...windowMisses("fresh", fresh.power), ...windowMisses("invested", invested.power)];
    lines.push(`| ${band.name} | ${kit.job.replaceAll("_", " ")} | ${fresh.power.skill ?? "attacks"} | ` +
      `${fresh.power.seconds.toFixed(1)} | ${fresh.power.hitTaken.toFixed(1)} | ${invested.power.skill ?? "attacks"} | ` +
      `${invested.power.seconds.toFixed(1)} | ${invested.power.hitTaken.toFixed(1)} | ${capped.power.seconds.toFixed(1)} | ` +
      `${misses.join("; ") || "none"} |`);
  }
}
const ember = BANDS.find((band) => band.classes === "third")!;
lines.push("", `## Top three skills of each third class (invested, ${ember.name}, single-target DPS on its last map)`,
  "");
for (const kit of KITS.third) {
  const invested = benchmarks.find((b) => b.band === ember.key && b.job === kit.job && b.kind === "invested");
  if (!invested) continue;
  const top = rankSkills(game, invested.build, fieldMix(game, game.monster(ember.reference))).slice(0, 3);
  lines.push(`- ${kit.job.replaceAll("_", " ")}: ${top.map((t) => `${game.skill(t.skill).description} ` +
    `(${Math.round(t.dps).toLocaleString("en-US")})`).join(", ")}`);
}
console.log(lines.join("\n"));
