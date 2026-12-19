// Reports each damage layer's real maximum today, from the dump loaded on the test server (deploy/testserver.sh): for
// every character of level 10 or more, the calculator reads its gear's layers, and the test server logs it in and
// takes the in-game totals of gear and account bonuses together (getpermanentstats). Prints Markdown.
//   node src/measure/maxima.ts

import type { Connection, RowDataPacket } from "mysql2/promise";
import { buildFromRows, type CharacterRow, type InventoryRow, type SkillRow } from "../calc/character.ts";
import { Game } from "../calc/game.ts";
import { LAYERS, layerValues } from "../calc/layers.ts";
import { computeStatus } from "../calc/status.ts";
import { openTestDb, runCase, whileLoggedIn } from "./harness.ts";

/** The in-game totals worth reporting, by getpermanentstats name: each a % or a flat value. */
const TOTALS: Record<string, string> = {
  damage: "Damage % against every monster (race, element, size and class catch-alls)",
  magic: "Magic damage % against every monster",
  atkrate: "Melee or ranged damage %",
  reduction: "Damage reduction % from every monster",
  melee: "Melee reduction %",
  ranged: "Ranged reduction %",
  spell: "Magic reduction %",
  cast: "Variable cast time %",
  delay: "After-cast delay %",
  cri: "Critical (tenths)",
  maxhp: "Max HP",
  atk: "ATK",
  matk: "MATK",
};

type Row = { name: string; values: Record<string, number> };

/** Totals where lower is stronger. */
const LOWER = new Set(["cast", "delay"]);

/** The strongest value and every character that reaches it, as one Markdown table row. */
function top(label: string, rows: Row[], key: string): string {
  const sign = LOWER.has(key) ? -1 : 1;
  const best = sign * Math.max(...rows.map((row) => sign * (row.values[key] ?? 0)));
  const who = best ? rows.filter((row) => row.values[key] === best).map((row) => row.name).join(", ") : "nobody";
  return `| ${label} | ${best} | ${who} |`;
}

async function snapshot(db: Connection, character: RowDataPacket): Promise<Record<string, number>> {
  const id = await whileLoggedIn(`test${character.account_id}`, character.char_num, () =>
    runCase(db, { account_id: character.account_id, char_id: character.char_id, mob_id: 0 }));
  const [rows] = await db.query<RowDataPacket[]>("SELECT name, value FROM bench_snapshot WHERE case_id = ?", [id]);
  return Object.fromEntries(rows.map((row) => [row.name, Number(row.value)]));
}

async function main(): Promise<void> {
  const game = Game.load();
  const db = await openTestDb();
  const gear: Row[] = [];
  const totals: Row[] = [];
  try {
    const [characters] = await db.query<RowDataPacket[]>(
      "SELECT * FROM `char` WHERE base_level >= 10 AND char_id < 2100000 ORDER BY base_level DESC");
    for (const character of characters) {
      const [inventory] = await db.query<RowDataPacket[]>("SELECT * FROM inventory WHERE char_id = ? AND equip > 0",
        [character.char_id]);
      const [skills] = await db.query<RowDataPacket[]>("SELECT id, lv FROM skill WHERE char_id = ?",
        [character.char_id]);
      const build = buildFromRows(game, character as CharacterRow, inventory as InventoryRow[], skills as SkillRow[]);
      const status = computeStatus(game, build);
      const name = `${character.name} (${status.jobName.replaceAll("_", " ")} ${character.base_level})`;
      gear.push({ name, values: layerValues(status) });
      totals.push({ name, values: await snapshot(db, character) });
      console.error(`Read ${name}`);
    }
  } finally {
    await db.end();
  }
  const lines = [
    `# Layer maxima today (${gear.length} characters of level 10 or more)`, "",
    "## Gear and cards, by the calculator (best single target for race, size and element)", "",
    "| Layer | Max | Characters |", "| --- | --- | --- |",
    ...LAYERS.map((layer) => top(layer.label, gear, layer.key)), "",
    "## In game, gear and account bonuses together (getpermanentstats)", "",
    "| Total | Max | Characters |", "| --- | --- | --- |",
    ...Object.entries(TOTALS).map(([key, label]) => top(label, totals, key)),
  ];
  console.log(lines.join("\n"));
}

await main();
