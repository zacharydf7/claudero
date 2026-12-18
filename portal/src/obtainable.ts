import { readFileSync } from "node:fs";
import { CALENDAR, eventState } from "./events.ts";

/** obtainable.json, written by deploy/obtainable/build.py (#120). */
export interface ObtainableData {
  /** The monsters players can't meet and the items they can't get, which search leaves out. */
  hidden: { monsters: number[]; items: number[] };
  /** By calendar event (events.ts's CALENDAR): the monsters and items only that event brings. */
  events: Record<string, { monsters: number[]; items: number[] }>;
}

export type ObtainableKind = "monsters" | "items";

/**
 * Whether players can come across a monster or an item, and the event it belongs to: running, or out of season but open
 * all year (its maps and drops), or over until it comes back (what ends with it).
 */
export interface Seen {
  hidden: boolean;
  event: { name: string; state: "running" | "open" | "over" } | null;
}

export const SHOWN: Seen = { hidden: false, event: null };

/** The lookups of obtainable.json, by kind and ID. */
export class Obtainable {
  private readonly hidden: Record<ObtainableKind, Set<number>>;
  private readonly event: Record<ObtainableKind, Map<number, string>>;

  constructor(data: ObtainableData) {
    this.hidden = { monsters: new Set(data.hidden.monsters), items: new Set(data.hidden.items) };
    this.event = { monsters: new Map(), items: new Map() };
    for (const [key, own] of Object.entries(data.events)) {
      for (const kind of ["monsters", "items"] as const) for (const id of own[kind]) this.event[kind].set(id, key);
    }
  }

  isHidden(kind: ObtainableKind, id: number) {
    return this.hidden[kind].has(id);
  }

  /** How an entry shows at `now` (Unix seconds). */
  seen(kind: ObtainableKind, id: number, now: number): Seen {
    const key = this.event[kind].get(id);
    const event = key ? CALENDAR[key] : undefined;
    const state = !event ? null : eventState(event.month, now).running ? "running"
      : kind === "items" && event.ends.includes(id) ? "over" : "open";
    return { hidden: this.isHidden(kind, id), event: event && state ? { name: event.name, state } : null };
  }
}

export function loadObtainable() {
  return new Obtainable(JSON.parse(readFileSync(new URL("./obtainable.json", import.meta.url), "utf8")));
}
