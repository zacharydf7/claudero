import { readFileSync } from "node:fs";
import type { AlbumData } from "./album.ts";
import { bonusesAt, type HallData } from "./hall.ts";
import { MASTERED_STEP } from "./journal.ts";
import { nodeText, type ParagonData } from "./paragon.ts";

/** deploy/bonuses/build.py writes it to bonuses.json from the scripts that grant the account's lasting bonuses. */
export interface BonusData {
  /** Legacy (legacy.txt): the cycle's bonus at each level's last digit from 1 ("%s" is the stat levels 2 and 8
   * raise, in `stats`' order), the milestone at every tenth level up to 100, the second cycle's bonus at each last
   * digit from 0 for levels 101 to 300 ("%s" for levels 2 and 6), and its milestones at 150, 200, 250 and 300. */
  legacy: { slots: string[]; stats: string[]; milestones: string[]; high: string[]; highMilestones: string[] };
  /** Class Mastery (mastery.txt), by #Mastery index: each line's name, what each of its first three ranks gives (%d
   * is the amount, `per` a rank) and its fourth rank's perk; `order` is the Keeper's order of the indexes. */
  mastery: { names: string[]; order: number[]; bonuses: string[]; per: number[]; perks: string[] };
  /** Each Honor (honors_data.txt), which works only on a character at Paragon. */
  honors: { id: number; name: string; bonus: string; how: string }[];
  /** How many uniques and set items the Collector logs (collections.txt), and the sets the set items make up. */
  collections: { uniques: number; setItems: number; sets: number };
  /** Each quest whose reward lasts (boons.txt), a bonus or stat points, for the character that finished it. */
  boons: { quest: number; title: string; reward: string }[];
  /** Full training (training.txt): each first class from Swordman (EAJ_SWORDMAN, 1), with its job bonus stats from
   * STR to LUK and its flavor bonus. */
  training: { name: string; stats: number[]; bonus: string }[];
  /** Marksman ranks from 1 (armory.txt): the Marksman XP each needs and its title. */
  marksman: { need: number[]; titles: string[] };
  album: AlbumData;
}

export function loadBonuses(): BonusData {
  return JSON.parse(readFileSync(new URL("./bonuses.json", import.meta.url), "utf8")) as BonusData;
}

/** A bonus as the totals add it up: what it raises, whether in percent, and by how much (negative for a cut). */
export interface Bonus {
  label: string;
  percent: boolean;
  amount: number;
}

// Most systems word a bonus "STR +3" or "Cast time -3%"; the Guild Hall and the album's sets word it "+3 STR" or
// "-3% cast time". The album's card bonuses can be in tenths or hundredths.
const TRAILING = /^(.+?) ([+-])(\d+(?:\.\d+)?)(%?)$/;
const LEADING = /^([+-])(\d+(?:\.\d+)?)(%?) (.+)$/;
// A status resistance, as the album's sets word it ("resistance to Poison"), under the card bonuses' name.
const RESISTANCE = /^resistance to (\w+)$/i;
// The same bonus, worded differently by different systems, under the name the totals give it.
const SAME_AS: Record<string, string> = {
  "damage and magic damage against boss monsters": "Damage against bosses",
  "sp cost of skills": "SP cost",
  "ranged physical damage": "Ranged damage",
  "damage taken": "Damage taken from monsters",
  "experience from monsters": "EXP",
  "hp recovery": "HP regen",
  "sp recovery": "SP regen",
  "healing skills": "Healing done",
  "cast delay": "After-cast delay",
  "damage against the undead": "Damage against Undead",
  "damage from the undead": "Damage from Undead",
};
const STATS = ["STR", "AGI", "VIT", "INT", "DEX", "LUK"];
// Bonuses that raise several others, by the name the totals give them: "All stats +n" (bAllStats) each stat, the
// Guild Hall's potion healing both HP and SP from healing items (hall.txt), and HP and SP regen each regen.
const SPREAD: Record<string, string[]> = {
  "All stats": STATS,
  "Potion healing": ["HP from healing items", "SP from healing items"],
  "HP and SP regen": ["HP regen", "SP regen"],
};

/** The bonus a text such as "STR +3" or "+3% ATK" gives, or null for one with no amount, such as a skill. */
export function parseBonus(text: string): Bonus | null {
  const trailing = TRAILING.exec(text);
  const leading = trailing ? null : LEADING.exec(text);
  if (!trailing && !leading) return null;
  const [name, sign, amount, percent] = trailing ? trailing.slice(1) : [leading![4], ...leading!.slice(1, 4)];
  const resistance = RESISTANCE.exec(name);
  const label = SAME_AS[name.toLowerCase()] ?? (resistance ? `${resistance[1]} resistance`
    : name[0].toUpperCase() + name.slice(1));
  return { label, percent: percent === "%", amount: (sign === "-" ? -1 : 1) * Number(amount) };
}

/** An amount with its sign, such as "+3" or "-3%". */
export const signed = (amount: number, percent: boolean) => `${amount < 0 ? "-" : "+"}${Math.abs(amount)}${percent
  ? "%" : ""}`;

/** A bonus as text, such as "STR +3" or "Cast time -3%". */
export const bonusText = ({ label, percent, amount }: Bonus) => `${label} ${signed(amount, percent)}`;

/** A system's bonuses, as texts, under the name the totals credit them to. */
export interface BonusSource {
  name: string;
  texts: string[];
}

/** One bonus summed over every source, with each source's share, in the order the sources first give them. */
export interface BonusTotal extends Bonus {
  parts: { name: string; amount: number }[];
}

// Sums to the hundredth, the finest step a card bonus has, so that 0.1 + 0.2 shows as 0.3.
const add = (a: number, b: number) => Math.round((a + b) * 100) / 100;

/** Every source's bonuses that have an amount, summed by what they raise, with SPREAD's in each they raise. */
export function bonusTotals(sources: BonusSource[]): BonusTotal[] {
  const totals = new Map<string, BonusTotal>();
  for (const { name, texts } of sources) {
    const bonuses = texts.flatMap((text) => parseBonus(text) ?? []).filter((bonus) => bonus.amount !== 0)
      .flatMap((bonus) => (SPREAD[bonus.label] ?? [bonus.label]).map((label) => ({ ...bonus, label })));
    for (const bonus of bonuses) {
      const key = `${bonus.label.toLowerCase()}${bonus.percent ? "%" : ""}`;
      const total = totals.get(key) ?? { ...bonus, amount: 0, parts: [] };
      total.amount = add(total.amount, bonus.amount);
      const part = total.parts.find((p) => p.name === name);
      if (part) part.amount = add(part.amount, bonus.amount);
      else total.parts.push({ name, amount: bonus.amount });
      totals.set(key, total);
    }
  }
  return [...totals.values()].filter((total) => total.amount !== 0);
}

/** The Legacy level past which no level gives a bonus (F_LegacyReward). */
export const LEGACY_LAST = 300;

/** The Legacy XP from the level before to `level`: 500 * level^1.5 up to 100, and 500,000 after (F_LegacyNeed). */
export function legacyNeed(level: number) {
  const lv = Math.min(level, 100);
  return 5 * lv * Math.floor(Math.sqrt(lv * 10000));
}

/** The bonus Legacy level `level` gives, or "" for none (F_LegacyReward). */
export function legacyReward(data: BonusData, level: number) {
  const { slots, stats, milestones, high, highMilestones } = data.legacy;
  if (level > 100) {
    if (level > LEGACY_LAST) return "";
    if (level % 50 === 0) return highMilestones[level / 50 - 3];
    const slot = level % 10;
    if (slot !== 2 && slot !== 6) return high[slot];
    // The stat a level raises follows the second cycle's stat levels before it.
    return high[slot].replace("%s", stats[(Math.floor((level - 101) / 10) * 2 + (slot === 6 ? 1 : 0)) % 6]);
  }
  if (level % 10 === 0) return milestones[level / 10 - 1];
  const slot = level % 10;
  const cycle = Math.floor(level / 10);
  if (slot === 7) return cycle % 2 ? "HP and SP regen +1%" : "Movement speed +1%";
  if (slot !== 2 && slot !== 8) return slots[slot];
  // The stat a level raises follows the points the levels before it gave.
  return slots[slot].replace("%s", stats[(cycle * 2 + (slot === 8 ? 1 : 0)) % 6]);
}

/** The next Legacy level after `level` that gives a bonus, with the bonus, or null when every bonus is earned. */
export function legacyNext(data: BonusData, level: number) {
  for (let next = level + 1; next <= LEGACY_LAST; next++) {
    const reward = legacyReward(data, next);
    if (reward) return { level: next, reward };
  }
  return null;
}

/**
 * Every bonus Legacy level `level` gives the account, as the Legacy Keeper lists them (legacy.txt's
 * OnPCStatCalcEvent and F_Legacy), with the milestones those don't fold in; none at level 0.
 */
export function legacyBonuses(data: BonusData, level: number) {
  if (level <= 0) return [];
  const lv = Math.min(level, 100);
  const top = Math.min(level, LEGACY_LAST);
  // How many times the cycle has given the bonus of a level's last digit (F_LegacySlot).
  const n = (slot: number) => Math.floor(lv / 10) + (lv % 10 >= slot ? 1 : 0);
  // How many times levels 101 to 300 have given the second cycle's bonus of a last digit, the milestones aside
  // (F_LegacyHighSlot).
  const over = Math.max(0, top - 100);
  const m = (slot: number) => slot ? Math.floor(over / 10) + (over % 10 >= slot ? 1 : 0)
    : Math.floor(over / 10) - Math.floor(over / 50);
  const points = n(2) + n(8);
  const twos = m(2) + m(6);
  const stats = data.legacy.stats.slice(0, Math.min(6, points)).map((stat, i) => `${stat} +${
    Math.floor(points / 6) + (i < points % 6 ? 1 : 0) + 2 * (Math.floor(twos / 6) + (i < twos % 6 ? 1 : 0))}`);
  const texts = [`EXP +${n(1) + m(8)}%`, ...stats, `Max HP +${n(3) + m(1)}%`, `Max SP +${n(6) + m(5)}%`,
    `Item Find +${n(4) + (level >= 50 ? 5 : 0) + m(4)}%`,
    `Damage against bosses +${n(5) + (lv >= 90 ? 5 : 0) + (top >= 150 ? 3 : 0)}%`,
    `Movement speed +${Math.floor((n(7) + 1) / 2)}%`, `HP and SP regen +${Math.floor(n(7) / 2) + (lv >= 60 ? 5 : 0)}%`,
    `Healing received from skills +${n(9) + m(7)}%`,
    `Damage against all monsters +${(lv >= 10 ? 2 : 0) + m(3) + (top >= 250 ? 3 : 0)}%`, `ATK +${m(9)}%`,
    `MATK +${m(9) + (lv >= 70 ? 2 : 0)}%`, `Resistance to every element +${(lv >= 30 ? 3 : 0) + m(0)}%`,
    `All stats +${(lv >= 100 ? 1 : 0) + (top >= 200 ? 2 : 0) + (top >= 300 ? 3 : 0)}`];
  // The milestones at 10 (damage), 30 (resistance), 50 (Item Find), 60 (regen), 90 (damage against bosses) and 100
  // (all stats), and those past 100, are in the sums above, save their titles and Critical; 70's MATK is too.
  const milestones = data.legacy.milestones.slice(0, Math.floor(lv / 10)).filter((_, i) => [1, 3, 6, 7].includes(i))
    .flatMap((text) => text.split(" and ")).filter((text) => !text.startsWith("MATK"));
  const titles = [100, 200, 300].filter((at) => top >= at)
    .map((at) => `the title ${["Legend", "Eternal", "Undying"][at / 100 - 1]}`);
  return [...texts.filter((text) => parseBonus(text)?.amount !== 0), ...milestones, ...titles];
}

/** A Class Mastery line as the Mastery Keeper shows it: its rank (0 to 4), what its ranks give and its perk. */
export interface MasteryLine {
  name: string;
  rank: number;
  /** What its first three ranks give at this rank, or null at rank 0. */
  bonus: string | null;
  /** Its fourth rank's perk, and what the first three ranks give at most. */
  perk: string;
  most: string;
}

/** Each Class Mastery line in the Keeper's order, at the account's `ranks` (#Mastery). */
export function masteryLines(data: BonusData, ranks: number[]): MasteryLine[] {
  const { names, order, bonuses, per, perks } = data.mastery;
  return order.map((i) => {
    const rank = ranks[i] ?? 0;
    return { name: names[i], rank, bonus: rank ? bonuses[i].replace("%d", String(per[i] * Math.min(rank, 3))) : null,
      perk: perks[i], most: bonuses[i].replace("%d", String(per[i] * 3)) };
  });
}

// The lines whose fourth rank's perk is a plain bonus (mastery.txt's OnPCStatCalcEvent); the others' are skills,
// effects on kill and a revival.
const PLAIN_PERKS = ["Knight", "Super Novice"];

/** Every Class Mastery bonus at the account's `ranks`, with the fourth-rank perks that are plain bonuses. */
export const masteryBonuses = (data: BonusData, ranks: number[]) => masteryLines(data, ranks).flatMap((line) =>
  [...(line.bonus ? [line.bonus] : []), ...(line.rank >= 4 && PLAIN_PERKS.includes(line.name) ? [line.perk] : [])]);

/** The Paragon board's bonuses at a character's points on each node (`ranks`). */
export const paragonBonuses = (data: ParagonData, ranks: number[]) =>
  data.nodes.flatMap((node, i) => (ranks[i] ? [nodeText(node, ranks[i])] : []));

/** The trophy room's damage against bosses at `trophies` trophies: +1% a step (hall.txt). */
export const trophyBonus = (data: HallData, trophies: number) => Math.floor(trophies / data.trophyStep);

// The races as the totals name them, by the monster database's names (hall.json's trophies).
const RACE_NAMES: Record<string, string> = { Angel: "Angels", Brute: "Brutes", Demihuman: "Demi-Humans",
  Demon: "Demons", Dragon: "Dragons", Fish: "Fish", Formless: "Formless", Insect: "Insects", Plant: "Plants",
  Undead: "Undead" };

/** The damage against each race that the trophies the account has (`have`, by trophy) give, summed by race in the
 * order the trophy room first lists them (hall.txt's OnPCStatCalcEvent). */
export function trophyRaces(data: HallData, have: boolean[]) {
  const sums = new Map<string, number>();
  data.trophies.forEach((trophy, i) => {
    const race = RACE_NAMES[trophy.race] ?? trophy.race;
    if (have[i]) sums.set(race, (sums.get(race) ?? 0) + trophy.pct);
  });
  return [...sums].map(([race, pct]) => ({ race, pct }));
}

/** Every Guild Hall building's bonuses so far at the account's `levels`, and the trophy room's for the trophies it
 * has (`have`, by trophy): against bosses, and against each trophy's boss's race. */
export const hallBonuses = (data: HallData, levels: number[], have: boolean[]) =>
  [...levels.flatMap((level, building) => bonusesAt(data, building, level)),
    `Damage against bosses +${trophyBonus(data, have.filter(Boolean).length)}%`,
    ...trophyRaces(data, have).map(({ race, pct }) => `Damage against ${race} +${pct}%`)];

/** The bestiary's damage against all monsters: +1% for every MASTERED_STEP monsters mastered (bestiary.txt). */
export const bestiaryBonus = (mastered: number) => `Damage against all monsters +${Math.floor(mastered
  / MASTERED_STEP)}%`;

/** What the Collector has logged for the account: #CollUN, #CollSN, #CollCN and #CollSets. */
export interface CollectionCounts {
  uniques: number;
  setItems: number;
  cards: number;
  sets: number;
}

/** The Collector's bonuses (collections.txt's OnPCStatCalcEvent, and loot.txt's Item Find): All stats +1 for every 10
 * uniques, ATK and MATK +1% for every 25 cards, and Item Find +3% for each full set. */
export const collectionBonuses = ({ uniques, cards, sets }: CollectionCounts) => [
  `All stats +${Math.floor(uniques / 10)}`, `ATK +${Math.floor(cards / 25)}%`, `MATK +${Math.floor(cards / 25)}%`,
  `Item Find +${3 * sets}%`];

/** The lasting rewards of the quests a character has finished (`done`, by quest ID). */
export const boonRewards = (data: BonusData, done: Set<number>) =>
  data.boons.filter((boon) => done.has(boon.quest)).map((boon) => boon.reward);

/** What full training gives a character (training.txt's OnPCStatCalcEvent): its first class's (`cls`) job bonus stats,
 * and its flavor bonus once for each first class left at job level 50 (a bit each in `trained`, JobTrained). */
export function trainingBonuses(data: BonusData, trained: number, cls: number) {
  const line = data.training[cls - 1];
  if (!trained || !line) return [];
  const times = (trained & 1) + ((trained & 2) >> 1);
  return [...line.stats.flatMap((n, i) => (n ? [`${STATS[i]} +${n}`] : [])),
    line.bonus.replace(/\d+/, (n) => String(Number(n) * times))];
}

/** The Marksman rank, 1 to 5, at the account's Marksman XP (F_MarkRank). */
export const marksmanRank = (data: BonusData, xp: number) => data.marksman.need.filter((need) => xp >= need).length;

/** What a Marksman rank gives with a ranged weapon in hand (armory.txt's OnPCStatCalcEvent): ranged damage +1% a rank
 * past the first, and HIT +5 from rank 4. */
export const marksmanBonuses = (rank: number) =>
  [...(rank >= 2 ? [`Ranged damage +${rank - 1}%`] : []), ...(rank >= 4 ? ["HIT +5"] : [])];
