import assert from "node:assert/strict";
import { test } from "node:test";
import { jobBonus, loadSkills, openTrees, type SkillData, skillTrees, statCost } from "../src/skills.ts";

// A first class inheriting a novice tree, and a second class with its first class's and its own: Fire Pillar needs
// Fire Bolt 5, and Sightrasher job level 40. First Aid is a quest skill, which no skill point teaches.
const DATA: SkillData = {
  skills: { 1: "Basic Skill", 19: "Fire Bolt", 20: "Lightning Bolt", 80: "Fire Pillar", 81: "Sightrasher",
    142: "First Aid" },
  unspent: [142],
  unlearnable: [142],
  resetCost: 500,
  jobs: {
    0: { trees: [[0, [[1, 9, [], 0], [142, 1, [], 0]]]], bonus: [], statCap: 99, maxJobLevel: 10 },
    2: { trees: [[0, [[1, 9, [], 0], [142, 1, [], 0]]], [2, [[19, 10, [], 0], [20, 10, [], 0]]]],
      bonus: [[2, 3], [4, 3], [6, 4]], statCap: 99, maxJobLevel: 50 },
    9: { trees: [[0, [[1, 9, [], 0], [142, 1, [], 0]]], [2, [[19, 10, [], 0], [20, 10, [], 0]]],
      [9, [[80, 10, [[19, 5]], 0], [81, 10, [], 40]]]], bonus: [], statCap: 99, maxJobLevel: 50 },
  },
};
const WIZARD = { classId: 9, jobLevel: 30, skillPoints: 5, changeLevel: 0 };

test("jobBonus_ShouldCountEachStatTheJobLevelsSoFarAdd_WhenGivenAJobLevel", () => {
  assert.deepEqual(jobBonus(DATA, 2, 1), [0, 0, 0, 0, 0, 0]);
  assert.deepEqual(jobBonus(DATA, 2, 5), [0, 0, 0, 2, 0, 0]);
  assert.deepEqual(jobBonus(DATA, 2, 50), [0, 0, 0, 2, 1, 0]);
});

test("jobBonus_ShouldAddNothing_WhenGivenAClassWithoutData", () => {
  assert.deepEqual(jobBonus(DATA, 4046, 50), [0, 0, 0, 0, 0, 0]);
});

test("statCost_ShouldFollowThePreRenewalFormula_WhenGivenAStatsValue", () => {
  assert.deepEqual([1, 10, 11, 20, 21, 90, 91, 98].map(statCost), [2, 2, 3, 3, 4, 10, 11, 11]);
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
  assert.ok(data.jobs[23].bonus.length);
  assert.ok(data.jobs[4024].statCap < data.jobs[4010].statCap);
});
