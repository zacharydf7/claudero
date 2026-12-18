import type { WebRequest } from "./store.ts";

/** The most bonuses @lootfilter's keep list holds: LOOT_KEEP_MOST in src/map/pc.cpp. */
export const MAX_LOOT_KEEP = 20;
/** The highest least value a bonus can ask for: an option's value is a 16-bit number. */
export const MAX_LOOT_KEEP_LEAST = 32767;
/** The character variables the game keeps the list in: the option IDs, ending at the first 0, and each one's least. */
export const LOOT_KEEP_KEYS = ["LootKeepOpt", "LootKeepMin"];

/** A bonus on @lootfilter's keep list (#187): its option, and the least value a piece needs, 0 for any. */
export type LootKeepEntry = { option: number; least: number };

/** A bonus the keep list can take, with the name the search box offers it by. */
export type LootKeepChoice = { option: number; name: string };

/** The keep list the game saved, from the character's LOOT_KEEP_KEYS arrays. */
export function lootKeepList(arrays: Map<string, number[]>): LootKeepEntry[] {
  const options = arrays.get("LootKeepOpt") ?? [];
  const leasts = arrays.get("LootKeepMin") ?? [];
  const end = options.indexOf(0);
  return options.slice(0, Math.min(end < 0 ? options.length : end, MAX_LOOT_KEEP))
    .map((option, i) => ({ option, least: leasts[i] ?? 0 }));
}

/** A keep list as a LootKeep request's arg, "<option>:<least>,...", which F_WebLootKeep (npc/custom/commands.txt)
 * reads. */
export const lootKeepArg = (list: LootKeepEntry[]) => list.map((entry) => `${entry.option}:${entry.least}`).join(",");

function parseLootKeepArg(arg: string): LootKeepEntry[] {
  return arg ? arg.split(",").map((entry) => {
    const [option, least] = entry.split(":").map(Number);
    return { option, least };
  }) : [];
}

/** The character's keep list as the game will have it: the one its newest LootKeep request still waiting for the game
 * sets, or else `saved`. `requests` are the character's, newest first. */
export function currentLootKeep(saved: LootKeepEntry[], requests: WebRequest[]) {
  const waiting = requests.find((request) => request.kind === "LootKeep" && request.state === "pending");
  return waiting ? parseLootKeepArg(waiting.arg) : saved;
}

const wholeNumber = (value: unknown) => (typeof value === "string" && /^\d+$/.test(value) ? Number(value) : null);

/**
 * The keep list after one of the Loot filter keep list card's forms, or why it can't change. `form.do` picks the form:
 * "add" puts the bonus `choices` names `form.bonus` on the list at least `form.least`, or changes the least of one
 * already on it; "remove" takes `form.option` off.
 */
export function lootKeepChange(list: LootKeepEntry[], choices: LootKeepChoice[],
  form: Record<string, unknown>): LootKeepEntry[] | string {
  if (form.do === "remove") {
    const option = wholeNumber(form.option);
    if (!list.some((entry) => entry.option === option)) return "That bonus isn't on the keep list anymore.";
    return list.filter((entry) => entry.option !== option);
  }
  if (form.do === "add") {
    const name = typeof form.bonus === "string" ? form.bonus.trim().toLowerCase() : "";
    const choice = choices.find((c) => c.name.toLowerCase() === name);
    if (!choice) return "Pick a bonus from the list the search box shows.";
    const least = wholeNumber(form.least);
    if (least === null || least > MAX_LOOT_KEEP_LEAST) {
      return `Minimum values are whole numbers from 0 to ${MAX_LOOT_KEEP_LEAST.toLocaleString("en-US")}.`;
    }
    const entry = { option: choice.option, least };
    if (list.some((e) => e.option === choice.option)) return list.map((e) => (e.option === choice.option ? entry : e));
    if (list.length >= MAX_LOOT_KEEP) return `The keep list holds at most ${MAX_LOOT_KEEP} bonuses.`;
    return [...list, entry];
  }
  return "That change isn't valid. Reload the page and try again.";
}
