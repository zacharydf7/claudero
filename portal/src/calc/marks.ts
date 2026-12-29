// The Marks economy (PROGRESSION.md, phase 3): what an hour of hunting in each band pays, and how that compares with
// what a player there wants to buy. Payouts and prices come from game.json; MARKS lists the assumptions,
// with one more: every shard and all the dust from salvage is sold, so it's the most that source pays. Left out: shards
// from instance and Venture chests, since a run takes the place of hunting and pays about the same materials, and the
// bestiary's area rewards, which need 10 kills of each of an area's rares and bosses.

import { loadCrafting } from "../crafting.ts";
import { bestiaryTier, loadJournal } from "../journal.ts";
import { LOCKER_MARKS } from "../lockers.ts";
import { BANDS, type Band, type Benchmark, RARE_DELAY_MS, readJson } from "./benchmark.ts";
import type { Game } from "./game.ts";
import { killsPerHour, materialRows, setting, tierRoll } from "./pace.ts";

export const MARKS = {
  /** The hours in a band the one-time rewards are spread over, split evenly between its maps. */
  hours: 40,
  /** Hours of play a week, in which all four weekly card bounties are finished. */
  weekHours: 15,
  /** A small purchase, such as a Battle Manual, and how often the median player makes one: every other session. */
  small: { marks: 20, everyHours: 4 },
  /** What else a player wants in those hours, each at the band's highest price: two uniques, a set of three pieces and a
   * storage locker. */
  wants: { uniques: 2, setPieces: 3, lockers: 1 },
};

/** What pays Marks, as the portal names it. */
export const MARKS_SOURCES = {
  shards: "Selling spare shards, and shards bought with Shard Dust from salvage",
  bestiary: "Bestiary: monsters discovered and mastered",
  album: "Card album: cards bound and sets filled",
  collection: "Collector: new uniques, set items and cards",
  bounties: "Weekly card bounties",
} as const;
export type MarksSource = keyof typeof MARKS_SOURCES;

export type MarksRow = {
  band: string;
  /** Marks an hour by source, averaged over the first MARKS.hours in the band. */
  sources: Record<MarksSource, number>;
  perHour: number;
  /** The band's dearest unique, and the hours until the median player affords it after the small purchases. */
  chase: { price: number; hours: number };
  /** The price of everything in MARKS.wants and the small purchases, over what those hours pay. */
  wantsOverIncome: number;
};

/** pace.json's Marks, which paceReport.ts writes. */
let saved: Omit<MarksRow, "wantsOverIncome">[] | undefined;

/** Each band's Marks an hour and the hours its dearest unique takes, as paceReport.ts last wrote them. */
export const savedMarks = () => saved ??= readJson("./pace.json").marks as NonNullable<typeof saved>;

/**
 * The band's hunting maps: the custom field and dungeon maps most of whose monsters are of its levels. Memory Rifts and
 * event maps aren't on the way through a band.
 */
function huntingMaps(game: Game, band: Band): Map<string, { mob: number; count: number }[]> {
  const maps = Map.groupBy(game.data.spawns.filter((spawn) => /^a\d_(?!rift)/.test(spawn.map)
    && spawn.delay < RARE_DELAY_MS), (spawn) => spawn.map);
  const fits = (mob: number) => {
    const level = game.monster(mob).level ?? 1;
    return level >= band.minLevel && level <= band.maxLevel;
  };
  const total = (spawns: { count: number }[]) => spawns.reduce((sum, spawn) => sum + spawn.count, 0);
  return new Map([...maps].filter(([, spawns]) => total(spawns.filter((s) => fits(s.mob))) > total(spawns) / 2));
}

/** The kills of each monster after MARKS.hours in the band. Rares and bosses are too few there to pay anything. */
function bandKills(game: Game, band: Band, perHour: number): Map<number, number> {
  const maps = huntingMaps(game, band);
  const kills = new Map<number, number>();
  for (const spawns of maps.values()) {
    const total = spawns.reduce((sum, spawn) => sum + spawn.count, 0);
    for (const { mob, count } of spawns) {
      kills.set(mob, (kills.get(mob) ?? 0) + perHour * MARKS.hours / maps.size * count / total);
    }
  }
  return kills;
}

/** The Marks of an average weekly bounty over `cards`, an unregistered card's three times as likely: the band's own. */
function bountyMarks(game: Game, band: Band, cards: [number, number][]): number {
  const { levels, marks } = game.data.loot.marks.bounties;
  let [sum, weights] = [0, 0];
  for (const [, mob] of cards) {
    const level = game.monster(mob).level ?? 1;
    const weight = level >= band.minLevel && level <= band.maxLevel ? 3 : 1;
    sum += weight * marks[levels.filter((top) => level > top).length];
    weights += weight;
  }
  return sum / weights;
}

/** The price of the dearest of the items the Cash Shop sells that a band's monsters drop. */
const dearest = (game: Game, band: Band, items: string, levels: string) => Math.max(...setting(game, items)
  .filter((_, i) => setting(game, levels)[i] <= band.maxLevel).map((id) => game.data.loot.cash[id] ?? 0));

/** Every band's Marks income and what it buys. */
export function marksIncome(game: Game, benchmarks: Benchmark[]): MarksRow[] {
  const { broker, marks: { bestiary, album, collection, bounties, sets } } = game.data.loot;
  const pays = new Map((broker.Shards as number[]).map((shard, i) =>
    [shard, (broker.Marks as number[])[i] / (broker.Count as number[])[i]]));
  const crafting = loadCrafting();
  const journal = loadJournal().bestiary;
  const listed = new Map(journal.monsters.map((monster) => [monster.id, monster]));
  const dustPays = Math.max(...crafting.dustPrices.map(([shard, dust]) => (pays.get(shard) ?? 0) / dust));
  const materials = materialRows(game, benchmarks);
  return BANDS.map((band) => {
    const level = game.monster(band.reference).level ?? 1;
    const perHour = killsPerHour(benchmarks, band);
    const kills = bandKills(game, band, perHour);
    const each = (pays: (count: number, mob: number) => number) =>
      [...kills].reduce((sum, [mob, count]) => sum + pays(count, mob), 0);

    const supplies = setting(game, "Supplies");
    const dust = materials.find((row) => row.band === band.key && row.item === crafting.materials.dust)!;
    const shards = dust.incomePerHour * dustPays + [...pays].reduce((sum, [shard, marks]) => {
      const at = supplies.indexOf(shard);
      const drops = at >= 0 && level >= setting(game, "SupplyMinLevel")[at] && level <= setting(game, "SupplyMaxLevel")[at];
      return drops ? sum + setting(game, "SupplyChance")[at] / 10000 * perHour * marks : sum;
    }, 0);

    const found = bestiary.foundMarks.reduce((sum, marks) => sum + marks, 0) / bestiary.foundAt.at(-1)!;
    const mastery = each((count, mob) => found + bestiary.marks
      .slice(1, bestiaryTier(journal, listed.get(mob) ?? { kind: "normal" }, count).tier + 1)
      .reduce((sum, marks) => sum + marks, 0));

    // Each card's expected copies, and the chance of having at least one.
    const copies = new Map<number, number>();
    for (const [mob, count] of kills) {
      for (const { item, rate } of game.monster(mob).cards ?? []) {
        copies.set(item, (copies.get(item) ?? 0) + count * rate / 10000 * game.data.battle.item_rate_card / 100);
      }
    }
    const have = (card: number) => 1 - Math.exp(-(copies.get(card) ?? 0));
    // The first copy and the spares up to rank 3 pay; ranks 4 and 5 take a foil and an elite copy.
    const bound = [...copies.values()].reduce((sum, n) => sum + Math.min(n, 1 + album.spares[2]), 0);
    const [half, full] = album.tiers;
    const stages = sets.reduce((sum, cards) => {
      const filled = cards.reduce((n, [card]) => n + have(card), 0) / cards.length;
      return sum + [album.stage[0], half, album.stage[0], full].reduce((pays, marks, i) =>
        pays + (filled >= (i + 1) / 4 ? marks : 0), 0);
    }, 0);

    const tiers = setting(game, "ChaseTierLevel");
    const uniques = setting(game, "ChaseMax").reduce((sum, highest, tier) =>
      tier && level >= tiers[tier] && level <= highest ? sum + tierRoll(game, tier, level) : sum, 0) * perHour;
    const [uniqueMarks, setMarks, cardMarks] = collection.each;
    const newCards = [...copies.keys()].reduce((sum, card) => sum + have(card), 0);

    const levelOf = ([, mob]: [number, number]) => game.monster(mob).level ?? 1;
    const started = sets.filter((cards) => Math.min(...cards.map(levelOf)) <= band.maxLevel).flat();
    const near = started.filter((card) => Math.abs(levelOf(card) - level) <= bounties.near[0]);
    const weekly = bounties.killBounties[0] * bountyMarks(game, band, near) + bountyMarks(game, band, started); // the elite
    const sources: Record<MarksSource, number> = {
      shards,
      bestiary: mastery / MARKS.hours,
      album: (bound * album.card[0] + stages) / MARKS.hours,
      collection: uniques * (uniqueMarks + setMarks * setting(game, "SetRate")[0] / 100) + newCards * cardMarks / MARKS.hours,
      bounties: weekly / MARKS.weekHours,
    };
    const total = Object.values(sources).reduce((sum, marks) => sum + marks, 0);
    const price = dearest(game, band, "Uniques", "UniqueMinLevel");
    const small = MARKS.small.marks / MARKS.small.everyHours;
    const wants = MARKS.wants.uniques * price + MARKS.wants.lockers * LOCKER_MARKS + small * MARKS.hours
      + MARKS.wants.setPieces * dearest(game, band, "SetItems", "SetItemMinLevel");
    return { band: band.key, sources, perHour: total, chase: { price, hours: price / (total - small) },
      wantsOverIncome: wants / (total * MARKS.hours) };
  });
}
