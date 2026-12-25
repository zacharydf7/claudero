// Damage skills for the calculator, translated from the server's renewal C++: each skill's calculateSkillRatio in
// src/map/skills, the hit counts its code sets instead of skill_db's HitCount, and the flat damage battle.cpp adds
// outside the ratio.

import type { SkillContext, SkillModel } from "./battle.ts";
import { souls } from "./status.ts";

type C = SkillContext;
type Entry = Omit<SkillModel, "name">;

/** RE_LVL_DMOD: past base level 99 the ratio scales by base level / val. */
export function reLevel(ratio: number, c: C, val: number): number {
  const level = c.status.build.baseLevel;
  return level > 99 && val > 0 ? Math.trunc(ratio * level / val) : ratio;
}

const skill = (c: C, name: string): number => c.status.build.skills[name] ?? 0;
const on = (c: C, sc: string): boolean => c.sc[sc] !== undefined;
const val = (c: C, sc: string): number => c.sc[sc] ?? 0;
const st = (c: C) => c.status.stats;
const job = (c: C): number => c.status.build.jobLevel;
const base = (c: C): number => c.status.build.baseLevel;
/** skillratio += skillratio * rate / 100 */
const pct = (ratio: number, rate: number): number => ratio + Math.trunc(ratio * rate / 100);
const race = (c: C, ...races: string[]): boolean => races.includes(c.target.race.toLowerCase());
const weapon = (c: C, ...types: string[]): boolean => types.includes(c.status.weapon.type);
const size = (c: C): number => ["Small", "Medium", "Large"].indexOf(c.target.size);
/** The left-hand piece: a shield for every class that has these skills. */
const shield = (c: C) => c.status.build.equipment.find((piece) => piece.slot === "EQI_HAND_L");
const shieldRefine = (c: C): number => shield(c)?.refine ?? 0;
const shieldAtk = (c: C): number => Math.trunc(c.status.shieldWeight / 10) + 4 * shieldRefine(c);
/** Assumes a full cart: max_cart_weight (8000, kept in tenths) plus 500 per Cart Remodeling level. */
const cart = (c: C): number => 80000 + 5000 * skill(c, "GN_REMODELING_CART");
/** pc_checkskill_imperial_guard(sd, 3) */
const imperial = (c: C): number => (shield(c) ? skill(c, "IG_SHIELD_MASTERY") : 0) +
  (weapon(c, "1hSword", "1hSpear", "2hSpear") ? skill(c, "IG_SPEAR_SWORD_M") : 0);
const charging = (c: C): boolean => val(c, "SC_CHARGINGPIERCE_COUNT") >= 10;
const kagemusya = (c: C, ratio: number): number => on(c, "SC_KAGEMUSYA") ? pct(ratio, 20) : ratio;
const chulho = (c: C): boolean => skill(c, "SH_COMMUNE_WITH_CHUL_HO") > 0 || on(c, "SC_TEMPORARY_COMMUNION");
const hyunrok = (c: C): boolean => skill(c, "SH_COMMUNE_WITH_HYUN_ROK") > 0 || on(c, "SC_TEMPORARY_COMMUNION");
/** Hyper Novice self-study: amplify by the given percent per Self Study level, then Rule Break. */
const selfStudy = (c: C, ratio: number, perLevel: number, ruleBreak: number): number => {
  const amplified = ratio + Math.trunc(ratio * perLevel * skill(c, "HN_SELFSTUDY_SOCERY") / 100);
  return on(c, "SC_RULEBREAK") ? pct(amplified, ruleBreak) : amplified;
};
const randomMeteors = (c: C): number => [2, 2, 3, 3, 4, 4, 4, 5, 5, 5][c.level - 1];
const symphony = (c: C, ratio: number): number => {
  if (!on(c, "SC_MYSTIC_SYMPHONY")) return ratio;
  return race(c, "fish", "demihuman") ? pct(ratio * 2, 50) : ratio * 2;
};
const roseBloom: Entry = { ratio: (r, c) => symphony(c, reLevel(r - 100 + 250 + 2800 * c.level +
  (skill(c, "TR_STAGE_MANNER") > 0 ? 3 * st(c).con : 0), c, 100)), area: true };
/** Violent Quake's and All Bloom's hits: 4 a level, each on a random cell within 3 of the target, or 4 from level 3,
 * and hurting what stands within 3 of it. On the test server Violent Quake did 7% less over 120 casts and Meteor
 * Storm Buster 5% less over 60, for no reason found yet. */
const eruption: Entry = { ratio: (r, c) => reLevel(r - 100 + 200 + 1200 * c.level + 5 * st(c).spl, c, 100),
  hits: (c) => 4 * c.level * (c.level < 3 ? 1 : 49 / 81), area: true };
const abyssFlame: Entry = { ratio: (r, c) => reLevel(r - 100 + 500 * c.level + 10 * st(c).spl +
  15 * c.level * skill(c, "ABC_MAGIC_SWORD_M"), c, 100), area: true };
const chainReaction: Entry = { ratio: (r, c) => reLevel(r - 100 + 800 + 2550 * c.level + 15 * st(c).con +
  (on(c, "SC_CHASING") ? 700 * c.level : 0), c, 100), area: true };
const acidifiedZone = (r: number, c: C): number => {
  let ratio = r - 100 + 400 * c.level + 5 * st(c).pow;
  if (on(c, "SC_RESEARCHREPORT")) {
    ratio = pct(ratio, 50);
    if (race(c, "formless", "plant")) ratio = pct(ratio, 50);
  }
  return reLevel(ratio, c, 100);
};
/** A Windhawk's trap, which each level of Advanced Trap keeps in place 3 seconds longer (skill_unitsetting). */
const trap: Entry = { ratio: (r, c) =>
  pct(reLevel(r - 100 + 850 * c.level + 5 * st(c).con, c, 100), 20 * skill(c, "WH_ADVANCED_TRAP")),
lasting: true, longer: (skills) => 3000 * (skills.WH_ADVANCED_TRAP ?? 0), area: true };
const lightOf = (c: C, sc: string, ratio: number): number => on(c, sc) ? pct(ratio, 5 * val(c, sc)) : ratio;
/** Summoner skills with Spirit of Life add the ratio times HP / Max HP: assumes full HP. */
const spiritOfLife = (c: C, ratio: number): number => skill(c, "SU_SPIRITOFLIFE") ? ratio * 2 : ratio;
const tkRun = (c: C): number => weapon(c, "Fist") ? 10 * skill(c, "TK_RUN") : 0;
const wugTooth = (c: C): number => 30 * skill(c, "RA_TOOTHOFWUG");
const tetraVortex: Entry = { ratio: (r, c) => r - 100 + 800 + 400 * c.level };
const summonBall: Entry = { ratio: (r, c) => reLevel(r + 200, c, 100) };
const elementalBuster: Entry = { ratio: (r, c) => reLevel(r - 100 + 550 + 2650 * c.level + 10 * st(c).spl +
  (race(c, "formless", "dragon") ? 150 * c.level : 0), c, 100), area: true };
const crazyWeed = (r: number, c: C): number => reLevel(r - 100 + 700 + 100 * c.level, c, 100);
const carrotBeat = (r: number, c: C): number =>
  reLevel(spiritOfLife(c, r + 100 + 100 * c.level) + (base(c) > 99 ? st(c).str : 0), c, 100);
const catnipMeteor = (r: number, c: C): number =>
  reLevel(r - 100 + 200 + 100 * c.level + (base(c) > 99 ? 5 * st(c).int : 0), c, 100);
// Assumes the target is above half HP.
const pickyPeck = (r: number, c: C): number => spiritOfLife(c, r + 100 + 100 * c.level);

const MODELS: Record<string, Entry> = {
  ABC_ABYSS_DAGGER: { ratio: (r, c) => reLevel(r - 100 + 350 + 1400 * c.level + 5 * st(c).pow, c, 100), area: true },
  ABC_ABYSS_FLAME: { ratio: (r, c) => reLevel(r - 100 + 820 * c.level + 10 * st(c).spl +
    30 * c.level * skill(c, "ABC_MAGIC_SWORD_M"), c, 100), area: true, second: { ...abyssFlame, hits: () => 5 } },
  ABC_ABYSS_FLAME_ATK: abyssFlame,
  // Assumes the caster stands inside the square, which makes it hit twice.
  ABC_ABYSS_SQUARE: { ratio: (r, c) => reLevel(r - 100 + 750 * c.level + 40 * skill(c, "ABC_MAGIC_SWORD_M") * c.level +
    5 * st(c).spl, c, 100), hits: () => 2, area: true, lasting: true },
  ABC_ABYSS_STRIKE: { ratio: (r, c) =>
    reLevel(r - 100 + 2650 * c.level + 10 * st(c).spl + (race(c, "demon", "angel") ? 200 * c.level : 0), c, 100),
  area: true },
  ABC_CHAIN_REACTION_SHOT: { ratio: (r, c) => reLevel(r - 100 + 850 * c.level + 15 * st(c).con, c, 100), area: true,
    second: chainReaction },
  ABC_CHAIN_REACTION_SHOT_ATK: chainReaction,
  ABC_CHASING_BREAK: { ratio: (r, c) =>
    reLevel(r - 100 + 1550 + 450 * c.level + 5 * st(c).pow + (on(c, "SC_CHASING") ? 200 + 50 * c.level : 0), c, 100),
  hits: (c) => on(c, "SC_CHASING") ? 7 : 5, area: true },
  ABC_CHASING_SHOT: { ratio: (r, c) =>
    reLevel(r - 100 + 1500 + 700 * c.level + 5 * st(c).con + (on(c, "SC_CHASING") ? 250 * c.level : 0), c, 100),
  hits: (c) => on(c, "SC_CHASING") ? 3 : 2, area: true },
  ABC_DEFT_STAB: { ratio: (r, c) => reLevel(r - 100 + 700 + 550 * c.level + 7 * st(c).pow, c, 100), area: true },
  // Expected hits: 3 instead of 2 on a 5% per level chance.
  ABC_FRENZY_SHOT: { ratio: (r, c) => reLevel(r - 100 + 250 + 800 * c.level + 15 * st(c).con, c, 100),
    hits: (c) => 2 + 5 * c.level / 100 },
  ABC_FROM_THE_ABYSS_ATK: { ratio: (r, c) => reLevel(r - 100 + 150 + 650 * c.level + 5 * st(c).spl, c, 100),
    area: true },
  ABC_HIT_AND_SLIDING: { ratio: (r, c) => reLevel(r - 100 + 3500 * c.level + 5 * st(c).pow, c, 100) },
  ABC_UNLUCKY_RUSH: { ratio: (r, c) =>
    reLevel(r - 100 + 100 + 300 * c.level + 5 * st(c).pow + (on(c, "SC_CHASING") ? 2500 * c.level : 0), c, 100) },
  AB_ADORAMUS: { ratio: (r, c) => reLevel(r - 100 + 300 + 250 * c.level, c, 100), area: true },
  AB_DUPLELIGHT_MAGIC: { ratio: (r, c) => r + 300 + 40 * c.level },
  AB_DUPLELIGHT_MELEE: { ratio: (r, c) => r + 50 + 15 * c.level },
  AB_JUDEX: { ratio: (r, c) => reLevel(r - 100 + 300 + 70 * c.level, c, 100), area: true },
  AC_CHARGEARROW: { ratio: (r) => r + 50, area: true },
  AC_DOUBLE: { ratio: (r, c) => r + 10 * (c.level - 1) },
  AC_SHOWER: { ratio: (r, c) => r + 50 + 10 * c.level, area: true },
  AG_ALL_BLOOM: eruption,
  AG_ALL_BLOOM_ATK2: { ratio: (r) => r - 100 + 85000, area: true },
  AG_ASTRAL_STRIKE: { ratio: (r, c) => reLevel(r - 100 + 300 + 1800 * c.level + 10 * st(c).spl +
    (race(c, "undead", "dragon") ? 100 + 300 * c.level : 0), c, 100), area: true, lasting: "second",
    second: { ratio: (r, c) => reLevel(r - 100 + 650 * c.level + 10 * st(c).spl, c, 100) } },
  AG_CRIMSON_ARROW: { ratio: (r, c) => reLevel(r - 100 + 400 * c.level + 3 * st(c).spl, c, 100),
    second: { ratio: (r, c) => reLevel(r - 100 + 750 * c.level + 5 * st(c).spl, c, 100),
      hits: (c) => on(c, "SC_CLIMAX") ? 2 : -2 } },
  AG_CRYSTAL_IMPACT: { ratio: (r, c) => reLevel(r - 100 + 250 + 1300 * c.level + 5 * st(c).spl, c, 100),
    hits: (c) => val(c, "SC_CLIMAX") === 2 ? 2 : 1, area: true,
    second: { ratio: (r, c) => reLevel(r - 100 + 250 + 1300 * c.level + 5 * st(c).spl, c, 100) } },
  AG_DEADLY_PROJECTION: { ratio: (r, c) => reLevel(r - 100 + 2800 * c.level + 5 * st(c).spl, c, 100) },
  AG_DESTRUCTIVE_HURRICANE: { ratio: (r, c) => reLevel(r - 100 + 600 + 2850 * c.level + 5 * st(c).spl, c, 100),
    area: true },
  AG_DESTRUCTIVE_HURRICANE_CLIMAX: { ratio: (r) => r - 100 + 12500 },
  AG_FLORAL_FLARE_ROAD: { ratio: (r, c) => reLevel(r - 100 + 50 + 740 * c.level + 5 * st(c).spl, c, 100),
    area: true, lasting: true },
  AG_FROZEN_SLASH: { ratio: (r, c) => reLevel(r - 100 + 450 + 950 * c.level + 5 * st(c).spl +
    (on(c, "SC_CLIMAX") ? 150 + 350 * c.level : 0), c, 100), area: true },
  AG_MYSTERY_ILLUSION: { ratio: (r, c) => reLevel(r - 100 + 950 * c.level + 5 * st(c).spl, c, 100),
    area: true, lasting: true },
  AG_RAIN_OF_CRYSTAL: { ratio: (r, c) => reLevel(r - 100 + 180 + 760 * c.level + 5 * st(c).spl, c, 100),
    area: true, lasting: true },
  AG_ROCK_DOWN: { ratio: (r, c) =>
    reLevel(r - 100 + 1550 * c.level + 5 * st(c).spl + (on(c, "SC_CLIMAX") ? 300 * c.level : 0), c, 100), area: true },
  AG_SOUL_VC_STRIKE: { ratio: (r, c) => reLevel(r - 100 + 300 * c.level + 3 * st(c).spl, c, 100), area: true },
  AG_STORM_CANNON: { ratio: (r, c) =>
    reLevel(r - 100 + 1550 * c.level + 5 * st(c).spl + (on(c, "SC_CLIMAX") ? 300 * c.level : 0), c, 100) },
  AG_STRANTUM_TREMOR: { ratio: (r, c) => reLevel(r - 100 + 100 + 730 * c.level + 5 * st(c).spl, c, 100),
    area: true, lasting: true },
  AG_TORNADO_STORM: { ratio: (r, c) => reLevel(r - 100 + 100 + 760 * c.level + 5 * st(c).spl, c, 100),
    area: true, lasting: true },
  AG_VIOLENT_QUAKE: eruption,
  // Assumes no Priest soul link, which would make it 5 times as strong.
  AL_HOLYLIGHT: { ratio: (r) => r + 25 },
  AM_ACIDTERROR: { ratio: (r, c) => r - 100 + 200 * c.level + (skill(c, "AM_LEARNINGPOTION") ? 100 : 0) },
  AM_DEMONSTRATION: { ratio: (r, c) => r + 20 * c.level, area: true },
  // Last Rite's Unbroken Will (bBreakerWill) counts STR and INT five times.
  ASC_BREAKER: { ratio: (r, c) => reLevel(r - 100 + 150 * c.level +
    (st(c).str + st(c).int) * (c.status.bonuses.get("bBreakerWill") ? 5 : 1), c, 100) },
  ASC_METEORASSAULT: { ratio: (r, c) => reLevel(r + 100 + 120 * c.level, c, 100), area: true },
  AS_GRIMTOOTH: { ratio: (r, c) => r + 20 * c.level, area: true },
  // Assumes the target is above half HP (below, the ratio is 1.5 times as high).
  AS_SONICBLOW: { ratio: (r, c) => r + 100 + 100 * c.level },
  AS_SPLASHER: { ratio: (r, c) => r - 100 + 400 + 100 * c.level + 20 * skill(c, "AS_POISONREACT"), area: true },
  AS_VENOMKNIFE: { ratio: (r) => r + 400 },
  BA_DISSONANCE: { ratio: (r, c) => Math.trunc((r + 10 + 50 * c.level) * job(c) / 10), area: true },
  BA_MUSICALSTRIKE: { ratio: (r, c) => r + 10 + 40 * c.level },
  // Their zones only form under players.
  BO_ACIDIFIED_ZONE_FIRE: { ratio: acidifiedZone, area: true },
  BO_ACIDIFIED_ZONE_FIRE_ATK: { ratio: acidifiedZone },
  BO_ACIDIFIED_ZONE_GROUND: { ratio: acidifiedZone, area: true },
  BO_ACIDIFIED_ZONE_GROUND_ATK: { ratio: acidifiedZone },
  BO_ACIDIFIED_ZONE_WATER: { ratio: acidifiedZone, area: true },
  BO_ACIDIFIED_ZONE_WATER_ATK: { ratio: acidifiedZone },
  BO_ACIDIFIED_ZONE_WIND: { ratio: acidifiedZone, area: true },
  BO_ACIDIFIED_ZONE_WIND_ATK: { ratio: acidifiedZone },
  BO_DUST_EXPLOSION: { ratio: (r, c) => reLevel(r - 100 + 500 + 620 * c.level + 5 * st(c).pow +
    (on(c, "SC_RESEARCHREPORT") ? 50 + 210 * c.level : 0), c, 100), area: true },
  BO_EXPLOSIVE_POWDER: { ratio: (r, c) => reLevel(r - 100 + 500 + 650 * c.level + 5 * st(c).pow +
    (on(c, "SC_RESEARCHREPORT") ? 100 * c.level : 0), c, 100), hits: (c) => on(c, "SC_RESEARCHREPORT") ? 5 : 3,
  area: true },
  BO_MAYHEMIC_THORNS: { ratio: (r, c) => reLevel(r - 100 + 200 + 340 * c.level + 5 * st(c).pow +
    (on(c, "SC_RESEARCHREPORT") ? 200 : 0), c, 100), hits: (c) => on(c, "SC_RESEARCHREPORT") ? 4 : 3, area: true },
  BO_MYSTERY_POWDER: { ratio: (r, c) => reLevel(r - 100 + 1500 + 4000 * c.level + 5 * st(c).pow, c, 100), area: true },
  CD_ARBITRIUM: { ratio: (r, c) => reLevel(r - 100 + 950 * c.level + 10 * st(c).spl +
    35 * skill(c, "CD_FIDUS_ANIMUS") * c.level, c, 100), area: true },
  CD_ARBITRIUM_ATK: { ratio: (r, c) =>
    reLevel(r - 100 + 1750 * c.level + 10 * st(c).spl + 50 * skill(c, "CD_FIDUS_ANIMUS") * c.level, c, 100),
  area: true },
  CD_DIVINUS_FLOS: { ratio: (r, c) =>
    reLevel(r - 100 + 4000 * c.level + 70 * skill(c, "CD_FIDUS_ANIMUS") + 10 * st(c).spl, c, 100), area: true },
  CD_EFFLIGO: { ratio: (r, c) => reLevel(r - 100 + 1800 * c.level + 7 * st(c).pow + 8 * skill(c, "CD_MACE_BOOK_M") +
    (race(c, "undead", "demon") ? 200 * c.level + 7 * skill(c, "CD_MACE_BOOK_M") : 0), c, 100) },
  CD_FRAMEN: { ratio: (r, c) => reLevel(r - 100 + 1300 * c.level + 5 * skill(c, "CD_FIDUS_ANIMUS") * c.level +
    5 * st(c).spl + (race(c, "undead", "demon") ? 50 * c.level : 0), c, 100), area: true },
  CD_PETITIO: { ratio: (r, c) =>
    reLevel(r - 100 + 1200 * c.level + skill(c, "CD_MACE_BOOK_M") * 50 * c.level + 5 * st(c).pow, c, 100), area: true },
  CD_PNEUMATICUS_PROCELLA: { ratio: (r, c) => reLevel(r - 100 + 150 + 2100 * c.level + 10 * st(c).spl +
    3 * skill(c, "CD_FIDUS_ANIMUS") + (race(c, "undead", "demon") ? 50 + 150 * c.level + 2 * skill(c, "CD_FIDUS_ANIMUS")
    : 0), c, 100), area: true, lasting: true },
  CG_ARROWVULCAN: { ratio: (r, c) => reLevel(r + 400 + 100 * c.level, c, 100) },
  CH_CHAINCRUSH: { ratio: (r, c) => {
    const ratio = reLevel(r - 100 + 200 * c.level, c, 100);
    return on(c, "SC_GT_ENERGYGAIN") ? pct(ratio, 50) : ratio;
  } },
  CH_PALMSTRIKE: { ratio: (r, c) => reLevel(r + 100 + 100 * c.level + st(c).str, c, 100) },
  CH_TIGERFIST: { ratio: (r, c) => {
    const ratio = reLevel(r + 400 + 150 * c.level, c, 100);
    return on(c, "SC_GT_ENERGYGAIN") ? pct(ratio, 50) : ratio;
  } },
  CR_ACIDDEMONSTRATION: { ratio: (r, c) => r - 100 + 200 * c.level + st(c).int + (c.target.monster.vit ?? 0) },
  CR_HOLYCROSS: { ratio: (r, c) => r + (weapon(c, "2hSpear") ? 70 : 35) * c.level },
  CR_SHIELDBOOMERANG: { ratio: (r, c) => r - 100 + 80 * c.level, base: shieldAtk },
  CR_SHIELDCHARGE: { ratio: (r, c) => r + 20 * c.level },
  DC_THROWARROW: { ratio: (r, c) => r + 10 + 40 * c.level },
  DK_DRAGONIC_AURA: { ratio: (r, c) =>
    reLevel(r + 3650 * c.level + 10 * st(c).pow + (race(c, "demihuman", "angel") ? 150 * c.level : 0), c, 100) },
  DK_DRAGONIC_BREATH: { ratio: (r, c) => {
    const aura = on(c, "SC_DRAGONIC_AURA");
    const per = aura ? 7 : 5;
    const ratio = r - 100 + 250 + 400 * c.level + 7 * st(c).pow + (aura ? 3 * st(c).pow : 0) +
      Math.trunc(c.level * Math.trunc(c.status.maxHp * 25 / 100) * per / 100) +
      Math.trunc(c.level * c.status.maxSp * per / 100);
    return reLevel(ratio, c, 100);
  }, area: true },
  DK_DRAGONIC_PIERCE: { ratio: (r, c) => reLevel(r - 100 + 900 + 730 * c.level + 7 * st(c).pow +
    (on(c, "SC_DRAGONIC_AURA") ? 200 + 50 * c.level : 0), c, 100) },
  DK_HACKANDSLASHER: { ratio: (r, c) => reLevel(r - 100 + 500 + 1000 * c.level + 7 * st(c).pow, c, 100), area: true },
  DK_HACKANDSLASHER_ATK: { ratio: (r, c) => reLevel(r - 100 + 500 + 1000 * c.level + 7 * st(c).pow, c, 100),
    area: true },
  DK_MADNESS_CRUSHER: { ratio: (r, c) => {
    const ratio = reLevel(r - 100 + 1750 + 4350 * c.level + 10 * st(c).pow +
      Math.trunc(c.status.weapon.weight / 10) * c.status.weapon.level, c, 100);
    return charging(c) ? ratio * 2 : ratio;
  }, area: true },
  DK_SERVANTWEAPON_ATK: { ratio: (r, c) => reLevel(r - 100 + 600 + 850 * c.level + 5 * st(c).pow, c, 100), area: true },
  DK_SERVANT_W_DEMOL: { ratio: (r, c) => reLevel(r - 100 + 500 * c.level + 5 * st(c).pow, c, 100), area: true },
  DK_SERVANT_W_PHANTOM: { ratio: (r, c) => reLevel(r - 100 + 200 + 300 * c.level + 5 * st(c).pow, c, 100), area: true },
  // With Giant Growth, the expected value of its 60% chance to double.
  DK_STORMSLASH: { ratio: (r, c) => {
    const ratio = reLevel(r - 100 + 300 + 750 * c.level + 5 * st(c).pow, c, 100);
    return on(c, "SC_GIANTGROWTH") ? Math.trunc(ratio * 8 / 5) : ratio;
  } },
  EM_CONFLAGRATION: { ratio: (r, c) => reLevel(r - 100 + 700 + 1100 * c.level + 5 * st(c).spl +
    (on(c, "SC_SUMMON_ELEMENTAL_ARDOR") ? 200 * c.level + 2 * st(c).spl : 0), c, 100), area: true, lasting: true },
  EM_DIAMOND_STORM: { ratio: (r, c) => reLevel(r - 100 + 500 + 2400 * c.level + 5 * st(c).spl +
    (on(c, "SC_SUMMON_ELEMENTAL_DILUVIO") ? 7300 + 200 * c.level + 5 * st(c).spl : 0), c, 100), area: true },
  EM_ELEMENTAL_BUSTER_FIRE: elementalBuster,
  EM_ELEMENTAL_BUSTER_GROUND: elementalBuster,
  EM_ELEMENTAL_BUSTER_POISON: elementalBuster,
  EM_ELEMENTAL_BUSTER_WATER: elementalBuster,
  EM_ELEMENTAL_BUSTER_WIND: elementalBuster,
  EM_LIGHTNING_LAND: { ratio: (r, c) => reLevel(r - 100 + 700 + 1100 * c.level + 5 * st(c).spl +
    (on(c, "SC_SUMMON_ELEMENTAL_PROCELLA") ? 200 * c.level + 2 * st(c).spl : 0), c, 100), area: true, lasting: true },
  EM_PSYCHIC_STREAM: { ratio: (r, c) => reLevel(r - 100 + 1000 + 3500 * c.level + 5 * st(c).spl, c, 100), area: true },
  EM_TERRA_DRIVE: { ratio: (r, c) => reLevel(r - 100 + 500 + 2400 * c.level + 5 * st(c).spl +
    (on(c, "SC_SUMMON_ELEMENTAL_TERREMOTUS") ? 7300 + 200 * c.level + 5 * st(c).spl : 0), c, 100), area: true },
  EM_VENOM_SWAMP: { ratio: (r, c) => reLevel(r - 100 + 700 + 1100 * c.level + 5 * st(c).spl +
    (on(c, "SC_SUMMON_ELEMENTAL_SERPENS") ? 200 * c.level + 2 * st(c).spl : 0), c, 100), area: true, lasting: true },
  // A fourth class counts its third-class job level; this uses the current job level.
  GC_COUNTERSLASH: { ratio: (r, c) => reLevel(r - 100 + 300 + 150 * c.level, c, 120) + 2 * st(c).agi + 4 * job(c),
    area: true },
  GC_CROSSIMPACT: { ratio: (r, c) => reLevel(r - 100 + 1400 + 150 * c.level, c, 100) },
  GC_CROSSRIPPERSLASHER: { ratio: (r, c) =>
    reLevel(r - 100 + 80 * c.level + 3 * st(c).agi, c, 100) + 200 * val(c, "SC_ROLLINGCUTTER") },
  GC_DARKCROW: { ratio: (r, c) => r + 100 * (c.level - 1) },
  GC_DARKILLUSION: { ratio: (r) => r },
  GC_PHANTOMMENACE: { ratio: (r) => r + 200, area: true },
  GC_ROLLINGCUTTER: { ratio: (r, c) => reLevel(r - 100 + 50 + 80 * c.level, c, 100), area: true },
  GC_VENOMPRESSURE: { ratio: (r) => r + 900 },
  GC_WEAPONCRUSH: { ratio: (r) => r },
  GN_CARTCANNON: { ratio: (r, c) => {
    const remodel = skill(c, "GN_REMODELING_CART");
    return reLevel(r - 100 + (250 + 20 * remodel) * c.level + Math.trunc(2 * st(c).int / (6 - remodel)), c, 100);
  }, hits: (c) => on(c, "SC_BIONIC_WOODENWARRIOR") ? 2 : 1, element: "Arrow", area: true },
  GN_CART_TORNADO: { ratio: (r, c) => {
    const strength = Math.min(c.status.build.stats.str, 120);
    const ratio = r - 100 + 200 * c.level + Math.trunc(Math.trunc(cart(c) / 10) / (150 - strength)) +
      50 * skill(c, "GN_REMODELING_CART");
    return on(c, "SC_BIONIC_WOODENWARRIOR") ? ratio * 2 : ratio;
  }, area: true },
  // Damage comes from GN_CRAZYWEED_ATK: 3 + level / 2 drops of 2 hits, each on a random cell within 2 of the target and
  // reaching 1 cell around it, so 9 in 25 hit.
  GN_CRAZYWEED: { ratio: crazyWeed, hits: (c) => (3 + Math.trunc(c.level / 2)) * 2 * 9 / 25, area: true },
  GN_CRAZYWEED_ATK: { ratio: crazyWeed, area: true },
  GN_DEMONIC_FIRE: { lasting: true, ratio: (r, c) => {
    if (c.level > 20) return r + 10 + 20 * (c.level - 20) + 10 * st(c).int;
    if (c.level > 10) return reLevel(r + 10 + 20 * (c.level - 10) + st(c).int + job(c), c, 100);
    return r + 10 + 20 * c.level;
  }, area: true },
  GN_HELLS_PLANT_ATK: { ratio: (r, c) =>
    reLevel(r - 100 + 100 * c.level + st(c).int * skill(c, "AM_CANNIBALIZE"), c, 100), area: true },
  GN_ILLUSIONDOPING: { ratio: (r) => r, area: true },
  GN_SPORE_EXPLOSION: { ratio: (r, c) => {
    const ratio = reLevel(r - 100 + 400 + 200 * c.level, c, 100);
    return on(c, "SC_BIONIC_WOODEN_FAIRY") ? ratio * 2 : ratio;
  }, area: true },
  GN_WALLOFTHORN: { ratio: (r, c) => r + 10 * c.level, area: true },
  // Treats bosses as status-immune: the monster data has no StatusImmune mode.
  GS_BULLSEYE: { ratio: (r, c) => race(c, "brute", "demihuman") && !c.target.boss ? r + 400 : r },
  // Expected hits on a monster beside the caster: 10 strikes, each with a 36% chance.
  GS_DESPERADO: { ratio: (r, c) => on(c, "SC_FALLEN_ANGEL") ? (r + 50 * (c.level - 1)) * 2 : r + 50 * (c.level - 1),
    hits: () => 3.6, area: true },
  GS_DISARM: { ratio: (r) => r },
  GS_DUST: { ratio: (r, c) => r + 50 * c.level },
  GS_FULLBUSTER: { ratio: (r, c) => r + 100 * (c.level + 2) },
  GS_GROUNDDRIFT: { ratio: (r, c) => r + 100 + 20 * c.level, area: true },
  GS_PIERCINGSHOT: { ratio: (r, c) => weapon(c, "Rifle") ? r + 150 + 30 * c.level : r + 100 + 20 * c.level },
  GS_RAPIDSHOWER: { ratio: (r, c) => r + 400 + 50 * c.level },
  GS_SPREADATTACK: { ratio: (r, c) => r + 30 * c.level, area: true },
  GS_TRACKING: { ratio: (r, c) => r + 100 * (c.level + 1) },
  GS_TRIPLEACTION: { ratio: (r, c) => r + 50 * c.level },
  HN_DOUBLEBOWLINGBASH: { ratio: (r, c) => reLevel(r - 100 + 250 + 400 * c.level +
    3 * c.level * skill(c, "HN_SELFSTUDY_TATICS") + 5 * st(c).pow, c, 100), area: true },
  // The first hit, then the field's.
  HN_GROUND_GRAVITATION: { ratio: (r, c) => selfStudy(c, reLevel(r - 100 + 3000 + 1500 * c.level +
    4 * c.level * skill(c, "HN_SELFSTUDY_SOCERY") + 5 * st(c).spl, c, 100), 0, 50), hits: () => -2, area: true,
  lasting: "second", second: { ratio: (r, c) => selfStudy(c, reLevel(r - 100 + 800 + 700 * c.level +
    2 * c.level * skill(c, "HN_SELFSTUDY_SOCERY") + 2 * st(c).spl, c, 100), 1, 50) } },
  HN_HELLS_DRIVE: { ratio: (r, c) => selfStudy(c, reLevel(r - 100 + 1700 + 900 * c.level +
    4 * c.level * skill(c, "HN_SELFSTUDY_SOCERY") + 3 * st(c).spl, c, 100), 1, 70), area: true },
  // The first hit, then the explosions.
  HN_JACK_FROST_NOVA: { ratio: (r, c) => selfStudy(c, reLevel(r - 100 + 200 * c.level + 2 * st(c).spl +
    3 * c.level * skill(c, "HN_SELFSTUDY_SOCERY"), c, 100), 0, 70), hits: () => 1, area: true, lasting: "second",
  second: { ratio: (r, c) => selfStudy(c, reLevel(r - 100 + 400 + 500 * c.level + 4 * st(c).spl +
    3 * c.level * skill(c, "HN_SELFSTUDY_SOCERY"), c, 100), 1, 70) } },
  HN_JUPITEL_THUNDER_STORM: { ratio: (r, c) => selfStudy(c, reLevel(r - 100 + 1800 * c.level +
    3 * c.level * skill(c, "HN_SELFSTUDY_SOCERY") + 3 * st(c).spl, c, 100), 1, 70), area: true },
  // Assumes the target is above half HP (below, the ratio doubles).
  HN_MEGA_SONIC_BLOW: { ratio: (r, c) => reLevel(r - 100 + 900 + 750 * c.level +
    5 * c.level * skill(c, "HN_SELFSTUDY_TATICS") + 5 * st(c).pow, c, 100) },
  // One meteor falls on the target and the rest at random within 4 cells of it. Each hits within 2 cells as it lands,
  // then its explosion hits within 3, or 4 from level 8.
  HN_METEOR_STORM_BUSTER: { ratio: (r, c) => selfStudy(c, reLevel(r - 100 + 300 + 320 * c.level +
    5 * c.level * skill(c, "HN_SELFSTUDY_SOCERY") + 3 * st(c).spl, c, 100), 1, 50),
  hits: (c) => 1 + randomMeteors(c) * 25 / 81, area: true,
  second: { ratio: (r, c) => selfStudy(c, reLevel(r - 100 + 450 + 160 * c.level +
    5 * c.level * skill(c, "HN_SELFSTUDY_SOCERY") + 3 * st(c).spl, c, 100), 0, 50),
  hits: (c) => 1 + randomMeteors(c) * (c.level < 8 ? 49 / 81 : 1) } },
  HN_NAPALM_VULCAN_STRIKE: { ratio: (r, c) => selfStudy(c, reLevel(r - 100 + 350 + 650 * c.level +
    4 * c.level * skill(c, "HN_SELFSTUDY_SOCERY") + 3 * st(c).spl, c, 100), 2, 40), area: true },
  HN_SHIELD_CHAIN_RUSH: { ratio: (r, c) => reLevel(r - 100 + 600 + 1300 * c.level +
    3 * c.level * skill(c, "HN_SELFSTUDY_TATICS") + 5 * st(c).pow, c, 100), area: true },
  HN_SPIRAL_PIERCE_MAX: { ratio: (r, c) => {
    const ratio = r - 100 + 1000 + 1500 * c.level + 3 * c.level * skill(c, "HN_SELFSTUDY_TATICS") + 5 * st(c).pow;
    return reLevel(Math.trunc(ratio * [150, 130, 120][size(c)] / 100), c, 100);
  } },
  HT_FREEZINGTRAP: { ratio: (r) => r, constant: (c) => 40 * skill(c, "RA_RESEARCHTRAP"), area: true },
  HT_PHANTASMIC: { ratio: (r) => r + 400 },
  HT_POWER: { ratio: (r, c) => r - 50 + 8 * st(c).str },
  HW_GRAVITATION: { ratio: (r, c) => reLevel(r - 100 + 100 * c.level, c, 100), area: true },
  HW_MAGICCRASHER: { ratio: (r) => r },
  HW_NAPALMVULCAN: { ratio: (r, c) => reLevel(r - 100 + 70 * c.level, c, 100), area: true },
  IG_CROSS_RAIN: { ratio: (r, c) => {
    const mastery = skill(c, "IG_SPEAR_SWORD_M");
    const perLevel = on(c, "SC_HOLY_S") ? 650 + 15 * mastery : 450 + 10 * mastery;
    return reLevel(r - 100 + perLevel * c.level + 7 * st(c).spl, c, 100);
  }, area: true, lasting: true },
  IG_GRAND_JUDGEMENT: { ratio: (r, c) => pct(reLevel(r - 100 + 250 + 1500 * c.level + 10 * st(c).pow +
    (race(c, "plant", "insect") ? 100 + 150 * c.level : 0), c, 100), imperial(c)), area: true },
  IG_IMPERIAL_CROSS: { ratio: (r, c) => reLevel(r - 100 + 1650 + 1350 * c.level + 25 * skill(c, "IG_SPEAR_SWORD_M") +
    5 * st(c).pow + (on(c, "SC_SPEAR_SCAR") ? 100 + 300 * c.level : 0), c, 100) },
  IG_IMPERIAL_PRESSURE: { ratio: (r, c) => reLevel(r - 100 + 5600 + 1850 * c.level + 7 * st(c).spl +
    50 * skill(c, "IG_SPEAR_SWORD_M"), c, 100), area: true },
  IG_JUDGEMENT_CROSS: { ratio: (r, c) => pct(reLevel(r - 100 + 1950 * c.level + 10 * st(c).spl +
    (race(c, "plant", "insect") ? 150 * c.level : 0), c, 100), imperial(c)) },
  IG_OVERSLASH: { ratio: (r, c) => pct(reLevel(r - 100 + 220 * c.level + 50 * skill(c, "IG_SPEAR_SWORD_M") * c.level +
    7 * st(c).pow, c, 100), imperial(c)), area: true },
  IG_RADIANT_SPEAR: { ratio: (r, c) => reLevel(r - 100 + 3500 + 1150 * c.level + 50 * skill(c, "IG_SPEAR_SWORD_M") +
    5 * st(c).pow + (on(c, "SC_SPEAR_SCAR") ? 250 * c.level : 0), c, 100), area: true },
  IG_SHIELD_SHOOTING: { ratio: (r, c) => reLevel(r - 100 + 1000 + 3500 * c.level + 10 * st(c).pow +
    150 * c.level * skill(c, "IG_SHIELD_MASTERY") +
    (shield(c) ? Math.trunc(Math.trunc(c.status.shieldWeight * 7 / 6) / 10) + 100 * shieldRefine(c) : 0), c, 100), area: true },
  IQ_BLAZING_FLAME_BLAST: { ratio: (r, c) => reLevel(r - 100 + 2000 + 3800 * c.level + 10 * st(c).pow +
    (on(c, "SC_MASSIVE_F_BLASTER") ? 1500 + 400 * c.level : 0), c, 100) },
  IQ_EXPOSION_BLASTER: { ratio: (r, c) => reLevel(r - 100 + 450 + 2600 * c.level + 10 * st(c).pow, c, 100),
    area: true },
  IQ_FIRST_BRAND: { ratio: (r, c) => reLevel(r - 100 + 1200 * c.level + 5 * st(c).pow, c, 100), area: true },
  IQ_MASSIVE_F_BLASTER: { ratio: (r, c) => reLevel(r - 100 + 2300 * c.level + 15 * st(c).pow +
    (race(c, "brute", "demon") ? 150 * c.level : 0), c, 100), area: true },
  // Assumes the target still has the last cast's Holy Oil, which raises ranged damage.
  IQ_OLEUM_SANCTUM: { ratio: (r, c) => pct(reLevel(r - 100 + 500 + 2000 * c.level + 5 * st(c).pow, c, 100), 3 * c.level),
    area: true },
  IQ_SECOND_FAITH: { ratio: (r, c) => reLevel(r - 100 + 100 + 2300 * c.level + 5 * st(c).pow, c, 100), area: true },
  IQ_SECOND_FLAME: { ratio: (r, c) => reLevel(r - 100 + 200 + 2900 * c.level + 9 * st(c).pow, c, 100), area: true },
  IQ_SECOND_JUDGEMENT: { ratio: (r, c) => reLevel(r - 100 + 2000 + 500 * c.level + 7 * st(c).pow, c, 100), area: true },
  IQ_THIRD_CONSECRATION: { ratio: (r, c) => reLevel(r - 100 + 1200 * c.level + 10 * st(c).pow, c, 100), area: true },
  // Assumes 15 spirit spheres, for the most hits.
  IQ_THIRD_FLAME_BOMB: { ratio: (r, c) => reLevel(r - 100 + 650 * c.level + 10 * st(c).pow +
    Math.trunc(c.status.maxHp * 20 / 100), c, 100), hits: () => 3, area: true },
  IQ_THIRD_PUNISH: { ratio: (r, c) => reLevel(r - 100 + 450 + 1800 * c.level + 10 * st(c).pow, c, 100), area: true },
  KN_BOWLINGBASH: { ratio: (r, c) => r + 40 * c.level, area: true },
  KN_BRANDISHSPEAR: { ratio: (r, c) => r - 100 + 400 + 100 * c.level + 3 * st(c).str, area: true },
  KN_CHARGEATK: { ratio: (r) => r + 600 },
  KN_PIERCE: { ratio: (r, c) => charging(c) ? (r + 10 * c.level) * 2 : r + 10 * c.level, hits: (c) => size(c) + 1 },
  KN_SPEARBOOMERANG: { ratio: (r, c) => r + 50 * c.level },
  KN_SPEARSTAB: { ratio: (r, c) => r + 20 * c.level, area: true },
  KO_BAKURETSU: { ratio: (r, c) => {
    const ratio = r - 100 +
      Math.trunc(skill(c, "NJ_TOBIDOUGU") * (50 + Math.trunc(st(c).dex / 4)) * c.level * 4 / 10);
    return kagemusya(c, reLevel(ratio, c, 120) + 10 * job(c));
  }, area: true },
  KO_HUUMARANKA: { ratio: (r, c) => kagemusya(c,
    reLevel(r - 100 + 150 * c.level + st(c).str + 100 * skill(c, "NJ_HUUMA"), c, 100)), area: true },
  KO_JYUMONJIKIRI: { ratio: (r, c) => kagemusya(c, reLevel(r - 100 + 200 * c.level, c, 120)) },
  // Assumes 10 spirit charms.
  KO_KAIHOU: { ratio: (r, c) => reLevel(r - 100 + 200 * 10, c, 100) },
  KO_MAKIBISHI: { ratio: (r, c) => r - 100 + 20 * c.level, area: true },
  KO_SETSUDAN: { ratio: (r, c) => reLevel(r + 100 * (c.level - 1), c, 100) },
  LG_BANISHINGPOINT: { ratio: (r, c) => reLevel(r - 100 + 100 * c.level + 70 * skill(c, "SM_BASH") +
    (on(c, "SC_SPEAR_SCAR") ? 800 : 0), c, 100) },
  LG_CANNONSPEAR: { ratio: (r, c) =>
    reLevel(r - 100 + c.level * (120 + st(c).str) + (on(c, "SC_SPEAR_SCAR") ? 400 : 0), c, 100), area: true },
  LG_EARTHDRIVE: { ratio: (r, c) => reLevel(r - 100 + 380 * c.level + st(c).str + st(c).vit +
    (on(c, "SC_SHIELD_POWER") ? 37 * c.level * skill(c, "IG_SHIELD_MASTERY") : 0), c, 100), area: true },
  LG_HESPERUSLIT: { ratio: (r, c) =>
    reLevel(r - 100 + (on(c, "SC_INSPIRATION") ? 450 : 300) * c.level + Math.trunc(st(c).vit / 6), c, 100) },
  LG_MOONSLASHER: { ratio: (r, c) => reLevel(r - 100 + 120 * c.level + 80 * skill(c, "LG_OVERBRAND"), c, 100),
    area: true },
  LG_OVERBRAND: { ratio: (r, c) => reLevel(r - 100 + (on(c, "SC_OVERBRANDREADY") ? 500 : 350) * c.level +
    50 * skill(c, "CR_SPEARQUICKEN"), c, 100), area: true },
  LG_PINPOINTATTACK: { ratio: (r, c) => reLevel(r - 100 + 100 * c.level + 5 * st(c).agi, c, 120) },
  // Assumes no rage counters and full HP.
  LG_RAGEBURST: { ratio: (r, c) => reLevel(r + 2900, c, 100) },
  LG_RAYOFGENESIS: { ratio: (r, c) => reLevel(r - 100 + 350 * c.level + 3 * st(c).int, c, 100), area: true },
  LG_SHIELDPRESS: { ratio: (r, c) => reLevel(r - 100 + 200 * c.level + c.status.build.stats.str +
    (on(c, "SC_SHIELD_POWER") ? 15 * c.level * skill(c, "IG_SHIELD_MASTERY") : 0) +
    (shield(c) ? Math.trunc(c.status.shieldWeight / 10) : 0), c, 100), flat: (c) => st(c).vit * shieldRefine(c) },
  LK_HEADCRUSH: { ratio: (r, c) => r + 40 * c.level },
  // Assumes no Break Neck on the target.
  LK_JOINTBEAT: { ratio: (r, c) => r + 10 * c.level - 50 },
  LK_SPIRALPIERCE: { ratio: (r, c) => {
    const ratio = reLevel(r + 50 + 50 * c.level, c, 100);
    return charging(c) ? ratio * 2 : ratio;
  } },
  // Assumes a full cart.
  MC_CARTREVOLUTION: { ratio: (r) => r + 50 + 100, area: true },
  MC_MAMMONITE: { ratio: (r, c) => r + 50 * c.level },
  MG_COLDBOLT: { ratio: (r, c) => on(c, "SC_COLD_FORCE_OPTION") ? r * 5 : r },
  // Assumes the target is at the center (the edge takes 75%).
  MG_FIREBALL: { ratio: (r, c) => r + 40 + 20 * c.level, area: true },
  MG_FIREBOLT: { ratio: (r, c) => on(c, "SC_FLAMETECHNIC_OPTION") ? r * 5 : r },
  MG_FIREWALL: { ratio: (r) => r - 50, area: true },
  MG_FROSTDIVER: { ratio: (r, c) => r + 10 * c.level },
  MG_LIGHTNINGBOLT: { ratio: (r, c) => on(c, "SC_GRACE_BREEZE_OPTION") ? r * 5 : r },
  MG_NAPALMBEAT: { ratio: (r, c) => r - 30 + 10 * c.level, area: true },
  MG_SOULSTRIKE: { ratio: (r, c) => c.target.element === "Undead" ? r + 5 * c.level : r },
  MG_THUNDERSTORM: { ratio: (r) => r, area: true },
  MO_BALKYOUNG: { ratio: (r) => r + 700, area: true },
  MO_CHAINCOMBO: { ratio: (r, c) => weapon(c, "Knuckle") ? (r + 150 + 50 * c.level) * 2 : r + 150 + 50 * c.level,
    hits: (c) => weapon(c, "Knuckle") ? -6 : -4 },
  MO_COMBOFINISH: { ratio: (r, c) => {
    const ratio = r + 450 + 50 * c.level + st(c).str;
    return on(c, "SC_GT_ENERGYGAIN") ? pct(ratio, 50) : ratio;
  }, area: true },
  // Assumes full SP and 5 spirit spheres (more than 5 doubles it).
  MO_EXTREMITYFIST: { ratio: (r, c) => Math.min(500000, r + 700 + 10 * c.status.maxSp),
    constant: (c) => 250 + 150 * c.level },
  // Tenfold Fury's Hundred Beads (bHundredBeads) throws up to 10 spheres, assumed to be 10, each at half the ratio.
  // castCycle counts the Zen cast that refills them.
  MO_FINGEROFFENSIVE: {
    ratio: (r, c) => Math.trunc((r + 500 + 200 * c.level) / (c.status.bonuses.get("bHundredBeads") ? 2 : 1)),
    hits: (c) => c.status.bonuses.get("bHundredBeads") ? 10 : -5 },
  MO_INVESTIGATE: { ratio: (r, c) => r - 100 + 100 * c.level },
  MO_TRIPLEATTACK: { ratio: (r, c) => r + 20 * c.level },
  MT_AXE_STOMP: { ratio: (r, c) => reLevel(r - 100 + 450 + 1150 * c.level + 5 * st(c).pow, c, 100),
    hits: (c) => weapon(c, "2hAxe") ? 3 : 1, area: true },
  MT_A_MACHINE: { ratio: (r, c) => reLevel(r - 100 + 200 * c.level + 5 * st(c).pow, c, 100), area: true },
  MT_ENERGY_CANNONADE: { ratio: (r, c) => reLevel(r - 100 + 250 + 750 * c.level + 5 * st(c).pow, c, 100), area: true },
  MT_MIGHTY_SMASH: { ratio: (r, c) => reLevel(r - 100 + 80 + 240 * c.level + 5 * st(c).pow +
    (on(c, "SC_AXE_STOMP") ? 20 + 5 * st(c).pow : 0), c, 100), hits: (c) => on(c, "SC_AXE_STOMP") ? 7 : 5, area: true },
  MT_POWERFUL_SWING: { ratio: (r, c) => reLevel(r - 100 + 300 + 850 * c.level + 5 * st(c).pow +
    (on(c, "SC_AXE_STOMP") ? 100 + 100 * c.level : 0), c, 100), area: true },
  MT_RUSH_QUAKE: { ratio: (r, c) => reLevel(r - 100 + 3600 * c.level + 10 * st(c).pow +
    (race(c, "formless", "insect") ? 150 * c.level : 0), c, 100), area: true },
  MT_RUSH_STRIKE: { ratio: (r, c) => reLevel(r - 100 + 3500 * c.level + 5 * st(c).pow, c, 100), area: true },
  MT_SPARK_BLASTER: { ratio: (r, c) => reLevel(r - 100 + 600 + 1400 * c.level + 5 * st(c).pow, c, 100), area: true },
  MT_TRIPLE_LASER: { ratio: (r, c) => reLevel(r - 100 + 650 + 1150 * c.level + 12 * st(c).pow, c, 100) },
  NC_ARMSCANNON: { ratio: (r, c) => reLevel(r - 100 + 400 + 350 * c.level, c, 100),
    hits: (c) => on(c, "SC_ABR_DUAL_CANNON") ? 2 : 1, element: "Arrow", area: true },
  NC_AXEBOOMERANG: {
    ratio: (r, c) => reLevel(r + 150 + 50 * c.level + Math.trunc(c.status.weapon.weight / 10), c, 100) },
  NC_AXETORNADO: { ratio: (r, c) => reLevel(r - 100 + 200 + 180 * c.level + 2 * st(c).vit +
    (on(c, "SC_AXE_STOMP") ? 380 : 0), c, 100), area: true },
  NC_BOOSTKNUCKLE: { ratio: (r, c) => reLevel(r - 100 + 260 * c.level + st(c).dex, c, 100),
    hits: (c) => on(c, "SC_ABR_DUAL_CANNON") ? 2 : 1 },
  NC_COLDSLOWER: { ratio: (r, c) => reLevel(r + 200 + 300 * c.level, c, 150), area: true },
  NC_FLAMELAUNCHER: { ratio: (r, c) => reLevel(r + 200 + 300 * c.level, c, 150) },
  NC_MAGMA_ERUPTION: { ratio: (r, c) => r + 350 + 50 * c.level, burn: (c) => 2 * (800 + 200 * c.level), area: true },
  NC_PILEBUNKER: { ratio: (r, c) => reLevel(r + 200 + 100 * c.level + st(c).str, c, 100) },
  NC_POWERSWING: { ratio: (r, c) => {
    const ratio = reLevel(r - 100 + Math.trunc((st(c).str + st(c).dex) / 2) + 300 + 100 * c.level, c, 100);
    return on(c, "SC_ABR_BATTLE_WARIOR") ? ratio * 2 : ratio;
  }, hits: (c) => on(c, "SC_ABR_BATTLE_WARIOR") ? -2 : 1 },
  NC_VULCANARM: { ratio: (r, c) => reLevel(r - 100 + 230 * c.level + st(c).dex, c, 100),
    hits: (c) => on(c, "SC_ABR_DUAL_CANNON") ? 2 : 1, area: true },
  // Ninja skills assume no spirit charms.
  NJ_BAKUENRYU: { ratio: (r, c) => r + 50 + 150 * c.level, area: true },
  NJ_HUUJIN: { ratio: (r) => r + 50 },
  NJ_HUUMA: { ratio: (r, c) => r - 150 + 250 * c.level, area: true },
  NJ_HYOUSENSOU: { ratio: (r, c) => r - 30 + (on(c, "SC_SUITON") ? 2 * c.level : 0) },
  NJ_HYOUSYOURAKU: { ratio: (r, c) => r + 50 * c.level, area: true },
  NJ_KAENSIN: { ratio: (r) => r - 50, area: true },
  NJ_KAMAITACHI: { ratio: (r, c) => r + 100 * c.level, area: true },
  NJ_KASUMIKIRI: { ratio: (r, c) => r + 20 * c.level },
  NJ_KIRIKAGE: { ratio: (r, c) => r - 50 + 150 * c.level },
  NJ_KOUENKA: { ratio: (r) => r - 10 },
  NJ_KUNAI: { ratio: (r, c) => r - 100 + 100 * c.level },
  NJ_RAIGEKISAI: { ratio: (r, c) => r + 100 * c.level, area: true },
  // Throwing Mastery's ATK, which the game adds as mastery ATK before the ratio.
  NJ_SYURIKEN: { ratio: (r, c) => r + 5 * c.level, mastery: (c) => 3 * skill(c, "NJ_TOBIDOUGU") },
  NJ_TATAMIGAESHI: { ratio: (r, c) => (r + 10 * c.level) * 2, area: true },
  NW_BASIC_GRENADE: { ratio: (r, c) => reLevel(r - 100 + 1500 + 2100 * c.level + 50 * skill(c, "NW_GRENADE_MASTERY") +
    5 * st(c).con, c, 100), area: true },
  // 18 grenades of 3 hits, each on a random cell within 5 of the target, or 4 from level 4, and hurting what stands
  // within 1 of it, or 2. After one hurts a target, the next 250 ms of them don't, checked every 100 ms, so on average
  // 1.29 or 4.67 do.
  NW_GRENADES_DROPPING: { ratio: (r, c) => reLevel(r - 100 + 550 + 850 * c.level +
    30 * skill(c, "NW_GRENADE_MASTERY") + 5 * st(c).con, c, 100),
  hits: (c) => 3 * (c.level < 4 ? 1.29 : 4.67), area: true },
  NW_HASTY_FIRE_IN_THE_HOLE: { ratio: (r, c) => reLevel(r - 100 + 1500 + 1500 * c.level +
    20 * skill(c, "NW_GRENADE_MASTERY") + 5 * st(c).con, c, 100), hits: () => 3, area: true },
  NW_MAGAZINE_FOR_ONE: { ratio: (r, c) => reLevel(r - 100 + 250 + 500 * c.level + 5 * st(c).con +
    100 * c.level * val(c, "SC_INTENSIVE_AIM_COUNT") + (weapon(c, "Revolver") ? 50 + 300 * c.level : 0), c, 100),
  hits: (c) => weapon(c, "Gatling") ? 10 : 6, crits: (c) => weapon(c, "Revolver") },
  NW_MIDNIGHT_FALLEN: { ratio: (r, c) => {
    const perLevel = !on(c, "SC_HIDDEN_CARD") ? 0 : weapon(c, "Gatling") ? 200 : weapon(c, "Grenade") ? 340
      : weapon(c, "Shotgun") ? 400 : 0;
    return reLevel(r - 100 + 2400 + 800 * c.level + perLevel * c.level + 5 * st(c).con, c, 100);
  }, area: true },
  // The first blast, then 10 seconds of hits: the field's 34 and 40 blasts that all reach the target.
  NW_MISSION_BOMBARD: { ratio: (r, c) => reLevel(r - 100 + 5000 + 1800 * c.level +
    100 * skill(c, "NW_GRENADE_MASTERY") + 5 * st(c).con, c, 100), area: true, lasting: "second",
  second: { ratio: (r, c) => reLevel(r - 100 + 800 + 200 * c.level + 30 * skill(c, "NW_GRENADE_MASTERY") +
    5 * st(c).con, c, 100), hits: () => 74 } },
  NW_ONLY_ONE_BULLET: { ratio: (r, c) => reLevel(r - 100 + 1200 + 3000 * c.level + 5 * st(c).con +
    350 * c.level * val(c, "SC_INTENSIVE_AIM_COUNT") + (weapon(c, "Revolver") ? 400 * c.level : 0), c, 100),
  crits: (c) => weapon(c, "Rifle") },
  NW_SPIRAL_SHOOTING: { ratio: (r, c) => reLevel(r - 100 + 1200 + 1700 * c.level + 5 * st(c).con +
    150 * c.level * val(c, "SC_INTENSIVE_AIM_COUNT") + (weapon(c, "Rifle") ? 200 + 1100 * c.level : 0), c, 100),
  hits: (c) => weapon(c, "Grenade") ? 2 : 1, crits: (c) => weapon(c, "Rifle"), area: true },
  NW_THE_VIGILANTE_AT_NIGHT: { ratio: (r, c) => {
    const aim = val(c, "SC_INTENSIVE_AIM_COUNT");
    const ratio = weapon(c, "Gatling") ? r - 100 + 300 * c.level + 100 * c.level * aim
      : r - 100 + 800 + 700 * c.level + 200 * c.level * aim;
    return reLevel(ratio + 5 * st(c).con, c, 100);
  }, hits: (c) => weapon(c, "Gatling") ? 7 : 4, area: true },
  NW_WILD_FIRE: { ratio: (r, c) => reLevel(r - 100 + 1500 + 3000 * c.level + 5 * st(c).con +
    500 * c.level * val(c, "SC_INTENSIVE_AIM_COUNT") + (weapon(c, "Shotgun") ? 200 * c.level : 0), c, 100),
  area: true },
  NW_WILD_SHOT: { ratio: (r, c) => {
    const perLevel = !on(c, "SC_HIDDEN_CARD") ? 0 : weapon(c, "Revolver") ? 60 : weapon(c, "Rifle") ? 100 : 0;
    return reLevel(r - 100 + 870 + 180 * c.level + perLevel * c.level + 5 * st(c).con, c, 100);
  }, area: true },
  PA_PRESSURE: { ratio: (r, c) => reLevel(r - 100 + 500 + 150 * c.level, c, 100) },
  // Renewal sets the ratio outright, dropping the incoming bonuses; the flat bonus is the expected value of its roll.
  PA_SHIELDCHAIN: { base: shieldAtk, element: "Neutral", ratio: (_r, c) => {
    const ratio = reLevel(-100 + 300 + 200 * c.level + shieldAtk(c) +
      (on(c, "SC_SHIELD_POWER") ? 14 * c.level * skill(c, "IG_SHIELD_MASTERY") : 0), c, 100);
    return on(c, "SC_SHIELD_POWER") ? pct(ratio, 50) : ratio;
  }, constant: (c) => {
    if (!shield(c)) return 0;
    const bonus = Math.trunc(7 * c.status.shieldWeight / 100) + (c.level + shieldRefine(c)) ** 2;
    return bonus > 100 ? Math.trunc((100 + bonus) / 2) : 100;
  } },
  PR_MAGNUS: { ratio: (r, c) => c.target.element === "Undead" || race(c, "demon") ? r + 30 : r, lasting: true,
    area: true },
  RA_AIMEDBOLT: { ratio: (r, c) =>
    reLevel(on(c, "SC_FEARBREEZE") ? r - 100 + 800 + 35 * c.level : r - 100 + 500 + 20 * c.level, c, 100) },
  RA_ARROWSTORM: { ratio: (r, c) =>
    reLevel(r - 100 + 200 + (on(c, "SC_FEARBREEZE") ? 250 : 180) * c.level, c, 100), area: true },
  RA_SENSITIVEKEEN: { ratio: (r, c) => r + 50 * c.level, area: true },
  // Tooth of Wug's ATK, which the game adds as mastery ATK before the ratio.
  RA_WUGBITE: { ratio: (r, c) => r + 300 + 200 * c.level + (c.level === 5 ? 100 : 0), mastery: wugTooth },
  RA_WUGDASH: { ratio: (r) => r + 200, mastery: wugTooth, area: true },
  RA_WUGSTRIKE: { ratio: (r, c) => r - 100 + 200 * c.level, mastery: wugTooth },
  RG_BACKSTAP: { ratio: (r, c) => weapon(c, "Bow") ? r + Math.trunc((200 + 40 * c.level) / 2) : r + 200 + 40 * c.level,
    hits: (c) => weapon(c, "Dagger") ? 2 : 1 },
  RG_INTIMIDATE: { ratio: (r, c) => r + 30 * c.level },
  RG_RAID: { ratio: (r, c) => r - 100 + 50 + 150 * c.level, area: true },
  RK_HUNDREDSPEAR: { ratio: (r, c) => {
    const ratio = r - 100 + 600 + 200 * c.level + 50 * skill(c, "LK_SPIRALPIERCE") + 160 * val(c, "SC_DRAGONIC_AURA");
    return reLevel(charging(c) ? ratio * 2 : ratio, c, 100);
  }, area: true },
  RK_IGNITIONBREAK: { ratio: (r, c) => reLevel(r - 100 + 450 * c.level, c, 100), area: true },
  RK_PHANTOMTHRUST: { ratio: (r, c) => reLevel(r - 100 + 50 * c.level + 10 * skill(c, "KN_SPEARMASTERY"), c, 150) },
  RK_SONICWAVE: { ratio: (r, c) => reLevel(r - 100 + 1050 + 150 * c.level, c, 100) },
  RK_STORMBLAST: { ratio: (r, c) =>
    reLevel(r - 100 + (skill(c, "RK_RUNEMASTERY") + Math.trunc(st(c).str / 6)) * 100, c, 100), area: true },
  RK_WINDCUTTER: { ratio: (r, c) =>
    reLevel(r - 100 + (weapon(c, "2hSword") ? 250 : weapon(c, "1hSpear", "2hSpear") ? 400 : 300) * c.level, c, 100),
  hits: (c) => weapon(c, "2hSword") ? 2 : 1, area: true },
  // Assumes the target doesn't have its debuff yet, which adds up to 50% to Neutral damage.
  RL_AM_BLAST: { ratio: (r, c) => r - 100 + 3500 + 300 * c.level },
  RL_BANISHING_BUSTER: { ratio: (r, c) => reLevel(r - 100 + 1000 + 200 * c.level, c, 100) },
  // Assumes no Crimson Marker on the target (one doubles it).
  RL_D_TAIL: { ratio: (r, c) => reLevel(r - 100 + 500 + 200 * c.level, c, 100), area: true },
  RL_FIREDANCE: { ratio: (r, c) => reLevel(r + 100 + 100 * c.level + 20 * skill(c, "GS_DESPERADO"), c, 100),
    area: true },
  RL_FIRE_RAIN: { ratio: (r, c) => r - 100 + 3500 + 300 * c.level, area: true },
  // Assumes 10 coins and no Crimson Marker on the target.
  RL_HAMMER_OF_GOD: { ratio: (r, c) => reLevel(r - 100 + 100 * c.level + 150 * 10, c, 100), area: true },
  // The direct hit, without Flicker setting the mine off.
  RL_H_MINE: { ratio: (r, c) => r - 100 + 200 + 200 * c.level },
  RL_MASS_SPIRAL: { ratio: (r, c) => r - 100 + 200 * c.level },
  RL_QD_SHOT: { ratio: (r) => r, hits: (c) => 1 + Math.trunc(job(c) / 20) },
  // It hits again when it can't knock the target back.
  RL_R_TRIP: { ratio: (r, c) => reLevel(r - 100 + 350 * c.level, c, 100), area: true,
    second: { ratio: (r, c) => c.target.boss ? r - 100 + 300 + 300 * c.level : 0 } },
  RL_R_TRIP_PLUSATK: { ratio: (r, c) => r - 100 + 300 + 300 * c.level },
  RL_SLUGSHOT: { ratio: (r, c) => (r - 100 + 1200 * c.level) * (2 + size(c)) },
  RL_S_STORM: { ratio: (r, c) => r - 100 + 1700 + 200 * c.level, area: true },
  SC_FATALMENACE: { ratio: (r, c) => reLevel(r + 120 * c.level + st(c).agi +
    (on(c, "SC_ABYSS_DAGGER") ? 30 * c.level : 0), c, 100), hits: (c) => weapon(c, "Dagger") ? 2 : 1, area: true },
  SC_FEINTBOMB: { ratio: (r, c) =>
    reLevel(r - 100 + Math.trunc((c.level + 1) * st(c).dex / 2) * Math.trunc(job(c) / 10), c, 120), area: true },
  SC_TRIANGLESHOT: { ratio: (r, c) => reLevel(r - 100 + 230 * c.level + 3 * st(c).agi, c, 100) },
  SG_MOON_WARM: { ratio: (r) => r, area: true },
  SG_STAR_WARM: { ratio: (r) => r, area: true },
  SG_SUN_WARM: { ratio: (r) => r, area: true },
  SHC_CROSS_SLASH: { ratio: (r, c) => reLevel(r - 100 + 300 * c.level + 5 * st(c).pow +
    (on(c, "SC_SHADOW_EXCEED") ? 60 * c.level + 2 * st(c).pow : 0), c, 100), area: true },
  SHC_DANCING_KNIFE: { ratio: (r, c) => reLevel(r - 100 + 200 * c.level + 5 * st(c).pow, c, 100), area: true },
  SHC_ETERNAL_SLASH: { ratio: (r, c) => reLevel(r - 100 + 300 * c.level + 2 * st(c).pow +
    (on(c, "SC_SHADOW_EXCEED") ? 120 * c.level + st(c).pow : 0), c, 100),
  hits: (c) => on(c, "SC_E_SLASH_COUNT") ? val(c, "SC_E_SLASH_COUNT") : 1 },
  SHC_FATAL_SHADOW_CROW: { ratio: (r, c) => reLevel(r - 100 + 1300 * c.level + 10 * st(c).pow +
    (race(c, "demihuman", "dragon") ? 150 * c.level : 0), c, 100), area: true },
  SHC_IMPACT_CRATER: { ratio: (r, c) => reLevel(r - 100 + 80 * c.level + 5 * st(c).pow, c, 100),
    crits: (c) => weapon(c, "Katar"), area: true },
  SHC_SAVAGE_IMPACT: { ratio: (r, c) => reLevel(r - 100 + 105 * c.level + 5 * st(c).pow +
    (on(c, "SC_SHADOW_EXCEED") ? 20 * c.level + 2 * st(c).pow : 0), c, 100),
  hits: (c) => on(c, "SC_CLOAKINGEXCEED") ? 5 : 3, area: true },
  SHC_SHADOW_STAB: { ratio: (r, c) => reLevel(r - 100 + 650 * c.level + 5 * st(c).pow, c, 100) },
  SH_CHUL_HO_BATTERING: { ratio: (r, c) => reLevel(r - 100 + 480 + 160 * c.level +
    70 * skill(c, "SH_MYSTICAL_CREATURE_MASTERY") + 5 * st(c).pow, c, 100), area: true },
  SH_CHUL_HO_SONIC_CLAW: { ratio: (r, c) => {
    const mastery = skill(c, "SH_MYSTICAL_CREATURE_MASTERY");
    return reLevel(r - 100 + 1100 + 2200 * c.level + 50 * mastery + 5 * st(c).pow +
      (chulho(c) ? 400 * c.level + 50 * mastery : 0), c, 100);
  }, crits: chulho },
  SH_HOGOGONG_STRIKE: { ratio: (r, c) => {
    const mastery = skill(c, "SH_MYSTICAL_CREATURE_MASTERY");
    return reLevel(r - 100 + 180 + 200 * c.level + 10 * mastery + 5 * st(c).pow +
      (chulho(c) ? 70 + 150 * c.level + 10 * mastery : 0), c, 100);
  }, area: true },
  SH_HOWLING_OF_CHUL_HO: { ratio: (r, c) => {
    const mastery = skill(c, "SH_MYSTICAL_CREATURE_MASTERY");
    return reLevel(r - 100 + 600 + 1050 * c.level + 50 * mastery + 5 * st(c).pow +
      (chulho(c) ? 100 + 100 * c.level + 50 * mastery : 0), c, 100);
  }, area: true },
  SH_HYUN_ROKS_BREEZE: { ratio: (r, c) => {
    const mastery = skill(c, "SH_MYSTICAL_CREATURE_MASTERY");
    return reLevel(r - 100 + 650 + 750 * c.level + 20 * mastery + 5 * st(c).spl +
      (hyunrok(c) ? 100 + 200 * c.level + 20 * mastery : 0), c, 100);
  }, area: true, lasting: true },
  SH_HYUN_ROK_CANNON: { ratio: (r, c) => {
    const mastery = skill(c, "SH_MYSTICAL_CREATURE_MASTERY");
    return reLevel(r - 100 + 1100 + 2050 * c.level + 50 * mastery + 5 * st(c).spl +
      (hyunrok(c) ? 400 * c.level + 25 * mastery : 0), c, 100);
  } },
  SH_HYUN_ROK_SPIRIT_POWER: { ratio: (r, c) => reLevel(r - 100 + 350 + 200 * c.level +
    30 * skill(c, "SH_MYSTICAL_CREATURE_MASTERY") + 5 * st(c).spl, c, 100), area: true },
  SJ_BOOKOFCREATINGSTAR: { ratio: (r) => r, area: true },
  SJ_FALLINGSTAR_ATK: { ratio: (r, c) => lightOf(c, "SC_LIGHTOFSTAR", reLevel(r + 100 * c.level, c, 100)), area: true },
  SJ_FALLINGSTAR_ATK2: { ratio: (r, c) => lightOf(c, "SC_LIGHTOFSTAR", reLevel(r + 100 * c.level, c, 100)),
    area: true },
  SJ_FLASHKICK: { ratio: (r) => r },
  SJ_FULLMOONKICK: { ratio: (r, c) => lightOf(c, "SC_LIGHTOFMOON", reLevel(r + 1000 + 100 * c.level, c, 100)),
    area: true },
  SJ_NEWMOONKICK: { ratio: (r, c) => r + 600 + 100 * c.level, area: true },
  SJ_PROMINENCEKICK: { ratio: (r, c) => r + 50 + 50 * c.level, element: "Fire", hits: () => 2, area: true },
  SJ_SOLARBURST: { ratio: (r, c) => lightOf(c, "SC_LIGHTOFSUN", reLevel(r + 900 + 220 * c.level, c, 100)), area: true },
  SJ_STAREMPEROR: { ratio: (r, c) => r + 700 + 200 * c.level, area: true },
  SKE_ALL_IN_THE_SKY: { ratio: (r, c) => r - 100 + 250 + 1200 * c.level + 5 * st(c).pow,
    hits: (c) => race(c, "demihuman", "demon") ? 3 : 1 },
  SKE_DAWN_BREAK: { ratio: (r, c) => reLevel(r - 100 + 600 + 700 * c.level + 5 * c.level * skill(c, "SKE_SKY_MASTERY") +
    5 * st(c).pow + (on(c, "SC_DAWN_MOON") || on(c, "SC_SKY_ENCHANT") ? 200 * c.level : 0), c, 100), area: true },
  SKE_MIDNIGHT_KICK: { ratio: (r, c) => reLevel(r - 100 + 800 + 1500 * c.level +
    5 * c.level * skill(c, "SKE_SKY_MASTERY") + 5 * st(c).pow +
    (on(c, "SC_MIDNIGHT_MOON") || on(c, "SC_SKY_ENCHANT") ? 950 + 250 * c.level : 0), c, 100), area: true },
  SKE_NOON_BLAST: { ratio: (r, c) => reLevel(r - 100 + 1500 + 1250 * c.level +
    5 * c.level * skill(c, "SKE_SKY_MASTERY") + 5 * st(c).pow, c, 100),
  crits: (c) => on(c, "SC_NOON_SUN") || on(c, "SC_SKY_ENCHANT"), area: true },
  SKE_RISING_MOON: { ratio: (r, c) => reLevel(r - 100 + 700 + 450 * c.level +
    5 * c.level * skill(c, "SKE_SKY_MASTERY") + 5 * st(c).pow, c, 100), area: true },
  SKE_RISING_SUN: { ratio: (r, c) => reLevel(r - 100 + 500 + 600 * c.level +
    5 * c.level * skill(c, "SKE_SKY_MASTERY") + 5 * st(c).pow, c, 100) },
  SKE_SKY_MOON: { ratio: (r, c) => reLevel(r - 100 + 1200 + 450 * c.level +
    9 * c.level * skill(c, "SKE_SKY_MASTERY") + 5 * st(c).pow, c, 100), area: true },
  SKE_SKY_SUN: { ratio: (r, c) => reLevel(r - 100 + 1500 * c.level + 7 * c.level * skill(c, "SKE_SKY_MASTERY") +
    5 * st(c).pow, c, 100), area: true },
  SKE_STAR_BURST: { ratio: (r, c) => reLevel(r - 100 + 500 + 400 * c.level +
    3 * c.level * skill(c, "SKE_SKY_MASTERY") + 5 * st(c).pow, c, 100), area: true },
  SKE_STAR_CANNON: { ratio: (r, c) => reLevel(r - 100 + 150 + 650 * c.level +
    5 * c.level * skill(c, "SKE_SKY_MASTERY") + 5 * st(c).pow, c, 100), area: true },
  // Its target takes it twice: once from the jump and once in the area.
  SKE_STAR_LIGHT_KICK: { ratio: (r, c) => reLevel(r - 100 + 400 + 200 * c.level +
    5 * c.level * skill(c, "SKE_SKY_MASTERY") + 5 * st(c).pow, c, 100), hits: () => 2, area: true },
  SKE_SUNSET_BLAST: { ratio: (r, c) => reLevel(r - 100 + 950 + 400 * c.level +
    5 * c.level * skill(c, "SKE_SKY_MASTERY") + 5 * st(c).pow, c, 100),
  crits: (c) => on(c, "SC_SUNSET_SUN") || on(c, "SC_SKY_ENCHANT"), area: true },
  // 7 stars, each on a random cell within 4 of the caster (5 from level 3, 6 below) and hurting what stands within 2.
  SKE_TWINKLING_GALAXY: { ratio: (r, c) => reLevel(r - 100 + 250 + 600 * c.level +
    3 * c.level * skill(c, "SKE_SKY_MASTERY") + 5 * st(c).pow, c, 100),
  hits: (c) => 7 * 25 / [169, 169, 121, 121, 81][c.level - 1], area: true },
  SL_SMA: { ratio: (r, c) => r - 60 + base(c) },
  SL_STIN: { ratio: (r, c) => c.target.size !== "Small" ? r - 99 : r + 10 * c.level },
  SL_STUN: { ratio: (r, c) => r + 5 * c.level },
  SM_BASH: { ratio: (r, c) => r + 30 * c.level },
  // Assumes the target is in the inner 3x3 circle (the outer ring takes 10% per level).
  SM_MAGNUM: { ratio: (r, c) => r + 20 * c.level, area: true },
  SN_SHARPSHOOTING: { ratio: (r, c) => reLevel(r - 100 + 300 + 300 * c.level, c, 100), area: true },
  SOA_CIRCLE_OF_DIRECTIONS_AND_ELEMENTALS: { ratio: (r, c) => reLevel(r - 100 + 500 + 2000 * c.level +
    15 * c.level * (skill(c, "SOA_TALISMAN_MASTERY") + skill(c, "SOA_SOUL_MASTERY")) + 5 * st(c).spl, c, 100),
  area: true },
  // Assumes every soul sphere Soul Collect gathers: 5 plus 3 per Soul Energy level.
  SOA_EXORCISM_OF_MALICIOUS_SOUL: { ratio: (r, c) => {
    const ratio = r - 100 + 150 * c.level + 2 * skill(c, "SOA_SOUL_MASTERY") + st(c).spl +
      (on(c, "SC_TOTEM_OF_TUTELARY") ? 100 * c.level : 0);
    return reLevel(ratio * souls(c.status.build.skills), c, 100);
  }, area: true },
  SOA_TALISMAN_OF_BLACK_TORTOISE: { ratio: (r, c) => reLevel(r - 100 + 2150 + 1600 * c.level +
    15 * c.level * skill(c, "SOA_TALISMAN_MASTERY") + 5 * st(c).spl +
    (on(c, "SC_T_FIFTH_GOD") ? 150 + 500 * c.level : 0), c, 100), area: true },
  SOA_TALISMAN_OF_BLUE_DRAGON: { ratio: (r, c) => reLevel(r - 100 + 850 + 2250 * c.level +
    15 * c.level * skill(c, "SOA_TALISMAN_MASTERY") + 5 * st(c).spl +
    (on(c, "SC_T_FIFTH_GOD") ? 100 + 700 * c.level : 0), c, 100) },
  SOA_TALISMAN_OF_FOUR_BEARING_GOD: { ratio: (r, c) => reLevel(r - 100 + 50 + 250 * c.level +
    15 * c.level * skill(c, "SOA_TALISMAN_MASTERY") + 5 * st(c).spl, c, 100), hits: (c) =>
    on(c, "SC_T_FIRST_GOD") ? 2 : on(c, "SC_T_SECOND_GOD") ? 3 : on(c, "SC_T_THIRD_GOD") ? 4
      : on(c, "SC_T_FOURTH_GOD") ? 5 : on(c, "SC_T_FIFTH_GOD") ? 7 : 1, area: true },
  SOA_TALISMAN_OF_RED_PHOENIX: { ratio: (r, c) => reLevel(r - 100 + 1400 + 1450 * c.level +
    15 * c.level * skill(c, "SOA_TALISMAN_MASTERY") + 5 * st(c).spl +
    (on(c, "SC_T_FIFTH_GOD") ? 200 + 400 * c.level : 0), c, 100), area: true },
  SOA_TALISMAN_OF_SOUL_STEALING: { ratio: (r, c) => reLevel(r - 100 + 500 + 1250 * c.level +
    7 * c.level * (skill(c, "SOA_TALISMAN_MASTERY") + skill(c, "SOA_SOUL_MASTERY")) + 3 * st(c).spl, c, 100) },
  SOA_TALISMAN_OF_WHITE_TIGER: { ratio: (r, c) => reLevel(r - 100 + 400 + 1000 * c.level +
    15 * c.level * skill(c, "SOA_TALISMAN_MASTERY") + 5 * st(c).spl + (on(c, "SC_T_FIFTH_GOD") ? 400 * c.level : 0),
  c, 100), area: true },
  // Its cloud raises Poison damage by 5% a level (SC_CLOUD_POISON).
  SO_CLOUD_KILL: { ratio: (r, c) => {
    let ratio = reLevel(r - 100 + 40 * c.level + 3 * st(c).int, c, 100);
    if (on(c, "SC_CURSED_SOIL_OPTION")) ratio += job(c);
    if (on(c, "SC_DEEP_POISONING_OPTION")) ratio = pct(ratio, 1500);
    return pct(ratio, 5 * c.level);
  }, lasting: true, area: true },
  SO_DIAMONDDUST: { ratio: (r, c) => reLevel(r - 100 + 2 * st(c).int + 300 * skill(c, "SA_FROSTWEAPON") +
    st(c).int * c.level, c, 100) + (on(c, "SC_COOLER_OPTION") ? 5 * job(c) : 0), area: true },
  SO_EARTHGRAVE: { ratio: (r, c) => reLevel(r - 100 + 2 * st(c).int + 300 * skill(c, "SA_SEISMICWEAPON") +
    st(c).int * c.level, c, 100) + (on(c, "SC_CURSED_SOIL_OPTION") ? 5 * job(c) : 0), area: true },
  SO_ELECTRICWALK: { ratio: (r, c) =>
    reLevel(r - 100 + 60 * c.level, c, 100) + (on(c, "SC_BLAST_OPTION") ? Math.trunc(job(c) / 2) : 0), area: true },
  SO_FIREWALK: { ratio: (r, c) =>
    reLevel(r - 100 + 60 * c.level, c, 100) + (on(c, "SC_HEATER_OPTION") ? Math.trunc(job(c) / 2) : 0), area: true },
  SO_POISON_BUSTER: { ratio: (r, c) => reLevel(r - 100 + 1000 + 300 * c.level + st(c).int, c, 100) +
    (on(c, "SC_CURSED_SOIL_OPTION") ? 5 * job(c) : 0), area: true },
  SO_PSYCHIC_WAVE: { ratio: (r, c) => reLevel(r - 100 + 70 * c.level + 3 * st(c).int, c, 100) +
    (["SC_HEATER_OPTION", "SC_COOLER_OPTION", "SC_BLAST_OPTION", "SC_CURSED_SOIL_OPTION"].some((sc) => on(c, sc)) ? 20
      : 0), hits: (c) => weapon(c, "Staff", "2hStaff", "Book") ? 2 : 1, lasting: true, area: true },
  SO_VARETYR_SPEAR: { ratio: (r, c) => reLevel(r - 100 + Math.trunc((2 * st(c).int +
    150 * (skill(c, "SO_STRIKING") + skill(c, "SA_LIGHTNINGLOADER")) + Math.trunc(st(c).int * c.level / 2)) / 3), c,
  100) + (on(c, "SC_BLAST_OPTION") ? 5 * job(c) : 0), area: true },
  SP_CURSEEXPLOSION: { ratio: (r, c) => reLevel(r - 100 + 400 + 100 * c.level, c, 100), area: true },
  SP_SHA: { ratio: (r, c) => r - 100 + 5 * c.level, area: true },
  SP_SPA: { ratio: (r, c) => reLevel(r + 400 + 250 * c.level, c, 100) },
  SP_SWHOO: { ratio: (r, c) => reLevel(r + 1000 + 200 * c.level, c, 100), area: true },
  SR_DRAGONCOMBO: { ratio: (r, c) => reLevel(r + 100 + 80 * c.level, c, 100) },
  SR_EARTHSHAKER: { ratio: (r, c) => reLevel(r - 100 + 400 * c.level, c, 100) + 2 * st(c).str, area: true },
  SR_FALLENEMPIRE: { ratio: (r, c) => reLevel(r + 300 * c.level, c, 150) },
  // Assumes no Fallen Empire combo and full HP and SP.
  SR_GATEOFHELL: { ratio: (r, c) => {
    const ratio = reLevel(r - 100 + 500 * c.level, c, 100);
    return on(c, "SC_GT_REVITALIZE") ? pct(ratio, 30) : ratio;
  }, flat: (c) => c.status.maxSp * (1 + Math.trunc(c.level * 2 / 10)) + 10 * base(c) },
  SR_GENTLETOUCH_QUIET: { ratio: (r, c) => reLevel(r - 100 + 100 * c.level + st(c).dex, c, 100) },
  SR_HOWLINGOFLION: { ratio: (r, c) => reLevel(r - 100 + 500 * c.level, c, 100), area: true },
  // Assumes the target isn't knocked into a wall.
  SR_KNUCKLEARROW: { ratio: (r, c) => {
    const ratio = reLevel(r + 400 + (c.target.boss ? 200 : 100) * c.level, c, 100);
    return on(c, "SC_GT_CHANGE") ? pct(ratio, 30) : ratio;
  } },
  SR_RAMPAGEBLASTER: { ratio: (r, c) => {
    const ratio = reLevel(r + 900 + 350 * c.level, c, 150);
    return on(c, "SC_GT_CHANGE") ? pct(ratio, 30) : ratio;
  }, area: true },
  SR_RIDEINLIGHTNING: { ratio: (r, c) =>
    reLevel(r - 100 + 40 * c.level + (weapon(c, "Knuckle") ? 50 * c.level : 0), c, 100),
  hits: (c) => Math.max(1, c.level), area: true },
  SR_SKYNETBLOW: { ratio: (r, c) => reLevel(r - 100 + 200 * c.level + Math.trunc(st(c).agi / 6), c, 100), area: true },
  // Assumes no Fallen Empire combo.
  SR_TIGERCANNON: { ratio: (r, c) => {
    const hp = Math.trunc(c.status.maxHp * (10 + 2 * c.level) / 100);
    const sp = Math.trunc(c.status.maxSp * (5 + c.level) / 100);
    const ratio = reLevel(r - 100 + Math.trunc((hp + sp) / 4), c, 100);
    return on(c, "SC_GT_REVITALIZE") ? pct(ratio, 30) : ratio;
  }, flat: (c) => 240 * c.level + 40 * c.target.level, area: true },
  SR_WINDMILL: { ratio: (r, c) => reLevel(r - 100 + base(c) + st(c).dex, c, 100), area: true },
  SS_ANKOKURYUUAKUMU: { ratio: (r, c) => reLevel(r - 100 + 15500 * c.level + 5 * st(c).spl, c, 100), area: true },
  SS_ANTENPOU: { ratio: (r, c) => reLevel(r - 100 + 450 + 950 * c.level + 5 * st(c).spl, c, 100), area: true },
  SS_FUUMAKOUCHIKU: { ratio: (r, c) => reLevel(r - 100 + 900 + 1750 * c.level +
    100 * c.level * skill(c, "SS_FUUMASHOUAKU") + 5 * st(c).pow, c, 100), element: "Arrow", area: true },
  SS_FUUMASHOUAKU: { ratio: (r, c) => reLevel(r - 100 + 850 + 350 * c.level +
    5 * c.level * skill(c, "SS_FUUMAKOUCHIKU") + 5 * st(c).pow, c, 100), element: "Arrow", area: true, lasting: true },
  SS_HITOUAKUMU: { ratio: (r, c) => reLevel(r - 100 + 18000 + 5 * st(c).pow, c, 100), area: true },
  SS_KAGEAKUMU: { ratio: (r, c) => reLevel(r - 100 + 18000 + 5 * st(c).pow, c, 100), area: true },
  SS_KAGEGARI: { ratio: (r, c) => reLevel(r - 100 + 600 + 900 * c.level + 5 * c.level * skill(c, "SS_KAGEGISSEN") +
    5 * st(c).pow, c, 100), area: true },
  SS_KAGEGISSEN: { ratio: (r, c) => reLevel(r - 100 + 1500 + 950 * c.level +
    150 * c.level * skill(c, "SS_KAGENOMAI") + 5 * st(c).pow, c, 100), area: true },
  SS_KAGENOMAI: { ratio: (r, c) => reLevel(r - 100 + 750 + 900 * c.level + 70 * c.level * skill(c, "SS_KAGEGARI") +
    5 * st(c).pow, c, 100), area: true },
  SS_KINRYUUHOU: { ratio: (r, c) => reLevel(r - 100 + 800 + 1500 * c.level + 15 * c.level * skill(c, "SS_ANTENPOU") +
    5 * st(c).spl + (on(c, "SC_GROUND_CHARM_POWER") ? 5500 : 0), c, 100), area: true },
  SS_KUNAIKAITEN: { ratio: (r, c) => reLevel(r - 100 + 950 + 1050 * c.level +
    100 * c.level * skill(c, "SS_KUNAIWAIKYOKU") + 5 * st(c).pow, c, 100), area: true, lasting: true },
  SS_KUNAIKUSSETSU: { ratio: (r, c) => reLevel(r - 100 + 250 + 420 * c.level +
    10 * c.level * skill(c, "SS_KUNAIKAITEN") + 5 * st(c).pow, c, 100), area: true },
  SS_KUNAIWAIKYOKU: { ratio: (r, c) => reLevel(r - 100 + 300 + 600 * c.level +
    10 * c.level * skill(c, "SS_KUNAIKUSSETSU") + 5 * st(c).pow, c, 100), area: true },
  SS_RAIDENPOU: { ratio: (r, c) => reLevel(r - 100 + 600 + 1100 * c.level + 70 * c.level * skill(c, "SS_ANTENPOU") +
    5 * st(c).spl + (on(c, "SC_WIND_CHARM_POWER") ? 8500 : 0), c, 100), area: true },
  SS_REIKETSUHOU: { ratio: (r, c) => reLevel(r - 100 + 450 + 950 * c.level + 40 * c.level * skill(c, "SS_ANTENPOU") +
    5 * st(c).spl + (on(c, "SC_WATER_CHARM_POWER") ? 7000 : 0), c, 100), area: true },
  SS_SEKIENHOU: { ratio: (r, c) => reLevel(r - 100 + 600 + 1100 * c.level + 70 * c.level * skill(c, "SS_ANTENPOU") +
    5 * st(c).spl + (on(c, "SC_FIRE_CHARM_POWER") ? 8500 : 0), c, 100), area: true },
  SS_SHIMIRU: { ratio: (r, c) => reLevel(r - 100 + 700 * c.level + 5 * st(c).con, c, 100), area: true },
  SS_TOKEDASU: { ratio: (r, c) => reLevel(r - 100 + 700 * c.level + 5 * st(c).con, c, 100), area: true },
  SU_BITE: { ratio: (r) => r + 100 },
  // Its meteors, 3 at level 1 and 7 at level 5, land close enough to all hit the target.
  SU_CN_METEOR: { ratio: catnipMeteor, hits: (c) => c.level + 2, area: true },
  SU_LUNATICCARROTBEAT: { ratio: carrotBeat, area: true },
  SU_LUNATICCARROTBEAT2: { ratio: carrotBeat, area: true },
  SU_PICKYPECK: { ratio: pickyPeck },
  SU_PICKYPECK_DOUBLE_ATK: { ratio: pickyPeck },
  SU_SCAROFTAROU: { ratio: (r, c) => spiritOfLife(c, r - 100 + 100 * c.level) },
  SU_SCRATCH: { ratio: (r, c) => r - 50 + 50 * c.level, area: true },
  SU_SVG_SPIRIT: { ratio: (r, c) => spiritOfLife(c, r + 150 + 150 * c.level) },
  SU_SV_STEMSPEAR: { ratio: (r) => r + 600 },
  // Envenom's ATK, which the game adds as mastery ATK before the ratio.
  TF_POISON: { ratio: (r) => r, mastery: (c) => 15 * c.level },
  TF_SPRINKLESAND: { ratio: (r) => r + 30 },
  TK_COUNTER: { ratio: (r, c) => r + 90 + 30 * c.level, flat: tkRun },
  TK_DOWNKICK: { ratio: (r, c) => r + 60 + 20 * c.level, flat: tkRun },
  // Assumes a plain kick, not from Tumbling or a run.
  TK_JUMPKICK: { ratio: (r, c) => r - 70 + 10 * c.level },
  TK_STORMKICK: { ratio: (r, c) => r + 60 + 20 * c.level, flat: tkRun, area: true },
  TK_TURNKICK: { ratio: (r, c) => r + 90 + 30 * c.level, flat: tkRun, area: true },
  TR_METALIC_FURY: { ratio: (r, c) => reLevel(r - 100 + 3850 * c.level, c, 100), element: "Arrow", area: true },
  TR_RHYTHMICAL_WAVE: { ratio: (r, c) => reLevel(r - 100 + 250 + 3650 * c.level + 25 * skill(c, "TR_STAGE_MANNER") +
    5 * st(c).spl + (on(c, "SC_MYSTIC_SYMPHONY") ? 200 + 1000 * c.level : 0), c, 100), element: "Arrow",
    area: true },
  TR_RHYTHMSHOOTING: { ratio: (r, c) => symphony(c, reLevel(r - 100 + 550 + 950 * c.level +
    (skill(c, "TR_STAGE_MANNER") > 0 ? 5 * st(c).con : 0), c, 100)) },
  // The seed it leaves blooms half a second later.
  TR_ROSEBLOSSOM: { ratio: (r, c) => symphony(c, reLevel(r - 100 + 200 + 2000 * c.level +
    (skill(c, "TR_STAGE_MANNER") > 0 ? 3 * st(c).con : 0), c, 100)), second: roseBloom },
  TR_ROSEBLOSSOM_ATK: roseBloom,
  TR_SOUNDBLEND: { ratio: (r, c) => symphony(c, reLevel(r - 100 + 120 * c.level + 5 * st(c).spl, c, 100)),
    element: "Arrow" },
  WH_CRESCIVE_BOLT: { ratio: (r, c) => {
    let ratio = reLevel(r - 100 + 500 + 1300 * c.level + 5 * st(c).con, c, 100);
    // Each shot makes the next 20% stronger, up to three times. Assumes the third shot or later.
    ratio = pct(ratio, 20 * (on(c, "SC_CRESCIVEBOLT") ? val(c, "SC_CRESCIVEBOLT") : 3));
    if (on(c, "SC_CALAMITYGALE")) {
      ratio = pct(ratio, 20);
      if (race(c, "brute", "fish")) ratio = pct(ratio, 50);
    }
    return ratio;
  } },
  WH_DEEPBLINDTRAP: trap,
  WH_FLAMETRAP: trap,
  WH_GALESTORM: { ratio: (r, c) => {
    const ratio = reLevel(r - 100 + 1350 * c.level + 10 * st(c).con, c, 100);
    return on(c, "SC_CALAMITYGALE") && race(c, "brute", "fish") ? pct(ratio, 50) : ratio;
  }, crits: (c) => on(c, "SC_CALAMITYGALE"), area: true },
  WH_HAWKBOOMERANG: { ratio: (r, c) => {
    let ratio = r - 100 + 600 * c.level + 10 * st(c).con;
    ratio += Math.trunc(ratio * skill(c, "WH_NATUREFRIENDLY") / 10);
    if (race(c, "brute", "fish")) ratio = pct(ratio, 50);
    return reLevel(ratio, c, 100);
  } },
  WH_HAWKRUSH: { ratio: (r, c) => {
    const ratio = r - 100 + 500 * c.level + 5 * st(c).con;
    return reLevel(ratio + Math.trunc(ratio * skill(c, "WH_NATUREFRIENDLY") / 10), c, 100);
  } },
  WH_SOLIDTRAP: trap,
  WH_SWIFTTRAP: trap,
  WH_WILD_WALK: { ratio: (r, c) => {
    let ratio = r - 100 + 1800 + 2800 * c.level + 5 * st(c).con;
    ratio += Math.trunc(ratio * skill(c, "WH_NATUREFRIENDLY") / 10);
    ratio += Math.trunc(ratio * skill(c, "HT_STEELCROW") / 10);
    return reLevel(ratio, c, 100);
  } },
  // The first strike; each further jump adds 100.
  WL_CHAINLIGHTNING_ATK: { ratio: (r, c) => reLevel(r + 400 + 100 * c.level, c, 100) },
  WL_COMET: { ratio: (r, c) => reLevel(r - 100 + 2500 + 700 * c.level, c, 100), area: true },
  WL_CRIMSONROCK: { ratio: (r, c) => reLevel(r - 100 + 700 + 600 * c.level, c, 100), area: true },
  WL_DRAINLIFE: { ratio: (r, c) => reLevel(r - 100 + 200 * c.level + st(c).int, c, 100) },
  WL_EARTHSTRAIN: { ratio: (r, c) => reLevel(r - 100 + 1000 + 600 * c.level, c, 100), area: true },
  WL_FROSTMISTY: { ratio: (r, c) => reLevel(r - 100 + 200 + 100 * c.level, c, 100), area: true },
  WL_HELLINFERNO: { ratio: (r, c) => reLevel(r - 100 + 400 * c.level, c, 100), area: true,
    second: { ratio: (r, c) => reLevel(r - 100 + 600 * c.level, c, 100), element: "Dark", hits: () => -3 } },
  WL_JACKFROST: { ratio: (r, c) => reLevel(r - 100 + 1000 + 300 * c.level, c, 100), area: true },
  WL_SOULEXPANSION: { ratio: (r, c) => reLevel(r - 100 + 1000 + 200 * c.level + st(c).int, c, 100), area: true },
  WL_SUMMON_ATK_FIRE: summonBall,
  WL_SUMMON_ATK_GROUND: summonBall,
  WL_SUMMON_ATK_WATER: summonBall,
  WL_SUMMON_ATK_WIND: summonBall,
  WL_TETRAVORTEX_FIRE: tetraVortex,
  WL_TETRAVORTEX_GROUND: tetraVortex,
  WL_TETRAVORTEX_WATER: tetraVortex,
  WL_TETRAVORTEX_WIND: tetraVortex,
  // Assumes no partner nearby (one doubles it).
  WM_GREAT_ECHO: { ratio: (r, c) => reLevel(r - 100 + 250 + 500 * c.level + 50 * skill(c, "WM_LESSON"), c, 100),
    area: true },
  WM_METALICSOUND: { ratio: (r, c) => reLevel(r - 100 + 120 * c.level + 60 * skill(c, "WM_LESSON"), c, 100) },
  WM_REVERBERATION: { ratio: (r, c) => reLevel(r - 100 + 700 + 300 * c.level, c, 100), element: "Arrow", area: true },
  WM_SEVERE_RAINSTORM_MELEE: { ratio: (r, c) =>
    reLevel(r - 100 + 100 * c.level + Math.trunc(st(c).dex / 300) + Math.trunc(st(c).agi / 200), c, 100), area: true },
  WS_CARTTERMINATION: { ratio: (r, c) => r + Math.trunc(cart(c) / Math.max(1, 10 * (16 - c.level))) - 100 },
  WZ_EARTHSPIKE: { ratio: (r, c) => on(c, "SC_EARTH_CARE_OPTION") ? pct(r + 100, 800) : r + 100 },
  // MATK the game adds before the ratio; players' hits are shown as one.
  WZ_FIREPILLAR: { ratio: (r, c) => r - 60 + 20 * c.level, hits: (c) => -(c.level + 2),
    constant: (c) => 100 + 50 * c.level, area: true },
  WZ_FROSTNOVA: { ratio: (r, c) => r + 10 * c.level, area: true },
  WZ_HEAVENDRIVE: { ratio: (r) => r + 25, area: true },
  WZ_JUPITEL: { ratio: (r) => r },
  // One meteor every interval; each covers the target wherever in the area it lands.
  WZ_METEOR: { ratio: (r) => r + 25, lasting: true, area: true },
  WZ_SIGHTBLASTER: { ratio: (r) => r + 500 },
  WZ_SIGHTRASHER: { ratio: (r, c) => r + 20 * c.level, area: true },
  // Assumes the target stays unfrozen: ice takes less from Water.
  WZ_STORMGUST: { ratio: (r, c) => r - 30 + 50 * c.level, lasting: true, area: true },
  WZ_VERMILION: { ratio: (r, c) => r + 300 + 100 * c.level, area: true },
  WZ_WATERBALL: { ratio: (r, c) => r + 30 * c.level },
};

export const SKILLS: Record<string, SkillModel> =
  Object.fromEntries(Object.entries(MODELS).map(([name, model]) => [name, { name, ...model }]));

export function skillModel(name: string): SkillModel {
  const model = SKILLS[name];
  if (!model) throw new Error(`No damage model for skill ${name}`);
  return model;
}
