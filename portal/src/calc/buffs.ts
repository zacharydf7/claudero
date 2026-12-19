// The buffs a character keeps on itself while it farms: the benchmarks and the build check count them, because
// players fight with them up. status.ts and battle.ts read their levels by SC_ name, as the game does.

import type { Game } from "./game.ts";
import { type Build, weaponType } from "./status.ts";

/**
 * The buffs counted, as skill, SC_ name and the first level that lasts long enough (1 if left out). Of a group, which
 * can't be up together, a character uses the first it has learned. A buff counts when its caster can keep it up alone:
 * it lasts at least 30 seconds and as long as its cooldown, and needs no low HP, partner, rare catalyst or special map
 * or day. That leaves out Magnum Break's fire ATK, Madness Canceller, Unlimit, Heat Barrel, Platinum Alter (holy
 * bullets), runes and the Star Gladiator's Comforts (a felt map) and Fusion (a spirit link), as well as Anger, which
 * works on three kinds of monster picked for good. Enchant Deadly Poison counts by the owner's decision, though its
 * Poison Bottle only drops so far (#198). Also left out: One-Hand Quicken and Full Adrenaline Rush (a spirit link),
 * Striking, which drains SP every second, Fortune's Kiss, which replaces Humming and only helps critical hits, Enchant
 * Blade and Fear Breeze's extra hits, which only add to plain attacks, and the time and SP that recasting takes.
 */
const SELF_BUFFS: Array<Array<[skill: string, sc: string, from?: number]>> = [
  [["KN_TWOHANDQUICKEN", "SC_TWOHANDQUICKEN"]],
  [["CR_SPEARQUICKEN", "SC_SPEARQUICKEN"]],
  [["LK_AURABLADE", "SC_AURABLADE"]],
  [["LK_CONCENTRATION", "SC_CONCENTRATION", 2]],
  [["LG_INSPIRATION", "SC_INSPIRATION", 5]],
  [["AC_CONCENTRATION", "SC_CONCENTRATE"]],
  [["SN_SIGHT", "SC_TRUESIGHT"]],
  [["RA_FEARBREEZE", "SC_FEARBREEZE"]],
  [["BA_POEMBRAGI", "SC_POEMBRAGI"], ["BA_ASSASSINCROSS", "SC_ASSNCROS"]],
  [["DC_HUMMING", "SC_HUMMING"]],
  [["MI_RUSH_WINDMILL", "SC_RUSHWINDMILL"], ["WA_SWING_DANCE", "SC_SWINGDANCE"],
    ["WA_MOONLIT_SERENADE", "SC_MOONLITSERENADE"]],
  [["AL_BLESSING", "SC_BLESSING"]],
  [["AL_INCAGI", "SC_INCREASEAGI"]],
  [["PR_IMPOSITIO", "SC_IMPOSITIO"]],
  [["PR_GLORIA", "SC_GLORIA", 5]],
  [["AB_EXPIATIO", "SC_EXPIATIO"]],
  [["MO_EXPLOSIONSPIRITS", "SC_EXPLOSIONSPIRITS"]],
  [["SR_GENTLETOUCH_CHANGE", "SC_GT_CHANGE"]],
  [["SR_GENTLETOUCH_ENERGYGAIN", "SC_GT_ENERGYGAIN"]],
  [["MC_LOUD", "SC_LOUD"]],
  [["BS_ADRENALINE", "SC_ADRENALINE"]],
  [["BS_WEAPONPERFECT", "SC_WEAPONPERFECTION", 3]],
  [["BS_MAXIMIZE", "SC_MAXIMIZEPOWER"]],
  [["WS_OVERTHRUSTMAX", "SC_MAXOVERTHRUST"], ["BS_OVERTHRUST", "SC_OVERTHRUST", 2]],
  [["GN_CARTBOOST", "SC_GN_CARTBOOST"]],
  [["ASC_EDP", "SC_EDP"]],
  [["HW_MAGICPOWER", "SC_MAGICPOWER"]],
  [["WL_RECOGNIZEDSPELL", "SC_RECOGNIZEDSPELL"]],
  [["NJ_NEN", "SC_NEN"]],
  [["KO_IZAYOI", "SC_IZAYOI", 3]],
  [["GS_INCREASING", "SC_INCREASING"]],
  [["GS_GATLINGFEVER", "SC_GATLINGFEVER"]],
  [["SJ_LIGHTOFMOON", "SC_LIGHTOFMOON", 2], ["SJ_UNIVERSESTANCE", "SC_UNIVERSESTANCE"], ["SJ_SUNSTANCE", "SC_SUNSTANCE"],
    ["SJ_STARSTANCE", "SC_STARSTANCE"]],
  [["SP_SOULFAIRY", "SC_SOULFAIRY"], ["SP_SOULFALCON", "SC_SOULFALCON"]],
];

/** Every buff the build's character can keep on itself, at the level it has learned. */
export function selfBuffs(game: Game, build: Build): Array<{ skill: string; sc: string; level: number }> {
  const type = weaponType(game, build);
  const usable = ([skill, , from = 1]: [string, string, number?]) => {
    const weapons = game.skill(skill).weapons;
    return (build.skills[skill] ?? 0) >= from && (!weapons?.length || weapons.includes(type));
  };
  return SELF_BUFFS.flatMap((group) => {
    const [skill, sc] = group.find(usable) ?? [];
    return skill && sc ? [{ skill, sc, level: build.skills[skill] }] : [];
  });
}

/** The build with its self-buffs up, and the spheres of Summon Spirit Sphere or the 10 coins of Flip the Coin. */
export function withSelfBuffs(game: Game, build: Build): Build {
  return { ...build, buffs: Object.fromEntries(selfBuffs(game, build).map(({ sc, level }) => [sc, level])),
    spheres: build.skills.GS_GLITTERING ? 10 : build.skills.MO_CALLSPIRITS ?? 0 };
}
