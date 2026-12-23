// How strong each mythic is (MYTHICS.md): its skill's damage a second next to the best unique build its class can wear
// otherwise, on every third-class band's monsters. mythicReport.ts saves the result, which portal/test/calc.test.ts checks.

import { loadCrafting } from "../crafting.ts";
import {
  ASSUMPTIONS, type Band, BANDS, bandStep, bareBuild, type Benchmark, bestAddition, canWear, capsFor, fieldMix, KITS,
  type Mix, outfitFor, power, withPiece,
} from "./benchmark.ts";
import type { Game, ItemData } from "./game.ts";
import { type Build, type Equipped, refineScales } from "./status.ts";

/** Each mythic with the skill it's built around and the third class that has both in reborn form. */
export const MYTHICS = [
  { item: 66001, skill: "ASC_BREAKER", job: "Guillotine_Cross" },
  { item: 66002, skill: "MO_FINGEROFFENSIVE", job: "Sura" },
];

/**
 * The uniques whose own effect casts another skill every few uses of the comparison build's skill. Effects that need a
 * kill, such as Nightglass Talons' and Last Rite's Reaping, count on neither side.
 */
const FOLLOW_UPS: Record<number, { skill: string; every: number }> = {
  61531: { skill: "SR_SKYNETBLOW", every: 4 },  // Dragonspine Fists
};

const crafting = loadCrafting();

/** The build's damage a second with a skill, its weapon's follow-up included. */
function dpsOf(game: Game, build: Build, mix: Mix, skill: string): number {
  const using = (name: string) => power(game, build, mix, ASSUMPTIONS.accountLayer.invested, name);
  const main = using(skill);
  const follow = FOLLOW_UPS[build.equipment.find((piece) => piece.slot === "EQI_HAND_R")!.item];
  return main.dps * (1 + (follow ? using(follow.skill).damage / follow.every / main.damage : 0));
}

/**
 * A unique in a rolled piece's place: a Tier 5 one at the band's gear step or a Tier 6 one as it drops, each with the
 * piece's best affix fused in, or an Act one with its own rolls at about their median, re-forged only if the Artisan
 * takes it.
 */
function uniquePiece(band: Band, rolled: Equipped, unique: ItemData): Equipped {
  const level = unique.equipLevel ?? 0, endgame = level >= 100;
  return { ...rolled, item: unique.id, cards: (rolled.cards ?? []).slice(0, unique.slots ?? 0),
    step: (endgame && level < crafting.tierLevels[1]) || crafting.reforged.includes(unique.id) ? bandStep(band) : undefined,
    options: endgame ? (rolled.options ?? []).slice(0, 1)
      : (crafting.uniqueRolls[unique.id] ?? []).map(([id, top]) => ({ id, value: Math.trunc(top * 0.75) })) };
}

/** The build with the uniques that serve a skill best, swapping slots until no swap helps. A mythic stays. */
function withUniques(game: Game, rolled: Build, band: Band, mix: Mix, skill: string): Build {
  const job = game.job(rolled.job).name;
  const uniques = game.data.items.filter((item) => item.id >= 61000 && item.id < 62000 &&
    canWear(game, job, item, rolled.baseLevel));
  const place = (item: ItemData) => `${item.type} ${item.subType} ${item.locations}`;
  for (let build = rolled;;) {
    const before = build;
    for (const piece of rolled.equipment.filter(({ item }) => !refineScales(item))) {
      const pieces = uniques.filter((unique) => place(unique) === place(game.item(piece.item)))
        .map((unique) => uniquePiece(band, piece, unique));
      build = bestAddition(build, [piece, ...pieces], (current, next) => withPiece(current, piece.slot, () => next),
        (candidate) => dpsOf(game, candidate, mix, skill));
    }
    if (build === before) return build;
  }
}

/** Each mythic's power in each third-class band over the best unique build's, both at +10 on a reborn character. */
export function mythicPowers(game: Game, benchmarks: Benchmark[]): { item: number; band: string; ratio: number }[] {
  return BANDS.filter((band) => band.classes === "third").flatMap((band) => {
    const mix = fieldMix(game, game.monster(band.reference));
    return MYTHICS.map(({ item, skill, job }) => {
      const kit = KITS.third.find((k) => k.job === job)!;
      const reborn = game.job(game.jobIds[`${job.toUpperCase()}_T`]);
      const bare: Build = { ...bareBuild(game, kit, band.maxLevel, ASSUMPTIONS.refine, bandStep(band)), job: reborn.id,
        skills: { ...reborn.skills }, caps: capsFor(band.maxLevel) };
      const best = (build: Build, main: string) =>
        dpsOf(game, withUniques(game, outfitFor(game, build, kit, band, mix, main), band, mix, main), mix, main);
      const wielding = withPiece(bare, "EQI_HAND_R", (piece) => ({ ...piece, item, step: undefined }));
      const main = benchmarks.find((b) => b.band === band.key && b.job === job && b.kind === "invested")!.power.skill!;
      return { item, band: band.key, ratio: best(wielding, skill) / best(bare, main) };
    });
  });
}
