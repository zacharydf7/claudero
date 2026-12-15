import type { Database } from "./database.ts";

const WEEK = 604800;
// The rotation's weeks start on Monday at 00:00 UTC: 1 January 1970 was a Thursday (npc/custom/rifts.txt).
const SHIFT = 3 * 86400;
const weekOf = (ms: number) => Math.floor((ms / 1000 + SHIFT) / WEEK);
const weekStart = (week: number) => new Date((week * WEEK - SHIFT) * 1000);

/**
 * Whether a Memory Rift map is open: always (an act with no more rift maps than open each week), until a Monday, or
 * from one.
 */
export type RiftState = { act: number }
  & ({ open: "always" } | { open: "now"; until: Date } | { open: "later"; from: Date });

/** The rift state of a map at `now`, or null if no act's Memory Rift leads there. */
export function riftState(db: Database, map: string, now = Date.now()): RiftState | null {
  for (const { act, rifts } of db.acts) {
    const place = rifts.indexOf(map);
    if (place < 0) continue;
    const shown = Math.min(db.riftWeekly, rifts.length);
    if (shown === rifts.length) return { act, open: "always" };
    // As rifts.txt opens them: week w opens the `shown` maps from (w * riftWeekly) on, wrapping around the act's list.
    const isOpen = (week: number) => (((place - week * db.riftWeekly) % rifts.length) + rifts.length) % rifts.length
      < shown;
    let week = weekOf(now);
    if (isOpen(week)) {
      while (isOpen(week + 1)) week++;
      return { act, open: "now", until: weekStart(week + 1) };
    }
    while (!isOpen(week)) week++;
    return { act, open: "later", from: weekStart(week) };
  }
  return null;
}

/** A date as "Dec 21", in UTC like the rotation. */
export const riftDate = (date: Date) => date.toLocaleDateString("en-US", { month: "short", day: "numeric",
  timeZone: "UTC" });
