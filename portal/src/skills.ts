import { readFileSync } from "node:fs";

/** Each job's skill trees, job bonus, stat cap and max job level, each skill's name, and the Job Master's reset price
 * (db/pre-re/skill_tree.yml, skill_db.yml, job_stats.yml and job_exp.yml, conf/battle/player.conf and
 * conf/import/battle_conf.txt, npc/custom/jobmaster.txt), written by deploy/skills/build.py. */
export interface SkillData {
  /** Each skill's name, by skill ID. */
  skills: Record<string, string>;
  /** The skills that don't count toward a character's spent skill points: quest skills, and wedding skills other than
   * the Soul Linker's spirits (pc.cpp's pc_calc_skillpoint). */
  unspent: number[];
  /** The skills no skill point can teach from level 0: quest, wedding and spirit skills (pc.cpp's
   * pc_calc_skilltree). */
  unlearnable: number[];
  /** The zeny a stat or skill reset costs per base level, twice that for both. */
  resetCost: number;
  /** By class ID: its trees, the inherited ones first, each as [the class whose tree it is, its skills]; the stats its
   * job levels add, as [job level, stat] with stat 0 (STR) to 5 (LUK); the highest a stat can be raised to; and its
   * max job level. */
  jobs: Record<string, { trees: [number, TreeSkill[]][]; bonus: [number, number][]; statCap: number;
    maxJobLevel: number }>;
}

/** A skill in a tree: [skill, max level, [skill it needs, level][], job level it needs (0 for none)]. */
type TreeSkill = [number, number, [number, number][], number];

export interface SkillTree {
  /** The class whose tree it is. */
  classId: number;
  /** Each skill with its level, what learning it still needs (`missing`) and whether a skill point can go to it now. */
  skills: { id: number; name: string; level: number; max: number; missing: string[]; raisable: boolean }[];
}

/** What the skill tree depends on: the character's class, job level, skill points left, and the job level it changed
 * to its second class at (0 if the game hasn't recorded one). */
type Trainee = { classId: number; jobLevel: number; skillPoints: number; changeLevel: number };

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

/**
 * How many of a class's trees, from the first, can take its skill points, and how many more points the earlier ones
 * need before the next opens (pc.cpp's pc_calc_skilltree_normalize_job, as player_skillup_limit has it): only the
 * novice tree until a point is spent for each of the novice's job levels after the first, then for a second class
 * only it and the first class's until the same is true of the job levels it changed class at.
 */
export function openTrees(data: SkillData, character: Trainee, learned: Map<number, number>) {
  const trees = data.jobs[character.classId]?.trees ?? [];
  const unspent = new Set(data.unspent);
  const spent = [...learned].reduce((sum, [id, level]) => sum + (unspent.has(id) ? 0 : level), 0);
  const novice = (data.jobs[trees[0]?.[0]]?.maxJobLevel ?? 1) - 1;
  if (spent < novice) return { open: 1, needed: novice - spent };
  // A second class has the novice tree, its first class's and its own; a Super Novice's own follows the novice's.
  if (trees.length >= 3) {
    const first = (character.changeLevel || data.jobs[trees[1][0]].maxJobLevel) - 1;
    if (spent - novice < first) return { open: 2, needed: novice + first - spent };
  }
  return { open: trees.length, needed: 0 };
}

/** A class's skill trees with the level `learned` has of each skill (0 if none), and the learned skills that are in
 * none of them. */
export function skillTrees(data: SkillData, character: Trainee, learned: Map<number, number>) {
  const name = (id: number) => data.skills[id] ?? `Skill ${id}`;
  const { open } = openTrees(data, character, learned);
  const unlearnable = new Set(data.unlearnable);
  const trees: SkillTree[] = (data.jobs[character.classId]?.trees ?? []).map(([tree, skills], i) => ({ classId: tree,
    skills: skills.map(([id, max, needs, jobLevel]) => {
      const level = learned.get(id) ?? 0;
      const missing = [...needs.filter(([need, needed]) => (learned.get(need) ?? 0) < needed)
        .map(([need, needed]) => `${name(need)} ${needed}`),
        ...character.jobLevel < jobLevel ? [`job level ${jobLevel}`] : []];
      return { id, name: name(id), level, max, missing,
        raisable: i < open && level < max && !missing.length && character.skillPoints > 0
          && (level > 0 || !unlearnable.has(id)) };
    }) }));
  const inTrees = new Set(trees.flatMap((tree) => tree.skills.map((skill) => skill.id)));
  const other = [...learned].filter(([id]) => !inTrees.has(id)).map(([id, level]) => ({ id, name: name(id), level }));
  return { trees, other };
}
