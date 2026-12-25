// Checks the damage calculator against the test server (deploy/testserver.sh): each case makes a benchmark
// character, logs it in, has the test server's BenchMeasure script attack a training dummy with it, and compares the
// average damage per action with the calculator's expected damage.
//   node src/measure/bench.ts            runs every case
//   node src/measure/bench.ts <name>...  runs the named cases
//   node src/measure/bench.ts --status   compares each case's character status (ATK, MATK, HIT...) instead
// It talks to the test server's database on 127.0.0.1:3308 and its login server on 127.0.0.1:6901; it never touches
// the live server.

import type { Connection, RowDataPacket } from "mysql2/promise";
import { expectedDamage, targetOf } from "../calc/battle.ts";
import { capsFor, castCycle, monsterHit, womenOnly } from "../calc/benchmark.ts";
import { selfBuffs, withSelfBuffs } from "../calc/buffs.ts";
import { Game, type MonsterAttack } from "../calc/game.ts";
import { runScript } from "../calc/script.ts";
import { skillModel } from "../calc/skills.ts";
import { EQUIP_BITS } from "../calc/character.ts";
import { type Build, computeStatus, type Equipped, ownMastery, trainedClass } from "../calc/status.ts";
import { openTestDb, runCase, whileLoggedIn } from "./harness.ts";
import { CASES, type BenchCase, fourthClassCases, mainSkillCases, otherSkillCases } from "./cases.ts";

/** The calculator passes when the measured average is within this % of its expected damage. */
export const TOLERANCE = 5;

/** Benchmark characters take account and character IDs from here up, apart from players' own. */
const FIRST_ID = 2_100_000;

/** What Enchant Deadly Poison takes on Renewal, which skill_db doesn't list. */
const POISON_BOTTLE = 678;

/** The Night Watch's grenades, of which some skills throw 15 at once. */
const GRENADE = 1000564;
/** What Slug Shot throws. */
const SLUG_BULLET = 25187;

/** A 10-weight Steel: a full cart of it raises Cart Tornado's damage as the calculator assumes. */
const STEEL = 999;

/** Where benchmark characters stand: open town ground without monsters, too far apart to hit each other's dummies. */
const SPOTS = [["prontera", 203, 179], ["prontera", 156, 64], ["payon", 159, 210], ["payon", 108, 311], ["payon", 250, 240],
  ["payon", 211, 161], ["alberta", 175, 66], ["yuno", 157, 167], ["yuno", 161, 75], ["rachel", 59, 244], ["rachel", 257, 123],
  ["veins", 288, 200], ["veins", 85, 225], ["veins", 117, 171], ["einbroch", 157, 297], ["einbroch", 229, 194],
  ["amatsu", 252, 237], ["amatsu", 57, 111], ["louyang", 220, 196], ["louyang", 66, 214], ["louyang", 219, 55]] as const;

/** This run's spot. */
let spot: typeof SPOTS[number] = SPOTS[0];

/** Takes a spot no other run is using, for as long as the connection stays open. */
async function claimSpot(db: Connection): Promise<void> {
  for (const [index, free] of SPOTS.entries()) {
    const [[row]] = await db.query<RowDataPacket[]>("SELECT GET_LOCK(?, 0) AS taken", [`bench_spot_${index}`]);
    if (!row.taken) continue;
    spot = free;
    return;
  }
  throw new Error(`All ${SPOTS.length} measuring spots are in use`);
}

/**
 * The case's build as the server has it: with its skills' prerequisites, the mastery its own line earns on a new
 * account, the self-buffs it casts for the case, and its bonus script's bonuses.
 */
function caseBuild(game: Game, bench: BenchCase): Build {
  let build: Build = { ...bench.build, skills: withPrerequisites(game, bench.build),
    mastery: bench.build.mastery ?? ownMastery(game, bench.build), caps: capsFor(bench.build.baseLevel) };
  if (bench.buffed) build = withSelfBuffs(game, build, bench.skill);
  if (bench.spheres) build.spheres = bench.spheres;
  if (!bench.bonus) return build;
  const result = runScript(bench.bonus, {
    refine: 0, baseLevel: build.baseLevel, jobLevel: build.jobLevel, jobId: build.job, params: {},
    skills: build.skills, equipRefines: {}, equipIds: {}, wornIds: [], jobIds: game.jobIds,
  });
  return { ...build, extra: [...(build.extra ?? []), ...result.bonuses] };
}

/** The attack skill the monster of an incoming case uses, if it names one. */
function monsterAttack(game: Game, bench: BenchCase): MonsterAttack | undefined {
  if (!bench.incoming || !bench.skill) return undefined;
  const attack = game.monster(bench.monster).attacks?.find(({ skill }) => skill === bench.skill);
  if (!attack) throw new Error(`Monster ${bench.monster} doesn't use ${bench.skill}`);
  return attack;
}

export function expected(game: Game, bench: BenchCase): number {
  const build = caseBuild(game, bench);
  const status = computeStatus(game, build);
  if (bench.incoming) {
    const attack = monsterAttack(game, bench);
    return monsterHit(game.monster(bench.monster), status, false, attack).taken * (attack?.hits ?? 1);
  }
  const target = targetOf(game.monster(bench.monster));
  const skill = bench.skill ? skillModel(bench.skill) : undefined;
  const before = (bench.pre ?? []).reduce((sum, name) =>
    sum + expectedDamage(game, status, target, skillModel(name), build.skills[name]), 0);
  return (bench.factor ?? 1) * (before + expectedDamage(game, status, target, skill, bench.level ?? 1));
}

/** Makes the build as a character on its own account, which logs in as bench<id> with the password "tester". */
export async function createCharacter(db: Connection, game: Game, id: number, build: Build,
  name = `Bench${id - FIRST_ID}`): Promise<void> {
  for (const table of ["inventory", "cart_inventory", "skill", "bonus_script", "sc_data", "skillcooldown",
    "char_reg_num"]) {
    await db.query(`DELETE FROM \`${table}\` WHERE char_id = ?`, [id]);
  }
  await db.query("DELETE FROM acc_reg_num WHERE account_id = ?", [id]);
  for (const [index, rank] of (build.mastery ?? []).entries()) {
    if (rank) await db.query("INSERT INTO acc_reg_num (account_id, `key`, `index`, value) VALUES (?, '#Mastery', ?, ?)",
      [id, index, rank]);
  }
  await db.query("DELETE FROM `char` WHERE char_id = ?", [id]);
  await db.query("DELETE FROM login WHERE account_id = ?", [id]);
  await db.query("INSERT INTO login (account_id, userid, user_pass, sex, group_id) VALUES (?, ?, MD5('tester'), 'M', 99)",
    [id, `bench${id}`]);
  const s = build.stats;
  await db.query(
    `INSERT INTO \`char\` (char_id, account_id, char_num, name, class, base_level, job_level, str, agi, vit, \`int\`, dex,
      luk, pow, sta, wis, spl, con, crt, max_hp, hp, max_sp, sp, last_map, last_x, last_y, save_map, save_x, save_y,
      shield, sex, zeny) VALUES (?, ?, 0, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 100, 100, 100, 100, ?, ?, ?, ?, ?, ?, ?,
      ?, 10000000)`,
    [id, id, name, build.job, build.baseLevel, build.jobLevel, s.str, s.agi, s.vit, s.int, s.dex,
      s.luk, s.pow, s.sta, s.wis, s.spl, s.con, s.crt, ...spot, ...spot,
      build.equipment.some((piece) => piece.slot === "EQI_HAND_L") ? 1 : 0,
      womenOnly(game, game.job(build.job).name) ? "F" : "M"]);
  // Full training (npc/custom/training.txt) reads these; without jobchange_level the server assumes job level 50.
  const trained = build.trained ? trainedClass(game, build.job) : 0;
  // A Super Novice who has never died gets 10 of every stat from job level 70, which the calculator leaves out.
  const registers = { PC_DIE_COUNTER: 1, jobchange_level: trained ? 50 : 40,
    ...trained ? { JobTrained: build.trained!, JobTrainedCls: trained } : {} };
  // The test server's script gives this reduction as an account bonus (deploy/testserver/npc/measure.txt).
  if (build.account) Object.assign(registers, { BenchReduction: build.account.reduction });
  for (const [key, value] of Object.entries(registers)) {
    await db.query("INSERT INTO char_reg_num (char_id, `key`, `index`, value) VALUES (?, ?, 0, ?)", [id, key, value]);
  }
  for (const piece of build.equipment) await addItem(db, id, piece);
  if (build.skills.MC_PUSHCART) {
    await db.query("INSERT INTO cart_inventory (char_id, nameid, amount, identify) VALUES (?, ?, ?, 1)",
      [id, STEEL, 800 + 50 * (build.skills.GN_REMODELING_CART ?? 0)]);
  }
  for (const [name, level] of Object.entries(withPrerequisites(game, build))) {
    await db.query("INSERT INTO skill (char_id, id, lv, flag) VALUES (?, ?, ?, 0)", [id, game.skill(name).id, level]);
  }
}

/** The build's skills and every skill they need first: the server drops a learned skill whose prerequisites aren't. */
function withPrerequisites(game: Game, build: Build): Record<string, number> {
  const requires = game.job(build.job).requires ?? {};
  const skills: Record<string, number> = {};
  const learn = (name: string, level: number) => {
    if ((skills[name] ?? 0) >= level) return;
    skills[name] = level;
    for (const [need, needLevel] of Object.entries(requires[name] ?? {})) learn(need, needLevel);
  };
  for (const [name, level] of Object.entries(build.skills)) learn(name, level);
  return skills;
}

async function addItem(db: Connection, charId: number, piece: Equipped): Promise<void> {
  const cards = [...(piece.cards ?? []), 0, 0, 0, 0].slice(0, 4);
  const options = [...(piece.options ?? [])];
  const optionValues = [0, 1, 2, 3, 4].flatMap((i) => [options[i]?.id ?? 0, options[i]?.value ?? 0]);
  await db.query(
    `INSERT INTO inventory (char_id, nameid, amount, equip, identify, refine, enchantgrade, card0, card1, card2, card3,
      option_id0, option_val0, option_id1, option_val1, option_id2, option_val2, option_id3, option_val3,
      option_id4, option_val4)
      VALUES (?, ?, ?, ?, 1, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
    [charId, piece.item, piece.slot === "EQI_AMMO" ? 5000 : 1, EQUIP_BITS[piece.slot], piece.refine ?? 0,
      piece.step ?? 0, ...cards, ...optionValues]);
}

/** Milliseconds from casting the skill that comes before another to when the other can be used. */
function leadWait(game: Game, build: Build, skill: string): number {
  return Math.round(castCycle(game, computeStatus(game, build), skillModel(skill), build.skills[skill]) + 200);
}

/** The buffs that take the place of another, which has to be up when they're cast. */
const AFTER: Record<string, string> = { IQ_JUDGE: "IQ_FIRST_FAITH_POWER", IQ_THIRD_EXOR_FLAME: "IQ_JUDGE" };

function buffsBefore(skill: string): ReturnType<typeof selfBuffs> {
  const before = AFTER[skill];
  return before ? [...buffsBefore(before), { skill: before, sc: "", level: 1 }] : [];
}

/** Runs one case on the test server and returns the damage each action dealt. */
async function measure(db: Connection, game: Game, id: number, bench: BenchCase): Promise<number[]> {
  await createCharacter(db, game, id, bench.build);
  const skill = bench.skill ? game.skill(bench.skill) : undefined;
  const build = caseBuild(game, bench);
  const buffs = (bench.buffed ? selfBuffs(game, build, bench.skill) : [])
    .flatMap((buff) => [...buffsBefore(buff.skill), buff]);
  if (bench.stance) buffs.unshift({ skill: bench.stance, sc: "", level: build.skills[bench.stance] });
  const used = [bench.skill, ...bench.pre ?? [], ...buffs.map((buff) => buff.skill)];
  const items = used.flatMap((name) => name === "ASC_EDP" ? [POISON_BOTTLE] : name ? game.skill(name).items ?? [] : []);
  for (const item of new Set(items)) {
    // Enough for every action, but few enough to carry (a Slug Bullet weighs 120). One of the gear a skill only needs to
    // have.
    await db.query("INSERT INTO inventory (char_id, nameid, amount, identify) VALUES (?, ?, ?, 1)",
      [id, item, game.items.has(item) ? 1 : (item === GRENADE ? 15 : item === SLUG_BULLET ? 1 : 3) * bench.actions]);
  }
  const caseId = await whileLoggedIn(`bench${id}`, 0, () => runCase(db, {
    account_id: id, char_id: id, mob_id: bench.monster, skill_id: skill?.id ?? 0,
    skill_lv: bench.level ?? monsterAttack(game, bench)?.level ?? 0,
    ground: skill?.target === "Ground" ? 1 : skill?.target === "Self" ? 2 : 0, actions: bench.actions,
    wait_ms: bench.wait, rest_ms: bench.rest ?? 0,
    spheres: build.spheres ?? 0, buffs: buffs.map((buff) => `${game.skill(buff.skill).id},${buff.level}`).join(";"),
    bonus: bench.bonus ?? "", incoming: bench.incoming ? 1 : 0, mount: bench.mount ?? "",
    pre: (bench.pre ?? []).map((name) => `${game.skill(name).id},${build.skills[name]},${leadWait(game, build, name)},${
      game.skill(name).target === "Self" ? 1 : 0}`).join(";"),
  }));
  const [results] = await db.query<RowDataPacket[]>("SELECT damage FROM bench_result WHERE case_id = ? ORDER BY n",
    [caseId]);
  return results.map((row) => Number(row.damage));
}

/** The server's permanent status for a case's character next to the calculator's, as "name server/calculated". */
async function compareStatus(db: Connection, game: Game, id: number, bench: BenchCase): Promise<string> {
  await createCharacter(db, game, id, bench.build);
  const caseId = await whileLoggedIn(`bench${id}`, 0, () => runCase(db, { account_id: id, char_id: id, mob_id: 0 }));
  const [rows] = await db.query<RowDataPacket[]>("SELECT name, value FROM bench_snapshot WHERE case_id = ?", [caseId]);
  const server = Object.fromEntries(rows.map((row) => [row.name, Number(row.value)]));
  // The snapshot is taken without buffs (getpermanentstats).
  const status = computeStatus(game, caseBuild(game, { ...bench, buffed: false }));
  const ours: Record<string, number> = {
    ...status.stats, maxhp: status.maxHp, atk: status.batk + status.weapon.atk + status.weapon.refineAtk,
    matk: Math.trunc((status.matkMin + status.matkMax) / 2), def: status.def, vitdef: status.def2, hit: status.hit,
    flee: status.flee, cri: status.cri, adelay: status.attackDelay, mdef: status.mdef, mdef2: status.mdef2,
  };
  return Object.entries(ours).map(([name, value]) =>
    `${name} ${server[name]}${server[name] === value ? "" : `/${value}`}`).join(", ");
}

async function main(names: string[]): Promise<void> {
  if (names[0] === "--status") return statusMain(names.slice(1));
  const game = Game.load();
  const all = [...CASES, ...mainSkillCases(game), ...otherSkillCases(game), ...fourthClassCases(game)];
  const cases = names.length ? all.filter((bench) => names.includes(bench.name)) : all;
  const db = await openTestDb();
  let failed = 0;
  try {
    await claimSpot(db);
    for (const [index, bench] of cases.entries()) {
      const damage = await measure(db, game, FIRST_ID + all.indexOf(bench), bench);
      const average = damage.reduce((sum, value) => sum + value, 0) / Math.max(1, damage.length);
      const want = expected(game, bench);
      const off = want ? (average - want) / want * 100 : 0;
      const pass = Math.abs(off) <= TOLERANCE;
      if (!pass) failed++;
      console.log(`${pass ? "pass" : "FAIL"} ${bench.name}: measured ${average.toFixed(1)} over ${damage.length}, ` +
        `calculated ${want.toFixed(1)} (${off >= 0 ? "+" : ""}${off.toFixed(1)}%) [${index + 1}/${cases.length}]`);
      console.log(`     ${damage.join(" ")}`);
    }
  } finally {
    await db.end();
  }
  process.exitCode = failed ? 1 : 0;
}

async function statusMain(names: string[]): Promise<void> {
  const game = Game.load();
  const db = await openTestDb();
  try {
    const seen = new Set<Build>();
    for (const bench of CASES) {
      if (seen.has(bench.build) || (names.length && !names.includes(bench.name))) continue;
      seen.add(bench.build);
      console.log(`${bench.name}: ${await compareStatus(db, game, FIRST_ID + CASES.indexOf(bench), bench)}`);
    }
  } finally {
    await db.end();
  }
}

if (import.meta.main) await main(process.argv.slice(2));
