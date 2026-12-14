import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { loadGuides, parseGuide, renderMarkdown } from "../src/guides.ts";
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
    ["getting-started", "loot", "crafting", "paragon", "waystones"]);
});

test("loadGuides_ShouldLeaveNoMarkdownInTheHtml_WhenCalled", () => {
  for (const guide of loadGuides()) assert.doesNotMatch(guide.html, />\s*(#|\d+\. )|(>|\s)(- |\* )|\*\*|`/, guide.slug);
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
