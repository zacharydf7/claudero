import assert from "node:assert/strict";
import { test } from "node:test";
import { indexDatabase, loadDatabase } from "../src/database.ts";
import { type AffixFamily, loadCrafting } from "../src/crafting.ts";
import { findLootBonuses, findLootItems, loadLootItems, lootFilterName, type LootKeepGroup, type LootSettings,
  lootSettingsChange, lootSettingsText, MAX_LOOT_ITEMS, MAX_LOOT_KEEP, parseLootSettings } from "../src/lootFilter.ts";
import { lootKeepGroups } from "../src/lootFilterViews.ts";

const DATABASE = indexDatabase({ items: [], monsters: [], maps: [], mapNames: {}, acts: [], bandRifts: [],
  riftWeekly: 10, options: { 1: "MaxHP +%d", 2: "MaxHP +%d%%", 3: "STR +%d", 4: "AGI +%d", 7: "ASPD +%d%%",
    50: "ATK +%d%% against  Earth monster", 55: "ATK +%d%% against Undead monster",
    97: "ATK +%d%% against Formless monster", 98: "ATK +%d%% against Undead monster",
    466: "Cart Cannon damage +%d%%", 467: "Cart Cannon fixed cast time -%d%%", 468: "Bash damage +%d%%" } });
const family = (name: string, options: number[], skill = false): AffixFamily =>
  ({ name, options, weights: [], ranges: [], exclusive: false, skill });
const BONUSES = lootKeepGroups(DATABASE, [family("STR, AGI", [3, 4]), family("Max HP", [1]),
  family("Max HP (+n%)", [2]), family("Attack speed (+n%)", [7]), family("Damage against a race (+n%)", [97, 98]),
  family("Damage against an element (+n%)", [50, 55]), family("Skill damage (+n%)", [466, 468], true),
  family("Skill fixed cast time (-n%)", [467], true)]);
/** Each group's name and the names of its bonuses. */
const outline = (groups: LootKeepGroup[]) => groups.map(({ name, choices }) => [name, ...choices.map((c) => c.name)]);
const ITEMS = [{ id: 1, name: "All monster materials", sells: true },
  { id: 2, name: "All other consumables", sells: true }, { id: 909, name: "Jellopy", sells: true },
  { id: 512, name: "Apple", sells: true }, { id: 5019, name: "Pineapple", sells: true },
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

test("lootKeepGroups_ShouldPutSingleBonusesFirstAndSkillsLast_WhenGivenFamilies", () => {
  assert.deepEqual(outline(BONUSES), [
    ["General", "Max HP", "Max HP %", "Attack speed"],
    ["Stats", "STR", "AGI"],
    ["Damage against a race", "Damage against a race: Formless", "Damage against a race: Undead"],
    ["Damage against an element", "Damage against an element: Earth", "Damage against an element: Undead"],
    ["Bash", "Bash damage"],
    ["Cart Cannon", "Cart Cannon damage", "Cart Cannon fixed cast time"],
  ]);
  assert.deepEqual(BONUSES.at(-1)!.choices.map(({ option, label }) => [option, label]),
    [[466, "Damage"], [467, "Fixed cast time"]]);
});

test("lootKeepGroups_ShouldGiveEachBonusItsOwnName_WhenGivenTheGamesFamilies", () => {
  const { families } = loadCrafting();
  const groups = lootKeepGroups(loadDatabase(), families);
  const choices = groups.flatMap((group) => group.choices);
  assert.equal(choices.length, families.flatMap(({ options }) => options).length);
  assert.equal(new Set(choices.map(({ name }) => name)).size, choices.length);
  // A skill bonus worded in a way lootKeepGroups doesn't know would be here instead of with its skill.
  const skills = families.filter(({ skill }) => skill).flatMap(({ options }) => options);
  assert.deepEqual(groups[0].choices.filter(({ option }) => skills.includes(option)), []);
});

test("findLootBonuses_ShouldMatchEveryWordInAnyOrder_WhenGivenASearch", () => {
  assert.deepEqual(outline(findLootBonuses(BONUSES, " cannon CART ")),
    [["Cart Cannon", "Cart Cannon damage", "Cart Cannon fixed cast time"]]);
  assert.deepEqual(outline(findLootBonuses(BONUSES, "undead")), [
    ["Damage against a race", "Damage against a race: Undead"],
    ["Damage against an element", "Damage against an element: Undead"]]);
  // The game's own word for a bonus finds it too.
  assert.deepEqual(outline(findLootBonuses(BONUSES, "aspd")), [["General", "Attack speed"]]);
  assert.deepEqual(findLootBonuses(BONUSES, "zzz"), []);
  assert.deepEqual(findLootBonuses(BONUSES, " ").map(({ name }) => name),
    ["General", "Stats", "Damage against a race", "Damage against an element"]);
});

test("findLootItems_ShouldPutNamesThatStartWithTheSearchFirst_WhenGivenASearch", () => {
  const found = (query: string) => findLootItems([...ITEMS].reverse(), query).map(({ name }) => name);
  assert.deepEqual(found("apple"), ["Apple", "Pineapple"]);
  assert.deepEqual(found("potion health"), ["Health Potion"]);
  assert.deepEqual([found("monster"), found("")], [[], []]);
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

test("lootSettingsChange_ShouldAddChangeAndRemoveBonuses_WhenGivenTheKeepListsForm", () => {
  const keepList = (form: Record<string, unknown>) =>
    (change(FULL, { do: "keep", ...form }) as LootSettings).keepList;
  assert.deepEqual(keepList({ "least-466": "", "least-3": "5", add: "98" }),
    [{ option: 466, least: 0 }, { option: 3, least: 5 }, { option: 98, least: 0 }]);
  // A bonus the page didn't show stays as it is, and one on the list isn't added twice.
  assert.deepEqual(keepList({ add: "466" }), FULL.keepList);
  assert.deepEqual(keepList({ "least-466": "30", remove: "3" }), [{ option: 466, least: 30 }]);
});

test("lootSettingsChange_ShouldAddChangeAndRemoveItems_WhenGivenTheItemsForm", () => {
  const items = (settings: LootSettings, form: Record<string, unknown>) =>
    (change(settings, { do: "items", ...form }) as LootSettings).items;
  assert.deepEqual(items(EMPTY, { "does-1": "0", "keep-1": "0", add: "909", as: "2" }),
    [{ id: 909, does: 2, keep: 0 }]);
  assert.deepEqual(items(EMPTY, { "does-1": "1", "keep-1": "20", "does-2": "0", "keep-2": "0" }),
    [{ id: 1, does: 1, keep: 20 }]);
  // An item the page didn't show stays as it is, and one with a row isn't added twice.
  assert.deepEqual(items(FULL, { add: "909", as: "1" }), FULL.items);
  // Picking all of it up has nothing to keep first.
  assert.deepEqual(items(FULL, { "does-60010": "0", "keep-60010": "50", "does-1": "0", remove: "909" }),
    [{ id: 60010, does: 0, keep: 0 }]);
});

test("lootSettingsChange_ShouldLeaveSettingsAlone_WhenTheirItemsLeftTheListOrStoppedSelling", () => {
  const items = [{ id: 7001, does: 1, keep: 0 }, { id: 7002, does: 1, keep: 0 }, { id: 60010, does: 2, keep: 5 }];
  const old = { ...EMPTY, items };
  const form = { do: "items", "does-7001": "1", "keep-7001": "0", "does-7002": "1", "keep-7002": "0",
    "does-60010": "2", "keep-60010": "5" };
  assert.deepEqual((change(old, { ...form, remove: "7001" }) as LootSettings).items, items.slice(1));
  assert.deepEqual((change(old, { ...form, add: "909", as: "1" }) as LootSettings).items,
    [...items, { id: 909, does: 1, keep: 0 }]);
  assert.match(change(old, { ...form, "keep-7001": "3" }) as string, /isn't valid/);
});

test("lootSettingsChange_ShouldRefuse_WhenGivenAnUnknownIdABadNumberOrAFullList", () => {
  const list = (length: number) => Array.from({ length }, (_, i) => i + 1000);
  const keep = { do: "keep", add: "3" };
  assert.match(change(EMPTY, { ...keep, add: "5" }) as string, /isn't valid/);
  for (const least of ["-1", "32768"]) {
    assert.match(change(FULL, { do: "keep", "least-466": least }) as string, /whole numbers/);
  }
  const bonuses = list(MAX_LOOT_KEEP).map((option) => ({ option, least: 0 }));
  assert.match(change({ ...EMPTY, keepList: bonuses }, keep) as string, /at most 20/);

  const item = { do: "items", add: "909", as: "2" };
  assert.match(change(EMPTY, { ...item, add: "7000" }) as string, /isn't valid/);
  assert.match(change(EMPTY, { ...item, add: "60010" }) as string, /Shops don't buy Health Potion/);
  assert.match(change(EMPTY, { ...item, as: "3" }) as string, /isn't valid/);
  assert.match(change(FULL, { do: "items", "keep-1": "30001" }) as string, /from 0 to 30,000/);
  const many = list(MAX_LOOT_ITEMS).map((id) => ({ id, name: `Item ${id}`, sells: true }));
  assert.match(lootSettingsChange({ ...EMPTY, items: many.map(({ id }) => ({ id, does: 1, keep: 0 })) }, BONUSES,
    [...ITEMS, ...many], { ...item, "does-2": "0" }) as string, /at most 50/);
  assert.match(change(EMPTY, { do: "move" }) as string, /isn't valid/);
});
