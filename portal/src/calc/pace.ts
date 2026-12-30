// The pace simulation (PROGRESSION.md, phase 1): how long the median player takes to reach each chase item, and how
// each upgrade material's income compares with what the pace targets consume. Kill speed comes from the benchmark
// builds; drop chances, spawns, prices and refine costs come from game.json. PACE lists the assumptions it adds.

import { BANDS, type Band, bandRefine, bandStep, type Benchmark, canWear, materialBand, RARE_DELAY_MS, readJson }
  from "./benchmark.ts";
import type { Game, MonsterData } from "./game.ts";
import { relicClears, relicHours, type RelicInstance } from "../relics.ts";
import { runMinutes, type Runs } from "./runs.ts";

export const PACE = {
  /** Seconds between kills spent finding and reaching the next monster. */
  travelSeconds: 3,
  /** Seconds to find a monster on a respawn timer (a rare or a timed pack) once it has respawned. */
  rareSearchSeconds: 60,
  /** Monte Carlo trials for each drop with bad-luck protection. */
  trials: 2000,
  /** Hours in a band that the invested build stands for, in which it takes its gear to the band's refine level. */
  bandHours: 20,
  /**
   * Gear the invested build refines to the band's refine level (bandRefine): weapon, body armor, garment, shoes and
   * headgear.
   */
  refinedPieces: 5,
  /** Gear the invested build re-forges in each third-class band: the refined pieces and two accessories. */
  reforgedPieces: 7,
  /** The lowest level aimed at for which the median player uses a Warding Seal. Below it, winning a lost level back
   * costs less than a seal. */
  sealFrom: 7,
  /** The stretches past +10 that the median player takes one item through in a third-class band, and the hours each
   * should take (PROGRESSION.md, phase 3). */
  refineStretches: [{ from: 10, to: 15, hours: 10 }, { from: 15, to: 20, hours: 30 }],
  /** The Waystone tier of an Empowered Venture run, whose chase unique drops at (50 + 50 x tier) / 10000. */
  wayTier: 1,
  /** Minutes to the World Root's Other End from the last landing above it, five floors at two to three each. The server
   * logs these runs, but has none yet. */
  otherEndMinutes: 15,
};

/** The Tournament's final champions (ventures.txt 'FinalId): each run's final is one of them. */
const TOURNAMENT_FINALS = [31454, 31455, 31456, 31457, 31458, 31459, 31460, 31461];

export type Times = { median: number; p90: number };

export type ChaseTime = Times & {
  item: number;
  name: string;
  /** Skill unique, exclusive or mythic. */
  kind: string;
  /** Where it comes from, in words. */
  source: string;
  band?: string;
  job?: string;
  /** Hours to buy it with Marks, where the Cash Shop sells it, or with an instance's relics. */
  sure?: number;
};

/** One of loot.txt's settings, as a list. */
export const setting = (game: Game, name: string): number[] => {
  const value = game.data.loot.settings[name];
  return Array.isArray(value) ? value : [value];
};
const one = (game: Game, name: string): number => setting(game, name)[0];

/** A small seeded random generator, so the report gives the same numbers on every run. */
function random(seed: number): () => number {
  let state = seed >>> 0;
  return () => {
    state = (state + 0x6d2b79f5) >>> 0;
    let t = state;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Tries until the first success at chance p, sampled. */
function geometric(p: number, rand: () => number): number {
  if (p >= 1) return 1;
  return Math.max(1, Math.ceil(Math.log(1 - rand()) / Math.log(1 - p)));
}

/** The median and 90th percentile of tries until the first success at chance p, in closed form. */
export function geometricTimes(p: number, perHour: number): Times {
  if (p <= 0 || perHour <= 0) return { median: Infinity, p90: Infinity };
  const tries = (q: number) => p >= 1 ? 1 : Math.ceil(Math.log(q) / Math.log(1 - p));
  return { median: tries(0.5) / perHour, p90: tries(0.1) / perHour };
}

function percentiles(values: number[]): Times {
  const sorted = [...values].sort((a, b) => a - b);
  const at = (q: number) => sorted[Math.min(sorted.length - 1, Math.floor(q * sorted.length))];
  return { median: at(0.5), p90: at(0.9) };
}

/**
 * The median player's kills per hour in a band: for each class, the average of its fresh and invested kill times plus
 * travel, and the median of those across classes.
 */
export function killsPerHour(benchmarks: Benchmark[], band: Band): number {
  const rates: number[] = [];
  for (const invested of benchmarks.filter((b) => b.band === band.key && b.kind === "invested")) {
    const fresh = benchmarks.find((b) => b.band === band.key && b.kind === "fresh" && b.job === invested.job);
    if (!fresh) continue;
    rates.push(3600 / ((fresh.power.seconds + invested.power.seconds) / 2 + PACE.travelSeconds));
  }
  return percentiles(rates).median ?? 0;
}

/** The band whose levels hold a monster level, or the nearest one. */
export function bandForLevel(level: number): Band {
  return BANDS.find((band) => level >= band.minLevel && level <= band.maxLevel) ??
    BANDS.reduce((best, band) => Math.abs(band.minLevel - level) < Math.abs(best.minLevel - level) ? band : best);
}

/** The chase tier a unique of a minimum level belongs to (S_ChaseTier in loot.txt). */
export function chaseTier(game: Game, minLevel: number): number {
  const levels = setting(game, "ChaseTierLevel");
  let tier = 1;
  while (tier < levels.length - 1 && minLevel >= levels[tier + 1]) tier++;
  return tier;
}

/**
 * The chance out of 1 that a monster of a level drops a tier's unique, which doubles where its second wave starts and
 * triples where its third does.
 */
export function tierRoll(game: Game, tier: number, level: number): number {
  const waves = ["ChaseSecond", "ChaseThird"].map((wave) => setting(game, wave)[tier]);
  return setting(game, "ChaseChance")[tier] / 1e6 * (1 + waves.filter((from) => from && level >= from).length);
}

type Unique = { id: number; minLevel: number; tier: number };

/** The uniques the tier roll draws from: every unique but the exclusive ones, with its tier. */
function chasePool(game: Game): Unique[] {
  const exclusive = new Set(game.data.loot.exclusive);
  const ids = setting(game, "Uniques");
  const levels = setting(game, "UniqueMinLevel");
  return ids.map((id, i) => ({ id, minLevel: levels[i], tier: chaseTier(game, levels[i]) }))
    .filter((unique) => !exclusive.has(unique.id));
}

/**
 * Kills until a tier roll drops a unique, with loot.txt's bad-luck protection: the chance doubles from twice the
 * tier's expected kills, and a drop is sure at three times.
 */
function killsToTierDrop(chance: number, expected: number, rand: () => number): number {
  const first = geometric(chance, rand);
  if (first < 2 * expected) return first;
  const second = geometric(Math.min(1, 2 * chance), rand);
  return second <= expected ? 2 * expected - 1 + second : 3 * expected;
}

/**
 * The chance that a tier drop is this unique: SmartLoot percent of drops come from what the finder can wear, the rest
 * from the whole pool a monster of the level drops.
 */
function pickChance(game: Game, unique: Unique, level: number, job: string, charLevel: number): number {
  const pool = chasePool(game).filter((u) => u.tier === unique.tier && u.minLevel <= level);
  if (!pool.some((u) => u.id === unique.id)) return 0;
  const wear = pool.filter((u) => canWear(game, job, game.item(u.id), charLevel));
  const smart = one(game, "SmartLoot") / 100;
  const wearable = wear.some((u) => u.id === unique.id);
  if (!wear.length) return 1 / pool.length;
  return (wearable ? smart / wear.length : 0) + (1 - smart) / pool.length;
}

/**
 * The hours to a full shadow set (PROGRESSION.md, phase 3b). From drops: the median player's field kills in the band,
 * of which elites (elite_chance in 10000 spawns, each with its minions) roll at loot.txt's .ShadowChance for one of the
 * shadow pieces a monster of the band's level drops, until every piece of the set has dropped. Every piece fits every
 * class, so .SmartLoot doesn't change the pick. Sure: the pieces' Cash Shop price at `marks` an hour, the band's Marks
 * left for chase items once small purchases are paid (as marksIncome's chase hours count them).
 */
export function shadowSetTimes(game: Game, benchmarks: Benchmark[], band: Band, set: readonly number[], marks: number,
  seed = set[0]): { drop: Times; sure: number } {
  const { elite_chance: eliteChance, elite_minion_min: fewest, elite_minion_max: most } = game.data.battle;
  const share = eliteChance / 10000;
  const elitesPerHour = killsPerHour(benchmarks, band) * share / (1 + share * (fewest + most) / 2);
  const chance = setting(game, "ShadowChance")[0] / 1e6;
  const level = game.monster(band.reference).level ?? 1;
  const levels = setting(game, "SetItemMinLevel");
  const pool = setting(game, "SetItems")
    .filter((id, i) => levels[i] <= level && game.item(id).type?.toLowerCase() === "shadowgear");
  const sure = set.reduce((sum, id) => sum + (game.data.loot.cash[String(id)] ?? 0), 0) / marks;
  if (!chance || !elitesPerHour || set.some((id) => !pool.includes(id))) {
    return { drop: { median: Infinity, p90: Infinity }, sure };
  }
  const rand = random(seed);
  const drops: number[] = [];
  for (let trial = 0; trial < PACE.trials; trial++) {
    const missing = new Set(set);
    let elites = 0;
    while (missing.size) {
      elites++;
      if (rand() < chance) missing.delete(pool[Math.floor(rand() * pool.length)]);
    }
    drops.push(elites / elitesPerHour);
  }
  return { drop: percentiles(drops), sure };
}

/** The hours to a drop, `sure` hours of saving up at most. */
const orSure = (drop: Times, sure?: number): Times => sure === undefined ? drop
  : { median: Math.min(drop.median, sure), p90: Math.min(drop.p90, sure) };

/** The hours to one skill unique in a band from its tier's roll, and from buying it at `marks` an hour. */
export function skillUniqueTime(game: Game, unique: Unique, band: Band, job: string, kills: number, marks: number,
  seed = unique.id): { drop: Times; sure?: number } {
  const level = game.monster(band.reference).level ?? 1;
  const tierChance = tierRoll(game, unique.tier, level);
  const expected = Math.round(1e6 / setting(game, "ChaseChance")[unique.tier]);
  const rolls = level <= setting(game, "ChaseMax")[unique.tier];
  const pick = rolls ? pickChance(game, unique, level, job, band.maxLevel) : 0;
  const price = game.data.loot.cash[String(unique.id)];
  const sure = price && marks > 0 ? price / marks : undefined;
  if (!pick || !tierChance || kills <= 0) return { drop: { median: Infinity, p90: Infinity }, sure };
  const rand = random(seed);
  const drops: number[] = [];
  for (let trial = 0; trial < PACE.trials; trial++) {
    let total = 0;
    for (let found = false; !found;) {
      total += killsToTierDrop(tierChance, expected, rand);
      found = rand() < pick;
    }
    drops.push(total / kills);
  }
  return { drop: percentiles(drops), sure };
}

/** Each band's main-skill uniques, at its Marks an hour: for every class, the uniques that name its invested build's
 * main skill, from the tier roll or the monster that drops it most, whichever is faster. */
export function skillUniqueTimes(game: Game, benchmarks: Benchmark[], marks: Record<string, number>, runs: Runs,
  relics: RelicInstance[]): ChaseTime[] {
  const pool = chasePool(game);
  const skills = game.data.loot.skills;
  const out: ChaseTime[] = [];
  for (const band of BANDS) {
    const kills = killsPerHour(benchmarks, band);
    for (const invested of benchmarks.filter((b) => b.band === band.key && b.kind === "invested")) {
      const main = invested.power.skill;
      if (!main) continue;
      for (const unique of pool.filter((u) => (skills[String(u.id)] ?? []).includes(main) && u.minLevel <= band.maxLevel)) {
        const { drop: roll, sure } = skillUniqueTime(game, unique, band, invested.job, kills, marks[band.key]);
        const named = bestDropper(game, benchmarks, runs, relics, unique.id);
        const [drop, from] = named && named.times.median < roll.median ? [named.times, named.source]
          : [roll, `Tier ${unique.tier} roll`];
        out.push({ item: unique.id, name: game.item(unique.id).name, kind: "skill unique", band: band.key,
          job: invested.job, source: `${from} (drop alone: median ${hours(drop.median)}, ` +
            `90th percentile ${hours(drop.p90)})${sure === undefined ? "" : ", or the Cash Shop"}`, sure,
          ...orSure(drop, sure) });
      }
    }
  }
  return out;
}

/** The server's drop rate for a monster's equipment drops, in percent (item_rate_equip and its boss and MVP forms). */
function equipRate(game: Game, monster: MonsterData): number {
  const battle = game.data.battle;
  if (monster.mvp) return battle.item_rate_equip_mvp;
  return monster.class === "Boss" ? battle.item_rate_equip_boss : battle.item_rate_equip;
}

const OTHER_END = 31856;

/** A Venture boss's runs an hour. One that isn't listed takes as long as Ventures do. */
const runsPerHour = (game: Game, runs: Runs, mob: number) =>
  60 / runMinutes(runs, game.data.loot.runBosses[String(mob)] ?? "V");

/**
 * How often the median player can kill a monster while farming it: a share of a band's kills on its busiest map, its
 * respawns when it waits on a timer, or one kill a run for a boss that only instances and Ventures summon.
 */
export function dropperKills(game: Game, benchmarks: Benchmark[], runs: Runs, relics: RelicInstance[], mob: number):
  { perHour: number; how: string } {
  if (TOURNAMENT_FINALS.includes(mob)) {
    return { perHour: runsPerHour(game, runs, mob) / TOURNAMENT_FINALS.length,
      how: "a Tournament final, one of eight champions" };
  }
  if (mob === OTHER_END) return { perHour: 60 / PACE.otherEndMinutes, how: "once a run" };
  const spawns = game.data.spawns.filter((spawn) => spawn.mob === mob);
  const instance = relics.find((relic) => relic.boss === mob);
  if (instance) return { perHour: 60 / runMinutes(runs, instance.run), how: "once a run" };
  if (!spawns.length) return { perHour: runsPerHour(game, runs, mob), how: "once a run" };
  const monster = game.monster(mob);
  const timed = spawns.some((spawn) => spawn.delay >= RARE_DELAY_MS) || monster.class === "Boss";
  if (timed) {
    const perHour = spawns.reduce((sum, spawn) =>
      sum + spawn.count * 3600 / (Math.max(spawn.delay, RARE_DELAY_MS) / 1000 + PACE.rareSearchSeconds), 0);
    return { perHour, how: `${spawns.reduce((sum, spawn) => sum + spawn.count, 0)} on a respawn timer` };
  }
  const kills = killsPerHour(benchmarks, bandForLevel(monster.level ?? 1));
  let best = 0;
  let where = "";
  for (const spawn of spawns) {
    const total = game.data.spawns.filter((s) => s.map === spawn.map && s.delay < RARE_DELAY_MS)
      .reduce((sum, s) => sum + s.count, 0);
    const share = spawns.filter((s) => s.map === spawn.map).reduce((sum, s) => sum + s.count, 0) / Math.max(1, total);
    if (share * kills > best) {
      best = share * kills;
      where = spawn.map;
    }
  }
  return { perHour: best, how: `farming ${where}` };
}

/** The fastest of the monsters whose drop list holds a unique, and the hours it takes; undefined when there's none. */
function bestDropper(game: Game, benchmarks: Benchmark[], runs: Runs, relics: RelicInstance[], id: number) {
  return (game.data.loot.drops[String(id)] ?? []).map(({ mob, rate }) => {
    const monster = game.monster(mob);
    const chance = Math.min(1, rate * equipRate(game, monster) / 100 / 10000);
    const { perHour, how } = dropperKills(game, benchmarks, runs, relics, mob);
    return { times: geometricTimes(chance, perHour), source: `${monster.name} (L${monster.level}), ` +
      `${(chance * 100).toFixed(2)}% a kill, ${how}` };
  }).sort((a, b) => a.times.median - b.times.median)[0];
}

/** Every exclusive unique's hours from its fastest dropper, the Venture chase uniques', and the mythics'. */
export function exclusiveTimes(game: Game, benchmarks: Benchmark[], runs: Runs, relics: RelicInstance[]): ChaseTime[] {
  const out: ChaseTime[] = [];
  const chase = new Set(game.data.loot.ventureChase);
  for (const id of game.data.loot.exclusive) {
    const item = game.items.get(id);
    if (!item) continue;
    if (chase.has(id)) {
      const chance = (50 + 50 * PACE.wayTier) / 10000;
      out.push({ item: id, name: item.name, kind: "Venture chase", source: `Empowered Venture run at Waystone tier ` +
        `${PACE.wayTier}, ${(chance * 100).toFixed(1)}% a run`,
        ...geometricTimes(chance, 60 / runMinutes(runs, "V")) });
      continue;
    }
    const best = bestDropper(game, benchmarks, runs, relics, id);
    const sure = relics.flatMap((instance) => instance.rewards.filter((reward) => reward.id === id)
      .map((reward) => relicHours(instance, runs, reward.price)))[0];
    out.push({ item: id, name: item.name, kind: "exclusive",
      ...best ? { source: best.source, ...best.times, ...sure === undefined ? {} : { sure } }
        : { source: "no drop: a script or quest reward", median: Infinity, p90: Infinity } });
  }
  for (const item of game.data.items.filter((i) => i.id >= 66000 && i.id < 67000)) {
    out.push({ item: item.id, name: item.name, kind: "mythic", source: "no source yet", median: Infinity,
      p90: Infinity });
  }
  return out;
}

export type RelicTime = { item: number; name: string; instance: string; clears: number; hours: number };

/** What the median player needs for each of the relics' rewards, alone and without the boss's chest. */
export const relicTimes = (game: Game, runs: Runs, relics: RelicInstance[]): RelicTime[] =>
  relics.flatMap((instance) => [...instance.rewards, ...instance.hats].map((reward) => ({ item: reward.id,
    name: game.item(reward.id).name, instance: instance.instance, clears: relicClears(instance, reward.price),
    hours: relicHours(instance, runs, reward.price) })));

export type MaterialRow = {
  band: string;
  item: number;
  name: string;
  sources: string;
  /** Drop chance a kill, in percent, from the band's ordinary monsters. */
  dropChance: number;
  incomePerHour: number;
  needPerHour: number;
  /** Income over need; Infinity when nothing needs it. */
  ratio: number;
  /** The Refiner's price in Shard Dust, for what the Refiner sells. */
  dust?: number;
};

/** The Tempering Stones by tier (the third-class bands' stones share the last) and Warding Seals a refine takes. */
export type RefineCost = { stones: number[]; seals: number };

/**
 * What PACE.trials items cost to take from one refine level to another, each tried as F_RefineTry (refiner.txt) does:
 * a failure takes a level off unless a seal holds it (from PACE.sealFrom on), and each one in a row raises the next
 * try's chance.
 */
export function refineCosts(game: Game, from: number, to: number): RefineCost[] {
  const refiner = game.data.loot.refiner as Record<string, number> & Record<string, number[]>;
  const rand = random(from * 100 + to);
  return Array.from({ length: PACE.trials }, () => {
    const stones = Array<number>(refiner.BandTier + 1).fill(0);
    let seals = 0;
    for (let level = from, fails = 0; level < to;) {
      const next = level + 1;
      stones[refiner.StoneTier[next]] += refiner.StoneCount[next];
      if (rand() * 100 < refiner.Chance[next] + refiner.Pity * fails) {
        level = next;
        fails = 0;
        continue;
      }
      fails++;
      if (next >= PACE.sealFrom) seals++;
      else if (level > refiner.Safe) level--;
    }
    return { stones, seals };
  });
}

/** The average of refineCosts. */
export function refineNeed(game: Game, from: number, to: number): RefineCost {
  const costs = refineCosts(game, from, to);
  const mean = (of: (cost: RefineCost) => number) => costs.reduce((sum, cost) => sum + of(cost), 0) / costs.length;
  return { stones: costs[0].stones.map((_, tier) => mean((cost) => cost.stones[tier])),
    seals: mean((cost) => cost.seals) };
}

/** The band stones an hour that re-forging PACE.reforgedPieces over PACE.bandHours takes. */
const reforgeNeed = (game: Game, band: Band) =>
  PACE.reforgedPieces * (game.gearStep(bandStep(band))?.stones ?? 0) / PACE.bandHours;

/** The hours each of PACE.refineStretches takes the median player in each third-class band, on what monsters drop and
 * re-forging leaves. */
export function refineTimes(game: Game, materials: MaterialRow[]): (Times & { band: string; from: number; to: number })[] {
  const tier = game.data.loot.refiner.BandTier as number;
  return BANDS.flatMap((band) => {
    const income = (item: number) => materials.find((row) => row.band === band.key && row.item === item)?.incomePerHour;
    const dropped = income(bandStone(game, band));
    if (!dropped) return [];
    const stones = dropped - reforgeNeed(game, band);
    const seals = income(one(game, "SealItem"))!;
    return PACE.refineStretches.map(({ from, to }) => ({ band: band.key, from, to,
      ...percentiles(refineCosts(game, from, to).map((c) => Math.max(c.stones[tier] / stones, c.seals / seals))) }));
  });
}

/** The band's own Tempering Stone, or 0 in the acts. */
const bandStone = (game: Game, band: Band) => setting(game, "BandStones")[materialBand(game, band)];

/** Expected bonuses on a gear drop, from loot.txt's cumulative BonusCountOdds. */
function expectedBonuses(game: Game): number {
  const odds = setting(game, "BonusCountOdds");
  let previous = 0;
  let total = 0;
  odds.forEach((cumulative, count) => {
    total += count * (cumulative - previous) / 100;
    previous = cumulative;
  });
  return total + odds.length * (100 - previous) / 100;
}

/**
 * Each upgrade material's income in a band against what the pace targets consume: the invested build's gear to the
 * band's refine level (bandRefine) in PACE.bandHours and, in the third-class bands, its gear re-forged
 * (PACE.reforgedPieces) and one item through PACE.refineStretches at the same time. Each monster drops only the
 * Tempering Stones up to the one for its level (loot.txt's MaterialLevel). Income counts ordinary monsters only; the
 * other sources are listed, not counted.
 * Shard Dust has no need of its own: it's what spare materials turn into and what buys the ones that don't drop.
 */
export function materialRows(game: Game, benchmarks: Benchmark[]): MaterialRow[] {
  const refiner = game.data.loot.refiner;
  const stoneIds = refiner.Stones as number[];
  const dustPrice = [...refiner.DustPrice as number[], refiner.SealDust as number];
  const stretches = PACE.refineStretches.map(({ from, to, hours }) => ({ ...refineNeed(game, from, to), hours }));
  const names = game.data.loot.names;
  const rows: MaterialRow[] = [];
  for (const band of BANDS) {
    const level = game.monster(band.reference).level ?? 1;
    const kills = killsPerHour(benchmarks, band);
    const at = materialBand(game, band);
    const rate = setting(game, "MaterialRate")[at];
    const add = (item: number, base: number, percent: number, want: number, sources: string) => {
      // Out of 10000, as loot.txt rounds it.
      const chance = Math.trunc(base * percent / 100) / 10000;
      const dust = dustPrice[[...stoneIds, one(game, "SealItem")].indexOf(item)];
      rows.push({ band: band.key, item, name: names[String(item)] ?? String(item), dropChance: chance * 100,
        sources: `${sources}, the Refiner for ${dust} Shard Dust`,
        incomePerHour: chance * kills, needPerHour: want, ratio: chance * kills / want, dust });
    };
    const need = refineNeed(game, 0, bandRefine(game, band));
    const share = PACE.refinedPieces / PACE.bandHours;
    setting(game, "RefineStones").slice(0, at + 1).forEach((item, tier) =>
      add(item, setting(game, "RefineStoneChance")[tier], rate, need.stones[tier] * share, "monsters, act instance chests"));
    const own = bandStone(game, band);
    const past = (of: (cost: RefineCost) => number) => own ? Math.max(...stretches.map((s) => of(s) / s.hours)) : 0;
    if (own) {
      add(own, one(game, "BandStoneChance"), rate, past((cost) => cost.stones.at(-1)!) + reforgeNeed(game, band),
        "monsters (far more from mini-bosses and MVPs)");
    }
    add(one(game, "SealItem"), one(game, "SealChance"), setting(game, "SealRate")[at],
      need.seals * share + past((cost) => cost.seals),
      "monsters (far more from elites, mini-bosses and MVPs), act instance chests");
    const tiers = setting(game, "TierMinLevel");
    const gearTier = tiers.filter((from) => level >= from).length;
    const gearChance = one(game, "GearChance") / 10000;
    const dust = gearChance * kills * gearTier * (1 + expectedBonuses(game));
    rows.push({ band: band.key, item: 60006, name: names["60006"] ?? "Shard Dust", dropChance: 0,
      sources: "salvaging gear drops, instance and Map Star chests, Venture payouts",
      incomePerHour: dust, needPerHour: 0, ratio: Infinity });
  }
  return rows;
}

/** pace.json's materials, which paceReport.ts writes. */
let materials: MaterialRow[] | undefined;

/** Each upgrade material's supply, as paceReport.ts last wrote it. */
export const savedMaterials = (): MaterialRow[] => materials ??= readJson("./pace.json").materials as MaterialRow[];

/** Hours as the report shows them. */
export function hours(value: number): string {
  if (!Number.isFinite(value)) return "never";
  return value < 1 ? `${Math.round(value * 60)} min` : `${value < 10 ? value.toFixed(1) : Math.round(value)} h`;
}
