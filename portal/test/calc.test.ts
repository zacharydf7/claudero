import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { critChance, expectedDamage, magicDamage, type SkillModel, targetOf, weaponDamage } from "../src/calc/battle.ts";
import {
  affixCandidates, ASSUMPTIONS, ATTACKS, attackSkills, bandCaps, BANDS, bandRefine, bandStep, bareBuild, type Benchmark,
  canWear, capBuild, capFor, capsFor, castCycle, fieldMix, KITS, MAX_TOGETHER, median, middleSeconds,
  type Mix, monsterHit, power, type Power, RARE_DELAY_MS, readJson, secondsToDie, usableSkills, WINDOW, windowMisses,
  womenOnly,
} from "../src/calc/benchmark.ts";
import { type mythicPowers, MYTHICS } from "../src/calc/mythics.ts";
import { selfBuffs, withSelfBuffs } from "../src/calc/buffs.ts";
import { capsYaml } from "../src/calc/capsFile.ts";
import { buildCheck, characterBand, characterBuild } from "../src/calc/check.ts";
import { slotOf } from "../src/calc/character.ts";
import { Game } from "../src/calc/game.ts";
import { marksIncome, savedMarks } from "../src/calc/marks.ts";
import { SKILLS } from "../src/calc/skills.ts";
import { LAYERS, layerValues } from "../src/calc/layers.ts";
import { runScript, type BonusCall, type ScriptContext } from "../src/calc/script.ts";
import { geometricTimes, materialRows, refineNeed, refineTimes, relicTimes, shadowSetTimes,
  tierRoll } from "../src/calc/pace.ts";
import { SHADOW_SETS, type shadowPowers } from "../src/calc/shadow.ts";
import { loadCrafting, stepValue } from "../src/crafting.ts";
import { loadItemUses } from "../src/items.ts";
import { loadRelics } from "../src/relics.ts";
import { loadRuns, runMinutes } from "../src/calc/runs.ts";
import {
  Bonuses, type Build, collectBonuses, computeStatus, ownMastery, savedAccountLayer, type Status, trainedClass,
} from "../src/calc/status.ts";

const game = Game.load();
const DUMMY_10 = targetOf(game.monster(2408));
const DUMMY_100 = targetOf(game.monster(2410));
const PORING = targetOf(game.monster(1002));

/** A level 40 Novice at job level 1 (no job bonus yet): status ATK 67, status MATK 62, HIT 238, CRI 41. */
function novice(extra: BonusCall[] = [], knife = false): Build {
  return {
    job: 0, baseLevel: 40, jobLevel: 1, skills: {}, extra,
    stats: { str: 50, agi: 1, vit: 1, int: 30, dex: 20, luk: 9, pow: 0, sta: 0, wis: 0, spl: 0, con: 0, crt: 0 },
    equipment: knife ? [{ slot: "EQI_HAND_R", item: 1201 }] : [],
  };
}

const NO_TRAITS = [0, 0, 0, 0, 0, 0];

const bonus = (name: string, ...args: Array<string | number>): BonusCall => ({ command: args.length, name, args });

test("computeStatus_ShouldFollowRenewalFormulas_WhenGivenAPlainBuild", () => {
  const status = computeStatus(game, novice());
  assert.equal(status.batk, 67);
  assert.equal(status.matkMin, 62);
  assert.equal(status.hit, 238);
  assert.equal(status.cri, 41);
});

test("computeStatus_ShouldRaiseBaseStatsByTheGearStep_WhenGearIsReforged", () => {
  // An Evil Bone Wand has 40 ATK and 110 MATK, and a Silk Robe 20 DEF.
  const status = (step?: number) => computeStatus(game, { ...novice(), equipment: [
    { slot: "EQI_HAND_R", item: 1615, step }, { slot: "EQI_ARMOR", item: 2322, step }] });
  const [plain, third] = [status(), status(3)];
  assert.deepEqual([third.weapon.atk - plain.weapon.atk, third.weapon.matk - plain.weapon.matk, third.def - plain.def],
    [12, 33, 6]);
});

test("weaponDamage_ShouldDoubleStatusAtkAndSubtractVitDef_WhenTheTargetHasNoDef", () => {
  // 67 x 2, less DUMMY_10's VIT DEF of (10 + 0) / 2.
  assert.equal(weaponDamage(game, computeStatus(game, novice()), DUMMY_10).damage, 129);
});

test("weaponDamage_ShouldApplyRenewalDef_WhenTheTargetHasDef", () => {
  // 134 x (4000 + 90) / (4000 + 900), less VIT DEF 50; HIT 238 against FLEE 200 lands 38% of the time.
  const result = weaponDamage(game, computeStatus(game, novice()), DUMMY_100);
  assert.equal(result.damage, 61);
  assert.equal(result.hitChance, 0.38);
});

/** Cart Cannon 5 from a novice with no job requirements: ATK 134 at 1260% (30 INT adds 10%, level 40 no more). */
function cartCannon(ball?: number) {
  const build = novice();
  if (ball) build.equipment.push({ slot: "EQI_AMMO", item: ball });
  return (target: typeof DUMMY_10) =>
    weaponDamage(game, computeStatus(game, build), target, SKILLS.GN_CARTCANNON, 5).damage;
}

test("weaponDamage_ShouldSubtractBothDefenses_WhenTheSkillUsesSimpleDefense", () => {
  // DUMMY_100 has DEF 90 and VIT DEF 50, DUMMY_10 only VIT DEF 5.
  const damage = cartCannon();
  assert.equal(damage(DUMMY_10) - damage(DUMMY_100), 90 + 50 - 5);
});

test("weaponDamage_ShouldAddTheCannonballsAtkAndElement_WhenTheSkillFiresOne", () => {
  // An Iron Cannon Ball has ATK 250. A Holy one hits an Undead monster harder than a Neutral one.
  assert.equal(cartCannon(18004)(DUMMY_10) - cartCannon()(DUMMY_10), 250 * 12.6);
  const undead = { ...DUMMY_10, element: "Undead", elementLevel: 4 };
  assert.ok(cartCannon(18001)(undead) > cartCannon(18001)(DUMMY_10));
});

test("weaponDamage_ShouldAverageTheWeaponRoll_WhenGivenAWeapon", () => {
  // A Knife (ATK 17, level 1) rolls 20 to 22 with the STR bonus, and a dagger keeps 75% of it against a Medium
  // target: 15, 15 or 16, so 134 + those - 5.
  assert.equal(weaponDamage(game, computeStatus(game, novice([], true)), DUMMY_10).damage, 144);
});

test("weaponDamage_ShouldMultiplyCardLayersInOrder_WhenGivenRaceAndClassBonuses", () => {
  // Each roll r after the size fix becomes r + trunc(r x 0.32): 19, 19 and 21, so 134 + those - 5.
  const extra = [bonus("bAddRace", "RC_Formless", 20), bonus("bAddClass", "Class_Boss", 10)];
  const damage = weaponDamage(game, computeStatus(game, novice(extra, true)), DUMMY_10).damage;
  assert.equal(damage, Math.trunc((148 + 148 + 150) / 3));
});

test("computeStatus_ShouldCountTraitBonuses_WhenTheClassHasTraits", () => {
  // Dragon Knight, Night Watch and Spirit Handler have traits; Novice, Rune Knight, Rebellion and Summoner don't.
  const status = (job: number) => computeStatus(game, { ...novice([bonus("bPAtk", 10), bonus("bPow", 9)]), job });
  for (const job of [4252, 4306, 4308]) assert.equal(status(job).patk, 13, String(job));
  for (const job of [0, 4054, 4215, 4218]) assert.equal(status(job).patk, 0, String(job));
});

test("computeStatus_ShouldCapGearsPAtk_WhenGivenMoreThanTheCap", () => {
  const build = { ...novice([bonus("bPAtk", 50)]), job: 4252, caps: { patk: 40 } };
  const status = computeStatus(game, { ...build, stats: { ...build.stats, pow: 30 } });
  assert.equal(status.patk, 50);  // 40 from gear and 10 from POW
});

test("characterBuild_ShouldTakeTheTraits_WhenGivenAFourthClass", () => {
  const build = characterBuild(game, { classId: 4252, baseLevel: 201, jobLevel: 5, stats: [1, 2, 3, 4, 5, 6],
    traits: [7, 8, 9, 10, 11, 12], items: [], skills: new Map(), jobTrained: 0, mastery: [], uniqueRanks: [] });
  assert.deepEqual(build.stats, { str: 1, agi: 2, vit: 3, int: 4, dex: 5, luk: 6, pow: 7, sta: 8, wis: 9, spl: 10,
    con: 11, crt: 12 });
});

test("weaponDamage_ShouldRaiseDamageByPAtk_WhenGivenPAtk", () => {
  const status = computeStatus(game, novice());
  assert.equal(weaponDamage(game, { ...status, patk: 10 }, DUMMY_10).damage, 142);
});

test("weaponDamage_ShouldMultiplyBy1Point4_WhenTheHitIsCritical", () => {
  assert.equal(weaponDamage(game, computeStatus(game, novice()), DUMMY_10, undefined, 1, true).damage, 180);
});

test("weaponDamage_ShouldLeaveOutTheRangedRate_WhenTheSkillIsAWargBite", () => {
  const ranger = (extra: BonusCall[]) => computeStatus(game, { ...novice(extra), job: 4056,
    equipment: [{ slot: "EQI_HAND_R", item: 1701 }] });
  const bite = (extra: BonusCall[]) => weaponDamage(game, ranger(extra), DUMMY_10, SKILLS.RA_WUGBITE, 5).damage;
  const arrow = (extra: BonusCall[]) => weaponDamage(game, ranger(extra), DUMMY_10, SKILLS.RA_ARROWSTORM, 10).damage;
  const faster = [bonus("bLongAtkRate", 50)];
  assert.equal(bite(faster), bite([]));
  assert.ok(arrow(faster) > arrow([]));
});

test("expectedDamage_ShouldWeighCritsByTheirChance_WhenTheAttackCanCrit", () => {
  // CRI 41 is a 4.1% chance of 180; otherwise 129, which always lands on DUMMY_10.
  const damage = expectedDamage(game, computeStatus(game, novice()), DUMMY_10);
  assert.ok(Math.abs(damage - (0.041 * 180 + 0.959 * 129)) < 1e-9);
});

test("critChance_ShouldHalveTheChance_WhenTheSkillIsCrossImpact", () => {
  // CRI 41 against DUMMY_10's LUK 0 is 4.1%; Cross Impact halves it, rounding down.
  const status = computeStatus(game, novice());
  assert.equal(critChance(status, DUMMY_10), 0.041);
  assert.equal(critChance(status, DUMMY_10, "GC_CROSSIMPACT"), 0.02);
});

test("magicDamage_ShouldApplyMdefThenElement_WhenGivenAFireSpellOnAWaterMonster", () => {
  // MATK 62 x 1005 / 1050 is 59; Fire on Water 1 is 90%, so 54; Fire Bolt 10 hits 10 times.
  const skill = { name: "MG_FIREBOLT", ratio: (base: number) => base };
  assert.equal(magicDamage(game, computeStatus(game, novice()), PORING, skill, 10).damage, 540);
});

const CONTEXT: ScriptContext = {
  refine: 7, baseLevel: 99, jobLevel: 50, jobId: 0, params: {}, skills: {}, equipRefines: {}, equipIds: {}, wornIds: [],
  jobIds: game.jobIds,
};

test("runScript_ShouldReadTheRefine_WhenAConditionChecksIt", () => {
  const source = "bonus2 bAddRace,RC_Demon,10; if (getrefine() >= 7) bonus bAtkRate,5;";
  assert.deepEqual(runScript(source, CONTEXT).bonuses.map((call) => call.name), ["bAddRace", "bAtkRate"]);
  assert.deepEqual(runScript(source, { ...CONTEXT, refine: 6 }).bonuses.map((call) => call.name), ["bAddRace"]);
});

test("runScript_ShouldKeepTheBonusesAsTheyAre_WhenTheyFollowANorefinescale", () => {
  const result = runScript("bonus bMaxHPrate,5; norefinescale; bonus bDef,20;", CONTEXT);
  assert.deepEqual(result.bonuses.map(({ name, scale }) => [name, scale]), [["bMaxHPrate", undefined], ["bDef", 0]]);
  assert.deepEqual(result.unscored, []);
});

test("runScript_ShouldScaleASetsBonusesByTheWorstOfItsBestRanks_WhenItAsksForTheRanksWorn", () => {
  const scale = (count: number, ranks: Record<number, number>) => runScript(
    `refinescale 95 + max(5, wornrank(62001,62003,${count})); bonus bStr,5;`,
    { ...CONTEXT, wornIds: Object.keys(ranks).map(Number), rankOf: (id) => ranks[id] }).bonuses[0].scale;
  const ranks = { 62001: 3, 62002: 12, 62003: 8, 61001: 40 };
  assert.deepEqual([1, 2, 3].map((count) => scale(count, ranks)), [107, 103, 100]);
  // Something else can stand in for a piece of the set, and then the pieces there count.
  assert.equal(scale(3, { 62002: 12, 62003: 8 }), 103);
  assert.equal(scale(3, {}), 100);
});

test("runScript_ShouldSetBonusesAside_WhenTheConditionIsUnknown", () => {
  const result = runScript("if (getmapflag(\"prontera\", mf_pvp)) bonus bStr,5;", CONTEXT);
  assert.equal(result.bonuses.length, 0);
  assert.equal(result.unscored.length, 1);
});

test("runScript_ShouldReadTheClassLine_WhenAScriptChecksEaclassOrBaseJob", () => {
  const source = "if (eaclass()&EAJL_THIRD) bonus bStr,1; if (BaseJob == Job_Knight) bonus bAgi,1; " +
    "if (BaseClass == Job_Swordman) bonus bVit,1;";
  const as = (name: string) => {
    const { id, eaclass, baseJob, baseClass } = game.job(game.jobIds[name]);
    const ctx = { ...CONTEXT, jobId: id, eaclass, baseJob, baseClass, constants: game.data.scriptConstants };
    return runScript(source, ctx).bonuses.map((call) => call.name);
  };
  assert.deepEqual(as("RUNE_KNIGHT_T"), ["bStr", "bAgi", "bVit"]);
  assert.deepEqual(as("LORD_KNIGHT"), ["bAgi", "bVit"]);
  assert.deepEqual(as("WIZARD"), []);
});

test("runScript_ShouldSetBonusesAside_WhenABitwiseOperandIsUnknown", () => {
  const result = runScript("if (eaclass()&EAJL_THIRD) bonus bStr,5;", CONTEXT);
  assert.equal(result.bonuses.length, 0);
  assert.equal(result.unscored.length, 1);
});

test("Bonuses_ShouldRoundHalfAwayFromZero_WhenScalingByRefine", () => {
  const bonuses = new Bonuses();
  bonuses.add(bonus("bStr", 5), 110);
  bonuses.add(bonus("bAgi", -5), 110);
  assert.equal(bonuses.get("bStr"), 6);
  assert.equal(bonuses.get("bAgi"), -6);
});

test("computeStatus_ShouldTakeTheWeaponsElement_WhenItsScriptGivesOneWithoutAValue", () => {
  // Fireblend's script is bonus bAtkEle,Ele_Fire;.
  const status = computeStatus(game, { ...novice(), equipment: [{ slot: "EQI_HAND_R", item: 1133 }] });
  assert.equal(status.weapon.element, "Fire");
  assert.equal(status.bonuses.get("bAtkEle", "Ele_Fire"), 1);
});

test("computeStatus_ShouldGiveTheClassesQuestSkills_WhenTheCharacterHasNotLearnedThem", () => {
  // The server gives every Assassin Sonic Acceleration, which raises Sonic Blow by 90%.
  assert.equal(computeStatus(game, { ...novice(), job: 12 }).build.skills.AS_SONICACCEL, 1);
  assert.equal(computeStatus(game, novice()).build.skills.AS_SONICACCEL, undefined);
});

test("slotOf_ShouldPickTheRightHand_WhenGivenATwoHandedWeapon", () => {
  assert.equal(slotOf(0x22), "EQI_HAND_R");
  assert.equal(slotOf(0x300), "EQI_HEAD_TOP");
});

test("layerValues_ShouldAddTheCatchAll_WhenReadingOneRace", () => {
  const status = computeStatus(game, novice([bonus("bAddRace", "RC_All", 10), bonus("bAddRace", "RC_Demon", 15)]));
  assert.equal(layerValues(status).race, 25);
  assert.equal(layerValues(status, { race: "Formless", size: "Medium", element: "Neutral" }).race, 10);
});

test("layerValues_ShouldReadTheBossLayerAgainstBosses_WhenTheTargetIsANormalMonster", () => {
  const extra = [bonus("bAddClass", "Class_Boss", 20), bonus("bAddClass", "Class_All", 5)];
  const status = computeStatus(game, novice(extra));
  assert.equal(layerValues(status, { race: "Formless", size: "Medium", element: "Neutral" }).boss, 25);
});

test("bandCaps_ShouldKeepTheFloorsAndFixedCaps_WhenNoInvestedBuildNeedsMore", () => {
  const invested = { kind: "invested", power: { layers: { race: 50, size: 10, melee: 60 } } } as unknown as Benchmark;
  const caps = bandCaps([invested]);
  assert.deepEqual([caps.race, caps.size, caps.boss, caps.skill, caps.melee], [75, 40, 30, 100, 40]);
  assert.deepEqual([caps.patk, caps.smatk], [40, 40]);
});

test("bandCaps_ShouldNeverFall_WhenThePreviousBandsCapIsHigher", () => {
  const invested = { kind: "invested", power: { layers: { race: 50, size: 80 } } } as unknown as Benchmark;
  const caps = bandCaps([invested], { race: 100, size: 60 });
  assert.deepEqual([caps.race, caps.size], [100, 120]);
});

test("capsFor_ShouldUseTheHighestBandReached_WhenTheLevelIsBetweenBands", () => {
  const of = (key: string) => readJson("./caps.json").bands.find((b: { band: string }) => b.band === key).caps;
  assert.deepEqual(capsFor(1), of("act1"));
  assert.deepEqual(capsFor(BANDS[1].minLevel - 1), of("act1"));
  assert.deepEqual(capsFor(BANDS[1].minLevel), of("act2"));
  assert.deepEqual(capsFor(199), of("forge"));
  assert.deepEqual(capsFor(200), of("unmade"));
});

test("capsYaml_ShouldMatchTheGamesFile_WhenGivenTheSavedCaps", () => {
  const file = readFileSync(new URL("../../db/layer_caps.yml", import.meta.url), "utf8").replaceAll("\r\n", "\n");
  assert.equal(capsYaml(readJson("./caps.json").bands), file);
});

test("layerValues_ShouldStopAtTheCap_WhenTheBuildHasMore", () => {
  const extra = [bonus("bAddRace", "RC_All", 50), bonus("bAddRace", "RC_Demon", 50), bonus("bSkillAtk", "NV_BASIC", 150)];
  const status = computeStatus(game, { ...novice(extra), caps: { race: 60, skill: 100 } });
  assert.deepEqual([layerValues(status).race, layerValues(status).skill], [60, 100]);
  assert.equal(layerValues(status, { race: "Fish", size: "Medium", element: "Neutral" }).race, 50);
});

test("weaponDamage_ShouldAddAccountBonusesTogetherUpToTheCap_WhenGivenMasteryInSeveralLines", () => {
  const damage = (mastery: number[]) =>
    weaponDamage(game, computeStatus(game, { ...novice(), mastery }), DUMMY_10).damage;
  const lines = (blacksmith: number, starGladiator: number) => {
    const ranks: number[] = Array(18).fill(0);
    ranks[8] = blacksmith;
    ranks[12] = starGladiator;
    return ranks;
  };
  // 3% a rank each, against a Boss-class dummy: 9 + 9 makes 18%, where two layers would make 18.8%.
  assert.equal(damage(lines(3, 3)), Math.trunc(129 * 1.18));
  const known = computeStatus(game, { ...novice(), account: savedAccountLayer([1, 8, 12, 15, 4, 0, 0, 0, 0, 0]) });
  assert.equal(weaponDamage(game, known, DUMMY_10).damage, Math.trunc(129 * 1.08));
  // A critical hit's 8 + 15 stops at the 20% cap.
  const critical = (status: Status) => weaponDamage(game, status, DUMMY_10, undefined, 1, true).damage;
  assert.equal(critical(known), Math.trunc(critical(computeStatus(game, novice())) * 1.2));
});

test("withArrows_ShouldCountGearAndArrowsTogetherToTheCap_WhenBothRaiseOneRace", () => {
  // Holy Arrow gives 5% against Demons, and the race cap at level 40 is 60%.
  const { bonuses } = computeStatus(game, { ...novice([bonus("bAddRace", "RC_Demon", 58)]), caps: capsFor(40),
    equipment: [{ slot: "EQI_HAND_R", item: 1704 }, { slot: "EQI_AMMO", item: 1772 }] });
  assert.equal(bonuses.with("bAddRace", "RC_Demon", "RC_All"), 58);
  assert.equal(bonuses.withArrows("bAddRace", "RC_Demon", "RC_All"), 60);
});

test("monsterHit_ShouldStopAtEachReductionCap_WhenGivenMoreThanTheCap", () => {
  // High Orc 3439 is Demi-Human, Large and Normal class, and attacks in melee.
  const taken = (build: Build) => monsterHit(game.monster(3439), computeStatus(game, build)).taken;
  const caps = capsFor(40);
  const plain = taken(novice());
  for (const [layer, call] of Object.entries({ subRace: bonus("bSubRace", "RC_DemiHuman", 90),
    subSize: bonus("bSubSize", "Size_Large", 90), subElement: bonus("bSubEle", "Ele_Neutral", 90),
    subBoss: bonus("bSubClass", "Class_Normal", 90), melee: bonus("bNearAtkDef", 90) })) {
    assert.ok(Math.abs(taken({ ...novice([call]), caps }) / plain - (100 - caps[layer]) / 100) < 1e-9, layer);
  }
  // Archer Skeleton attacks from 9 cells away.
  const shot = (build: Build) => monsterHit(game.monster(1016), computeStatus(game, build)).taken;
  const capped = shot({ ...novice([bonus("bLongAtkDef", 90)]), caps });
  assert.ok(Math.abs(capped / shot(novice()) - (100 - caps.ranged) / 100) < 1e-9);
});

test("monsterHit_ShouldCountReductionsToWhatMaxHpLeavesOfTheCap_WhenGivenAnAccountLayer", () => {
  const taken = (saved: number[]) => monsterHit(game.monster(3439),
    computeStatus(game, { ...novice(), account: savedAccountLayer(saved) })).taken;
  const plain = taken([1]);
  // 5% from every attack and 4% from melee ones make 9% more survival; the 9% ranged reduction doesn't apply.
  assert.ok(Math.abs(plain / taken([1, 0, 0, 0, 0, 5, 4, 9, 0, 0]) - 1.09) < 1e-9);
  // Max HP's 12% leaves 8% of the cap.
  assert.ok(Math.abs(plain / taken([1, 0, 0, 0, 0, 30, 0, 0, 0, 12]) - 1.08) < 1e-9);
});

test("magicDamage_ShouldRaiseFirePillarsFlatDamageByCards_WhenGivenAMagicRaceBonus", () => {
  // Fire Pillar 10 adds 600 to MATK 62 before cards; its ratio is 240%, less DUMMY_10's soft MDEF of 2.
  const pillar = (extra: BonusCall[]) => magicDamage(game, computeStatus(game, novice(extra)), DUMMY_10,
    SKILLS.WZ_FIREPILLAR, 10).damage;
  assert.equal(pillar([]), Math.trunc(662 * 2.4) - 2);
  assert.equal(pillar([bonus("bMagicAddRace", "RC_All", 100)]), Math.trunc(1324 * 2.4) - 2);
});

test("fieldMix_ShouldWeighEachOrdinaryMonsterOfItsMap_WhenGivenAMapsMonster", () => {
  // a1_ember02 spawns 75 Soulcaps, 63 Kindleflies, 44 Coal Roaches, 36 Blazeroots and 14 Cinderdrops, and a boss on a
  // long timer.
  const mix = new Map(fieldMix(game, game.monster(31492)).map(({ monster, weight }) => [monster.id, weight]));
  assert.deepEqual([...mix].sort((a, b) => a[0] - b[0]),
    [[31492, 75], [31493, 63], [31494, 44], [31495, 36], [31500, 14]]);
});

test("power_ShouldAverageSecondsAndTakeTheHardestHit_WhenGivenAMixOfMonsters", () => {
  const knife = novice([], true);
  const [poring, wolf] = [game.monster(1002), game.monster(1013)];
  const alone = [power(game, knife, [{ monster: poring, weight: 1 }], 0, ATTACKS),
    power(game, knife, [{ monster: wolf, weight: 1 }], 0, ATTACKS)];
  const both = power(game, knife, [{ monster: poring, weight: 3 }, { monster: wolf, weight: 1 }], 0, ATTACKS);
  assert.ok(Math.abs(both.seconds - (3 * alone[0].seconds + alone[1].seconds) / 4) < 1e-9);
  assert.equal(both.hitTaken, Math.max(alone[0].hitTaken, alone[1].hitTaken));
});

test("power_ShouldPickTheSkillThatKillsSoonest_WhenASlowOneHasMoreDps", () => {
  const build: Build = { ...novice(), baseLevel: 99, job: game.jobIds.WIZARD,
    skills: { WZ_STORMGUST: 10, MG_COLDBOLT: 10 }, stats: { ...novice().stats, str: 1, int: 99, dex: 99 } };
  const mix = (hp: number) => [{ monster: { ...game.monster(1002), hp }, weight: 1 }];
  const dps = (skill: string) => power(game, build, mix(1), undefined, skill).dps;
  assert.ok(dps("WZ_STORMGUST") > dps("MG_COLDBOLT"));
  assert.equal(power(game, build, mix(900)).skill, "MG_COLDBOLT");
  assert.equal(power(game, build, mix(1_000_000)).skill, "WZ_STORMGUST");
});

test("power_ShouldAddNewMoonKicksDamage_WhenTheSkillIsFullMoonKick", () => {
  const build = { ...novice([], true), job: game.jobIds.STAR_EMPEROR, skills: { SJ_FULLMOONKICK: 10, SJ_NEWMOONKICK: 7 } };
  const mix = [{ monster: game.monster(1002), weight: 1 }];
  const status = computeStatus(game, withSelfBuffs(game, build));
  const hit = (name: string, level: number) => expectedDamage(game, status, PORING, SKILLS[name], level);
  assert.equal(power(game, build, mix, undefined, "SJ_FULLMOONKICK").damage,
    hit("SJ_FULLMOONKICK", 10) + hit("SJ_NEWMOONKICK", 7));
});

test("power_ShouldAddEstunsDamageAndTime_WhenTheSkillIsEsma", () => {
  const build = { ...novice(), job: game.jobIds.SOUL_LINKER, skills: { SL_SMA: 10, SL_STUN: 7 } };
  const mix = [{ monster: game.monster(1002), weight: 1 }];
  const status = computeStatus(game, build);
  const hit = (name: string, level: number) => expectedDamage(game, status, PORING, SKILLS[name], level);
  assert.equal(power(game, build, mix, undefined, "SL_SMA").damage, hit("SL_SMA", 10) + hit("SL_STUN", 7));
  assert.equal(power(game, { ...build, skills: { SL_SMA: 10 } }, mix, undefined, "SL_SMA").damage, 0);
  assert.ok(castCycle(game, status, SKILLS.SL_SMA, 10) > castCycle(game, status, SKILLS.SL_STUN, 7) + 500);
});

test("power_ShouldLeaveOutBuffsAMadoEnds_WhenTheSkillNeedsOne", () => {
  const build: Build = { ...novice(), job: game.jobIds.MECHANIC, skills: { NC_BOOSTKNUCKLE: 5, BS_OVERTHRUST: 5 },
    equipment: [{ slot: "EQI_HAND_R", item: 1360 }] };
  const mix = [{ monster: game.monster(1002), weight: 1 }];
  const damage = (skills: Build["skills"]) =>
    power(game, { ...build, skills }, mix, undefined, "NC_BOOSTKNUCKLE").damage;
  assert.equal(damage(build.skills), damage({ NC_BOOSTKNUCKLE: 5 }));
  assert.deepEqual(withSelfBuffs(game, build).buffs, { SC_OVERTHRUST: 5 });
});

test("expectedDamage_ShouldStrikeEveryIntervalUntilItEnds_WhenTheSkillLasts", () => {
  const status = computeStatus(game, novice());
  const strikes = (skill: string, level: number) => {
    const model = SKILLS[skill];
    return expectedDamage(game, status, DUMMY_10, model, level) /
      expectedDamage(game, status, DUMMY_10, { ...model, lasting: false }, level);
  };
  // Storm Gust lasts 4.5 seconds and is checked every 100 ms, so its 450 ms interval strikes every 500.
  assert.equal(strikes("WZ_STORMGUST", 10), 9);
  assert.equal(strikes("WZ_METEOR", 10), 7);
  assert.equal(strikes("SO_PSYCHIC_WAVE", 5), 7);
});

test("castCycle_ShouldWaitForTheSkillToEnd_WhenItLastsLongerThanItsCooldown", () => {
  const status = computeStatus(game, novice());
  assert.equal(castCycle(game, status, SKILLS.PR_MAGNUS, 10), 13000);
});

test("castCycle_ShouldTakeItsFixedCastOff_WhenGivenBSkillFixedCast", () => {
  const cycle = (ms: number) => castCycle(game, computeStatus(game, novice([
    { command: 2, name: "bSkillFixedCast", args: ["WH_CRESCIVE_BOLT", ms] }])), SKILLS.WH_CRESCIVE_BOLT, 10);
  assert.equal(cycle(0) - cycle(-750), 750);
  assert.equal(cycle(-2000), cycle(-1000));   // it takes 1 second, and never less than none
});

test("computeStatus_ShouldDoubleAMythicsTraits_WhenItIsAtPlus10", () => {
  const pow = (refine: number) => computeStatus(game, { ...novice(), job: game.jobIds.DRAGON_KNIGHT, baseLevel: 200,
    equipment: [{ slot: "EQI_HAND_R", item: 66003, refine }] }).stats.pow;
  assert.equal(pow(10) - pow(0), 20);
});

test("expectedDamage_ShouldAddTheBurnAtFullValue_WhenTheSkillIsMagmaEruption", () => {
  const status = computeStatus(game, novice());
  const model = SKILLS.NC_MAGMA_ERUPTION;
  // Two burns of 800 plus 200 a level every half second for 5 seconds.
  assert.equal(expectedDamage(game, status, DUMMY_10, model, 5) -
    expectedDamage(game, status, DUMMY_10, { ...model, burn: undefined }, 5), 10 * 2 * 1800);
  const ghost = { ...DUMMY_10, element: "Ghost", elementLevel: 4 };
  assert.ok(expectedDamage(game, status, ghost, model, 5) < 10 * 2 * 1800);
});

test("expectedDamage_ShouldAddTheDarkHit_WhenTheSkillIsHellInferno", () => {
  const status = computeStatus(game, novice());
  const damage = (element: string) => {
    const target = { ...DUMMY_10, element };
    return expectedDamage(game, status, target, SKILLS.WL_HELLINFERNO, 5) /
      expectedDamage(game, status, target, { ...SKILLS.WL_HELLINFERNO, second: undefined }, 5);
  };
  assert.ok(Math.abs(damage("Neutral") - 2.5) < 0.02);
  assert.ok(damage("Dark") < 1.5);
});

test("weaponDamage_ShouldGainFromDef_WhenTheSkillPierces", () => {
  const status = computeStatus(game, novice([], true));
  const damage = (skill: string, def: number) =>
    weaponDamage(game, status, { ...DUMMY_10, def }, SKILLS[skill], 5).damage;
  assert.equal(damage("MO_INVESTIGATE", 100) - damage("MO_INVESTIGATE", 0), 250);
  assert.ok(damage("SM_BASH", 100) < damage("SM_BASH", 0));
});

test("weaponDamage_ShouldIgnoreDef_WhenWindCutterUsesATwoHandedSword", () => {
  const damage = (item: number, def: number) => weaponDamage(game, computeStatus(game, { ...novice(),
    equipment: [{ slot: "EQI_HAND_R", item }] }), { ...DUMMY_10, def }, SKILLS.RK_WINDCUTTER, 5).damage;
  const [twoHanded, oneHanded] = [1151, 1101];
  assert.equal(damage(twoHanded, 100), damage(twoHanded, 0));
  assert.ok(damage(oneHanded, 100) < damage(oneHanded, 0));
});

test("weaponDamage_ShouldUseOnlyTheShield_WhenTheSkillIsShieldBoomerang", () => {
  const damage = (extra: BonusCall[], refine: number) => weaponDamage(game, computeStatus(game, { ...novice(extra),
    equipment: [{ slot: "EQI_HAND_L", item: 2105, refine }] }), DUMMY_10, SKILLS.CR_SHIELDBOOMERANG, 5).damage;
  assert.equal(damage([bonus("bBaseAtk", 500)], 0), damage([], 0));
  assert.ok(damage([], 10) > damage([], 0));
});

test("weaponDamage_ShouldAlwaysCrit_WhenTheSkillIsPinpointAttack", () => {
  assert.equal(weaponDamage(game, computeStatus(game, novice()), DUMMY_10, SKILLS.LG_PINPOINTATTACK, 5).critChance, 1);
});

test("usableSkills_ShouldLeaveOutTraps_WhenTheyCannotBePlacedUnderAMonster", () => {
  const build: Build = { ...novice(), job: game.jobIds.WIZARD, skills: { WZ_FIREPILLAR: 10, WZ_JUPITEL: 10 } };
  const names = usableSkills(game, build, computeStatus(game, build)).map(({ skill }) => skill.name);
  assert.deepEqual(names, ["WZ_JUPITEL"]);
});

test("usableSkills_ShouldNeedTheRightAmmo_WhenTheSkillUsesSome", () => {
  const build: Build = { ...novice(), job: game.jobIds.NINJA, skills: { NJ_KUNAI: 5, NJ_SYURIKEN: 10 } };
  const names = (equipment: Build["equipment"]) =>
    usableSkills(game, build, computeStatus(game, { ...build, equipment })).map(({ skill }) => skill.name);
  assert.deepEqual(names([]), []);
  assert.deepEqual(names([{ slot: "EQI_AMMO", item: 13250 }]), ["NJ_SYURIKEN"]);
});

test("usableSkills_ShouldNeedAShield_WhenTheSkillUsesOne", () => {
  const build: Build = { ...novice(), job: game.jobIds.CRUSADER, skills: { CR_SHIELDBOOMERANG: 5 } };
  const names = (b: Build) => usableSkills(game, b, computeStatus(game, b)).map(({ skill }) => skill.name);
  assert.deepEqual(names(build), []);
  assert.deepEqual(names({ ...build, equipment: [{ slot: "EQI_HAND_L", item: 2101 }] }), ["CR_SHIELDBOOMERANG"]);
});

test("weaponDamage_ShouldCountArrowsOnlyForSkillsThatUseThem_WhenWearingABow", () => {
  const build: Build = { ...novice(), equipment: [{ slot: "EQI_HAND_R", item: 1701 }] };
  const damage = (skill: string, arrows: boolean) => weaponDamage(game, computeStatus(game, { ...build,
    equipment: arrows ? [...build.equipment, { slot: "EQI_AMMO", item: 1750 }] : build.equipment }), DUMMY_10,
    SKILLS[skill], 1).damage;
  assert.ok(damage("AC_DOUBLE", true) > damage("AC_DOUBLE", false));
  assert.ok(damage("HT_PHANTASMIC", true) > damage("HT_PHANTASMIC", false));
  assert.equal(damage("RA_WUGSTRIKE", true), damage("RA_WUGSTRIKE", false));
});

test("weaponDamage_ShouldStayNeutral_WhenTheSkillHasNoElementOrSetsItsOwn", () => {
  const damage = (skill: string, extra: BonusCall[]) => weaponDamage(game, computeStatus(game, novice(extra, true)),
    { ...DUMMY_10, element: "Undead", elementLevel: 4 }, SKILLS[skill], 5).damage;
  const holy = [bonus("bAtkEle", "Ele_Holy")];
  assert.ok(damage("SM_BASH", holy) > damage("SM_BASH", []));
  for (const skill of ["RA_WUGSTRIKE", "PA_SHIELDCHAIN", "GN_CARTCANNON"]) assert.equal(damage(skill, holy), damage(skill, []));
});

test("weaponDamage_ShouldMeetGhostAsNeutralTwice_WhenTheServerChecksTheSkillAgain", () => {
  const status = computeStatus(game, novice([], true));
  const share = (skill: string) => {
    const damage = (element: string) => weaponDamage(game, status,
      { ...DUMMY_10, element, elementLevel: 2, def: 0, def2: 0 }, SKILLS[skill], 5).damage;
    return damage("Ghost") / damage("Neutral");
  };
  const once = game.attribute("Neutral", "Ghost", 2) / 100;
  assert.ok(Math.abs(share("SM_BASH") - once) < 0.02);
  assert.ok(Math.abs(share("MC_CARTREVOLUTION") - once ** 2) < 0.02);
});

test("weaponDamage_ShouldHitMediumTargetsLikeLarge_WhenASpearUserHasFullRidingTraining", () => {
  const damage = (level: number, size: string) => weaponDamage(game, computeStatus(game, { ...novice(),
    skills: { KN_CAVALIERMASTERY: level }, equipment: [{ slot: "EQI_HAND_R", item: 1401 }] }),
    { ...DUMMY_10, size }).damage;
  assert.ok(damage(4, "Medium") < damage(4, "Large"));
  assert.equal(damage(5, "Medium"), damage(5, "Large"));
});

test("expectedDamage_ShouldCountRoundTripsSecondHit_WhenTheTargetIsABoss", () => {
  const status = computeStatus(game, novice([], true));
  const damage = (boss: boolean) => expectedDamage(game, status, { ...DUMMY_10, boss }, SKILLS.RL_R_TRIP, 10);
  assert.ok(damage(true) > damage(false) * 1.4);
});

test("weaponDamage_ShouldAddFlatDamageInFull_WhenTheTargetHasDefAndIsGhost", () => {
  const status = computeStatus(game, novice([], true));
  const target = { ...DUMMY_10, element: "Ghost", elementLevel: 2, def: 200 };
  const damage = (flat: SkillModel["flat"]) =>
    weaponDamage(game, status, target, { ...SKILLS.SR_TIGERCANNON, flat }, 10).damage;
  assert.equal(damage(SKILLS.SR_TIGERCANNON.flat) - damage(undefined), 240 * 10 + 40 * target.level);
});

test("weaponDamage_ShouldAddMatk_WhenTheSkillIsStaveCrasher", () => {
  const damage = (extra: BonusCall[], skill?: string) => weaponDamage(game, computeStatus(game, novice(extra, true)),
    DUMMY_10, skill ? SKILLS[skill] : undefined, 1).damage;
  const matk = [bonus("bMatk", 100)];
  assert.ok(damage(matk, "HW_MAGICCRASHER") - damage([], "HW_MAGICCRASHER") > 90);
  assert.equal(damage(matk), damage([]));
});

test("magicDamage_ShouldUseTheArrowsElement_WhenTheSkillIsReverberation", () => {
  const damage = (element: string, extra: BonusCall[]) => magicDamage(game, computeStatus(game, novice(extra)),
    { ...DUMMY_10, element, elementLevel: 2 }, SKILLS.WM_REVERBERATION, 5).damage;
  const fire = [bonus("arrow:bAtkEle", "Ele_Fire")];
  assert.ok(damage("Earth", fire) > damage("Earth", []));
  assert.ok(damage("Fire", fire) < damage("Fire", []));
});

test("withSelfBuffs_ShouldKeepSunStanceUp_WhenTheSkillNeedsIt", () => {
  const build: Build = { ...novice(), skills: { SJ_LIGHTOFMOON: 5, SJ_UNIVERSESTANCE: 3, SJ_SUNSTANCE: 3 } };
  assert.deepEqual(withSelfBuffs(game, build).buffs, { SC_LIGHTOFMOON: 5 });
  assert.deepEqual(withSelfBuffs(game, build, "SJ_PROMINENCEKICK").buffs, { SC_SUNSTANCE: 3 });
});

test("weaponDamage_ShouldIgnoreRaceBonuses_WhenTheSkillIgnoresAttackCards", () => {
  const damage = (skill: string, extra: BonusCall[]) =>
    weaponDamage(game, computeStatus(game, novice(extra, true)), DUMMY_10, SKILLS[skill], 1).damage;
  const race = [bonus("bAddRace", "RC_Formless", 100)];
  assert.ok(damage("SM_BASH", race) > damage("SM_BASH", []));
  assert.equal(damage("RA_WUGSTRIKE", race), damage("RA_WUGSTRIKE", []));
});

test("windowMisses_ShouldNameTheMiss_WhenPastALimitButNotAtIt", () => {
  const { maxSeconds, maxHit } = WINDOW.invested;
  const misses = (seconds: number, hitTaken: number) => windowMisses("invested", { seconds, hitTaken } as Power);
  assert.deepEqual(misses(maxSeconds, maxHit), []);
  assert.deepEqual(misses(maxSeconds + 0.1, maxHit), ["invested needs 6.1 seconds"]);
  assert.deepEqual(misses(maxSeconds, maxHit + 1), ["invested takes 16% a hit"]);
});

test("windowMisses_ShouldNameOnlyTheKnownSlowClasses_WhenGivenTheInvestedBenchmarks", () => {
  const benchmarks: Benchmark[] = readJson("./benchmarks.json");
  const slow = benchmarks.filter((b) => b.kind === "invested" && windowMisses("invested", b.power).length)
    .map((b) => `${b.band} ${b.job}`).sort();
  // Each is inside the window once it wears a unique (PROGRESSION.md, phase 2).
  assert.deepEqual(slow, ["act2 Priest", "act4 Priest", "act5 Priest", "act5 Sage"]);
});

test("middleSeconds_ShouldGiveTheMedianClass_WhenGivenAnOddOrEvenNumberOfClasses", () => {
  const classes = (...seconds: number[]) => seconds.map((value) =>
    ({ band: "act1", kind: "invested", power: { seconds: value } })) as unknown as Benchmark[];
  assert.equal(middleSeconds(classes(9, 1, 2), "act1", "invested"), 2);
  assert.equal(middleSeconds(classes(9, 1, 2, 4), "act1", "invested"), 3);
});

test("middleSeconds_ShouldBeInsideThePowerWindow_WhenGivenEachBandsBenchmarks", () => {
  const benchmarks: Benchmark[] = readJson("./benchmarks.json");
  for (const band of BANDS) {
    for (const kind of ["fresh", "invested"] as const) {
      const [floor, most] = WINDOW[kind].middle;
      // Act 1 may be quicker: the HP to slow its middle class to a second would put the Acolyte past 6 (PROGRESSION.md).
      const least = band.key === "act1" ? Math.min(floor, 0.75) : floor;
      const seconds = middleSeconds(benchmarks, band.key, kind);
      assert.ok(seconds >= least && seconds <= most, `${band.name} ${kind} ${seconds}`);
    }
  }
});

test("middleSeconds_ShouldReachTheDuoTarget_WhenAFreshBuildsGearIsReforgedOneBand", () => {
  // Two players split the kill, so a duo takes half the solo time: 2 seconds or less for the middle class and 6 or less
  // for any (PROGRESSION.md, Power window).
  const { families, steps } = loadCrafting();
  const benchmarks: Benchmark[] = readJson("./benchmarks.json");
  const slow: string[] = [];
  for (const band of BANDS.filter((b) => b.classes === "third")) {
    const to = bandStep(band)!;
    const mix = fieldMix(game, game.monster(band.entry));
    const reforged = benchmarks.filter((b) => b.band === band.key && b.kind === "fresh").map((fresh) => {
      for (const { slot, step } of fresh.build.equipment) {
        if (slot !== "EQI_AMMO") assert.equal(step ?? 0, to - 1, `${band.name} ${fresh.job} ${slot}`);
      }
      const equipment = fresh.build.equipment.map((piece) => piece.slot === "EQI_AMMO" ? piece : { ...piece, step: to,
        options: piece.options?.map(({ id, value }) => ({ id,
          value: stepValue({ families, steps }, to > 1 ? 5 : 4, to - 1, to, id, value) })) });
      const after = { ...fresh, power: power(game, { ...fresh.build, equipment }, mix, ASSUMPTIONS.accountLayer.fresh) };
      // benchmarks.json keeps two decimals.
      const [before, now] = [fresh.power.seconds, Math.round(after.power.seconds * 100) / 100];
      assert.ok(now <= before, `${band.name} ${fresh.job} ${before} to ${now}`);
      if (now / 2 > 6) {
        slow.push(`${band.key} ${fresh.job}`);
        const worn = equipment.map((piece) => piece.slot === "EQI_ACC_L" ? { slot: piece.slot, item: 61521 } : piece);
        const { seconds } = power(game, { ...fresh.build, equipment: worn }, mix, ASSUMPTIONS.accountLayer.fresh);
        assert.ok(seconds / 2 <= 6, `${band.name} ${fresh.job} with the Miasma Censer ${seconds / 2}`);
      }
      return after;
    });
    const middle = middleSeconds(reforged, band.key, "fresh") / 2;
    assert.ok(middle <= 2, `${band.name} ${middle}`);
  }
  // The benchmarks wear no uniques, and the Miasma Censer brings these under 6 seconds (PROGRESSION.md, phase 5).
  assert.deepEqual(slow, ["tidefall Sorcerer", "soulfall Sorcerer"]);
});

test("secondsToDie_ShouldShortenByTheGuidedSwings_WhenFleeDodgesTheRest", () => {
  const status = { ...computeStatus(game, novice()), flee: 5000 };
  const mix = [{ monster: { ...game.monster(1002), attackDelay: 1000, guidedDelay: 5000 }, weight: 1 }];
  // 5% of swings land on their own; with one in five sure to, 20% + 80% x 5% do.
  const ratio = secondsToDie(game, mix, status, 1, false) / secondsToDie(game, mix, status, 1);
  assert.ok(Math.abs(ratio - 24 / 5) < 1e-9, `${ratio}`);
});

test("secondsToDie_ShouldLowerFleeFromTheFifthAttacker_WhenGivenACrowd", () => {
  const monster = { ...game.monster(1002), level: 50, dex: 0 };
  // HIT 200 against Flee 150 lands half; five attackers take 5% off Flee, 7.5 points.
  const status = { ...computeStatus(game, novice()), flee: 150 };
  const each = (count: number) => count * secondsToDie(game, [{ monster, weight: 1 }], status, count);
  assert.ok(Math.abs(each(4) - each(1)) < 1e-9);
  assert.ok(Math.abs(each(1) / each(5) - 57.5 / 50) < 1e-9, `${each(1) / each(5)}`);
});

/** Each field map's ordinary monsters. */
function fieldMaps(): Map<string, Mix> {
  const mixes = new Map<string, Mix>();
  for (const { map, mob, count, delay } of game.data.spawns) {
    const monster = game.monster(mob);
    if (!/^a\d_(?!rift)/.test(map) || delay >= RARE_DELAY_MS || monster.class === "Boss" || !monster.atk) continue;
    mixes.set(map, [...mixes.get(map) ?? [], { monster, weight: count }]);
  }
  return mixes;
}

/** The invested characters to judge a level by: those of the first band that reaches it, as they're at its end. */
function investedAt(): (level: number) => Status[] {
  const benchmarks: Benchmark[] = readJson("./benchmarks.json").filter((b: Benchmark) => b.kind === "invested");
  const bands = BANDS.map(({ key, maxLevel }) => ({ maxLevel, statuses: benchmarks.filter(({ band }) => band === key)
    .map(({ build, power: { skill } }) =>
      computeStatus(game, withSelfBuffs(game, { ...build, caps: capsFor(build.baseLevel) }, skill))) }));
  return (level) => bands.find(({ maxLevel }) => level <= maxLevel + 0.5)!.statuses;
}

test("power_ShouldTakeInvestedBuildsOverSixSecondsOnlyInKnownCases_WhenGivenEachThirdClassMap", () => {
  const benchmarks: Benchmark[] = readJson("./benchmarks.json").filter((b: Benchmark) => b.kind === "invested");
  const slow: string[] = [];
  for (const [map, mix] of fieldMaps()) {
    const band = BANDS.find(({ classes, minLevel, maxLevel }) => (classes === "third" || classes === "fourth")
      && mix.every(({ monster }) => monster.level! >= minLevel && monster.level! <= maxLevel));
    assert.ok(band || mix.some(({ monster }) => monster.level! < 105), `${map} is in no band`);
    for (const { job, build } of benchmarks.filter((b) => b.band === band?.key)) {
      const { seconds } = power(game, build, mix, ASSUMPTIONS.accountLayer.invested);
      if (seconds > WINDOW.invested.maxSeconds) slow.push(`${map} ${job}`);
    }
  }
  // The benchmarks wear no uniques. On these maps a monster resists what the class deals, or lives through a Cloud Kill,
  // which a Sorcerer casts every 5.4 seconds. The Unmade's builds are fitted to a Bruise, a Dark monster in the Dusk
  // Vale, so an Arch Mage (6.1 seconds in the Loose Roots, 9.2 in the Day Vale, 7.8 on the Raising Ground, 8.0 in First
  // Drafts, 7.8 in the Gnawed Heart) and a Soul Ascetic (6.6, 4.7, 8.4, 7.8 and 7.7) are slower on the other maps, but
  // both hit a whole group. The Standstill's are fitted to a Boulder in the Backwater, so a Soul Ascetic is slower on the
  // Standing Sea, in the Illusion of Underwater and on the Splash, where every hit lands twice, which this doesn't
  // count. In Underfoot one takes 6.8 seconds, without the threads there that pass half of each hit on, in the Bottom
  // Drawer 8.1, without the coats that stop hits there, and in the Inkwell 6.7, without the motions there that have
  // everybody hit harder or attack faster. In the Hammermill it's 8.9, and 7.1 for an Arch Mage, without the hammers,
  // which take MRES off what's under them, and in the Smithy 7.2 and 6.1, without the fire, which has what glows take
  // more damage. On the Last Anvil it's 8.3, without the great hammer.
  assert.deepEqual(slow, ["a1_ember03 Sorcerer", "a2_sealed Sorcerer", "a3_tide01 Sorcerer", "a3_tide01 Arch_Bishop",
    "a4_soul01 Sorcerer", "a4_soul02 Sorcerer", "a4_soul02 Wanderer", "a5_coil Sorcerer", "a5_vault01 Sorcerer",
    "a5_vault02 Sorcerer", "a5_vault02 Arch_Bishop", "a6_roots Arch_Mage", "a6_roots Soul_Ascetic",
    "a6_vale1 Arch_Mage", "a6_ground Arch_Mage", "a6_ground Soul_Ascetic", "a6_draft Arch_Mage",
    "a6_draft Soul_Ascetic", "a6_gnawed Arch_Mage", "a6_gnawed Soul_Ascetic", "a6_sea Soul_Ascetic",
    "a6_splash Soul_Ascetic", "a6_tale Soul_Ascetic", "a6_under Soul_Ascetic", "a6_drawer Soul_Ascetic",
    "a6_ink Soul_Ascetic", "a6_mill Arch_Mage", "a6_mill Soul_Ascetic", "a6_smith Arch_Mage",
    "a6_smith Soul_Ascetic", "a6_anvil Soul_Ascetic"]);
});

test("secondsToDie_ShouldStayAboveFifteenOrBarelyDrop_WhenFieldMonstersHaveGuidedAttack", () => {
  const mixes = fieldMaps();
  assert.ok(mixes.size > 60);
  const invested = investedAt();
  for (const [map, mix] of mixes) {
    // Where new characters learn to play
    if (map === "a1_fild01") continue;
    assert.ok(mix.some(({ monster }) => monster.guidedDelay), map);
    const level = mix.reduce((sum, { monster, weight }) => sum + monster.level! * weight, 0) /
      mix.reduce((sum, { weight }) => sum + weight, 0);
    const seconds = (guided: boolean) =>
      median(invested(level).map((status) => secondsToDie(game, mix, status, 5, guided)));
    assert.ok(seconds(true) >= Math.min(15, seconds(false) * 0.92), `${map} ${seconds(false)} -> ${seconds(true)}`);
  }
});

test("monsterHit_ShouldStayInsideThePowerWindow_WhenFieldMonstersUseAttackSkills", () => {
  const invested = investedAt();
  const monsters = new Set([...fieldMaps().values()].flat().map(({ monster }) => monster));
  const misses: string[] = [];
  let checked = 0;
  for (const monster of monsters) {
    for (const attack of monster.attacks ?? []) {
      checked++;
      const worst = Math.max(...invested(monster.level!).map((status) =>
        monsterHit(monster, status, false, attack).taken / status.maxHp * 100));
      if (worst > WINDOW.invested.maxHit || worst * attack.hits > MAX_TOGETHER) {
        misses.push(`${monster.id} ${monster.name} ${attack.skill} ${worst.toFixed(1)} x${attack.hits}`);
      }
    }
  }
  assert.deepEqual(misses, []);
  assert.ok(checked > 500, `${checked}`);
});

test("fieldMix_ShouldThrow_WhenGivenAMonsterNoMapSpawns", () => {
  assert.throws(() => fieldMix(game, game.monster(2408)));
});

test("capBuild_ShouldReachEachCapAgainstEveryTarget_WhenTheBuildHasBonusesAgainstOne", () => {
  const build = novice([bonus("bAddEle", "Ele_Fire", 30), bonus("bMagicAddRace", "RC_Angel", 20),
    bonus("bMagicAtkEle", "Ele_Fire", 10), bonus("bSkillAtk", "AC_DOUBLE", 25)]);
  const caps = Object.fromEntries(LAYERS.map(({ key }) => [key, 40]));
  const status = computeStatus(game, capBuild(game, build, "NV_BASIC", caps));
  for (const target of [{ race: "Angel", size: "Small", element: "Fire" },
    { race: "Demon", size: "Large", element: "Earth" }]) {
    assert.deepEqual(layerValues(status, target), { ...caps, patk: 0, smatk: 0 });
    assert.equal(status.bonuses.get("bSkillAtk", "NV_BASIC"), 40);
  }
});

test("expectedDamage_ShouldCountStatsFiveTimesAtTheHighestRoll_WhenGivenUnbrokenWill", () => {
  const signature: BonusCall = { command: 1, name: "bBreakerWill", args: [1] };
  const target = targetOf(game.monster(2408));
  const [plain, willed] = [[], [signature]].map((extra) => computeStatus(game, novice(extra, true)));
  const ratio = (status: Status) => SKILLS.ASC_BREAKER.ratio(100, { level: 10, status, target, sc: {} });
  assert.equal(ratio(plain), 1500 + plain.stats.str + plain.stats.int);
  assert.equal(ratio(willed), 1500 + 5 * (willed.stats.str + willed.stats.int));
  // The highest roll is what a critical hit rolls, before the critical's own 40%.
  const normal = weaponDamage(game, willed, target, SKILLS.ASC_BREAKER, 10, false).damage;
  const critical = weaponDamage(game, willed, target, SKILLS.ASC_BREAKER, 10, true).damage;
  assert.ok(Math.abs(critical / normal - 1.4) < 0.01);
});

test("expectedDamage_ShouldAddTheEchosShare_WhenGivenSoulEcho", () => {
  const signature: BonusCall = { command: 2, name: "bSkillEcho", args: ["ASC_BREAKER", 50] };
  const target = targetOf(game.monster(2408));
  const [plain, echoing] = [[], [signature]].map((extra) =>
    expectedDamage(game, computeStatus(game, novice(extra, true)), target, SKILLS.ASC_BREAKER, 10));
  assert.ok(Math.abs(echoing / plain - 1.5) < 0.01);
});

test("critChance_ShouldBeCertainOnlyUnderFury_WhenGivenFistOfFury", () => {
  const signature: BonusCall = { command: 1, name: "bFistOfFury", args: [1] };
  const target = targetOf(game.monster(2408));
  const [calm, furious] = [0, 5].map((level) =>
    weaponDamage(game, computeStatus(game, { ...novice([signature], true), buffs: { SC_EXPLOSIONSPIRITS: level } }), target,
      SKILLS.MO_FINGEROFFENSIVE, 5).critChance);
  assert.deepEqual([calm, furious], [0, 1]);
});

test("mythicPowers_ShouldAverageOneAndAHalfTimesTheBestUniqueBuild_WhenSavedForTheCurrentMythics", () => {
  const { powers, items }: { powers: ReturnType<typeof mythicPowers>; items: Record<string, unknown> } =
    readJson("./mythics.json");
  for (const { item } of MYTHICS) {
    assert.deepEqual(items[item], game.item(item), `${item} changed: run src/calc/mythicReport.ts`);
    const ratios = powers.filter((row) => row.item === item).map((row) => row.ratio);
    const average = ratios.reduce((sum, ratio) => sum + ratio, 0) / ratios.length;
    assert.ok(average >= 1.4 && average <= 1.6, `${item}: ${average} on average`);
    assert.ok(Math.min(...ratios) >= 1.25 && Math.max(...ratios) <= 2, `${item}: ${ratios}`);
  }
});

test("shadowSetTimes_ShouldTakeAbout20HoursFromDropsAnd40FromMarks_WhenGivenEachTidefallSet", () => {
  // PROGRESSION.md, phase 3b: about 20 hours of band play to a full set from drops, about 40 from Marks alone.
  const benchmarks = readJson("./benchmarks.json");
  const marks = marksIncome(game, benchmarks);
  for (const { name, band: key, items } of SHADOW_SETS) {
    const band = BANDS.find((b) => b.key === key)!;
    const { chase } = marks.find((row) => row.band === key)!;
    const { drop, sure } = shadowSetTimes(game, benchmarks, band, items, chase.price / chase.hours);
    assert.ok(drop.median >= 15 && drop.median <= 25, `${name}: ${drop.median} h from drops`);
    assert.ok(sure >= 35 && sure <= 45, `${name}: ${sure} h from Marks`);
  }
});

test("affixCandidates_ShouldKeepNeutralResistance_WhenGivenMonstersOfAnotherElement", () => {
  // The Tidefall's field monsters are Water and Undead, and their plain swings are Neutral.
  const mix = fieldMix(game, game.monster(BANDS.find((band) => band.key === "tidefall")!.reference));
  const resisted = affixCandidates(game, 3, 5, undefined, mix, undefined)
    .map(({ id }) => game.data.options[String(id)]?.match(/bSubEle,Ele_(\w+)/)?.[1]).filter(Boolean);
  assert.ok(resisted.includes("Neutral") && resisted.includes("Water"), `${resisted}`);
  assert.ok(!resisted.includes("Fire"), `${resisted}`);
});

test("shadowPowers_ShouldMatchCharmsForTheMiddleClass_WhenSavedForTheCurrentSets", () => {
  // PROGRESSION.md, phase 3b: a set has 90% to 110% of its charms' power for the middle class it's for, and 70% to 130%
  // for any of them.
  const { powers, items }: { powers: ReturnType<typeof shadowPowers>; items: Record<string, unknown> } =
    readJson("./shadow.json");
  for (const { name, items: ids, jobs } of SHADOW_SETS) {
    for (const item of ids) assert.deepEqual(items[item], game.item(item), `${item} changed: run src/calc/shadowReport.ts`);
    const rows = powers.filter((row) => row.set === name);
    assert.deepEqual(rows.map((row) => row.job), jobs, name);
    const ratios = rows.map((row) => row.ratio);
    assert.ok(median(ratios) >= 0.9 && median(ratios) <= 1.1, `${name}: ${ratios}`);
    assert.ok(Math.min(...ratios) >= 0.7 && Math.max(...ratios) <= 1.3, `${name}: ${ratios}`);
  }
});

test("expectedDamage_ShouldThrowTenSpheresAtHalfDamage_WhenGivenHundredBeads", () => {
  const signature: BonusCall = { command: 1, name: "bHundredBeads", args: [1] };
  const target = targetOf(game.monster(2408));
  const [plain, beads] = [[], [signature]].map((extra) =>
    expectedDamage(game, computeStatus(game, { ...novice(extra, true), spheres: 10 }), target,
      SKILLS.MO_FINGEROFFENSIVE, 5));
  assert.ok(Math.abs(beads / plain - 5) < 0.05);
});

test("castCycle_ShouldAddZensCast_WhenGivenHundredBeads", () => {
  const cycle = (...names: string[]) => castCycle(game, computeStatus(game, novice([
    { command: 1, name: "bAspdRate", args: [100] }, ...names.map((name) => ({ command: 1 as const, name, args: [1] }))])),
    SKILLS.MO_FINGEROFFENSIVE, 5);
  assert.deepEqual([cycle("bUnboundSpirit"), cycle("bUnboundSpirit", "bHundredBeads")], [1000, 1500]);
});

/** The buffs' skill names, for a job at level 70 with the skills at 5 and the weapon in hand. */
function buffNames(job: string, weapon: number, ...skills: string[]): string[] {
  const build = { ...novice(), job: game.jobIds[job], skills: Object.fromEntries(skills.map((name) => [name, 5])),
    equipment: [{ slot: "EQI_HAND_R" as const, item: weapon }] };
  return selfBuffs(game, build).map(({ skill }) => skill);
}

test("selfBuffs_ShouldCountLearnedBuffsItsWeaponAllows_WhenGivenAKnight", () => {
  const skills = ["KN_TWOHANDQUICKEN", "SM_MAGNUM", "SM_BASH"];
  assert.deepEqual(buffNames("KNIGHT", 1163, ...skills), ["KN_TWOHANDQUICKEN"]);
  assert.deepEqual(buffNames("KNIGHT", 1410, ...skills), []);
});

test("selfBuffs_ShouldCountOneOfAGroup_WhenGivenBuffsThatReplaceEachOther", () => {
  assert.deepEqual(buffNames("WHITESMITH", 1360, "BS_OVERTHRUST", "WS_OVERTHRUSTMAX"), ["WS_OVERTHRUSTMAX"]);
  assert.deepEqual(buffNames("WHITESMITH", 1360, "BS_OVERTHRUST"), ["BS_OVERTHRUST"]);
});

test("selfBuffs_ShouldCountOnlyLevelsThatLast_WhenGivenInspiration", () => {
  const counted = (level: number) => selfBuffs(game, { ...novice(), skills: { LG_INSPIRATION: level } }).length;
  assert.deepEqual([counted(4), counted(5)], [0, 1]);
});

test("computeStatus_ShouldAddEachBuffsStats_WhenGivenBlessingAndIncreaseAgi", () => {
  const plain = computeStatus(game, novice());
  const buffed = computeStatus(game, { ...novice(), buffs: { SC_BLESSING: 10, SC_INCREASEAGI: 10 } });
  assert.deepEqual([buffed.stats.str, buffed.stats.int, buffed.stats.dex, buffed.stats.agi],
    [plain.stats.str + 10, plain.stats.int + 10, plain.stats.dex + 10, plain.stats.agi + 12]);
  // HIT gets 10 from DEX and 20 from Blessing itself.
  assert.equal(buffed.hit, plain.hit + 30);
  assert.ok(buffed.attackDelay < plain.attackDelay);
});

test("computeStatus_ShouldStopEveryJobAtTheSameAttackSpeed_WhenGivenMoreAspdThanTheCap", () => {
  for (const job of ["ASSASSIN", "GUILLOTINE_CROSS", "KAGEROU", "REBELLION", "SUMMONER"]) {
    const status = computeStatus(game, { ...novice([bonus("bAspd", 100)]), job: game.jobIds[job] });
    assert.equal(status.attackDelay, 100, `${job} reaches 195 ASPD, 10 attacks a second`);
  }
});

test("weaponDamage_ShouldAddEachBuffsShare_WhenGivenItsStatusChange", () => {
  const damage = (buffs: Record<string, number>, skills = {}) =>
    weaponDamage(game, computeStatus(game, { ...novice([], true), skills, buffs }), DUMMY_10).damage;
  const plain = damage({});
  // Aura Blade adds (3 + level) x base level after DEF; Overthrust adds 5 a level to the attack's 100%.
  assert.equal(damage({ SC_AURABLADE: 5 }), plain + 320);
  assert.ok(Math.abs(damage({ SC_OVERTHRUST: 5 }) / plain - 1.25) < 0.02);
  assert.ok(damage({ SC_MAXIMIZEPOWER: 5 }) > plain);
});

test("weaponDamage_ShouldAddAQuarterAsPoison_WhenGivenEnchantDeadlyPoison", () => {
  const damage = (element: string, buffs: Record<string, number>) => {
    const target = { ...DUMMY_10, element, def: 0, def2: 0 };
    const build = { ...novice([], true), equipment: [{ slot: "EQI_HAND_R" as const, item: 1163 }] };
    return weaponDamage(game, computeStatus(game, { ...build, buffs }), target).damage;
  };
  // EDP 5 multiplies weapon ATK by 4 after adding 25% of it as Poison, of which Poison monsters take a quarter.
  const weapon = (element: string, level = 5) => damage(element, { SC_EDP: level }) - damage(element, {});
  assert.ok(Math.abs(weapon("Neutral") / weapon("Poison") - 4 / 3.25) < 0.02);
  // Level 1 multiplies it by 2.8.
  assert.ok(Math.abs(weapon("Neutral") / weapon("Neutral", 1) - 4 / 2.5) < 0.02);
});

test("castCycle_ShouldShortenTheCast_WhenGivenBragiOrIzayoi", () => {
  const cycle = (buffs: Record<string, number>) =>
    castCycle(game, computeStatus(game, { ...novice(), buffs }), SKILLS.NJ_HYOUSENSOU, 10);
  assert.ok(cycle({ SC_POEMBRAGI: 10 }) < cycle({}));
  assert.ok(cycle({ SC_IZAYOI: 5 }) < cycle({}) / 2);
});

test("weaponDamage_ShouldDoubleAtk_WhenGivenKihopLevelFive", () => {
  const damage = (skills: Record<string, number>) =>
    weaponDamage(game, computeStatus(game, { ...novice([], true), skills }), DUMMY_10).damage;
  // VIT DEF comes off after Kihop, so it's added back.
  const def = DUMMY_10.def2;
  assert.ok(Math.abs((damage({ TK_POWER: 5 }) + def) / (damage({}) + def) - 2) < 0.02);
});

test("computeStatus_ShouldUseTheHighestMatk_WhenGivenRecognizedSpell", () => {
  const status = computeStatus(game, { ...novice(), equipment: [{ slot: "EQI_HAND_R", item: 1610 }],
    buffs: { SC_RECOGNIZEDSPELL: 5 } });
  assert.equal(status.matkMin, status.matkMax);
});

test("expectedDamage_ShouldAdd3MasteryAtkASphere_WhenGivenSpheres", () => {
  const build = { ...novice(), skills: { MO_CALLSPIRITS: 5 } };
  const target = targetOf(game.monster(BANDS[0].entry));
  const damage = (of: Build) => expectedDamage(game, computeStatus(game, of), target);
  assert.equal(withSelfBuffs(game, build).spheres, 5);
  assert.ok(Math.abs(damage(withSelfBuffs(game, build)) - damage(build) - 15) < 2);
});

test("power_ShouldCountSelfBuffs_WhenGivenABuildThatLearnedOne", () => {
  const mix = fieldMix(game, game.monster(BANDS[0].entry));
  const buffed = { ...novice([], true), job: game.jobIds.LORD_KNIGHT, skills: { LK_AURABLADE: 5 } };
  const unbuffed = { ...buffed, skills: {} };
  assert.ok(power(game, buffed, mix).damage > power(game, unbuffed, mix).damage + 300);
  assert.deepEqual(withSelfBuffs(game, buffed).buffs, { SC_AURABLADE: 5 });
});

test("capFor_ShouldRoundOneAndAHalfTimesToTheNearest5_WhenGivenAnInvestedValue", () => {
  assert.equal(capFor(0), 0);
  assert.equal(capFor(16), 25);
  assert.equal(capFor(43), 65);
});

test("computeStatus_ShouldAddTheFirstClassJobBonusAndFlavor_WhenTheCharacterIsFullyTrained", () => {
  // A Knight that left Swordman at job 50 keeps its job-50 bonus (STR +7 among them) and Max HP +3%.
  const knight: Build = { ...novice(), job: 7, jobLevel: 1 };
  const plain = computeStatus(game, knight);
  const trained = computeStatus(game, { ...knight, trained: 1 });
  assert.equal(trainedClass(game, 7), 1);
  assert.ok(trained.stats.str > plain.stats.str);
  assert.equal(trained.account.get("bMaxHPrate"), plain.account.get("bMaxHPrate") + 3);
});

test("computeStatus_ShouldAddTheLinesBonusForEachRank_WhenTheAccountHasMastery", () => {
  const wizard: Build = { ...novice(), job: 9 };
  const plain = computeStatus(game, wizard).account.get("bMatkRate");
  assert.equal(computeStatus(game, { ...wizard, mastery: [0, 0, 2] }).account.get("bMatkRate"), plain + 6);
  // Ranks past 3 add perks, not more of the bonus.
  assert.equal(computeStatus(game, { ...wizard, mastery: [0, 0, 4] }).account.get("bMatkRate"), plain + 9);
  // The Blacksmith line's rank 4 ignores weapon size.
  assert.equal(computeStatus(game, { ...wizard, mastery: [0, 0, 0, 0, 0, 0, 0, 0, 4] }).bonuses.get("bNoSizeFix"), 1);
});

test("ownMastery_ShouldGiveTheOwnLinesRank_WhenGivenASecondOrThirdClass", () => {
  // A Hunter at 70 has rank 1; a Rune Knight at 120 is on the Knight line at rank 2 for base level 99.
  assert.deepEqual(ownMastery(game, { ...novice(), job: 11, baseLevel: 70 }), [, , , , 1]);
  assert.deepEqual(ownMastery(game, { ...novice(), job: 4054, baseLevel: 120 }), [2]);
  // A Gunslinger earns rank 1 only at job level 50, and a first class has no line.
  assert.equal(ownMastery(game, { ...novice(), job: 24, baseLevel: 60, jobLevel: 40 })[14], 0);
  assert.deepEqual(ownMastery(game, { ...novice(), job: 1 }), []);
});

test("ownMastery_ShouldGiveRanks3And4_WhenTheClassCanEarnParagonPoints", () => {
  const rank = (job: string, baseLevel: number, jobLevel = 40) =>
    Math.max(...ownMastery(game, { ...novice(), job: game.jobIds[job], baseLevel, jobLevel }).filter(Boolean));
  assert.deepEqual([rank("RUNE_KNIGHT", 149), rank("RUNE_KNIGHT", 150)], [2, 3]);
  assert.deepEqual([rank("REBELLION", 150), rank("OBORO", 150), rank("SUPER_NOVICE_E", 150)], [3, 3, 3]);
  // A Lord Knight never earns Paragon points, and only a fourth class's job level 60 gives rank 4.
  assert.equal(rank("LORD_KNIGHT", 150), 2);
  assert.deepEqual([rank("DRAGON_KNIGHT", 220, 59), rank("DRAGON_KNIGHT", 220, 60)], [3, 4]);
  assert.equal(rank("NIGHT_WATCH", 220, 60), 4);
});

/** A level 220 character of the job with the skills and a weapon. */
function fourthClass(job: string, skills: Build["skills"], weapon?: number, buffs?: Build["buffs"]): Status {
  return computeStatus(game, { ...novice(), job: game.jobIds[job], baseLevel: 220, skills, buffs,
    equipment: weapon ? [{ slot: "EQI_HAND_R", item: weapon }] : [] });
}

test("computeStatus_ShouldAddTheSizeMastery_WhenTheWeaponSuitsIt", () => {
  const size = (skills: Build["skills"], weapon: number) =>
    fourthClass("CARDINAL", skills, weapon).bonuses.get("bAddSize", "Size_Large");
  const [mace, staff] = [1501, 1601];
  assert.equal(size({ CD_MACE_BOOK_M: 10 }, mace) - size({}, mace), 18);
  assert.equal(size({ CD_MACE_BOOK_M: 10 }, staff) - size({}, staff), 0);
});

test("computeStatus_ShouldStrengthenTheSummonersPower_WhenItHas20PointsInItsSkills", () => {
  const matk = (meteor: number) => fourthClass("SUMMONER", { SU_POWEROFLAND: 1, SU_SV_STEMSPEAR: 5, SU_CN_POWDERING: 5,
    SU_SV_ROOTTWIST: 5, SU_CN_METEOR: meteor }).matkMax;
  assert.ok(Math.abs(matk(5) / matk(4) - 1.2) < 0.02);
});

test("computeStatus_ShouldAdd3MatkASoul_WhenASoulReaperCollectsThem", () => {
  const matk = (skills: Build["skills"]) => fourthClass("SOUL_REAPER", skills).matkMax;
  assert.equal(matk({ SP_SOULCOLLECT: 1 }) - matk({}), 15);
  assert.equal(matk({ SP_SOULCOLLECT: 1, SP_SOULENERGY: 5 }) - matk({}), 60);
});

test("critChance_ShouldNeedTheRightWeaponOrBuff_WhenTheSkillCritsOnlyThen", () => {
  const chance = (skill: string, weapon?: number, buffs?: Build["buffs"]) =>
    weaponDamage(game, fourthClass("SHADOW_CROSS", {}, weapon, buffs), DUMMY_10, SKILLS[skill], 5).critChance;
  const [dagger, katar] = [1201, 1250];
  assert.equal(chance("SHC_IMPACT_CRATER", dagger), 0);
  assert.ok(chance("SHC_IMPACT_CRATER", katar) > 0);
  assert.equal(chance("WH_GALESTORM"), 0);
  assert.ok(chance("WH_GALESTORM", undefined, { SC_CALAMITYGALE: 1 }) > 0);
});

test("weaponDamage_ShouldCountRangedBonuses_WhenHitAndSlidingUsesABow", () => {
  const gain = (weapon: number) => {
    const [plain, ranged] = [[], [bonus("bLongAtkRate", 50)]].map((extra) => weaponDamage(game,
      computeStatus(game, { ...novice(extra), equipment: [{ slot: "EQI_HAND_R", item: weapon }] }), DUMMY_10,
      SKILLS.ABC_HIT_AND_SLIDING, 5).damage);
    return ranged / plain;
  };
  const [dagger, bow] = [1201, 1701];
  assert.equal(gain(dagger), 1);
  assert.ok(Math.abs(gain(bow) - 1.5) < 0.01);
});

test("weaponDamage_ShouldAddTheWeaponsWeightAndTheSizeRate_WhenTheSkillIsSpiralPierce", () => {
  const status = computeStatus(game, novice([bonus("bNoSizeFix")], true));
  const damage = (size: string, weight = status.weapon.weight) => weaponDamage(game,
    { ...status, weapon: { ...status.weapon, weight } }, { ...DUMMY_10, size }, SKILLS.LK_SPIRALPIERCE, 5).damage;
  assert.ok(Math.abs(damage("Small") / damage("Large") - 1.3) < 0.02);
  assert.ok(Math.abs(damage("Medium") / damage("Large") - 1.15) < 0.02);
  // Weight is in tenths, so each 1,000 more adds as much as the last.
  const [light, middle, heavy] = [0, 1000, 2000].map((weight) => damage("Large", weight));
  assert.ok(light < middle && Math.abs((heavy - middle) / (middle - light) - 1) < 0.02);
});

test("expectedDamage_ShouldStayLonger_WhenAWindhawkMastersTraps", () => {
  const damage = (skills: Build["skills"]) => {
    const status = fourthClass("WINDHAWK", skills);
    return expectedDamage(game, status, DUMMY_10, SKILLS.WH_SOLIDTRAP, 5) /
      expectedDamage(game, status, DUMMY_10, { ...SKILLS.WH_SOLIDTRAP, lasting: false }, 5);
  };
  const seconds = game.skill("WH_SOLIDTRAP").interval! / 1000;
  assert.ok(Math.abs(damage({ WH_ADVANCED_TRAP: 5 }) - damage({}) - 15 / seconds) <= 1);
});

test("expectedDamage_ShouldAddTheChanceOfASecondStrike_WhenASummonersSkillCanRepeat", () => {
  const at = (skill: string, baseLevel: number) => {
    const status = computeStatus(game, { ...novice(), job: game.jobIds.SUMMONER, baseLevel });
    const { damage, hitChance, critChance: crit } = weaponDamage(game, status, DUMMY_10, SKILLS[skill], 3);
    assert.equal(crit, 0);
    return expectedDamage(game, status, DUMMY_10, SKILLS[skill], 3) / (damage * hitChance);
  };
  // 10% for every 30 levels, from level 30.
  assert.ok(Math.abs(at("SU_BITE", 29) - 1) < 0.001);
  assert.ok(Math.abs(at("SU_BITE", 200) - 1.66) < 0.001);
  assert.ok(Math.abs(at("SU_SVG_SPIRIT", 200) - 1) < 0.001);
});

test("expectedDamage_ShouldAddTheSecondHit_WhenAFourthClassSkillStrikesTwice", () => {
  const status = fourthClass("ABYSS_CHASER", {});
  // Abyss Flame's own 3 hits at 820% a level, then 5 at 500% of the flame it leaves.
  const { second: _, ...first } = SKILLS.ABC_ABYSS_FLAME;
  const ratio = expectedDamage(game, status, DUMMY_10, SKILLS.ABC_ABYSS_FLAME, 5) /
    expectedDamage(game, status, DUMMY_10, first, 5);
  assert.ok(Math.abs(ratio - (1 + 5 * 2500 / (3 * 4100))) < 0.02);
});

test("attackSkills_ShouldLeaveOutSkillsThatSpendAp_WhenTheJobIsAFourthClass", () => {
  const names = attackSkills(game, "Dragon_Knight").map(({ skill }) => skill.name);
  assert.ok(names.includes("DK_HACKANDSLASHER"));
  assert.ok(names.every((name) => !game.skill(name).ap));
  assert.ok(SKILLS.DK_DRAGONIC_AURA && game.skill("DK_DRAGONIC_AURA").ap);
});

test("usableSkills_ShouldNeedItsBuff_WhenTheSkillCannotBeUsedWithoutOne", () => {
  const build: Build = { ...novice(), job: game.jobIds.IMPERIAL_GUARD, baseLevel: 220,
    skills: { IG_OVERSLASH: 10, IG_ATTACK_STANCE: 5 },
    equipment: [{ slot: "EQI_HAND_R", item: 1101 }, { slot: "EQI_HAND_L", item: 2101 }] };
  const names = (own: Build) => usableSkills(game, own, computeStatus(game, own)).map(({ skill }) => skill.name);
  assert.ok(!names(build).includes("IG_OVERSLASH"));
  assert.ok(names(withSelfBuffs(game, build)).includes("IG_OVERSLASH"));
});

test("attackSkills_ShouldGiveTheFirstClassesSkills_WhenTheJobIsASuperNovice", () => {
  const names = attackSkills(game, "Super_Novice").map(({ skill }) => skill.name);
  assert.ok(names.includes("MC_MAMMONITE") && names.includes("MG_FIREBOLT"));
});

test("attackSkills_ShouldLeaveOutSkillsNotUsableAlone_WhenTheyArePassiveOrNeedSomethingFirst", () => {
  for (const [job, name] of [["Monk", "MO_TRIPLEATTACK"], ["Kagerou", "KO_KAIHOU"], ["Star_Gladiator", "SG_SUN_WARM"],
    ["Star_Emperor", "SJ_STAREMPEROR"], ["Guillotine_Cross", "GC_CROSSRIPPERSLASHER"]]) {
    assert.ok(!attackSkills(game, job).some(({ skill }) => skill.name === name), `${job} ${name}`);
  }
});

test("castCycle_ShouldTakeNewMoonKicksTime_WhenTheSkillIsFullMoonKick", () => {
  const status = computeStatus(game, { ...novice(), skills: { SJ_NEWMOONKICK: 5 } });
  assert.equal(castCycle(game, status, SKILLS.SJ_FULLMOONKICK, 10), castCycle(game, status, SKILLS.SJ_NEWMOONKICK, 5));
});

test("computeStatus_ShouldAttackSlowest_WhenTheJobHasNoSpeedForItsWeapon", () => {
  const delay = (item: number) => computeStatus(game, { ...novice(), job: game.jobIds.PRIEST,
    equipment: [{ slot: "EQI_HAND_R", item }] }).attackDelay;
  const [sword, mace] = [1101, 1501];
  assert.ok(delay(sword) > 2 * delay(mace));
});

test("expectedDamage_ShouldCountTheShareOfDropsThatHit_WhenTheSkillIsCrazyWeed", () => {
  const status = computeStatus(game, novice());
  const damage = (skill: SkillModel) => expectedDamage(game, status, DUMMY_10, skill, 10);
  // Level 10 is 8 drops, each covering 9 of the 25 cells it can land on.
  assert.ok(Math.abs(damage(SKILLS.GN_CRAZYWEED) / damage(SKILLS.GN_CRAZYWEED_ATK) - 8 * 9 / 25) < 0.01);
});

test("attackSkills_ShouldLeaveOutComboSteps_WhenTheJobHasACombo", () => {
  const names = attackSkills(game, "Champion").map(({ skill }) => skill.name);
  assert.ok(names.includes("MO_FINGEROFFENSIVE"));
  for (const step of ["MO_CHAINCOMBO", "MO_COMBOFINISH", "CH_TIGERFIST", "CH_CHAINCRUSH", "MO_EXTREMITYFIST"]) {
    assert.ok(!names.includes(step), step);
  }
  assert.ok(!attackSkills(game, "Star_Emperor").some(({ skill }) => skill.name === "SJ_SOLARBURST"));
  assert.ok(!attackSkills(game, "Rebellion").some(({ skill }) => skill.name === "RL_QD_SHOT"));
});

test("weaponDamage_ShouldIgnoreAtMostHalfOfRes_WhenTheBonusIgnoresMore", () => {
  const deals = (res: number, ignored: number) => weaponDamage(game,
    computeStatus(game, novice([bonus("bIgnoreResRaceRate", "RC_All", ignored)])), { ...DUMMY_10, def2: 0, res }).damage;
  // 80% x 400 / (400 + 400) less, or 80% x 200 / (200 + 400) with half ignored.
  assert.ok(Math.abs(deals(400, 0) / deals(0, 0) - 0.6) < 0.02);
  assert.ok(Math.abs(deals(400, 50) / deals(0, 0) - (1 - 0.8 / 3)) < 0.02);
  assert.equal(deals(400, 90), deals(400, 50));
});

test("magicDamage_ShouldIgnoreHalfOfMres_WhenTheBonusIgnoresHalf", () => {
  const deals = (mres: number, ignored: number) => magicDamage(game,
    computeStatus(game, novice([bonus("bIgnoreMResRaceRate", "RC_All", ignored)])), { ...DUMMY_10, mres },
    SKILLS.MG_FIREBOLT, 1).damage;
  assert.equal(deals(400, 50), deals(200, 0));
  assert.ok(deals(400, 0) < deals(400, 50));
});

test("bareBuild_ShouldSpendEveryTraitPoint_WhenGivenEachFourthClass", () => {
  assert.equal(KITS.fourth.length, 20);
  for (const kit of KITS.fourth) {
    const { stats, jobLevel } = bareBuild(game, kit, 205, 0);
    // 7 at the job change and 19 by level 205.
    assert.equal(stats.pow + stats.sta + stats.wis + stats.spl + stats.con + stats.crt, 26, kit.job);
    assert.equal(jobLevel, 29, kit.job);
  }
});

test("bareBuild_ShouldStopAtTheJobsHighestLevel_WhenAFourthClassIsFarPastTheChange", () => {
  assert.deepEqual([200, 214, 240].map((level) => bareBuild(game, KITS.fourth[0], level, 0).jobLevel), [22, 43, 60]);
});

test("computeStatus_ShouldRaiseMaxHpByAQuarter_WhenTheClassIsAPrimaryFourthClass", () => {
  // Each against its own HP table: a Dragon Knight gets 1.25 times its table, a Rune Knight just its table.
  const hp = (name: string) => {
    const job = game.job(game.jobIds[name]);
    return computeStatus(game, { ...novice(), job: job.id, baseLevel: 150 }).maxHp / job.hp![149];
  };
  assert.ok(Math.abs(hp("DRAGON_KNIGHT") / hp("RUNE_KNIGHT") - 1.25) < 0.02);
});

test("canWear_ShouldAcceptAnAllJobsItem_WhenTheLevelIsHighEnough", () => {
  const item = { ...game.item(1201), jobs: ["All"], equipLevel: 20 };
  assert.equal(canWear(game, "Knight", item, 20), true);
  assert.equal(canWear(game, "Knight", item, 19), false);
});

test("canWear_ShouldLetTheSuperNoviceLineWearItsOwnGear_WhenGivenItsUnique", () => {
  const cloak = game.item(61717);  // Cloak of Borrowed Pages
  assert.deepEqual(["Super_Novice_E", "Hyper_Novice", "Knight"].map((job) => canWear(game, job, cloak, 200)),
    [true, true, false]);
});

test("canWear_ShouldKeepWhipsForWomenAndInstrumentsForMen_WhenGivenABardOrDancer", () => {
  const [violin, whip] = [1901, 1950].map((id) => game.items.get(id)!);
  assert.deepEqual(["Bard", "Dancer"].map((job) => canWear(game, job, violin, 200)), [true, false]);
  assert.deepEqual(["Bard", "Dancer"].map((job) => canWear(game, job, whip, 200)), [false, true]);
  assert.deepEqual(["Trouvere", "Shiranui", "Troubadour", "Shinkiro"].map((job) => womenOnly(game, job)),
    [true, true, false, false]);
});

test("geometricTimes_ShouldGiveMedianAndUnluckyTries_WhenGivenAChance", () => {
  // At 10% a try, half of players succeed by try 7 and nine in ten by try 22.
  assert.deepEqual(geometricTimes(0.1, 1), { median: 7, p90: 22 });
  assert.deepEqual(geometricTimes(0, 1), { median: Infinity, p90: Infinity });
});

test("runMinutes_ShouldUseTheKindsOwnMedian_WhenItHasThreeClears", () => {
  const runs = { logged: { A4Deep: [60, 600, 120], A5Deep: [1200] }, before: { V1Feast: [60], V2Mines: [300, 180] } };
  assert.equal(runMinutes(runs, "A4Deep"), 2);
  // One clear of its own isn't enough, so the family's count: 60, 120, 600 and 1,200 seconds.
  assert.equal(runMinutes(runs, "A5Deep"), 6);
  assert.equal(runMinutes(runs, "V8Abbey"), 3);
  assert.throws(() => runMinutes(runs, "Mem4"), /No clear of Mem4/);
});

test("relicTimes_ShouldTakeTenClearsAndFifteenHoursAtMost_WhenGivenTheLoggedClears", () => {
  const times = relicTimes(game, loadRuns(), loadRelics());
  // The twenty-three instances' uniques, with the hospital's boots, tattoo and cap and the Temporal Boots.
  assert.equal(times.length, 27);
  assert.equal(new Set(times.map((time) => time.instance)).size, 23);
  for (const time of times) {
    assert.ok(time.clears >= 10, `${time.name}: ${time.clears} clears`);
    assert.ok(time.hours <= 15, `${time.name}: ${time.hours} hours`);
  }
});

test("bandRefine_ShouldReachTheLevelOfEachBandsOwnStones_WhenGivenEachBand", () => {
  // Act 1's last monsters are past the plain stone's level, so Acts 1 and 2 both reach +6 (loot.txt, #205).
  assert.deepEqual(BANDS.map((band) => bandRefine(game, band)), [6, 6, 8, 9, ...BANDS.slice(4).map(() => 10)]);
});

test("materialRows_ShouldKeepEachSupplyWithinTheRule_WhenGivenTheSavedBenchmarks", () => {
  const rows = materialRows(game, readJson("./benchmarks.json"));
  const ruled = rows.filter((row) => row.needPerHour > 0);
  // Each act's stones up to the one its last monsters drop (Rough and plain in Acts 1 and 2, up to Fine, Flawless and
  // Divine in Acts 3 to 5), seals from Act 3 on, and in each third-class band all five stones, the seal and its own.
  assert.equal(ruled.length, 2 + 2 + 4 + 5 + 6 + (BANDS.length - 5) * 7);
  for (const row of ruled) assert.ok(row.ratio >= 1 && row.ratio <= 1.5, `${row.band} ${row.name}: ${row.ratio}`);
});

test("refineTimes_ShouldReachPlus15InAboutTenHoursAndPlus20InAboutThirtyMore_WhenGivenTheSavedBenchmarks", () => {
  const times = refineTimes(game, materialRows(game, readJson("./benchmarks.json")));
  assert.equal(times.length, 20);
  for (const { band, to, median } of times) {
    const goal = to === 15 ? 10 : 30;
    assert.ok(median >= goal * 0.8 && median <= goal * 1.2, `${band} to +${to}: ${median} hours`);
  }
});

test("savedMarks_ShouldHaveEveryBandsIncome_WhenThePaceReportIsUpToDate", () => {
  const income = (rows: { band: string; perHour: number }[]) => rows.map(({ band, perHour }) => [band, perHour.toFixed(2)]);

  assert.deepEqual(income(savedMarks()), income(marksIncome(game, readJson("./benchmarks.json"))));
});

test("marksIncome_ShouldBeASteadyStreamThatMakesPurchasesAChoice_WhenGivenTheSavedBenchmarks", () => {
  const rows = marksIncome(game, readJson("./benchmarks.json"));
  assert.equal(rows.length, BANDS.length);
  const anvil = readFileSync(new URL("../../npc/custom/anvil.txt", import.meta.url), "utf8");
  const anvilMaps = anvil.match(/setarray \$@AnvilMaps\$, (.*);/)![1].split(",").length;
  for (const { band, perHour, chase, wantsOverIncome } of rows) {
    // A 20-Mark Battle Manual takes about an hour, and no less than a fifth under it. The Standstill is at the top, with
    // the most cards to find and many scarce monsters (#327): a band past 25 needs lower pay, not a higher limit.
    assert.ok(perHour >= 15 && perHour <= 25, `${band}: ${perHour} Marks an hour`);
    // About 40 hours, but less in the first acts, which have the lowest prices. The Last Anvil has fewer cards to
    // find while the first of its maps is its only one (#313).
    const firstMapOnly = band === "anvil" && anvilMaps === 1;
    assert.ok(chase.hours <= (firstMapOnly ? 50 : 40 * 1.1), `${band}: ${chase.hours} hours to its dearest unique`);
    assert.ok(wantsOverIncome >= 2, `${band}: ${wantsOverIncome} times its income`);
  }
});

test("broker_ShouldNeverPayMoreThanAShardCosts_WhenItsBoughtOrTradedUp", () => {
  const { broker } = game.data.loot;
  const { sources } = loadItemUses();
  const pays = new Map((broker.Shards as number[]).map((shard, i) =>
    [shard, (broker.Marks as number[])[i] / (broker.Count as number[])[i]]));
  for (const [shard, marks] of pays) {
    const price = sources[shard].find((row) => row.how === "Cash Shop")?.marks;
    assert.ok(price && marks < price, `${shard}: ${marks} of ${price}`);
  }
  const { cost, line } = loadCrafting().tradeUp;
  for (const [i, shard] of line.slice(1).entries()) {
    const spent = cost * (pays.get(line[i]) ?? 0);
    assert.ok((pays.get(shard) ?? 0) <= spent, `${shard} from ${cost} of ${line[i]}`);
  }
});

test("refineNeed_ShouldCountStonesByTierAndSeals_WhenGoingFromPlus0ToPlus10", () => {
  const { stones, seals } = refineNeed(game, 0, 10);
  // +1 to +4 always work: one Rough Stone each try, 0 + 1 + 2 + 3 + 4 by StoneCount.
  assert.equal(stones[0], 10);
  assert.ok(seals > 0);
});

test("characterBand_ShouldPickABandThatBenchmarksTheClass_WhenTheLevelFitsTwo", () => {
  // Level 35 is in Act 1 and Act 2; a Knight is benchmarked in Act 2, a Swordman in Act 1.
  assert.equal(characterBand(game, 7, 35).key, "act2");
  assert.equal(characterBand(game, 1, 35).key, "act1");
  // A transcendent Warlock is measured as a Warlock, in the third-class bands.
  assert.equal(characterBand(game, 4061, 99).key, "emberfall");
});

test("characterBuild_ShouldRaiseAUniquesOwnBonuses_WhenTheAccountHasRankedItUp", () => {
  // The Toadskin Sandals give Max HP +200.
  const maxHp = (uniqueRanks: number[], itemId = 61288, refine = 0) => {
    const build = characterBuild(game, { classId: 7, baseLevel: 60, jobLevel: 50, stats: [30, 30, 30, 30, 30, 30],
      traits: NO_TRAITS,
      items: [{ itemId, equip: 0x40, refine, step: 0, broken: false, cards: [0, 0, 0, 0], options: [] }],
      skills: new Map(), jobTrained: 1, mastery: [], uniqueRanks });
    return collectBonuses(game, build, {}).sums.get("bMaxHP");
  };
  const ranks = Array(289).fill(0);
  assert.equal(maxHp(ranks), 200);
  ranks[288] = 5;
  assert.equal(maxHp(ranks), 220);
  // Its copy with a card slot added refines and ranks up as it does.
  const socketed = game.data.items.find((item) => item.original === game.item(61288).aegis)!.id;
  assert.equal(maxHp(ranks, socketed), 220);
  assert.equal(maxHp(ranks, socketed, 4), maxHp(ranks, 61288, 4));
  // Rank 5 adds 10% to shadow gear, such as +10 Warcry Shadow Armor's Max HP +1000, and 50% to other set pieces, such as
  // the Brawler's Shirt's Max HP +100.
  ranks[1023] = ranks[1047] = 5;
  assert.equal(maxHp(ranks, 62047, 10), 1100);
  assert.equal(maxHp(ranks, 62023), 150);
  // Each rank past 5 adds half as much.
  ranks[288] = ranks[1023] = 7;
  assert.equal(maxHp(ranks), 224);
  assert.equal(maxHp(ranks, 62023), 160);
});

test("collectBonuses_ShouldAddTheRanksOwnStatsAndRaiseTheWholeSet_WhenTheAccountIsPastRankFive", () => {
  const sums = (rank: number, itemIds: number[]) => {
    const uniqueRanks = Array(6200).fill(0);
    for (const id of itemIds) uniqueRanks[id - 61000] = rank;
    // A focused form counts for its Masterwork.
    uniqueRanks[6000] = rank;
    const build = characterBuild(game, { classId: 7, baseLevel: 60, jobLevel: 50, stats: [30, 30, 30, 30, 30, 30],
      traits: NO_TRAITS, items: itemIds.map((itemId, i) =>
        ({ itemId, equip: [0x10, 0x4, 0x40][i], refine: 0, step: 0, broken: false, cards: [0, 0, 0, 0], options: [] })),
      skills: new Map(), jobTrained: 1, mastery: [], uniqueRanks });
    return collectBonuses(game, build, {}).sums;
  };
  // The Hive Warden's three pieces: each gives +1 at rank 10, and the whole set +2.
  const set = [62059, 62060, 62061];
  assert.equal(sums(9, set).get("bAllStats") ?? 0, 0);
  assert.equal(sums(10, set).get("bAllStats"), 5);
  assert.equal(sums(15, set).get("bAllStats"), 10);
  // The set gives DEF +20 for two pieces, and 1% more for each rank past 5.
  assert.equal(sums(20, set).get("bDef")! - sums(5, set).get("bDef")! , 3);
  // The Ironstride Boots of Might give STR +6: half again at rank 5, and three quarters more at rank 10.
  const own = sums(0, []).get("bStr") ?? 0;
  assert.deepEqual([0, 5, 10].map((rank) => sums(rank, [67100]).get("bStr")! - own), [6, 9, 11]);
});

test("collectBonuses_ShouldCompleteASet_WhenAPieceIsASocketedCopy", () => {
  const critical = (dagger: number) => {
    const build = characterBuild(game, { classId: 12, baseLevel: 60, jobLevel: 50, stats: [30, 30, 30, 30, 30, 30],
      traits: NO_TRAITS, items: [[dagger, 2], [62005, 32]].map(([itemId, equip]) =>
        ({ itemId, equip, refine: 0, step: 0, broken: false, cards: [0, 0, 0, 0], options: [] })),
      skills: new Map(), jobTrained: 1, mastery: [], uniqueRanks: [] });
    return collectBonuses(game, build, {}).sums.get("bCritical");
  };
  // Fang of Dusk gives more critical with Fang of Dawn in the other hand.
  const socketed = game.data.items.find((item) => item.original === game.item(62004).aegis)!.id;
  assert.equal(critical(62004), 15);
  assert.equal(critical(socketed), 15);
});

test("collectBonuses_ShouldCompleteACardSet_WhenAFoilStandsInForACard", () => {
  const foilOf = (card: string) => game.data.items.find(({ aegis }) => aegis === `Foil_${card}`)?.id;
  const set = game.data.combos.find(({ items }) => items.length <= 4 && foilOf(items[0]) &&
    items.every((aegis) => aegis.endsWith("_Card")))!;
  const cards = set.items.map((aegis) => game.data.items.find((item) => item.aegis === aegis)!.id);
  const foil = foilOf(set.items[0])!;
  const total = (...worn: number[]) => {
    const build = characterBuild(game, { classId: 7, baseLevel: 60, jobLevel: 50, stats: [30, 30, 30, 30, 30, 30],
      traits: NO_TRAITS, items: [{ itemId: 1108, equip: 2, refine: 0, step: 0, broken: false, options: [],
        cards: [0, 1, 2, 3].map((slot) => worn[slot] ?? 0) }],
      skills: new Map(), jobTrained: 1, mastery: [], uniqueRanks: [] });
    return [...collectBonuses(game, build, {}).sums.values()].reduce((sum, value) => sum + value, 0);
  };
  // What wearing them together adds beyond wearing them apart
  const together = (first: number) =>
    total(first, ...cards.slice(1)) - total(first) - cards.slice(1).reduce((sum, card) => sum + total(card), 0);
  assert.notEqual(together(cards[0]), 0);
  assert.equal(together(foil), together(cards[0]));
});

test("buildCheck_ShouldListThePAtkAndSMatkCaps_WhenTheClassHasTraits", () => {
  const trait = (classId: number) => buildCheck(game, { classId, baseLevel: 200, jobLevel: 1,
    stats: [30, 30, 30, 30, 30, 30], traits: NO_TRAITS, items: [], skills: new Map(), jobTrained: 1,
    mastery: [], uniqueRanks: [] }).layers.map((l) => l.layer.key).filter((key) => key === "patk" || key === "smatk");
  assert.deepEqual(trait(4252), ["patk", "smatk"]);
  assert.deepEqual(trait(4054), []);
});

test("buildCheck_ShouldMeasureTheCharacterAndItsBenchmarks_WhenGivenEveryPlayableClass", () => {
  for (const job of game.jobs.values()) {
    const band = characterBand(game, job.id, 60);
    const check = buildCheck(game, { classId: job.id, baseLevel: band.maxLevel, jobLevel: 50,
      stats: [30, 30, 30, 30, 30, 30], traits: NO_TRAITS, items: [], skills: new Map(), jobTrained: 1,
      mastery: [], uniqueRanks: [] });
    for (const row of [...check.entry, ...check.reference]) {
      assert.ok(row.power.dps > 0 && row.power.ehp > 0 && Number.isFinite(row.power.ehp), `${job.name} ${row.label}`);
    }
    if (check.benchmarkJob) assert.equal(check.reference.length, 3, job.name);
  }
});

test("tierRoll_ShouldDouble_WhenMonsterReachesTheTiersSecondWave", () => {
  const first = tierRoll(game, 6, 184);

  assert.equal(tierRoll(game, 6, 185), 2 * first);
  assert.equal(tierRoll(game, 5, 185), tierRoll(game, 5, 184));
});

test("tierRoll_ShouldTriple_WhenMonsterReachesTheTiersThirdWave", () => {
  const first = tierRoll(game, 7, 214);

  assert.equal(tierRoll(game, 7, 234), 2 * first);
  assert.equal(tierRoll(game, 7, 235), 3 * first);
});
