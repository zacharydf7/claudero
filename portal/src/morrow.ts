// What an account has had done in Morrow (#313, npc/custom/morrow.txt).

/** What fills one Morning, in base EXP earned at the highest level: MORNING_EXP in src/map/pc.hpp. */
const MORNING = 10_000_000_000;

/** The jobs, five days each, in the order of #MwJob. */
const JOBS = ["a storehouse", "a kitchen", "a bell", "a workbench", "a fish stall", "somewhere to sleep", "a notice board", "a library",
  "a stable", "a wardrobe", "a school", "a band"];

/** The account variables morningsGiven reads. */
export const MORROW_NUMBERS = ["#ExpAtCap", "#MwJob", "#MwGifts"];

/** The line on Morrow's guide about the account's Mornings, from its variables of MORROW_NUMBERS. */
export function morningsGiven(numbers: Map<string, number[]>) {
  const [earned] = numbers.get("#ExpAtCap") ?? [0], days = numbers.get("#MwJob") ?? [], [gifts] = numbers.get("#MwGifts") ?? [0];
  const given = JOBS.reduce((sum, _, job) => sum + (days[job] ?? 0), 0), left = Math.floor(earned / MORNING) - given - gifts;
  const next = Math.floor(earned % MORNING * 100 / MORNING);
  return `You have ${left} ${left === 1 ? "Morning" : "Mornings"} to give, and the next one is ${next}% full. You've given ${given} of 60: ${
    JOBS.map((job, i) => `${job} (${days[i] ?? 0} of 5)`).join(", ")}.`;
}
