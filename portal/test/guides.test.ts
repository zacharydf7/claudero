import assert from "node:assert/strict";
import { test } from "node:test";
import { loadGuides, parseGuide, renderMarkdown } from "../src/guides.ts";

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
  assert.deepEqual(loadGuides().map((guide) => guide.slug), ["getting-started", "loot", "crafting"]);
});

test("loadGuides_ShouldLeaveNoMarkdownInTheHtml_WhenCalled", () => {
  for (const guide of loadGuides()) assert.doesNotMatch(guide.html, />\s*(#|\d+\. )|(>|\s)(- |\* )|\*\*|`/, guide.slug);
});
