import assert from "node:assert/strict";
import { test } from "node:test";
import { loadCrafting } from "../src/crafting.ts";
import { indexDatabase, loadDatabase } from "../src/database.ts";
import {
  findStacks, hasRank, heldStacks, KINDS, pickAddress, type Place, SORTS, SPOTS, STATES, type StoragePick,
  storagePick,
} from "../src/storage.ts";
import type { AccountCharacter, ItemStack } from "../src/store.ts";

const REAL = indexDatabase(loadDatabase());
const CRAFTING = loadCrafting();
const STACK: ItemStack = { itemId: 909, amount: 1, equip: 0, identified: true, refine: 0, step: 0, broken: false,
  cards: [0, 0, 0, 0], options: [], uniqueId: "0", favorite: false, rental: false, locks: 0, moved: -1 };
const place = (id: string, items: ItemStack[]): Place => ({ id, kind: "storage", name: id, slots: 600,
  used: items.length, charId: null, items });
const ask = (address: string) => storagePick((name) => new URLSearchParams(address).get(name) ?? undefined);
const wizard = { charId: 1, name: "Kay", classId: 9, baseLevel: 99 } as AccountCharacter;

const KNIFE = 1201, ROD = 1601, JELLOPY = 909, PORING_CARD = 4001, RED_POTION = 501, LANCE = 61587, BOOTS = 67001,
  SHARD = 60001;
const HELD = heldStacks(CRAFTING, REAL, [place("0", [{ ...STACK, amount: 300 }, { ...STACK, itemId: PORING_CARD },
  { ...STACK, itemId: LANCE, ancient: [17, 40] }]),
  place("4", [STACK, { ...STACK, itemId: KNIFE, refine: 7, cards: [PORING_CARD, 0, 0, 0] },
    { ...STACK, itemId: KNIFE, broken: true }, { ...STACK, itemId: ROD }, { ...STACK, itemId: RED_POTION, amount: 5 },
    { ...STACK, itemId: BOOTS, options: [[3, 9]], favorite: true }, { ...STACK, itemId: SHARD, amount: 40 }])]);
const EVERY = heldStacks(CRAFTING, REAL, [place("0", REAL.items.map((item) => ({ ...STACK, itemId: item.id })))]);
const found = (address: string) => findStacks(REAL, HELD, ask(address), [wizard], []).map(({ one }) => one);
const ids = (address: string) => found(address).map(({ stack }) => stack.itemId);

test("findStacks_ShouldKeepWhatEachFilterSays_WhenGivenOne", () => {
  // A card counts for the slot it goes in.
  for (const [address, expected] of [["slot=footgear", [PORING_CARD, BOOTS]],
    ["kind=card", [PORING_CARD]], ["kind=unique", [LANCE]], ["kind=masterwork", [BOOTS]], ["kind=crafting", [SHARD]],
    ["kind=monster", [JELLOPY, JELLOPY]], ["kind=consumable", [RED_POTION]], ["slot=footgear&kind=gear", [BOOTS]],
    ["state=refine-7", [KNIFE]], ["state=refine-10", []], ["state=broken", [KNIFE]], ["state=favorite", [BOOTS]],
    ["state=carded", [KNIFE]], ["state=bonuses", [BOOTS]], ["state=ancient", [LANCE]],
    ["state=duplicate", [JELLOPY, JELLOPY, KNIFE, KNIFE]], ["tier=3", [BOOTS]], ["tier=6", [LANCE]],
    ["tab=0&kind=card", [PORING_CARD]], ["tab=4&kind=card", []], ["kind=weapon&from=1000", [LANCE]],
    ["kind=weapon&to=10", [KNIFE, KNIFE, ROD]]] as [string, number[]][]) {
    assert.deepEqual(ids(address), expected, address);
  }
});

test("findStacks_ShouldKeepOnlyWhatTheCharacterCanWear_WhenGivenOne", () => {
  // A Wizard can't use a Rune Knight's lance, but everybody can wear the boots.
  assert.deepEqual(ids("wearer=1"), [KNIFE, KNIFE, ROD, BOOTS]);
});

test("findStacks_ShouldLookWhereTheSearchSays_WhenGivenAWord", () => {
  assert.deepEqual(ids("q=poring"), [PORING_CARD]);
  // The card itself, and the knife with one in it.
  assert.deepEqual(ids("q=poring&in=cards").toSorted((a, b) => a - b), [KNIFE, PORING_CARD]);
  assert.deepEqual(ids("q=hundred spear&in=effects"), [LANCE]);
  assert.equal(findStacks(REAL, HELD, ask("q=hundred spear&in=effects"), [], [])[0].lines[0],
    "Hundred Spear damage +40%");
  // A bonus a copy rolled or an Ancient one has counts too, though its description doesn't have it.
  assert.deepEqual(ids("q=STR&in=effects&kind=masterwork"), [BOOTS]);
});

test("findStacks_ShouldSortAsAsked_WhenGivenAnOrder", () => {
  assert.equal(found("sort=amount")[0].stack.amount, 300);
  assert.equal(found("sort=refine")[0].stack.refine, 7);
  assert.equal(ids("sort=tier")[0], LANCE);
  assert.equal(ids("sort=price")[0], LANCE);
  const worth = found("sort=worth").map(({ price, stack }) => price * stack.amount);
  assert.deepEqual(worth, worth.toSorted((a, b) => b - a));
  const names = found("").map(({ item }) => item!.name);
  assert.deepEqual(names, names.toSorted((a, b) => a.localeCompare(b)));
});

test("storagePick_ShouldComeBackTheSame_WhenItsAddressIsReadAgain", () => {
  const pick: StoragePick = { tab: "bag-150000", search: "a & b", searched: "effects", kind: "card", slot: "armor",
    tier: 5, set: "Hemlock", act: 2, tag: 7, build: "cart-cannon", state: "refine-10", wearer: 150001, from: 0,
    to: 20000, sort: "worth", grid: true, beside: "4", item: "bag-150000.7", page: 3 };
  assert.deepEqual(ask(pickAddress(pick, { page: 3, item: pick.item }).split("?")[1]), pick);
  // Anything else starts at the first page, with no details open.
  const changed = ask(pickAddress(pick, { sort: "" }).split("?")[1]);
  assert.deepEqual([changed.page, changed.item], [1, ""]);
  assert.equal(pickAddress(ask("kind=nonsense&in=x&tier=abc&page=0&from=-5&sort=toString")), "/storage");
});

test("findStacks_ShouldTellTheKindsApart_WhenGivenEveryItem", () => {
  const of = (kind: string) => new Set(findStacks(REAL, EVERY, ask(`kind=${kind}`), [], []).map(({ one }) =>
    one.stack.itemId));
  const loot = of("monster"), eaten = of("consumable");
  // A Fly Wing is a consumable, though the database spells its type another way than most, and pets have a kind.
  for (const [kind, id] of [["consumable", 601], ["pet", 10001], ["pet", 9001], ["ammo", 1750],
    ["gear", KNIFE]] as const) {
    assert.ok(of(kind).has(id), kind);
    assert.ok(!loot.has(id), kind);
  }
  assert.deepEqual([...loot].filter((id) => eaten.has(id)), []);
});

test("heldStacks_ShouldGiveACostumeNoTier_WhenThePlaceHasOne", () => {
  const costume = REAL.items.find((item) => item.locations?.[0] === "Costume_Head_Top")!;
  const stacks = heldStacks(CRAFTING, REAL, [place("0", [{ ...STACK, itemId: costume.id }])]);
  assert.equal(stacks[0].tier, 0);
  assert.deepEqual(findStacks(REAL, stacks, ask("state=uncarded"), [], []), []);
});

test("hasRank_ShouldTellWhatRanks_WhenGivenAnItem", () => {
  assert.deepEqual([LANCE, BOOTS, 62059, KNIFE, 66001].map((id) => hasRank(REAL.item.get(id))),
    [true, true, true, false, false]);
});

test("heldStacks_ShouldCallTheFocusesOfAMasterworkTheSame_WhenThereAreTwo", () => {
  const [plain, focused, other] = heldStacks(CRAFTING, REAL, [place("0", [BOOTS, 67102, 67000].map((itemId) =>
    ({ ...STACK, itemId })))]);
  assert.deepEqual([plain.duplicate, focused.duplicate, other.duplicate], [true, true, false]);
  assert.equal(focused.original, BOOTS);
});

test("choices_ShouldHaveValuesOfTheirOwn_WhenListed", () => {
  for (const choices of [KINDS, SPOTS, STATES, SORTS]) {
    assert.equal(new Set(choices.map(({ value }) => value)).size, choices.length);
  }
  for (const { label, keeps } of [...KINDS, ...SPOTS]) assert.ok(EVERY.some(keeps), label);
});
