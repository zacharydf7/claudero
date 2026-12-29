// The benchmark builds PROGRESSION.md measures each band with (Definitions): fresh, invested and capped, for every
// class in every band, and the power numbers the band's window checks: DPS and seconds to kill against the ordinary
// monsters of the band's maps, and EHP against their attacks.

import { atLevel, type Game, type ItemData, type MonsterData, type SkillData as GameSkill } from "./game.ts";
import { expectedDamage, lastsFor, type SkillModel, targetOf, type Target } from "./battle.ts";
import { STATE_ENDS, withSelfBuffs } from "./buffs.ts";
import { LAYERS, layerValues, type LayerTarget } from "./layers.ts";
import { SKILLS } from "./skills.ts";
import { type BonusCall } from "./script.ts";
import {
  ACCOUNT_CAP, type Build, computeStatus, type Equipped, ownMastery, RANGED_WEAPONS, refineScales, type Slot,
  type Stat, STATS, type Status, trainedClass,
} from "./status.ts";
import { readFileSync } from "node:fs";
import { dropRange, loadCrafting } from "../crafting.ts";
import { loadSkills, type SkillData, statCost } from "../skills.ts";

export type Band = {
  key: string;
  name: string;
  minLevel: number;
  maxLevel: number;
  /** Which classes play it: first classes in Act 1, second classes in the other acts, third classes up to level 200 and
   * fourth classes after. */
  classes: "first" | "second" | "third" | "fourth";
  /** The most-spawned monster of the band's first map. Fresh builds are measured on the maps it spawns on. */
  entry: number;
  /** The most-spawned monster of the band's last open map, which picks the maps of invested and capped builds. */
  reference: number;
  boss?: number;
};

export type Kit = {
  job: string;
  weapon: string;
  shield?: boolean;
  /** For a staff: one with ATK instead of MATK, as physical Summoners use. */
  physical?: boolean;
  ammo?: string;
  /** How much of the stat cap each stat aims for, relative to the others. */
  stats: Partial<Record<Stat, number>>;
  /** The same for a fourth class's traits and their cap. */
  traits?: Partial<Record<Stat, number>>;
};

export type Kind = "fresh" | "invested" | "capped";

/** A JSON file beside the calculator's modules. */
export const readJson = (name: string) => JSON.parse(readFileSync(new URL(name, import.meta.url), "utf8"));
export const BANDS: Band[] = readJson("./bands.json").bands;
/** The bands past the acts. */
const LATER = BANDS.filter(({ classes }) => classes === "third" || classes === "fourth");
export const KITS: Record<Band["classes"], Kit[]> = readJson("./kits.json");
const crafting = loadCrafting();

/**
 * Assumptions the benchmark builds rest on, each a decision under PROGRESSION.md's rules (the release note lists
 * them): affixes per gear piece at the median of their tier's range, the account layer's share as a % of DPS and EHP,
 * and the highest refine level of any piece (bandRefine gives each band's).
 */
export const ASSUMPTIONS = { affixesPerPiece: 2, accountLayer: { fresh: 10, invested: 10, capped: ACCOUNT_CAP },
  refine: 10 };

/**
 * No band's cap is lower than these: the interim caps the plan started from, and 40 for the other layers. The
 * benchmarks fight a map's ordinary monsters, so they hardly use some layers (Boss damage, race reduction), and their
 * caps alone would cancel ordinary cards.
 */
const CAP_FLOORS: Record<string, number> = { race: 60, magicRace: 60, boss: 30, magicBoss: 30, skill: 100 };
const CAP_FLOOR = 40;
/** The most melee or ranged reduction counts for, whatever the benchmarks have (#185). */
const MAX_ATTACK_DEF_RATE = 40;
/**
 * Caps that don't follow the cap rule. Only the Priest's plain attacks use critical damage, which by the rule would cap
 * every class's at about 250. P.ATK and S.MATK stop at what a level 5 weapon at +20 gives by itself (#237).
 */
const FIXED_CAPS: Record<string, number> = { melee: MAX_ATTACK_DEF_RATE, ranged: MAX_ATTACK_DEF_RATE, critDamage: 60,
  patk: 40, smatk: 40 };

/** The cap rule: 1.5 times the invested build's value, rounded to the nearest 5. */
export function capFor(invested: number): number {
  return Math.round(invested * 1.5 / 5) * 5;
}

/** The item tier a character's rolls use (F_RollTier): tier 1 to level 40, then 70, 98, 149 and 169. */
export function rollTier(level: number): number {
  let tier = 1;
  for (const top of [40, 70, 98, 149, 169]) if (level > top) tier++;
  return Math.min(tier, 6);
}

/** Item job names (item_db's Jobs) for a job: All, the job and the ones it inherits, without underscores. */
function itemJobs(game: Game, job: string): Set<string> {
  const names = [job, ...(game.job(game.jobIds[job.toUpperCase()]).inherits ?? [])];
  const out = new Set<string>(["All"]);
  for (const name of names) {
    const plain = name.replaceAll("_", "");
    out.add(plain);
    if (["Bard", "Dancer", "Minstrel", "Wanderer"].includes(plain)) out.add("BardDancer");
    if (["Kagerou", "Oboro"].includes(plain)) out.add("KagerouOboro");
    if (plain === "Supernovice") out.add("SuperNovice");
  }
  return out;
}

/** Whether only women take the job: the Dancer and Oboro lines. */
export function womenOnly(game: Game, job: string): boolean {
  const names = [job, ...(game.job(game.jobIds[job.toUpperCase()]).inherits ?? [])];
  return names.includes("Dancer") || names.includes("Oboro");
}

/** Whether a job (by name) can wear the item at the level, by its job list and equip level. Whips are for women and
 * instruments for men. */
export function canWear(game: Game, job: string, item: ItemData, level: number): boolean {
  if ((item.equipLevel ?? 0) > level) return false;
  if (["Whip", "Musical"].includes(item.subType!) && womenOnly(game, job) !== (item.subType === "Whip")) return false;
  const jobs = itemJobs(game, job);
  return !item.jobs || item.jobs.some((name) => jobs.has(name));
}

/** The plain gear bases loot rolls on (the Artisan's salvage list). */
const BASES = new Set<number>(crafting.salvage.bases);

/** The best plain base for a slot or weapon type the job can wear at the level, by ATK, MATK or DEF. */
function pickBase(game: Game, level: number, job: string, fits: (item: ItemData) => boolean,
  score: (item: ItemData) => number): ItemData | undefined {
  let best: ItemData | undefined;
  for (const id of BASES) {
    const item = game.items.get(id);
    if (!item || !fits(item) || !canWear(game, job, item, level)) continue;
    if (!best || score(item) > score(best)) best = item;
  }
  return best;
}

/** Spends the level's status points by the kit's weights: each point goes to the stat furthest below its aim. */
export function allocateStats(game: Game, level: number, cap: number, weights: Partial<Record<Stat, number>>) {
  const stats = Object.fromEntries(STATS.map((stat, i) => [stat, i < 6 ? 1 : 0])) as Record<Stat, number>;
  const points = game.data.statPoints[Math.min(level, game.data.statPoints.length) - 1] ?? 0;
  return spend(stats, points, cap, weights, statCost);
}

/** Spends points on the stats by the weights, as allocateStats says. `cost` gives a stat's next point's price. */
function spend(stats: Record<Stat, number>, points: number, cap: number, weights: Partial<Record<Stat, number>>,
  cost: (value: number) => number) {
  const aims = Object.entries(weights) as Array<[Stat, number]>;
  for (;;) {
    let pick: Stat | undefined;
    let lowest = Infinity;
    for (const [stat, weight] of aims) {
      const share = stats[stat] / (weight * cap);
      if (stats[stat] < Math.round(weight * cap) && share < lowest && cost(stats[stat]) <= points) {
        lowest = share;
        pick = stat;
      }
    }
    if (!pick) break;
    points -= cost(stats[pick]);
    stats[pick]++;
  }
  return stats;
}

const MAGIC_WEAPONS = new Set(["Staff", "2hStaff", "Book"]);

/** The affix pool a piece rolls from (F_AffixPool): melee, ranged and magic weapons, armor, accessories. */
function poolOf(slot: Slot, { weapon, physical }: Kit): number {
  if (slot === "EQI_HAND_R") return physical || RANGED_WEAPONS.has(weapon) ? 1 : MAGIC_WEAPONS.has(weapon) ? 2 : 0;
  return slot === "EQI_ACC_L" || slot === "EQI_ACC_R" ? 4 : 3;
}

/**
 * Modeled skills that can't be a build's repeated action, because of what the server asks for before each use
 * (skill_check_condition_castbegin and skill_db's Requires): an earlier combo step, Chain Action, a block, Rolling
 * Cutter's counters, Espa's window, Hiding, Sight, water, 10 charms, a felt map, a PvP map, rage spheres, a
 * Poisoning Weapon, a pile bunker or a run-up. New Moon Kick's second cast only ends what the first began. Asura
 * Strike spends all SP, and Sight Blaster waits for a monster to come close. Phantom Menace and Sensitive Keen only
 * hurt what hides, Haze Slasher hides its caster, the walks need walking, the fire walls knock monsters out, Feint Bomb
 * throws its caster away, and Dissonance deals no damage on Renewal. The Servant Weapon skills throw the swords that plain
 * attacks gather, the Star skills need Twinkling Galaxy around them, and Mayhemic Attack Machine works on an ally.
 * Dancing Knife strikes by itself for two minutes, and Kunai Refraction only sets off kunai that already lie around.
 * Exorcism of Malicious Soul spends every soul held, and Soul Collect brings back three a minute.
 */
const NOT_REPEATABLE = new Set(["MO_CHAINCOMBO", "MO_COMBOFINISH", "CH_TIGERFIST", "CH_CHAINCRUSH", "TK_TURNKICK",
  "TK_STORMKICK", "TK_DOWNKICK", "TK_COUNTER", "SR_FALLENEMPIRE", "SJ_SOLARBURST", "HT_POWER", "MO_EXTREMITYFIST",
  "RG_RAID", "NJ_KIRIKAGE", "RL_QD_SHOT", "SHC_ETERNAL_SLASH", "GC_COUNTERSLASH", "WZ_SIGHTBLASTER", "GC_WEAPONCRUSH",
  "LG_RAGEBURST", "GC_VENOMPRESSURE", "NC_PILEBUNKER", "RA_WUGDASH", "GC_PHANTOMMENACE", "RA_SENSITIVEKEEN",
  "NJ_KASUMIKIRI", "SO_FIREWALK", "SO_ELECTRICWALK", "MG_FIREWALL", "NJ_KAENSIN", "GN_WALLOFTHORN",
  "SC_FEINTBOMB", "BA_DISSONANCE",
  "GC_CROSSRIPPERSLASHER", "SP_SWHOO", "AS_GRIMTOOTH", "WZ_SIGHTRASHER", "WZ_WATERBALL", "KO_KAIHOU",
  "SG_SUN_WARM", "SG_MOON_WARM", "SG_STAR_WARM", "SJ_STAREMPEROR", "SJ_BOOKOFCREATINGSTAR", "SJ_NEWMOONKICK",
  "DK_SERVANT_W_PHANTOM", "DK_SERVANT_W_DEMOL", "SKE_STAR_BURST", "SKE_STAR_CANNON", "MT_A_MACHINE",
  "SHC_DANCING_KNIFE", "SS_KUNAIKUSSETSU", "SOA_EXORCISM_OF_MALICIOUS_SOUL"]);

/**
 * Skills another has to come right before, every time: Full Moon Kick uses up New Moon Kick, Esma needs Estun, and the
 * Inquisitor's third skills use up the mark of a second one.
 */
export const LEADS: Record<string, string> = { SJ_FULLMOONKICK: "SJ_NEWMOONKICK", SL_SMA: "SL_STUN",
  IQ_THIRD_PUNISH: "IQ_SECOND_FAITH", IQ_THIRD_CONSECRATION: "IQ_SECOND_JUDGEMENT",
  IQ_THIRD_FLAME_BOMB: "IQ_SECOND_FLAME" };

/** Skills another has to come before now and then, which the pace leaves out: a mark or a cloud of powder. */
export const OPENERS: Record<string, string> = { IQ_SECOND_FAITH: "IQ_FIRST_BRAND", IQ_SECOND_JUDGEMENT: "IQ_FIRST_BRAND",
  IQ_SECOND_FLAME: "IQ_FIRST_BRAND", SH_HOGOGONG_STRIKE: "SH_HOWLING_OF_CHUL_HO", BO_DUST_EXPLOSION: "BO_MYSTERY_POWDER" };

/** The self-buffs a skill can't be used without, any one of which will do (skill_check_condition_castbegin). */
const NEEDS: Record<string, string[]> = {
  ...Object.fromEntries(["IG_OVERSLASH", "IG_IMPERIAL_CROSS", "IG_RADIANT_SPEAR"]
    .map((name) => [name, ["SC_ATTACK_STANCE"]])),
  ...Object.fromEntries(["SKE_NOON_BLAST", "SKE_SUNSET_BLAST", "SKE_MIDNIGHT_KICK", "SKE_DAWN_BREAK", "SKE_SKY_SUN",
    "SKE_SKY_MOON", "SKE_STAR_LIGHT_KICK"].map((name) => [name, ["SC_SKY_ENCHANT"]])),
  WS_CARTTERMINATION: ["SC_CARTBOOST"],
  IQ_SECOND_FAITH: ["SC_FIRST_FAITH_POWER", "SC_SECOND_JUDGE", "SC_THIRD_EXOR_FLAME"],
  IQ_THIRD_PUNISH: ["SC_FIRST_FAITH_POWER", "SC_SECOND_JUDGE", "SC_THIRD_EXOR_FLAME"],
  IQ_SECOND_JUDGEMENT: ["SC_SECOND_JUDGE", "SC_THIRD_EXOR_FLAME"],
  IQ_THIRD_CONSECRATION: ["SC_SECOND_JUDGE", "SC_THIRD_EXOR_FLAME"],
  IQ_SECOND_FLAME: ["SC_THIRD_EXOR_FLAME"], IQ_THIRD_FLAME_BOMB: ["SC_THIRD_EXOR_FLAME"],
};

/**
 * Each damaging skill the job can learn that the calculator models and a build can repeat, at its top level. A skill
 * that spends AP isn't one: the AP comes in too slowly.
 */
export function attackSkills(game: Game, job: string): Array<{ skill: SkillModel; level: number }> {
  const tree = game.job(game.jobIds[job.toUpperCase()]).skills ?? {};
  return Object.entries(tree)
    .filter(([name]) => SKILLS[name] && !NOT_REPEATABLE.has(name) && game.skill(name).target !== "Passive" &&
      !game.skill(name).ap)
    .map(([name, level]) => ({ skill: SKILLS[name], level }));
}

/** A skill's after-cast delay in ms, after gear and Bragi. */
export const skillDelay = ({ name, delay }: GameSkill, level: number, { bonuses, build }: Status) =>
  Math.max(0, atLevel(delay, level, 0) + bonuses.get("bSkillDelay", name)) *
    Math.max(0, 1 + (bonuses.get("bDelayrate") - 3 * (build.buffs?.SC_POEMBRAGI ?? 0)) / 100);

/** Milliseconds between casts: cast time after DEX and INT, then the longest of after-cast delay, cooldown and motion. */
export function castCycle(game: Game, status: Status, skill: SkillModel | undefined, level: number): number {
  if (!skill) return status.attackDelay;
  const lead = LEADS[skill.name];
  const leadCycle = lead ? castCycle(game, status, SKILLS[lead], status.build.skills[lead]) : 0;
  // Full Moon Kick is instant, so New Moon Kick's cast and cooldown set the pace.
  if (skill.name === "SJ_FULLMOONKICK") return leadCycle;
  const data = game.skill(skill.name);
  const b = status.bonuses;
  const buffs = status.build.buffs ?? {};
  const bragi = buffs.SC_POEMBRAGI ?? 0;
  const fairy = buffs.SC_SOULFAIRY ? (buffs.SC_SOULFAIRY < 3 ? 5 : 7) : 0;
  const statFactor = Math.max(0, 1 - Math.sqrt((status.stats.dex * 2 + status.stats.int) / 530));
  const variable = atLevel(data.cast, level, 0) * statFactor *
    Math.max(0, 1 + (b.get("bVariableCastrate") + b.get("bCastrate") + b.get("bCastrate", skill.name) -
      2 * bragi) / 100) * (buffs.SC_IZAYOI ? 0.5 : 1) * (1 - fairy / 100);
  const fixed = buffs.SC_IZAYOI ? 0 : Math.max(0, atLevel(data.fixedCast, level, 0) + b.get("bSkillFixedCast", skill.name)) *
    Math.max(0, 1 + b.get("bFixedCastrate") / 100);
  const delay = skillDelay(data, level, status);
  const cooldown = Math.max(0, atLevel(data.cooldown, level, 0) + b.get("bSkillCooldown", skill.name));
  // Tenfold Fury's Unbound Spirit (bUnboundSpirit) takes Throw Spirit Sphere's whole cast time away.
  const cast = skill.name === "MO_FINGEROFFENSIVE" && b.get("bUnboundSpirit") ? 0 : variable + fixed;
  // Hundred Beads (bHundredBeads) throws 10 spheres, so Zen refills them once the throw's delay ends.
  const refill = skill.name === "MO_FINGEROFFENSIVE" && b.get("bHundredBeads") ? Math.max(delay, status.attackDelay / 2) +
    atLevel(game.skill("CH_SOULCOLLECT").fixedCast, 1, 0) * Math.max(0, 1 + b.get("bFixedCastrate") / 100) : 0;
  const lasts = skill.lasting || skill.burn ? lastsFor(game, status.build, skill, level) : 0;
  return leadCycle + Math.max(cast + Math.max(delay, cooldown, refill, status.attackDelay / 2), lasts, 100);
}

export type Power = {
  /** The best action: a skill name, or none for plain attacks. */
  skill?: string;
  /** Expected damage of one action and seconds to kill, each the spawn-weighted mean over the map's monsters. */
  damage: number;
  seconds: number;
  dps: number;
  /** Max HP divided by the share of a monster's hits that gets through, the same mean. */
  ehp: number;
  /** The hardest average hit among the map's monsters, as a % of max HP. */
  hitTaken: number;
  layers: Record<string, number>;
};

/** A target that reads only the bonuses that work on every monster. */
const EVERY: LayerTarget = { race: "All", size: "All", element: "All" };

/** How much longer the account layer's reductions make the character last, in % (battle_account_toughness). */
function accountToughness(status: Status, monster: MonsterData, kind: "bNearAtkDef" | "bLongAtkDef" | "bMagicAtkDef",
  element = "Neutral"): number {
  const known = status.build.account;
  if (known) {
    const share = kind === "bNearAtkDef" ? known.subMelee : kind === "bLongAtkDef" ? known.subRanged : 0;
    return Math.min(known.reduction + share, ACCOUNT_CAP - known.hp);
  }
  const b = status.account;
  const target = targetOf(monster);
  const rate = b.with("bSubRace", `RC_${target.race}`, "RC_All") +
    b.with("bSubSize", `Size_${target.size}`, "Size_All") +
    b.with("bSubClass", target.boss ? "Class_Boss" : "Class_Normal", "Class_All") +
    b.with("bSubEle", `Ele_${element}`, "Ele_All") + b.get(kind);
  return Math.min(rate, Math.max(0, ACCOUNT_CAP - b.get("bMaxHPrate")));
}

/** A plain swing is Neutral, whatever the monster's own element is. */
const SWING = { ratio: 100, magic: false, ignoreDef: false, critical: false, element: "Neutral" };

/**
 * The average hit a monster lands on the status with a plain swing or an attack skill: renewal mob ATK (80% to 120% of
 * its Attack, plus STR and level) or MATK (INT instead of STR), DEF or MDEF, and reductions. A critical hit has the
 * full 120%, and the server adds its 40% twice. Generic counts only the reductions that work on every monster.
 */
export function monsterHit(monster: MonsterData, status: Status, generic = false, attack = SWING):
  { raw: number; taken: number } {
  const { magic, element } = attack;
  const power = magic ? (monster.matk ?? 0) + (monster.int ?? 0)
    : (monster.atk ?? 0) * (attack.critical ? 1.2 : 1) + (monster.str ?? 0);
  const raw = (power + (monster.level ?? 1)) * attack.ratio / 100 * (attack.critical ? 1.4 * 1.4 : 1);
  let taken = magic ? raw * (1000 + status.mdef) / (1000 + status.mdef * 10) - status.mdef2
    : attack.ignoreDef ? raw : raw * (4000 + status.def) / (4000 + status.def * 10) - status.def2;
  const layers = layerValues(status, generic ? EVERY : { ...targetOf(monster), element });
  const cls = status.bonuses.with("bSubClass", monster.class === "Boss" ? "Class_Boss" : "Class_Normal", "Class_All");
  for (const value of [layers.subRace, layers.subElement, layers.subSize, cls]) taken *= Math.max(0, 100 - value) / 100;
  const ranged = (monster.range ?? 1) > 3;
  const rate = magic ? layers.magicReduction : ranged ? layers.ranged : layers.melee;
  taken *= (100 - Math.min(MAX_ATTACK_DEF_RATE, rate)) / 100;
  const kind = magic ? "bMagicAtkDef" : ranged ? "bLongAtkDef" : "bNearAtkDef";
  taken *= 100 / (100 + accountToughness(status, monster, kind, element));
  const resistance = magic ? status.mres : status.res;
  if (resistance > 0) taken -= taken * resistance / (resistance + 400) * 0.8;
  return { raw, taken: Math.max(1, taken) };
}

/**
 * Seconds a group of monsters from the mix needs to kill a character who neither fights back nor heals. Only plain
 * swings count, and a Guided Attack is taken as often as its delay allows, in place of a swing.
 */
export function secondsToDie(game: Game, mix: Mix, status: Status, count: number, guided = true): number {
  // Each attacker from agi_penalty_count on takes agi_penalty_num% off Flee.
  const { agi_penalty_count: from, agi_penalty_num: lost } = game.data.battle;
  const flee = status.flee * (100 - Math.max(0, count - from + 1) * lost) / 100;
  const perSecond = mean(mix, (monster) => {
    const delay = monster.attackDelay ?? 1500;
    const hit = Math.min(100, Math.max(5, 150 + (monster.level ?? 1) + (monster.dex ?? 0) - flee)) / 100;
    const sure = guided && monster.guidedDelay ? Math.min(1, delay / monster.guidedDelay) : 0;
    return (sure + (1 - sure) * hit) * monsterHit(monster, status).taken * 1000 / delay;
  });
  return status.maxHp / (perSecond * count);
}

/** Plain attacks only, for power's `only`. */
export const ATTACKS = "attack";

/** A spawn waiting this long to respawn limits its kills, as a rare's or a timed pack's do. */
export const RARE_DELAY_MS = 60_000;

/** A map's ordinary monsters, each weighted by how many of it spawn. */
export type Mix = Array<{ monster: MonsterData; weight: number }>;

function ordinary(game: Game, spawn: { delay: number; mob: number }): boolean {
  return spawn.delay < RARE_DELAY_MS && game.monster(spawn.mob).class !== "Boss";
}

/** The maps where the monster is one of the ordinary spawns. */
export function spawnMaps(game: Game, monster: MonsterData): string[] {
  return [...new Set(game.data.spawns.filter((s) => s.mob === monster.id && ordinary(game, s)).map((s) => s.map))];
}

/**
 * The ordinary monsters on the maps where the monster spawns, weighted by how many of each spawn: a player farming the
 * map meets all of them. Bosses and monsters on a long respawn timer are left out.
 */
export function fieldMix(game: Game, monster: MonsterData): Mix {
  const maps = new Set(spawnMaps(game, monster));
  const weights = new Map<number, number>();
  for (const spawn of game.data.spawns) {
    if (maps.has(spawn.map) && ordinary(game, spawn)) weights.set(spawn.mob, (weights.get(spawn.mob) ?? 0) + spawn.count);
  }
  if (!weights.size) throw new Error(`Monster ${monster.id} is no map's ordinary spawn`);
  return [...weights].map(([mob, weight]) => ({ monster: game.monster(mob), weight }));
}

/** The mix's weighted mean of a value. */
function mean(mix: Mix, value: (monster: MonsterData, index: number) => number): number {
  const total = mix.reduce((sum, { weight }) => sum + weight, 0);
  return mix.reduce((sum, { monster, weight }, index) => sum + weight * value(monster, index), 0) / total;
}

/**
 * One action's expected damage against each of the mix's monsters, its cycle in milliseconds, its mean seconds to kill
 * and its mean DPS. It includes the skill that has to come first (LEADS).
 */
function actionPower(game: Game, status: Status, mix: Mix, targets: Target[], skill: SkillModel | undefined,
  level: number) {
  const lead = skill && LEADS[skill.name];
  const damage = targets.map((target) => expectedDamage(game, status, target, skill, level) +
    (lead ? expectedDamage(game, status, target, SKILLS[lead], status.build.skills[lead]) : 0));
  const cycle = castCycle(game, status, skill, level);
  const actions = mean(mix, (monster, i) => Math.ceil((monster.hp ?? 1) / Math.max(1, damage[i])));
  return { damage, cycle, seconds: actions * cycle / 1000, dps: mean(mix, (_, i) => damage[i]) * 1000 / cycle };
}

/** Whether one action serves better than another: it kills sooner, or as soon with more damage to spare. */
function quicker(a: { seconds: number; dps: number }, b: { seconds: number; dps: number }): boolean {
  return a.seconds < b.seconds || a.seconds === b.seconds && a.dps > b.dps;
}

/**
 * The skills the build can use: learned, modeled and allowed with its weapon, at the level it has, each with the
 * build's status while it uses it.
 */
export function usableSkills(game: Game, build: Build, status: Status):
  Array<{ skill: SkillModel; level: number; status: Status }> {
  const statuses: Record<string, Status> = {};
  return attackSkills(game, game.job(build.job).name)
    .filter(({ skill: { name } }) => (build.skills[name] ?? 0) > 0 && usable(game, name, status) &&
      [LEADS[name], OPENERS[name]].every((before) => !before || build.skills[before] > 0) &&
      (!NEEDS[name] || NEEDS[name].some((sc) => status.build.buffs?.[sc])))
    .map(({ skill, level }) => {
      const state = game.skill(skill.name).state ?? "";
      return { skill, level: Math.min(level, build.skills[skill.name]), status: STATE_ENDS[state]
        ? statuses[state] ??= computeStatus(game, withSelfBuffs(game, build, skill.name)) : status };
    });
}

/**
 * The build's power against a map's monsters, with its self-buffs up: the action that kills soonest, the spawn-weighted
 * mean of its damage, seconds to kill and EHP, the hardest hit any of them lands, and its best value of each layer.
 * `share` replaces the build's account layer with that % of damage and of toughness. With `only`, it uses just that
 * skill, or plain attacks for ATTACKS.
 */
export function power(game: Game, build: Build, mix: Mix, share?: number, only?: string): Power {
  if (share !== undefined) {
    build = { ...build, account: { melee: share, ranged: share, crit: 0, magic: share, reduction: share, subMelee: 0,
      subRanged: 0, hp: 0 } };
  }
  const status = computeStatus(game, withSelfBuffs(game, build));
  const targets = mix.map(({ monster }) => targetOf(monster));
  let best = { skill: undefined as string | undefined, ...actionPower(game, status, mix, targets, undefined, 1) };
  if (only !== ATTACKS) {
    if (only) best = { skill: only, damage: targets.map(() => 0), cycle: Infinity, seconds: Infinity, dps: 0 };
    for (const { skill, level, status: casting } of usableSkills(game, build, status)) {
      if (only && skill.name !== only) continue;
      const action = actionPower(game, casting, mix, targets, skill, level);
      if (quicker(action, best)) best = { skill: skill.name, ...action };
    }
  }
  const hits = mix.map(({ monster }) => monsterHit(monster, status));
  return {
    skill: best.skill, damage: mean(mix, (_, i) => best.damage[i]), seconds: best.seconds,
    dps: best.dps, ehp: mean(mix, (_, i) => status.maxHp * hits[i].raw / hits[i].taken),
    hitTaken: Math.max(...hits.map((hit) => hit.taken)) / Math.max(1, status.maxHp) * 100,
    layers: layerValues(status),
  };
}

/** Mean EHP against the mix with only the reductions that work on every monster. */
function genericEhp(game: Game, build: Build, mix: Mix): number {
  const status = computeStatus(game, withSelfBuffs(game, build));
  return mean(mix, (monster) => {
    const hit = monsterHit(monster, status, true);
    return status.maxHp * hit.raw / hit.taken;
  });
}

/**
 * Whether the skill can be used on a monster beside the character with the build's weapon (skill_db's Weapons list),
 * ammo and left hand.
 */
function usable(game: Game, name: string, status: Status): boolean {
  const { weapons, ammo, state, noFootSet } = game.skill(name);
  const worn = (slot: Slot) => status.build.equipment.find((piece) => piece.slot === slot);
  if (noFootSet) return false;
  if ((state === "Shield" || name === "KO_JYUMONJIKIRI") && !worn("EQI_HAND_L")) return false;
  const loaded = worn("EQI_AMMO");
  if (ammo && !(loaded && ammo.includes(game.item(loaded.item).subType!))) return false;
  return !weapons || weapons.length === 0 || weapons.includes(status.weapon.type);
}

/** Every skill the build can use with its power against a map's monsters, the highest mean DPS first. */
export function rankSkills(game: Game, build: Build, mix: Mix): Array<{ skill: string; seconds: number; dps: number }> {
  const status = computeStatus(game, withSelfBuffs(game, build));
  const targets = mix.map(({ monster }) => targetOf(monster));
  return usableSkills(game, build, status)
    .map(({ skill, level, status: casting }) =>
      ({ skill: skill.name, ...actionPower(game, casting, mix, targets, skill, level) }))
    .filter((entry) => entry.dps > 0).sort((a, b) => b.dps - a.dps);
}

const GEAR_SLOTS: Array<{ slot: Slot; location: string }> = [
  { slot: "EQI_ARMOR", location: "Armor" }, { slot: "EQI_GARMENT", location: "Garment" },
  { slot: "EQI_SHOES", location: "Shoes" }, { slot: "EQI_HEAD_TOP", location: "Head_Top" },
  { slot: "EQI_ACC_L", location: "Both_Accessory" }, { slot: "EQI_ACC_R", location: "Both_Accessory" },
];

/** The band's cards: those its monsters drop, by the slot they go in. */
function bandCards(game: Game, band: Band): ItemData[] {
  const cards = new Set<number>();
  for (const monster of game.monsters.values()) {
    const level = monster.level ?? 0;
    if (monster.id < 31000 || monster.id >= 32000 || level < band.minLevel - 3 || level > band.maxLevel + 3) continue;
    for (const card of monster.cards ?? []) cards.add(card.item);
  }
  return [...cards].map((id) => game.item(id));
}

type Objective = (build: Build) => number;

/** Adds the candidate that raises the objective most, or nothing when none helps. */
export function bestAddition<T>(build: Build, candidates: T[], apply: (build: Build, candidate: T) => Build,
  objective: Objective): Build {
  let best = build;
  let top = objective(build);
  for (const candidate of candidates) {
    const next = apply(build, candidate);
    const value = objective(next);
    if (value > top * 1.0001) {
      top = value;
      best = next;
    }
  }
  return best;
}

export function withPiece(build: Build, slot: Slot, change: (piece: Equipped) => Equipped): Build {
  return { ...build, equipment: build.equipment.map((piece) => piece.slot === slot ? change(piece) : piece) };
}

type Affix = { id: number; value: number; family: number };

/**
 * Each affix family's options that the pool can roll, at the median of the tier's range at the gear step (or `share` of
 * the way up it), leaving out those aimed at a race, size or element none of the mix's monsters has, or at another skill
 * than the build's main one.
 */
export function affixCandidates(game: Game, pool: number, tier: number, step: number | undefined, mix: Mix,
  main: string | undefined, share = 0.5): Affix[] {
  const targets = mix.map(({ monster }) => targetOf(monster));
  const out: Affix[] = [];
  crafting.families.forEach((family, index) => {
    if (!family.weights[pool] || family.exclusive) return;
    const [low, high] = dropRange(family, tier, game.gearStep(step)?.range);
    const value = Math.trunc(low + (high - low) * share);
    if (value <= 0) return;
    for (const id of family.options) {
      const script = game.data.options[String(id)] ?? "";
      const race = script.match(/RC_(\w+)/)?.[1];
      const size = script.match(/Size_(\w+)/)?.[1];
      // A monster's plain swing is Neutral (monsterHit), whatever its own element, so Neutral resistance always counts.
      const element = script.match(/b(?:Add|MagicAdd|Sub)Ele\w*,\s*Ele_(\w+)/)?.[1];
      const resisted = /bSubEle\w*,\s*Ele_Neutral/.test(script);
      const skill = script.match(/"([A-Z]+_\w+)"/)?.[1] ?? script.match(/\b([A-Z]{2,3}_[A-Z_]+)\b/)?.[1];
      if (race && race !== "All" && !targets.some((t) => t.race === race)) continue;
      if (size && size !== "All" && !targets.some((t) => t.size === size)) continue;
      if (element && element !== "All" && !resisted && !targets.some((t) => t.element === element)) continue;
      if (skill && game.skillsByName.has(skill) && skill !== main) continue;
      out.push({ id, value, family: index });
    }
  });
  return out;
}

/** The kit's gear at a level: plain bases at +refine, re-forged to the gear step, before affixes and cards. */
function baseGear(game: Game, kit: Kit, level: number, refine: number, step?: number): Equipped[] {
  const magic = MAGIC_WEAPONS.has(kit.weapon) && !kit.physical;
  const equipment: Equipped[] = [];
  if (kit.weapon !== "Fist") {
    const weapon = pickBase(game, level, kit.job, (item) => item.type === "Weapon" && item.subType === kit.weapon,
      (item) => magic ? (item.matk ?? 0) : (item.atk ?? 0));
    if (weapon) equipment.push({ slot: "EQI_HAND_R", item: weapon.id, refine, step, cards: [], options: [] });
  }
  if (kit.ammo) equipment.push({ slot: "EQI_AMMO", item: game.itemsByAegis.get(kit.ammo)!.id });
  const slots = kit.shield ? [...GEAR_SLOTS, { slot: "EQI_HAND_L" as Slot, location: "Left_Hand" }] : GEAR_SLOTS;
  for (const { slot, location } of slots) {
    const item = pickBase(game, level, kit.job, (candidate) => candidate.type === "Armor" &&
      (candidate.locations ?? []).join("+") === location, (candidate) => (candidate.def ?? 0) * 10 + (candidate.slots ?? 0));
    if (item) equipment.push({ slot, item: item.id, refine: slot.startsWith("EQI_ACC") ? 0 : refine, step, cards: [],
      options: [] });
  }
  return equipment;
}

/** The skill trees file, for each class's stat cap, read on first use. */
let skillData: SkillData | undefined;

/**
 * The job level a fourth class has at a base level. It changes class at 200 and reaches about job 22 in its first hour
 * and 43 in twenty (#237), when it's near base level 215.
 */
export const fourthJobLevel = (baseLevel: number, most: number): number =>
  Math.min(most, 22 + Math.trunc((baseLevel - 200) * 1.5));

/**
 * The kit's build at a level with every skill it can learn at its top level, and its gear before affixes. A second or
 * third class left its first class at job level 50, so it has Full training once, and its own line's mastery ranks.
 */
export function bareBuild(game: Game, kit: Kit, level: number, refine: number, step?: number): Build {
  const job = game.job(game.jobIds[kit.job.toUpperCase()]);
  const { jobs, traitCap } = skillData ??= loadSkills();
  const baseLevel = Math.min(level, job.maxBaseLevel ?? level);
  const build: Build = {
    job: job.id, baseLevel, jobLevel: kit.traits ? fourthJobLevel(baseLevel, jobs[job.id].maxJobLevel) : job.maxJobLevel ?? 50,
    skills: { ...(job.skills ?? {}) }, stats: allocateStats(game, baseLevel, jobs[job.id].statCap, kit.stats),
    equipment: baseGear(game, kit, baseLevel, refine, step),
    trained: trainedClass(game, job.id) ? 1 : 0, caps: FIXED_CAPS,
  };
  if (kit.traits) {
    const points = game.data.traitPoints[baseLevel - 1] + game.data.battle.trait_points_job_change;
    spend(build.stats as Record<Stat, number>, points, traitCap, kit.traits, () => 1);
  }
  return { ...build, mastery: ownMastery(game, build) };
}

/** The build with the best affix for each objective in turn on the slot's piece, at most one of each family. */
export function addAffixes(build: Build, slot: Slot, candidates: Affix[], objectives: Objective[]): Build {
  let out = build;
  const families = new Set<number>();
  for (const objective of objectives) {
    const before = out;
    out = bestAddition(out, candidates.filter((affix) => !families.has(affix.family)), (current, affix) =>
      withPiece(current, slot, (p) => ({ ...p, options: [...(p.options ?? []), { id: affix.id, value: affix.value }] })),
      objective);
    const added = out.equipment.find((p) => p.slot === slot)?.options?.at(-1);
    if (out !== before && added) families.add(candidates.find((affix) => affix.id === added.id)!.family);
  }
  return out;
}

/**
 * Bands from this level on search every strong skill. The older ones keep the narrower search that their caps were
 * measured with: this one would change caps that players already have (#312).
 */
const WIDE_SEARCH = 235;

/**
 * Gear for the build, for the action that kills soonest once geared. Gear helps some skills far more than others, so it
 * gears the build for its three quickest skills and its three with the most DPS, or for all with a quarter of the best
 * one's DPS from WIDE_SEARCH on, and for plain attacks if they lead.
 */
export function outfit(game: Game, build: Build, kit: Kit, band: Band, mix: Mix): Build {
  const ranked = rankSkills(game, build, mix);
  const quickest = ranked.toSorted((a, b) => a.seconds - b.seconds);
  const strongest = band.minLevel >= WIDE_SEARCH ? ranked.filter(({ dps }) => dps >= ranked[0].dps / 4)
    : ranked.slice(0, 3);
  const mains = new Set([power(game, build, mix).skill,
    ...[...quickest.slice(0, 3), ...strongest].map((entry) => entry.skill)]);
  return [...mains].map((main) => outfitFor(game, build, kit, band, mix, main))
    .map((geared) => ({ geared, power: power(game, geared, mix, ASSUMPTIONS.accountLayer.invested) }))
    .reduce((best, next) => quicker(next.power, best.power) ? next : best).geared;
}

/**
 * Gear for the build's main skill, or for plain attacks: median affixes on every piece and the band's best cards.
 * Weapons and accessories take damage affixes; armor takes one for damage, then the rest for EHP. Cards go for damage,
 * or for EHP where none adds damage.
 */
export function outfitFor(game: Game, build: Build, kit: Kit, band: Band, mix: Mix, main: string | undefined): Build {
  const only = main ?? ATTACKS;
  const damage: Objective = (b) => power(game, b, mix, 0, only).dps;
  const defense: Objective = (b) => genericEhp(game, b, mix);
  let out = build;
  for (const piece of build.equipment) {
    // Mythics have no rolled affixes.
    if (piece.slot === "EQI_AMMO" || refineScales(piece.item)) continue;
    const pool = poolOf(piece.slot, kit);
    // Re-forged gear is tier 5. Nothing drops above tier 4.
    const tier = piece.step ? 5 : Math.min(4, rollTier(build.baseLevel));
    const objectives = Array.from({ length: ASSUMPTIONS.affixesPerPiece }, (_, i) =>
      pool === 3 && i > 0 ? defense : damage);
    out = addAffixes(out, piece.slot, affixCandidates(game, pool, tier, piece.step, mix, main), objectives);
  }
  const cards = bandCards(game, band);
  for (const piece of out.equipment) {
    const item = game.item(piece.item);
    const location = piece.slot === "EQI_HAND_R" ? "Right_Hand" : (item.locations ?? [])[0];
    const fits = cards.filter((card) => (card.locations ?? []).some((loc) => loc === location ||
      (location?.startsWith("Head") && loc.startsWith("Head")) || (location === "Both_Accessory" && loc.includes("Accessory"))));
    for (let i = 0; i < (item.slots ?? 0); i++) {
      const add = (current: Build, card: ItemData) =>
        withPiece(current, piece.slot, (p) => ({ ...p, cards: [...(p.cards ?? []), card.id] }));
      const next = bestAddition(out, fits, add, damage);
      out = next !== out ? next : bestAddition(out, fits, add, defense);
    }
  }
  return out;
}

export type Benchmark = { band: string; job: string; kind: Kind; build: Build; power: Power };

/**
 * The power window's field monster targets (PROGRESSION.md): the seconds the band's middle class takes to kill, the most
 * any class may take, and the most a hit may take of Max HP, in %.
 */
export const WINDOW = {
  fresh: { middle: [0, 3], maxSeconds: 9, maxHit: 25 },
  invested: { middle: [1, 2], maxSeconds: 6, maxHit: 15 },
};

/** The most the hits of one attack that land together may take of an invested character's Max HP, in %. */
export const MAX_TOGETHER = 25;

/** The middle value, or the mean of the middle two. */
export function median(values: number[]): number {
  const sorted = [...values].sort((a, b) => a - b);
  const half = sorted.length / 2;
  return (sorted[Math.ceil(half) - 1] + sorted[Math.floor(half)]) / 2;
}

/** The seconds a band's middle class takes to kill with its fresh or invested build: the median across classes. */
export function middleSeconds(benchmarks: Benchmark[], band: string, kind: "fresh" | "invested"): number {
  return median(benchmarks.filter((b) => b.band === band && b.kind === kind).map((b) => b.power.seconds));
}

/** How a fresh or invested benchmark misses the window, or nothing when it holds. */
export function windowMisses(kind: "fresh" | "invested", power: Power): string[] {
  const target = WINDOW[kind];
  const misses: string[] = [];
  if (power.seconds > target.maxSeconds) misses.push(`${kind} needs ${power.seconds.toFixed(1)} seconds`);
  if (power.hitTaken > target.maxHit) misses.push(`${kind} takes ${power.hitTaken.toFixed(0)}% a hit`);
  return misses;
}

/** The bonus that raises a layer against every monster, without its value, for the capped build. */
function layerBonus(key: string, skill: string | undefined, ranged: boolean): BonusCall | undefined {
  const two = (name: string, arg: string): BonusCall => ({ command: 2, name, args: [arg] });
  const one = (name: string): BonusCall => ({ command: 1, name, args: [] });
  switch (key) {
    case "race": return two("bAddRace", "RC_All");
    case "size": return two("bAddSize", "Size_All");
    case "element": return two("bAddEle", "Ele_All");
    case "boss": return two("bAddClass", "Class_All");
    case "skill": return skill ? two("bSkillAtk", skill) : undefined;
    case "atkRate": return one("bAtkRate");
    case "range": return one(ranged ? "bLongAtkRate" : "bShortAtkRate");
    case "critDamage": return one("bCritAtkRate");
    case "patk": return one("bPAtk");
    case "magicRace": return two("bMagicAddRace", "RC_All");
    case "magicSize": return two("bMagicAddSize", "Size_All");
    case "magicElement": return two("bMagicAddEle", "Ele_All");
    case "magicBoss": return two("bMagicAddClass", "Class_All");
    case "magicSkillElement": return two("bMagicAtkEle", "Ele_All");
    case "matkRate": return one("bMatkRate");
    case "smatk": return one("bSMatk");
    case "subRace": return two("bSubRace", "RC_All");
    case "subElement": return two("bSubEle", "Ele_All");
    case "subSize": return two("bSubSize", "Size_All");
    case "subBoss": return two("bSubClass", "Class_All");
    case "melee": return one("bNearAtkDef");
    case "ranged": return one("bLongAtkDef");
    case "magicReduction": return one("bMagicAtkDef");
  }
  return undefined;
}

/** The invested build with each layer raised to its cap against every monster, and the caps the game holds it to. */
export function capBuild(game: Game, build: Build, skill: string | undefined, caps: Record<string, number>): Build {
  const status = computeStatus(game, build);
  const every = layerValues(status, EVERY);
  // The skill layer reads the best bonus for any skill, and here only the main skill's counts.
  every.skill = skill ? status.bonuses.get("bSkillAtk", skill) : 0;
  const raised = LAYERS.flatMap(({ key }) => {
    const call = layerBonus(key, skill, status.ranged);
    return call && (caps[key] ?? 0) > every[key] ? [{ ...call, args: [...call.args, caps[key] - every[key]] }] : [];
  });
  return { ...build, caps, extra: [...(build.extra ?? []), ...raised] };
}

/** The index into loot.txt's MaterialLevel arrays for a band: 0 to 4 for the acts, then one for each later band. */
export const materialBand = (game: Game, band: Band): number => (game.data.loot.settings.MaterialLevel as number[])
  .findLastIndex((from) => (game.monster(band.reference).level ?? 1) >= from);

/**
 * The refine level a band's gear reaches on the Tempering Stones its reference monster drops: loot.txt drops each stone
 * from its level in MaterialLevel on (#205), so +6 in Acts 1 and 2 (Act 1's last monsters are past the plain stone's
 * level), +8 in Act 3, +9 in Act 4 and ASSUMPTIONS.refine from Act 5.
 */
export function bandRefine(game: Game, band: Band): number {
  const at = materialBand(game, band);
  return (game.data.loot.refiner.StoneTier as number[])
    .findLastIndex((tier, level) => level <= ASSUMPTIONS.refine && tier <= at);
}

/** The gear step a band's invested build has re-forged its gear to: one for each band past the acts, in order. */
export const bandStep = (band: Band): number | undefined => 1 + LATER.indexOf(band) || undefined;

/** First classes start at the job change, base level 10. */
const JOB_CHANGE_LEVEL = 10;

/**
 * The fresh and invested benchmarks for every class of a band. Fresh enters at the band's first level in the previous
 * band's invested gear and meets the monsters of the entry monster's map; invested ends the band and meets those of the
 * reference monster's map.
 */
export function bandBenchmarks(game: Game, band: Band): Benchmark[] {
  const mix = fieldMix(game, game.monster(band.reference));
  const entry = fieldMix(game, game.monster(band.entry));
  const index = BANDS.indexOf(band);
  const previous = index > 0 ? BANDS[index - 1] : undefined;
  const freshLevel = band.classes === "first" ? Math.max(band.minLevel, JOB_CHANGE_LEVEL) : band.minLevel;
  const out: Benchmark[] = [];
  for (const kit of KITS[band.classes]) {
    if (!game.jobIds[kit.job.toUpperCase()]) continue;
    const invested = outfit(game, bareBuild(game, kit, band.maxLevel, bandRefine(game, band), bandStep(band)), kit,
      band, mix);
    const freshGear = previous
      ? outfit(game, bareBuild(game, kit, previous.maxLevel, bandRefine(game, previous), bandStep(previous)), kit,
        previous, fieldMix(game, game.monster(previous.reference))).equipment
      : bareBuild(game, kit, freshLevel, 0).equipment;
    const fresh = { ...bareBuild(game, kit, freshLevel, 0), equipment: freshGear };
    out.push({ band: band.key, job: kit.job, kind: "invested", build: invested,
      power: power(game, invested, mix, ASSUMPTIONS.accountLayer.invested) });
    out.push({ band: band.key, job: kit.job, kind: "fresh", build: fresh,
      power: power(game, fresh, entry, ASSUMPTIONS.accountLayer.fresh) });
  }
  return out;
}

/**
 * The band's caps by the cap rule, from the highest invested value of each layer among its classes. A cap never falls
 * from the previous band to this one, so leveling up never costs a character damage.
 */
export function bandCaps(benchmarks: Benchmark[], previous: Record<string, number> = {}): Record<string, number> {
  const caps: Record<string, number> = {};
  const invested = benchmarks.filter((b) => b.kind === "invested");
  for (const { key } of LAYERS) {
    const top = Math.max(0, ...invested.map((b) => b.power.layers[key] ?? 0));
    caps[key] = FIXED_CAPS[key] ?? Math.max(capFor(top), CAP_FLOORS[key] ?? CAP_FLOOR, previous[key] ?? 0);
  }
  return caps;
}

/** caps.json's bands, which report.ts writes. */
let savedCaps: Array<{ minLevel: number; caps: Record<string, number> }> | undefined;

/** The caps the game holds a character of a base level to: those of the highest band it has reached. */
export function capsFor(level: number): Record<string, number> {
  const bands = savedCaps ??= readJson("./caps.json").bands as NonNullable<typeof savedCaps>;
  return bands.findLast((band) => band.minLevel <= level)!.caps;
}
