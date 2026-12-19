// The test server side of the measurements: its database, logging a character in, and queuing work for the
// BenchMeasure script (deploy/testserver/npc/measure.txt). Only the test server on this PC is ever used.

import mysql, { type Connection, type ResultSetHeader, type RowDataPacket } from "mysql2/promise";
import { connect } from "./gameClient.ts";

export function openTestDb(): Promise<Connection> {
  return mysql.createConnection({ host: "127.0.0.1", port: 3308, user: "ragnarok", password: "ragnarok",
    database: "ragnarok" });
}

export const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms));

/** Logs the account's character in the given slot in, runs the work, and logs it out. */
export async function whileLoggedIn<T>(user: string, slot: number, work: () => Promise<T>): Promise<T> {
  const session = await connect({ host: "127.0.0.1", loginPort: 6901, user, password: "tester", slot });
  try {
    await sleep(3000);
    return await work();
  } finally {
    session.close();
    await sleep(2000);
  }
}

export type CaseRow = {
  account_id: number;
  char_id: number;
  /** The dummy to attack, or 0 for a snapshot of the character's permanent totals. */
  mob_id: number;
  skill_id?: number;
  skill_lv?: number;
  ground?: number;
  actions?: number;
  wait_ms?: number;
  rest_ms?: number;
  spheres?: number;
  /** Buffs the character casts on itself first, as "skill ID,level;..." */
  buffs?: string;
  bonus?: string;
  /** What the skill needs, named like skill_db's State. */
  mount?: string;
  /** A skill cast before each action, as "skill ID,level,milliseconds until the action,1 to cast it on oneself". */
  pre?: string;
  /** 1 to measure the hits the monster lands on the character instead. */
  incoming?: number;
};

/** Queues a case for BenchMeasure and waits until it's done; the character must be logged in. */
export async function runCase(db: Connection, row: CaseRow): Promise<number> {
  const values = { skill_id: 0, skill_lv: 0, ground: 0, actions: 0, wait_ms: 0, bonus: "", ...row };
  const [inserted] = await db.query<ResultSetHeader>("INSERT INTO bench_case SET ?", [values]);
  const id = inserted.insertId;
  const deadline = Date.now() + 120_000 + values.actions * (values.wait_ms + (values.rest_ms ?? 0));
  for (;;) {
    const [rows] = await db.query<RowDataPacket[]>("SELECT state FROM bench_case WHERE id = ?", [id]);
    if (rows[0]?.state === 2) return id;
    if (Date.now() > deadline) throw new Error(`Case ${id} timed out in state ${rows[0]?.state}`);
    await sleep(2000);
  }
}
