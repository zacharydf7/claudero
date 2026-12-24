import assert from "node:assert/strict";
import { test } from "node:test";
import type { AffixFamily } from "../src/crafting.ts";
import { indexDatabase, loadDatabase } from "../src/database.ts";
import { loadLootItems, lootFilterName, type LootSettings, lootSettingsChange, lootSettingsText, MAX_LOOT_ITEMS,
  MAX_LOOT_KEEP, parseLootSettings } from "../src/lootFilter.ts";
import { lootKeepChoices } from "../src/lootFilterViews.ts";

const DATABASE = indexDatabase({ items: [], monsters: [], maps: [], mapNames: {}, acts: [], bandRifts: [],
  riftWeekly: 10, options: { 3: "STR +%d", 55: "ATK +%d%% against Undead monster", 98: "ATK +%d%% against Undead monster",
    466: "Cart Cannon damage +%d%%" } });
const family = (name: string, options: number[]): AffixFamily =>
  ({ name, options, weights: [], ranges: [], exclusive: false, skill: false });
const FAMILIES = [family("STR, AGI, VIT, INT, DEX, LUK", [3]), family("Damage against a race (+n%)", [98]),
  family("Damage against an element (+n%)", [55]), family("Skill damage (+n%)", [466])];
const BONUSES = lootKeepChoices(DATABASE, FAMILIES);
const ITEMS = [{ id: 1, name: "All monster materials", sells: true }, { id: 909, name: "Jellopy", sells: true },
  { id: 60010, name: "Health Potion", sells: false }];
const EMPTY = parseLootSettings("");
const FULL: LootSettings = {
  gear: [{ keep: 3, rest: 0 }, { keep: 9, rest: 2 }, { keep: 0, rest: 0 }, { keep: 1, rest: 1 }], uniques: true,
  clicked: true, keepList: [{ option: 466, least: 20 }, { option: 3, least: 0 }],
  items: [{ id: 1, does: 2, keep: 25 }, { id: 909, does: 0, keep: 0 }, { id: 60010, does: 1, keep: 0 }],
};
const TEXT = "LootGearKeep:0:3,LootCharmKeep:0:9,LootCharmRest:0:2,LootOtherKeep:0:1,LootOtherRest:0:1,LootUnique:0:1,"
  + "LootClickKeep:0:1,LootKeepOpt:0:466,LootKeepMin:0:20,LootKeepOpt:1:3,LootItemId:0:1,LootItemDo:0:102,"
  + "LootItemId:1:909,LootItemId:2:60010,LootItemDo:2:1";
const change = (settings: LootSettings, form: Record<string, unknown>) =>
  lootSettingsChange(settings, BONUSES, ITEMS, form);

test("lootKeepChoices_ShouldNameEachBonusWithNForItsValue_WhenGivenFamilies", () => {
  assert.deepEqual(BONUSES, [
    { option: 98, name: "ATK +n% against Undead monster (Damage against a race)" },
    { option: 55, name: "ATK +n% against Undead monster (Damage against an element)" },
    { option: 466, name: "Cart Cannon damage +n%" },
    { option: 3, name: "STR +n" },
  ]);
});

test("loadLootItems_ShouldGiveEachItemItsOwnName_WhenCalled", () => {
  const items = loadLootItems(loadDatabase());
  assert.deepEqual(items.slice(0, 2).map(({ id }) => id), [1, 2]);
  assert.equal(new Set(items.map(({ name }) => name.toLowerCase())).size, items.length);
});

test("parseLootSettings_ShouldReadWhatLootSettingsTextWrote_WhenGivenEverySetting", () => {
  assert.equal(lootSettingsText(FULL), TEXT);
  assert.deepEqual(parseLootSettings(TEXT), FULL);
  assert.equal(lootSettingsText(EMPTY), "");
});

test("lootFilterName_ShouldRefuse_WhenTheNameIsTakenOrDoesNotFitTheGame", () => {
  const own = { id: 1, name: "Endgame", isDefault: true, settings: "", characters: [] };
  assert.deepEqual(lootFilterName(" Leveling ", [own]), { name: "Leveling" });
  assert.match(lootFilterName("endgame", [own]) as string, /already have/);
  assert.deepEqual(lootFilterName("endgame", [own], own), { name: "endgame" });
  for (const name of ["", "a:b", "^ff0000", "x".repeat(25), undefined]) {
    assert.match(lootFilterName(name, []) as string, /Names are/);
  }
});

test("lootSettingsChange_ShouldSetTheGear_WhenGivenTheGearForm", () => {
  const form = { do: "gear", "keep-Gear": "3", "rest-Gear": "0", "keep-Charm": "9", "rest-Charm": "2",
    "keep-Masterwork": "0", "rest-Masterwork": "0", "keep-Other": "1", "rest-Other": "1", uniques: "1", clicked: "1" };
  assert.deepEqual(change(EMPTY, form), { ...EMPTY, gear: FULL.gear, uniques: true, clicked: true });
  assert.match(change(EMPTY, { ...form, "keep-Gear": "5" }) as string, /isn't valid/);
  assert.match(change(EMPTY, { ...form, "rest-Other": undefined }) as string, /isn't valid/);
});

test("lootSettingsChange_ShouldAddReplaceAndRemoveBonuses_WhenGivenTheKeepListsForms", () => {
  const undead = change(FULL,
    { do: "keep", bonus: " atk +n% against undead monster (damage against a race) ", least: "5" });
  assert.deepEqual((undead as LootSettings).keepList, [...FULL.keepList, { option: 98, least: 5 }]);
  const lower = change(FULL, { do: "keep", bonus: "Cart Cannon damage +n%", least: "0" });
  assert.deepEqual((lower as LootSettings).keepList, [{ option: 466, least: 0 }, { option: 3, least: 0 }]);
  const less = change(FULL, { do: "unkeep", option: "466" });
  assert.deepEqual((less as LootSettings).keepList, [{ option: 3, least: 0 }]);
});

test("lootSettingsChange_ShouldAddReplaceAndRemoveItems_WhenGivenTheItemForms", () => {
  const hidden = change(FULL, { do: "item", item: "jellopy", does: "1", keep: "50" });
  assert.deepEqual((hidden as LootSettings).items[1], { id: 909, does: 1, keep: 50 });
  // Picking all of it up has nothing to keep first.
  const added = change(EMPTY, { do: "item", item: "Jellopy", does: "0", keep: "50" });
  assert.deepEqual((added as LootSettings).items, [{ id: 909, does: 0, keep: 0 }]);
  const less = change(FULL, { do: "unitem", id: "1" });
  assert.deepEqual((less as LootSettings).items, FULL.items.slice(1));
});

test("lootSettingsChange_ShouldRefuse_WhenGivenAnUnknownNameABadNumberOrAFullList", () => {
  const list = (length: number) => Array.from({ length }, (_, i) => i + 1000);
  const keep = { do: "keep", bonus: "STR +n", least: "0" };
  assert.match(change(EMPTY, { ...keep, bonus: "Cart" }) as string, /Pick a bonus/);
  for (const least of ["-1", "32768"]) assert.match(change(EMPTY, { ...keep, least }) as string, /whole numbers/);
  const bonuses = list(MAX_LOOT_KEEP).map((option) => ({ option, least: 0 }));
  assert.match(change({ ...EMPTY, keepList: bonuses }, keep) as string, /at most 20/);

  const item = { do: "item", item: "Jellopy", does: "2", keep: "0" };
  assert.match(change(EMPTY, { ...item, item: "Bronze Key" }) as string, /Pick an item/);
  assert.match(change(EMPTY, { ...item, item: "Health Potion" }) as string, /Shops don't buy Health Potion/);
  assert.match(change(EMPTY, { ...item, does: "3" }) as string, /isn't valid/);
  assert.match(change(EMPTY, { ...item, keep: "30001" }) as string, /from 0 to 30,000/);
  const items = list(MAX_LOOT_ITEMS).map((id) => ({ id, does: 1, keep: 0 }));
  assert.match(change({ ...EMPTY, items }, item) as string, /at most 50/);
  assert.match(change(EMPTY, { do: "move" }) as string, /isn't valid/);
});
