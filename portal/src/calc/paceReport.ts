// The pace report (PROGRESSION.md, phase 1): median and 90th percentile hours to every chase item, and each upgrade
// material's income against its need. Reads benchmarks.json, which report.ts writes, and writes pace.json beside it.
//   node src/calc/paceReport.ts

import { readFileSync, writeFileSync } from "node:fs";
import { BANDS, type Benchmark } from "./benchmark.ts";
import { Game } from "./game.ts";
import {
  exclusiveTimes, hours, killsPerHour, materialRows, PACE, refineTimes, relicTimes, shadowSetTimes, skillUniqueTimes,
} from "./pace.ts";
import { marksIncome, MARKS, MARKS_SOURCES, type MarksSource } from "./marks.ts";
import { loadRelics } from "../relics.ts";
import { hasOwnTimes, loadRuns, runMinutes } from "./runs.ts";
import { SHADOW_SETS } from "./shadow.ts";

const game = Game.load();
const benchmarks: Benchmark[] = JSON.parse(readFileSync(new URL("benchmarks.json", import.meta.url), "utf8"));
const marks = marksIncome(game, benchmarks);
const runs = loadRuns();
const relics = loadRelics();
const skillUniques = skillUniqueTimes(game, benchmarks,
  Object.fromEntries(marks.map((row) => [row.band, row.perHour])), runs, relics);
const exclusives = exclusiveTimes(game, benchmarks, runs, relics);
const relicRewards = relicTimes(game, runs, relics);
const materials = materialRows(game, benchmarks);
const refines = refineTimes(game, materials);
const shadows = SHADOW_SETS.map(({ name, band: key, items }) => {
  const { chase } = marks.find((row) => row.band === key)!;
  const { drop, sure } = shadowSetTimes(game, benchmarks, BANDS.find((band) => band.key === key)!, items,
    chase.price / chase.hours);
  return { name, band: key, ...drop, sure };
});
const finite = (value: number) => Number.isFinite(value) ? Math.round(value * 100) / 100 : null;
writeFileSync(new URL("pace.json", import.meta.url), JSON.stringify({
  assumptions: PACE,
  chase: [...skillUniques, ...exclusives].map((c) => ({ ...c, median: finite(c.median), p90: finite(c.p90),
    sure: c.sure === undefined ? undefined : finite(c.sure) })),
  relics: relicRewards.map((r) => ({ ...r, hours: finite(r.hours) })),
  refines: refines.map((r) => ({ ...r, median: finite(r.median), p90: finite(r.p90) })),
  shadows: shadows.map((s) => ({ ...s, median: finite(s.median), p90: finite(s.p90), sure: finite(s.sure) })),
  marks: marks.map(({ band, sources, perHour, chase }) => ({ band, perHour: finite(perHour),
    chase: { ...chase, hours: finite(chase.hours) },
    sources: Object.fromEntries(Object.entries(sources).map(([source, value]) => [source, finite(value)])) })),
  materials: materials.map((m) => ({ ...m, ratio: finite(m.ratio) })),
}, null, 1) + "\n");

const lines = ["# Pace", "", "## Kill speed", "", "| Band | Kills an hour |", "| --- | --- |"];
for (const band of BANDS) {
  lines.push(`| ${band.name} | ${Math.round(killsPerHour(benchmarks, band))} |`);
}
const bandName = (key?: string) => BANDS.find((band) => band.key === key)?.name ?? "";
const sources = Object.keys(MARKS_SOURCES) as MarksSource[];
lines.push("", `## Marks an hour, over the first ${MARKS.hours} hours in a band`, "",
  `| Band | ${sources.join(" | ")} | Total | Dearest unique | Wants over income |`,
  `| --- |${" --- |".repeat(sources.length + 3)}`, ...marks.map((m) => `| ${bandName(m.band)} | ` +
    `${sources.map((source) => m.sources[source].toFixed(1)).join(" | ")} | ${m.perHour.toFixed(1)} | ` +
    `${m.chase.price} in ${hours(m.chase.hours)} | ${m.wantsOverIncome.toFixed(1)} |`));
lines.push("", "## Skill uniques for each class's main skill", "",
  "| Band | Class | Unique | Median | 90th percentile | Cash Shop | Source |", "| --- | --- | --- | --- | --- | --- | --- |");
for (const c of skillUniques) {
  lines.push(`| ${bandName(c.band)} | ${c.job?.replaceAll("_", " ")} | ${c.name} | ${hours(c.median)} | ` +
    `${hours(c.p90)} | ${c.sure === undefined ? "not sold" : hours(c.sure)} | ${c.source} |`);
}
lines.push("", "## Exclusive uniques, Venture chase uniques and mythics", "",
  "| Unique | Kind | Median | 90th percentile | With relics | Source |", "| --- | --- | --- | --- | --- | --- |");
for (const c of [...exclusives].sort((a, b) => a.median - b.median)) {
  lines.push(`| ${c.name} | ${c.kind} | ${hours(c.median)} | ${hours(c.p90)} | ` +
    `${c.sure === undefined ? "-" : hours(c.sure)} | ${c.source} |`);
}
lines.push("", "## Shadow sets (field elites, or Marks)", "", "| Band | Set | Median | 90th percentile | Cash Shop |",
  "| --- | --- | --- | --- | --- |", ...shadows.map((s) =>
    `| ${bandName(s.band)} | ${s.name} | ${hours(s.median)} | ${hours(s.p90)} | ${hours(s.sure)} |`));
lines.push("", "## Relics", "", "| Instance | Minutes a run | Reward | Clears | Hours |", "| --- | --- | --- | --- | --- |",
  ...relicRewards.map((r) => {
    const { run } = relics.find((i) => i.instance === r.instance)!;
    return `| ${r.instance} | ${runMinutes(runs, run).toFixed(1)}${hasOwnTimes(runs, run) ? "" : " (other instances')"} | ` +
      `${r.name} | ${r.clears} | ${hours(r.hours)} |`;
  }));
lines.push("", "## Refining one item past +10", "", "| Band | Levels | Median | 90th percentile |",
  "| --- | --- | --- | --- |", ...refines.map((r) =>
    `| ${bandName(r.band)} | +${r.from} to +${r.to} | ${hours(r.median)} | ${hours(r.p90)} |`));
lines.push("", `## Upgrade materials (need: ${PACE.refinedPieces} pieces to the band's refine level in ` +
  `${PACE.bandHours} hours, and one past +10 in the third-class bands)`, "",
  "| Band | Material | Drop a kill | Income an hour | Need an hour | Ratio | Sources |",
  "| --- | --- | --- | --- | --- | --- | --- |");
for (const m of materials) {
  lines.push(`| ${bandName(m.band)} | ${m.name} | ${m.dropChance ? `${m.dropChance.toFixed(2)}%` : "-"} | ` +
    `${m.incomePerHour.toFixed(1)} | ${m.needPerHour.toFixed(1)} | ` +
    `${Number.isFinite(m.ratio) ? m.ratio.toFixed(2) : "no need"} | ${m.sources} |`);
}
console.log(lines.join("\n"));
