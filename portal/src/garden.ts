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
  /** A wild plant's map and where it is there, for the wiki. */
  spot?: [string, number, number];
  /** What a cross comes from, without naming its parents. */
  hint?: string;
}

/** A trophy for the show bench (npc/custom/showpieces.txt), from deploy/garden/showpieces.yml. */
export interface Showpiece {
  id: number;
  name: string;
  /** Its parents' trades, by number. */
  trades: [number, number];
  /** What it does for the garden. */
  aura: string;
  line: string;
}

/** A trade's gathering hat (npc/custom/gathering.txt). */
export interface GatheringHat {
  trade: number;
  /** The hat's item ID. */
  hat: number;
  /** What its deposits are called, the maps they grow on, and the kills one takes at most. */
  deposit: string;
  spots: string[];
  sure: number;
  /** The card its motherlodes hold, and how many of them it takes at most. */
  card: number;
  cardSure: number;
  /** What it can look for: the item's ID, how many it finds at a time and what a quarter of them become at +7, or 0. The
   * first is what it looks for until the account chooses. */
  finds: [number, number, number][];
}

/** garden.json. The lists that start at 1 have a null first. */
export interface GardenData {
  trades: string[];
  composts: string[];
  plants: GardenPlant[];
  shows: Showpiece[];
  /** Every drop that makes compost: its item ID, its kind and how many points it's worth. */
  feeds: [number, number, number][];
  gathering: GatheringHat[];
  rules: { grow: number; cross: number; crossFirst: number; crossMore: number; giantFirst: number;
    giantMore: number; giantSure: number; giantTimes: number; sprinklerTiers: number; barrowEvery: number;
    barrowTank: number; barrowPlants: number; base: number; water: number; like: number; plotTiers: number;
    plotZeny: number; plotWest: number; plotLoam: number; loamMore: number; plotDeep: number; deepTimes: number;
    showPlot: number; showHours: number; hearthMore: number; rindTimes: number; potDays: number;
    slateMost: number; plotX: number[]; plotY: number[]; doors: string[]; remarks: string[];
    tierNames: (string | null)[]; tierPerfect: (number | null)[];
    tierMore: (number | null)[]; tierSave: (number | null)[]; compostNeed: (number | null)[]; };
}

/** One of the account's plots (garden_plot). `plant` is 0 for a bare one and more than rules.showPlot for a showpiece
 * (showOn), and `ripe` a Unix time. */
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

/** The show bench (npc/custom/showpieces.txt): a bit for each showpiece on it, whether the Widow's Lantern's last planting
 * was free, and the day the Bell Tulip was rung, in days since 1970. */
export interface ShowBench {
  shows: number;
  lanternTurn: boolean;
  bellDay: number;
}

/** A garden's door and guest pot (garden_gate, npc/custom/visiting.txt). */
export interface GardenGate {
  account: number;
  /** Its owner's highest-level character, whose ID stands for the garden on the site. */
  owner: { id: number; name: string };
  /** Who may come in: an index of rules.doors. */
  door: number;
  /** What was last planted in the pot, which is empty from `ripe` on, a Unix time. */
  plant: number;
  ripe: number;
  /** The character that planted it and its account, "" and 0 for Bryony. */
  guest: string;
  guestId: number;
}

/** A visitor's remark in a garden (garden_slate): an index of rules.remarks. */
export interface SlateLine {
  guest: string;
  remark: number;
}

/** What the account's variables say of the garden. */
export interface GardenState {
  barrow: Barrow;
  east: EastHouse;
  bench: ShowBench;
  /** The compost in points, from index 1. */
  points: number[];
  /** The plants the account has seen in a friend's garden, which it may not have found yet. */
  seen: Set<number>;
}

/** Everything the account has in the garden. */
export interface GardenRecord {
  /** The Coal in the Garden Chest, which the Wheelbarrow burns at its last size. */
  chestCoal: number;
  plots: Plot[];
  plants: PlantRecord[];
  giants: GiantRecord[];
}

/** The account variables the Almanac reads: whether it's open, the compost in points, the harvests given for the next
 * plot, the misses of each cross, the perfect harvests since the last giant, the Wheelbarrow, Box's plot, the show bench,
 * the last visit Fennel has told it about, the plants seen while visiting, and the gathering hats: which ones it has had,
 * and by trade, what each looks for, the kills since its last deposit and the motherlodes since its last card. */
export const GARDEN_KEYS = ["#Features", "#Compost", "#GardenGiven", "#CrossTries", "#GiantMisses",
  "#BarrowPlots", "#BarrowCoal", "#BarrowRound", "#BoxAt",
  "#Showpieces", "#LanternTurn", "#BellDay", "#CompanyAt", "#PlantsSeen",
  "#GatherHats", "#GatherTrack", "#GatherKills", "#GatherLodes"];
/** The bits of #Features for the garden, which The Under-Gardener sets, for the account's first giant, for the east house,
 * which The Lodgers opens, and for the account's first plant in a friend's guest pot. */
const [GARDEN_FEATURE, GIANT_FEATURE, EAST_FEATURE, VISIT_FEATURE] = [1, 4, 8, 32];
/** Whether the account has met a feature: `bit` of #Features (F_FeatureQuests in npc/custom/under_gardener.txt). */
export const hasFeature = (numbers: Map<string, number[]>, bit: number) => ((numbers.get("#Features")?.[0] ?? 0) & bit) > 0;
export const gardenOpen = (numbers: Map<string, number[]>) => hasFeature(numbers, GARDEN_FEATURE);
/** Whether the account has planted in somebody's guest pot or heard about a visitor of its own, so that nobody who plays
 * alone sees the visiting page. */
export const visitsKnown = (numbers: Map<string, number[]>) =>
  hasFeature(numbers, VISIT_FEATURE) || (numbers.get("#CompanyAt")?.[0] ?? 0) > 0;

/** The gathering hats the account has had, each with what it looks for, the kills since its last deposit and the
 * motherlodes since its last card. */
export const gatheringHats = (data: GardenData, numbers: Map<string, number[]>) => data.gathering
  .filter(({ trade }) => (numbers.get("#GatherHats")?.[0] ?? 0) >> trade - 1 & 1)
  .map((hat) => ({ ...hat, kills: numbers.get("#GatherKills")?.[hat.trade] ?? 0,
    lodes: numbers.get("#GatherLodes")?.[hat.trade] ?? 0,
    tracked: hat.finds.find(([item]) => item === numbers.get("#GatherTrack")?.[hat.trade])?.[0] ?? hat.finds[0][0] }));
export type OwnHat = ReturnType<typeof gatheringHats>[number];

/** The web request a form of the gathering page asks for, or why the site refuses it: the hat of `form.trade` looks for
 * `form.item`. The game checks it again. */
export function trackRequest(hats: OwnHat[], form: Record<string, unknown>):
  { kind: WebRequest["kind"]; arg: string } | string {
  const hat = hats.find(({ trade }) => String(trade) === form.trade);
  const find = hat?.finds.find(([item]) => String(item) === form.item);
  return hat && find ? { kind: "Garden", arg: `track,${hat.trade},${find[0]}` }
    : "That change isn't valid. Reload the page and try again.";
}

/** Coal's item ID, which the Wheelbarrow burns. */
const COAL = 1003;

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

/** How many times a harvest a giant gives (F_GiantTimes). */
export const giantTimes = ({ rules }: GardenData, bench: ShowBench) => (hasShow(bench, 5) ? rules.rindTimes : rules.giantTimes);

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

/** How many a perfect harvest gives at `level`, on average, with the plant's `more` percent and the Hearthflower's
 * (F_GardenMany). */
export const perfectHarvest = ({ rules }: GardenData, bench: ShowBench, amount: number, level: number, more: number) =>
  amount * (level + 10) / 210 * (100 + more) / 100 * (hasShow(bench, 4) ? 100 + rules.hearthMore : 100) / 100;

/** The bits of a plot's plant's likes that are met as it stands: its neighbor, its compost and its rest. */
export function likesMet(data: GardenData, plot: Plot) {
  const [neighbor, compost, rest] = data.plants[plot.plant - 1].likes;
  return (plot.beside.includes(0) || plot.beside.some((id) => data.plants[id - 1].trade === neighbor) ? 1 : 0)
    | (plot.compost === compost ? 2 : 0) | (plot.rest === rest ? 4 : 0);
}

/** The garden as the account's variables have it. Box may be under somebody's arm (F_PlotLodger). */
export function gardenState({ rules, plants }: GardenData, numbers: Map<string, number[]>): GardenState {
  const one = (key: string) => numbers.get(key)?.[0] ?? 0;
  const open = hasFeature(numbers, EAST_FEATURE);
  const box = one("#BoxAt");
  const seen = BigInt(one("#PlantsSeen"));
  return { barrow: { plots: one("#BarrowPlots"), coal: one("#BarrowCoal"), round: one("#BarrowRound") },
    east: { open, lodgers: new Map(open ? [[rules.plotDeep, "Cog"], [rules.plotLoam, "Wick"],
      ...(box ? [[box - 1, "Box"] as [number, string]] : [])] : []) },
    bench: { shows: one("#Showpieces"), lanternTurn: one("#LanternTurn") > 0, bellDay: one("#BellDay") },
    points: numbers.get("#Compost") ?? [],
    seen: new Set(plants.map(({ id }) => id).filter((id) => seen >> BigInt(id) & 1n)) };
}

/** Whether a showpiece stands on the show bench (F_Show). */
export const hasShow = (bench: ShowBench, show: number) => (bench.shows >> show - 1 & 1) > 0;

/** The showpiece growing in a plot, or undefined. */
export const showOn = (data: GardenData, plot: Plot) => data.shows[plot.plant - data.rules.showPlot - 1];

/** The hours a rest of 12 or 24 takes: half with the Lullaby Lily (F_GardenRestTime). */
export const restHours = (bench: ShowBench, hours: number) => hours / (hasShow(bench, 1) ? 2 : 1);

/** Whether the Bell Tulip can be rung today (F_BellReady). The day starts at midnight UTC. */
export const bellReady = (bench: ShowBench, now: number) => hasShow(bench, 6) && bench.bellDay !== Math.floor(now / 86400);

/** Whether the Wheelbarrow has its last size, which comes with a full Almanac (F_BarrowFull). */
export const barrowFull = ({ rules }: GardenData, barrow: Barrow) => barrow.plots === rules.plotX.length;

/** Whether two plots are neighbors (F_PlotTouches). Corners count with the Prism Rose. */
function touches({ rules: { plotX, plotY } }: GardenData, bench: ShowBench, a: number, b: number) {
  const far = (plotX[a] - plotX[b]) ** 2 + (plotY[a] - plotY[b]) ** 2;
  return far === 9 || far === 18 && hasShow(bench, 3);
}

/**
 * What the garden is like now, after the Wheelbarrow's rounds that the game will only work out the next time the account
 * looks at it (F_BarrowRounds): the plots, the compost in points, the tank, and about how many of each material (by item
 * ID) it has picked by then, at `level`, without what it burned of that. The giants it can grow at its last size come on
 * top.
 */
export function barrowRounds(data: GardenData, record: GardenRecord, { barrow, east, bench, points }: GardenState,
  level: number, now: number) {
  const { rules } = data;
  const every = rules.barrowEvery * 3600;
  const plots = record.plots.map((plot) => ({ ...plot, beside: [...plot.beside] })).sort((a, b) => a.plot - b.plot);
  const left = [...points];
  const picked = new Map<number, number>();
  const sprinkler = bookTiers(data, record.plants) >= rules.sprinklerTiers;
  let { lanternTurn } = bench;
  // Once the tank is empty, the last size burns the chest's Coal, and what it picks itself.
  const full = barrowFull(data, barrow);
  let coal = barrow.coal + (full ? record.chestCoal : 0);
  let burned = 0;
  if (!barrow.plots) return { plots, points: left, coal: barrow.coal, picked };
  for (let at = (Math.floor(barrow.round / every) + 1) * every; at <= now; at += every) {
    for (const plot of plots) {
      if (!plot.tended || !plot.plant || plot.ripe > at) continue;
      const plant = data.plants[plot.plant - 1];
      const [, compost, rest] = plant.likes;
      const need = rules.compostNeed[compost]!;
      if (coal < 1 || (left[compost] ?? 0) < need) continue;
      coal--;
      burned++;
      lanternTurn = hasShow(bench, 2) ? !lanternTurn : false;
      if (!lanternTurn) left[compost] -= need;
      const [item, amount] = plant.harvest[plot.tended - 1];
      const met = [1, 2, 4].filter((bit) => likesMet(data, plot) & bit).length;
      const percent = (rules.base + (plot.water ? rules.water : 0) + rules.like * met)
        * (plot.plot === rules.plotLoam ? 100 + rules.loamMore : 100) / 100;
      const tier = plantTier(data, record.plants.find((one) => one.plant === plant.id));
      const many = perfectHarvest(data, bench, amount, level, rules.tierMore[tier] ?? 0) * percent / 100;
      picked.set(item, (picked.get(item) ?? 0) + many);
      if (full && item === COAL) coal += many;
      const near = plots.filter((other) => other.plant && !showOn(data, other) && touches(data, bench, other.plot, plot.plot));
      for (const other of near) other.beside = [...new Set([...other.beside, plant.id])];
      const beside = new Set([...(east.lodgers.has(plot.plot) ? [0] : []), ...near.map((other) => other.plant)]);
      Object.assign(plot, { compost, rest, ripe: at + (growHours(data, plant) + restHours(bench, rest)) * 3600, water: sprinkler,
        beside: [...beside], lastCompost: compost });
    }
  }
  const spare = (picked.get(COAL) ?? 0) - Math.max(0, burned - barrow.coal);
  if (spare > 0) picked.set(COAL, spare);
  else picked.delete(COAL);
  return { plots, points: left, coal: Math.max(0, barrow.coal - burned), picked };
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
 * `form.which` (from 1, or 0 to stop), "ring" rings the Bell Tulip for a plant, and "coal" fills the Wheelbarrow's tank.
 * The game checks each again.
 */
export function gardenRequest(data: GardenData, record: GardenRecord, bench: ShowBench, lots: number[],
  form: Record<string, unknown>, now: number): { kind: WebRequest["kind"]; arg: string } | string {
  const stale = "That change isn't valid. Reload the page and try again.";
  if (form.do === "water" || form.do === "coal") return { kind: "Garden", arg: `${form.do},0` };
  const plot = record.plots.find((one) => String(one.plot) === form.plot);
  if (!plot || showOn(data, plot)) return stale;
  if (form.do === "ring") {
    return plot.plant && plot.ripe > now && bellReady(bench, now) ? { kind: "Garden", arg: `ring,${plot.plot}` } : stale;
  }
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

/** Whether a visitor's plant grows in the garden's guest pot. Bryony's doesn't keep it from anybody. */
export const potTaken = (gate: GardenGate, now: number) => gate.guestId > 0 && gate.ripe > now;

/**
 * The web request a form of the visiting page asks for, or why the site refuses it: `form.do` "pot" puts `form.pick`, a
 * plant and which of its materials ("12-0"), in the guest pot of `form.garden`, its owner's ID, "empty" takes a visitor's
 * plant out of the account's own, and "door" changes who may visit to `form.door`. The game checks each again.
 */
export function visitRequest(data: GardenData, record: GardenRecord, gates: GardenGate[], lots: number[],
  form: Record<string, unknown>, now: number): { kind: WebRequest["kind"]; arg: string } | string {
  const stale = "That change isn't valid. Reload the page and try again.";
  if (form.do === "empty") return { kind: "Garden", arg: "empty,0" };
  if (form.do === "door") {
    const door = data.rules.doors.findIndex((_, n) => String(n) === form.door);
    return door < 0 ? stale : { kind: "Garden", arg: `door,${door}` };
  }
  const gate = gates.find(({ owner }) => String(owner.id) === form.garden);
  const [id, which] = String(form.pick).split("-").map(Number);
  const plant = record.plants.find((one) => one.plant === id && plantTier(data, one) >= 2);
  if (!gate || !plant || !data.plants[id - 1].harvest[which]) return stale;
  if (potTaken(gate, now)) return "That pot is taken.";
  const compost = data.plants[id - 1].likes[1];
  if (!lots[compost]) return `You're out of ${data.composts[compost - 1]} compost, which it likes.`;
  return { kind: "Garden", arg: `pot,${gate.account},${id},${which}` };
}
