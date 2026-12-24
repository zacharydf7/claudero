// The lockers of npc/custom/lockers.txt (#150), which deploy/test_lockers.py checks these against.
import type { AccountCharacter, Locker, WebRequest } from "./store.ts";

/** The free Gear Locker's storage id and size. */
export const GEAR_LOCKER = 4;
export const GEAR_LOCKER_SLOTS = 600;
/** The bought lockers' storage ids ($@LockerFirst to $@LockerLast). */
export const FIRST_LOCKER = 5;
export const LAST_LOCKER = 9;
/** The Garden Chest's storage id ($@GardenChest): a locker only the garden puts things in (#242). */
export const GARDEN_CHEST = 10;
export const LOCKER_COUNT = LAST_LOCKER - FIRST_LOCKER + 1;
/** What a locker costs in Marks ($@LockerMarks). */
export const LOCKER_MARKS = 250;
/** The zeny for each step of 100 slots, from 100 to 200 and on up to LOCKER_MOST ($@LockerGrow). */
export const LOCKER_GROW = [1_000_000, 2_000_000, 4_000_000, 8_000_000, 16_000_000];
export const LOCKER_MOST = 100 * (LOCKER_GROW.length + 1);
/** The kinds of item a locker's rules can send it, a bit each ($@LockerKind$). */
export const LOCKER_KINDS = ["Cards", "Consumables", "Materials and loot", "Gear", "Uniques, sets and mythics",
  "Costumes"];

/** A bought locker's default name, and the name it has until its owner renames it. */
export const lockerDefaultName = (id: number) => `Locker ${id - FIRST_LOCKER + 1}`;

/** What a locker's next 100 slots cost, or null when it has LOCKER_MOST. */
export const growCost = (slots: number) => (slots < LOCKER_MOST ? LOCKER_GROW[slots / 100 - 1] : null);

/** Whether the site can give a locker `name`: 1 to 20 characters the game's font shows, without the : that splits
 * its menus or the ^ that starts a color code (F_LockerNameOk). */
export const lockerNameOk = (name: string) => /^[\x20-\x39\x3b-\x5d\x5f-\x7e]{1,20}$/.test(name);

/** The storage id of the next locker the account can buy, or null once it has all of them. Lockers are bought in
 * order (F_LockerBuy). */
export function nextLocker(lockers: Locker[]) {
  const id = FIRST_LOCKER + lockers.filter((locker) => locker.id !== GARDEN_CHEST).length;
  return id <= LAST_LOCKER ? id : null;
}

/**
 * The web request a form on a bought locker's tab asks for, or why the site refuses it: `form.do` "name" renames it to
 * `form.name`, "kinds" sets what Quick Stash puts in it from its kind-<n> checkboxes, and "grow" adds 100 slots to the
 * `form.slots` it had, paid by `form.char`, one of `characters`. The game checks the rest, such as the payer's zeny
 * when it's online.
 */
export function lockerRequest(locker: Locker, form: Record<string, unknown>, characters: AccountCharacter[],
  pending: WebRequest[]): { charId: number; kind: WebRequest["kind"]; arg: string } | string {
  if (form.do === "name") {
    const name = typeof form.name === "string" ? form.name.trim() : "";
    if (!lockerNameOk(name)) return "Names are 1 to 20 letters, digits, spaces or punctuation marks, without : or ^.";
    return { charId: 0, kind: "LockerName", arg: `${locker.id},${name}` };
  }
  if (form.do === "kinds") {
    const kinds = LOCKER_KINDS.reduce((mask, _, k) => (form[`kind-${k}`] === "1" ? mask | (1 << k) : mask), 0);
    return { charId: 0, kind: "LockerKinds", arg: `${locker.id},${kinds}` };
  }
  if (form.do !== "grow") return "That change isn't valid. Reload the page and try again.";
  const cost = growCost(locker.slots);
  if (form.slots !== String(locker.slots) || cost === null) {
    return `${locker.name} has ${locker.slots} slots now, so check the price again.`;
  }
  if (pending.some((request) => request.kind === "LockerGrow" && request.arg.startsWith(`${locker.id},`))) {
    return `More slots for ${locker.name} are already waiting for the game.`;
  }
  const payer = characters.find((ch) => String(ch.charId) === form.char);
  if (!payer) return "Pick one of your characters to pay.";
  if (!payer.online && payer.zeny < cost) {
    return `${payer.name} has ${payer.zeny.toLocaleString("en-US")} zeny, and 100 more slots cost `
      + `${cost.toLocaleString("en-US")}.`;
  }
  return { charId: payer.charId, kind: "LockerGrow", arg: `${locker.id},${locker.slots}` };
}
