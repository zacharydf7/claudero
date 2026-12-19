// The cases bench.ts measures on the test server: physical and magic damage, crits, skills, DEF and MDEF, card-style
// bonuses and renewal's level scaling past 99, each against one of the training dummies (Formless, Neutral, Medium,
// Boss class; DUMMY_10 has no DEF or MDEF, DUMMY_50 has 50 and DUMMY_100 has 90).

import type { Build, Stats } from "../calc/status.ts";

export type BenchCase = {
  name: string;
  build: Build;
  monster: number;
  /** The skill to use, or none for plain attacks. */
  skill?: string;
  level?: number;
  /** A bonus script the character gets for the case, as bonus_script gives it. */
  bonus?: string;
  actions: number;
  /** Milliseconds from an action to reading its damage: long enough for cast time, delays and cooldowns to pass. */
  wait: number;
  /** Milliseconds more before the next action, for a case whose wait is too short for the skill's cooldown. */
  rest?: number;
  /** Spirit spheres the character holds for each action, for a case without `buffed`, which counts its own. */
  spheres?: number;
  /** Whether the character casts every self-buff it has learned (buffs.ts) before the first action. */
  buffed?: boolean;
};

const DUMMY_10 = 2408;
const DUMMY_50 = 2409;
const DUMMY_100 = 2410;

function stats(values: Partial<Stats>): Stats {
  return { str: 1, agi: 1, vit: 1, int: 1, dex: 1, luk: 1, pow: 0, sta: 0, wis: 0, spl: 0, con: 0, crt: 0, ...values };
}

/**
 * The server keeps a second class's skills only once 9 Novice and 49 first-class skill points are spent, and a third
 * class's once 49 more are (pc_calc_skilltree_normalize_job), so the builds fill up with skills that add no damage.
 */
const SWORDMAN_FILLER = { NV_BASIC: 9, SM_RECOVERY: 10, SM_PROVOKE: 10, SM_ENDURE: 10 };

const knight: Build = {
  job: 7, baseLevel: 70, jobLevel: 50, trained: 1, stats: stats({ str: 80, agi: 40, vit: 40, dex: 50 }),
  skills: { ...SWORDMAN_FILLER, SM_TWOHAND: 10, KN_BOWLINGBASH: 10 },
  equipment: [{ slot: "EQI_HAND_R", item: 1163, refine: 7 }],
};

const hunter: Build = {
  job: 11, baseLevel: 70, jobLevel: 50, trained: 1, stats: stats({ str: 30, agi: 50, vit: 20, dex: 90, luk: 20 }),
  skills: { AC_OWL: 10, AC_DOUBLE: 10 },
  equipment: [{ slot: "EQI_HAND_R", item: 1704, refine: 4 }, { slot: "EQI_AMMO", item: 1750 }],
};

const wizard: Build = {
  job: 9, baseLevel: 70, jobLevel: 50, trained: 1, stats: stats({ vit: 20, int: 90, dex: 70, luk: 10 }),
  skills: { MG_FIREBOLT: 10 },
  equipment: [{ slot: "EQI_HAND_R", item: 1610, refine: 5 }],
};

const assassin: Build = {
  job: 12, baseLevel: 70, jobLevel: 50, trained: 1, stats: stats({ str: 70, agi: 80, vit: 20, dex: 40, luk: 30 }),
  skills: { NV_BASIC: 9, TF_STEAL: 10, TF_HIDING: 10, TF_POISON: 10, TF_DETOXIFY: 1, AS_CLOAKING: 10, AS_KATAR: 10,
    AS_SONICBLOW: 10 },
  equipment: [{ slot: "EQI_HAND_R", item: 1250, refine: 7 }],
};

const runeKnight: Build = {
  job: 4054, baseLevel: 120, jobLevel: 50, trained: 1, stats: stats({ str: 120, agi: 60, vit: 60, dex: 80, luk: 20 }),
  skills: { ...SWORDMAN_FILLER, SM_BASH: 10, SM_MAGNUM: 10, KN_SPEARMASTERY: 10, KN_PIERCE: 10, KN_SPEARSTAB: 10,
    KN_BRANDISHSPEAR: 10, KN_RIDING: 1, KN_SPEARBOOMERANG: 5, KN_AUTOCOUNTER: 5, RK_DRAGONTRAINING: 1,
    RK_HUNDREDSPEAR: 10 },
  equipment: [{ slot: "EQI_HAND_R", item: 1410, refine: 7 }],
};

const warlock: Build = {
  job: 4055, baseLevel: 120, jobLevel: 50, trained: 1, stats: stats({ vit: 40, int: 120, dex: 90, luk: 20 }),
  skills: { NV_BASIC: 9, MG_SRECOVERY: 10, MG_SIGHT: 1, MG_NAPALMBEAT: 10, MG_SOULSTRIKE: 10, MG_COLDBOLT: 10,
    MG_FROSTDIVER: 10, WZ_ESTIMATION: 1, WZ_ICEWALL: 10, WZ_SIGHTRASHER: 10, WZ_FIREPILLAR: 10, WZ_EARTHSPIKE: 5,
    WZ_HEAVENDRIVE: 5, WZ_QUAGMIRE: 5, WZ_FROSTNOVA: 10, WL_SOULEXPANSION: 5 },
  equipment: [{ slot: "EQI_HAND_R", item: 1610, refine: 7 }],
};

const assassinCross: Build = {
  job: 4013, baseLevel: 99, jobLevel: 70, trained: 1, stats: stats({ str: 90, agi: 40, vit: 20, int: 60, dex: 60 }),
  skills: { NV_BASIC: 9, TF_STEAL: 10, TF_HIDING: 10, TF_POISON: 10, TF_DETOXIFY: 1, TF_DOUBLE: 10, AS_CLOAKING: 10,
    AS_KATAR: 10, AS_SONICBLOW: 10, AS_ENCHANTPOISON: 10, AS_VENOMDUST: 10, ASC_BREAKER: 10 },
  equipment: [{ slot: "EQI_HAND_R", item: 1250, refine: 7 }],
};

// DEX 1, so without Unbound Spirit its Throw Spirit Sphere takes about a second to cast.
const champion: Build = {
  job: 4016, baseLevel: 99, jobLevel: 70, trained: 1, stats: stats({ str: 90, agi: 60, vit: 40, int: 30 }),
  skills: { NV_BASIC: 9, AL_DP: 10, AL_DEMONBANE: 10, AL_HEAL: 10, AL_BLESSING: 10, AL_INCAGI: 10, MO_IRONHAND: 10,
    MO_CALLSPIRITS: 5, MO_DODGE: 10, MO_FINGEROFFENSIVE: 5 },
  equipment: [{ slot: "EQI_HAND_R", item: 1801, refine: 7 }],
};

const lordKnight: Build = {
  job: 4008, baseLevel: 99, jobLevel: 70, trained: 1, stats: stats({ str: 90, agi: 40, vit: 40, dex: 50 }),
  skills: { ...SWORDMAN_FILLER, SM_TWOHAND: 10, SM_MAGNUM: 5, KN_BOWLINGBASH: 10, KN_TWOHANDQUICKEN: 10,
    KN_SPEARMASTERY: 10, KN_RIDING: 1, KN_CAVALIERMASTERY: 5, LK_AURABLADE: 5, LK_CONCENTRATION: 5 },
  equipment: [{ slot: "EQI_HAND_R", item: 1163, refine: 7 }],
};

const blacksmith: Build = {
  job: 10, baseLevel: 80, jobLevel: 50, trained: 1, stats: stats({ str: 80, agi: 30, vit: 40, dex: 50 }),
  skills: { NV_BASIC: 9, MC_INCCARRY: 10, MC_DISCOUNT: 10, MC_OVERCHARGE: 10, MC_PUSHCART: 10, MC_VENDING: 10,
    MC_MAMMONITE: 10, MC_LOUD: 1, BS_HAMMERFALL: 5, BS_WEAPONRESEARCH: 10, BS_ADRENALINE: 5,
    BS_WEAPONPERFECT: 5, BS_OVERTHRUST: 5, BS_MAXIMIZE: 5 },
  equipment: [{ slot: "EQI_HAND_R", item: 1360, refine: 7 }],
};

const taekwon: Build = {
  job: 4046, baseLevel: 70, jobLevel: 50, stats: stats({ str: 80, agi: 50, vit: 20, dex: 50 }),
  skills: { NV_BASIC: 9, TK_POWER: 5, TK_JUMPKICK: 7 }, equipment: [],
};

const sura: Build = {
  job: 4070, baseLevel: 120, jobLevel: 50, trained: 1, stats: stats({ str: 110, agi: 70, vit: 50, int: 40, dex: 70 }),
  skills: { NV_BASIC: 9, AL_DP: 10, AL_DEMONBANE: 10, AL_HEAL: 10, AL_BLESSING: 10, AL_INCAGI: 10, MO_IRONHAND: 10,
    MO_CALLSPIRITS: 5, MO_DODGE: 10, MO_TRIPLEATTACK: 10, MO_INVESTIGATE: 5, MO_STEELBODY: 5, MO_BLADESTOP: 5,
    SR_GENTLETOUCH_ENERGYGAIN: 5, SR_GENTLETOUCH_CHANGE: 5, SR_DRAGONCOMBO: 10 },
  equipment: [{ slot: "EQI_HAND_R", item: 1811, refine: 7 }],
};

export const CASES: BenchCase[] = [
  { name: "knight-attack", build: knight, monster: DUMMY_10, actions: 25, wait: 1200 },
  { name: "knight-def", build: knight, monster: DUMMY_100, actions: 25, wait: 1200 },
  { name: "knight-crit", build: knight, monster: DUMMY_10, bonus: "bonus bCritical,100;", actions: 25, wait: 1200 },
  { name: "knight-bowlingbash", build: knight, monster: DUMMY_50, skill: "KN_BOWLINGBASH", level: 10, actions: 25,
    wait: 2000 },
  { name: "hunter-attack", build: hunter, monster: DUMMY_10, actions: 25, wait: 1200 },
  { name: "hunter-doublestrafe", build: hunter, monster: DUMMY_50, skill: "AC_DOUBLE", level: 10,
    bonus: "bonus2 bAddRace,RC_Formless,20; bonus bLongAtkRate,10;", actions: 25, wait: 1500 },
  { name: "wizard-firebolt", build: wizard, monster: DUMMY_10, skill: "MG_FIREBOLT", level: 10, actions: 25,
    wait: 5000 },
  { name: "wizard-mdef", build: wizard, monster: DUMMY_100, skill: "MG_FIREBOLT", level: 10,
    bonus: "bonus2 bMagicAddRace,RC_Formless,15; bonus bMatkRate,10;", actions: 25, wait: 5000 },
  { name: "assassin-katar", build: assassin, monster: DUMMY_10, actions: 40, wait: 1200 },
  { name: "assassin-sonicblow", build: assassin, monster: DUMMY_50, skill: "AS_SONICBLOW", level: 10, actions: 25,
    wait: 2500 },
  { name: "runeknight-hundredspear", build: runeKnight, monster: DUMMY_100, skill: "RK_HUNDREDSPEAR", level: 10,
    bonus: "bonus bAtkRate,10; bonus2 bAddClass,Class_Boss,10; bonus bPAtk,10;", actions: 25, wait: 4000 },
  { name: "warlock-soulexpansion", build: warlock, monster: DUMMY_100, skill: "WL_SOULEXPANSION", level: 5,
    bonus: "bonus bSMatk,10;", actions: 25, wait: 3500 },
  // The mythics' signatures (MYTHICS.md), as bonuses on plain weapons, and Soul Destroyer without one to compare.
  { name: "assassincross-souldestroyer", build: assassinCross, monster: DUMMY_50, skill: "ASC_BREAKER", level: 10,
    actions: 25, wait: 2500 },
  { name: "assassincross-unbrokenwill", build: assassinCross, monster: DUMMY_50, skill: "ASC_BREAKER", level: 10,
    bonus: "bonus bBreakerWill,1;", actions: 25, wait: 2500 },
  { name: "champion-throwspiritsphere", build: champion, monster: DUMMY_50, skill: "MO_FINGEROFFENSIVE", level: 5,
    spheres: 10, actions: 25, wait: 3000 },
  { name: "champion-tenfoldfury", build: champion, monster: DUMMY_50, skill: "MO_FINGEROFFENSIVE", level: 5,
    bonus: "bonus bUnboundSpirit,1; bonus bHundredBeads,1;", spheres: 10, actions: 25, wait: 800, rest: 1500 },
  // Kihop, then characters with their own buffs up (buffs.ts).
  { name: "taekwon-attack", build: taekwon, monster: DUMMY_50, actions: 25, wait: 1200 },
  { name: "lordknight-buffed", build: lordKnight, monster: DUMMY_50, actions: 25, wait: 1200, buffed: true },
  { name: "blacksmith-buffed", build: blacksmith, monster: DUMMY_50, skill: "MC_MAMMONITE", level: 10, actions: 15,
    wait: 1500, buffed: true },
  { name: "hunter-buffed", build: { ...hunter, skills: { ...hunter.skills, AC_CONCENTRATION: 10 } }, monster: DUMMY_50,
    skill: "AC_DOUBLE", level: 10, actions: 25, wait: 1500, buffed: true },
  { name: "assassincross-buffed", build: { ...assassinCross, skills: { ...assassinCross.skills, ASC_EDP: 5 } },
    monster: DUMMY_50, skill: "ASC_BREAKER", level: 10, actions: 25, wait: 2500, buffed: true },
  { name: "sura-buffed", build: sura, monster: DUMMY_50, skill: "SR_DRAGONCOMBO", level: 10, actions: 25, wait: 2000,
    buffed: true },
  { name: "warlock-buffed", build: { ...warlock, skills: { ...warlock.skills, WL_RECOGNIZEDSPELL: 5 } },
    monster: DUMMY_100, skill: "WL_SOULEXPANSION", level: 5, actions: 25, wait: 3500, buffed: true },
];
