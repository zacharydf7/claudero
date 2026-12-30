// The build check (PROGRESSION.md, phase 1): a saved character's power and layers against its band's window, its
// class's benchmarks and the band's caps, from the same calculator the reports use.

import {
  ASSUMPTIONS, BANDS, capsFor, fieldMix, KITS, type Mix, power, readJson, spawnMaps, type Band, type Benchmark,
  type Kind, type Power,
} from "./benchmark.ts";
import { buildFromRows, type InventoryRow } from "./character.ts";
import type { Game } from "./game.ts";
import { LAYERS, type Layer, layerValues } from "./layers.ts";
import { withSelfBuffs } from "./buffs.ts";
import { type AccountLayer, type Build, computeStatus, hasTraits } from "./status.ts";

/** A character as the portal's store reads it: the char row's numbers, its bag and its learned skills. */
export type SavedCharacter = {
  classId: number;
  baseLevel: number;
  jobLevel: number;
  /** STR, AGI, VIT, INT, DEX and LUK, without gear. */
  stats: number[];
  /** POW, STA, WIS, SPL, CON and CRT, without gear. */
  traits: number[];
  /** Its inventory, with what it wears marked by `equip`. */
  items: Array<{ itemId: number; equip: number; refine: number; step: number; broken: boolean;
    cards: number[]; options: [number, number][]; ancient?: [number, number] }>;
  skills: Map<number, number>;
  /** training.txt's JobTrained bits: 1 for the first class left at job 50, 2 for the transcendent one. */
  jobTrained: number;
  /** The account's class mastery ranks (#Mastery). */
  mastery: number[];
  /** The account's rank for each unique (#UniqueRank). */
  uniqueRanks: number[];
  /** What the account layer adds, as the game last saved it (AccountLayer), or nothing before its next login. */
  account?: AccountLayer;
};

/** One build against a map's monsters. */
export type CheckRow = { label: string; power: Power };

export type BuildCheck = {
  band: Band;
  /** The benchmark class it's compared with: its own, or the one it came from. */
  benchmarkJob?: string;
  /** Against the monsters of the band's first maps: the character, then the fresh benchmark. */
  entry: CheckRow[];
  entryMaps: string[];
  /** Against the monsters of the band's last maps: the character, then the invested and capped benchmarks. */
  reference: CheckRow[];
  referenceMaps: string[];
  /**
   * Each layer any of the builds has, with the character's value before the cap, the invested benchmark's and the most
   * that counts at the character's level.
   */
  layers: Array<{ layer: Layer; you: number; invested?: number; cap?: number }>;
  /** The character's account layer, when the game has saved it. */
  account?: AccountLayer;
};

/** benchmarks.json, which report.ts writes. */
let benchmarks: Benchmark[] | undefined;

/** The saved character as a calculator build. Broken gear gives nothing, so it's left out. */
export function characterBuild(game: Game, character: SavedCharacter): Build {
  const [str, agi, vit, int, dex, luk] = character.stats;
  const [pow, sta, wis, spl, con, crt] = character.traits;
  const row = { class: character.classId, base_level: character.baseLevel, job_level: character.jobLevel, str, agi,
    vit, int, dex, luk, pow, sta, wis, spl, con, crt };
  const inventory: InventoryRow[] = character.items.filter((item) => item.equip && !item.broken).map((item) => {
    const row: InventoryRow = { nameid: item.itemId, equip: item.equip, refine: item.refine,
      enchantgrade: item.step, card0: item.cards[0] ?? 0, card1: item.cards[1] ?? 0, card2: item.cards[2] ?? 0,
      card3: item.cards[3] ?? 0 };
    // An Ancient's extra bonus is its sixth.
    [...item.options, ...item.ancient ? [item.ancient] : []].forEach(([id, value], i) => {
      row[`option_id${i}`] = id;
      row[`option_val${i}`] = value;
    });
    return row;
  });
  const build = buildFromRows(game, row, inventory, [...character.skills].map(([id, lv]) => ({ id, lv })));
  return { ...build, trained: (character.jobTrained & 1) + (character.jobTrained & 2) / 2, mastery: character.mastery,
    uniqueRanks: character.uniqueRanks, account: character.account, caps: capsFor(character.baseLevel) };
}

/**
 * The class a job is benchmarked as and the bands that benchmark it: the job itself, else the most advanced class it
 * inherits from (a Lord Knight is measured as a Knight). A class no band benchmarks, like a Novice, has every band.
 */
function benchmarkFor(game: Game, job: number): { job?: string; bands: Band[] } {
  const data = game.job(job);
  const own = BANDS.filter((band) => KITS[band.classes].some((kit) => kit.job === data.name));
  if (own.length) return { job: data.name, bands: own };
  for (const tier of ["third", "second", "first"] as const) {
    const name = data.inherits?.find((inherited) => KITS[tier].some((kit) => kit.job === inherited));
    if (name) return { job: name, bands: BANDS.filter((band) => band.classes === tier) };
  }
  return { bands: BANDS };
}

/** The band a character belongs to: of the bands that benchmark its class, the one its level is in, else the nearest. */
export function characterBand(game: Game, job: number, level: number): Band {
  const distance = (band: Band) => level < band.minLevel ? band.minLevel - level : Math.max(0, level - band.maxLevel);
  return benchmarkFor(game, job).bands.reduce((best, band) => distance(band) < distance(best) ? band : best);
}

/** The build check for a saved character. */
export function buildCheck(game: Game, character: SavedCharacter): BuildCheck {
  const build = characterBuild(game, character);
  const band = characterBand(game, character.classId, character.baseLevel);
  const job = benchmarkFor(game, character.classId).job;
  const all = benchmarks ??= readJson("./benchmarks.json") as Benchmark[];
  const [entry, reference] = [game.monster(band.entry), game.monster(band.reference)];
  const [entryMix, referenceMix] = [fieldMix(game, entry), fieldMix(game, reference)];
  const benchmark = (kind: Kind) => all.find((b) => b.band === band.key && b.job === job && b.kind === kind);
  const you = (mix: Mix): CheckRow => ({ label: "You", power: power(game, build, mix) });
  const row = (kind: Kind, label: string, mix: Mix): CheckRow[] => {
    const of = benchmark(kind)?.build;
    return of ? [{ label, power: power(game, of, mix, ASSUMPTIONS.accountLayer[kind]) }] : [];
  };
  const fresh = [you(entryMix), ...row("fresh", "Fresh benchmark", entryMix)];
  const ending = [you(referenceMix), ...row("invested", "Invested benchmark", referenceMix),
    ...row("capped", "Capped benchmark", referenceMix)];
  const uncapped = layerValues(computeStatus(game, withSelfBuffs(game, { ...build, caps: undefined })));
  return {
    band, benchmarkJob: job, entry: fresh, entryMaps: spawnMaps(game, entry), reference: ending,
    referenceMaps: spawnMaps(game, reference),
    layers: LAYERS.map((layer) => ({ layer, you: uncapped[layer.key] ?? 0,
      invested: ending[1]?.power.layers[layer.key], cap: build.caps?.[layer.key] }))
      // A class without traits hardly gets P.ATK or S.MATK, so their caps are left out until its gear has some.
      .filter((l) => l.you || l.invested
        || (l.cap && (hasTraits(game, game.job(character.classId).eaclass) || !["patk", "smatk"].includes(l.layer.key)))),
    account: character.account,
  };
}
