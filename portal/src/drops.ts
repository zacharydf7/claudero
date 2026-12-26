import type { AlbumCopy } from "./album.ts";
import type { Database, DbMonster } from "./database.ts";
import {
  bestiarySteps, bestiaryTier, mapStars, streakBonus, streakLeft, type AccountVariable, type Bestiary,
  type BestiaryMonster,  type JournalData, type JournalRecord,
} from "./journal.ts";
import type { AccountCharacter, MonsterRecord, Streak } from "./store.ts";

/** When the game started counting each account's drops (#119): what dropped earlier isn't counted. */
export const DROPS_COUNTED_FROM = "December 15, 2026";

/** The record an account's variables for a monster make up (Store.monsterRecord). */
export function monsterRecord(monsterId: number, variables: AccountVariable[]): MonsterRecord {
  const record: MonsterRecord = { slain: 0, elites: 0, drops: new Map(), expected: new Map(), prizes: new Map(),
    loot: new Map(), cardLuck: new Map() };
  for (const { key, index, value } of variables) {
    if (key === `#Drop_${monsterId}`) record.drops.set(index, value);
    else if (key === `#DropX_${monsterId}`) record.expected.set(index, value / 10000);
    else if (key === `#DropM_${monsterId}`) record.prizes.set(index, value);
    else if (key === `#Loot_${monsterId}`) record.loot.set(index, value);
    else if (key === "#BestSlain" && index === monsterId) record.slain = value;
    else if (key === "#EliteSlain" && index === monsterId) record.elites = value;
    else if (key === "#CardLuck") record.cardLuck.set(index, value);
  }
  return record;
}

/** The monster races and classes in the order of the map server's enums, which index DropFind (status.cpp). */
const RACES = ["Formless", "Undead", "Brute", "Plant", "Insect", "Fish", "Demon", "Demihuman", "Angel", "Dragon"];
const CLASSES: Record<string, number> = { Normal: 0, Boss: 1, Guardian: 2, Battlefield: 4, Event: 5 };
const DROP_FIND_CLASS = 20;

/** A character's Item Find against a monster, from its DropFind variable: the race's plus the class's. */
export function itemFind(dropFind: number[], monster: DbMonster) {
  return (dropFind[RACES.indexOf(monster.race)] ?? 0) + (dropFind[DROP_FIND_CLASS + CLASSES[monster.class ?? "Normal"]]
    ?? 0);
}

/** What raises one character's chances at a monster's drops on one map, in percent, card luck aside. */
export interface DropBonuses {
  /** Item Find from gear, for the monster's own drops (mob_getdroprate), and the loot script's Item Find, for its
   * exclusive uniques (loot.txt), each as of the character's last save. */
  itemFind: number;
  lootFind: number;
  /** The bestiary's bonus for the account's tier of the monster. */
  bestiary: number;
  /** The account's stars on the map, 0 on a map without stars. */
  stars: number;
  /** The character's hunting streak on the map, while it lasts. */
  streak: { percent: number; kills: number; left: number; paused: boolean } | null;
  /** The Shrine of Plenty's drop blessing, while it lasts. */
  shrine: { percent: number; left: number } | null;
}

/** The account's stars' drop bonus on a map, in percent: 0 on a map without stars. */
export function starBonus(journal: JournalData, record: JournalRecord, map: string) {
  const starMap = journal.stars.maps.find((m) => m.map === map);
  return starMap ? mapStars(journal.stars, starMap, record).drops : 0;
}

/** The bestiary's entry for a monster, or a regular one's when it isn't listed. */
const listed = (bestiary: Bestiary, monster: DbMonster): Omit<BestiaryMonster, "id" | "maps"> =>
  bestiary.monsters.find((m) => m.id === monster.id) ?? { kind: "normal" };

/** A character's hunting streak on a map and its drop bonus, while it lasts. */
export function characterStreak(journal: JournalData, record: JournalRecord, streaks: Streak[], name: string,
  map: string, nowSeconds: number) {
  const streak = streaks.find((s) => s.name === name && s.map === map);
  if (!streak) return null;
  const left = streakLeft(journal.stars, streak, nowSeconds);
  const percent = streakBonus(journal.stars, streak.kills, (record.devoted.get(map) ?? 0) > 0);
  return left > 0 && percent > 0
    ? { percent, kills: streak.kills, left, paused: streak.loggedOut !== null && !streak.online } : null;
}

/** The account's bestiary tier of a monster, with its drop bonus. */
export function bestiaryDrop(journal: JournalData, record: JournalRecord, monster: DbMonster) {
  const { tier } = bestiaryTier(journal.bestiary, listed(journal.bestiary, monster), record.kills.get(monster.id) ?? 0);
  return { bonus: journal.bestiary.bonuses.drop[tier] ?? 0, tier: journal.bestiary.tierNames[tier] || "Undiscovered" };
}

/**
 * A roll's chance out of 10000 for a player, as mob_getdroprate works it out: the bonuses (in percent, 100 with none)
 * raise it, card luck (in percent) multiplies that, and the result stops at the cap unless the roll starts there.
 */
export function rollChance(rate: number, bonus: number, luck: number, cap: number) {
  const chance = Math.trunc(0.5 + rate * bonus / 100 * (100 + luck) / 100);
  return Math.min(chance > cap && rate < cap ? cap : chance, 10000);
}

/** A unique's chance out of 10000 from a drop list, as loot.txt rolls it: raised by the bonuses, with no cap or card luck. */
export const lootChance = (rate: number, bonus: number) => Math.min(Math.floor(rate * bonus / 100), 10000);

/** The chance of at least one drop from rolls with these chances out of 10000. */
const anyOf = (chances: number[]) => 1 - chances.reduce((miss, chance) => miss * (1 - chance / 10000), 1);

/** A row of a monster's drop list for the account: the character's chance and the account's drops. */
export interface DropRow {
  /** The character's chance of at least one, from 0 to 1, or null without a character; an MVP prize gets no bonus. */
  chance: number | null;
  /** The card luck the account has for it, in percent, on a card. */
  luck: number;
  dropped: number;
  /** Drops to expect from the same rolls, or null for an MVP prize, which the game doesn't add up. */
  expected: number | null;
}

/** The monster's drop list for the account, with one character's chances when there's one. */
export function dropRows(db: Database, monster: DbMonster, record: MonsterRecord, bonuses: DropBonuses | null,
  cardLuckMax: number, cap: number): DropRow[] {
  const boost = bonuses && bonuses.bestiary + bonuses.stars + (bonuses.streak?.percent ?? 0)
    + (bonuses.shrine?.percent ?? 0);
  return monster.drops.map(([item, listed, prize]) => {
    const card = db.item.get(item)?.type === "Card";
    const rolls = prize ? [] : monster.rolls.filter((roll) => roll[0] === item);
    const lucks = rolls.map(([, rate]) => card && rate > 0
      ? Math.min(cardLuckMax, Math.floor((record.cardLuck.get(item) ?? 0) * rate / 100)) : 0);
    const chance = prize ? listed / 100 : bonuses === null || boost === null ? null : anyOf(rolls.map(
      ([, rate, scripted], i) => scripted ? lootChance(rate, 100 + bonuses.lootFind + boost)
        : rollChance(rate, 100 + bonuses.itemFind + boost, lucks[i], cap)));
    return { chance, luck: Math.max(0, ...lucks), dropped: (prize ? record.prizes : record.drops).get(item) ?? 0,
      expected: prize ? null : record.expected.get(item) ?? 0 };
  });
}

/** The extra loot that dropped for the account from the monster, with how many of each, the most first. */
export const alsoFound = (record: MonsterRecord) => [...record.loot].filter(([, amount]) => amount > 0)
  .sort((a, b) => b[1] - a[1]);

/** A foil or elite card an account gets for sure once `done` reaches `needed` kills of its monster, or of its elites. */
export interface SureCard {
  card: number;
  elite: boolean;
  done: number;
  needed: number;
}

/**
 * How far the account is toward a monster's next sure foil and elite cards (#287, F_SureCard in
 * npc/custom/bestiary.txt). `copies` has every card's foil and elite version (albumCopies), and the monster gives those
 * of the first card on its drop list that has one.
 */
export function sureCards(bestiary: Bestiary, monster: DbMonster, copies: Map<number, AlbumCopy>, slain: number,
  elites: number): SureCard[] {
  const entry = listed(bestiary, monster);
  const mastery = (entry.crowd ? bestiary.tiers : bestiarySteps(bestiary, entry)).at(-1)!;
  const next = (rank: number, count: number, needed: number) => {
    const card = monster.drops.map(([item]) => [...copies].find(([, copy]) => copy.card === item && copy.rank === rank))
      .find((copy) => copy)?.[0];
    return card === undefined ? [] : [{ card, elite: rank === 5, done: count % needed, needed }];
  };
  return [...next(4, slain, Math.floor(mastery * bestiary.sureFoil / 100)), ...next(5, elites, bestiary.sureElite)];
}

/** Everything the signed-in account's part of a monster's page shows. */
export interface MonsterYou {
  record: MonsterRecord;
  /** Every kill counted, or the bestiary's count before the first one, and the account's bestiary tier of it. */
  slain: number;
  tier: string;
  sure: SureCard[];
  /** The most vows kept while beating it in the Reckoning Ring, or null when it hasn't fallen there. */
  vows: number | null;
  characters: AccountCharacter[];
  character: AccountCharacter | null;
  /** The map the chances are for: one the monster spawns on, or null when it spawns on none. */
  map: string | null;
  bonuses: DropBonuses | null;
  rows: DropRow[];
  /** The cap on a chance out of 10000, and the most card luck adds, in percent (Stars). */
  dropCap: number;
  cardLuckMax: number;
}

/** The account's data for a monster's page, for one character and map, which the account's figures work out from. */
export interface MonsterYouInput {
  journal: JournalData;
  journalRecord: JournalRecord;
  record: MonsterRecord;
  /** Every card's foil and elite version (albumCopies). */
  copies: Map<number, AlbumCopy>;
  streaks: Streak[];
  characters: AccountCharacter[];
  character: AccountCharacter | null;
  /** The character's DropFind values and LootFind (loot.txt). */
  dropFind: number[];
  lootFind: number;
  /** The map the page asks for, if any, and when the Shrine's drop blessing ends (Unix time, 0 for none). */
  askedMap: string | null;
  shrineEnd: number;
  nowSeconds: number;
}

/**
 * The account's part of a monster's page. The chances are for the map asked for, if the monster spawns there, else
 * for the one of its maps where the stars and the character's streak raise drops most.
 */
export function monsterYou(db: Database, monster: DbMonster, input: MonsterYouInput): MonsterYou {
  const { journal, journalRecord: account, character } = input;
  const streakOn = (map: string) => character
    ? characterStreak(journal, account, input.streaks, character.name, map, input.nowSeconds) : null;
  const raise = (map: string) => starBonus(journal, account, map) + (streakOn(map)?.percent ?? 0);
  const maps = monster.maps.map(([map]) => map);
  const map = maps.find((m) => m === input.askedMap)
    ?? maps.reduce<string | null>((best, m) => best === null || raise(m) > raise(best) ? m : best, null);
  const bestiary = bestiaryDrop(journal, account, monster);
  const shrineLeft = input.shrineEnd - input.nowSeconds;
  const bonuses: DropBonuses | null = character && {
    itemFind: itemFind(input.dropFind, monster), lootFind: input.lootFind, bestiary: bestiary.bonus,
    stars: map ? starBonus(journal, account, map) : 0, streak: map ? streakOn(map) : null,
    shrine: shrineLeft > 0 ? { percent: journal.stars.shrineDrop, left: shrineLeft } : null };
  const slain = input.record.slain || (account.kills.get(monster.id) ?? 0);
  return { record: input.record, slain, tier: bestiary.tier,
    sure: sureCards(journal.bestiary, monster, input.copies, slain, input.record.elites), vows: account.vows.get(monster.id) ?? null, characters: input.characters, character, map,
    bonuses,
    rows: dropRows(db, monster, input.record, bonuses, journal.stars.cardLuckMax, journal.stars.dropCap),
    dropCap: journal.stars.dropCap, cardLuckMax: journal.stars.cardLuckMax };
}
