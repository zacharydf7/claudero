// The lockers of npc/custom/lockers.txt (#150), which deploy/test_lockers.py checks these against.
import type { DbItem } from "./database.ts";
import { isCostume } from "./databaseSearch.ts";
import type { AccountCharacter, Locker, WebRequest } from "./store.ts";

/** The lockers' storage ids ($@LockerFirst to $@LockerLast). Every account starts with the first (#291) and buys the
 * others. */
export const FIRST_LOCKER = 4;
export const LAST_LOCKER = 13;
/** The Garden Chest's storage id ($@GardenChest): a locker only the garden puts things in (#242). */
export const GARDEN_CHEST = 14;
export const LOCKER_COUNT = LAST_LOCKER - FIRST_LOCKER + 1;
/** What a locker costs in Marks ($@LockerMarks). */
export const LOCKER_MARKS = 250;
/** The zeny for each step of 100 slots, from 100 to 200 and on up to LOCKER_MOST ($@LockerGrow). */
export const LOCKER_GROW = [1_000_000, 2_000_000, 4_000_000, 8_000_000, 16_000_000];
export const LOCKER_MOST = 100 * (LOCKER_GROW.length + 1);
/** The kinds of item a locker's rules can send it, a bit each ($@LockerKind$). */
export const LOCKER_KINDS = ["Consumables", "Ammo", "Cards", "Crafting materials", "Monster loot",
  "Valuables", "Keys, tokens and relics", "Weapons", "Armor and accessories", "Shadow gear",
  "Uniques, sets and mythics", "Costumes", "Waystones", "Anything it already holds"];
/** The last of LOCKER_KINDS, which isn't a kind of item: a locker with it takes whatever it already holds. */
export const LOCKER_HOLDS = LOCKER_KINDS.length - 1;
/** In a SortRow, the place of something locked, which stays where it is. */
export const STAYS = -2;
/** The first of LOCKER_KINDS that is gear ($@LockerGear). The kinds before it are of items that stack. */
export const LOCKER_GEAR = 7;
/** The crafting materials ($@LockerCraft), the valuables ($@LockerValuable) and the keys, tokens and relics
 * ($@LockerToken). */
const CRAFT = new Set([60001, 60002, 60003, 60004, 60005, 60006, 60007, 60008, 60181, 60182, 60183, 60184, 60185,
  60186, 60187, 60188, 60189, 60190, 60191, 60192, 60193, 60194, 60195, 60196, 60197, 60198, 60199, 60200, 60201, 60202,
  60203, 60204, 60205, 60406, 60407, 60051, 60052, 60053, 60054, 60055, 60420, 60421, 60422, 60538, 60556, 60578, 60728,
  60782, 60815, 60850, 60056, 756, 757, 984, 985, 990, 991, 992, 993, 994, 995, 996, 997, 998, 999, 1000, 1001, 1002, 1003,
  1010, 1011, 6223, 6224, 6225, 6226, 6240, 6241, 7619, 7620]);
export const VALUABLES = new Set([
  60744, 60745, 60746, 60747, 60748, 60749, 60750, 60751, 60752, 60753, 60754, 60755, 60756,
  60757, 60758, 60759, 60760, 60761, 60762, 60763, 60790, 60828, 60829, 60859]);
const TOKENS = new Set([60022, 60023, 60024, 60036, 60353, 60381, 60270, 60534, 60594, 60016, 60021, 60669, 60692,
  60693, 60709, 968, 6000, 6004, 6091, 6499, 6517, 6524, 6607, 6608, 6518, 6423, 60544, 6684, 6960, 25212, 25781,
  1000405, 60742, 60764, 60801, 60803, 60804, 60840, 60841, 60852, 60868, 60874, 25271]);
const CONSUMABLE_TYPES = new Set(["healing", "usable", "delayconsume", "cash"]);

/** Which of LOCKER_KINDS an item that stacks is, by index, as F_LockerKind (npc/custom/lockers.txt) says. */
export function stackKind(id: number, type: string | undefined) {
  if (CONSUMABLE_TYPES.has(type?.toLowerCase() ?? "")) return 0;
  if (type === "Ammo") return 1;
  if (type === "Card") return 2;
  return CRAFT.has(id) ? 3 : VALUABLES.has(id) ? 5 : TOKENS.has(id) ? 6 : 4;
}

/** Which of LOCKER_KINDS any item is, by index, as F_LockerKind says. `original` is the item it was made from, for a copy
 * with more card slots. */
export function lockerKind(item: DbItem | undefined, original: number) {
  const type = item?.type.toLowerCase() ?? "";
  if (!item || !["weapon", "armor", "shadowgear", "petarmor"].includes(type)) return stackKind(original, item?.type);
  if (/^Waystone \(Tier \d+\)$/.test(item.name)) return 12;
  if ((original >= 61000 && original < 63000) || (original >= 66000 && original < 67000)) return 10;
  return isCostume(item) ? 11 : type === "shadowgear" ? 9 : type === "weapon" ? 7 : 8;
}

/** Whether a locker with the rules `kinds` takes items of `kind` when it already holds them. */
export const takesMoreOf = (kinds: number, kind: number) => (kinds & (1 << kind | 1 << LOCKER_HOLDS)) !== 0;

/** The name a locker has until its owner renames it. */
export const lockerDefaultName = (id: number) => (id === FIRST_LOCKER ? "Gear Locker" : `Locker ${id - FIRST_LOCKER}`);

/** The kinds the first locker takes until its owner changes them: every kind of gear. */
export const FIRST_LOCKER_KINDS = (1 << LOCKER_HOLDS) - (1 << LOCKER_GEAR);

/** Where a locker comes in the order Quick Stash fills them (F_QuickStash): by storage id, but the first one last. */
export const fillOrder = (id: number) => (id === FIRST_LOCKER ? LAST_LOCKER + 1 : id);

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
 * The web request a form on a locker's tab asks for, or why the site refuses it: `form.do` "name" renames it to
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
