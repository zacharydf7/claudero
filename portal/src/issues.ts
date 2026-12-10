export const KINDS = ["bug", "feature"] as const;
export type Kind = (typeof KINDS)[number];

/** Board statuses in workflow order. "awaiting_feedback" means a fix is live and waits for a player to confirm it. */
export const STATUSES = ["open", "in_progress", "awaiting_feedback", "done", "wont_fix"] as const;
export type Status = (typeof STATUSES)[number];

const STATUS_LABELS: Record<Status, string> = {
  open: "Open",
  in_progress: "In progress",
  awaiting_feedback: "Awaiting feedback",
  done: "Done",
  wont_fix: "Won't fix",
};

export const TITLE_MAX = 200;
export const BODY_MAX = 10_000;

export interface Issue {
  id: number;
  kind: Kind;
  title: string;
  body: string;
  status: Status;
  authorName: string;
  createdAt: Date;
  updatedAt: Date;
}

/** A comment, or a status change with an optional note (statusTo set). */
export interface Comment {
  id: number;
  issueId: number;
  authorName: string;
  body: string;
  statusFrom: Status | null;
  statusTo: Status | null;
  createdAt: Date;
}

export function isKind(value: unknown): value is Kind {
  return typeof value === "string" && (KINDS as readonly string[]).includes(value);
}

export function isStatus(value: unknown): value is Status {
  return typeof value === "string" && (STATUSES as readonly string[]).includes(value);
}

export function isClosed(status: Status): boolean {
  return status === "done" || status === "wont_fix";
}

export function statusLabel(status: Status): string {
  return STATUS_LABELS[status];
}

export type NewIssueInput = { kind: Kind; title: string; body: string };

/** Validates a submitted issue form; returns the cleaned input or an error message. */
export function parseNewIssue(form: Record<string, unknown>): NewIssueInput | { error: string } {
  const kind = form.kind;
  const title = typeof form.title === "string" ? form.title.trim() : "";
  const body = typeof form.body === "string" ? form.body.trim() : "";
  if (!isKind(kind)) return { error: "Pick bug or feature." };
  if (!title) return { error: "Give it a title." };
  if (title.length > TITLE_MAX) return { error: `Keep the title under ${TITLE_MAX} characters.` };
  if (body.length > BODY_MAX) return { error: `Keep the description under ${BODY_MAX} characters.` };
  return { kind, title, body };
}

export type NewCommentInput = { body: string; status: Status | null };

/** Validates a comment form. A status change or images alone are allowed; an empty comment with neither is not. */
export function parseNewComment(form: Record<string, unknown>, current: Status, hasImages = false):
  NewCommentInput | { error: string } {
  const body = typeof form.body === "string" ? form.body.trim() : "";
  const requested = form.status;
  const status = isStatus(requested) && requested !== current ? requested : null;
  if (!body && !status && !hasImages) return { error: "Write a comment, attach an image or change the status." };
  if (body.length > BODY_MAX) return { error: `Keep the comment under ${BODY_MAX} characters.` };
  return { body, status };
}
