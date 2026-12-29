import { actName } from "./acts.ts";
import type { Database } from "./database.ts";

const WEEK = 604800;
// The rotation's weeks start on Monday at 00:00 UTC: 1 January 1970 was a Thursday (npc/custom/rifts.txt).
const SHIFT = 3 * 86400;
const weekOf = (ms: number) => Math.floor((ms / 1000 + SHIFT) / WEEK);
const weekStart = (week: number) => new Date((week * WEEK - SHIFT) * 1000);

/**
 * Whose Memory Rift leads to a map ("Act 1" or "The Tidefall"), and whether it's open: always (a rift with no more maps
 * than open each week), until a Monday, or from one.
 */
export type RiftState = { owner: string }
  & ({ open: "always" } | { open: "now"; until: Date } | { open: "later"; from: Date });

/** Whether a map is a rift's that isn't open this week. */
export const riftClosed = (db: Database, map: string) => riftState(db, map)?.open === "later";

/** The rift state of a map at `now`, or null if no Memory Rift leads there. */
export function riftState(db: Database, map: string, now = Date.now()): RiftState | null {
  const pools = [...db.acts.map(({ act, rifts }) => ({ owner: actName(act), rifts })),
    ...db.bandRifts.map(({ name, rifts }) => ({ owner: name, rifts }))];
  for (const { owner, rifts } of pools) {
    const place = rifts.indexOf(map);
    if (place < 0) continue;
    const shown = Math.min(db.riftWeekly, rifts.length);
    if (shown === rifts.length) return { owner, open: "always" };
    // As rifts.txt opens them: week w opens the `shown` maps from (w * riftWeekly) on, wrapping around the rift's list.
    const isOpen = (week: number) => (((place - week * db.riftWeekly) % rifts.length) + rifts.length) % rifts.length
      < shown;
    let week = weekOf(now);
    if (isOpen(week)) {
      while (isOpen(week + 1)) week++;
      return { owner, open: "now", until: weekStart(week + 1) };
    }
    while (!isOpen(week)) week++;
    return { owner, open: "later", from: weekStart(week) };
  }
  return null;
}

/** A date as "Dec 21", in UTC like the rotation. */
export const riftDate = (date: Date) => date.toLocaleDateString("en-US", { month: "short", day: "numeric",
  timeZone: "UTC" });
