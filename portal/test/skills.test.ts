import assert from "node:assert/strict";
import { test } from "node:test";
import { expNeeded, jobBonus, loadSkills, openTrees, type SkillData, skillPlan, skillTrees, statCost } from "../src/skills.ts";

// A first class inheriting a novice tree, and a second class with its first class's and its own: Fire Pillar needs
// Fire Bolt 5, and Sightrasher job level 40. First Aid is a quest skill, which no skill point teaches.
const DATA: SkillData = {
  skills: { 1: "Basic Skill", 19: "Fire Bolt", 20: "Lightning Bolt", 80: "Fire Pillar", 81: "Sightrasher",
    142: "First Aid" },
  unspent: [142],
  unlearnable: [142],
  resetCost: 500, traitCap: 110,
  jobs: {
    0: { trees: [[0, [[1, 9, [], 0], [142, 1, [], 0]]]], bonus: [], statCap: 99, maxJobLevel: 10, baseExp: 0,
      jobExp: 1 },
    2: { trees: [[0, [[1, 9, [], 0], [142, 1, [], 0]]], [2, [[19, 10, [], 0], [20, 10, [], 0]]]],
      bonus: [[2, 3], [4, 3], [6, 4]], statCap: 99, maxJobLevel: 50 },
    9: { trees: [[0, [[1, 9, [], 0], [142, 1, [], 0]]], [2, [[19, 10, [], 0], [20, 10, [], 0]]],
      [9, [[80, 10, [[19, 5]], 0], [81, 10, [], 40]]]], bonus: [], statCap: 99, maxJobLevel: 50 },
  },
  cells: {},
  expTables: [[9, 16, 25, 999999999], [10, 18, 999999999]],
};
const WIZARD = { classId: 9, jobLevel: 30, skillPoints: 5, changeLevel: 0 };

test("jobBonus_ShouldCountEachStatTheJobLevelsSoFarAdd_WhenGivenAJobLevel", () => {
  assert.deepEqual(jobBonus(DATA, 2, 1), [0, 0, 0, 0, 0, 0]);
  assert.deepEqual(jobBonus(DATA, 2, 5), [0, 0, 0, 2, 0, 0]);
  assert.deepEqual(jobBonus(DATA, 2, 50), [0, 0, 0, 2, 1, 0]);
});

test("expNeeded_ShouldGiveTheLevelsEXP_WhenBelowTheHighestLevel", () => {
  assert.equal(expNeeded(DATA, 0, "baseExp", 1), 9);
  assert.equal(expNeeded(DATA, 0, "baseExp", 3), 25);
  assert.equal(expNeeded(DATA, 0, "jobExp", 2), 18);
});

test("expNeeded_ShouldGiveNull_WhenAtTheHighestLevelOrWithoutATable", () => {
  assert.equal(expNeeded(DATA, 0, "baseExp", 4), null);
  assert.equal(expNeeded(DATA, 0, "jobExp", 3), null);
  assert.equal(expNeeded(DATA, 2, "baseExp", 1), null);
});

test("jobBonus_ShouldAddNothing_WhenGivenAClassWithoutData", () => {
  assert.deepEqual(jobBonus(DATA, 4046, 50), [0, 0, 0, 0, 0, 0]);
});

test("statCost_ShouldFollowRenewalsFormula_WhenGivenAStatsValue", () => {
  assert.deepEqual([1, 10, 11, 20, 21, 90, 91, 99, 100, 104, 105].map(statCost),
    [2, 2, 3, 3, 4, 10, 11, 11, 16, 16, 20]);
});

test("skillTrees_ShouldGiveEachTreesLevelsAndTheSkillsOutsideThem_WhenGivenLearnedSkills", () => {
  const { trees, other } = skillTrees(DATA, { ...WIZARD, skillPoints: 0 },
    new Map([[1, 9], [19, 4], [80, 1], [5000, 1]]));
  assert.deepEqual(trees.map((tree) => tree.classId), [0, 2, 9]);
  assert.deepEqual(trees[1].skills, [{ id: 19, name: "Fire Bolt", level: 4, max: 10, missing: [], raisable: false },
    { id: 20, name: "Lightning Bolt", level: 0, max: 10, missing: [], raisable: false }]);
  assert.deepEqual(other, [{ id: 5000, name: "Skill 5000", level: 1 }]);
});

test("skillTrees_ShouldSayWhatASkillStillNeeds_WhenGivenUnmetRequirements", () => {
  // Every tree is open: 9 novice points and 49 first-class ones are spent.
  const wizard = skillTrees(DATA, WIZARD, new Map([[1, 9], [19, 4], [20, 10], [5000, 35]])).trees[2].skills;
  assert.deepEqual(wizard.map((skill) => [skill.missing, skill.raisable]),
    [[["Fire Bolt 5"], false], [["job level 40"], false]]);
});

test("skillTrees_ShouldRaiseSkillsInTheOpenTreesOnly_WhenEarlierClassPointsRemain", () => {
  const trees = skillTrees(DATA, WIZARD, new Map([[1, 9], [19, 5], [20, 10]])).trees;
  assert.deepEqual(trees.map((tree) => tree.skills.map((skill) => skill.raisable)),
    [[false, false], [true, false], [false, false]]);
});

test("skillTrees_ShouldNotRaiseAnUnlearnedQuestSkill_WhenGivenSkillPoints", () => {
  const novice = skillTrees(DATA, { ...WIZARD, classId: 0 }, new Map([[1, 5]])).trees[0].skills;
  assert.deepEqual(novice.map((skill) => [skill.name, skill.raisable]), [["Basic Skill", true], ["First Aid", false]]);
});

test("openTrees_ShouldOpenEachTreeOnceTheEarlierOnesPointsAreSpent_WhenGivenSpentPoints", () => {
  assert.deepEqual(openTrees(DATA, WIZARD, new Map([[1, 5]])), { open: 1, needed: 4 });
  // First Aid is a quest skill, so it doesn't count.
  assert.deepEqual(openTrees(DATA, WIZARD, new Map([[1, 9], [142, 1]])), { open: 2, needed: 49 });
  assert.deepEqual(openTrees(DATA, { ...WIZARD, changeLevel: 40 }, new Map([[1, 9], [19, 10], [20, 10]])),
    { open: 2, needed: 19 });
  assert.deepEqual(openTrees(DATA, WIZARD, new Map([[1, 9], [19, 10], [20, 10], [5000, 29]])),
    { open: 3, needed: 0 });
  assert.deepEqual(openTrees(DATA, { ...WIZARD, classId: 2 }, new Map([[1, 9]])), { open: 2, needed: 0 });
});

test("loadSkills_ShouldGiveTranscendentClassesTheirWholeLine_WhenCalled", () => {
  const data = loadSkills();
  // High Wizard: the Novice, Magician and Wizard trees, then its own; Super Novice's job bonus; babies' lower cap.
  assert.deepEqual(data.jobs[4010].trees.map(([classId]) => classId), [0, 2, 9, 4010]);
  assert.equal(data.skills[19], "Fire Bolt");
  // The Magician's tab in the game's skill window has Fire Bolt in the first row's sixth cell, and every tree's skill
  // has a cell (skilltree.json is rewritten after skills.json).
  assert.equal(data.cells[2][19], 5);
  assert.deepEqual(Object.values(data.jobs).flatMap((job) => job.trees.flatMap(([classId, skills]) => skills
    .filter(([id]) => data.cells[classId]?.[id] === undefined).map(([id]) => `${classId}:${id}`))), []);
  assert.ok(data.jobs[23].bonus.length);
  assert.ok(data.jobs[4024].statCap < data.jobs[4010].statCap);
});

// Every tree is open: 9 novice points and 49 first-class ones are spent.
const OPEN = new Map([[1, 9], [20, 10], [5000, 39]]);

test("skillPlan_ShouldRaiseTheNeedsFirst_WhenGivenASkillThatNeedsAnother", () => {
  assert.deepEqual(skillPlan(DATA, { ...WIZARD, skillPoints: 10 }, OPEN, 80, 1), { points: 6,
    steps: [{ id: 19, name: "Fire Bolt", from: 0, to: 5 }, { id: 80, name: "Fire Pillar", from: 0, to: 1 }] });
});

test("skillPlan_ShouldKeepASkillsFirstPlace_WhenALaterNeedRaisesItFurther", () => {
  // Fire Pillar needs Sightrasher 1, which needs Fire Bolt 2, and then Fire Bolt 5.
  const trees: SkillData["jobs"][string]["trees"] = [...DATA.jobs[9].trees.slice(0, 2),
    [9, [[80, 10, [[81, 1], [19, 5]], 0], [81, 10, [[19, 2]], 0]]]];
  const data: SkillData = { ...DATA, jobs: { ...DATA.jobs, 9: { ...DATA.jobs[9], trees } } };
  const plan = skillPlan(data, { ...WIZARD, skillPoints: 10 }, OPEN, 80, 1);
  assert.deepEqual("steps" in plan && plan.steps.map((step) => [step.name, step.from, step.to]),
    [["Fire Bolt", 0, 5], ["Sightrasher", 0, 1], ["Fire Pillar", 0, 1]]);
});

test("skillPlan_ShouldTakeAQuestSkillAsGiven_WhenASkillNeedsIt", () => {
  // Fire Pillar needs First Aid, which the game gives.
  const trees: SkillData["jobs"][string]["trees"] = [...DATA.jobs[9].trees.slice(0, 2), [9, [[80, 10, [[142, 1]], 0]]]];
  const data: SkillData = { ...DATA, jobs: { ...DATA.jobs, 9: { ...DATA.jobs[9], trees } } };
  assert.deepEqual(skillPlan(data, WIZARD, OPEN, 80, 1),
    { points: 1, steps: [{ id: 80, name: "Fire Pillar", from: 0, to: 1 }] });
});

test("skillPlan_ShouldRaiseTheEarlierTreesFirst_WhenALaterTreesNeedComesFirst", () => {
  // Fire Pillar needs Sightrasher 1 (its own tree), then Fire Bolt 5, whose points open the Wizard tree.
  const trees: SkillData["jobs"][string]["trees"] = [...DATA.jobs[9].trees.slice(0, 2),
    [9, [[80, 10, [[81, 1], [19, 5]], 0], [81, 10, [], 0]]]];
  const data: SkillData = { ...DATA, jobs: { ...DATA.jobs, 9: { ...DATA.jobs[9], trees } } };
  const plan = skillPlan(data, { ...WIZARD, skillPoints: 10 }, new Map([[1, 9], [20, 10], [5000, 34]]), 80, 1);
  assert.deepEqual("steps" in plan && plan.steps.map((step) => step.name), ["Fire Bolt", "Sightrasher", "Fire Pillar"]);
});

test("skillPlan_ShouldSayWhyNot_WhenTheGameWouldRefuse", () => {
  assert.deepEqual(skillPlan(DATA, { ...WIZARD, skillPoints: 0 }, OPEN, 19, 1),
    { error: "That takes 1 skill point, and there are 0 left." });
  assert.deepEqual(skillPlan(DATA, WIZARD, OPEN, 80, 1), { error: "That takes 6 skill points, and there are 5 left." });
  assert.deepEqual(skillPlan(DATA, WIZARD, OPEN, 81, 1), { error: "Sightrasher needs job level 40." });
  assert.deepEqual(skillPlan(DATA, WIZARD, OPEN, 142, 1), { error: "First Aid can't be learned with skill points." });
  assert.deepEqual(skillPlan(DATA, { ...WIZARD, skillPoints: 10 }, new Map([[1, 9], [20, 10]]), 80, 1),
    { error: "As in game, the next 39 points must go to the earlier skill trees first." });
  assert.deepEqual(skillPlan(DATA, WIZARD, new Map([[1, 9], [20, 10]]), 20, 10),
    { error: "That skill can't be raised now. Reload the page and try again." });
});
