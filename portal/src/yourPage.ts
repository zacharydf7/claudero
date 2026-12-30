import { readFileSync } from "node:fs";
import { hasFeature } from "./garden.ts";
import { jobName } from "./jobs.ts";
import type { Keystone } from "./paragon.ts";
import type { WebRequest } from "./store.ts";

/** A rune. `favor` is the bit of #HallFav that opens it, with the `trial` whose `feat` earns it and the `god` who gives
 * it; the ones without are open to everybody. */
export type PageRune = { name: string; text: string; favor?: number; trial?: string; god?: string; feat?: string };
/**
 * deploy/your_page/build.py writes it to yourPage.json from npc/custom/your_page.txt: the level the page opens at, the
 * most runes it holds, the classes that have one, their keystones, two for each class in class order, and the runes.
 */
export type YourPageData = { level: number; most: number; classes: string[]; keystones: Keystone[]; runes: PageRune[] };

export function loadYourPage(): YourPageData {
  return JSON.parse(readFileSync(new URL("./yourPage.json", import.meta.url), "utf8")) as YourPageData;
}

/** Your Name Here, which gives a character its page (npc/custom/your_page.txt). */
export const YOUR_PAGE_QUEST = 90622;
export const YOUR_PAGE_KINDS: WebRequest["kind"][] = ["PageKey", "PageRune"];

/** Whether the account has a character with a page: bit 512 of #Features, which Your Name Here sets. */
export const yourPageOpen = (numbers: Map<string, number[]>) => hasFeature(numbers, 512);

/** The number of the first of the two keystones made for the class (F_PageFirst), or null when it has none. */
export function firstKeystone(data: YourPageData, classId: number): number | null {
  const at = data.classes.indexOf(jobName(classId));
  return at < 0 ? null : 1 + at * 2;
}

/** Whether the account can write the rune on a page (F_PageRuneOpen). */
export const runeOpen = ({ favor }: PageRune, favors: number) => favor === undefined || (favors >> favor & 1) > 0;

/** What a character's page says: its keystone's number and a bit for each rune. */
export type CharacterPage = { key: number; runes: number };

/** The page once the game has applied and saved the `settling` requests, which are newest first. */
export function pageAfter(page: CharacterPage, settling: WebRequest[]): CharacterPage {
  let { key, runes } = page;
  for (const { kind, arg } of settling.filter((r) => r.state !== "refused").reverse()) {
    const [n, take] = arg.split(",").map(Number);
    if (kind === "PageKey") key = n;
    else runes = take ? runes | 1 << n : runes & ~(1 << n);
  }
  return { key, runes };
}
