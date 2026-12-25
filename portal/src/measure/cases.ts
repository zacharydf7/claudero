// The cases bench.ts measures on the test server: physical and magic damage, crits, skills, DEF and MDEF, card-style
// bonuses and renewal's level scaling past 99, each against one of the training dummies (Formless, Neutral, Medium,
// Boss class; DUMMY_10 has no DEF or MDEF, DUMMY_50 has 50 and DUMMY_100 has 90).

import { attackSkills, type Benchmark, canWear, castCycle, LEADS, OPENERS, readJson, usableSkills } from "../calc/benchmark.ts";
import { lastsFor, mounted } from "../calc/battle.ts";
import { withSelfBuffs } from "../calc/buffs.ts";
import { atLevel, type Game } from "../calc/game.ts";
import { skillModel } from "../calc/skills.ts";
import { type Build, computeStatus, hasTraits, ownMastery, type Stats } from "../calc/status.ts";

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
  /** Spirit spheres the character holds for each action, instead of the ones `buffed` counts. */
  spheres?: number;
  /** Whether the character casts every self-buff it has learned (buffs.ts) before the first action. */
  buffed?: boolean;
  /**
   * Measures the hits the monster lands on the character instead, each waited for up to `wait`: plain swings, or the
   * monster's attack skill named by `skill`.
   */
  incoming?: boolean;
  /** What the skill needs, named like skill_db's State: a cart, a mado, a warg. */
  mount?: string;
  /** The stance skill cast before the buffs. */
  stance?: string;
  /** Skills cast in this order before each action, whose damage counts too. */
  pre?: string[];
  /** What the case's keystone does to the damage, which the calculator leaves out. */
  factor?: number;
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

/**
 * The knight with Oathbreaker, a unique with a size damage bonus, at +20. Its Max HP roll is there because the server
 * rolls bonuses for a unique that has none.
 */
const oathbreaker: Build = { ...knight,
  equipment: [{ slot: "EQI_HAND_R", item: 61044, refine: 20, options: [{ id: 1, value: 100 }] }] };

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

/** Classes with the skill their benchmarks use most, each with enough other skills that the server keeps it. */
const rogue: Build = {
  job: 17, baseLevel: 80, jobLevel: 50, trained: 1, stats: stats({ str: 80, agi: 60, vit: 20, dex: 40 }),
  skills: { NV_BASIC: 9, TF_MISS: 10, TF_STEAL: 10, TF_HIDING: 10, TF_POISON: 10, TF_DETOXIFY: 1, SM_SWORD: 10,
    RG_STEALCOIN: 4, RG_BACKSTAP: 10 },
  equipment: [{ slot: "EQI_HAND_R", item: 1219, refine: 7 }],
};

const crusader: Build = {
  job: 14, baseLevel: 80, jobLevel: 50, trained: 1, stats: stats({ str: 80, agi: 50, vit: 40, dex: 40 }),
  skills: { ...SWORDMAN_FILLER, SM_BASH: 10, SM_MAGNUM: 10, CR_TRUST: 10, CR_HOLYCROSS: 10 },
  equipment: [{ slot: "EQI_HAND_R", item: 1410, refine: 7 }],
};

// From job level 70 a Super Novice who has never died gets 10 of every stat, which the calculator leaves out.
const superNovice: Build = {
  job: 23, baseLevel: 70, jobLevel: 69, stats: stats({ str: 70, agi: 60, vit: 20, dex: 40 }),
  skills: { NV_BASIC: 9, MC_MAMMONITE: 10 }, equipment: [{ slot: "EQI_HAND_R", item: 1504, refine: 7 }],
};

const starGladiator: Build = {
  job: 4047, baseLevel: 80, jobLevel: 50, trained: 1, stats: stats({ str: 80, agi: 60, vit: 20, dex: 40 }),
  skills: { NV_BASIC: 9, TK_RUN: 10, TK_HPTIME: 10, TK_SPTIME: 10, TK_POWER: 5, TK_READYSTORM: 1, TK_STORMKICK: 7,
    TK_JUMPKICK: 7 },
  equipment: [{ slot: "EQI_HAND_R", item: 1551, refine: 7 }],
};

const rebellion: Build = {
  job: 4215, baseLevel: 120, jobLevel: 50, trained: 1, stats: stats({ agi: 60, vit: 40, dex: 110, luk: 30 }),
  skills: { NV_BASIC: 9, GS_SINGLEACTION: 10, GS_SNAKEEYE: 10, GS_CHAINACTION: 10, GS_RAPIDSHOWER: 10, GS_DESPERADO: 10,
    RL_FIREDANCE: 10 },
  equipment: [{ slot: "EQI_HAND_R", item: 13104, refine: 7 }, { slot: "EQI_AMMO", item: 13200 }],
};

const minstrel: Build = {
  job: 4068, baseLevel: 120, jobLevel: 50, trained: 1, stats: stats({ agi: 40, vit: 40, int: 110, dex: 90 }),
  skills: { NV_BASIC: 9, AC_OWL: 10, AC_VULTURE: 10, AC_CONCENTRATION: 10, AC_DOUBLE: 10, AC_SHOWER: 10,
    BA_MUSICALLESSON: 10, BA_MUSICALSTRIKE: 5, BA_DISSONANCE: 5, BA_WHISTLE: 10, BA_ASSASSINCROSS: 10, BA_APPLEIDUN: 10,
    WM_LESSON: 5, WM_REVERBERATION: 5 },
  equipment: [{ slot: "EQI_HAND_R", item: 1907, refine: 7 }, { slot: "EQI_AMMO", item: 1750 }],
};

/** #Mastery with rank 3 in each of these lines (MASTERY_LINES in status.ts). */
const rank3 = (...lines: number[]) => Array.from({ length: 18 }, (_, i) => lines.includes(i) ? 3 : 0);

/** A level 100 High Orc without skills: Demi-Human, Large and Normal class, and it attacks in melee. */
const HIGH_ORC = 3439;

/**
 * One case for each layer db/layer_caps.yml caps, with far more of it than any cap lets count: a Knight's attacks for
 * the physical layers, a critical hit for critical damage, Bowling Bash for skill damage, Fire Bolt for the magic ones
 * and a monster's melee hits for the reductions. Ranged and magic reduction have no case, and are cut the way melee
 * reduction is (status_cap_layers). Nor do bonuses split over two weapons, as the calculator doesn't model dual wielding.
 */
const CAPPED: BenchCase[] = [
  ...Object.entries({ race: "bonus2 bAddRace,RC_Formless,500;", size: "bonus2 bAddSize,Size_Medium,500;",
    element: "bonus2 bAddEle,Ele_Neutral,500;", boss: "bonus2 bAddClass,Class_Boss,500;", atkrate: "bonus bAtkRate,500;",
    range: "bonus bShortAtkRate,500;", critdamage: "bonus bCritical,100; bonus bCritAtkRate,500;",
  }).map(([layer, bonus]) => ({ name: `capped-${layer}`, build: knight, monster: DUMMY_10, bonus, actions: 25,
    wait: 1200 })),
  // A +20 unique's size damage, at 2.5 times its base, alone and past the cap.
  { name: "refined-unique", build: oathbreaker, monster: DUMMY_10, actions: 25, wait: 1200 },
  { name: "capped-refined-unique", build: oathbreaker, monster: DUMMY_10, bonus: "bonus2 bAddSize,Size_Medium,500;",
    actions: 25, wait: 1200 },
  { name: "capped-ranged", build: hunter, monster: DUMMY_10, bonus: "bonus bLongAtkRate,500;", actions: 25, wait: 1200 },
  { name: "capped-skill", build: knight, monster: DUMMY_10, skill: "KN_BOWLINGBASH", level: 10,
    bonus: 'bonus2 bSkillAtk,"KN_BOWLINGBASH",900;', actions: 20, wait: 2000 },
  ...Object.entries({ race: "bonus2 bMagicAddRace,RC_Formless,500;", size: "bonus2 bMagicAddSize,Size_Medium,500;",
    element: "bonus2 bMagicAddEle,Ele_Neutral,500;", boss: "bonus2 bMagicAddClass,Class_Boss,500;",
    skillelement: "bonus2 bMagicAtkEle,Ele_Fire,500;", matkrate: "bonus bMatkRate,500;",
  }).map(([layer, bonus]) => ({ name: `capped-magic-${layer}`, build: wizard, monster: DUMMY_10, skill: "MG_FIREBOLT",
    level: 10, bonus, actions: 20, wait: 5000 })),
  ...Object.entries({ race: "bonus2 bSubRace,RC_DemiHuman,500;", size: "bonus2 bSubSize,Size_Large,500;",
    element: "bonus2 bSubEle,Ele_Neutral,500;", class: "bonus2 bSubClass,Class_Normal,500;",
    melee: "bonus bNearAtkDef,500;",
  }).map(([layer, bonus]) => ({ name: `capped-sub-${layer}`, build: knight, monster: HIGH_ORC, bonus, actions: 25,
    wait: 5000, incoming: true })),
];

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
  // At a 100% chance, so luck doesn't move the average.
  { name: "assassincross-soulecho", build: assassinCross, monster: DUMMY_50, skill: "ASC_BREAKER", level: 10,
    bonus: "bonus2 bSkillEcho,\"ASC_BREAKER\",100;", actions: 25, wait: 2500 },
  { name: "champion-fistoffury", build: { ...champion, skills: { ...champion.skills, MO_EXPLOSIONSPIRITS: 5 } },
    monster: DUMMY_50, skill: "MO_FINGEROFFENSIVE", level: 5, bonus: "bonus bFistOfFury,1;", spheres: 10, actions: 25,
    wait: 3000, buffed: true },
  // The whole mythics at +10, with the buff each is used under and Soul Echo raised to 100%. The Sura holds the 15
  // spheres that Raising Dragon allows, of which Tenfold Fury throws 10.
  { name: "assassincross-lastrite", build: { ...assassinCross, skills: { ...assassinCross.skills, ASC_EDP: 5 },
    equipment: [{ slot: "EQI_HAND_R", item: 66001, refine: 10 }] }, monster: DUMMY_50, skill: "ASC_BREAKER", level: 10,
    bonus: "bonus2 bSkillEcho,\"ASC_BREAKER\",50;", actions: 25, wait: 1500, buffed: true },
  { name: "champion-mythic", build: { ...champion, skills: { ...champion.skills, MO_EXPLOSIONSPIRITS: 5 },
    equipment: [{ slot: "EQI_HAND_R", item: 66002, refine: 10 }] }, monster: DUMMY_50, skill: "MO_FINGEROFFENSIVE",
    level: 5, spheres: 10, actions: 25, wait: 800, rest: 1500, buffed: true },
  { name: "sura-mythic", build: { ...sura, job: 4077, skills: { ...sura.skills, MO_FINGEROFFENSIVE: 5,
    MO_EXPLOSIONSPIRITS: 5 }, equipment: [{ slot: "EQI_HAND_R", item: 66002, refine: 10 }] }, monster: DUMMY_50,
    skill: "MO_FINGEROFFENSIVE", level: 5, spheres: 15, actions: 25, wait: 800, rest: 1500, buffed: true },
  { name: "dragonknight-redharvest", build: { ...knight, job: 4252, baseLevel: 200, stats: { ...knight.stats, pow: 40 },
    skills: { ...knight.skills, DK_HACKANDSLASHER: 10 }, equipment: [{ slot: "EQI_HAND_R", item: 66003, refine: 10 }] },
    monster: DUMMY_50, skill: "DK_HACKANDSLASHER", level: 10, actions: 25, wait: 1500 },
  // Four rounds of Crescendo's seven bolts, which average the three steady steps the calculator counts.
  { name: "windhawk-crescendo", build: { ...hunter, job: 4257, baseLevel: 200, stats: { ...hunter.stats, con: 40 },
    skills: { ...hunter.skills, WH_CRESCIVE_BOLT: 10 }, equipment: [{ slot: "EQI_HAND_R", item: 66004, refine: 10 },
      { slot: "EQI_AMMO", item: 1750 }] }, monster: DUMMY_50, skill: "WH_CRESCIVE_BOLT", level: 10, actions: 28,
    wait: 1500 },
  // The skills some benchmarks rest on.
  { name: "rogue-backstab", build: rogue, monster: DUMMY_50, skill: "RG_BACKSTAP", level: 10, actions: 25, wait: 2000 },
  { name: "crusader-holycross", build: crusader, monster: DUMMY_50, skill: "CR_HOLYCROSS", level: 10, actions: 25,
    wait: 1500 },
  { name: "supernovice-mammonite", build: superNovice, monster: DUMMY_50, skill: "MC_MAMMONITE", level: 10, actions: 25,
    wait: 1500 },
  { name: "stargladiator-jumpkick", build: starGladiator, monster: DUMMY_50, skill: "TK_JUMPKICK", level: 7, actions: 25,
    wait: 1500 },
  { name: "rebellion-firedance", build: rebellion, monster: DUMMY_50, skill: "RL_FIREDANCE", level: 10, actions: 25,
    wait: 1500 },
  { name: "minstrel-reverberation", build: minstrel, monster: DUMMY_50, skill: "WM_REVERBERATION", level: 5, actions: 25,
    wait: 2500 },
  // Kihop, then characters with their own buffs up (buffs.ts).
  { name: "taekwon-attack", build: taekwon, monster: DUMMY_50, actions: 25, wait: 1200 },
  { name: "lordknight-buffed", build: lordKnight, monster: DUMMY_50, actions: 25, wait: 1200, buffed: true },
  { name: "blacksmith-buffed", build: blacksmith, monster: DUMMY_50, skill: "MC_MAMMONITE", level: 10, actions: 15,
    wait: 1500, buffed: true },
  { name: "hunter-buffed", build: { ...hunter, skills: { ...hunter.skills, AC_CONCENTRATION: 10 } }, monster: DUMMY_50,
    skill: "AC_DOUBLE", level: 10, actions: 25, wait: 1500, buffed: true },
  { name: "assassincross-buffed", build: { ...assassinCross, skills: { ...assassinCross.skills, ASC_EDP: 5 } },
    monster: DUMMY_50, skill: "ASC_BREAKER", level: 10, actions: 25, wait: 2500, buffed: true },
  // ATK % comes before Enchant Deadly Poison's rate, which therefore doesn't raise it.
  { name: "assassincross-atkrate", build: { ...assassinCross, skills: { ...assassinCross.skills, ASC_EDP: 5 } },
    monster: DUMMY_50, skill: "ASC_BREAKER", level: 10, bonus: "bonus bAtkRate,40;", actions: 25, wait: 2500,
    buffed: true },
  { name: "sura-buffed", build: sura, monster: DUMMY_50, skill: "SR_DRAGONCOMBO", level: 10, actions: 25, wait: 2000,
    buffed: true },
  { name: "warlock-buffed", build: { ...warlock, skills: { ...warlock.skills, WL_RECOGNIZEDSPELL: 5 } },
    monster: DUMMY_100, skill: "WL_SOULEXPANSION", level: 5, actions: 25, wait: 3500, buffed: true },
  { name: "highwizard-crasher", build: { ...wizard, job: 4010, skills: { HW_MAGICCRASHER: 1 } }, monster: DUMMY_10,
    skill: "HW_MAGICCRASHER", level: 1, actions: 25, wait: 1500 },
  ...CAPPED,
  // Ascendancy keystones (src/map/keystone.hpp), in e_keystone's order from 0.
  ...Object.entries({ "single-combat": [2, 1.1], "full-vessel": [28, 1.08] }).map(([name, [key, factor]]) => ({
    name: `keystone-${name}`, build: knight, monster: DUMMY_10, bonus: `bonus bKeystone,${key};`, factor, actions: 25,
    wait: 1200 })),
  { name: "keystone-long-fuse", build: wizard, monster: DUMMY_10, skill: "MG_FIREBOLT", level: 10,
    bonus: "bonus bKeystone,9;", factor: 1.3, actions: 15, wait: 8000 },
  // The account layer: 18% from the Blacksmith and Star Gladiator lines, then 33% with the Gunslinger line's critical
  // damage, of which 20% counts.
  { name: "account-mastery", build: { ...knight, mastery: rank3(8, 12) }, monster: DUMMY_10, actions: 25, wait: 1200 },
  { name: "account-capped", build: { ...knight, mastery: rank3(8, 12, 14) }, monster: DUMMY_10,
    bonus: "bonus bCritical,100;", actions: 25, wait: 1200 },
  { name: "account-magic", build: { ...wizard, mastery: rank3(2) }, monster: DUMMY_10, skill: "MG_FIREBOLT", level: 10,
    actions: 20, wait: 5000 },
  // A monster's hits, plain and with 30% account reduction. The cap counts 14% of it: Full training and the Knight's
  // own mastery already use 6% of the 20% on Max HP.
  { name: "incoming", build: knight, monster: HIGH_ORC, actions: 25, wait: 5000, incoming: true },
  { name: "account-reduction", build: { ...knight, account: { melee: 0, ranged: 0, crit: 0, magic: 0, reduction: 30,
    subMelee: 0, subRanged: 0, hp: 6 } }, monster: HIGH_ORC, actions: 25, wait: 5000, incoming: true },
  // Monsters' attack skills: an elemental one, one that ignores DEF, hits that land together, and spells.
  ...Object.entries({ NPC_FIREATTACK: 31040, NPC_CRITICALSLASH: 31409, KN_BOWLINGBASH: 31491, AC_DOUBLE: 31496,
    MG_FIREBOLT: 31509, WZ_JUPITEL: 31051, MG_FIREBALL: 31506, WZ_WATERBALL: 31385 }).map(([skill, monster]) => ({
    name: `incoming-${skill}`, build: knight, monster, skill, actions: 25, wait: 8000, incoming: true })),
];

/** The stance to cast ahead of the buffs for a skill whose state needs one, by skill_db's State. */
const STANCES: Record<string, string> = { Moonstance: "SJ_LUNARSTANCE", Starstance: "SJ_STARSTANCE" };

/**
 * Skills the dummies can't measure: Venom Splasher doesn't work on a boss, Makibishi's spikes land at random, the later
 * casts of Magnum Break and Anti-Material Blast gain from what their first one adds, and Esha is so weak that the MATK
 * of the souls it needs shows. Traumatic Blow doesn't work on a boss either, and Vital Strike deals double once it has
 * broken the neck.
 */
const UNTESTED = new Set(["AS_SPLASHER", "LK_HEADCRUSH", "LK_JOINTBEAT", "KO_MAKIBISHI", "SM_MAGNUM", "RL_AM_BLAST", "SP_SHA"]);

/** Fourth-class skills whose hits land at random around the target. */
const RANDOM = new Set(["AG_ALL_BLOOM", "AG_VIOLENT_QUAKE", "HN_METEOR_STORM_BUSTER", "NW_GRENADES_DROPPING",
  "SKE_TWINKLING_GALAXY"]);

/** A case for a benchmark's build and one of its skills, or its plain attacks, without Gloria: it ends partway. */
function benchmarkCase(game: Game, kind: string, { job, build: own }: Benchmark, skill?: string): BenchCase {
  const { PR_GLORIA: _, ...skills } = own.skills;
  const build = { ...own, skills };
  const level = skill ? build.skills[skill] : undefined;
  const data = skill ? game.skill(skill) : undefined;
  const status = computeStatus(game, withSelfBuffs(game, build, skill));
  const model = skill ? skillModel(skill) : undefined;
  const cycle = castCycle(game, status, model, level ?? 1);
  // A lasting skill is waited out, since it still strikes after its next cast could start. Of a buff or a curse, a few
  // seconds are enough.
  const lasts = model?.lasting ? lastsFor(game, build, model, level!) :
    Math.min(2500, atLevel(data?.lasts ?? 0, level ?? 1, 0));
  const lucky = !data || data.damageFlags?.includes("Critical");
  const stance = STANCES[data?.state ?? ""];
  return { name: `${kind}-${job}-${skill ?? "attacks"}`, build, monster: DUMMY_50, skill, level, buffed: true,
    // Plain attacks crit by chance, and what some skills drop lands by chance.
    actions: !skill || skill === "GS_DESPERADO" ? 200 : RANDOM.has(skill) ? 60 : stance ? 8
      : kind === "main" ? (lucky ? 45 : 15) : lucky ? 20 : 6,
    wait: Math.round(cycle + lasts + 1500),
    mount: skill?.startsWith("RA_WUG") ? "Wug" : mounted(status) ? "Riding" :
      data?.state ?? (build.skills.MC_PUSHCART ? "Cart" : undefined),
    stance, pre: skill ? skillsBefore(skill) : [] };
}

/** The skills that have to come before one (LEADS, OPENERS), the first of them first. */
function skillsBefore(skill: string): string[] {
  const before = LEADS[skill] ?? OPENERS[skill];
  return before ? [...skillsBefore(before), before] : [];
}

/** Each benchmark class's invested build in the highest band it has one in. */
function highestBuilds(): Benchmark[] {
  const benchmarks: Benchmark[] = readJson("./benchmarks.json");
  return [...new Map(benchmarks.filter((b) => b.kind === "invested").map((b) => [b.job, b])).values()];
}

/**
 * A case for each skill any invested benchmark uses most, with that benchmark's own gear, skills and buffs (its
 * highest band's), so no invested benchmark rests on a skill the game hasn't confirmed.
 */
export function mainSkillCases(game: Game): BenchCase[] {
  const benchmarks: Benchmark[] = readJson("./benchmarks.json");
  const bySkill = new Map(benchmarks.filter((b) => b.kind === "invested").map((b) => [b.power.skill, b]));
  return [...bySkill].map(([skill, benchmark]) => benchmarkCase(game, "main", benchmark, skill));
}

/** The benchmark's build with the best weapon for a skill, one without a script if there is any, and its ammo. */
function armedFor(game: Game, { job, build }: Benchmark, skill: string): Build {
  const { weapons, ammo } = game.skill(skill);
  const items = [...game.items.values()];
  const weapon = weapons && items.filter((item) => item.type === "Weapon" && weapons.includes(item.subType!) &&
    canWear(game, job, item, build.baseLevel))
    .sort((a, b) => Number(Boolean(a.script)) - Number(Boolean(b.script)) || (b.atk ?? 0) - (a.atk ?? 0))[0];
  const load = ammo && items.find((item) => item.type === "Ammo" && ammo.includes(item.subType!));
  const twoHanded = weapon?.locations?.includes("Both_Hand");
  const equipment = build.equipment.filter(({ slot }) => !(load && slot === "EQI_AMMO") &&
    !(twoHanded && slot === "EQI_HAND_L")).map((piece) =>
    weapon && piece.slot === "EQI_HAND_R" ? { ...piece, item: weapon.id } : piece);
  return { ...build, equipment: load ? [...equipment, { slot: "EQI_AMMO", item: load.id }] : equipment };
}

/** The buffs the fourth classes' attack skills can't be used without (NEEDS in benchmark.ts). */
const STATES = ["IG_ATTACK_STANCE", "SKE_ENCHANTING_SKY", "IQ_THIRD_EXOR_FLAME", "WS_CARTBOOST"];

/**
 * A case for each damage skill of a fourth class, with its third class's best invested build at level 220, some of
 * every trait and the class's passive skills.
 */
export function fourthClassCases(game: Game): BenchCase[] {
  return highestBuilds().flatMap(({ job, build: own, ...rest }) => {
    // Every class below a fourth class is one it inherits from, but only the third classes go past level 99.
    const fourth = own.baseLevel > 99 && [...game.jobs.values()].find(({ inherits, eaclass }) =>
      inherits?.includes(job) && hasTraits(game, eaclass));
    if (!fourth) return [];
    const known = new Set(attackSkills(game, job).map(({ skill }) => skill.name));
    const tree = fourth.skills ?? {};
    const passives = Object.keys(tree).filter((name) => !own.skills[name] && game.skill(name).target === "Passive");
    const learned = [...STATES.filter((name) => tree[name]), ...passives];
    const added = attackSkills(game, fourth.name).filter(({ skill: { name } }) => !known.has(name) && !UNTESTED.has(name));
    return added.map(({ skill }) => {
      const build = armedFor(game, { ...rest, job: fourth.name, build: { ...own, job: fourth.id,
        baseLevel: 220, jobLevel: 40, skills: { ...own.skills,
          ...Object.fromEntries([...learned, ...skillsBefore(skill.name), skill.name].map((name) => [name, tree[name]])) },
        stats: { ...own.stats, pow: 40, sta: 10, wis: 10, spl: 40, con: 30, crt: 20 } } }, skill.name);
      const mastered = { ...build, mastery: ownMastery(game, build) };
      return { ...benchmarkCase(game, "fourth", { ...rest, job: fourth.name, build: mastered }, skill.name),
        spheres: skill.name === "IQ_THIRD_FLAME_BOMB" ? 15 : undefined };
    });
  });
}

/**
 * A short case for every other skill the calculator could pick for a class, so one it undervalues shows up: each skill
 * once, with the most advanced class's build, armed for the skill if its own weapon won't do.
 */
export function otherSkillCases(game: Game): BenchCase[] {
  const done = new Set([...mainSkillCases(game).map((bench) => bench.skill), ...UNTESTED]);
  const usable = (build: Build) =>
    new Set(usableSkills(game, build, computeStatus(game, withSelfBuffs(game, build))).map(({ skill }) => skill.name));
  const cases: BenchCase[] = [];
  const benchmarks = highestBuilds().reverse();
  const add = (benchmark: Benchmark, skill: string) => {
    done.add(skill);
    cases.push(benchmarkCase(game, "other", benchmark, skill));
  };
  for (const benchmark of benchmarks) {
    for (const skill of usable(benchmark.build)) if (!done.has(skill)) add(benchmark, skill);
  }
  for (const benchmark of benchmarks) {
    for (const { skill: { name } } of attackSkills(game, benchmark.job)) {
      if (done.has(name)) continue;
      const build = armedFor(game, benchmark, name);
      if (usable(build).has(name)) add({ ...benchmark, build }, name);
    }
  }
  return cases;
}
