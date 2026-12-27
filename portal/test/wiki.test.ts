import assert from "node:assert/strict";
import { test } from "node:test";
import { loadDatabase } from "../src/database.ts";
import { loadGarden } from "../src/garden.ts";
import { loadGuides, renderMarkdown } from "../src/guides.ts";
import { loadJournal } from "../src/journal.ts";
import { loadObtainable } from "../src/obtainable.ts";
import { loadUniques } from "../src/uniques.ts";
import { branchTables, gardenTables, loadWiki, parseWiki, synergyTables } from "../src/wiki.ts";

const GARDEN = loadGarden(), DATABASE = loadDatabase(), { bestiary: BESTIARY } = loadJournal();
const UNIQUES = loadUniques(), OBTAINABLE = loadObtainable();
const PAGES = loadWiki(GARDEN, DATABASE, BESTIARY, UNIQUES, OBTAINABLE), TABLES = gardenTables(GARDEN, DATABASE);
const page = PAGES.find(({ slug }) => slug === "garden")!;
const named = (name: string) => GARDEN.plants.find((plant) => plant.name === name)!;

test("renderMarkdown_ShouldHideTheText_WhenGivenASpoiler", () => {
  assert.equal(renderMarkdown("It's >!Cooking!<."), "<p>It's <label class=\"spoiler\"><input type=\"checkbox\" "
    + "aria-label=\"Show the spoiler\"><span>Cooking</span></label>.</p>");
});

test("renderMarkdown_ShouldBoxWhatIsBetweenTheMarks_WhenGivenASpoilerBoxOrAFold", () => {
  assert.equal(renderMarkdown("Before.\n\n:::spoiler The *answer*\nOne.\n\n- Two.\n:::\n\n:::fold More\nThree.\n:::"),
    '<p>Before.</p>\n<div class="spoiler-box"><label><input type="checkbox"> Spoiler: The *answer*</label><div><p>One.</p>\n'
    + "<ul><li>Two.</li></ul></div></div>\n<details><summary>More</summary><p>Three.</p></details>");
});

test("renderMarkdown_ShouldBuildListsTablesAndPictures_WhenGivenTheirMarkdown", () => {
  assert.equal(renderMarkdown("1. One\n2. Two"), "<ol><li>One</li><li>Two</li></ol>");
  assert.equal(renderMarkdown("| A | B |\n| --- | --- |\n| 1 | **2** |"), '<div class="wide"><table class="data"><thead><tr>'
    + "<th>A</th><th>B</th></tr></thead><tbody><tr><td>1</td><td><strong>2</strong></td></tr></tbody></table></div>");
  assert.equal(renderMarkdown("![Fennel](/img/wiki/fennel.webp)"),
    '<figure><img src="/img/wiki/fennel.webp" alt="" loading="lazy"><figcaption>Fennel</figcaption></figure>');
});

test("parseWiki_ShouldThrow_WhenGivenNoDateOrAnUnknownTable", () => {
  assert.throws(() => parseWiki("bad", "# Bad\n\nText.", {}), /needs an "Updated/);
  assert.throws(() => parseWiki("bad", "# Bad\nUpdated: 2026-12-24\nKind: gear\n\n{{nothing}}", {}), /doesn't exist: nothing/);
});

test("loadWiki_ShouldLeaveNoMarkdownInTheHtml_WhenCalled", () => {
  const left = /\*|&gt;!|!&lt;|:::|\{\{|\]\(|>\s*(#|\d+\. |- |\|)|undefined/;
  for (const { slug, html } of PAGES) assert.equal(left.exec(html)?.[0], undefined, slug);
});

test("loadWiki_ShouldLinkOnlyToPagesThatExist_WhenCalled", () => {
  const guides = new Set(loadGuides().map(({ slug }) => slug));
  for (const { slug, html, summary } of PAGES) {
    assert.doesNotMatch(summary, /<a /, slug);    // the Wiki page shows it inside a link
    for (const [, section, id] of html.matchAll(/href="\/(guide|wiki|database\/items|database\/maps)\/([^"#]+)/g)) {
      const known = section === "guide" ? guides.has(id) : section === "wiki" ? PAGES.some((p) => p.slug === id)
        : section === "database/items" ? DATABASE.item.has(Number(id)) : DATABASE.place.has(id);
      assert.ok(known, `${slug}: /${section}/${id}`);
    }
  }
});

test("gardenTables_ShouldHideEveryAnswer_WhenCalled", () => {
  const open = (text: string) => text.replace(/>!.+?!</g, "").replace(/:::spoiler [\s\S]+?^:::$/gm, "");
  const crosses = GARDEN.plants.filter(({ from }) => typeof from !== "string").map(({ name }) => name);
  for (const name of crosses) assert.ok(!open(TABLES.likes + TABLES.crosses).includes(name), name);
  for (const { name, spot } of GARDEN.plants) if (spot) assert.ok(!open(TABLES.wild).includes(`${spot[1]}, ${spot[2]}`), name);
  const likes = TABLES.likes.split("\n").filter((row) => /^\| .+\d+\)/.test(row));
  assert.equal(likes.length, GARDEN.plants.length);
  for (const row of likes) assert.match(row, /( \| >![^|]+!<){3} \|$/);
});

test("gardenTables_ShouldGiveEachParentANeighborItLikes_WhenGivenTheCrosses", () => {
  const rows = TABLES.crosses.split("\n").slice(2).map((row) => [...row.matchAll(/>!(.+?)!</g)].map(([, text]) => text));
  assert.equal(rows.length, 14);
  for (const [cross, parents, ...helpers] of rows) {
    const [first, second] = parents.split(" and ").map(named);
    assert.deepEqual(named(cross).from, [first.id, second.id]);
    helpers.forEach((helper, i) => assert.equal(named(/^\w+/.exec(helper)![0]).trade, [first, second][i].likes[0], cross));
  }
});

test("gardenTables_ShouldPairEveryPlantThatCanBe_WhenCalled", () => {
  const listed = `${TABLES.pairs} ${TABLES.alone}`;
  for (const plant of GARDEN.plants) {
    const mate = GARDEN.plants.some(({ trade, likes }) => trade === plant.likes[0] && likes[0] === plant.trade);
    assert.equal(listed.includes(plant.name), mate, plant.name);
  }
});

test("branchTables_ShouldListEachPoolsNamesByLevel_WhenGivenTheBestiary", () => {
  const { branchDrops, branchMobs, branchMvps } = branchTables(BESTIARY, DATABASE);
  assert.match(branchDrops, /\| \[Elite Dead Branch\]\(\/database\/items\/60743\) \| Any elite \| 5% \| an elite within 15 levels of yours \|/);
  for (const [text, branch] of [[branchMobs, "normal"], [branchMvps, "mvp"]]) {
    const listed = text.split("\n").slice(2).flatMap((row) => {
      const [, from, to] = /^\| (\d+)–(\d+) \|/.exec(row)!.map(Number);
      const names = [...row.matchAll(/\[([^\]]+)\]\(\/database\/monsters\/(\d+)\)/g)].map(([, name, id]) => {
        const { level } = DATABASE.monster.get(Number(id))!;
        assert.ok(level >= from && level <= to, `${name} in ${from} to ${to}`);
        return name;
      });
      assert.equal(new Set(names).size, names.length);
      return names;
    });
    const pool = BESTIARY.monsters.filter((monster) => monster.branch === branch);
    assert.deepEqual(new Set(listed), new Set(pool.map(({ id }) => DATABASE.monster.get(id)!.name)));
  }
});

test("gardenPage_ShouldSolveGoodNeighbors_WhenGivenTheQuestsFourPlants", () => {
  const [, top, bottom] = /<th>Left<\/th>.+?<tr>(.+?)<\/tr><tr>(.+?)<\/tr>/.exec(page.html)!;
  const [a, b, c, d] = [...`${top}${bottom}`.matchAll(/<td>(\w+)<\/td>/g)].map(([, name]) => named(name));
  for (const [plant, ...beside] of [[a, b, c], [b, a, d], [c, a, d], [d, b, c]]) {
    assert.ok(beside.some(({ trade }) => trade === plant.likes[0]), plant.name);
  }
});

test("gardenPage_ShouldPairStartersThatLikeEachOther_WhenCalled", () => {
  const text = page.html.replace(/\s+/g, " ").split("alone have four pairs: ")[1].split(".")[0];
  const pairs = text.split(/, (?:and )?/).map((pair) => pair.split(" and ").map(named));
  assert.equal(pairs.length, 4);
  for (const [a, b] of pairs) {
    assert.deepEqual([a.from, b.from, a.likes[0], b.likes[0]], ["Fennel", "Fennel", b.trade, a.trade], a.name);
  }
});

test("synergyTables_ShouldGiveEveryPairOnceAndEachNewUniquesMonster_WhenGivenTheUniques", () => {
  const { synergies, wearerCounts, connectingUniques } = synergyTables(UNIQUES, DATABASE, () => false);
  const rows = synergies.split("\n").slice(2);
  assert.equal(rows.flatMap((row) => row.split(" | ")[2].split(", [")).length, UNIQUES.synergies.length);
  assert.match(synergies, /\| \[Smoldering Pipe\]\(\/database\/items\/61031\) \| Fire Bolt.* \|.*\[Twinspark Rod\]/);
  assert.match(synergies, /\[Gravewarden's Vigil\]\([^)]+\) \(the full set\)/);
  assert.equal(wearerCounts.split("\n").length - 2, UNIQUES.wearers.length);
  const worn = UNIQUES.uniques.filter(({ wearers, tier }) => tier === 1 && (wearers?.includes("Monk") ?? true)).length;
  assert.ok(wearerCounts.includes(`| Monk | [${worn}](/uniques?tier=1&wearer=Monk) |`));
  assert.match(connectingUniques, /\[Hymnal Locket\]\([^)]+\) \| Enables Heal Lv 3; [^|]*VIT \+2 \| \[Shrineback\]\([^)]+\) in .+, 1\.4% \|/);
});

test("loadWiki_ShouldKeepEveryPairInASpoiler_WhenGivenTheSynergiesPage", () => {
  const { sections } = PAGES.find(({ slug }) => slug === "synergies")!;
  const open = sections.map((section) => section.open).join(" "), hidden = sections.map((section) => section.hidden).join(" ");
  assert.ok(hidden.includes("Twinspark Rod"));
  assert.ok(!open.includes("Twinspark Rod"));
});
