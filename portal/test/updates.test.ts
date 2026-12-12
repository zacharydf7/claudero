import assert from "node:assert/strict";
import { test } from "node:test";
import { parseReleased, parseRoadmap, splitIssueReferences } from "../src/updates.ts";

test("parseReleased_ShouldReadDateAndSubject_WhenGivenGitLogLines", () => {
  const released = parseReleased("2026-12-11T23:35:26-05:00\tFix\tthe camp\r\nnot a line\n\nbad-date\tSubject\n");
  assert.deepEqual(released, [{ date: new Date("2026-12-12T04:35:26Z"), subject: "Fix\tthe camp" }]);
});

test("parseRoadmap_ShouldCollectListLinesPerSection_WhenGivenMarkdown", () => {
  const roadmap = parseRoadmap(
    "# Roadmap\n\n- ignored\n\n## In progress\n\n- One\n- Two\n  continued\nText\n\n"
    + "## Next\n- Three\n\n## Other\n- Four\n");
  assert.deepEqual(roadmap, { inProgress: ["One", "Two continued"], next: ["Three"] });
});

test("splitIssueReferences_ShouldSeparateItemNumbers_WhenGivenText", () => {
  assert.deepEqual(splitIssueReferences("Cards (#22) and #44"), ["Cards (", 22, ") and ", 44, ""]);
  assert.deepEqual(splitIssueReferences("No references"), ["No references"]);
});
