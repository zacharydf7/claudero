import { readFileSync } from "node:fs";
import type { ActQuest, ActRespawn } from "./acts.ts";

/** A calendar event as deploy/acts/build.py reads it from the event's script. */
export interface EventData {
  key: string;
  quests: ActQuest[];
  respawns: ActRespawn[];
  /** Its card album set's cards (npc/custom/album.txt). */
  album: { regular: number[]; boss: number[] };
}

export interface EventsData {
  events: EventData[];
  /** The card album's card ranges, [first, last] each, in the order its bits number them (F_CardBit). */
  cardRanges: [number, number][];
}

export function loadEvents(): EventsData {
  return JSON.parse(readFileSync(new URL("./events.json", import.meta.url), "utf8"));
}

/**
 * What the Events and Community pages say about each event: its name, the month it runs (0 for January), its levels,
 * where and its rewards, and the items that end with it: the ones only its NPCs give, which the Events page lists and
 * the database marks as over out of season (its maps, monsters and drops stay all year, #179). Its guide in src/guides
 * is named after its key.
 */
export const CALENDAR: Record<string, { name: string; month: number; levels: [number, number]; where: string;
  rewards: string; ends: number[] }> = {
  christmas: { name: "Christmas", month: 11, levels: [40, 50],
    where: "Lutie, whose maps stay open all year; the Event Courier in every camp rides there",
    rewards: "Six uniques and Krampus's Bell, four costume headgears, crafted gear and treats, a card album set and "
      + "two Guild Hall trophies",
    // Santa Claus's Costume Santa Hat for his last quest and the three costume hats in his candy cane shop, and the
    // Workshop Elf's three pieces of gear (npc/custom/christmas.txt).
    ends: [60017, 60018, 60019, 60020, 60066, 60067, 60068] },
};

/**
 * Whether an event that runs all of `month` is running at `now` (Unix seconds, in UTC like the game), with its last
 * day, or else the day it starts.
 */
export type EventState = { running: true; last: Date } | { running: false; from: Date };

export function eventState(month: number, now: number): EventState {
  const date = new Date(now * 1000);
  const year = date.getUTCFullYear();
  if (date.getUTCMonth() === month) return { running: true, last: new Date(Date.UTC(year, month + 1, 0)) };
  return { running: false, from: new Date(Date.UTC(date.getUTCMonth() < month ? year : year + 1, month, 1)) };
}

/** Every event with its key, name and state at `now`: the running ones first, then the rest by when they start. */
export function calendarEvents(data: EventsData, now: number) {
  const order = (state: EventState) => state.running ? 0 : state.from.getTime();
  return data.events.map(({ key }) => ({ key, name: CALENDAR[key].name, state: eventState(CALENDAR[key].month, now) }))
    .sort((a, b) => order(a.state) - order(b.state));
}

/** A monster card's bit in the album's bit fields (F_CardBit): the cards of `ranges` in order, or -1 for none. */
export function cardBit(ranges: [number, number][], card: number) {
  let bit = 0;
  for (const [first, last] of ranges) {
    if (card >= first && card <= last) return bit + card - first;
    bit += last - first + 1;
  }
  return -1;
}

/** Whether the account's card album (the words of #AlbC, by index) holds `card`. */
export function albumHas(words: number[], ranges: [number, number][], card: number) {
  const bit = cardBit(ranges, card);
  return bit >= 0 && ((words[Math.floor(bit / 31)] ?? 0) & (1 << (bit % 31))) !== 0;
}
