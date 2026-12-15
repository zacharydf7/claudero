import { readFileSync } from "node:fs";

/** Each job's skill trees, job bonus and stat cap, and each skill's name (db/pre-re/skill_tree.yml, skill_db.yml and
 * job_stats.yml, conf/battle/player.conf and conf/import/battle_conf.txt), written by deploy/skills/build.py. */
export interface SkillData {
  /** Each skill's name, by skill ID. */
  skills: Record<string, string>;
  /** By class ID: its trees, the inherited ones first, each as [the class whose tree it is, [skill, max level][]]; the
   * stats its job levels add, as [job level, stat] with stat 0 (STR) to 5 (LUK); and the highest a stat can be
   * raised to. */
  jobs: Record<string, { trees: [number, [number, number][]][]; bonus: [number, number][]; statCap: number }>;
}

export interface SkillTree {
  /** The class whose tree it is. */
  classId: number;
  skills: { id: number; name: string; level: number; max: number }[];
}

export function loadSkills(): SkillData {
  return JSON.parse(readFileSync(new URL("./skills.json", import.meta.url), "utf8"));
}

/** The stats, STR to LUK, that a class's job level adds. */
export function jobBonus(data: SkillData, classId: number, jobLevel: number) {
  const bonus = [0, 0, 0, 0, 0, 0];
  for (const [level, stat] of data.jobs[classId]?.bonus ?? []) if (level <= jobLevel) bonus[stat]++;
  return bonus;
}

/** The status points that raising a stat from `value` to `value + 1` costs (pc.cpp's pre-renewal
 * PC_STATUS_POINT_COST). */
export function statCost(value: number) {
  return 1 + Math.floor((value + 9) / 10);
}

/** A class's skill trees with the level `learned` has of each skill (0 if none), and the learned skills that are in
 * none of them. */
export function skillTrees(data: SkillData, classId: number, learned: Map<number, number>) {
  const name = (id: number) => data.skills[id] ?? `Skill ${id}`;
  const trees: SkillTree[] = (data.jobs[classId]?.trees ?? []).map(([tree, skills]) => ({ classId: tree,
    skills: skills.map(([id, max]) => ({ id, name: name(id), level: learned.get(id) ?? 0, max })) }));
  const inTrees = new Set(trees.flatMap((tree) => tree.skills.map((skill) => skill.id)));
  const other = [...learned].filter(([id]) => !inTrees.has(id)).map(([id, level]) => ({ id, name: name(id), level }));
  return { trees, other };
}
