// The shadow sets (deploy/uniques/spec.py, PROGRESSION.md phase 3b), for the pace report and the balance gate.

import { addAffixes, affixCandidates, ASSUMPTIONS, ATTACKS, BANDS, type Benchmark, capsFor, fieldMix, type Mix,
  power } from "./benchmark.ts";
import type { Game } from "./game.ts";
import { setting } from "./pace.ts";
import type { Build, Slot } from "./status.ts";

/**
 * Each shadow set (deploy/uniques/spec.py) with the band it drops in, what it's for and the classes it's for. Damage sets
 * are measured by DPS with the class's main skill, survival sets by EHP, since the calculator has no healing. Arch
 * Bishops are support, so the magic set leaves them out.
 */
export const SHADOW_SETS = [
  { name: "Warcry Shadows", band: "tidefall", items: [62047, 62048, 62049], role: "damage",
    jobs: ["Rune_Knight", "Ranger", "Guillotine_Cross", "Sura", "Mechanic", "Shadow_Chaser", "Rebellion", "Genetic",
      "Kagerou", "Oboro", "Star_Emperor", "Super_Novice_E", "Summoner"] },
  { name: "Spellweave Shadows", band: "tidefall", items: [62050, 62051, 62052], role: "damage",
    jobs: ["Warlock", "Sorcerer", "Soul_Reaper"] },
  { name: "Bastion Shadows", band: "tidefall", items: [62053, 62054, 62055], role: "survival",
    jobs: ["Royal_Guard", "Rune_Knight", "Sura"] },
  { name: "Mending Shadows", band: "tidefall", items: [62056, 62057, 62058], role: "survival",
    jobs: ["Arch_Bishop", "Minstrel", "Wanderer"] },
] as const;

/** The shadow slots in the order of the charms' pools and items (F_AffixPool, loot.txt), by their item_db location. */
const SHADOW_SLOTS: [string, Slot][] = [["Shadow_Weapon", "EQI_SHADOW_WEAPON"], ["Shadow_Shield", "EQI_SHADOW_SHIELD"],
  ["Shadow_Armor", "EQI_SHADOW_ARMOR"], ["Shadow_Shoes", "EQI_SHADOW_SHOES"],
  ["Shadow_Right_Accessory", "EQI_SHADOW_ACC_R"], ["Shadow_Left_Accessory", "EQI_SHADOW_ACC_L"]];

/** A well-rolled charm: the band's own tier, with three bonuses in the middle of the top third of their range. */
const CHARM = { bonuses: 3, share: 5 / 6 };
/** The set's refine for the gate. */
const SET_REFINE = 10;
const MAX_REFINE = 20;

/** A build's power for the set's role, fighting with its main skill, or with plain attacks. */
const measure = (game: Game, build: Build, mix: Mix, role: string, main: string | undefined) =>
  power(game, build, mix, ASSUMPTIONS.accountLayer.invested, main ?? ATTACKS)[role === "damage" ? "dps" : "ehp"];

/** The build with a well-rolled charm in each slot, its bonuses picked one at a time for the role. */
function withCharms(game: Game, build: Build, slots: number[], tier: number, mix: Mix, role: string,
  main: string | undefined): Build {
  const objectives = Array(CHARM.bonuses).fill((b: Build) => measure(game, b, mix, role, main));
  let out = build;
  for (const index of slots) {
    const slot = SHADOW_SLOTS[index][1];
    const item = setting(game, "CharmFirst")[0] + (tier - 1) * 10 + index;
    out = { ...out, equipment: [...out.equipment, { slot, item, refine: 0, cards: [], options: [] }] };
    out = addAffixes(out, slot, affixCandidates(game, 5 + index, tier, undefined, mix, main, CHARM.share), objectives);
  }
  return out;
}

/**
 * Each shadow set's power at +10 over its charms', for each class it's for, on the band's invested benchmark; the first
 * refine at which it's no weaker than they are, or null if +20 isn't enough; and the skill a damage set was measured
 * with, or null for plain attacks and survival sets.
 */
export function shadowPowers(game: Game, benchmarks: Benchmark[]):
  { set: string; job: string; skill: string | null; ratio: number; even: number | null }[] {
  return SHADOW_SETS.flatMap(({ name, band: key, items, role, jobs }) => {
    const band = BANDS.find((b) => b.key === key)!;
    const mix = fieldMix(game, game.monster(band.reference));
    const tier = setting(game, "CharmMinLevel").filter((level) => level <= band.minLevel).length;
    const slots = items.map((item) =>
      SHADOW_SLOTS.findIndex(([location]) => game.item(item).locations?.includes(location)));
    return jobs.map((job) => {
      const bench = benchmarks.find((b) => b.band === key && b.job === job && b.kind === "invested")!;
      const main = bench.power.skill;
      const build = { ...bench.build, caps: capsFor(band.maxLevel) };
      const charms = measure(game, withCharms(game, build, slots, tier, mix, role, main), mix, role, main);
      const ratios = Array.from({ length: MAX_REFINE + 1 }, (_, refine) => measure(game, { ...build,
        equipment: [...build.equipment, ...items.map((item, i) =>
          ({ slot: SHADOW_SLOTS[slots[i]][1], item, refine, cards: [], options: [] }))] }, mix, role, main) / charms);
      const even = ratios.findIndex((ratio) => ratio >= 1);
      return { set: name, job, skill: role === "damage" && main || null, ratio: ratios[SET_REFINE],
        even: even < 0 ? null : even };
    });
  });
}
