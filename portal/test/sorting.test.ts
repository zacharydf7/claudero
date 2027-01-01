import assert from "node:assert/strict";
import test from "node:test";
import { type BuildGuide, loadBuildGuides } from "../src/buildGuides.ts";
import { loadCrafting } from "../src/crafting.ts";
import { loadDatabase } from "../src/database.ts";
import { loadItemUses } from "../src/items.ts";
import { LOCKER_KINDS, lockerKind, STAYS } from "../src/lockers.ts";
import { copyName, stackName } from "../src/moves.ts";
import {
  canRule, planGather, planId, planSort, ruleAddress, ruleFinder, ruleText, type Sorted, SORT_MOST, sortMoves, sortRows,
  type SortWorld, tagName,
} from "../src/sorting.ts";
import { heldStacks, neededItems, type Notes, pickIn, type Place } from "../src/storage.ts";
import type { ItemStack, ItemTag, Locker, SortRule } from "../src/store.ts";

const DB = loadDatabase(), CRAFTING = loadCrafting(), BUILDS = loadBuildGuides();
const JELLOPY = 909, KNIFE = 1201, RED_POTION = 501, PORING_CARD = 4001, UNIQUE = 61018, SHARD = 60001;
const stack = (rowId: number, itemId: number, amount = 1, more: Partial<ItemStack> = {}): ItemStack => ({ itemId, amount,
  equip: 0, identified: true, refine: 0, step: 0, broken: false, cards: [0, 0, 0, 0], options: [], uniqueId: "0",
  favorite: false, rental: false, locks: 0, moved: -1, rowId, key: `${itemId}:1:${more.refine ?? 0}`, ...more });
const place = (id: string, items: ItemStack[], slots = 600): Place => ({ id, kind: id.startsWith("bag") ? "bag"
  : id.startsWith("cart") ? "cart" : "storage", name: `[${id}]`, slots, used: items.length,
  charId: Number(id.split("-")[1] ?? 0) || null, items });
const locker = (id: number, ...kinds: string[]): Locker => ({ id, name: `[${id}]`, slots: 600,
  kinds: kinds.reduce((mask, kind) => mask | 1 << LOCKER_KINDS.indexOf(kind), 0) });
const world = (places: Place[], rules: SortRule[] = [], lockers: Locker[] = [], notes: Notes = {}): SortWorld => ({
  db: DB, held: heldStacks(CRAFTING, DB, places, notes), places, lockers, ruleOf: ruleFinder(DB, BUILDS, rules),
  textOf: ({ address }) => ruleText(address, [], BUILDS) });
const shown = (its: Sorted[]) => its.map(({ one, amount, to }) => [stackName(one), amount, to.id]);

test("canRule_ShouldTakeOnlyWhatAnItemIs_WhenGivenASearch", () => {
  for (const address of ["kind=card", "slot=armor&tier=3", "set=Hemlock", "act=4", "tag=2", "build=x", "q=poring"]) {
    assert.ok(canRule(pickIn(`/storage?tab=4&sort=worth&view=grid&${address}`)), address);
  }
  for (const address of ["", "state=worn", "kind=card&state=locked", "kind=card&from=5", "wearer=1&kind=weapon",
    "q=poison&in=effects", "q=poring&in=cards"]) assert.ok(!canRule(pickIn(`/storage?${address}`)), address);
  // Where it was searched and how the finds were shown aren't part of the rule.
  assert.equal(ruleAddress(pickIn("/storage?tab=4&sort=worth&kind=card&page=3")), "/storage?kind=card");
});

test("ruleText_ShouldSayWhatARuleIsFor_WhenGivenItsAddress", () => {
  const tags = [{ id: 2, name: "Bake-Off", color: 1 }], [build] = BUILDS;
  const text = (address: string) => ruleText(`/storage?${address}`, tags, BUILDS);
  assert.equal(text("kind=card&tag=2"), "Cards, tagged Bake-Off");
  assert.equal(text("tier=3&act=4&q=ring"), 'Tier 3, only from Act 4, "ring" in the name');
  assert.equal(text(`set=Hemlock&build=${build.slug}`), `the Hemlock set, for the build ${build.name}`);
  assert.equal(text("tag=9&build=gone"), "tagged with a tag that's gone, for the build that's gone");
});

test("tagName_ShouldRefuseWhatIsNoName_WhenGivenText", () => {
  assert.deepEqual(["  for   my Acolyte ", "", "   ", "x".repeat(24), "x".repeat(25), undefined].map(tagName),
    ["for my Acolyte", null, null, "x".repeat(24), null, null]);
});

test("lockerKind_ShouldGiveTheKind_WhenGivenEachKindOfGear", () => {
  const waystone = DB.items.find(({ name }) => name === "Waystone (Tier 3)")!;
  const costume = DB.items.find(({ locations }) => locations?.[0] === "Costume_Head_Top")!;
  const shadow = DB.items.find(({ id, type }) => type.toLowerCase() === "shadowgear" && id < 60000)!;
  for (const [id, kind] of [[KNIFE, "Weapons"], [2301, "Armor and accessories"], [shadow.id, "Shadow gear"],
    [costume.id, "Costumes"], [UNIQUE, "Uniques, sets and mythics"], [waystone.id, "Waystones"],
    [JELLOPY, "Monster loot"], [PORING_CARD, "Cards"]] as const) {
    assert.equal(LOCKER_KINDS[lockerKind(DB.item.get(id), id)], kind, String(id));
  }
});

test("sortRows_ShouldAgreeWithTheSite_WhenTheGameLooksAnItemUp", () => {
  const socketed = CRAFTING.originals.find(([, original]) => original === KNIFE)![0];
  const gear = (rowId: number, itemId: number, uniqueId: string, step = 0) => stack(rowId, itemId, 1, { uniqueId, step });
  const places = [place("0", [stack(1, JELLOPY, 5), stack(2, RED_POTION, 9), gear(3, KNIFE, "31"),
    gear(4, KNIFE, "32", 2), gear(5, socketed, "33", 2), gear(6, UNIQUE, "34"), gear(7, UNIQUE, "35"),
    stack(8, PORING_CARD, 2), gear(9, 2301, "36"), stack(10, SHARD, 3)])];
  const tier = heldStacks(CRAFTING, DB, [place("0", [gear(1, KNIFE, "1", 2)])])[0].tier;
  const rules = [{ address: "/storage?tag=1", place: 9 }, { address: `/storage?kind=weapon&tier=${tier}`, place: 5 },
    { address: "/storage?kind=weapon", place: 0 }, { address: "/storage?kind=unique", place: 6 },
    { address: "/storage?q=jell", place: 7 }];
  const locks = [{ itemId: RED_POTION, copy: "" }, { itemId: KNIFE, copy: "#33" }, { itemId: UNIQUE, copy: "#35" }];
  const itemTags: ItemTag[] = [{ tagId: 1, itemId: PORING_CARD, copy: "" }, { tagId: 1, itemId: 2301, copy: "#36" },
    { tagId: 1, itemId: UNIQUE, copy: "#34" }];
  const rows = sortRows(CRAFTING, DB, BUILDS, { rules, locks, itemTags });
  // What F_QuickStash does: this copy's row, or else the item's.
  const inGame = ({ stack: its }: { stack: ItemStack }) => {
    const at = (copy: string) => rows.find((row) => row.itemId === its.itemId && row.step === Number(its.step > 0)
      && row.copy === copy)?.place;
    return at(copyName(its)) ?? at("");
  };
  const { held, ruleOf } = world(places, rules, [], { locks, tags: itemTags });
  assert.deepEqual(held.map(inGame), held.map((one) => (one.locked ? STAYS : ruleOf(one)?.place)));
  assert.deepEqual(held.map(inGame), [7, STAYS, 0, 5, STAYS, 9, STAYS, 9, 9, undefined]);
  // A copy only has a row of its own when its place isn't the item's.
  assert.deepEqual(sortRows(CRAFTING, DB, [], { rules: [], locks: [{ itemId: JELLOPY, copy: "" }], itemTags }),
    [{ itemId: JELLOPY, step: 0, copy: "", place: STAYS }]);
});

test("planSort_ShouldGoByTheFirstRuleThatFits_WhenSeveralDo", () => {
  const places = [place("0", [stack(1, PORING_CARD, 2), stack(2, JELLOPY, 9)]),
    place("4", [stack(1, KNIFE), stack(2, JELLOPY, 3)]), place("5", [stack(1, RED_POTION, 4)]), place("6", [])];
  const rules = [{ address: "/storage?q=poring", place: 6 }, { address: "/storage?kind=card", place: 5 },
    { address: "/storage?kind=weapon", place: 0 }, { address: "/storage?kind=consumable", place: 5 }];
  const { goes, full, locked, more } = planSort(world(places, rules, [locker(4), locker(5), locker(6)]), new Map());
  // The potions are where they belong, and no rule or locker takes the jellopies.
  assert.deepEqual(shown(goes), [["0.1", 2, "6"], ["4.1", 1, "0"]]);
  assert.deepEqual(goes.map(({ why }) => why), ['"poring" in the name', "Weapons"]);
  assert.deepEqual([full, locked, more], [[], 0, 0]);
});

test("planSort_ShouldFillLockersAsQuickStashDoes_WhenNoRuleFits", () => {
  // The first locker comes last whatever it holds, and one that holds the item comes before one that only takes its kind.
  const places = [place("0", [stack(1, KNIFE), stack(2, JELLOPY, 9), stack(3, PORING_CARD)]),
    place("4", [stack(1, KNIFE)]), place("5", []),
    place("6", [stack(1, KNIFE, 1, { refine: 4 }), stack(2, JELLOPY)]), place("14", [stack(1, KNIFE)])];
  const lockers = [locker(4, "Weapons", "Cards"), locker(5, "Weapons"),
    { ...locker(6, "Weapons"), kinds: 1 << 7 | 1 << 13 }, locker(14, "Cards")];
  const { goes } = planSort(world(places, [], lockers), new Map());
  assert.deepEqual(shown(goes), [["0.1", 1, "6"], ["0.2", 9, "6"], ["0.3", 1, "4"]]);
});

test("planSort_ShouldLeaveWhatHasNoRoomOrIsLocked_WhenAPlaceIsFull", () => {
  const places = [place("0", [stack(1, JELLOPY, 9), stack(2, KNIFE), stack(3, KNIFE, 1, { refine: 7 }),
    stack(4, RED_POTION, 5)]), place("5", [stack(1, JELLOPY)], 2)];
  const rules = [{ address: "/storage?kind=weapon", place: 5 }, { address: "/storage?kind=monster", place: 5 },
    { address: "/storage?kind=consumable", place: 5 }];
  const { goes, full, locked } = planSort(world(places, rules, [locker(5)],
    { locks: [{ itemId: RED_POTION, copy: "" }] }), new Map());
  // The jellopies join the one in there, and the first knife takes the last slot.
  assert.deepEqual([shown(goes), shown(full), locked], [[["0.1", 9, "5"], ["0.2", 1, "5"]], [["0.3", 1, "5"]], 1]);
});

test("planSort_ShouldEmptyBagsAsQuickStashWould_WhenGivenTheirRestockLists", () => {
  const bag = place("bag-1", [stack(1, RED_POTION, 50), stack(2, KNIFE, 1, { equip: 2 }), stack(3, KNIFE, 1,
    { favorite: true }), stack(4, JELLOPY, 9), stack(5, PORING_CARD)], 100);
  const places = [place("0", []), place("5", [stack(1, KNIFE)], 1), bag, place("bag-2", [stack(1, JELLOPY)], 100),
    place("cart-1", [stack(1, JELLOPY)], 100)];
  const rules = [{ address: "/storage?kind=card", place: 5 }];
  const plan = planSort(world(places, rules, [locker(5)]), new Map([[1, [{ itemId: RED_POTION, amount: 30 }]]]));
  // The card's locker is full, so Kafra storage takes it, as it does what no rule fits.
  assert.deepEqual(shown(plan.goes), [["bag-1.1", 20, "0"], ["bag-1.4", 9, "0"], ["bag-1.5", 1, "0"]]);
  assert.deepEqual(sortMoves(plan).map(({ charId, lines }) => [charId, lines.length]), [[1, 3]]);
  assert.deepEqual(planSort(world(places, rules, [locker(5)]), new Map()).goes, []);
});

test("planSort_ShouldLeaveWhatNoStorageTakes_WhenItEmptiesABag", () => {
  const fireflies = DB.items.find(({ name }) => name === "Jar of Fireflies")!.id;
  const bag = place("bag-1", [stack(1, fireflies, 5), stack(2, KNIFE, 1, { bound: 4 }),
    stack(3, KNIFE, 1, { bound: 1 })]);
  const plan = planSort(world([place("0", []), bag]), new Map([[1, []]]));
  assert.deepEqual([shown(plan.goes), plan.full], [[["bag-1.3", 1, "0"]], []]);
});

test("planSort_ShouldCountWhatIsLockedTowardTheRestockAmount_WhenItEmptiesABag", () => {
  const bag = place("bag-1", [stack(1, RED_POTION, 20, { key: "a" }), stack(2, RED_POTION, 50, { key: "b" })]);
  const notes = { locks: [{ itemId: RED_POTION, copy: copyName(bag.items[0]) }] };
  const plan = planSort(world([place("0", []), bag], [], [], notes),
    new Map([[1, [{ itemId: RED_POTION, amount: 30 }]]]));
  assert.deepEqual([shown(plan.goes), plan.locked], [[["bag-1.2", 40, "0"]], 1]);
});

test("planSort_ShouldLeaveTheRestForNextTime_WhenThereAreTooManyStacks", () => {
  const many = Array.from({ length: SORT_MOST + 5 }, (_, i) => stack(i + 1, KNIFE, 1, { uniqueId: String(i + 1) }));
  const plan = planSort(world([place("0", many, 2000), place("5", [], 2000)], [{ address: "/storage?kind=weapon",
    place: 5 }], [locker(5)]), new Map());
  assert.deepEqual([plan.goes.length, plan.more], [SORT_MOST, 5]);
});

test("planGather_ShouldBringAStackTogether_WhenItIsInTwoPlaces", () => {
  const places = [place("0", [stack(1, JELLOPY, 9), stack(2, KNIFE), stack(3, RED_POTION, 50)]),
    place("4", [stack(1, JELLOPY, 30), stack(2, KNIFE)]), place("5", [stack(1, RED_POTION, 2)]),
    place("14", [stack(1, JELLOPY, 99)]), place("bag-1", [stack(1, JELLOPY, 99)])];
  assert.deepEqual(shown(planGather(world(places)).goes), [["0.1", 9, "4"], ["5.1", 2, "0"]]);
  // A rule says where, and what's locked stays.
  const { goes, locked } = planGather(world(places, [{ address: "/storage?q=jellopy", place: 5 }], [],
    { locks: [{ itemId: RED_POTION, copy: "" }] }));
  assert.deepEqual([shown(goes), locked], [[["0.1", 9, "5"], ["4.1", 30, "5"]], 1]);
});

test("planGather_ShouldGoWherePlanSortWouldPutIt_WhenALockerTakesTheItem", () => {
  const places = [place("0", [stack(1, RED_POTION, 50)]), place("5", []), place("6", [stack(1, RED_POTION, 2)])];
  const lockers = [locker(5, "Consumables"), locker(6, "Consumables")];
  const { goes } = planGather(world(places, [], lockers));
  assert.deepEqual(shown(goes), [["0.1", 50, "6"]]);
  assert.deepEqual(shown(planSort(world(places, [], lockers), new Map()).goes), shown(goes));
});

test("planGather_ShouldPassOverAFullLocker_WhenAnotherTakesTheItem", () => {
  const places = [place("0", [stack(1, RED_POTION, 50)]), place("5", [stack(1, KNIFE)], 1),
    place("6", [stack(1, RED_POTION, 2)]), place("7", [])];
  const lockers = [locker(5, "Consumables"), locker(6), locker(7, "Consumables")];
  assert.deepEqual(shown(planGather(world(places, [], lockers)).goes), [["0.1", 50, "7"], ["6.1", 2, "7"]]);
});

test("planGather_ShouldLeaveAStack_WhenTheOtherHasNoRoomForIt", () => {
  const { goes, full } = planGather(world([place("0", [stack(1, JELLOPY, 9999)]), place("4",
    [stack(1, JELLOPY, 20002)])]));
  assert.deepEqual([goes, shown(full)], [[], [["0.1", 9999, "4"]]]);
});

test("planId_ShouldChange_WhenThePlanMovesSomethingElse", () => {
  const plan = (amount: number) => planGather(world([place("0", [stack(1, JELLOPY, amount)]),
    place("4", [stack(1, JELLOPY, 30)])]));
  assert.equal(planId(plan(5)), planId(plan(5)));
  assert.notEqual(planId(plan(5)), planId(plan(6)));
});

test("itemFilter_ShouldFindByActAndBuild_WhenASearchAsks", () => {
  const finds = (address: string) => {
    const rule = { address: `/storage?${address}`, place: 0 }, ruleOf = ruleFinder(DB, BUILDS, [rule]);
    const held = heldStacks(CRAFTING, DB, [place("0", DB.items.map(({ id }, i) => stack(i, id)))]);
    return new Set(held.filter(ruleOf).map(({ stack: { itemId } }) => itemId));
  };
  const act = finds("act=4"), maps = new Set(DB.acts.find((one) => one.act === 4)!.areas.map(([map]) => map));
  assert.ok(act.size > 20);
  for (const id of act) {
    assert.ok(DB.item.get(id)!.drops!.some(([monster]) => DB.monster.get(monster)!.maps.some(([map]) => maps.has(map))));
  }
  // What drops in two acts belongs to neither.
  const inActs = (drops: [number, number][] = []) => DB.acts.filter(({ areas }) => drops.some(([monster]) =>
    DB.monster.get(monster)!.maps.some(([map]) => areas.some(([area]) => area === map)))).length;
  const shared = DB.items.find(({ drops }) => inActs(drops) === 2)!;
  assert.ok(DB.acts.every((one) => !finds(`act=${one.act}`).has(shared.id)), shared.name);
  const guide = BUILDS[0] as BuildGuide, gear = guide.stages[0].gear.map(({ item }) => item).filter(Boolean) as number[];
  assert.ok(gear.every((id) => finds(`build=${guide.slug}`).has(id)));
});

test("heldStacks_ShouldMarkLootNothingAsksFor_WhenGivenWhatIsNeeded", () => {
  const needed = neededItems(loadItemUses(), BUILDS);
  const unused = (id: number) => heldStacks(CRAFTING, DB, [place("0", [stack(1, id)])], { needed })[0].unused;
  // A Blue Gemstone is cast, a Stem goes into an arrow and a Jellopy into quests; only loot can be unused.
  assert.deepEqual([717, 905, JELLOPY, KNIFE, RED_POTION].map(unused), [false, false, false, false, false]);
  const loot = DB.items.find(({ id, type, drops }) => type === "Etc" && drops?.length && !needed.has(id) && id < 60000)!;
  assert.ok(unused(loot.id), loot.name);
});
