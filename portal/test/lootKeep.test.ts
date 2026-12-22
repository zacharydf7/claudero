import assert from "node:assert/strict";
import { test } from "node:test";
import { lootKeepChoices } from "../src/accountViews.ts";
import type { AffixFamily } from "../src/crafting.ts";
import { indexDatabase } from "../src/database.ts";
import { currentLootKeep, lootKeepArg, lootKeepChange, lootKeepList, MAX_LOOT_KEEP } from "../src/lootKeep.ts";
import type { WebRequest } from "../src/store.ts";

const DATABASE = indexDatabase({ items: [], monsters: [], maps: [], mapNames: {}, acts: [], bandRifts: [], riftWeekly: 10,
  options: { 3: "STR +%d", 55: "ATK +%d%% against Undead monster", 98: "ATK +%d%% against Undead monster",
    466: "Cart Cannon damage +%d%%" } });
const family = (name: string, options: number[]): AffixFamily =>
  ({ name, options, weights: [], ranges: [], exclusive: false, skill: false });
const FAMILIES = [family("STR, AGI, VIT, INT, DEX, LUK", [3]), family("Damage against a race (+n%)", [98]),
  family("Damage against an element (+n%)", [55]), family("Skill damage (+n%)", [466])];
const CHOICES = lootKeepChoices(DATABASE, FAMILIES);
const LIST = [{ option: 3, least: 0 }, { option: 466, least: 20 }];
const request = (kind: WebRequest["kind"], arg: string, state: WebRequest["state"]): WebRequest =>
  ({ id: 1, charId: 150000, kind, arg, createdAt: new Date(0), state, message: "", doneAt: null });

test("lootKeepChoices_ShouldNameEachBonusWithNForItsValue_WhenGivenFamilies", () => {
  assert.deepEqual(CHOICES, [
    { option: 98, name: "ATK +n% against Undead monster (Damage against a race)" },
    { option: 55, name: "ATK +n% against Undead monster (Damage against an element)" },
    { option: 466, name: "Cart Cannon damage +n%" },
    { option: 3, name: "STR +n" },
  ]);
});

test("lootKeepList_ShouldEndAtTheFirstZeroOption_WhenGivenTheCharactersArrays", () => {
  const arrays = new Map([["LootKeepOpt", [466, 3, 0, 98]], ["LootKeepMin", [20]]]);
  assert.deepEqual(lootKeepList(arrays), [{ option: 466, least: 20 }, { option: 3, least: 0 }]);
  assert.deepEqual(lootKeepList(new Map()), []);
});

test("currentLootKeep_ShouldTakeTheNewestWaitingList_WhenARequestWaits", () => {
  const requests = [request("LootKeep", "466:20,98:5", "pending"), request("LootKeep", "3:0", "pending")];
  assert.deepEqual(currentLootKeep(LIST, requests), [{ option: 466, least: 20 }, { option: 98, least: 5 }]);
  assert.deepEqual(currentLootKeep(LIST, [request("LootKeep", "", "pending")]), []);
  assert.equal(currentLootKeep(LIST, [request("LootKeep", "3:0", "done"), request("StatUp", "0,1", "pending")]),
    LIST);
});

test("lootKeepArg_ShouldJoinOptionsAndLeasts_WhenGivenAList", () => {
  assert.equal(lootKeepArg(LIST), "3:0,466:20");
  assert.equal(lootKeepArg([]), "");
});

test("lootKeepChange_ShouldAddTheBonusOrChangeItsLeast_WhenGivenAdd", () => {
  assert.deepEqual(lootKeepChange(LIST, CHOICES, { do: "add", bonus: " atk +n% against undead monster (damage "
    + "against a race) ", least: "5" }), [...LIST, { option: 98, least: 5 }]);
  assert.deepEqual(lootKeepChange(LIST, CHOICES, { do: "add", bonus: "Cart Cannon damage +n%", least: "0" }),
    [{ option: 3, least: 0 }, { option: 466, least: 0 }]);
});

test("lootKeepChange_ShouldRefuse_WhenGivenAnUnknownBonusABadLeastOrAFullList", () => {
  assert.match(lootKeepChange(LIST, CHOICES, { do: "add", bonus: "Cart", least: "0" }) as string, /Pick a bonus/);
  assert.match(lootKeepChange(LIST, CHOICES, { do: "add", bonus: "STR +n", least: "32768" }) as string,
    /from 0 to 32,767/);
  assert.match(lootKeepChange(LIST, CHOICES, { do: "add", bonus: "STR +n", least: "-1" }) as string, /whole numbers/);
  const full = Array.from({ length: MAX_LOOT_KEEP }, (_, i) => ({ option: 1000 + i, least: 0 }));
  assert.match(lootKeepChange(full, CHOICES, { do: "add", bonus: "STR +n", least: "0" }) as string, /at most 20/);
});

test("lootKeepChange_ShouldTakeTheBonusOff_WhenGivenRemove", () => {
  assert.deepEqual(lootKeepChange(LIST, CHOICES, { do: "remove", option: "3" }), [{ option: 466, least: 20 }]);
  assert.match(lootKeepChange(LIST, CHOICES, { do: "remove", option: "98" }) as string, /isn't on the keep list/);
  assert.match(lootKeepChange(LIST, CHOICES, { do: "move" }) as string, /isn't valid/);
});
