import assert from "node:assert/strict";
import { test } from "node:test";
import { jobBonus, loadSkills, type SkillData, skillTrees, statCost } from "../src/skills.ts";

// A first class inheriting a novice tree, and a second class with its first class's and its own.
const DATA: SkillData = {
  skills: { 1: "Basic Skill", 19: "Fire Bolt", 20: "Lightning Bolt", 80: "Fire Pillar" },
  jobs: {
    2: { trees: [[0, [[1, 9]]], [2, [[19, 10], [20, 10]]]], bonus: [[2, 3], [4, 3], [6, 4]], statCap: 99 },
    9: { trees: [[0, [[1, 9]]], [2, [[19, 10], [20, 10]]], [9, [[80, 10]]]], bonus: [], statCap: 99 },
  },
};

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
  const { trees, other } = skillTrees(DATA, 9, new Map([[1, 9], [19, 4], [80, 1], [5000, 1]]));
  assert.deepEqual(trees.map((tree) => tree.classId), [0, 2, 9]);
  assert.deepEqual(trees[1].skills, [{ id: 19, name: "Fire Bolt", level: 4, max: 10 },
    { id: 20, name: "Lightning Bolt", level: 0, max: 10 }]);
  assert.deepEqual(other, [{ id: 5000, name: "Skill 5000", level: 1 }]);
});

test("loadSkills_ShouldGiveTranscendentClassesTheirWholeLine_WhenCalled", () => {
  const data = loadSkills();
  // High Wizard: the Novice, Magician and Wizard trees, then its own; Super Novice's job bonus; babies' lower cap.
  assert.deepEqual(data.jobs[4010].trees.map(([classId]) => classId), [0, 2, 9, 4010]);
  assert.equal(data.skills[19], "Fire Bolt");
  assert.ok(data.jobs[23].bonus.length);
  assert.ok(data.jobs[4024].statCap < data.jobs[4010].statCap);
});
