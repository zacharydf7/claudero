import { readFileSync } from "node:fs";

/** Each job's skill trees, job bonus, stat cap, max job level and EXP tables, each skill's name, and the Job Master's
 * reset price
 * (db/re/skill_tree.yml, skill_db.yml, job_stats.yml and job_exp.yml, conf/battle/player.conf and
 * conf/import/battle_conf.txt, npc/custom/jobmaster.txt), written by deploy/skills/build.py. */
export interface SkillData {
  /** Each skill's name, by skill ID. */
  skills: Record<string, string>;
  /** The skills that don't count toward a character's spent skill points: quest skills, and wedding skills other than
   * the Soul Linker's spirits (pc.cpp's pc_calc_skillpoint). */
  unspent: number[];
  /** The skills no skill point can teach from level 0: quest skills, which come with the class, and wedding and spirit
   * skills (pc.cpp's pc_calc_skilltree). */
  unlearnable: number[];
  /** The zeny a stat or skill reset costs per base level, twice that for both. */
  resetCost: number;
  /** The highest a fourth class can raise a trait to. */
  traitCap: number;
  /** By class ID: its trees, the inherited ones first, each as [the class whose tree it is, its skills]; the stats its
   * job levels add, as [job level, stat] with stat 0 (STR) to 5 (LUK); the highest a stat can be raised to; its
   * max job level; and its base and job EXP tables, by place in expTables (none for a class the game gives none). */
  jobs: Record<string, { trees: [number, TreeSkill[]][]; bonus: [number, number][]; statCap: number;
    maxJobLevel: number; baseExp?: number; jobExp?: number }>;
  /** Each EXP table: the EXP each level takes to reach the next, from level 1. Its last level's entry is a stand-in,
   * since that level is the highest. */
  expTables: number[][];
  /** By the class ID whose tree it is, each skill's cell in the skill window's grid of TREE_COLUMNS columns, counted
   * row by row from 0 (portal/src/skilltree.json, written from the game client by deploy/skills/tree.py). */
  cells: Record<string, Record<string, number>>;
}

/** The columns of the skill window's grid. */
export const TREE_COLUMNS = 7;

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
  const read = (file: string) => JSON.parse(readFileSync(new URL(file, import.meta.url), "utf8"));
  return { ...read("./skills.json"), cells: read("./skilltree.json") };
}

/** The stats, STR to LUK, that a class's job level adds. */
export function jobBonus(data: SkillData, classId: number, jobLevel: number) {
  const bonus = [0, 0, 0, 0, 0, 0];
  for (const [level, stat] of data.jobs[classId]?.bonus ?? []) if (level <= jobLevel) bonus[stat]++;
  return bonus;
}

/** The EXP a character's base or job level takes to reach the next, or null at its class's highest level. */
export function expNeeded(data: SkillData, classId: number, kind: "baseExp" | "jobExp", level: number) {
  const index = data.jobs[classId]?.[kind];
  const table = index === undefined ? undefined : data.expTables[index];
  return table && level < table.length ? table[level - 1] : null;
}

/** The status points that raising a stat from `value` to `value + 1` costs (pc.cpp's
 * PC_STATUS_POINT_COST). */
export function statCost(value: number) {
  return value < 100 ? 2 + Math.floor((value - 1) / 10) : 16 + 4 * Math.floor((value - 100) / 5);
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

/** A skill a plan raises, from its level now to the level the plan takes it to. */
export type PlanStep = { id: number; name: string; from: number; to: number };

/**
 * The skills, needs first, that learning skill `id` to `level` raises, and the skill points that takes, as the game
 * would take them one at a time; or why the game won't, as `error`.
 */
export function skillPlan(data: SkillData, character: Trainee, learned: Map<number, number>, id: number,
  level: number): { steps: PlanStep[]; points: number } | { error: string } {
  const name = (skill: number) => data.skills[skill] ?? `Skill ${skill}`;
  const trees = data.jobs[character.classId]?.trees ?? [];
  const tree = new Map<number, { index: number; max: number; needs: [number, number][]; jobLevel: number }>();
  trees.forEach(([, skills], index) => skills.forEach(([skill, max, needs, jobLevel]) => {
    if (!tree.has(skill)) tree.set(skill, { index, max, needs, jobLevel });
  }));
  const target = tree.get(id);
  if (!target || level <= (learned.get(id) ?? 0) || level > target.max) {
    return { error: "That skill can't be raised now. Reload the page and try again." };
  }
  const unlearnable = new Set(data.unlearnable);
  const steps: PlanStep[] = [];
  const planned = new Map(learned);
  // Raises each need first, then the skill, which keeps its first place if a later need raises it further.
  const raise = (skill: number, to: number): string | null => {
    const from = planned.get(skill) ?? 0;
    if (from >= to) return null;
    const info = tree.get(skill)!;
    if (!from && unlearnable.has(skill)) return `${name(skill)} can't be learned with skill points.`;
    if (character.jobLevel < info.jobLevel) return `${name(skill)} needs job level ${info.jobLevel}.`;
    for (const [need, needed] of info.needs) {
      // A quest skill, which the game gives once its tree opens.
      if (unlearnable.has(need)) continue;
      const error = raise(need, needed);
      if (error) return error;
    }
    const step = steps.find((s) => s.id === skill);
    if (step) step.to = to;
    else steps.push({ id: skill, name: name(skill), from, to });
    planned.set(skill, to);
    return null;
  };
  const error = raise(id, level);
  if (error) return { error };
  // The game sends each point to a later tree only once the earlier ones have theirs, so the earlier trees' skills go
  // first. No skill needs one from a later tree, so each need stays ahead of the skills that need it.
  steps.sort((a, b) => tree.get(a.id)!.index - tree.get(b.id)!.index);
  const spent = new Map(learned);
  for (const step of steps) {
    for (let at = step.from; at < step.to; at++) {
      if (tree.get(step.id)!.index >= openTrees(data, character, spent).open) {
        // The points the earlier trees still need now, before this plan's own.
        const { needed } = openTrees(data, character, learned);
        return { error: `As in game, the next ${needed} point${needed === 1 ? "" : "s"} must go to the earlier `
          + "skill trees first." };
      }
      spent.set(step.id, at + 1);
    }
  }
  const points = steps.reduce((sum, step) => sum + step.to - step.from, 0);
  if (points > character.skillPoints) {
    return { error: `That takes ${points} skill point${points === 1 ? "" : "s"}, and there `
      + `${character.skillPoints === 1 ? "is" : "are"} ${character.skillPoints} left.` };
  }
  return { steps, points };
}
