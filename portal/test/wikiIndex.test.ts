import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { loadActs } from "../src/acts.ts";
import { loadAdventures } from "../src/adventures.ts";
import { loadDatabase } from "../src/database.ts";
import { loadGarden } from "../src/garden.ts";
import { loadGuides } from "../src/guides.ts";
import { loadJournal } from "../src/journal.ts";
import { loadObtainable } from "../src/obtainable.ts";
import { loadRelics } from "../src/relics.ts";
import { loadUniques } from "../src/uniques.ts";
import { loadWiki, parseWiki, WIKI_KINDS } from "../src/wiki.ts";
import { indexWiki, searchWiki, type WikiPick } from "../src/wikiIndex.ts";

const DATABASE = loadDatabase(), ACTS = loadActs(), GUIDES = loadGuides();
const { bestiary: BESTIARY } = loadJournal();
const PAGES = loadWiki(loadGarden(), DATABASE, BESTIARY, loadUniques(), loadObtainable());
const INDEX = indexWiki(PAGES, GUIDES, DATABASE, ACTS, BESTIARY);

/** A page of the Sinkmire's with a spoiler of each sort, and what the Wiki makes of it. */
const PAGE = parseWiki("sinkmire", ["# The Sinkmire", "Updated: 2026-12-26", "Maps: a3_fild07", "Also: marsh", "",
  "All about the mud.", "", "## Six Good Frogs", "", "Go to [the Hag](/database/monsters/31737). It's >!the zebra!<.", "",
  ":::spoiler The frogs", "## Where they sit", "", "| At | |", "| --- | --- |", "| 12, 34 | [Frog](/database/items/909) |", "",
  "By the unicorn.", ":::", "", "## Six Good Frogs", "", "Again."].join("\n"), {});
const MADE = indexWiki([PAGE], GUIDES, DATABASE, ACTS, BESTIARY);
const search = (text: string, pick: Partial<WikiPick> = {}, index = MADE) =>
  searchWiki(index, { act: null, kind: null, search: text, ...pick });

test("parseWiki_ShouldKeepHeadingsInSpoilersOutOfTheSections_WhenGivenAPage", () => {
  assert.deepEqual(PAGE.sections.map(({ id }) => id), ["", "six-good-frogs", "six-good-frogs-2"]);
  assert.match(PAGE.html, /<h2 id="six-good-frogs-2">Six Good Frogs<\/h2>/);
  assert.match(PAGE.html, /<h2>Where they sit<\/h2>/);
});

test("parseWiki_ShouldKeepOpenAndHiddenTextApart_WhenGivenSpoilers", () => {
  const [, { open, hidden, links }] = PAGE.sections;
  assert.match(open, /It's \. .*Spoiler: The frogs/);
  assert.doesNotMatch(open, /zebra|unicorn|12, 34|Where they sit/);
  for (const word of ["zebra", "unicorn", "12, 34", "Where they sit"]) assert.ok(hidden.includes(word), word);
  assert.deepEqual(links, ["/database/monsters/31737"]);
});

test("parseWiki_ShouldThrow_WhenGivenNoKindItKnows", () => {
  assert.throws(() => parseWiki("bad", "# Bad\nUpdated: 2026-12-26\nKind: mud\n\nText.", {}), /"Kind:" line/);
});

test("parseWiki_ShouldThrow_WhenAHeadingOrTheFirstParagraphHasASpoiler", () => {
  for (const text of ["It's >!Bob!<.", "Text.\n\n## Meet >!Alice!<"]) {
    assert.throws(() => parseWiki("bad", `# Bad\nUpdated: 2026-12-26\nKind: gear\n\n${text}`, {}), /a spoiler in its/);
  }
});

test("indexWiki_ShouldGiveEveryMapOfTheActsOnePage_WhenCalled", () => {
  const maps = DATABASE.acts.flatMap(({ areas }) => areas.map(([map]) => map))
    .filter((map) => DATABASE.place.get(map)?.monsters.length);
  assert.deepEqual(INDEX.pages.flatMap((page) => page.maps).toSorted(), maps.toSorted());
  assert.equal(new Set(INDEX.pages.map(({ slug }) => slug)).size, INDEX.pages.length);
});

test("indexWiki_ShouldPutTheFloorsOfADungeonOnOnePage_WhenGivenMapsWithoutAPage", () => {
  const maps = (title: string) => INDEX.pages.find((page) => page.title === title)?.maps;
  assert.deepEqual(maps("Moonlit Hollows"), ["a1_dun01", "a1_dun02", "a1_dun03", "a1_dun04"]);
  assert.deepEqual(maps("Sun King's Descent"), ["a2_dun01", "a2_dun02", "a2_dun03", "a2_dun04"]);
});

test("indexWiki_ShouldPointQuestsAndBossesToTheirSections_WhenTheyHaveOne", () => {
  const href = (title: string) => INDEX.entries.find((entry) => entry.title === title)?.href;
  assert.equal(href("Ring Them Again"), "/wiki/temple#ring-them-again");
  assert.equal(href("Font Devourer"), "/wiki/temple#the-font-devourer");
  assert.equal(href("The Lodgers: Three Complaints"), "/wiki/garden#part-2-three-complaints");
  assert.equal(href("Dead to Rights: Three Complaints"), "/wiki/grove#part-1-three-complaints"); // another story's part by that name
  assert.equal(href("Six Full Cups"), "/wiki/restless-hall#facts");
});

test("indexWiki_ShouldKeepToTheNameAndTheAct_WhenAHeadingOnlyLooksLikeAQuest", () => {
  const page = parseWiki("sinkmire", ["# The Sinkmire", "Updated: 2026-12-26", "Maps: a3_fild07", "", "Mud.", "",
    "## A Better Antivenom", "", "## Wanted: Elites"].join("\n"), {});
  const { quests } = indexWiki([page], GUIDES, DATABASE, ACTS, BESTIARY);
  const written = ACTS.acts.flatMap(({ act, quests: all }) => all.filter(({ id }) => quests.has(id)).map(({ title }) => [act, title]));
  assert.deepEqual(written, [[3, "Wanted: Elites"], [3, "A Better Antivenom"]]);
});

test("indexWiki_ShouldNotTakeABossForAPartOfAStory_WhenTheyShareAName", () => {
  const page = parseWiki("farm", ["# Fallowfield Farms", "Updated: 2026-12-26", "Maps: a1_fild05", "", "A Bad Season.", "",
    "## Furrow"].join("\n"), {});
  const { entries } = indexWiki([page], GUIDES, DATABASE, ACTS, BESTIARY);
  assert.deepEqual(entries.filter(({ written }) => written).map(({ title }) => title), ["Fallowfield Farms", "Furrow"]);
});

test("indexWiki_ShouldListMiniBossesAsBosses_WhenTheBestiaryCallsThemRare", () => {
  const farm = INDEX.facts.get(INDEX.pages.find(({ slug }) => slug === "farm")!)!;
  assert.deepEqual(farm.bosses.map(({ monster }) => monster.name).toSorted(), ["Furrow", "Rook"]);
  assert.ok(farm.bosses.every(({ respawn }) => respawn));
});

test("indexWiki_ShouldListWhereOpenTextLinks_WhenAPageLinksToTheDatabase", () => {
  assert.deepEqual(MADE.mentions.get("/database/monsters/31737"),
    [{ title: "The Sinkmire: Six Good Frogs", href: "/wiki/sinkmire#six-good-frogs" }]);
  assert.equal(MADE.mentions.get("/database/items/909"), undefined);
  assert.deepEqual(MADE.mentions.get("/database/maps/a3_fild07"), [{ title: "The Sinkmire", href: "/wiki/sinkmire" }]);
});

test("searchWiki_ShouldListTheTitleFirst_WhenGivenAName", () => {
  for (const { title } of INDEX.entries) {
    const [first] = search(title, {}, INDEX);
    assert.equal(first?.entry.title.toLowerCase().replace(/^the /, ""), title.toLowerCase().replace(/^the /, ""), title);
  }
});

test("searchWiki_ShouldFindAMapsPage_WhenGivenTheNameOfOneOfItsFloors", () => {
  for (const { page, name } of [...INDEX.facts].flatMap(([page, { places }]) => places.map(({ name }) => ({ page, name })))) {
    assert.ok(search(name, { kind: "map" }, INDEX).some(({ entry }) => entry.title === page.title), name);
  }
});

test("searchWiki_ShouldSayItsInASpoilerWithoutQuotingIt_WhenOnlyASpoilerHasTheWords", () => {
  for (const words of ["zebra", "unicorn", "12, 34"]) {
    const [found, ...more] = search(words);
    assert.deepEqual([found.entry.href, found.spoiler, more], ["/wiki/sinkmire#six-good-frogs", true, []], words);
    assert.doesNotMatch(`${found.entry.title} ${found.entry.note}`, new RegExp(words));
  }
});

test("searchWiki_ShouldFindOtherNamesAndKeepToThePick_WhenGivenBoth", () => {
  assert.equal(search("marsh")[0].entry.href, "/wiki/sinkmire");
  assert.deepEqual(search("marsh", { act: 1 }), []);
  assert.deepEqual(search("marsh", { kind: "boss" }), []);
  assert.deepEqual(search("marsh nowhere"), []);
  assert.deepEqual(search("  "), []);
});

test("indexWiki_ShouldNotGiveAnswersAway_WhenAnythingShowsBeforeAClick", () => {
  for (const page of PAGES) {
    const hidden = page.sections.map((section) => section.hidden).join(" ");
    const shown = page.sections.map((section) => section.open).join(" ");
    for (const [spot] of hidden.matchAll(/\d+, \d+/g))
      assert.doesNotMatch(shown, new RegExp(`(?<!\\d)${spot}(?!\\d)`), page.slug);
  }
});

// What the Wiki doesn't cover yet. Whoever writes a page takes its names off the list, and nothing new gets on it.
test("wiki_ShouldHaveEverythingThatIsntOnTheListOfWhatsToCome_WhenCalled", () => {
  const written = (kind: keyof typeof WIKI_KINDS) => INDEX.entries.filter((entry) => entry.kind === kind);
  const named = (names: string[]) => names.map((title) =>
    ({ title, written: PAGES.some((page) => page.sections.some((section) => section.title.includes(title))
      || page.title.includes(title.replace(/^The /, ""))) }));
  const all = { maps: written("map"), quests: written("quest"), bosses: written("boss"),
    ventures: named(loadAdventures().ventures.map(({ name }) => name)),
    instances: named(loadRelics().map(({ instance }) => instance)),
    // A map's guide goes with its page.
    guides: GUIDES.filter(({ slug }) => !INDEX.pages.some((page) => page.kind === "map" && page.slug === slug))
      .map(({ slug, title }) => ({ title, written: PAGES.some((page) => page.slug === slug) })) };
  const missing = Object.fromEntries(Object.entries(all).map(([kind, entries]) =>
    [kind, [...new Set(entries.filter((entry) => !entry.written).map(({ title }) => title))].toSorted()]));
  assert.deepEqual(missing, JSON.parse(readFileSync(new URL("./wikiMissing.json", import.meta.url), "utf8")));
});
