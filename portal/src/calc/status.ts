// A character's combat status from its build, as status_calc_pc works it out on renewal (src/map/status.cpp):
// stats with job and gear bonuses, status ATK, weapon ATK with refine, MATK, critical, hit, flee, DEF, Max HP and
// ASPD, and the bonus layers the damage formulas read (race, element, size, class, skill and the rest).

import { Game, type GearStep, type ItemData, type JobData } from "./game.ts";
import { LAYER_OF } from "./layers.ts";
import { type BonusCall, runScript, type ScriptContext } from "./script.ts";

export const STATS = ["str", "agi", "vit", "int", "dex", "luk", "pow", "sta", "wis", "spl", "con", "crt"] as const;
export type Stat = (typeof STATS)[number];
export type Stats = Record<Stat, number>;

/** Equipment slots, by the game's EQI_ names. */
export type Slot = "EQI_HAND_R" | "EQI_HAND_L" | "EQI_ARMOR" | "EQI_GARMENT" | "EQI_SHOES" | "EQI_ACC_L" |
  "EQI_ACC_R" | "EQI_HEAD_TOP" | "EQI_HEAD_MID" | "EQI_HEAD_LOW" | "EQI_AMMO" | "EQI_SHADOW_ARMOR" |
  "EQI_SHADOW_WEAPON" | "EQI_SHADOW_SHIELD" | "EQI_SHADOW_SHOES" | "EQI_SHADOW_ACC_R" | "EQI_SHADOW_ACC_L";

export type Equipped = {
  slot: Slot;
  item: number;
  refine?: number;
  /** The gear step re-forging took it to (db/gear_steps.yml). */
  step?: number;
  cards?: number[];
  /** Random options: the option ID and its rolled value. */
  options?: Array<{ id: number; value: number }>;
};

export type Build = {
  job: number;
  baseLevel: number;
  jobLevel: number;
  /** Stat points the character put in, before job and gear bonuses. */
  stats: Stats;
  /** Learned skills by name, for passives and the skills the build uses. */
  skills: Record<string, number>;
  equipment: Equipped[];
  /** Bonuses from outside the gear: the account layer, Paragon, foods and the like. */
  extra?: BonusCall[];
  /** First classes the character left at job level 50, for Full training: 1, or 2 with the transcendent one. */
  trained?: number;
  /** The account's class mastery ranks by job line, as #Mastery holds them (npc/custom/mastery.txt). */
  mastery?: number[];
  /** The account's rank for each unique, set piece and Masterwork it has raised, by the item's ID less 61000
   * (#UniqueRank). */
  uniqueRanks?: number[];
  /** Buffs that are up, by SC_ name, with their level (buffs.ts). */
  buffs?: Record<string, number>;
  /** Spirit spheres or Gunslinger coins held: each adds 3 mastery ATK. */
  spheres?: number;
  /** The account layer, when it's known. Without it, the one Full training and mastery give is worked out. */
  account?: AccountLayer;
  /** Each damage layer's cap by key (layers.ts), as the game enforces them for the build's level. */
  caps?: Record<string, number>;
};

/**
 * The account layer (status_calc_account_layer in src/map/status.cpp): the damage, Max HP and reduction % the
 * account's systems give, added up into one multiplier instead of raising the gear layers. These are the % that work
 * against any monster, before the cap: damage by kind of attack with critical hits' share apart, the reduction against
 * every attack with melee's and ranged's shares apart, and Max HP, which the cap already limits.
 */
export type AccountLayer = { melee: number; ranged: number; crit: number; magic: number; reduction: number;
  subMelee: number; subRanged: number; hp: number };

/** The account layer from the character variable AccountLayer (status_save_account_layer), if the game has saved it. */
export function savedAccountLayer(saved: number[] | undefined): AccountLayer | undefined {
  if (!saved) return undefined;
  const [, melee = 0, ranged = 0, crit = 0, magic = 0, reduction = 0, subMelee = 0, subRanged = 0, , hp = 0] = saved;
  return { melee, ranged, crit, magic, reduction, subMelee, subRanged, hp };
}

/** The most the account layer adds to damage, and to effective HP with Max HP included, in % (PROGRESSION.md). */
export const ACCOUNT_CAP = 20;

/** The bonuses the account layer takes from the account's systems. Their other bonuses stay ordinary ones. */
const ACCOUNT_RATES = new Set([...Object.keys(LAYER_OF).filter((name) => name !== "bSkillAtk"), "bMaxHPrate"]);

/** The bonuses only a class with traits gets (pc_bonus in src/map/pc.cpp). */
const TRAIT_BONUSES = new Set(["bPow", "bSta", "bWis", "bSpl", "bCon", "bCrt", "bAllTraitStats", "bPAtk", "bSMatk", "bRes",
  "bMRes", "bHPlus", "bCRate", "bPAtkRate", "bSMatkRate", "bResRate", "bMResRate", "bHPlusRate", "bCRateRate"]);

/** Whether a class has traits: the fourth classes and what stands in for one (pc_is_trait_job). */
export function hasTraits(game: Game, eaclass: number): boolean {
  const eaj = game.data.scriptConstants;
  return (eaclass & eaj.EAJL_FOURTH) !== 0 || (eaclass & eaj.EAJ_UPPERMASK) === eaj.EAJ_SPIRIT_HANDLER ||
    [eaj.EAJ_NIGHT_WATCH, eaj.EAJ_SHINKIROSHIRANUI].includes(eaclass & eaj.EAJ_THIRDMASK);
}

/** The renewal weapon types that use DEX for ATK and count as ranged. */
export const RANGED_WEAPONS = new Set(["Bow", "Musical", "Whip", "Revolver", "Rifle", "Gatling", "Shotgun", "Grenade"]);

/** Bonuses a unique's or mythic's refine level scales (script_refine_scaled in src/map/script.cpp). */
const SCALED_ONE = new Set(["bStr", "bAgi", "bVit", "bInt", "bDex", "bLuk", "bAllStats", "bMaxHP", "bMaxSP",
  "bMaxHPrate", "bMaxSPrate", "bBaseAtk", "bAtk", "bAtkRate", "bMatk", "bMatkRate", "bDef", "bDef2", "bMdef",
  "bMdef2", "bHit", "bFlee", "bFlee2", "bCritical", "bCriticalLong", "bAspdRate", "bCastrate", "bVariableCastrate",
  "bDelayrate", "bSpeedRate", "bSpeedAddRate", "bLongAtkRate", "bShortAtkRate", "bWeaponAtkRate", "bLongAtkDef",
  "bNearAtkDef", "bMagicAtkDef", "bMiscAtkDef", "bCritAtkRate", "bHPrecovRate", "bSPrecovRate", "bUseSPrate",
  "bHealPower", "bHealPower2", "bAddItemHealRate", "bAddItemSPHealRate", "bHPGainValue", "bSPGainValue",
  "bMagicHPGainValue", "bMagicSPGainValue", "bLongHPGainValue", "bLongSPGainValue", "bShortWeaponDamageReturn",
  "bLongWeaponDamageReturn", "bMagicDamageReturn", "bAddMaxWeight", "bAspd", "bHPDrainValue", "bPow", "bSta",
  "bWis", "bSpl", "bCon", "bCrt"]);
const SCALED_TWO = new Set(["bAddRace", "bSubRace", "bAddRace2", "bSubRace2", "bAddSize", "bSubSize", "bAddEle",
  "bSubEle", "bAddClass", "bSubClass", "bMagicAddRace", "bMagicAddEle", "bMagicAddSize", "bMagicAddClass",
  "bMagicAtkEle", "bAddDamageClass", "bAddMagicDamageClass", "bIgnoreDefRaceRate", "bIgnoreMdefRaceRate",
  "bIgnoreDefClassRate", "bIgnoreMdefClassRate", "bResEff", "bSkillAtk", "bSkillHeal", "bSkillHeal2",
  "bSkillUseSP", "bSkillUseSPrate", "bCastrate", "bExpAddRace", "bAddItemHealRate", "bAddItemGroupHealRate",
  "bHPDrainRate", "bSPDrainRate", "bDropAddRace"]);
/** Bonus types that add effects rather than numbers. */
const MECHANIC_BONUSES = /^b(AutoSpell|AddEff|AddMonsterDrop|Coma|AddSkillBlow|SkillBlow|Classchange|NoGemStone|Intravision|RestartFullRecover|Unbreakable|Unstripable|NoKnockback|NoCastCancel|NoWalkDelay|NoSizeFix|SplashRange|HPLeech|IgnoreDefRace\b|IgnoreMdefRace\b|NoMagicDamage)/;

/** Unique and mythic IDs, whose own bonuses grow with refining (pc_refine_scale in src/map/pc.cpp). */
export function refineScales(itemId: number): boolean {
  return (itemId >= 61000 && itemId < 62000) || (itemId >= 66000 && itemId < 67000);
}

/** The percentage of their base values a unique's or mythic's own bonuses have at a refine level (pc_refine_scale):
 * 10% more a level up to +10, then 5%. */
export const refineScale = (level: number): number => 100 + 10 * Math.min(level, 10) + 5 * Math.max(level - 10, 0);

/** The most refining raises a unique's or mythic's rolled bonuses to, which they reach at +10. An endgame unique's
 * fused bonuses, the ones on a unique that needs level 100 or more, keep their values (F_RolledScale). */
export const rolledScaleMax = (itemId: number, equipLevel: number): number =>
  itemId < 62000 && equipLevel >= 100 ? 100 : 200;

/** The percentage each rank up to `full` adds to the own bonuses of a unique or shadow gear piece (`bonus`) and of any
 * other set piece or a Masterwork (`set`), as collections.txt has them. Each rank past it adds half, and there's no
 * last one. */
export const UNIQUE_RANKS = { full: 5, bonus: 2, set: 10 };

/** Whether only its rank raises an item's own bonuses, not refining: a Masterwork or a set piece that isn't shadow
 * gear. */
export const growsByRankAlone = (itemId: number, type: string): boolean => (itemId >= 67000 && itemId < 68000)
  || (itemId >= 62000 && itemId < 63000 && type.toLowerCase() !== "shadowgear");

/** The item whose rank a copy of an original item counts for: the Masterwork that a focused form was attuned from, or
 * the item itself (F_RankItem). */
export const rankItem = (itemId: number): number =>
  itemId >= 67100 && itemId < 68000 ? 67000 + Math.trunc((itemId - 67100) / 2) : itemId;

/** An original item's rank in #UniqueRank, or its copies in #RankCopies. */
export const rankOf = (ranks: number[] | undefined, itemId: number): number => ranks?.[rankItem(itemId) - 61000] ?? 0;

/** The percentage a rank adds to an item's own bonuses (F_RankBonus). */
export function rankBonus(itemId: number, type: string, rank: number): number {
  const each = growsByRankAlone(itemId, type) ? UNIQUE_RANKS.set : UNIQUE_RANKS.bonus;
  return each * Math.min(rank, UNIQUE_RANKS.full) + each / 2 * Math.max(rank - UNIQUE_RANKS.full, 0);
}

/** What a rank adds to All stats, whatever the item does (pc_rank_stats). */
export const rankStats = (rank: number): number => Math.trunc(Math.max(rank - UNIQUE_RANKS.full, 0) / 5);

/** The gear step an endgame unique starts at, Emberfall's for Tier 5, Skyfall's for Tier 6 and Selvage's for Tier 7, or 0
 * for any other item (F_FirstStep). */
export const firstStep = (itemId: number, equipLevel: number): number =>
  itemId < 61000 || itemId >= 62000 || equipLevel < 100 ? 0 : equipLevel >= 200 ? 7 : equipLevel >= 170 ? 5 : 1;

/** The percentage a gear step adds to an item's base ATK, MATK and DEF (F_StepStats). A unique of Tier 6 or 7 gets only
 * what it adds past the step it starts at. */
export function stepStats(steps: GearStep[], itemId: number, equipLevel: number, step = 0): number {
  const first = firstStep(itemId, equipLevel);
  return Math.max((steps[step - 1]?.stats ?? 0) - (first > 1 ? steps[first - 1].stats : 0), 0);
}

/** The percentage of its own bonuses an item gives at a gear step, which raises a unique's or mythic's, and at its rank,
 * which adds `ranked` percent (rankBonus), on top of refining (F_StepScale). An endgame unique gets what a later
 * step gives beyond the one it starts at. */
export const stepScale = (steps: GearStep[], itemId: number, equipLevel: number, step = 0, ranked = 0): number =>
  100 + ranked + (step && refineScales(itemId) ? steps[step - 1].bonus
    - (steps[firstStep(itemId, equipLevel) - 1]?.bonus ?? 0) : 0);

/** Bonus totals by bonus name and target, as "bAddRace|RC_Demon" or "bStr", the way the game adds them up. */
export class Bonuses {
  readonly sums = new Map<string, number>();
  readonly mechanics: string[] = [];
  readonly unscored: string[] = [];
  /** The most a bonus counts for, by name (status_cap_layers in src/map/status.cpp). */
  limits: Record<string, number> = {};

  add(call: BonusCall, scale = 0, arrow = false): void {
    if (MECHANIC_BONUSES.test(call.name) && call.name !== "bNoSizeFix") {
      this.mechanics.push(`${call.name} ${call.args.join(",")}`);
      return;
    }
    if (call.command > 2) {
      this.mechanics.push(`${call.name} ${call.args.join(",")}`);
      return;
    }
    // A bonus with no value, such as bAtkEle,Ele_Fire, counts as 1 for each of its arguments.
    const valued = call.args.length > 0 && !Number.isNaN(Number(call.args.at(-1)));
    const targets = (valued ? call.args.slice(0, -1) : call.args).map(String);
    let value = valued ? Number(call.args.at(-1)) : 1;
    const scaled = call.command === 1 ? SCALED_ONE.has(call.name) : SCALED_TWO.has(call.name);
    if (scale && scaled) value = Math.trunc((value * scale + (value < 0 ? -50 : 50)) / 100);
    const key = [(arrow ? "arrow:" : "") + call.name, ...targets].join("|");
    this.sums.set(key, (this.sums.get(key) ?? 0) + value);
  }

  get(name: string, ...targets: string[]): number {
    return this.capped(name, this.sum(name, ...targets));
  }

  /** The bonus for one target plus its catch-all (RC_All, Ele_All, Size_All, Class_All). */
  with(name: string, target: string, all: string): number {
    return this.capped(name, this.sum(name, target) + this.sum(name, all));
  }

  /** The bonus for one target with its catch-all and the arrows' own, which count together. */
  withArrows(name: string, target: string, all: string): number {
    return this.capped(name, this.sum(name, target) + this.sum(name, all) + this.sum(`arrow:${name}`, target) +
      this.sum(`arrow:${name}`, all));
  }

  private sum(name: string, ...targets: string[]): number {
    return this.sums.get([name, ...targets].join("|")) ?? 0;
  }

  private capped(name: string, value: number): number {
    return Math.min(value, this.limits[name] ?? Infinity);
  }
}

export type WeaponStatus = {
  type: string;
  level: number;
  /** The weapon's own ATK, plus bAtk, which variance and the STR bonus read. */
  atk: number;
  /** Refine ATK, added before variance on renewal. */
  refineAtk: number;
  overrefine: number;
  /** ATK buffs add to the weapon, after its variance and the STR bonus. */
  buffAtk: number;
  matk: number;
  element: string;
  /** The arrows' or bullets' element, which replaces the weapon's on attacks that use them. */
  arrowElement?: string;
  /** item_db's Weight, in tenths, which some skills add. */
  weight: number;
};

export type Status = {
  build: Build;
  stats: Stats;
  jobName: string;
  bonuses: Bonuses;
  /** The account layer's bonuses from Full training and mastery, for a build without `account`. */
  account: Bonuses;
  weapon: WeaponStatus;
  /** The shield's item_db Weight, in tenths, or 0 without one. */
  shieldWeight: number;
  /** Status ATK (batk): the stat part, doubled in damage. */
  batk: number;
  /** Equipment ATK: bBaseAtk plus arrows. */
  eatk: number;
  arrowAtk: number;
  atkRate: number;
  matkMin: number;
  matkMax: number;
  patk: number;
  smatk: number;
  /** Critical chance in tenths of a percent. */
  cri: number;
  crate: number;
  hit: number;
  flee: number;
  flee2: number;
  def: number;
  def2: number;
  mdef: number;
  mdef2: number;
  res: number;
  mres: number;
  maxHp: number;
  maxSp: number;
  /** ASPD as the client shows it, and milliseconds between attacks. */
  aspd: number;
  attackDelay: number;
  ranged: boolean;
};

const SLOT_REFINE_GROUP = (item: ItemData) =>
  item.type === "Weapon" ? `Weapon${item.weaponLevel ?? 1}` : `Armor${item.armorLevel ?? 1}`;

function jobBonus(game: Game, build: Build): Stats {
  const stats = Object.fromEntries(STATS.map((stat) => [stat, 0])) as Stats;
  for (const step of game.job(build.job).bonus ?? []) {
    if (step.level > build.jobLevel) continue;
    for (const stat of STATS) stats[stat] += step[stat] ?? 0;
  }
  return stats;
}

/**
 * The first classes Full training remembers (npc/custom/training.txt), in EAJ_SWORDMAN to EAJ_TAEKWON order, with each
 * class's flavor bonus.
 */
const TRAINED_CLASSES: Array<[string, string, number]> = [["Swordman", "bMaxHPrate", 3], ["Mage", "bMatkRate", 3],
  ["Archer", "bLongAtkRate", 3], ["Acolyte", "bMaxSPrate", 3], ["Merchant", "bAtkRate", 3], ["Thief", "bFlee", 5],
  ["Taekwon", "bAspdRate", 3]];

/** The job's first class as Full training numbers it (EAJ_SWORDMAN 1 to EAJ_TAEKWON 7), or 0 when it has none. */
export function trainedClass(game: Game, job: number): number {
  const inherits = game.job(job).inherits ?? [];
  return TRAINED_CLASSES.findIndex(([name]) => inherits.includes(name)) + 1;
}

/**
 * Full training: a character that left its first class at job level 50 keeps that class's job bonus stats, and gets
 * the class's flavor bonus once for each first class it left trained.
 */
function trainingBonuses(game: Game, build: Build): BonusCall[] {
  const index = build.trained ? trainedClass(game, build.job) : 0;
  if (!index) return [];
  const [first, flavor, value] = TRAINED_CLASSES[index - 1];
  const stats = jobBonus(game, { ...build, job: game.jobIds[first.toUpperCase()], jobLevel: 50 });
  return [
    ...STATS.filter((stat) => stats[stat]).map((stat) =>
      ({ command: 1, name: `b${stat[0].toUpperCase()}${stat.slice(1)}`, args: [stats[stat]] })),
    { command: 1, name: flavor, args: [value * (build.trained ?? 0)] },
  ];
}

/**
 * Class mastery's job lines in #Mastery order, each with the job its line starts at and the bonus each of ranks 1 to 3
 * gives (npc/custom/mastery.txt). Rogue's is Item Find, which no damage layer reads. Of the rank 4 perks, only the
 * Blacksmith line's changes damage (masteryBonuses).
 */
const MASTERY_LINES: Array<[string, BonusCall | undefined]> = [
  ["Knight", { command: 1, name: "bMaxHPrate", args: [3] }],
  ["Crusader", { command: 2, name: "bSubRace", args: ["RC_All", 3] }],
  ["Wizard", { command: 1, name: "bMatkRate", args: [3] }],
  ["Sage", { command: 1, name: "bCastrate", args: [-3] }],
  ["Hunter", { command: 1, name: "bLongAtkRate", args: [3] }],
  ["Bard", { command: 1, name: "bDelayrate", args: [-3] }],
  ["Priest", { command: 1, name: "bHealPower2", args: [5] }],
  ["Monk", { command: 1, name: "bAspdRate", args: [3] }],
  ["Blacksmith", { command: 1, name: "bAtkRate", args: [3] }],
  ["Alchemist", { command: 1, name: "bAddItemHealRate", args: [5] }],
  ["Assassin", { command: 1, name: "bCritical", args: [8] }],
  ["Rogue", undefined],
  ["Star_Gladiator", { command: 2, name: "bAddClass", args: ["Class_Boss", 3] }],
  ["Soul_Linker", { command: 1, name: "bMaxSPrate", args: [3] }],
  ["Gunslinger", { command: 1, name: "bCritAtkRate", args: [5] }],
  ["Ninja", { command: 1, name: "bFlee", args: [15] }],
  ["Super_Novice", { command: 1, name: "bAllStats", args: [5] }],
  ["Dancer", { command: 1, name: "bUseSPrate", args: [-3] }],
];

/** The account's class mastery bonuses: each line's bonus once for each rank up to 3, and the Blacksmith line's rank 4
 * perk, the one that changes damage. */
function masteryBonuses(build: Build): BonusCall[] {
  return (build.mastery ?? []).flatMap((rank, line) => {
    const [name, call] = MASTERY_LINES[line] ?? [];
    if (!call || rank <= 0) return [];
    const times = Math.min(rank, 3);
    const calls = [{ ...call, args: [...call.args.slice(0, -1), (call.args.at(-1) as number) * times] }];
    if (name === "Blacksmith" && rank >= 4) calls.push({ command: 0, name: "bNoSizeFix", args: [] });
    return calls;
  });
}

/**
 * The mastery ranks a character earns on its own line (Mastery's S_Check): rank 1 at its second job (job level 50
 * for a Gunslinger, Ninja or Super Novice line), rank 2 at base level 99, rank 3 at base level 150 once its class can
 * earn Paragon points (F_ParagonReady), and rank 4 at a fourth class's highest job level.
 */
export function ownMastery(game: Game, build: Build): number[] {
  const data = game.job(build.job);
  const names = [data.name, ...data.inherits ?? []].map((name) => name === "Super_Novice_E" ? "Super_Novice" : name);
  const line = MASTERY_LINES.findIndex(([name]) => names.includes(name));
  if (line < 0) return [];
  const second = line < 14 || line === 17 || build.jobLevel >= 50;
  const eaj = game.data.scriptConstants;
  const fourth = hasTraits(game, data.eaclass);
  const paragon = fourth || (data.eaclass & eaj.EAJL_THIRD) !== 0 ||
    [eaj.EAJ_KAGEROUOBORO, eaj.EAJ_REBELLION].includes(data.eaclass & eaj.EAJ_UPPERMASK);
  const rank = fourth && build.jobLevel >= 60 ? 4 : paragon && build.baseLevel >= 150 ? 3 : build.baseLevel >= 99 ? 2
    : second ? 1 : 0;
  const mastery: number[] = [];
  mastery[line] = rank;
  return mastery;
}

/** What Full training and mastery give the account layer. */
function accountBonuses(game: Game, build: Build): Bonuses {
  const bonuses = new Bonuses();
  for (const call of [...trainingBonuses(game, build), ...masteryBonuses(build)]) {
    if (ACCOUNT_RATES.has(call.name)) bonuses.add(call);
  }
  return bonuses;
}

/**
 * Collects every bonus the build's gear, cards, options, set bonuses and extras give, and those of Full training and
 * mastery that aren't in the account layer.
 */
export function collectBonuses(game: Game, build: Build, params: Record<string, number>): Bonuses {
  const bonuses = new Bonuses();
  const traits = hasTraits(game, game.job(build.job).eaclass);
  const add = (call: BonusCall, scale?: number, arrow?: boolean) => {
    if (traits || !TRAIT_BONUSES.has(call.name)) bonuses.add(call, scale, arrow);
  };
  const equipRefines: Record<string, number> = {};
  const equipIds: Record<string, number> = {};
  for (const piece of build.equipment) {
    equipRefines[piece.slot] = piece.refine ?? 0;
    equipIds[piece.slot] = piece.item;
  }
  const wornIds = build.equipment.map((piece) => game.originalOf(game.item(piece.item)).id);
  const weapon = build.equipment.find((piece) => piece.slot === "EQI_HAND_R");
  const { eaclass, baseJob, baseClass } = game.job(build.job);
  const base: ScriptContext = {
    refine: 0, baseLevel: build.baseLevel, jobLevel: build.jobLevel, jobId: build.job, params,
    skills: build.skills, equipRefines, equipIds, wornIds, jobIds: game.jobIds, eaclass, baseJob, baseClass,
    constants: game.data.scriptConstants, rankOf: (id) => rankOf(build.uniqueRanks, id),
    weaponLevel: weapon ? game.item(weapon.item).weaponLevel : 0,
  };
  const run = (script: string | undefined, ctx: ScriptContext, scale: number, arrow: boolean) => {
    const result = runScript(script, ctx);
    for (const call of result.bonuses) add(call, call.scale ?? scale, arrow);
    bonuses.mechanics.push(...result.mechanics);
    bonuses.unscored.push(...result.unscored);
  };
  const worn = new Set<string>();
  for (const piece of build.equipment) {
    const item = game.item(piece.item);
    // A copy with more card slots refines, ranks up and completes sets as the item it was made from.
    const own = game.originalOf(item);
    worn.add(own.aegis);
    const ctx = { ...base, refine: piece.refine ?? 0 };
    const rank = rankOf(build.uniqueRanks, own.id);
    const stepped = stepScale(game.data.gearSteps, own.id, own.equipLevel ?? 0, piece.step,
      rankBonus(own.id, own.type, rank));
    const refines = refineScales(own.id);
    const scale = refines ? Math.trunc(refineScale(piece.refine ?? 0) * stepped / 100) : stepped > 100 ? stepped : 0;
    const rolledMax = rolledScaleMax(own.id, own.equipLevel ?? 0);
    const arrow = piece.slot === "EQI_AMMO";
    run(item.script, ctx, scale, arrow);
    if (rankStats(rank)) add({ command: 1, name: "bAllStats", args: [rankStats(rank)] });
    for (const card of piece.cards ?? []) {
      const cardItem = game.items.get(card);
      if (cardItem) {
        worn.add(game.originalOf(cardItem).aegis);
        run(cardItem.script, ctx, 0, arrow);
      }
    }
    for (const option of piece.options ?? []) {
      run(game.data.options[String(option.id)], { ...ctx, optionValue: option.value },
        refines ? Math.min(scale, rolledMax === 100 ? 100 : Math.trunc(rolledMax * stepped / 100)) : 0, arrow);
    }
  }
  for (const combo of game.data.combos) {
    if (combo.items.every((aegis) => worn.has(aegis))) run(combo.script, base, 0, false);
  }
  for (const call of [...trainingBonuses(game, build), ...masteryBonuses(build)]) {
    if (!ACCOUNT_RATES.has(call.name)) add(call);
  }
  for (const call of build.extra ?? []) add(call);
  // A level 5 weapon's refine gives P.ATK and S.MATK to any class.
  if (base.weaponLevel === 5) {
    for (const name of ["bPAtk", "bSMatk"]) bonuses.add({ command: 1, name, args: [2 * (weapon!.refine ?? 0)] });
  }
  for (const [name, layer] of Object.entries(LAYER_OF)) {
    if (build.caps?.[layer] !== undefined) bonuses.limits[name] = build.caps[layer];
  }
  return bonuses;
}

/** The stats the build's buffs add (status_calc_str and the rest). Improve Concentration leaves out what cards and
 * options give in the game, a point or two this counts. */
function addBuffStats(stats: Stats, buff: (name: string) => number): void {
  if (buff("SC_CONCENTRATE")) {
    for (const stat of ["agi", "dex"] as const) {
      stats[stat] += Math.trunc(stats[stat] * (2 + buff("SC_CONCENTRATE")) / 100);
    }
  }
  const every = 6 * buff("SC_INSPIRATION") + (buff("SC_TRUESIGHT") && 5) +
    (buff("SC_UNIVERSESTANCE") && 2 + buff("SC_UNIVERSESTANCE"));
  for (const stat of STATS.slice(0, 6)) stats[stat] += every;
  stats.str += (buff("SC_LOUD") && 4) + buff("SC_NEN") + buff("SC_BLESSING");
  stats.agi += (buff("SC_INCREASEAGI") && 2 + buff("SC_INCREASEAGI")) + (buff("SC_INCREASING") && 4);
  stats.int += buff("SC_NEN") + buff("SC_BLESSING");
  stats.dex += buff("SC_BLESSING") + (buff("SC_INCREASING") && 4);
  stats.luk += buff("SC_GLORIA") && 30;
}

/** pc_calc_skilltree gives every quest skill in the job's tree at level 1 once its prerequisites are learned
 * (quest_skill_learn: no), so every Assassin has Sonic Acceleration. */
function withQuestSkills(game: Game, job: JobData, skills: Record<string, number>): Record<string, number> {
  const all = { ...skills };
  for (const name of Object.keys(job.skills ?? {})) {
    if (all[name] || !game.skill(name).flags?.includes("IsQuest")) continue;
    const needs = Object.entries(job.requires?.[name] ?? {});
    if (needs.every(([need, level]) => (skills[need] ?? 0) >= level)) all[name] = 1;
  }
  return all;
}

/** The weapon type in the build's right hand, or Fist. */
export function weaponType(game: Game, build: Build): string {
  const piece = build.equipment.find(({ slot }) => slot === "EQI_HAND_R");
  const item = piece && game.item(piece.item);
  return item?.type === "Weapon" ? item.subType ?? "Fist" : "Fist";
}

/** What each level of the fourth classes' size masteries adds, in percent (status_calc_pc_sub). */
const SIZE_MASTERY = { small: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], medium: [2, 3, 5, 6, 8, 9, 11, 12, 14, 15],
  mace: [3, 5, 7, 9, 10, 12, 13, 15, 16, 18], dagger: [2, 4, 6, 8, 10, 12, 14, 16, 18, 20] };

/** The bonuses the fourth classes' passive skills give against sizes, races and elements. */
function fourthPassives(build: Build, type: string): BonusCall[] {
  const calls: BonusCall[] = [];
  const add = (name: string, against: string, value: number) => calls.push({ command: 2, name, args: [against, value] });
  const at = (name: string) => (build.skills[name] ?? 0) - 1;
  const bySize = (name: string, level: number, large: number[]) => {
    add(name, "Size_Small", SIZE_MASTERY.small[level]);
    add(name, "Size_Medium", SIZE_MASTERY.medium[level]);
    add(name, "Size_Large", large[level]);
  };
  if (at("CD_MACE_BOOK_M") >= 0 && ["Mace", "2hMace", "Book"].includes(type)) {
    bySize("bAddSize", at("CD_MACE_BOOK_M"), SIZE_MASTERY.mace);
  }
  if (at("ABC_DAGGER_AND_BOW_M") >= 0 && ["Dagger", "Bow"].includes(type)) {
    bySize("bAddSize", at("ABC_DAGGER_AND_BOW_M"), SIZE_MASTERY.dagger);
  }
  if (at("ABC_MAGIC_SWORD_M") >= 0 && ["Dagger", "1hSword"].includes(type)) {
    add("bMagicAddSize", "Size_All", SIZE_MASTERY.medium[at("ABC_MAGIC_SWORD_M")]);
  }
  if (at("IQ_WILL_OF_FAITH") >= 0 && type === "Knuckle") {
    for (const race of ["RC_Undead", "RC_Demon"]) add("bAddRace", race, 3 + at("IQ_WILL_OF_FAITH"));
  }
  if (at("CD_FIDUS_ANIMUS") >= 0) add("bMagicAtkEle", "Ele_Holy", [1, 3, 4, 6, 7, 9, 10, 12, 13, 15][at("CD_FIDUS_ANIMUS")]);
  if (at("EM_MAGIC_BOOK_M") >= 0 && type === "Book") {
    for (const element of ["Water", "Earth", "Fire", "Wind", "Poison"]) {
      add("bMagicAtkEle", `Ele_${element}`, 1 + at("EM_MAGIC_BOOK_M"));
    }
  }
  return calls;
}

/** The souls Soul Collect keeps a Soul Reaper at. Each adds 3 MATK, and Exorcism of Malicious Soul spends them all. */
export function souls(skills: Record<string, number>): number {
  return skills.SP_SOULCOLLECT ? 5 + 3 * (skills.SP_SOULENERGY ?? 0) : 0;
}

/** The skill points in a Summoner's skills of the land or of life. 20 strengthen that power (pc_checkskill_summoner). */
export function summonerPoints(skills: Record<string, number>, power: "land" | "life"): number {
  const names = power === "land"
    ? ["SU_SV_STEMSPEAR", "SU_CN_POWDERING", "SU_CN_METEOR", "SU_SV_ROOTTWIST", "SU_CHATTERING", "SU_MEOWMEOW",
      "SU_NYANGGRASS"]
    : ["SU_SCAROFTAROU", "SU_PICKYPECK", "SU_ARCLOUSEDASH", "SU_LUNATICCARROTBEAT", "SU_HISS", "SU_POWEROFFLOCK",
      "SU_SVG_SPIRIT"];
  return names.reduce((sum, name) => sum + (skills[name] ?? 0), 0);
}

/** Works out a build's status, as status_calc_pc does. */
export function computeStatus(game: Game, build: Build): Status {
  const job = game.job(build.job);
  build = { ...build, skills: withQuestSkills(game, job, build.skills) };
  const eaj = game.data.scriptConstants;
  const skill = (name: string) => build.skills[name] ?? 0;
  const level = build.baseLevel;
  const weaponPiece = build.equipment.find((piece) => piece.slot === "EQI_HAND_R");
  const weaponItem = weaponPiece ? game.item(weaponPiece.item) : undefined;
  const type = weaponType(game, build);
  const ranged = RANGED_WEAPONS.has(type);
  const buff = (name: string) => build.buffs?.[name] ?? 0;

  // Stats: base points, job bonus and passive skills first, which item scripts can read, then gear.
  const fromJob = jobBonus(game, build);
  const stats = Object.fromEntries(STATS.map((stat) => [stat, build.stats[stat] + fromJob[stat]])) as Stats;
  if (skill("BS_HILTBINDING")) stats.str += 1;
  if (skill("SA_DRAGONOLOGY")) stats.int += Math.trunc((skill("SA_DRAGONOLOGY") + 1) / 2);
  stats.dex += skill("AC_OWL");
  stats.int += skill("RA_RESEARCHTRAP");
  if (skill("SU_POWEROFLAND")) stats.int += 20;
  stats.con += skill("NW_GRENADE_MASTERY");
  stats.spl += skill("SOA_SOUL_MASTERY");
  const params: Record<string, number> = {};
  for (const stat of STATS) params[`b${stat[0].toUpperCase()}${stat.slice(1)}`] = stats[stat];
  params.bBaseLevel = level;
  params.bJobLevel = build.jobLevel;
  const bonuses = collectBonuses(game, build, params);
  for (const call of fourthPassives(build, type)) bonuses.add(call);
  const account = accountBonuses(game, build);
  const all = bonuses.get("bAllStats");
  for (const stat of STATS) {
    const name = `b${stat[0].toUpperCase()}${stat.slice(1)}`;
    stats[stat] += bonuses.get(name) + (STATS.indexOf(stat) < 6 ? all : 0);
  }
  if (bonuses.get("bAgiVit")) {
    stats.agi += bonuses.get("bAgiVit");
    stats.vit += bonuses.get("bAgiVit");
  }
  if (bonuses.get("bAgiDexStr")) {
    for (const stat of ["agi", "dex", "str"] as const) stats[stat] += bonuses.get("bAgiDexStr");
  }
  addBuffStats(stats, buff);

  // Weapon ATK and MATK, with refine (status_calc_pc_sub's equipment loop).
  const weaponRefine = weaponPiece?.refine ?? 0;
  const refine = weaponItem ? game.refineInfo(SLOT_REFINE_GROUP(weaponItem), weaponRefine) : { bonus: 0, random: 0 };
  const weaponLevel = Math.min(weaponItem?.weaponLevel ?? 0, 5);
  const stepStat = (value = 0, piece?: Equipped) => {
    if (!piece) return value;
    const own = game.originalOf(game.item(piece.item));
    return value + Math.trunc(value * stepStats(game.data.gearSteps, own.id, own.equipLevel ?? 0, piece.step) / 100);
  };
  let weaponAtk = weaponItem?.type === "Weapon" ? stepStat(weaponItem.atk, weaponPiece) : 0;
  weaponAtk += Math.trunc(weaponAtk * bonuses.get("bWeaponAtkRate") / 100);
  weaponAtk += bonuses.get("bAtk");
  let weaponMatk = weaponItem?.type === "Weapon" ? stepStat(weaponItem.matk, weaponPiece) : 0;
  if (type !== "Bow") weaponMatk += Math.trunc(refine.bonus / 100);
  weaponMatk += Math.trunc(weaponMatk * bonuses.get("bWeaponMatkRate") / 100);
  const element = (name: string) =>
    [...bonuses.sums.keys()].find((key) => key.startsWith(`${name}|`))?.split("|")[1].replace("Ele_", "");
  const weaponElement = element("bAtkEle") ?? "Neutral";
  const arrowElement = element("arrow:bAtkEle");

  let patk = bonuses.get("bPAtk");
  let smatk = bonuses.get("bSMatk");
  let res = bonuses.get("bRes");
  let mres = bonuses.get("bMRes");

  // Armor DEF with refine.
  let def = bonuses.get("bDef");
  let refineDef = 0;
  for (const piece of build.equipment) {
    const item = game.item(piece.item);
    def += item.type === "Armor" || item.type === "Shadowgear" ? stepStat(item.def, piece) : 0;
    if (item.type === "Armor" && piece.slot !== "EQI_AMMO") {
      refineDef += game.refineInfo(SLOT_REFINE_GROUP(item), piece.refine ?? 0).bonus;
      if (item.armorLevel === 2) {
        res += (piece.refine ?? 0) * 2;
        mres += (piece.refine ?? 0) * 2;
      }
    }
  }
  def += Math.trunc((refineDef + 50) / 100);
  if (buff("SC_CONCENTRATION")) def -= Math.trunc(def * (5 + 2 * buff("SC_CONCENTRATION")) / 100);

  // Status ATK (status_base_atk): bows and other DEX weapons swap STR and DEX.
  const main = ranged ? stats.dex : stats.str;
  const second = ranged ? stats.str : stats.dex;
  let batk = Math.trunc((main * 10 + Math.trunc(second * 10 / 5) + Math.trunc(stats.luk * 10 / 3) +
    Math.trunc(level * 10 / 4)) / 10) + 5 * stats.pow;
  if (buff("SC_LOUD")) batk += 30;

  // Buffs to weapon ATK (status_calc_watk). A song's level counts Lesson and the job level too.
  const song = (name: string) =>
    buff(name) && 4 + 3 * buff(name) + skill("WM_LESSON") + Math.trunc(build.jobLevel / 5);
  let buffAtk = 5 * buff("SC_IMPOSITIO") + 40 * buff("SC_INSPIRATION") + 8 * buff("SC_GT_CHANGE") +
    song("SC_RUSHWINDMILL") + 10 * buff("SC_SOULFALCON");
  if (buff("SC_SUNSTANCE")) {
    const rate = 2 + buff("SC_SUNSTANCE");
    batk += Math.trunc(batk * rate / 100);
    buffAtk += Math.trunc((weaponAtk + Math.trunc(refine.bonus / 100) + buffAtk) * rate / 100);
  }

  // Arrows add their ATK as equipment ATK for skills and attacks that use them.
  const ammo = build.equipment.find((piece) => piece.slot === "EQI_AMMO");
  const arrowAtk = ammo ? game.item(ammo.item).atk ?? 0 : 0;

  // MATK (status_calc_bl_main, renewal): StatusMATK + WeaponMATK with variance + ExtraMATK, times MATK %.
  const statusMatk = stats.int + Math.trunc(stats.int / 2) + Math.trunc(stats.dex / 5) + Math.trunc(stats.luk / 3) +
    Math.trunc(level / 4) + 5 * stats.spl;
  const variance = Math.trunc(weaponMatk * weaponLevel / 10);
  let matkMin = statusMatk + weaponMatk - variance;
  let matkMax = statusMatk + weaponMatk + variance;
  if (buff("SC_RECOGNIZEDSPELL")) matkMin = matkMax;
  const overrefine = Math.trunc(refine.random / 100);
  if (overrefine > 0) {
    matkMin += 1;
    matkMax += overrefine - 1;
  }
  matkMin += Math.trunc(matkMin * 5 * buff("SC_MAGICPOWER") / 100);
  matkMax += Math.trunc(matkMax * 5 * buff("SC_MAGICPOWER") / 100);
  const flatMatk = bonuses.get("bMatk") + 5 * buff("SC_IMPOSITIO") + 10 * buff("SC_SOULFAIRY") +
    40 * buff("SC_INSPIRATION") + song("SC_MOONLITSERENADE") + 25 * buff("SC_IZAYOI") +
    3 * souls(build.skills) + 15 * skill("NV_TRANSCENDENCE") + (skill("NV_TRANSCENDENCE") > 4 ? 25 : 0);
  matkMin += flatMatk;
  matkMax += flatMatk;
  const matkRate = 100 + bonuses.get("bMatkRate") +
    (skill("SU_POWEROFLAND") && summonerPoints(build.skills, "land") >= 20 ? 20 : 0);
  matkMin = Math.trunc(matkMin * matkRate / 100);
  matkMax = Math.trunc(matkMax * matkRate / 100);

  // Misc (status_calc_misc, renewal) and the passive skills after it.
  let hit = bonuses.get("bHit") + level + stats.dex + Math.trunc(stats.luk / 3) + 175 + 2 * stats.con;
  let flee = bonuses.get("bFlee") + level + stats.agi + Math.trunc(stats.luk / 5) + 100 + 2 * stats.con;
  const def2 = Math.trunc((level + stats.vit) / 2 + stats.agi / 5) + bonuses.get("bDef2");
  const mdef2 = Math.trunc(stats.int + level / 4 + (stats.dex + stats.vit) / 5) + bonuses.get("bMdef2");
  patk += Math.trunc(stats.pow / 3) + Math.trunc(stats.con / 5);
  smatk += Math.trunc(stats.spl / 3) + Math.trunc(stats.con / 5);
  res += stats.sta + Math.trunc(stats.sta / 3) * 5;
  mres += stats.wis + Math.trunc(stats.wis / 3) * 5;
  const crate = Math.trunc(stats.crt / 3) + bonuses.get("bCRate");
  const gun = ["Revolver", "Rifle", "Gatling", "Shotgun", "Grenade"].includes(type);
  let cri = 10 * bonuses.get("bCritical") + Math.trunc(level / 10) + 10 + stats.luk * 3;
  const flee2 = 10 * bonuses.get("bFlee2") + stats.luk + 10;
  if (["1hAxe", "2hAxe"].includes(type)) hit += 3 * skill("NC_TRAININGAXE");
  if (["Mace", "2hMace"].includes(type)) {
    hit += 2 * skill("NC_TRAININGAXE");
    cri += 10 * skill("PR_MACEMASTERY");
  }
  if (gun) {
    hit += 2 * skill("GS_SINGLEACTION") + skill("GS_SNAKEEYE");
  }
  if (skill("SU_POWEROFLIFE")) {
    hit += 20;
    flee += 20;
    cri += 200;
  }
  if (type === "Book") hit += 3 * skill("SKE_WAR_BOOK_MASTERY");
  hit += 2 * buff("SC_BLESSING") + 2 * buff("SC_TWOHANDQUICKEN") + 3 * buff("SC_TRUESIGHT") + 4 * buff("SC_HUMMING") +
    10 * buff("SC_CONCENTRATION") + 12 * buff("SC_INSPIRATION") + (buff("SC_INCREASING") && 20) +
    (buff("SC_ADRENALINE") && 5 + 3 * buff("SC_ADRENALINE")) +
    (buff("SC_SOULFALCON") && (buff("SC_SOULFALCON") >= 3 ? 13 : 10));
  flee += skill("TF_MISS") * 3 + Math.trunc(skill("MO_DODGE") * 3 / 2);
  cri += 10 * skill("DC_DANCINGLESSON");
  if (skill("SHC_SHADOW_SENSE") && type === "Dagger") cri += 100 + 40 * skill("SHC_SHADOW_SENSE");
  if (skill("SHC_SHADOW_SENSE") && type === "Katar") cri += 50 + 20 * skill("SHC_SHADOW_SENSE");
  if (type === "Katar") cri *= 2;
  cri += (buff("SC_EXPLOSIONSPIRITS") && 75 + 25 * buff("SC_EXPLOSIONSPIRITS")) + 10 * buff("SC_TRUESIGHT") +
    30 * buff("SC_SPEARQUICKEN") + (buff("SC_TWOHANDQUICKEN") && 20 + 10 * buff("SC_TWOHANDQUICKEN"));
  if (["Bow", "Musical", "Whip"].includes(type)) {
    patk += 3 * skill("TR_STAGE_MANNER");
    smatk += 3 * skill("TR_STAGE_MANNER");
  }
  if (gun && skill("NW_P_F_I")) {
    patk += 2 + skill("NW_P_F_I");
  }
  if (type === "Book" && skill("SKE_WAR_BOOK_MASTERY")) patk += 2 + skill("SKE_WAR_BOOK_MASTERY");
  const creature = Math.trunc(skill("SH_MYSTICAL_CREATURE_MASTERY") * 3 / 2);
  patk += skill("HN_SELFSTUDY_TATICS") + creature + 3 * buff("SC_ATTACK_STANCE");
  smatk += skill("HN_SELFSTUDY_SOCERY") + skill("SOA_TALISMAN_MASTERY") + creature + 3 * buff("SC_ATTACK_STANCE") +
    (type === "2hStaff" ? 2 * skill("AG_TWOHANDSTAFF") : 0);

  // Max HP and SP (status_calc_maxhp_pc): the job's table times VIT, times 1.25 for transcendent classes and the
  // primary fourth classes (pc_is_primary_fourth).
  const fourth = job.eaclass & eaj.EAJ_FOURTHMASK;
  const upper = (job.eaclass & eaj.EAJL_UPPER) !== 0 ||
    (fourth >= eaj.EAJ_DRAGON_KNIGHT && fourth <= eaj.EAJ_SHADOW_CROSS) ||
    (fourth >= eaj.EAJ_IMPERIAL_GUARD && fourth <= eaj.EAJ_ABYSS_CHASER);
  let maxHp = (job.hp?.[Math.max(level, 1) - 1] ?? 0) * (1 + stats.vit * 0.01);
  if (upper) maxHp *= 1.25;
  maxHp += bonuses.get("bVit") + bonuses.get("bMaxHP");
  const accountHp = build.account?.hp ?? Math.min(ACCOUNT_CAP, account.get("bMaxHPrate"));
  maxHp += maxHp * (bonuses.get("bMaxHPrate") + accountHp + 4 * buff("SC_INSPIRATION")) / 100;
  let maxSp = (job.sp?.[Math.max(level, 1) - 1] ?? 0) * (1 + stats.int * 0.01);
  if (upper) maxSp *= 1.25;
  maxSp += bonuses.get("bMaxSP");
  maxSp += maxSp * bonuses.get("bMaxSPrate") / 100;

  // ASPD (status_base_amotion_pc and status_calc_bl_main, RENEWAL_ASPD).
  const left = build.equipment.find((piece) => piece.slot === "EQI_HAND_L");
  const shield = left && game.item(left.item).type === "Armor" ? game.item(left.item) : undefined;
  // A weapon the job has no entry for gets the slowest base (JobDatabase::parseBodyNode).
  let aspdBase = job.aspd?.[type] ?? 200;
  if (shield) aspdBase += job.aspd?.Shield ?? 200;
  const statAspd = ranged ? stats.dex * stats.dex / 7 + stats.agi * stats.agi * 0.5
    : stats.dex * stats.dex / 5 + stats.agi * stats.agi * 0.5;
  let skillAspd = 0;
  if (type === "Book") skillAspd += skill("SA_ADVANCEDBOOK") ? Math.trunc((skill("SA_ADVANCEDBOOK") - 1) / 2) + 1 : 0;
  if (gun) {
    skillAspd += Math.trunc((skill("GS_SINGLEACTION") + 1) / 2);
  }
  if (["SC_TWOHANDQUICKEN", "SC_SPEARQUICKEN", "SC_ADRENALINE"].some(buff)) skillAspd += 7;
  else if (buff("SC_ASSNCROS")) skillAspd += buff("SC_ASSNCROS") < 10 ? 2 * buff("SC_ASSNCROS") - 1 : 20;
  let aspd = Math.trunc(Math.sqrt(statAspd) * 0.25 + 196 + skillAspd * stats.agi / 200) - Math.min(aspdBase, 200);
  let aspdRate = bonuses.get("bAspdRate") + buff("SC_INCREASEAGI") + buff("SC_GATLINGFEVER") +
    Math.trunc(stats.agi * buff("SC_GT_CHANGE") / 60) + (buff("SC_STARSTANCE") && 4 + 2 * buff("SC_STARSTANCE")) +
    (buff("SC_SWINGDANCE") && 3 * buff("SC_SWINGDANCE") + skill("WM_LESSON"));
  // status_calc_aspd adds these two passives only while some buff is up.
  if (Object.keys(build.buffs ?? {}).length) aspdRate += skill("BA_MUSICALLESSON") + skill("RG_PLAGIARISM");
  aspd += Math.trunc(Math.max(195 - aspd, 2) * aspdRate / 100);
  let motion = 2000 - aspd * 10 - 10 * bonuses.get("bAspd");
  // pc_maxaspd: third and later classes, then the extended second classes, then Doram.
  const { battle } = game.data;
  const maxAspd = job.eaclass & eaj.EAJL_THIRD ? battle.max_third_aspd
    : [eaj.EAJ_KAGEROUOBORO, eaj.EAJ_REBELLION].includes(job.eaclass & eaj.EAJ_UPPERMASK) ? battle.max_extended_aspd
    : (job.eaclass & eaj.EAJ_BASEMASK) === eaj.EAJ_SUMMONER ? battle.max_summoner_aspd : battle.max_aspd;
  motion = Math.max(motion, 2000 - maxAspd * 10);

  return {
    build, stats, jobName: job.name, bonuses, account,
    weapon: { type, level: weaponLevel, atk: weaponAtk, refineAtk: Math.trunc(refine.bonus / 100), overrefine, buffAtk,
      matk: weaponMatk, element: weaponElement, arrowElement, weight: weaponItem?.weight ?? 0 },
    shieldWeight: shield?.weight ?? 0,
    batk, eatk: bonuses.get("bBaseAtk"), arrowAtk,
    atkRate: bonuses.get("bAtkRate"), matkMin, matkMax, patk, smatk, cri, crate, hit, flee, flee2,
    def, def2, mdef: bonuses.get("bMdef"),
    mdef2, res, mres, maxHp: Math.trunc(maxHp), maxSp: Math.trunc(maxSp),
    aspd: Math.trunc((2000 - motion) / 10), attackDelay: 2 * motion, ranged,
  };
}
