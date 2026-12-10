import { md5Hex } from "../src/auth.ts";
import type { Attachment, NewImage } from "../src/images.ts";
import type { Comment, Issue, Kind, Status } from "../src/issues.ts";
import type { Account, Author, OnlineCharacter, Store } from "../src/store.ts";

/** An in-memory Store for tests. */
export class MemoryStore implements Store {
  accounts: Account[] = [];
  issues: Issue[] = [];
  comments: Comment[] = [];
  images: (Attachment & { issueId: number; contentType: string; data: Uint8Array })[] = [];
  online: OnlineCharacter[] = [];
  private clock = Date.UTC(2026, 11, 1);

  addAccount(userid: string, password: string, extra: Partial<Account> = {}): Account {
    const account: Account = {
      accountId: 2000000 + this.accounts.length, userid, passwordHash: md5Hex(password), sex: "M", groupId: 0, state: 0, ...extra,
    };
    this.accounts.push(account);
    return account;
  }

  private tick(): Date {
    this.clock += 60_000;
    return new Date(this.clock);
  }

  async findAccountByUserid(userid: string) {
    return this.accounts.find((a) => a.userid === userid && a.sex !== "S") ?? null;
  }

  async findAccountById(accountId: number) {
    return this.accounts.find((a) => a.accountId === accountId && a.sex !== "S") ?? null;
  }

  async listPlayerAccounts() {
    return this.accounts.filter((a) => a.sex !== "S");
  }

  async createAccount(userid: string, passwordHash: string, sex: "M" | "F", groupId: number) {
    const account = this.addAccount(userid, "", { sex, groupId });
    account.passwordHash = passwordHash;
    return account.accountId;
  }

  async setPasswordHash(accountId: number, passwordHash: string) {
    const account = this.accounts.find((a) => a.accountId === accountId);
    if (account) account.passwordHash = passwordHash;
  }

  async listIssues() {
    return [...this.issues].sort((a, b) => b.updatedAt.getTime() - a.updatedAt.getTime());
  }

  async getIssue(id: number) {
    const issue = this.issues.find((i) => i.id === id);
    const images = this.images.filter((i) => i.issueId === id)
      .map(({ id, commentId, name }) => ({ id, commentId, name }));
    return issue ? { issue, comments: this.comments.filter((c) => c.issueId === id), images } : null;
  }

  private addImages(issueId: number, commentId: number | null, images: NewImage[]) {
    for (const { name, contentType, data } of images) {
      this.images.push({ id: this.images.length + 1, issueId, commentId, name, contentType, data });
    }
  }

  async createIssue(kind: Kind, title: string, body: string, author: Author, images: NewImage[]) {
    const at = this.tick();
    const issue: Issue = {
      id: this.issues.length + 1, kind, title, body, status: "open", authorName: author.name, createdAt: at, updatedAt: at,
    };
    this.issues.push(issue);
    this.addImages(issue.id, null, images);
    return issue.id;
  }

  async addComment(issueId: number, author: Author, body: string, statusTo: Status | null, images: NewImage[]) {
    const issue = this.issues.find((i) => i.id === issueId);
    if (!issue) throw new Error(`Issue #${issueId} does not exist.`);
    const moved = statusTo !== null && statusTo !== issue.status;
    const at = this.tick();
    this.comments.push({
      id: this.comments.length + 1, issueId, authorName: author.name, body,
      statusFrom: moved ? issue.status : null, statusTo: moved ? statusTo : null, createdAt: at,
    });
    this.addImages(issueId, this.comments.length, images);
    if (moved) issue.status = statusTo;
    issue.updatedAt = at;
  }

  async getImage(id: number) {
    const image = this.images.find((i) => i.id === id);
    return image ? { contentType: image.contentType, data: image.data } : null;
  }

  async onlineCharacters() {
    return this.online;
  }
}
