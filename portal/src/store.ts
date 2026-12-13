import type { IssueWithComments } from "./digest.ts";
import type { NewFile } from "./files.ts";
import type { Issue, Kind, Status } from "./issues.ts";

/** A row of rAthena's `login` table. */
export interface Account {
  accountId: number;
  userid: string;
  passwordHash: string;
  sex: "M" | "F" | "S";
  groupId: number;
  /** Non-zero when the account is banned or blocked. */
  state: number;
}

export interface OnlineCharacter {
  name: string;
  classId: number;
  baseLevel: number;
  jobLevel: number;
  map: string;
  /** Power from the last act area entry or @power, once the character is saved (every few minutes), else null. */
  power: number | null;
}

export type Author = { accountId: number | null; name: string };

export interface Store {
  findAccountByUserid(userid: string): Promise<Account | null>;
  findAccountById(accountId: number): Promise<Account | null>;
  listPlayerAccounts(): Promise<Account[]>;
  /** The new account's id, or null when the userid is taken. */
  createAccount(userid: string, passwordHash: string, sex: "M" | "F", groupId: number): Promise<number | null>;
  setPasswordHash(accountId: number, passwordHash: string): Promise<void>;

  listIssues(): Promise<Issue[]>;
  getIssue(id: number): Promise<IssueWithComments | null>;
  createIssue(kind: Kind, title: string, body: string, author: Author, files: NewFile[]): Promise<number>;
  /** Adds a comment; when `statusTo` is given, also moves the issue and records the move. */
  addComment(issueId: number, author: Author, body: string, statusTo: Status | null, files: NewFile[]): Promise<void>;
  getFile(id: number): Promise<{ name: string; contentType: string; data: Uint8Array } | null>;

  onlineCharacters(): Promise<OnlineCharacter[]>;
}
