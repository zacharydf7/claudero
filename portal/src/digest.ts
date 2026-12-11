import type { Attachment } from "./files.ts";
import { isClosed, statusLabel, type Comment, type Issue } from "./issues.ts";

export type IssueWithComments = { issue: Issue; comments: Comment[]; files: Attachment[] };

function timestamp(date: Date): string {
  return date.toISOString().slice(0, 16).replace("T", " ") + " UTC";
}

function quote(text: string): string {
  return text.split(/\r?\n/).map((line) => `> ${line}`.trimEnd()).join("\n");
}

/** One issue as Markdown, with its full comment and status history. Files are listed by id (`board.sh file <id>`). */
export function formatIssue({ issue, comments, files }: IssueWithComments): string {
  const fileLine = (commentId: number | null) => {
    const own = files.filter((file) => file.commentId === commentId);
    return own.length ? ["", `Files: ${own.map((file) => `${file.id} (${file.name})`).join(", ")}`] : [];
  };
  const lines = [
    `## #${issue.id} [${issue.kind}] ${issue.title}`,
    "",
    `Status: ${statusLabel(issue.status)} · opened by ${issue.authorName} on ${timestamp(issue.createdAt)}`,
    "",
    issue.body ? quote(issue.body) : "> (no description)",
    ...fileLine(null),
  ];
  for (const comment of comments) {
    const change = comment.statusTo
      ? ` moved it ${comment.statusFrom ? `from ${statusLabel(comment.statusFrom)} ` : ""}to ${statusLabel(comment.statusTo)}`
      : "";
    lines.push("", `**${comment.authorName}**${change} · ${timestamp(comment.createdAt)}`);
    if (comment.body) lines.push("", quote(comment.body));
    lines.push(...fileLine(comment.id));
  }
  return lines.join("\n");
}

/**
 * The board as Markdown for reading outside the portal: active items in full, oldest first,
 * then a one-line list of closed items.
 */
export function formatDigest(items: IssueWithComments[], now: Date): string {
  const active = items.filter(({ issue }) => !isClosed(issue.status)).sort((a, b) => a.issue.id - b.issue.id);
  const closed = items.filter(({ issue }) => isClosed(issue.status)).sort((a, b) => b.issue.id - a.issue.id);
  const sections = [`# Board (${active.length} active, ${closed.length} closed) as of ${timestamp(now)}`];
  sections.push(...active.map(formatIssue));
  if (closed.length) {
    sections.push(
      "## Closed\n\n" +
        closed.map(({ issue }) => `- #${issue.id} [${issue.kind}] ${issue.title} (${statusLabel(issue.status)})`).join("\n"),
    );
  }
  return sections.join("\n\n") + "\n";
}
