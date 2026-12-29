import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { type BuildGuide, type BuildStage, buildMentions, delayCut, type GearRow, learnedClasses, linkReferences,
  loadBuildGuides, maxed, type Piece, pointsAt, references, resolve, skillSteps, slotsToOpen, stageBuild, stageCaps,
  stagesCovered, stageSkills, STAGES, statPoints } from "../src/buildGuides.ts";
import { type BuildData, buildPage, itemOrigins } from "../src/buildGuideViews.ts";
import { canWear } from "../src/calc/benchmark.ts";
import { Game } from "../src/calc/game.ts";
import { computeStatus, STATS } from "../src/calc/status.ts";
import { type AffixFamily, affixPool, craftedRange, dropRange, isEndgame, itemTier, loadCrafting, reviewGear, stepValue }
  from "../src/crafting.ts";
import { loadDatabase } from "../src/database.ts";
import { loadItemUses } from "../src/items.ts";
import { loadObtainable } from "../src/obtainable.ts";
import { FIRST_FOURTH_CLASS } from "../src/paragon.ts";
import { loadSkills } from "../src/skills.ts";
import type { ItemStack } from "../src/store.ts";

const GUIDES = loadBuildGuides(), OBTAINABLE = loadObtainable();
const DATA: BuildData = { game: Game.load(), database: loadDatabase(), skills: loadSkills(), crafting: loadCrafting(),
  itemUses: loadItemUses(), hiddenMonster: (id) => OBTAINABLE.isHidden("monsters", id) };
const DESPERADO = 516, FIRE_DANCE = 2561, CART_REVOLUTION = 153;
const { game: GAME, database: DATABASE, skills: SKILLS, crafting: CRAFTING } = DATA;

/** Runs a check on every stage of every guide, and names the stage in what it finds wrong. */
function everyStage(check: (stage: BuildStage, guide: BuildGuide) => string[]) {
  assert.ok(GUIDES.length);
  assert.deepEqual(GUIDES.flatMap((guide) => guide.stages.flatMap((stage) =>
    check(stage, guide).map((wrong) => `${guide.slug}, ${stage.stage}: ${wrong}`))), []);
}

/** A stage's gear, then its gear with everything maxed. */
const bothSets = (stage: BuildStage) => [...stage.gear, ...maxed(stage).gear];

test("stages_ShouldFollowOneAnotherAndEndWithTheFurthestAreas_WhenGivenEveryGuide", () => {
  const order = Object.keys(STAGES);
  for (const { slug, stages } of GUIDES) {
    const covered = stages.flatMap(stagesCovered);
    assert.deepEqual(covered, order.filter((stage) => (covered as string[]).includes(stage)), slug);
    assert.ok(stages.every((stage) => stagesCovered(stage).length), slug);
    assert.ok(stages.every(({ stage, level }) => (stage === "endgame") === (level >= 200)), slug);
  }
});

test("gear_ShouldDropFromMonstersOfItsStage_WhenItIsRandomGear", () => {
  everyStage((stage) => bothSets(stage).flatMap(({ item, budget }) => [item, ...budget ? [budget] : []])
    .filter((id) => CRAFTING.randomGear.some(({ low, elites, items }) => items.includes(id) &&
      (elites?.[0] ?? low) > stage.level))
    .map((id) => GAME.item(id).name));
});

test("references_ShouldAllExist_WhenGivenEveryGuide", () => {
  assert.deepEqual(GUIDES.flatMap((guide) => references(guide)).filter((reference) => !resolve(reference, DATABASE, SKILLS)), []);
});

test("references_ShouldNameNothingPlayersCannotGetOrMeet_WhenGivenEveryGuide", () => {
  assert.deepEqual(GUIDES.flatMap((guide) => references(guide)).filter(({ kind, id }) =>
    (kind === "item" || kind === "monster") && OBTAINABLE.isHidden(`${kind}s`, Number(id))), []);
});

test("linkReferences_ShouldLinkWhatHasAPageAndMarkWhatIsGone_WhenGivenReferences", () => {
  assert.equal(linkReferences("{item:909} by {skill:516}, not {item:1}", DATABASE, SKILLS),
    "[Jellopy](/database/items/909) by Desperado, not item 1 (gone)");
});

test("gear_ShouldBeWearableAtItsStage_WhenGivenEveryGuide", () => {
  everyStage((stage) => bothSets(stage).flatMap(({ item, budget }) => [item, ...budget ? [budget] : []])
    .filter((id) => !canWear(GAME, GAME.job(stage.job).name, GAME.item(id), stage.level))
    .map((id) => GAME.item(id).name));
});

test("gear_ShouldHaveNoMoreSlotsThanSocketShardsOpen_WhenGivenEveryGuide", () => {
  const most = ({ slot }: { slot: string }) =>
    slot === "EQI_HAND_R" ? 4 : ["EQI_ARMOR", "EQI_HAND_L"].includes(slot) ? 3 : 2;
  everyStage((stage) => bothSets(stage).filter((row) => (row.cards?.length ?? 0) > most(row)
    || slotsToOpen(DATABASE.item.get(row.item)!, row.cards) && !CRAFTING.socketable.includes(row.item))
    .map(({ item }) => GAME.item(item).name));
});

test("cards_ShouldFitTheirSlots_WhenGivenEveryGuide", () => {
  const PLACES: Record<string, string[]> = { EQI_HAND_R: ["Right_Hand", "Both_Hand"], EQI_HAND_L: ["Left_Hand"],
    EQI_ARMOR: ["Armor"], EQI_GARMENT: ["Garment"], EQI_SHOES: ["Shoes"], EQI_HEAD_TOP: ["Head_Top"],
    EQI_HEAD_MID: ["Head_Mid"], EQI_HEAD_LOW: ["Head_Low"], EQI_ACC_R: ["Right_Accessory", "Both_Accessory"],
    EQI_ACC_L: ["Left_Accessory", "Both_Accessory"] };
  everyStage((stage) => bothSets(stage).flatMap(({ slot, cards = [] }) => cards
    .filter((id) => !GAME.item(id).locations?.some((place) => PLACES[slot]?.includes(place)))
    .map((id) => `${GAME.item(id).name} in ${slot}`)));
});

/** The most a dropped piece's bonus reaches on an endgame unique at a step: the best that Tier 4 gear drops with, since
 * nothing above it that isn't a charm or a unique does, moved in before the first re-forge. */
function movedMost(family: AffixFamily, option: number, step: number) {
  let value = dropRange(family, 4)[1];
  for (let from = 0; from < step; from++) value = stepValue(CRAFTING, 5, from, from + 1, option, value);
  return value;
}

/** Which of a piece's bonuses it can't have at a level: from a monster or, once maxed, the most a shard gives. A bonus
 * moved into an endgame unique can be small, but it never beats a monster's best. Bonuses past the most a piece holds
 * can't be there either: 4, or for an endgame unique 1, and 2 from +20. */
function impossibleRolls({ item, step = 0, refine = 0, rolls = [] }: Piece, level: number, crafted: boolean) {
  const stack = { itemId: item, refine: 0, cards: [], options: [], step } as unknown as ItemStack;
  const moved = isEndgame(CRAFTING, DATABASE, item), share = GAME.gearStep(step)?.range ?? 0;
  const tier = moved ? itemTier(CRAFTING, DATABASE, item, step) : reviewGear(CRAFTING, DATABASE, stack, level).rolls;
  const held = moved ? refine >= 20 ? 2 : 1 : 4;
  return rolls.filter(([id, value], i) => {
    const family = CRAFTING.families.find(({ options }) => options.includes(id));
    const [low, high] = family && tier ? (crafted && !moved ? craftedRange : dropRange)(family, tier, share) : [0, 0];
    return i >= held || !family?.weights[affixPool(DATABASE, item)]
      || value > (moved && !crafted ? movedMost(family, id, step) : high)
      || value < (crafted ? high : moved ? 1 : low);
  }).map(([id]) => `${GAME.item(item).name} with bonus ${id}`);
}

test("gear_ShouldAskOnlyForBonusesItCanRollAtThatLevel_WhenGivenEveryGuide", () => {
  everyStage((stage) => [...stage.gear.flatMap((row) => impossibleRolls(row, stage.level, false)),
    ...maxed(stage).gear.filter((_, i) => stage.gear[i].best)
      .flatMap((row) => impossibleRolls(row, stage.level, true))]);
});

// movedMost needs the bonus to have been there since before the first re-forge.
test("gear_ShouldKeepAnEndgameUniquesMovedBonus_WhenAStageLeavesItInItsSlot", () => {
  everyStage((stage, guide) => {
    const before = guide.stages[guide.stages.indexOf(stage) - 1]?.gear ?? [];
    return stage.gear.filter(({ slot, item, rolls }) => isEndgame(CRAFTING, DATABASE, item)
      && before.some((row) => row.slot === slot && row.item === item && row.rolls?.[0]?.[0] !== rolls?.[0]?.[0]))
      .map(({ item }) => GAME.item(item).name);
  });
});

test("gear_ShouldBeReforgedNoFurtherThanTheLevelAllows_WhenGivenEveryGuide", () => {
  everyStage((stage) => bothSets(stage).filter(({ step }) => step && GAME.gearStep(step)!.level > stage.level)
    .map(({ item }) => GAME.item(item).name));
});

test("items_ShouldAllSayWhereTheyComeFrom_WhenGivenEveryGuide", () => {
  everyStage((stage, guide) => bothSets(stage)
    .flatMap(({ item, budget, cards = [] }) => [item, ...budget ? [budget] : [], ...cards])
    .filter((id) => !itemOrigins(id, guide, DATA).length).map((id) => GAME.item(id).name));
});

test("itemOrigins_ShouldNameTheLevelsThatDropIt_WhenGivenRandomGear", () => {
  const origin = (id: number) => String(itemOrigins(id, GUIDES[0], DATA)[0]);
  assert.equal(origin(5114), "Monsters of level 25 to 44, or elites of level 1 to 24, with random bonuses");
  assert.match(origin(2627), /^Monsters of level \d+/);
  for (const id of [67000, 67101]) assert.match(origin(id), /^Monsters of level 45 to 64, or elites of level 25 to 44:/);
  assert.match(origin(67101), /Attune<\/a> the\s+Ironstride Boots to get this one$/);
  assert.doesNotMatch(origin(67000), /Attune/);
});

test("itemOrigins_ShouldNameTheMonasterysChest_WhenGivenItsMasterworksAndTheirForms", () => {
  const file = (name: string) => readFileSync(new URL(`../../npc/custom/${name}.txt`, import.meta.url), "utf8");
  const pieces = file("loot").match(/setarray \.MwMonastery, ([\d, ]+);/)![1].split(", ");
  const forms = [...file("power").matchAll(/\.MwBase\[(\d+)\] = (\d+);/g)].filter(([, , base]) => pieces.includes(base));
  assert.equal(forms.length, 2 * pieces.length);
  for (const id of [...pieces, ...forms.map(([, form]) => form)]) {
    assert.match(String(itemOrigins(Number(id), GUIDES[0], DATA)[0]), /Fallen Monastery/, id);
  }
});

test("farming_ShouldNameMonstersThatDropTheItemsOnThatMap_WhenGivenEveryGuide", () => {
  everyStage(({ farming }) => farming.filter(({ monster, map, items }) => {
    const { drops, maps } = DATABASE.monster.get(monster)!;
    return !maps.some(([place]) => place === map) || items.some((item) => !drops.some(([drop]) => drop === item));
  }).map(({ monster, map }) => `${monster} on ${map}`));
});

test("stats_ShouldFitTheStatusPointsAndTheStatCap_WhenGivenEveryGuide", () => {
  const { traitPoints, battle } = GAME.data;
  const spent = ({ stats }: BuildStage) => STATS.slice(6).reduce((sum, trait) => sum + (stats[trait] ?? 0), 0);
  // Only fourth classes have traits.
  const given = ({ job, level }: BuildStage) =>
    job >= FIRST_FOURTH_CLASS ? battle.trait_points_job_change + traitPoints[level - 1] : 0;
  everyStage((stage, guide) => [
    ...statPoints(stage.stats) > pointsAt(GAME, guide, stage) ? ["too many points"] : [],
    ...spent(stage) > given(stage) ? ["too many trait points"] : [],
    ...Object.entries(stage.stats).filter(([, value]) => value > SKILLS.jobs[stage.job].statCap)
      .map(([stat]) => `${stat} over its cap`)]);
});

test("stats_ShouldNeverGoDown_WhenTheNextStageDoesNotResetThem", () => {
  assert.deepEqual(GUIDES.flatMap(({ stages }) => stages.slice(1).flatMap(({ stage, stats, reset }, i) =>
    reset ? [] : Object.entries(stages[i].stats).filter(([stat, value]) => (stats[stat as keyof typeof stats] ?? 1) < value)
      .map(([stat]) => `${stage} ${stat}`))), []);
});

test("skillOrder_ShouldMeetEachSkillsNeedsAndLevels_WhenFollowedStepByStep", () => {
  for (const guide of GUIDES) {
    const have = new Map<number, number>();
    let last = guide.classes[0];
    for (const { job, skill, to } of skillSteps(guide)) {
      if (job === guide.reborn && job !== last) {
        for (const step of guide.skillOrder) if (!learnedClasses(guide, job).includes(step.job)) have.delete(step.skill);
      }
      last = job;
      const tree = SKILLS.jobs[job].trees.flatMap(([, skills]) => skills).find(([id]) => id === skill);
      assert.ok(tree && to <= tree[1], `${guide.slug}: ${SKILLS.skills[skill]} ${to}`);
      for (const [needed, level] of tree[2]) {
        assert.ok((have.get(needed) ?? 0) >= level,
          `${guide.slug}: ${SKILLS.skills[skill]} before ${SKILLS.skills[needed]}`);
      }
      have.set(skill, to);
    }
  }
});

test("stageSkills_ShouldStopAtTheStagesJobLevel_WhenTheSkillOrderGoesOn", () => {
  const guide = { classes: [24, 4215], skillOrder: [{ job: 24, skill: 509, to: 1 }, { job: 24, skill: 511, to: 10 },
    { job: 4215, skill: 2561, to: 10 }] } as BuildGuide;
  const at = (job: number, jobLevel: number) => [...stageSkills(guide, { job, jobLevel } as BuildStage)];
  assert.deepEqual(at(24, 1), []);
  assert.deepEqual(at(24, 6), [[509, 1], [511, 4]]);
  assert.deepEqual(at(4215, 4), [[509, 1], [511, 10], [2561, 3]]);
});

test("stageSkills_ShouldStartTheSecondClassOver_WhenTheCharacterIsReborn", () => {
  const guide = { classes: [5, 18, 4019, 4078], reborn: 4019, skillOrder: [{ job: 5, skill: 36, to: 5 },
    { job: 18, skill: 226, to: 10 }, { job: 18, skill: 232, to: 4 }, { job: 4019, skill: 226, to: 3 },
    { job: 4078, skill: 2475, to: 2 }] } as BuildGuide;
  const at = (job: number, jobLevel: number) => [...stageSkills(guide, { job, jobLevel } as BuildStage)];
  assert.deepEqual(at(18, 50), [[36, 5], [226, 10], [232, 4]]);
  assert.deepEqual(at(4019, 3), [[36, 5], [226, 2]]);
  assert.deepEqual(at(4078, 3), [[36, 5], [226, 3], [2475, 2]]);
  assert.deepEqual(skillSteps(guide)[3], { job: 4019, skill: 226, to: 3, from: 0, jobLevel: 4 });
});

test("pointsAt_ShouldAddRebirthsPoints_WhenTheCharacterIsReborn", () => {
  const guide = { classes: [5, 18, 4019, 4078], reborn: 4019 } as BuildGuide;
  const at = (job: number) => pointsAt(GAME, guide, { job, level: 99 } as BuildStage) - GAME.data.statPoints[98];
  assert.deepEqual([5, 18, 4019, 4078].map(at), [0, 0, 100, 100]);
  assert.equal(pointsAt(GAME, { classes: [24] } as BuildGuide, { job: 24, level: 99 } as BuildStage),
    GAME.data.statPoints[98]);
});

test("maxed_ShouldKeepWhatDoesNotChange_WhenASlotOnlyChangesSome", () => {
  const gear = [{ slot: "EQI_ARMOR", item: 2314, refine: 7, step: 3, best: { refine: 15, rolls: [[17, 300]] } },
    { slot: "EQI_SHOES", item: 2405 }] as GearRow[];
  assert.deepEqual(maxed({ gear } as BuildStage).gear, [{ slot: "EQI_ARMOR", item: 2314, refine: 15, step: 3,
    rolls: [[17, 300]] }, { slot: "EQI_SHOES", item: 2405 }]);
});

test("stageCaps_ShouldCountMeleeDamage_WhenTheMainAttackIsMeleeWithAGunInHand", () => {
  const guide = GUIDES.find(({ slug }) => slug === "point-blank-gunslinger")!;
  const stage = guide.stages.find(({ attack }) => attack === FIRE_DANCE)!;
  const range = (attack: number) =>
    stageCaps(GAME, guide, { ...stage, attack }).find(({ layer }) => layer.key === "range")!.value;
  const { bonuses } = computeStatus(GAME, stageBuild(GAME, guide, stage));
  assert.equal(range(FIRE_DANCE), bonuses.get("bShortAtkRate"));
  assert.equal(range(DESPERADO), bonuses.get("bLongAtkRate"));
  assert.notEqual(range(FIRE_DANCE), range(DESPERADO));
});

test("delayCut_ShouldCountBothKindsOfDelayBonus_WhenGivenASkillsOwnAndAGeneralOne", () => {
  const status = (options: [number, number][]) => computeStatus(GAME, { job: 4215, baseLevel: 110, jobLevel: 50, stats:
    { str: 1, agi: 1, vit: 1, int: 1, dex: 1, luk: 1, pow: 0, sta: 0, wis: 0, spl: 0, con: 0, crt: 0 }, skills: {},
    equipment: [{ slot: "EQI_SHOES", item: 2405, options: options.map(([id, value]) => ({ id, value })) }] });
  const cut = (attack: number, ...options: [number, number][]) =>
    delayCut(GAME, { attack } as BuildStage, status(options));
  assert.equal(cut(DESPERADO, [171, 20]), 20);
  assert.equal(cut(DESPERADO, [558, 20]), 0);
  assert.equal(cut(CART_REVOLUTION, [171, 20]), undefined);	// it has none
  assert.equal(cut(FIRE_DANCE, [558, 20]), 20);	// 100 ms of 500
  assert.equal(cut(FIRE_DANCE, [558, 20], [171, 50]), 60);
});

test("buildMentions_ShouldLeaveOutWhatAGuideAdvisesAgainst_WhenOnlyItsReasonsNameIt", () => {
  const guide = { slug: "g", skillOrder: [], consumables: ["{item:909}"], stages: [{ farming: [], roadmap:
    [{ where: "{map:a1_fild01}", goal: "", why: "{monster:1002}" }], gear: [{ item: 1201, cap: "Not {item:1204}." }] }] };
  assert.deepEqual([...buildMentions([guide as unknown as BuildGuide], DATABASE, SKILLS).keys()].sort(),
    ["/database/items/1201", "/database/items/909", "/database/maps/a1_fild01"]);
});

// The maxed gear may pass them: its items and cards bring more than they'd need for other reasons, and the page marks it.
test("caps_ShouldNeverBePassed_WhenGivenEveryGuide", () => {
  everyStage((stage, guide) => [
    ...stageCaps(GAME, guide, stage).filter(({ value, cap }) => value > cap).map(({ layer }) => layer.label),
    ...computeStatus(GAME, stageBuild(GAME, guide, stage)).aspd >= GAME.data.battle.max_aspd ? ["ASPD"] : []]);
});

test("buildPage_ShouldShowNoGapsAndCountTheSlotsToOpen_WhenGivenEveryStage", () => {
  for (const guide of GUIDES) for (const stage of guide.stages) {
    const page = String(buildPage(guide, stage.stage, DATA));
    assert.doesNotMatch(page, /undefined|NaN|\(gone\)|No longer drops|\[object/, `${guide.slug} ${stage.stage}`);
    const opens = bothSets(stage).some(({ item, cards }) => slotsToOpen(DATABASE.item.get(item)!, cards));
    assert.equal(/Open \d slots? with Socket Shards/.test(page), opens, `${guide.slug} ${stage.stage}`);
  }
});

test("buildPage_ShouldShowTheMaxedGear_WhenOnlySomeGuidesHaveIt", () => {
  for (const guide of GUIDES) for (const stage of guide.stages) {
    const has = stage.gear.some(({ best }) => best);
    assert.equal(/Maxed out at level/.test(String(buildPage(guide, stage.stage, DATA))), has, `${guide.slug} ${stage.stage}`);
  }
});

test("buildPage_ShouldShowTheMaxedGearsBonusesAndLimits_WhenTheReachableGearHasNoneOfThem", () => {
  const guide = GUIDES.find(({ slug }) => slug === "cart-cannon-biolo")!;
  const page = String(buildPage(guide, "beginner", DATA)).replace(/\s+/g, " ");
  assert.match(page, /<td>Race damage<\/td> ?<td>0%<\/td> ?<td>60% <strong>\(at the limit\)<\/strong><\/td> ?<td>60%<\/td>/);
});
