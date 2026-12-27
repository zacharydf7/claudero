// Damage a character deals to a monster, following battle.cpp's renewal layers (battle_calc_weapon_attack and
// battle_calc_magic_attack): the expected damage of one attack or cast, and each layer's share of it.

import { atLevel, type Game, type MonsterData, type SkillData } from "./game.ts";
import { ACCOUNT_CAP, type Build, type Status, summonerPoints } from "./status.ts";

/** A monster as a target, with the renewal status status_calc_misc gives it. */
export type Target = {
  monster: MonsterData;
  level: number;
  def: number;
  def2: number;
  mdef: number;
  mdef2: number;
  res: number;
  mres: number;
  flee: number;
  luk: number;
  race: string;
  raceGroups: string[];
  size: string;
  element: string;
  elementLevel: number;
  boss: boolean;
  damageTaken: number;
};

export function targetOf(monster: MonsterData): Target {
  const level = monster.level ?? 1;
  return {
    monster, level, def: monster.def ?? 0, def2: Math.trunc((level + (monster.vit ?? 0)) / 2),
    mdef: monster.mdef ?? 0, mdef2: Math.trunc(((monster.int ?? 0) + level) / 4), res: monster.res ?? 0,
    mres: monster.mres ?? 0, flee: level + (monster.agi ?? 0) + 100, luk: monster.luk ?? 0,
    // mob_db spells it both ways; the RC_ constant is RC_DemiHuman.
    race: monster.race === "Demihuman" ? "DemiHuman" : monster.race,
    raceGroups: monster.raceGroups ?? [], size: monster.size, element: monster.element,
    elementLevel: monster.elementLevel, boss: monster.class === "Boss", damageTaken: monster.damageTaken ?? 100,
  };
}

/** The target's RES or MRES after the character's bonus that ignores a share of it, which the server caps. */
function resistance(game: Game, status: Status, target: Target, magic: boolean): number {
  const ignored = status.bonuses.with(magic ? "bIgnoreMResRaceRate" : "bIgnoreResRaceRate", raceKey(target.race), ALL.race);
  const left = magic ? target.mres : target.res;
  return Math.trunc(left - left * Math.min(ignored, game.data.battle.max_res_mres_ignored) / 100);
}

/** What a skill's ratio and constant formulas can read: calculateSkillRatio's inputs. */
export type SkillContext = {
  level: number;
  status: Status;
  target: Target;
  /** The build's buffs that are up, by SC_ name, with their level. */
  sc: Record<string, number>;
};

/** How the calculator treats one damaging skill. */
export type SkillModel = {
  name: string;
  /** calculateSkillRatio: takes the ratio before the skill (100 plus bSkillRatio) and returns it after. */
  ratio: (base: number, c: SkillContext) => number;
  /** Hits per cast when the skill doesn't follow skill_db's HitCount. */
  hits?: (c: SkillContext) => number;
  /** Flat ATK a weapon skill adds as mastery ATK (masteryAtk), before the rates and the ratio. */
  mastery?: (c: SkillContext) => number;
  /** Flat damage: added after the ratio for weapon skills (battle_calc_skill_constant_addition), and to MATK before
   * cards and the ratio for magic. */
  constant?: (c: SkillContext) => number;
  /** Flat damage a weapon skill adds last, which DEF, elements, crits and bonuses don't change. */
  flat?: (c: SkillContext) => number;
  /** What the skill uses in place of all the character's ATK. */
  base?: (c: SkillContext) => number;
  /** Targets an area skill hits at once, for area damage: the calculator reports damage to one of them. */
  area?: boolean;
  /** Strikes again every interval for as long as it lasts, and the next cast waits for its end. "second" repeats only
   * the second hit. */
  lasting?: boolean | "second";
  /** Milliseconds a mastery adds to how long it lasts. */
  longer?: (skills: Record<string, number>) => number;
  /** Flat Neutral damage each interval adds, for a skill whose own hit lands once. */
  burn?: (c: SkillContext) => number;
  /** Whether a skill that can crit does so with this weapon and these buffs. */
  crits?: (c: SkillContext) => boolean;
  /** The element, when the skill's code sets another than skill_db's: "Arrow" for the arrow's. */
  element?: string;
  /** A hit that follows the first with its own ratio, element and hit count. */
  second?: Pick<SkillModel, "ratio" | "element" | "hits">;
};

export type DamageResult = {
  /** Expected damage of one attack or cast, all hits included, after the target's damage taken. */
  damage: number;
  hits: number;
  /** The chance it lands, 0 to 1. */
  hitChance: number;
  critChance: number;
  /** The physical layers in percent, or magic ones, for the build check page. */
  layers: Record<string, number>;
};

/** Averages f over the whole numbers from min to max, sampling at most 17 of them evenly: damage is close to linear
 * in the roll, so more samples don't move the average. */
function average(min: number, max: number, f: (x: number) => number): number {
  if (max <= min) return f(min);
  const steps = Math.min(max - min, 16);
  let total = 0;
  for (let i = 0; i <= steps; i++) total += f(Math.round(min + (max - min) * i / steps));
  return total / (steps + 1);
}

function attr(game: Game, damage: number, element: string, target: Target): number {
  const ratio = Math.max(0, game.attribute(element, target.element, target.elementLevel));
  return damage - Math.trunc(damage * (100 - ratio) / 100);
}

/** Whether a spear user rides, which helps spears: it has the full training, so a mount costs no attack speed. */
export function mounted(status: Status): boolean {
  const { KN_CAVALIERMASTERY: peco = 0, RK_DRAGONTRAINING: dragon = 0 } = status.build.skills;
  return ["1hSpear", "2hSpear"].includes(status.weapon.type) && (peco >= 5 || dragon >= 5);
}

/** battle_addmastery on renewal: flat ATK from weapon masteries and race skills, untouched by element and cards. */
function mastery(status: Status, target: Target): number {
  const skill = (name: string) => status.build.skills[name] ?? 0;
  const level = status.build.baseLevel;
  let damage = 0;
  if (skill("AL_DEMONBANE") && (target.race === "Demon" || target.element === "Undead")) {
    damage += Math.trunc(skill("AL_DEMONBANE") * (level / 20 + 3));
  }
  if (["Brute", "Plant", "Fish"].includes(target.race)) damage += 5 * skill("RA_RANGERMAIN");
  if (["Fire", "Earth"].includes(target.element)) damage += 10 * skill("NC_RESEARCHFE");
  damage += 15 * skill("NC_MADOLICENCE");
  if (["Insect", "Brute"].includes(target.race)) damage += 4 * skill("HT_BEASTBANE");
  damage += 2 * skill("BS_WEAPONRESEARCH");
  const breakthrough = skill("NV_BREAKTHROUGH");
  damage += 15 * breakthrough + (breakthrough > 4 ? 25 : 0);
  // Zen fills at least 10 spheres before each Hundred Beads throw.
  damage += 3 * Math.max(status.bonuses.get("bHundredBeads") ? 10 : 0, status.build.spheres ?? 0);
  switch (status.weapon.type) {
    case "1hSword":
      damage += 3 * skill("AM_AXEMASTERY");
      damage += 4 * skill("SM_SWORD") + 10 * skill("GN_TRAINING_SWORD");
      break;
    case "Dagger":
      damage += 4 * skill("SM_SWORD") + 10 * skill("GN_TRAINING_SWORD");
      break;
    case "2hSword":
      damage += 4 * skill("SM_TWOHAND");
      break;
    case "1hSpear":
    case "2hSpear":
      damage += (mounted(status) ? 5 : 4) * skill("KN_SPEARMASTERY") + (skill("RK_DRAGONTRAINING") ? 10 * skill("KN_SPEARMASTERY") : 0);
      break;
    case "1hAxe":
    case "2hAxe":
      damage += 3 * skill("AM_AXEMASTERY") + 5 * skill("NC_TRAININGAXE");
      break;
    case "Mace":
    case "2hMace":
      damage += 3 * skill("PR_MACEMASTERY") + 4 * skill("NC_TRAININGAXE");
      break;
    case "Fist":
      damage += 10 * skill("TK_RUN") + 3 * skill("MO_IRONHAND");
      break;
    case "Knuckle":
      damage += 3 * skill("MO_IRONHAND");
      break;
    case "Musical":
      damage += 3 * skill("BA_MUSICALLESSON");
      break;
    case "Whip":
      damage += 3 * skill("DC_DANCINGLESSON");
      break;
    case "Book":
      damage += 3 * skill("SA_ADVANCEDBOOK");
      break;
    case "Katar":
      damage += 3 * skill("AS_KATAR");
      break;
  }
  if (skill("BS_HILTBINDING")) damage += 4;
  return damage;
}

const ALL = { race: "RC_All", ele: "Ele_All", size: "Size_All", class: "Class_All" };

function raceKey(race: string): string {
  return `RC_${race}`;
}

/** What battle_calc_cardfix multiplies an attacking player's weapon and equipment ATK by (on renewal), in tenths of a
 * percent. */
function weaponCardfix(status: Status, target: Target, ignoreElement: boolean, arrows: boolean,
  layers: Record<string, number>): number {
  const b = status.bonuses;
  const pick = (name: string, key: string, all: string) =>
    arrows ? b.withArrows(name, key, all) : b.with(name, key, all);
  const race = pick("bAddRace", raceKey(target.race), ALL.race);
  const ele = ignoreElement ? 0 : pick("bAddEle", `Ele_${target.element}`, ALL.ele);
  const size = pick("bAddSize", `Size_${target.size}`, ALL.size);
  const cls = pick("bAddClass", target.boss ? "Class_Boss" : "Class_Normal", ALL.class);
  const race2 = target.raceGroups.map((group) => b.get("bAddRace2", `RC2_${group}`));
  const byId = b.get("bAddDamageClass", String(target.monster.id));
  let fix = 1000;
  for (const value of [race, ele, size, ...race2, cls, byId]) fix = Math.trunc(fix * (100 + value) / 100);
  Object.assign(layers, { race, element: ele, size, class: cls });
  return Math.max(0, fix);
}

function magicCardfix(status: Status, target: Target, damage: number, element: string, ignoreElement: boolean,
  layers: Record<string, number>): number {
  const b = status.bonuses;
  const size = b.with("bMagicAddSize", `Size_${target.size}`, ALL.size);
  const race2 = target.raceGroups.reduce((sum, group) => sum + b.get("bMagicAddRace2", `RC2_${group}`), 0) +
    b.get("bAddMagicDamageClass", String(target.monster.id));
  const ele = ignoreElement ? 0 : b.with("bMagicAddEle", `Ele_${target.element}`, ALL.ele);
  const atkEle = ignoreElement ? 0 : b.with("bMagicAtkEle", `Ele_${element}`, ALL.ele);
  const race = b.with("bMagicAddRace", raceKey(target.race), ALL.race);
  const cls = b.with("bMagicAddClass", target.boss ? "Class_Boss" : "Class_Normal", ALL.class);
  for (const fix of [size, race2, ele, atkEle, race, cls]) {
    damage = damage - Math.trunc(damage * (100 - Math.max(0, 100 + fix)) / 100);
  }
  Object.assign(layers, { race, element: ele, size, class: cls, skillElement: atkEle });
  return damage;
}

/**
 * The chance a physical attack lands (is_attack_hitting, renewal): HIT - FLEE with the skills' hidden HIT, 5% to 100%.
 * Leaves out the HIT single skills add (modifyHitRate).
 */
function hitChance(status: Status, target: Target, critical: boolean, ignoreFlee: boolean): number {
  if (critical || ignoreFlee) return 1;
  const skill = (name: string) => status.build.skills[name] ?? 0;
  let rate = status.hit - target.flee + skill("AC_VULTURE");
  rate += Math.trunc(rate * 2 * skill("BS_WEAPONRESEARCH") / 100);
  if (["1hSword", "Dagger"].includes(status.weapon.type)) rate += 3 * skill("GN_TRAINING_SWORD");
  return Math.min(100, Math.max(5, rate)) / 100;
}

/** Skills that crit half as often (is_attack_critical). */
const HALF_CRIT = new Set(["ASC_BREAKER", "GC_CROSSIMPACT", "SHC_SAVAGE_IMPACT", "SHC_ETERNAL_SLASH", "SHC_CROSS_SLASH",
  "SHC_IMPACT_CRATER"]);

/** Whether Tenfold Fury's Fist of Fury (bFistOfFury) makes the skill critical: Throw Spirit Sphere, under Fury. */
const furious = (status: Status, skill?: string) => skill === "MO_FINGEROFFENSIVE" &&
  status.bonuses.get("bFistOfFury") > 0 && (status.build.buffs?.SC_EXPLOSIONSPIRITS ?? 0) > 0;

/**
 * The chance an attack crits (is_attack_critical): CRI less twice the target's LUK, in tenths of a percent, with the
 * changes some skills make. bCriticalLong counts on plain ranged attacks only.
 */
export function critChance(status: Status, target: Target, skill?: string, level = 1): number {
  if (skill === "LG_PINPOINTATTACK") return 1;
  if (furious(status, skill)) return 1;
  let cri = status.cri + status.bonuses.with("bCriticalAddRace", raceKey(target.race), ALL.race) * 10 +
    (!skill && status.ranged ? status.bonuses.get("bCriticalLong") * 10 : 0) - target.luk * 2;
  if (skill && HALF_CRIT.has(skill)) cri = Math.trunc(cri / 2);
  else if (skill === "SN_SHARPSHOOTING") cri += 300;
  else if (skill === "NJ_KIRIKAGE") cri += 250 + 50 * level;
  return Math.min(1, Math.max(0, cri / 1000));
}

/** Skills battle_range_type counts as ranged or melee whatever their range. */
const LONG_SKILLS = new Set(["KN_BRANDISHSPEAR", "SR_RAMPAGEBLASTER", "BO_ACIDIFIED_ZONE_WATER_ATK",
  "BO_ACIDIFIED_ZONE_FIRE_ATK", "BO_ACIDIFIED_ZONE_GROUND_ATK", "BO_ACIDIFIED_ZONE_WIND_ATK",
  "NW_THE_VIGILANTE_AT_NIGHT", "SS_KUNAIKAITEN", "SS_KUNAIKUSSETSU", "SS_HITOUAKUMU"]);
const SHORT_SKILLS = new Set(["NJ_KIRIKAGE", "GC_CROSSIMPACT", "DK_SERVANT_W_PHANTOM", "SHC_SAVAGE_IMPACT",
  "SHC_FATAL_SHADOW_CROW", "MT_RUSH_QUAKE", "MT_RUSH_STRIKE", "ABC_UNLUCKY_RUSH", "ABC_CHASING_BREAK", "SS_SHIMIRU",
  "SKE_STAR_LIGHT_KICK"]);

/** The skills that count the cannonball's ATK as mastery ATK. Others that use ammo count its ATK as equipment ATK. */
const CANNONS = new Set(["GN_CARTCANNON", "NC_ARMSCANNON"]);

/** The skills that gain from the target's DEF instead of losing to it (is_attack_piercing). */
const PIERCING = new Set(["MO_INVESTIGATE", "RL_MASS_SPIRAL"]);

/** Skills whose damage also meets the target as Neutral after the weapon's element (battle_calc_element_damage). */
const NEUTRAL_AGAIN = new Set(["MO_INVESTIGATE", "MO_EXTREMITYFIST", "MC_CARTREVOLUTION", "HW_MAGICCRASHER",
  "SR_FALLENEMPIRE", "SR_GATEOFHELL"]);

/** battle_range_type for a player's skill: under 4 cells is melee, with the exceptions it lists. */
function rangedSkill(status: Status, name: string, range: number): boolean {
  if (LONG_SKILLS.has(name)) return true;
  if (SHORT_SKILLS.has(name)) return false;
  if (["CD_EFFLIGO", "CD_PETITIO"].includes(name) && ["Mace", "2hMace"].includes(status.weapon.type)) return true;
  if (["DK_HACKANDSLASHER", "DK_HACKANDSLASHER_ATK"].includes(name) &&
    ["1hSpear", "2hSpear"].includes(status.weapon.type)) return true;
  if (name === "ABC_HIT_AND_SLIDING" && status.weapon.type === "Bow") return true;
  return range >= 4;
}

/** Whether an attack counts as ranged: a player's skill at a level, or without one, the weapon's plain attacks. */
export function attackIsRanged(game: Game, status: Status, skill?: string, level = 1): boolean {
  return skill ? rangedSkill(status, skill, Math.abs(atLevel(game.skill(skill).range, level, 1))) : status.ranged;
}

/** The Warg attacks bLongAtkRate doesn't raise. */
const WUG_ATTACKS = new Set(["RA_WUGBITE", "RA_WUGSTRIKE"]);

/** Skills masteries and the ATK % of buffs don't raise (battle_skill_stacks_masteries_vvs). */
const NO_MASTERY = new Set(["PA_SHIELDCHAIN", "CR_SHIELDBOOMERANG", "AM_ACIDTERROR", "MO_INVESTIGATE",
  "MO_EXTREMITYFIST", "PA_SACRIFICE", "RK_DRAGONBREATH", "RK_DRAGONBREATH_WATER", "NC_SELFDESTRUCTION",
  "LG_SHIELDPRESS", "LG_EARTHDRIVE"]);
/** Skills Enchant Deadly Poison's ATK rate skips (battle_attack_sc_bonus). */
const NO_EDP = new Set(["TF_SPRINKLESAND", "AS_SPLASHER", "ASC_METEORASSAULT", "AS_GRIMTOOTH", "AS_VENOMKNIFE"]);

/**
 * What the account layer adds to a hit, in % (battle_account_damage): its bonuses that apply, up to the cap. Magic
 * gives the spell's element.
 */
function accountDamage(status: Status, target: Target, hit: { ranged: boolean; crit: boolean } | { element: string }):
  number {
  const magic = "element" in hit;
  const known = status.build.account;
  if (known) {
    const rate = magic ? known.magic : (hit.ranged ? known.ranged : known.melee) + (hit.crit ? known.crit : 0);
    return Math.min(ACCOUNT_CAP, rate);
  }
  const b = status.account;
  const cls = target.boss ? "Class_Boss" : "Class_Normal";
  const prefix = magic ? "bMagicAdd" : "bAdd";
  const against = b.with(`${prefix}Race`, raceKey(target.race), ALL.race) +
    b.with(`${prefix}Ele`, `Ele_${target.element}`, ALL.ele) +
    b.with(`${prefix}Size`, `Size_${target.size}`, ALL.size) + b.with(`${prefix}Class`, cls, ALL.class);
  const own = magic ? b.get("bMatkRate") + b.with("bMagicAtkEle", `Ele_${hit.element}`, ALL.ele)
    : b.get("bAtkRate") + b.get(hit.ranged ? "bLongAtkRate" : "bShortAtkRate") +
      (hit.crit ? b.get("bCritAtkRate") : 0);
  return Math.min(ACCOUNT_CAP, against + own);
}

/** Expected damage of one physical attack or weapon skill against the target. */
export function weaponDamage(game: Game, status: Status, target: Target, skill?: SkillModel, level = 1,
  forceCritical?: boolean): DamageResult {
  const data = skill ? game.skill(skill.name) : undefined;
  const flags = new Set(data?.damageFlags ?? []);
  const ignoreElement = flags.has("IgnoreElement");
  const pierces = PIERCING.has(skill?.name ?? "");
  const ignoreDef = flags.has("IgnoreDefense") ||
    skill?.name === "RK_WINDCUTTER" && status.weapon.type === "2hSword" ||
    skill?.name === "NW_THE_VIGILANTE_AT_NIGHT" && status.weapon.type === "Gatling" ||
    skill?.name === "NW_ONLY_ONE_BULLET" && status.weapon.type === "Revolver";
  const sc = status.build.buffs ?? {};
  const context: SkillContext = { level, status, target, sc };
  const canCrit = !skill || flags.has("Critical") && (skill.crits?.(context) ?? true) || furious(status, skill.name);
  const crit = canCrit ? (forceCritical ?? false) : false;
  const ranged = attackIsRanged(game, status, skill?.name, level);
  // Ammo and the bonuses it gives only count for a skill that uses it up, whatever weapon is worn.
  const arrows = skill ? Boolean(data?.ammo) : status.ranged;
  // Phantasmic Arrow counts the arrow's ATK without using one up (is_skill_using_arrow).
  const ammoAtk = arrows || skill?.name === "HT_PHANTASMIC" ? status.arrowAtk : 0;
  const cannon = CANNONS.has(skill?.name ?? "");
  const own = !skill ? "Weapon" : skill.element ?? atLevel(data?.element, level, "Neutral");
  const weaponElement = own === "Arrow" ? status.weapon.arrowElement ?? "Neutral" : own !== "Weapon" ? String(own)
    : (arrows && status.weapon.arrowElement) || status.weapon.element;
  const layers: Record<string, number> = {};

  const w = status.weapon;
  const main = status.ranged ? status.stats.dex : status.stats.str;
  const watk = w.atk + w.refineAtk + w.buffAtk;
  const variance = 5 * w.atk * w.level / 100;
  const statBonus = w.atk * main / 200;
  const atkMin = w.level ? Math.max(0, Math.trunc(watk - variance + statBonus)) : watk;
  const atkMax = w.level ? Math.min(65535, Math.trunc(watk + variance + statBonus)) : watk;
  const noSizeFix = status.bonuses.get("bNoSizeFix") > 0 || sc.SC_WEAPONPERFECTION > 0;
  // A mounted spear hits Medium targets like Large ones.
  const sizeFix = noSizeFix ? 100
    : game.sizeFix(w.type, target.size === "Medium" && mounted(status) ? "Large" : target.size);

  // Kihop raises every part of ATK but ATK % by 20% a level on renewal (battle_calc_skill_base_damage).
  const kihop = (atk: number) => atk + Math.trunc(atk * 20 * (status.build.skills.TK_POWER ?? 0) / 100);
  const base = skill?.base?.(context);
  const statusAtk = base === undefined ? kihop(attr(game, status.batk, "Neutral", target) * 2) : 0;
  const equipRaw = base === undefined ? status.eatk + (cannon ? 0 : ammoAtk) : 0;
  const stacks = !NO_MASTERY.has(skill?.name ?? "");
  const masteryAtk = stacks ? kihop(mastery(status, target) + (skill?.mastery?.(context) ?? 0) +
    10 * (sc.SC_GN_CARTBOOST ?? 0)) +
    (cannon ? attr(game, ammoAtk, weaponElement, target) : 0) : 0;
  // Buffs to the skill ratio (battle_calc_attack_skill_ratio), which plain attacks get too.
  const skillRatioBase = 100 + status.bonuses.get("bSkillRatio") + 5 * (sc.SC_OVERTHRUST ?? 0) +
    20 * (sc.SC_MAXOVERTHRUST ?? 0) +
    (stacks ? (sc.SC_CONCENTRATION ? 5 + 2 * sc.SC_CONCENTRATION : 0) + 2 * (sc.SC_TRUESIGHT ?? 0) : 0);
  const ratio = skill ? skill.ratio(skillRatioBase, context) : skillRatioBase;
  const spiral = skill?.name === "LK_SPIRALPIERCE";
  const constant = skill?.constant?.(context) ?? 0;
  const flat = skill?.flat?.(context) ?? 0;
  const skillAtk = skill ? status.bonuses.get("bSkillAtk", skill.name) +
    status.bonuses.get("bSkillAtk", String(data?.id)) : 0;

  const account = accountDamage(status, target, { ranged, crit });
  // The bonuses are the same for every roll, and there can be hundreds.
  const cardfix = flags.has("IgnoreAtkCard") ? 1000 : weaponCardfix(status, target, ignoreElement, arrows, layers);
  const withCards = (atk: number) => atk - Math.trunc(atk * (1000 - cardfix) / 1000);
  const critRate = status.bonuses.get("bCritAtkRate");
  const nonCritRate = status.bonuses.get("bNonCritAtkRate");
  const rangeRate = status.bonuses.get(ranged ? "bLongAtkRate" : "bShortAtkRate");
  const ignore = Math.min(100, status.bonuses.with("bIgnoreDefRaceRate", raceKey(target.race), ALL.race) +
    status.bonuses.with("bIgnoreDefClassRate", target.boss ? "Class_Boss" : "Class_Normal", ALL.class));
  const res = flags.has("SimpleDefense") ? 0 : resistance(game, status, target, false);
  const one = (roll: number, overrefine: number): number => {
    const weaponRaw = base ?? Math.trunc((roll + overrefine) * sizeFix / 100);
    // Enchant Deadly Poison adds 25% of weapon ATK as Poison damage (SC_SUB_WEAPONPROPERTY).
    const poison = sc.SC_EDP ? attr(game, Math.trunc(weaponRaw * 25 / 100), "Poison", target) : 0;
    let weaponAtk = attr(game, weaponRaw + poison, weaponElement, target);
    let equipAtk = attr(game, equipRaw, weaponElement, target);
    const percentAtk = base === undefined ? Math.trunc((weaponAtk + equipAtk) * status.atkRate / 100) : 0;
    weaponAtk = kihop(weaponAtk);
    equipAtk = kihop(equipAtk);
    // Stave Crasher adds a MATK roll, like magic's (battle_calc_weapon_attack).
    if (skill?.name === "HW_MAGICCRASHER") {
      weaponAtk += Math.trunc((status.matkMin + Math.max(status.matkMin, status.matkMax - 1)) / 2);
    }
    // Spiral Pierce puts all its ATK and the weapon's weight into equipment ATK, at a rate for the target's size.
    if (spiral) {
      equipAtk = Math.trunc((statusAtk + weaponAtk + equipAtk + Math.trunc(w.weight / 10)) * 70 / 100);
      equipAtk = Math.trunc(equipAtk * { Small: 130, Medium: 115, Large: 100 }[target.size]! / 100);
      weaponAtk = 0;
    }
    weaponAtk = withCards(weaponAtk);
    equipAtk = withCards(equipAtk);
    // Buffs to weapon and equipment ATK come after cards (battle_attack_sc_bonus).
    if (sc.SC_GATLINGFEVER) equipAtk += 20 + 10 * sc.SC_GATLINGFEVER;
    if (sc.SC_EDP && !NO_EDP.has(skill?.name ?? "")) {
      weaponAtk = Math.trunc(weaponAtk * (250 + 30 * sc.SC_EDP) / 100);
      equipAtk = Math.trunc(equipAtk * (250 + 30 * sc.SC_EDP) / 100);
    }
    let damage = (spiral ? 0 : statusAtk) + weaponAtk + equipAtk + percentAtk;
    damage = Math.floor(damage * (100 + status.patk) / 100);
    damage += masteryAtk;
    if (crit) damage += Math.floor(damage * critRate / (skill ? 200 : 100));
    else if (!data?.flags?.includes("IgnoreNonCritAtkBonus")) {
      damage += Math.trunc(damage * nonCritRate / 100);
    }
    if (!ranged || !WUG_ATTACKS.has(skill?.name ?? "")) damage += Math.trunc(damage * rangeRate / 100);
    damage = Math.trunc(damage * ratio / 100);
    damage += constant;
    if (w.type === "Katar" && status.build.skills.ASC_KATAR) {
      damage += Math.trunc(damage * (10 + 2 * status.build.skills.ASC_KATAR) / 100);
    }
    if (ranged && status.build.skills.SU_POWEROFLIFE && summonerPoints(status.build.skills, "life") >= 20) {
      damage += Math.trunc(damage * 20 / 100);
    }
    if (res > 0) damage -= Math.trunc(res / (res + 400) * 0.8 * damage);
    if (!ignoreDef) {
      // Expiatio cuts what the bonuses leave.
      const left = (def: number) =>
        Math.trunc((def - Math.trunc(def * ignore / 100)) * (100 - 5 * (sc.SC_EXPIATIO ?? 0)) / 100);
      const [def1, def2] = [left(target.def), left(target.def2)];
      damage = pierces ? damage + Math.trunc(def1 * ratio / 200)
        : flags.has("SimpleDefense") ? damage - def1 - def2
        : Math.trunc(damage * (4000 + def1) / (4000 + 10 * def1)) - def2;
    }
    if (sc.SC_AURABLADE) damage += (3 + sc.SC_AURABLADE) * status.build.baseLevel;
    damage = Math.max(1, damage);
    if (skill?.name === "AS_SONICBLOW" && status.build.skills.AS_SONICACCEL) damage += Math.trunc(damage * 90 / 100);
    if (skillAtk) damage += Math.trunc(damage * skillAtk / 100);
    if (NEUTRAL_AGAIN.has(skill?.name ?? "")) damage = attr(game, damage, "Neutral", target);
    if (crit) damage = Math.floor(damage * (1.4 + 0.01 * status.crate));
    return Math.trunc(damage * (100 + account) / 100) + flat;
  };
  const overrefineAverage = (roll: number) =>
    w.overrefine > 0 ? average(1, w.overrefine, (o) => one(roll, o)) : one(roll, 0);
  // Last Rite's Unbroken Will (bBreakerWill) always rolls the weapon's highest ATK for Soul Destroyer.
  const highest = crit || sc.SC_MAXIMIZEPOWER > 0 || skill?.name === "ASC_BREAKER" && status.bonuses.get("bBreakerWill") > 0;
  const perHit = highest ? overrefineAverage(atkMax) : average(atkMin, atkMax, overrefineAverage);
  const div = skill?.hits?.(context) ?? (atLevel(data?.hits, level, 1) as number);
  const hits = Math.max(1, Math.abs(div));
  let damage = div > 0 ? perHit * div : perHit;
  damage = Math.max(1, Math.trunc(damage * target.damageTaken / 100));
  Object.assign(layers, { atkRate: status.atkRate, patk: status.patk, ratio, skillAtk,
    critAtkRate: crit ? critRate : 0, rangeRate });
  return { damage, hits, hitChance: hitChance(status, target, crit, flags.has("IgnoreFlee")),
    critChance: canCrit ? critChance(status, target, skill?.name, level) : 0, layers };
}

/** Expected damage of one magic skill cast against the target. */
export function magicDamage(game: Game, status: Status, target: Target, skill: SkillModel, level: number): DamageResult {
  const data = game.skill(skill.name);
  const flags = new Set(data.damageFlags ?? []);
  const ignoreElement = flags.has("IgnoreElement");
  const element = skill.element ?? String(atLevel(data.element, level, "Neutral"));
  const skillElement = element === "Weapon" ? status.weapon.element
    : element === "Arrow" ? status.weapon.arrowElement ?? "Neutral" : element;
  const context: SkillContext = { level, status, target, sc: status.build.buffs ?? {} };
  const layers: Record<string, number> = {};
  const ratio = skill.ratio(100 + status.bonuses.get("bSkillRatio"), context);
  const skillAtk = status.bonuses.get("bSkillAtk", skill.name) + status.bonuses.get("bSkillAtk", String(data.id));
  const constant = skill.constant?.(context) ?? 0;
  const ignoreMdef = Math.min(100, status.bonuses.with("bIgnoreMdefRaceRate", raceKey(target.race), ALL.race) +
    status.bonuses.with("bIgnoreMdefClassRate", target.boss ? "Class_Boss" : "Class_Normal", ALL.class) +
    5 * (context.sc.SC_EXPIATIO ?? 0));
  const account = accountDamage(status, target, { element: skillElement });
  const mres = resistance(game, status, target, true);
  const one = (matk: number): number => {
    let damage = magicCardfix(status, target, matk + constant, skillElement, ignoreElement, layers);
    if (status.weapon.type === "2hStaff" && status.build.skills.AG_TWOHANDSTAFF) {
      damage += Math.trunc(damage * status.build.skills.AG_TWOHANDSTAFF / 100);
    }
    if (status.smatk > 0) damage += Math.trunc(damage * status.smatk / 100);
    damage = Math.trunc(damage * ratio / 100);
    if (mres > 0) damage -= Math.trunc(mres / (mres + 400) * 0.8 * damage);
    const mdef = Math.max(0, target.mdef - target.mdef * ignoreMdef / 100);
    damage = Math.trunc(damage * (1000 + mdef) / (1000 + mdef * 10)) - target.mdef2;
    damage = Math.trunc(damage * (100 + account) / 100);
    if (skillAtk) damage = Math.trunc(damage + damage * skillAtk / 100);
    if (!ignoreElement) damage = attr(game, damage, skillElement, target);
    return damage;
  };
  // The roll is matk_min + rnd() % (matk_max - matk_min), so the top value never comes up.
  const perHit = average(status.matkMin, Math.max(status.matkMin, status.matkMax - 1), one);
  const div = skill.hits?.(context) ?? (atLevel(data.hits, level, 1) as number);
  const hits = Math.max(1, Math.abs(div));
  let damage = div > 0 ? perHit * div : perHit;
  damage = Math.max(1, Math.trunc(damage * target.damageTaken / 100));
  Object.assign(layers, { matkRate: status.bonuses.get("bMatkRate"), smatk: status.smatk, ratio, skillAtk });
  return { damage, hits, hitChance: 1, critChance: 0, layers };
}

/** One skill's damage, physical or magic as skill_db types it. */
export function skillDamage(game: Game, status: Status, target: Target, skill: SkillModel, level: number,
  critical?: boolean): DamageResult {
  return game.skill(skill.name).type === "Magic" ? magicDamage(game, status, target, skill, level)
    : weaponDamage(game, status, target, skill, level, critical);
}

/** Expected damage of one attack or cast: misses count as nothing, and crits are weighed by their chance. */
export function expectedDamage(game: Game, status: Status, target: Target, skill?: SkillModel, level = 1): number {
  const hit = (critical: boolean) => skill ? skillDamage(game, status, target, skill, level, critical)
    : weaponDamage(game, status, target, undefined, 1, critical);
  const normal = hit(false);
  const once = normal.critChance * hit(true).damage + (1 - normal.critChance) * normal.hitChance * normal.damage;
  if (!skill) return once;
  const second = skill.second
    ? expectedDamage(game, status, target, { name: skill.name, area: skill.area, ...skill.second }, level) : 0;
  const context = { level, status, target, sc: status.build.buffs ?? {} };
  const strikes = skill.lasting || skill.burn ?
    ticks(game.skill(skill.name), lastsFor(game, status.build, skill, level)) : 1;
  const echo = 1 + strikesAgain(status, skill.name) / 100;
  return once * echo * (skill.lasting === true ? strikes : 1) + second * (skill.lasting ? strikes : 1) +
    attr(game, skill.burn?.(context) ?? 0, "Neutral", target) * strikes;
}

/** The Summoner's skills that can strike the target again, by a chance that grows with the level (skill_attack). */
const PAW_AGAIN = new Set(["SU_BITE", "SU_SCRATCH", "SU_SV_STEMSPEAR", "SU_SCAROFTAROU", "SU_PICKYPECK"]);

/** The chance in % that a cast strikes the target once more: Last Rite's Soul Echo (bSkillEcho) or the Summoner's own. */
function strikesAgain(status: Status, skill: string): number {
  const level = status.build.baseLevel;
  const own = PAW_AGAIN.has(skill) && level > 29 ? Math.min(100, Math.trunc(10 * level / 30)) : 0;
  return own + status.bonuses.get("bSkillEcho", skill);
}

/** How often a lasting ground skill strikes: the server checks them every 100 ms. */
function ticks(data: SkillData, lasts: number): number {
  return Math.ceil(lasts / (Math.ceil((data.interval ?? 0) / 100) * 100));
}

/** Milliseconds the build's lasting skill stays. */
export function lastsFor(game: Game, build: Build, skill: SkillModel, level: number): number {
  return atLevel(game.skill(skill.name).lasts, level, 0) + (skill.longer?.(build.skills) ?? 0);
}
