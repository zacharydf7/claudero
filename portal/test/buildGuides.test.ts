import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { type BuildGuide, type BuildStage, buildMentions, delayCut, dropShare, linkReferences, loadBuildGuides,
  references, resolve, skillSteps, slotsToOpen, stageBuild, stageCaps, stageSkills, statPoints }
  from "../src/buildGuides.ts";
import { type BuildData, buildPage, itemOrigins } from "../src/buildGuideViews.ts";
import { canWear } from "../src/calc/benchmark.ts";
import { Game } from "../src/calc/game.ts";
import { computeStatus } from "../src/calc/status.ts";
import { affixPool, dropRange, loadCrafting, reviewGear } from "../src/crafting.ts";
import { loadDatabase } from "../src/database.ts";
import { loadItemUses } from "../src/items.ts";
import { loadObtainable } from "../src/obtainable.ts";
import { loadSkills } from "../src/skills.ts";
import type { ItemStack } from "../src/store.ts";

const GUIDES = loadBuildGuides(), OBTAINABLE = loadObtainable();
const DATA: BuildData = { game: Game.load(), database: loadDatabase(), skills: loadSkills(), crafting: loadCrafting(),
  itemUses: loadItemUses(), hiddenMonster: (id) => OBTAINABLE.isHidden("monsters", id) };
const DESPERADO = 516, FIRE_DANCE = 2561;
const { game: GAME, database: DATABASE, skills: SKILLS, crafting: CRAFTING } = DATA;

/** Runs a check on every stage of every guide, and names the stage in what it finds wrong. */
function everyStage(check: (stage: BuildStage, guide: BuildGuide) => string[]) {
  assert.ok(GUIDES.length);
  assert.deepEqual(GUIDES.flatMap((guide) => guide.stages.flatMap((stage) =>
    check(stage, guide).map((wrong) => `${guide.slug}, ${stage.stage}: ${wrong}`))), []);
}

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
  everyStage(({ job, level, gear }) => gear.flatMap(({ item, budget }) => [item, ...budget ? [budget] : []])
    .filter((id) => !canWear(GAME, GAME.job(job).name, GAME.item(id), level)).map((id) => GAME.item(id).name));
});

test("gear_ShouldHaveNoMoreSlotsThanSocketShardsOpen_WhenGivenEveryGuide", () => {
  const most = ({ slot }: { slot: string }) =>
    slot === "EQI_HAND_R" ? 4 : ["EQI_ARMOR", "EQI_HAND_L"].includes(slot) ? 3 : 2;
  everyStage(({ gear }) => gear.filter((row) => (row.cards?.length ?? 0) > most(row)
    || slotsToOpen(DATABASE.item.get(row.item)!, row.cards) && !CRAFTING.socketable.includes(row.item))
    .map(({ item }) => GAME.item(item).name));
});

test("gear_ShouldAskOnlyForBonusesItCanRollAtThatLevel_WhenGivenEveryGuide", () => {
  everyStage(({ level, gear }) => gear.flatMap(({ item, rolls = [] }) => rolls.filter(([id, least]) => {
    const family = CRAFTING.families.find(({ options }) => options.includes(id));
    const stack = { itemId: item, refine: 0, cards: [], options: [] } as unknown as ItemStack;
    const tier = reviewGear(CRAFTING, DATABASE, stack, level).rolls;
    const [low, high] = family && tier ? dropRange(family, tier) : [0, 0];
    return !family?.weights[affixPool(DATABASE, item)] || least < low || least > high;
  }).map(([id]) => `${GAME.item(item).name} with bonus ${id}`)));
});

test("items_ShouldAllSayWhereTheyComeFrom_WhenGivenEveryGuide", () => {
  everyStage(({ gear }, guide) => gear
    .flatMap(({ item, budget, cards = [] }) => [item, ...budget ? [budget] : [], ...cards])
    .filter((id) => !itemOrigins(id, guide, DATA).length).map((id) => GAME.item(id).name));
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
  everyStage(({ job, level, stats }) => [
    ...statPoints(stats) > GAME.data.statPoints[level - 1] ? ["too many points"] : [],
    ...Object.entries(stats).filter(([, value]) => value > SKILLS.jobs[job].statCap)
      .map(([stat]) => `${stat} over its cap`)]);
});

test("stats_ShouldNeverGoDown_WhenGivenTheNextStage", () => {
  assert.deepEqual(GUIDES.flatMap(({ stages }) => stages.slice(1).flatMap(({ stage, stats }, i) =>
    Object.entries(stages[i].stats).filter(([stat, value]) => (stats[stat as keyof typeof stats] ?? 1) < value)
      .map(([stat]) => `${stage} ${stat}`))), []);
});

test("skillOrder_ShouldMeetEachSkillsNeedsAndLevels_WhenFollowedStepByStep", () => {
  for (const guide of GUIDES) {
    const have = new Map<number, number>();
    for (const { job, skill, to } of skillSteps(guide)) {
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
  assert.equal(cut(FIRE_DANCE, [558, 20]), 20);	// 100 ms of 500
  assert.equal(cut(FIRE_DANCE, [558, 20], [171, 50]), 60);
});

test("dropShare_ShouldMatchTheServersLevelPenalty_WhenGivenEachStep", () => {
  const file = readFileSync(new URL("../../db/re/level_penalty.yml", import.meta.url), "utf8");
  const steps = [...file.slice(file.indexOf("- Type: Drop"))
    .matchAll(/Difference: (-?\d+)\s+Rate: (\d+)/g)].map(([, away, rate]) => [Number(away), Number(rate)]);
  assert.equal(steps.length, 10);
  for (const [away, rate] of steps) {
    assert.equal(dropShare(away), rate);
    assert.notEqual(dropShare(away - Math.sign(away)), rate);
  }
});

test("buildMentions_ShouldLeaveOutWhatAGuideAdvisesAgainst_WhenOnlyItsReasonsNameIt", () => {
  const guide = { slug: "g", skillOrder: [], consumables: ["{item:909}"], stages: [{ farming: [], roadmap:
    [{ where: "{map:a1_fild01}", goal: "", why: "{monster:1002}" }], gear: [{ item: 1201, cap: "Not {item:1204}." }] }] };
  assert.deepEqual([...buildMentions([guide as unknown as BuildGuide], DATABASE, SKILLS).keys()].sort(),
    ["/database/items/1201", "/database/items/909", "/database/maps/a1_fild01"]);
});

test("caps_ShouldNeverBePassed_WhenGivenEveryGuide", () => {
  everyStage((stage, guide) => [
    ...stageCaps(GAME, guide, stage).filter(({ value, cap }) => value > cap).map(({ layer }) => layer.label),
    ...computeStatus(GAME, stageBuild(GAME, guide, stage)).aspd >= GAME.data.battle.max_aspd ? ["ASPD"] : []]);
});

test("buildPage_ShouldCountMoreKillsAtTheStagesLevelForCardsOnly_WhenAMonsterAlsoDropsAUnique", () => {
  const guide = GUIDES.find(({ slug }) => slug === "point-blank-gunslinger")!;
  const page = String(buildPage(guide, "intermediate", DATA));
  // The War Totem's unique, then its card
  assert.match(page, /<div>0\.1%, about 1,000 kills<\/div><div>0\.1%, about 1,000 kills, or 1,250 at level 72<\/div>/);
});

test("buildPage_ShouldShowNoGapsAndCountTheSlotsToOpen_WhenGivenEveryStage", () => {
  for (const guide of GUIDES) for (const { stage } of guide.stages) {
    const page = String(buildPage(guide, stage, DATA));
    assert.doesNotMatch(page, /undefined|NaN|\(gone\)|No longer drops|\[object/, `${guide.slug} ${stage}`);
    assert.match(page, /Open \d slots? with Socket Shards/);
  }
});
