import assert from "node:assert/strict";
import { test } from "node:test";
import { formatDigest } from "../src/digest.ts";
import { DOCX, type Attachment } from "../src/files.ts";
import { parseNewComment, parseNewIssue, type Comment, type Issue } from "../src/issues.ts";

test("parseNewIssue_ShouldTrimAndAccept_WhenGivenValidForm", () => {
  assert.deepEqual(parseNewIssue({ kind: "bug", title: "  Kafra warps to wrong map ", body: " Prontera Kafra " }),
    { kind: "bug", title: "Kafra warps to wrong map", body: "Prontera Kafra" });
  assert.deepEqual(parseNewIssue({ kind: "feature", title: "Autoloot" }), { kind: "feature", title: "Autoloot", body: "" });
});

test("parseNewIssue_ShouldReturnError_WhenGivenBadKindOrTitle", () => {
  assert.ok("error" in parseNewIssue({ kind: "question", title: "x" }));
  assert.ok("error" in parseNewIssue({ kind: "bug", title: "   " }));
  assert.ok("error" in parseNewIssue({ kind: "bug", title: "x".repeat(201) }));
});

test("parseNewComment_ShouldKeepOnlyRealStatusChanges_WhenGivenStatus", () => {
  assert.deepEqual(parseNewComment({ body: "Still broken", status: "open" }, "open"), { body: "Still broken", status: null });
  assert.deepEqual(parseNewComment({ body: "", status: "done" }, "awaiting_feedback"), { body: "", status: "done" });
  assert.ok("error" in parseNewComment({ body: " ", status: "open" }, "open"));
  assert.ok("error" in parseNewComment({ body: "", status: "bogus" }, "open"));
});

test("parseNewComment_ShouldAcceptEmptyComment_WhenGivenFiles", () => {
  assert.deepEqual(parseNewComment({ body: "", status: "open" }, "open", true), { body: "", status: null });
});

const at = (minute: number) => new Date(Date.UTC(2026, 11, 9, 12, minute));
const issue = (id: number, status: Issue["status"], title: string): Issue => ({
  id, kind: "bug", title, body: "Line one\nLine two", status, authorName: "zach", createdAt: at(id), updatedAt: at(id),
});

test("formatDigest_ShouldListActiveInFullAndClosedAsTitles_WhenGivenMixedBoard", () => {
  const history: Comment[] = [
    { id: 1, issueId: 2, authorName: "Claude", body: "Fixed in deploy.", statusFrom: "open", statusTo: "awaiting_feedback", createdAt: at(30) },
  ];
  const files: Attachment[] = [
    { id: 4, commentId: null, name: "warp.png", contentType: "image/png" },
    { id: 5, commentId: null, name: "plan.docx", contentType: DOCX },
    { id: 6, commentId: 1, name: "fixed.png", contentType: "image/png" },
  ];
  const digest = formatDigest([
    { issue: issue(3, "done", "Old crash"), comments: [], files: [] },
    { issue: issue(2, "awaiting_feedback", "Wrong warp"), comments: history, files },
    { issue: issue(1, "open", "Missing NPC"), comments: [], files: [] },
  ], at(45));

  assert.equal(digest, `# Board (2 active, 1 closed) as of 2026-12-09 12:45 UTC

## #1 [bug] Missing NPC

Status: Open · opened by zach on 2026-12-09 12:01 UTC

> Line one
> Line two

## #2 [bug] Wrong warp

Status: Awaiting feedback · opened by zach on 2026-12-09 12:02 UTC

> Line one
> Line two

Files: 4 (warp.png), 5 (plan.docx)

**Claude** moved it from Open to Awaiting feedback · 2026-12-09 12:30 UTC

> Fixed in deploy.

Files: 6 (fixed.png)

## Closed

- #3 [bug] Old crash (Done)
`);
});
