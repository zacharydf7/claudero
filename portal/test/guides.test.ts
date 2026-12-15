import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { loadAdventures } from "../src/adventures.ts";
import { loadGuides, parseGuide, renderMarkdown } from "../src/guides.ts";
import { loadHall, MAX_LEVEL, STOREHOUSE } from "../src/hall.ts";
import { loadParagon, nodeText } from "../src/paragon.ts";

test("renderMarkdown_ShouldRenderHeadingsListsAndParagraphs_WhenGivenAGuide", () => {
  assert.equal(renderMarkdown("## Camp\n\nThe fire\nis warm.\n\n- **West:** the Kafra.\n- `@act`"),
    "<h2>Camp</h2>\n<p>The fire is warm.</p>\n"
      + "<ul><li><strong>West:</strong> the Kafra.</li><li><code>@act</code></li></ul>");
});

test("renderMarkdown_ShouldEscapeHtml_WhenGivenMarkup", () => {
  assert.equal(renderMarkdown("Use <b> & [the Database](/database)."),
    '<p>Use &lt;b&gt; &amp; <a href="/database">the Database</a>.</p>');
});

test("parseGuide_ShouldThrow_WhenGivenNoTitle", () => {
  assert.throws(() => parseGuide("bad", "No title here."), /must start with a "# Title" line/);
});

test("loadGuides_ShouldLoadEveryGuide_WhenCalled", () => {
  assert.deepEqual(loadGuides().map((guide) => guide.slug),
    ["getting-started", "loot", "crafting", "paragon", "guild-hall", "ventures", "waystones", "christmas"]);
});

// The Guide page shows each summary inside its guide's link, so a link in one would nest.
test("loadGuides_ShouldLeaveLinksOutOfTheSummaries_WhenCalled", () => {
  for (const guide of loadGuides()) assert.doesNotMatch(guide.summary, /<a /, guide.slug);
});

test("loadGuides_ShouldLeaveNoMarkdownInTheHtml_WhenCalled", () => {
  for (const guide of loadGuides()) assert.doesNotMatch(guide.html, />\s*(#|\d+\. )|(>|\s)(- |\* )|\*\*|`/, guide.slug);
});

test("hallGuide_ShouldMatchTheGamesHall_WhenGivenItsHallData", () => {
  const data = loadHall();
  const text = readFileSync(new URL("../src/guides/guild-hall.md", import.meta.url), "utf8").replace(/\s+/g, " ");
  const supplies = (n: number) => n.toLocaleString("en-US");
  assert.match(text, new RegExp(`Level 1 takes ${supplies(data.costs[0])} Supplies`));
  assert.match(text, new RegExp(`up to ${supplies(data.costs[MAX_LEVEL - 1])} for level ${MAX_LEVEL}`));
  const total = data.costs.reduce((sum, cost) => sum + cost, 0);
  assert.match(text, new RegExp(`about ${supplies(Math.round(total / 10000) * 10000)} to take one building`));
  const tabs = data.levels[STOREHOUSE].flatMap((level, i) => (level.some(([bonus]) => bonus === data.tabBonus)
    ? [i + 1] : []));
  assert.match(text, new RegExp(`storage tab at levels ${tabs.slice(0, -1).join(", ")} and ${tabs.at(-1)}\\.`));
  assert.match(text, /Every five trophies/);
  assert.equal(data.trophyStep, 5);
});

test("venturesGuide_ShouldListEveryActVentureAsTheGameDoes_WhenGivenItsAdventureData", () => {
  const text = readFileSync(new URL("../src/guides/ventures.md", import.meta.url), "utf8");
  const ventures = loadAdventures().ventures;
  for (const { name, act, levels, npc, place } of ventures) {
    const line = levels && `**${name}:** Act ${act}, levels ${levels[0]} to ${levels[1]}, from ${npc} in ${place}.`;
    if (line) assert.ok(text.includes(line), name);
  }
  assert.match(text, /There are eight Ventures/);
  assert.equal(ventures.length, 8);
});

test("paragonGuide_ShouldMatchTheGamesBoard_WhenGivenItsParagonData", () => {
  const data = loadParagon();
  const text = readFileSync(new URL("../src/guides/paragon.md", import.meta.url), "utf8").replaceAll("\r\n", "\n");
  assert.match(text, new RegExp(`Levels stop at ${data.cap} `));
  assert.equal(/Resets are\s+free for now/.test(text), data.fees === 0);
  data.paths.forEach((path, p) => {
    const bullet = text.split(`**${path}:**`)[1].split(/\n(?:- |\n)/)[0];
    const said = bullet.replace(/\s+/g, " ").replace(/ up to/g, "").trim().replace(/\.$/, "").toLowerCase();
    assert.deepEqual(said.split(", "),
      data.nodes.slice(p * 5, p * 5 + 5).map((node) => nodeText(node, node.max).toLowerCase()), path);
  });
});
