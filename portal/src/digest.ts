import type { Attachment } from "./images.ts";
import { isClosed, statusLabel, type Comment, type Issue } from "./issues.ts";

export type IssueWithComments = { issue: Issue; comments: Comment[]; images: Attachment[] };

function timestamp(date: Date): string {
  return date.toISOString().slice(0, 16).replace("T", " ") + " UTC";
}

function quote(text: string): string {
  return text.split(/\r?\n/).map((line) => `> ${line}`.trimEnd()).join("\n");
}

/** One issue as Markdown, with its full comment and status history. Images are listed by id (`board.sh image <id>`). */
export function formatIssue({ issue, comments, images }: IssueWithComments): string {
  const imageLine = (commentId: number | null) => {
    const own = images.filter((image) => image.commentId === commentId);
    return own.length ? ["", `Images: ${own.map((image) => `${image.id} (${image.name})`).join(", ")}`] : [];
  };
  const lines = [
    `## #${issue.id} [${issue.kind}] ${issue.title}`,
    "",
    `Status: ${statusLabel(issue.status)} · opened by ${issue.authorName} on ${timestamp(issue.createdAt)}`,
    "",
    issue.body ? quote(issue.body) : "> (no description)",
    ...imageLine(null),
  ];
  for (const comment of comments) {
    const change = comment.statusTo
      ? ` moved it ${comment.statusFrom ? `from ${statusLabel(comment.statusFrom)} ` : ""}to ${statusLabel(comment.statusTo)}`
      : "";
    lines.push("", `**${comment.authorName}**${change} · ${timestamp(comment.createdAt)}`);
    if (comment.body) lines.push("", quote(comment.body));
    lines.push(...imageLine(comment.id));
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
