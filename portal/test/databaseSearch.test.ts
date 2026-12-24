import assert from "node:assert/strict";
import { test } from "node:test";
import { loadCrafting } from "../src/crafting.ts";
import { loadDatabase } from "../src/database.ts";
import { databasePick, FILTERS, pickAddress, picksAny, searchDatabase } from "../src/databaseSearch.ts";
import { DATABASE_RESULTS, databasePage } from "../src/databaseViews.ts";
import { loadObtainable, SHOWN } from "../src/obtainable.ts";
import { loadUniques } from "../src/uniques.ts";

const DATABASE = loadDatabase();
const OBTAINABLE = loadObtainable();
const ORIGINALS = new Map(loadCrafting().originals);

const pick = (address: string) => {
  const query = new URLSearchParams(address);
  return databasePick((name) => query.get(name) ?? undefined);
};
const search = (address: string) =>
  searchDatabase(DATABASE, pick(address), (kind, id) => OBTAINABLE.isHidden(kind, id), ORIGINALS);
const names = (address: string) => search(address).items!.map(({ name }) => name);

test("searchDatabase_ShouldFindOnlyCardsForTheSlot_WhenFilteringAnEffect", () => {
  const found = search("in=effects&q=ranged+physical+damage&type=card&slot=accessory");
  assert.ok(found.items!.length);
  for (const item of found.items!) {
    assert.equal(item.type, "Card");
    assert.ok(item.locations!.some((place) => place.endsWith("Accessory")), item.name);
    assert.match(found.lines!.get(item.id)!.join(), /ranged physical damage/i);
  }
  const weapon = names("in=effects&q=ranged+physical+damage&type=card&slot=weapon");
  assert.ok(weapon.includes("Archer Skeleton Card") && !names("type=card&slot=armor").includes("Archer Skeleton Card"));
});

test("searchDatabase_ShouldListAUniqueOnce_WhenItHasCopiesWithMoreSlots", () => {
  assert.equal(names("q=aegis+of+echoes").length, 1);
  assert.ok(names("q=webwood+weaver").includes("Foil Webwood Weaver Card"));
});

test("searchDatabase_ShouldFindEveryUniqueAndMythic_WhenFilteringForThem", () => {
  const found = new Set(search("type=unique").items!.map(({ id }) => id));
  const wanted = loadUniques().uniques.map(({ id }) => id).filter((id) => !OBTAINABLE.isHidden("items", id));
  assert.deepEqual(wanted.filter((id) => !found.has(id)), []);
  const mythic = searchDatabase(DATABASE, pick("type=unique&q=last+rite"), () => false, ORIGINALS);  // not given out yet
  assert.deepEqual(mythic.items!.map(({ name }) => name), ["Last Rite"]);
});

test("searchDatabase_ShouldPutEveryItemInAType_WhenPlayersCanGetIt", () => {
  const found = new Set(FILTERS.items[0].choices.flatMap(({ value }) =>
    search(`type=${value}`).items!.map(({ id }) => id)));
  const missing = search("to=999").items!.filter(({ id }) => !found.has(id)).map(({ name, type }) => `${name} (${type})`);
  assert.deepEqual(missing, []);
});

test("searchDatabase_ShouldFindEachMonsterOnce_WhenGoingThroughAFilter", () => {
  const all = search("kind=monsters&to=999").monsters!.map(({ id }) => id).sort();
  for (const { name, choices } of FILTERS.monsters.slice(1)) {
    const found = choices.flatMap(({ value }) => search(`kind=monsters&${name}=${value}`).monsters!.map(({ id }) => id));
    assert.deepEqual(found.sort(), all, name);
  }
});

test("searchDatabase_ShouldKeepTheLevelRange_WhenGivenOne", () => {
  const { monsters } = search("kind=monsters&from=50&to=60&rank=boss");
  assert.ok(monsters!.length);
  assert.ok(monsters!.every(({ level, kind }) => level >= 50 && level <= 60 && kind !== "normal"));
});

test("databasePage_ShouldShowThePagesResultsAndItsNeighbors_WhenThereAreMoreThanOnePageHolds", async () => {
  const found = search("kind=monsters&rank=boss");
  const ids = found.monsters!.map(({ id }) => id);
  const last = Math.ceil(ids.length / DATABASE_RESULTS);
  assert.ok(last > 2);
  const shown = async (page: number) => {
    const body = String(await databasePage(DATABASE, pick(`kind=monsters&rank=boss&page=${page}`), found, () => SHOWN));
    return { ids: [...body.matchAll(/href="\/database\/monsters\/(\d+)"/g)].map((match) => Number(match[1])),
      links: [...body.matchAll(/href="([^"]*)">(Previous|Next)</g)].map(([, href, name]) =>
        `${name} ${href.replaceAll("&amp;", "&")}`) };
  };
  assert.deepEqual(await shown(1), { ids: ids.slice(0, DATABASE_RESULTS),
    links: ["Next /database?kind=monsters&rank=boss&page=2"] });
  assert.deepEqual(await shown(2), { ids: ids.slice(DATABASE_RESULTS, 2 * DATABASE_RESULTS),
    links: ["Previous /database?kind=monsters&rank=boss", "Next /database?kind=monsters&rank=boss&page=3"] });
  const end = { ids: ids.slice((last - 1) * DATABASE_RESULTS),
    links: [`Previous /database?kind=monsters&rank=boss&page=${last - 1}`] };
  assert.deepEqual(await shown(last), end);
  assert.deepEqual(await shown(last + 5), end);
});

test("databasePick_ShouldIgnoreWhatItDoesNotKnow_WhenGivenAnotherValue", () => {
  const asked = pick("kind=pets&type=sword&slot=&from=-1&to=x&page=0");
  assert.equal(asked.kind, "items");
  assert.equal(asked.page, 1);
  assert.equal(picksAny(asked), false);
});

test("pickAddress_ShouldGiveTheSamePickBack_WhenRead", () => {
  const asked = pick("kind=items&q=max+hp&in=effects&type=card&slot=armor&from=1&to=50&page=3");
  assert.deepEqual(pick(pickAddress(asked, 3).split("?")[1]), asked);
});
