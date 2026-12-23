import { readFileSync } from "node:fs";
import { bitCount, type JournalRecord, type Stars } from "./journal.ts";
import type { WebRequest } from "./store.ts";

/**
 * deploy/atlas/build.py writes it to atlas.json from npc/custom/atlas.txt: the Map Stars and the Waystone tiers a point
 * takes, the most points an account can have, the Marks a node costs to give back, how many tiers below the account's
 * best clear the tree still counts, the variable that says each band guardian was beaten, and the branches with their
 * nodes, five to a branch in the order they're taken.
 */
export type AtlasData = { stars: number; tiers: number; most: number; drop: number; reach: number; guardians: string[];
  branches: string[]; nodes: { name: string; text: string }[] };

export const ATLAS_KINDS: WebRequest["kind"][] = ["AtlasTake", "AtlasDrop"];

/** The account's side of the tree: the nodes taken, a bit each, and what its points come from. */
export type AtlasProgress = { open: boolean; tree: number; stars: number; tier: number; guardians: number };

export function loadAtlas(): AtlasData {
  return JSON.parse(readFileSync(new URL("./atlas.json", import.meta.url), "utf8")) as AtlasData;
}

/** The account variables atlasProgress reads. */
export const atlasKeys = (data: AtlasData) => ["#WayOpen", "#AtlasTree", "#WayBest", ...data.guardians];

/** The account's progress on the tree, from its variables (atlasKeys) and its Map Stars. */
export function atlasProgress(data: AtlasData, stars: Stars, numbers: Map<string, number[]>, journal: JournalRecord):
  AtlasProgress {
  const value = (key: string) => numbers.get(key)?.[0] ?? 0;
  // A map's sixth bit is its mastery's payout, not a star.
  const earned = stars.maps.reduce((sum, { map }) => sum + bitCount((journal.stars.get(map)?.got ?? 0) & 31), 0);
  return { open: value("#WayOpen") > 0, tree: value("#AtlasTree"), stars: earned, tier: value("#WayBest"),
    guardians: data.guardians.filter((key) => value(key) > 0).length };
}

/** The points the account has earned, as F_AtlasPoints in atlas.txt works them out. */
export function atlasPoints(data: AtlasData, progress: AtlasProgress): number {
  return Math.min(data.most,
    Math.floor(progress.stars / data.stars) + Math.floor(progress.tier / data.tiers) + progress.guardians);
}

/** The nodes of `branch` the tree holds. They're taken in order, so they're the branch's first ones. */
export const branchTaken = (tree: number, branch: number) => bitCount((tree >> branch * 5) & 31);

/**
 * The tree once the game has applied and saved the `settling` requests, which are newest first. The page counts from
 * it, so several nodes can be taken before the game applies the first.
 */
export function treeAfter(tree: number, settling: WebRequest[]): number {
  return settling.filter((r) => r.state !== "refused").reduceRight((after, { kind, arg }) =>
    kind === "AtlasTake" ? after | 1 << Number(arg) : after & ~(1 << Number(arg)), tree);
}

/** Whether the account can take the node next, or give it back, in the `tree` it has and with its points and Marks. */
export function atlasOffer(data: AtlasData, progress: AtlasProgress, tree: number, marks: number, node: number):
  WebRequest["kind"] | null {
  const taken = branchTaken(tree, Math.floor(node / 5));
  if (!progress.open) return null;
  if (node % 5 === taken) return bitCount(tree) < atlasPoints(data, progress) ? "AtlasTake" : null;
  return node % 5 === taken - 1 && marks >= data.drop ? "AtlasDrop" : null;
}
