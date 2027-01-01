import assert from "node:assert/strict";
import { test } from "node:test";
import { indexDatabase } from "../src/database.ts";
import { MAX_RESTOCK, restockChange, restockChoices, restockPurchases, restockSources } from "../src/restock.ts";
import { STAYS } from "../src/lockers.ts";

const item = (id: number, name: string, type: string) => ({ id, name, type, weight: 1, description: [] });
const DATABASE = indexDatabase({ items: [item(501, "Red Potion", "Healing"), item(601, "Fly Wing", "Delayconsume"),
  item(717, "Blue Gemstone", "Etc"), item(1201, "Knife", "Weapon"), item(9125, "Little Egg", "PetEgg"),
  item(60010, "Health Potion", "Healing")],
  monsters: [], maps: [], options: {}, mapNames: {}, acts: [], bandRifts: [], riftWeekly: 10 });
const STACK = { itemId: 501, amount: 1, equip: 0, identified: true, refine: 0, step: 0, broken: false,
  cards: [0, 0, 0, 0],
  options: [] as [number, number][], uniqueId: "0", favorite: false, rental: false, locks: 0, moved: -1 };
const LIST = [{ itemId: 501, amount: 50 }, { itemId: 601, amount: 10 }];

test("restockChange_ShouldSetEachAmountAndDropZeros_WhenGivenSave", () => {
  assert.deepEqual(restockChange(DATABASE, LIST, [], "Suyin", { do: "save", "amount-501": "80", "amount-601": "0" }),
    [{ itemId: 501, amount: 80 }]);
});

test("restockChange_ShouldRefuse_WhenGivenSaveWithAMissingOrTooLargeAmount", () => {
  assert.match(restockChange(DATABASE, LIST, [], "Suyin", { do: "save", "amount-501": "80" }) as string,
    /whole numbers from 0 to 30,000/);
  const tooMany = restockChange(DATABASE, LIST, [], "Suyin", { do: "save", "amount-501": "30001", "amount-601": "1" });
  assert.match(tooMany as string, /whole numbers/);
});

test("restockChange_ShouldAddTheItemOrChangeItsAmount_WhenGivenAdd", () => {
  assert.deepEqual(restockChange(DATABASE, LIST, [], "Suyin", { do: "add", item: "717", amount: "5" }),
    [...LIST, { itemId: 717, amount: 5 }]);
  assert.deepEqual(restockChange(DATABASE, LIST, [], "Suyin", { do: "add", item: "501", amount: "20" }),
    [{ itemId: 501, amount: 20 }, { itemId: 601, amount: 10 }]);
});

test("restockChange_ShouldRefuse_WhenGivenAddForGearOrAZeroAmount", () => {
  for (const gear of ["1201", "9125"]) {
    assert.match(restockChange(DATABASE, LIST, [], "Suyin", { do: "add", item: gear, amount: "1" }) as string,
      /Only items that stack/);
  }
  assert.match(restockChange(DATABASE, LIST, [], "Suyin", { do: "add", item: "717", amount: "0" }) as string,
    /whole numbers/);
});

test("restockChange_ShouldRefuse_WhenGivenAddToAFullList", () => {
  const full = Array.from({ length: MAX_RESTOCK }, (_, i) => ({ itemId: 10000 + i, amount: 1 }));
  assert.match(restockChange(DATABASE, full, [], "Suyin", { do: "add", item: "717", amount: "1" }) as string,
    /at most 100 items/);
});

test("restockChange_ShouldListTheBagsStackableItems_WhenGivenCopy", () => {
  const bag = [{ ...STACK, amount: 30 }, { ...STACK, amount: 20 }, { ...STACK, itemId: 717, amount: 3 },
    { ...STACK, itemId: 1201 }];
  assert.deepEqual(restockChange(DATABASE, LIST, bag, "Suyin", { do: "copy" }),
    [{ itemId: 501, amount: 50 }, { itemId: 717, amount: 3 }]);
  assert.equal(restockChange(DATABASE, LIST, [{ ...STACK, itemId: 1201 }], "Suyin", { do: "copy" }),
    "Suyin isn't carrying anything that stacks.");
});

test("restockChoices_ShouldOfferUnlistedStackableItems_WhenGivenTheBagAndStorage", () => {
  const choices = restockChoices(DATABASE, [{ itemId: 501, amount: 50 }], [STACK, { ...STACK, itemId: 1201 }],
    [{ ...STACK, itemId: 717 }, { ...STACK, itemId: 601 }]);
  assert.deepEqual(choices.map((choice) => choice.name), ["Blue Gemstone", "Fly Wing"]);
});

test("restockSources_ShouldLookWhereTheRulesPutAnItemAndForALockedOne_WhenTheLockerTakesNothing", () => {
  const potions = { ...STACK, amount: 30 }, gems = { ...STACK, itemId: 717, amount: 3 };
  const from = (kinds: number, places: [number, number][]) => restockSources(DATABASE, [STACK],
    [{ id: 5, kinds, stored: [potions, gems] }], places.map(([itemId, place]) => ({ itemId, place })));
  assert.deepEqual(from(0, []), [STACK]);
  assert.deepEqual(from(0, [[501, 5], [717, 6]]), [STACK, potions]);
  assert.deepEqual(from(0, [[501, 6], [501, 5], [717, STAYS]]), [STACK, potions, gems]);
  assert.deepEqual(from(1, [[717, 5]]), [STACK, potions, gems]);
});

test("restockPurchases_ShouldPreferAShopToTheArmory_WhenGivenAList", () => {
  const shop = (name: string, zeny: number) => ({ how: "Shop", where: "Every camp", name, zeny });
  const armory = (zeny: number) => ({ how: "Armory", where: "Every camp", zeny });
  const uses = { uses: {}, sources: { 501: [{ how: "Hatter", where: "Act 1 camp", zeny: 50 }],
    601: [armory(60), shop("Tool Dealer", 60)],
    717: [shop("Alchemy Supplier", 30)], 60010: [armory(45)] }, trades: [] };
  const list = [{ itemId: 501, amount: 5 }, { itemId: 601, amount: 10 }, { itemId: 717, amount: 3 },
    { itemId: 60010, amount: 20 }];
  assert.deepEqual(restockPurchases(DATABASE, uses, list).map(({ item, price, armory }) => [item.id, price, armory]),
    [[601, 60, false], [717, 30, false], [60010, 45, true]]);
});
