// Where an account's items belong, for the Storage page (#341): its tags, its rules, and the moves that put everything
// in its place. Quick Stash (npc/custom/stash.txt) puts the bag away by the same rules, as sortRows works them out.

import { createHash } from "node:crypto";
import type { BuildGuide } from "./buildGuides.ts";
import { rankItem } from "./calc/status.ts";
import type { CraftingData } from "./crafting.ts";
import type { Database } from "./database.ts";
import { isGear } from "./databaseSearch.ts";
import { FIRST_LOCKER, GARDEN_CHEST, LOCKER_HOLDS, lockerKind, STAYS } from "./lockers.ts";
import { canMove, canStore, joinsAnother, placeNumber } from "./moves.ts";
import { MAX_RESTOCK_AMOUNT, restockable } from "./restock.ts";
import {
  type Held, itemFilter, type ItemFacts, KINDS, pickAddress, pickIn, type Place, SPOTS, storagePick, type StoragePick,
  tierOf,
} from "./storage.ts";
import type { ItemLock, ItemTag, Locker, NewMove, RestockEntry, SortRow, SortRule, Store, Tag } from "./store.ts";

/** The most tags and rules an account can have, and the most stacks one sort moves. */
export const TAGS_MOST = 30;
export const RULES_MOST = 40;
export const SORT_MOST = 1000;

/** The colors a tag can have, which views.ts's .tag-<index> are. */
export const TAG_COLORS = ["Gray", "Red", "Orange", "Gold", "Green", "Teal", "Blue", "Purple"];

/** A tag's name as somebody typed it, or null when it can't be one. */
export function tagName(text: unknown) {
  const name = String(text ?? "").trim().replace(/\s+/g, " ");
  return name && name.length <= 24 ? name : null;
}

/** The address of the part of a search that a rule can go by: what an item is and what it's tagged with. */
export const ruleAddress = ({ search, kind, slot, tier, set, act, tag, build }: StoragePick) =>
  pickAddress({ ...storagePick(() => undefined), search, kind, slot, tier, set, act, tag, build });

/** Whether a search asks for something, and only for what a rule can go by, in whatever place it looks. */
export const canRule = (pick: StoragePick) => ruleAddress(pick) !== "/storage"
  && ruleAddress(pick) === pickAddress(pick, { tab: "", sort: "", grid: false, beside: "" });

/** What a rule is for, such as "Cards, tagged Bake-Off". */
export function ruleText(address: string, tags: Tag[], builds: BuildGuide[]) {
  const pick = pickIn(address), named = (choices: { value: string; label: string }[], value: string) =>
    choices.find((choice) => choice.value === value)?.label;
  return [named(KINDS, pick.kind), named(SPOTS, pick.slot), pick.tier && `Tier ${pick.tier}`,
    pick.set && `the ${pick.set} set`, pick.act && actText(pick.act),
    pick.tag && `tagged ${tags.find(({ id }) => id === pick.tag)?.name ?? "with a tag that's gone"}`,
    pick.build && `for the build ${builds.find(({ slug }) => slug === pick.build)?.name ?? "that's gone"}`,
    pick.search && `"${pick.search}" in the name`].filter(Boolean).join(", ");
}

/** What the filter for an act finds. */
export const actText = (act: number) => `only from ${act > 5 ? "the areas after Act 5" : `Act ${act}`}`;

/** The first of an account's rules that an item comes under. */
export function ruleFinder(db: Database, builds: BuildGuide[], rules: SortRule[]) {
  const filters = rules.map((rule) => ({ rule, covers: itemFilter(db, pickIn(rule.address), builds) }));
  return (one: ItemFacts) => filters.find(({ covers }) => covers(one))?.rule;
}

/** What an account set that decides where its items belong. */
export interface Sorting { rules: SortRule[]; locks: ItemLock[]; itemTags: ItemTag[] }

/** Everything Quick Stash needs to know about an account's rules, locks and tags, which the game can't work out: rows for
 * each of `items` that has a place, and for each locked or tagged copy whose place is another. */
export function sortRows(crafting: CraftingData, db: Database, builds: BuildGuide[],
  { rules, locks, itemTags }: Sorting, items = db.items): SortRow[] {
  const originals = new Map(crafting.originals), ruleOf = ruleFinder(db, builds, rules);
  const locksOf = Map.groupBy(locks, ({ itemId }) => itemId), tagsOf = Map.groupBy(itemTags, ({ itemId }) => itemId);
  return items.flatMap((item) => {
    const original = rankItem(originals.get(item.id) ?? item.id);
    const itsLocks = locksOf.get(original) ?? [], itsTags = tagsOf.get(original) ?? [];
    if (!rules.length && !itsLocks.length) return [];
    // Re-forging can raise a piece of gear's tier, to the same one whatever the step.
    const tiers = (isGear(item) ? [0, 1] : [0]).map((step) => tierOf(crafting, db, item, original, step));
    const placesOf = (copy: string) => {
      const isOn = (one: ItemLock) => !one.copy || one.copy === copy;
      const tags = itsTags.filter(isOn).map(({ tagId }) => tagId);
      return tiers.map((tier) => (itsLocks.some(isOn) ? STAYS : ruleOf({ item, original, tier, tags })?.place));
    };
    const every = placesOf(""), copies = new Set([...itsLocks, ...itsTags].map(({ copy }) => copy).filter(Boolean));
    const rows = (copy: string) => placesOf(copy).flatMap((place, step) =>
      (place === undefined || copy && place === every[step] ? [] : { itemId: item.id, step, copy, place }));
    return ["", ...copies].flatMap(rows);
  });
}

/** Works out an account's SortRows again, after a change to its rules or to what the items are or, for the `changed`
 * originals, to their locks or tags. */
export async function saveSortRows(store: Store, crafting: CraftingData, db: Database, builds: BuildGuide[],
  accountId: number, changed?: number[]) {
  const [rules, locks, itemTags] = await Promise.all([store.sortRules(accountId), store.itemLocks(accountId),
    store.itemTags(accountId)]);
  const sorting = { rules, locks, itemTags };
  if (!changed) return store.setSortRows(accountId, sortRows(crafting, db, builds, sorting));
  const originals = new Map(crafting.originals);
  const items = db.items.filter(({ id }) => changed.includes(rankItem(originals.get(id) ?? id)));
  if (!items.length) return;
  await store.setSortRows(accountId, sortRows(crafting, db, builds, sorting, items), items.map(({ id }) => id));
}

/** Whether a place is Kafra storage or a locker: the Garden Chest only holds its harvests. */
export const isSortable = ({ id, kind }: Place) => kind === "storage" && id !== String(GARDEN_CHEST);

/** The lockers Quick Stash tries for an item of `kind` (LOCKER_KINDS), in order (F_QuickStash): those that hold it
 * already, by `holds`, before the others, and the one every account starts with last. */
function lockersFor(lockers: Locker[], kind: number, holds: (id: number) => boolean) {
  const takes = ({ id, kinds }: Locker) => id !== GARDEN_CHEST
    && !!(kinds & 1 << kind || (kinds & 1 << LOCKER_HOLDS && holds(id)));
  return lockers.filter(takes).sort((a, b) => Number(a.id === FIRST_LOCKER) - Number(b.id === FIRST_LOCKER)
    || Number(holds(b.id)) - Number(holds(a.id)) || a.id - b.id).map(({ id }) => id);
}

/** A stack that a plan moves, how many of it, where to and why. */
export interface Sorted { one: Held; amount: number; to: Place; why: string }

/** What a plan would move, what has no room where it belongs, and how many stacks stay: the locked ones, and those past
 * SORT_MOST. */
export interface SortPlan { goes: Sorted[]; full: Sorted[]; locked: number; more: number }

/** A stack that isn't where it belongs, with the places it could go to, best first. */
interface Misplaced { one: Held; amount: number; to: Place[]; why: string }

/** Gives each stack the first of its places that has room: a slot or, if it joins another, room in that one. Room that
 * the plan's own moves make doesn't count, since the game can make them in another order. */
function fillPlaces(db: Database, misplaced: Misplaced[], places: Place[]): SortPlan {
  const room = new Map(places.map((place) => [place, { free: place.slots - place.used,
    there: new Map(place.items.map(({ key, amount }) => [key, amount])) }]));
  const plan: SortPlan = { goes: [], full: [], locked: 0, more: 0 };
  for (const { one, amount, to, why } of misplaced) {
    const { stack } = one;
    const target = to.find((place) => {
      const { free, there } = room.get(place)!;
      return joinsAnother(db, stack, there) ? there.get(stack.key)! + amount <= MAX_RESTOCK_AMOUNT : free > 0;
    });
    if (one.locked) plan.locked++;
    else if (!target) plan.full.push({ one, amount, to: to[0], why });
    else if (plan.goes.length === SORT_MOST) plan.more++;
    else {
      const { there } = room.get(target)!;
      if (!joinsAnother(db, stack, there)) room.get(target)!.free--;
      there.set(stack.key, (there.get(stack.key) ?? 0) + amount);
      plan.goes.push({ one, amount, to: target, why });
    }
  }
  return plan;
}

/** What a sort goes by: everything the account has and where, its lockers and its rules, as ruleFinder finds them. */
export interface SortWorld {
  db: Database;
  held: Held[];
  places: Place[];
  lockers: Locker[];
  ruleOf: (one: ItemFacts) => SortRule | undefined;
  /** What a rule is for, in words. */
  textOf: (rule: SortRule) => string;
}

/** The lockers that take a stack that no rule covers, best first (lockersFor). */
const lockersOf = ({ lockers, places }: SortWorld, { item, original, stack }: Held) =>
  lockersFor(lockers, lockerKind(item, original), (id) => places.some((place) => isSortable(place)
    && Number(place.id) === id && place.items.some(({ itemId }) => itemId === stack.itemId)));

/** The moves that put everything where the account's rules want it. What no rule covers goes from Kafra storage to a
 * locker that takes its kind, and stays in a locker. With `bags`, the Restock list of each character whose bag to empty,
 * bags are put away as Quick Stash would, which has Kafra storage take what fits nowhere else. Carts and the Garden Chest
 * stay as they are. */
export function planSort(world: SortWorld, bags: Map<number, RestockEntry[]>) {
  const { db, held, places, ruleOf, textOf } = world;
  const placeOf = new Map(places.filter(({ kind }) => kind === "storage").map((place) => [Number(place.id), place]));
  const carried = new Map([...bags].map(([charId, list]) => {
    const spare = new Map<number, number>();
    for (const { place, stack } of held) {
      if (place.kind === "bag" && place.charId === charId) {
        spare.set(stack.itemId, (spare.get(stack.itemId) ?? 0) + stack.amount);
      }
    }
    for (const { itemId, amount } of list) spare.set(itemId, (spare.get(itemId) ?? 0) - amount);
    return [charId, spare] as const;
  }));
  const misplaced = held.flatMap((one): Misplaced[] => {
    const { place, stack } = one, spare = place.kind === "bag" ? carried.get(place.charId!) : undefined;
    if (!(isSortable(place) || spare) || !canMove(one) || !canStore(one)) return [];
    // What's locked stays, so it counts toward what the Restock list keeps.
    const amount = one.locked ? stack.amount : Math.min(stack.amount, spare?.get(stack.itemId) ?? Infinity);
    if (amount <= 0) return [];
    if (!one.locked) spare?.set(stack.itemId, spare.get(stack.itemId)! - amount);
    const rule = ruleOf(one), isLocker = place.kind === "storage" && place.id !== "0";
    if (!rule && isLocker) return [];
    const ids = [...rule ? [rule.place] : lockersOf(world, one), ...spare ? [0] : []];
    const to = ids.flatMap((id) => placeOf.get(id) ?? []);
    return !to.length || to[0] === place ? [] : [{ one, amount, to, why: rule ? textOf(rule) : "No rule covers it" }];
  });
  return fillPlaces(db, misplaced, places);
}

/** The moves that bring stacks of the same item in Kafra storage and lockers together: where a rule wants them or, if
 * none does, in the first locker that takes them and has room or, without one, where the most are. */
export function planGather(world: SortWorld) {
  const { db, held, places, ruleOf, textOf } = world;
  const stored = held.filter((one) => isSortable(one.place) && canMove(one) && canStore(one) && !one.stack.rental
    && restockable(db, one.stack.itemId));
  const misplaced = [...Map.groupBy(stored, ({ stack }) => stack.key).values()].flatMap((alike): Misplaced[] => {
    const most = alike.reduce((a, b) => (b.stack.amount > a.stack.amount ? b : a)).place, rule = ruleOf(alike[0]);
    const to = (rule ? [rule.place] : lockersOf(world, alike[0]))
      .flatMap((id) => places.find((place) => isSortable(place) && Number(place.id) === id) ?? [])
      .find((place) => rule || place.used < place.slots || alike.some((one) => one.place === place)) ?? most;
    const why = rule ? textOf(rule) : to === most ? "Joins your largest stack" : "That locker takes it";
    return new Set(alike.map(({ place }) => place)).size === 1 ? [] : alike.filter(({ place }) => place !== to)
      .map((one) => ({ one, amount: one.stack.amount, to: [to], why }));
  });
  return fillPlaces(db, misplaced, places);
}

/** A plan's moves for the game: one for each character whose bag they empty, and one for the rest. */
export const sortMoves = ({ goes }: SortPlan): NewMove[] =>
  [...Map.groupBy(goes, ({ one }) => one.place.charId ?? 0)].map(([charId, its]) => ({ charId, undoes: 0, bank: false,
    lines: its.map(({ one: { place, stack }, amount, to }, line) =>
      ({ line, from: placeNumber(place), to: placeNumber(to), stack: stack.key!, amount })) }));

/** Names exactly the moves a plan makes, so a preview's button makes those or none. */
export const planId = (plan: SortPlan) => createHash("sha256").update(JSON.stringify(sortMoves(plan))).digest("hex")
  .slice(0, 16);
