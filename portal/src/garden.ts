// The Gathering Garden and Fennel's Almanac (npc/custom/garden.txt, #242), which deploy/garden/build.py exports to
// garden.json.
import { readFileSync } from "node:fs";
import type { WebRequest } from "./store.ts";

export interface GardenPlant {
  id: number;
  name: string;
  /** The trade it belongs to: an index of `trades`, from 1. */
  trade: number;
  /** "Fennel" for a starter, a map's name for a wild plant, or a cross's two parents. */
  from: string | [number, number];
  /** What a harvest can be: item IDs, each with how many a perfect one gives at level 200 before perks. */
  harvest: [number, number][];
  /** The trade it wants beside it, its compost (from 1), and the hours it wants to rest once it's ripe. */
  likes: [number, number, number];
  line: string;
  /** Where a wild plant grows on its map. */
  clue?: string;
  /** What a cross comes from, without naming its parents. */
  hint?: string;
}

/** garden.json. The lists that start at 1 have a null first. */
export interface GardenData {
  trades: string[];
  composts: string[];
  plants: GardenPlant[];
  rules: { grow: number; cross: number; crossFirst: number; crossMore: number; giantFirst: number;
    giantMore: number; giantSure: number; giantTimes: number; sprinklerTiers: number; barrowEvery: number;
    barrowTank: number; barrowPlants: number; base: number; water: number; like: number; plotTiers: number;
    plotZeny: number; plotWest: number; plotLoam: number; loamMore: number; plotDeep: number; deepTimes: number;
    plotX: number[]; plotY: number[]; tierNames: (string | null)[]; tierPerfect: (number | null)[];
    tierMore: (number | null)[]; tierSave: (number | null)[]; compostNeed: (number | null)[]; };
}

/** One of the account's plots (garden_plot). `plant` is 0 for a bare one, and `ripe` a Unix time. */
export interface Plot {
  plot: number;
  plant: number;
  compost: number;
  ripe: number;
  /** The hours it has rested once it's ripe. */
  rest: number;
  water: boolean;
  /** The plants that have stood next to it since it was planted, and 0 for one of the lodgers. */
  beside: number[];
  /** Which of its plant's materials the Wheelbarrow picks there, from 1, or 0 if it doesn't tend it. */
  tended: number;
  lastPlant: number;
  lastCompost: number;
}

/** What the account knows of a plant (garden_plant): a bit for each like it has worked out, in the order of
 * GardenPlant.likes, and for each kind of like, a bit for every try that wasn't it. */
export interface PlantRecord {
  plant: number;
  known: number;
  notBeside: number;
  notCompost: number;
  notRest: number;
  harvests: number;
  perfect: number;
}

/** The biggest giants of a plant (garden_giant), in tenths of a pound: the account's own, or 0, and the server's, with who
 * grew it, or null for a character that's gone. */
export interface GiantRecord {
  plant: number;
  mine: number;
  best: number;
  by: string | null;
}

/** Fennel's Wheelbarrow (npc/custom/garden_barrow.txt): how many plots it can tend, 0 until it's unlocked, the Coal in its
 * tank and the last round the game has worked out, a Unix time. */
export interface Barrow {
  plots: number;
  coal: number;
  round: number;
}

/** The east house (npc/custom/lodgers.txt): whether it's open, and the plots with a lodger beside them, by its name. */
export interface EastHouse {
  open: boolean;
  lodgers: Map<number, string>;
}

/** Everything the account has in the garden. */
export interface GardenRecord {
  plots: Plot[];
  plants: PlantRecord[];
  giants: GiantRecord[];
}

/** The account variables the Almanac reads: whether it's open, the compost in points, the harvests given for the next
 * plot, the misses of each cross, the perfect harvests since the last giant, the Wheelbarrow and Box's plot. */
export const GARDEN_KEYS = ["#Features", "#Compost", "#GardenGiven", "#CrossTries", "#GiantMisses",
  "#BarrowPlots", "#BarrowCoal", "#BarrowRound", "#BoxAt"];
/** The bits of #Features for the garden, which The Under-Gardener sets, for the account's first giant and for the east
 * house, which The Lodgers opens. */
const [GARDEN_FEATURE, GIANT_FEATURE, EAST_FEATURE] = [1, 4, 8];
const hasFeature = (numbers: Map<string, number[]>, bit: number) => ((numbers.get("#Features")?.[0] ?? 0) & bit) > 0;
export const gardenOpen = (numbers: Map<string, number[]>) => hasFeature(numbers, GARDEN_FEATURE);

export function loadGarden(): GardenData {
  return JSON.parse(readFileSync(new URL("./garden.json", import.meta.url), "utf8")) as GardenData;
}

/** The three ways of picking, by the hours a ripe plant rests. */
export const RESTS = [{ hours: 0, label: "at once" }, { hours: 12, label: "after half a day's rest" },
  { hours: 24, label: "after a day's rest" }];

/** A cross's two parents, or null for a plant that isn't one. */
export const parentsOf = (data: GardenData, plant: GardenPlant) =>
  typeof plant.from === "string" ? null : plant.from.map((id) => data.plants[id - 1]) as [GardenPlant, GardenPlant];

/** The hours a plant takes to ripen, before any rest. */
export const growHours = (data: GardenData, plant: GardenPlant) =>
  typeof plant.from === "string" ? data.rules.grow : data.rules.cross;

/** A cross's percent chance at its next try, after `misses` (F_CrossChance). The account's first cross always works. */
export function crossChance(data: GardenData, plants: PlantRecord[], misses: number) {
  const first = !plants.some((record) => parentsOf(data, data.plants[record.plant - 1]));
  return first ? 100 : Math.min(100, data.rules.crossFirst + data.rules.crossMore * misses);
}

/** The percent chance that the account's next perfect harvest from Mastery I on is a giant (F_GiantChance). */
export function giantChance({ rules }: GardenData, numbers: Map<string, number[]>) {
  const misses = numbers.get("#GiantMisses")?.[0] ?? 0;
  if (!hasFeature(numbers, GIANT_FEATURE) || misses >= rules.giantSure - 1) return 100;
  return (rules.giantFirst + rules.giantMore * misses) / 100;
}

/** A plant's tier on the account, from 0, not harvested yet (F_BookTier). */
export function plantTier(data: GardenData, record: PlantRecord | undefined) {
  if (!record?.harvests) return 0;
  if (record.known !== 7) return 1;
  return Math.max(2, data.rules.tierPerfect.findLastIndex((perfect) => perfect !== null && record.perfect >= perfect));
}

/** All the tiers in the account's Almanac. */
export const bookTiers = (data: GardenData, plants: PlantRecord[]) =>
  plants.reduce((sum, record) => sum + plantTier(data, record), 0);

/** The level harvests grow with: the account's highest, and at least 100 (F_GardenLevel). */
export const gardenLevel = (levels: number[]) => Math.max(100, ...levels);

/** How many a perfect harvest gives at `level`, on average, with the plant's `more` percent (F_GardenPick). */
export const perfectHarvest = (amount: number, level: number, more: number) =>
  amount * (level + 10) / 210 * (100 + more) / 100;

/** The bits of a plot's plant's likes that are met as it stands: its neighbor, its compost and its rest. */
export function likesMet(data: GardenData, plot: Plot) {
  const [neighbor, compost, rest] = data.plants[plot.plant - 1].likes;
  return (plot.beside.includes(0) || plot.beside.some((id) => data.plants[id - 1].trade === neighbor) ? 1 : 0)
    | (plot.compost === compost ? 2 : 0) | (plot.rest === rest ? 4 : 0);
}

/** The Wheelbarrow as the account's variables have it. */
export const barrowOf = (numbers: Map<string, number[]>): Barrow => ({ plots: numbers.get("#BarrowPlots")?.[0] ?? 0,
  coal: numbers.get("#BarrowCoal")?.[0] ?? 0, round: numbers.get("#BarrowRound")?.[0] ?? 0 });

/** The east house as the account's variables have it (F_PlotLodger). Box may be under somebody's arm. */
export function eastOf({ rules }: GardenData, numbers: Map<string, number[]>): EastHouse {
  const open = hasFeature(numbers, EAST_FEATURE);
  const box = numbers.get("#BoxAt")?.[0] ?? 0;
  return { open, lodgers: new Map(open ? [[rules.plotDeep, "Cog"], [rules.plotLoam, "Wick"],
    ...(box ? [[box - 1, "Box"] as [number, string]] : [])] : []) };
}

/** Whether two plots are neighbors (F_PlotTouches). */
const touches = ({ rules: { plotX, plotY } }: GardenData, a: number, b: number) =>
  (plotX[a] - plotX[b]) ** 2 + (plotY[a] - plotY[b]) ** 2 === 9;

/**
 * What the garden is like now, after the Wheelbarrow's rounds that the game will only work out the next time the account
 * looks at it (F_BarrowRounds): the plots, the compost in points, the tank, and about how many of each material (by item
 * ID) it has picked by then, at `level`.
 */
export function barrowRounds(data: GardenData, record: GardenRecord, barrow: Barrow, east: EastHouse, points: number[],
  level: number, now: number) {
  const { rules } = data;
  const every = rules.barrowEvery * 3600;
  const plots = record.plots.map((plot) => ({ ...plot, beside: [...plot.beside] })).sort((a, b) => a.plot - b.plot);
  const left = [...points];
  const picked = new Map<number, number>();
  const sprinkler = bookTiers(data, record.plants) >= rules.sprinklerTiers;
  let { coal } = barrow;
  if (!barrow.plots) return { plots, points: left, coal, picked };
  for (let at = (Math.floor(barrow.round / every) + 1) * every; at <= now; at += every) {
    for (const plot of plots) {
      if (!plot.tended || !plot.plant || plot.ripe > at) continue;
      const plant = data.plants[plot.plant - 1];
      const [, compost, rest] = plant.likes;
      const need = rules.compostNeed[compost]!;
      if (!coal || (left[compost] ?? 0) < need) continue;
      coal--;
      left[compost] -= need;
      const [item, amount] = plant.harvest[plot.tended - 1];
      const met = [1, 2, 4].filter((bit) => likesMet(data, plot) & bit).length;
      const percent = (rules.base + (plot.water ? rules.water : 0) + rules.like * met)
        * (plot.plot === rules.plotLoam ? 100 + rules.loamMore : 100) / 100;
      const tier = plantTier(data, record.plants.find((one) => one.plant === plant.id));
      picked.set(item, (picked.get(item) ?? 0) + perfectHarvest(amount, level, rules.tierMore[tier] ?? 0) * percent / 100);
      const near = plots.filter((other) => other.plant && touches(data, other.plot, plot.plot));
      for (const other of near) other.beside = [...new Set([...other.beside, plant.id])];
      const beside = new Set([...(east.lodgers.has(plot.plot) ? [0] : []), ...near.map((other) => other.plant)]);
      Object.assign(plot, { compost, rest, ripe: at + (growHours(data, plant) + rest) * 3600, water: sprinkler,
        beside: [...beside], lastCompost: compost });
    }
  }
  return { plots, points: left, coal, picked };
}

/** The seconds until the Wheelbarrow's next round. */
export const nextRound = ({ rules }: GardenData, now: number) => rules.barrowEvery * 3600 - now % (rules.barrowEvery * 3600);

/** The next plot: the tiers, harvests and zeny it takes, or null when every plot is clear, in the greenhouse alone until
 * the east house is open (F_GardenClear). */
export function nextPlot(data: GardenData, plots: number, given: number, east: EastHouse) {
  const past = plots - 3;
  if (plots >= (east.open ? data.rules.plotX.length : data.rules.plotWest)) return null;
  return { tiers: data.rules.plotTiers * past, harvests: Math.max(0, plots - 1 - given),
    zeny: data.rules.plotZeny * past * past };
}

/** The lots of each compost the account has, from index 1. */
export const compostLots = (data: GardenData, points: number[]) =>
  data.rules.compostNeed.map((need, k) => (need ? Math.floor((points[k] ?? 0) / need) : 0));

/** The materials the plants grow, with their plants, for "I need this". */
export const grownBy = (data: GardenData, item: number) =>
  data.plants.filter((plant) => plant.harvest.some(([id]) => id === item));

/**
 * The web request a form of the garden page asks for, or why the site refuses it: `form.do` "plant" puts `form.plant` in
 * a bare plot with `form.compost` (0 for none), "water" waters every plot, "rest" lets a ripe plant rest `form.hours`,
 * "pick" harvests its `form.which` material, or -1 for the greenhouse, "tend" has the Wheelbarrow pick its material
 * `form.which` (from 1, or 0 to stop), and "coal" fills the Wheelbarrow's tank. The game checks each again.
 */
export function gardenRequest(data: GardenData, record: GardenRecord, lots: number[], form: Record<string, unknown>,
  now: number): { kind: WebRequest["kind"]; arg: string } | string {
  const stale = "That change isn't valid. Reload the page and try again.";
  if (form.do === "water" || form.do === "coal") return { kind: "Garden", arg: `${form.do},0` };
  const plot = record.plots.find((one) => String(one.plot) === form.plot);
  if (!plot) return stale;
  if (form.do === "plant") {
    const plant = record.plants.find((one) => String(one.plant) === form.plant);
    const compost = [0, ...data.composts.map((_, k) => k + 1)].find((k) => String(k) === form.compost);
    if (plot.plant || !plant || compost === undefined) return stale;
    if (compost && !lots[compost]) return `You're out of ${data.composts[compost - 1]} compost.`;
    return { kind: "Garden", arg: `plant,${plot.plot},${plant.plant},${compost}` };
  }
  if (form.do === "tend") {
    const which = plot.plant ? [0, ...data.plants[plot.plant - 1].harvest.map((_, k) => k + 1)]
      .find((k) => String(k) === form.which) : undefined;
    return which === undefined ? stale : { kind: "Garden", arg: `tend,${plot.plot},${which}` };
  }
  if (!plot.plant || plot.ripe > now) return "That isn't ripe yet.";
  if (form.do === "rest") {
    if (plot.rest || !RESTS.slice(1).some(({ hours }) => String(hours) === form.hours)) return stale;
    return { kind: "Garden", arg: `rest,${plot.plot},${form.hours}` };
  }
  const which = [-1, ...data.plants[plot.plant - 1].harvest.keys()].find((k) => String(k) === form.which);
  return form.do === "pick" && which !== undefined ? { kind: "Garden", arg: `pick,${plot.plot},${which}` } : stale;
}
