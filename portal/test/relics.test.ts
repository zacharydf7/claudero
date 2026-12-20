import assert from "node:assert/strict";
import { test } from "node:test";
import { bootsUpgrades, loadRelics } from "../src/relics.ts";

const BOOTS = loadRelics().find((instance) => instance.boots)!.boots!;
const offers = (itemId: number, cards = [0, 0, 0, 0]) =>
  bootsUpgrades(BOOTS, { itemId, cards }).map(({ rung, item, price: [, amount] }) => [rung, item, amount]);

test("bootsUpgrades_ShouldOfferOnlyTheStats_WhenGivenAPlainPair", () => {
  assert.deepEqual(offers(BOOTS.base), BOOTS.forms.map((form) => [1, form, BOOTS.formPrice[1]]));
});

test("bootsUpgrades_ShouldOfferTheNextTierOfEachKind_WhenGivenAnEnchantedPair", () => {
  // Fighting Spirit's first tier, with a card slot already.
  const found = offers(BOOTS.slotted[0], [4001, 0, 0, BOOTS.enchants[0]]);
  assert.deepEqual(found.filter(([rung]) => rung === 3),
    BOOTS.kinds.map((_, kind) => [3, BOOTS.enchants[kind * 4 + 1], BOOTS.enchantPrices[1][1]]));
  assert.deepEqual(found.filter(([rung]) => rung === 1).map(([, item]) => item), BOOTS.slotted.slice(1));
  assert.ok(!found.some(([rung]) => rung === 2 || rung === 4));
});

test("bootsUpgrades_ShouldOfferTheOtherKindsAndPowers_WhenThePairIsAtTheTop", () => {
  const found = offers(BOOTS.forms[0], [0, 0, BOOTS.finals[0], BOOTS.enchants[3]]);
  assert.equal(found.filter(([rung]) => rung === 2).length, 1);
  assert.deepEqual(found.filter(([rung]) => rung === 3).map(([, item]) => item),
    BOOTS.enchants.filter((_, i) => i % 4 === 3).slice(1));
  assert.deepEqual(found.filter(([rung]) => rung === 4).map(([, item]) => item), BOOTS.finals.slice(1));
});
