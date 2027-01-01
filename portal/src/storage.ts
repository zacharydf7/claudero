// Everything an account owns, wherever it is, for the Storage page (#341): its places, and the search, filters and
// sorting that find something in them. moves.ts moves it.

import { optionText, slotCards } from "./accountViews.ts";
import { canWear } from "./calc/benchmark.ts";
import { Game } from "./calc/game.ts";
import { rankItem } from "./calc/status.ts";
import { type CraftingData, itemTier } from "./crafting.ts";
import { type Database, type DbItem, effectPattern, plainLine } from "./database.ts";
import { type Choice, headline, isGear, ITEM_TYPES, SLOTS } from "./databaseSearch.ts";
import { LOCKER_KINDS, stackKind } from "./lockers.ts";
import { isMoving, lockOf } from "./moves.ts";
import type { AccountCharacter, ItemLock, ItemMove, ItemStack } from "./store.ts";

/** A place that holds items. Its `id` is its name in the page's address: a storage id (0 for Kafra storage, 4 to 13 for
 * the lockers and 14 for the Garden Chest), or bag- or cart- and a character's id. */
export interface Place {
  id: string;
  kind: "storage" | "bag" | "cart";
  name: string;
  /** How many stacks fit, and how many are in there, counting a hatched pet's egg, which `items` leaves out. */
  slots: number;
  used: number;
  /** The character carrying it, for a bag or a cart. */
  charId: number | null;
  /** In the order they came in, as far as the game's tables tell. */
  items: ItemStack[];
}

/** A stack in one of an account's places. */
export interface Held {
  place: Place;
  stack: ItemStack;
  item: DbItem | undefined;
  /** The item it was made from, for a copy with more card slots or a focus: the one its rank belongs to. */
  original: number;
  /** What a shop pays for one, without anybody's Overcharge, or 0 when it doesn't buy it. */
  price: number;
  tier: number;
  /** Whether the account has another stack of it somewhere. */
  duplicate: boolean;
  /** Whether the account locked every copy of it or just this one, which keeps it out of moves of everything a search
   * finds. */
  locked: "every" | "this" | "";
  /** Whether a move that hasn't been made yet takes it from there. */
  moving: boolean;
  /** Whether the item is on the account's junk list. */
  junk: boolean;
}

/** How many stacks fit in Kafra storage and in a cart (MAX_STORAGE and MAX_CART in src/common/mmo.hpp). */
export const KAFRA_SLOTS = 600;
export const CART_SLOTS = 100;

/** How many stacks a page of the list shows, and how many searches an account can save. */
export const PER_PAGE = 100;
export const SAVED_MOST = 20;

/** Whether an item is a unique, a set piece or a Masterwork, which have ranks. */
export const hasRank = (item: DbItem | undefined) => /^Tier \d+ (Masterwork$|\S+ (Unique$|Set: ))/.test(headline(item));

/** Whether a character can put an item on, a costume included. */
const isWearable = (item: DbItem) => ["weapon", "armor", "shadowgear"].includes(item.type.toLowerCase());

/** The tier an item's description names or, for other gear, the one its price or level gives it; 0 for anything else. */
const tierOf = (crafting: CraftingData, db: Database, item: DbItem | undefined, original: number, step: number) =>
  Number(/^Tier (\d+)/.exec(headline(item))?.[1] ?? 0)
    || (item && isGear(item) ? itemTier(crafting, db, original, step) : 0);

/** Every stack in `places`, given what the account locked, its waiting moves and its junk list. */
export function heldStacks(crafting: CraftingData, db: Database, places: Place[], locks: ItemLock[] = [],
  waiting: ItemMove[] = [], junk: number[] = []): Held[] {
  const originals = new Map(crafting.originals);
  const held = places.flatMap((place) => place.items.map((stack) => {
    const item = db.item.get(stack.itemId), original = rankItem(originals.get(stack.itemId) ?? stack.itemId);
    return { place, stack, item, original, price: stack.rental || stack.bound ? 0 : item?.sell ?? 0,
      tier: tierOf(crafting, db, item, original, stack.step), duplicate: false, locked: lockOf(locks, original, stack),
      moving: isMoving(waiting, place, stack), junk: junk.includes(original) };
  }));
  for (const alike of Map.groupBy(held, ({ original }) => original).values()) {
    if (alike.length > 1) for (const one of alike) one.duplicate = true;
  }
  return held;
}

/** The materials that a locker's rules file under one of LOCKER_KINDS. */
const stackChoice = (value: string, kind: number): Choice<Held> => ({ value, label: LOCKER_KINDS[kind],
  keeps: ({ item, original }) => item?.type === "Etc" && stackKind(original, item.type) === kind });

/** The kinds of item: the Database page's, with its materials split into what a locker's rules tell apart. */
export const KINDS: Choice<Held>[] = [
  ...ITEM_TYPES.filter(({ value }) => value !== "etc").map(({ value, label, keeps }) => ({ value, label,
    keeps: ({ item }: Held) => !!item && keeps(item) })),
  { value: "masterwork", label: "Masterworks", keeps: ({ item }) => / Masterwork$/.test(headline(item)) },
  stackChoice("crafting", 3), stackChoice("monster", 4), stackChoice("valuables", 5), stackChoice("keys", 6)];

/** The slots gear goes in. */
export const SPOTS: Choice<Held>[] = SLOTS.map(({ value, label, keeps }) => ({ value, label,
  keeps: ({ item }) => !!item && keeps(item) }));

const refined = (least: number): Choice<Held> => ({ value: `refine-${least}`, label: `+${least} or higher`,
  keeps: ({ stack }) => stack.refine >= least });

/** What somebody has done to a stack, or how it's kept. */
export const STATES: Choice<Held>[] = [
  { value: "duplicate", label: "Duplicates", keeps: ({ duplicate }) => duplicate },
  { value: "worn", label: "Worn", keeps: ({ stack }) => stack.equip > 0 },
  { value: "favorite", label: "Favorites", keeps: ({ stack }) => stack.favorite },
  { value: "locked", label: "Locked", keeps: ({ locked }) => locked !== "" },
  { value: "junk", label: "On your junk list", keeps: ({ junk }) => junk },
  { value: "carded", label: "Gear with cards", keeps: ({ stack }) => slotCards(stack).length > 0 },
  { value: "uncarded", label: "Gear without cards",
    keeps: ({ item, stack }) => !!item && isGear(item) && !slotCards(stack).length },
  { value: "bonuses", label: "With rolled or fused bonuses", keeps: ({ stack }) => stack.options.length > 0 },
  { value: "ancient", label: "Ancient", keeps: ({ stack }) => !!stack.ancient },
  { value: "reforged", label: "Re-forged", keeps: ({ stack }) => stack.step > 0 },
  ...[1, 7, 10, 15].map(refined),
  { value: "unidentified", label: "Unidentified", keeps: ({ stack }) => !stack.identified },
  { value: "broken", label: "Broken", keeps: ({ stack }) => stack.broken },
  { value: "rental", label: "Rented", keeps: ({ stack }) => stack.rental },
];

const name = ({ item }: Held) => item?.name ?? "";
const byName = (a: Held, b: Held) => name(a).localeCompare(name(b));
const most = (value: (one: Held) => number) => (a: Held, b: Held) => value(b) - value(a);

/** What the list can be sorted by. Stacks that come out even are sorted by name. */
export const SORTS: { value: string; label: string; order: (a: Held, b: Held) => number }[] = [
  { value: "", label: "By name", order: byName },
  { value: "kind", label: "By kind", order: (a, b) => (a.item?.type ?? "").localeCompare(b.item?.type ?? "")
    || (a.item?.sub ?? "").localeCompare(b.item?.sub ?? "") },
  { value: "amount", label: "Largest stacks first", order: most(({ stack }) => stack.amount) },
  { value: "refine", label: "Highest refine first", order: most(({ stack }) => stack.refine) },
  { value: "tier", label: "Highest tier first", order: most(({ tier }) => tier) },
  { value: "worth", label: "Highest total value first", order: most(({ price, stack }) => price * stack.amount) },
  { value: "price", label: "Highest single price first", order: most(({ price }) => price) },
];

/** What a search looks in. */
export const SEARCHED = [{ value: "", label: "Names" }, { value: "effects", label: "Effects and bonuses" },
  { value: "cards", label: "Cards, loose or in gear" }];

/** What the page's address asks for: the place ("" for all of them), the search and what it looks in, and the filters'
 * values, "" or null for any. `wearer` is the id of the character who should be able to wear it. */
export interface StoragePick {
  tab: string;
  search: string;
  searched: string;
  kind: string;
  slot: string;
  tier: number;
  state: string;
  wearer: number;
  from: number | null;
  to: number | null;
  sort: string;
  grid: boolean;
  /** The place shown beside `tab`, or "" for none. */
  beside: string;
  /** The stack whose details are open (stackName in moves.ts), or "". */
  item: string;
  /** From 1. */
  page: number;
}

const among = (choices: { value: string }[], value: string | undefined) =>
  choices.some((choice) => choice.value === value) ? value! : "";
const whole = (value: string | undefined) => (value && /^\d{1,10}$/.test(value.replaceAll(",", ""))
  ? Number(value.replaceAll(",", "")) : null);

/** The pick in an address, given how to read one of its values. Anything it doesn't know counts as not picked. */
export function storagePick(query: (name: string) => string | undefined): StoragePick {
  const search = (query("q") ?? "").trim();
  return { tab: query("tab") ?? "", search,
    searched: search && among(SEARCHED, query("in")), kind: among(KINDS, query("kind")),
    slot: among(SPOTS, query("slot")), tier: whole(query("tier")) ?? 0, state: among(STATES, query("state")),
    wearer: whole(query("wearer")) ?? 0, from: whole(query("from")), to: whole(query("to")),
    sort: among(SORTS, query("sort")), grid: query("view") === "grid", beside: query("beside") ?? "",
    item: query("item") ?? "", page: Math.max(1, whole(query("page")) ?? 1) };
}

/** The address of a pick with some of it changed. A changed pick starts at its first page, with no details open. */
export function pickAddress(pick: StoragePick, change: Partial<StoragePick> = {}) {
  const to = { ...pick, page: 1, item: "", ...change };
  const query = new URLSearchParams();
  const values: [string, string | number | null][] = [["tab", to.tab], ["q", to.search], ["in", to.searched],
    ["kind", to.kind], ["slot", to.slot], ["tier", to.tier], ["state", to.state], ["wearer", to.wearer],
    ["sort", to.sort], ["view", to.grid ? "grid" : ""], ["beside", to.beside], ["item", to.item],
    ["page", to.page > 1 ? to.page : ""]];
  for (const [key, value] of values) if (value) query.set(key, String(value));
  if (to.from !== null) query.set("from", String(to.from));
  if (to.to !== null) query.set("to", String(to.to));
  return `/storage${query.size ? `?${query}` : ""}`;
}

/** Whether the pick leaves anything out besides other places. */
export const isNarrowed = (pick: StoragePick) => pickAddress(pick, { tab: "", sort: "", grid: false, beside: "" })
  !== "/storage";

/** The lines of a stack's description that a search in effects finds, or null when neither they nor the stack's own
 * bonuses have it. */
function effectLines(db: Database, pattern: RegExp, { item, stack }: Held) {
  const lines = (item?.description ?? []).map(plainLine).filter((line) => pattern.test(line));
  const own = [...stack.options, ...stack.ancient ? [stack.ancient] : []];
  return lines.length || own.some(([id, value]) => pattern.test(optionText(db, id, value))) ? lines : null;
}

/** A stack that a pick found, and the lines of its description that a search in effects matched. */
export interface Found { one: Held; lines: string[] }

/** What a pick finds, sorted. `characters` are the account's, for `pick.wearer`. */
export function findStacks(db: Database, held: Held[], pick: StoragePick, characters: AccountCharacter[]): Found[] {
  const wearer = characters.find(({ charId }) => charId === pick.wearer);
  const game = wearer && Game.load();
  const job = wearer && game!.job(wearer.classId).name;
  const picked = [[KINDS, pick.kind], [SPOTS, pick.slot], [STATES, pick.state]] as const;
  const keeps = picked.flatMap(([choices, value]) => choices.filter((choice) => choice.value === value));
  const wears = ({ stack, item }: Held) => {
    const data = item && isWearable(item) && game!.items.get(stack.itemId);
    return !!data && canWear(game!, job!, data, wearer!.baseLevel);
  };
  const wanted = pick.search.toLowerCase();
  const pattern = pick.searched === "effects" ? effectPattern(pick.search) : null;
  const matches = (one: Held): string[] | null => {
    if (!wanted) return [];
    if (pattern) return effectLines(db, pattern, one);
    const names = pick.searched !== "cards" ? [name(one)] : [one.item?.type === "Card" ? one.item.name : "",
      ...slotCards(one.stack).map((card) => db.item.get(card)?.name ?? "")];
    return names.some((text) => text.toLowerCase().includes(wanted)) ? [] : null;
  };
  const order = SORTS.find(({ value }) => value === pick.sort)!.order;
  return held.filter((one) => (!pick.tab || one.place.id === pick.tab) && keeps.every((choice) => choice.keeps(one))
    && (!pick.tier || one.tier === pick.tier) && one.price >= (pick.from ?? 0) && one.price <= (pick.to ?? Infinity)
    && (!wearer || wears(one)))
    .flatMap((one) => { const lines = matches(one); return lines ? [{ one, lines }] : []; })
    .sort((a, b) => order(a.one, b.one) || byName(a.one, b.one));
}
