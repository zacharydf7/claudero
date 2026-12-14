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

/** A character with Paragon levels, from its character variables (npc/custom/paragon.txt). */
export interface ParagonCharacter {
  name: string;
  classId: number;
  level: number;
  /** Every point of Paragon XP banked, past the level cap too. */
  xp: number;
  /** Rested XP still to double Paragon XP. */
  rested: number;
  /** As OnlineCharacter's. */
  power: number | null;
  /** Points spent on each board node, by node number. */
  ranks: number[];
}

/** One of the signed-in account's own characters at Paragon, with what its board's buttons need. */
export interface OwnParagonCharacter extends ParagonCharacter {
  charId: number;
  online: boolean;
  /** Resets so far (ParagonResets), and paid resets (ParagonPaid) in the week ParagonWeek. */
  resets: number;
  paid: number;
  week: number;
}

/** A change asked for on the portal, which the game applies within seconds (npc/custom/webrequests.txt). */
export interface WebRequest {
  id: number;
  charId: number;
  kind: "ParagonSpend" | "ParagonReset";
  arg: string;
  createdAt: Date;
  state: "pending" | "done" | "refused";
  /** What the game said when it applied or refused it. */
  message: string;
  /** When the game applied or refused it; null while it's pending. */
  doneAt: Date | null;
}

/** An account's Waystone records (npc/custom/waystones.txt), under the name of its highest-Paragon character. */
export interface WaystoneRecord {
  name: string;
  classId: number;
  bestTier: number;
  guardianKills: number;
}

/** An account's records in a Venture, from its account variables (npc/custom/ventures.txt). */
export interface VentureRecord {
  venture: number;
  /** A bit for each star earned, from the first (the clear). */
  stars: number;
  clears: number;
  /** The best Normal run's time in seconds, or 0 for none. */
  bestTime: number;
  /** The best Empowered tier cleared, or 0 for none. */
  bestTier: number;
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
  /** The players' characters with at least `minXp` Paragon XP, most first, at most `limit`; ranks are left empty. */
  paragonLadder(limit: number, minXp: number): Promise<ParagonCharacter[]>;
  /** The account's characters at Paragon (a level or some Paragon XP), most Paragon XP first. */
  accountParagon(accountId: number): Promise<OwnParagonCharacter[]>;
  /** The account's Marks (#CASHPOINTS). */
  accountMarks(accountId: number): Promise<number>;
  addWebRequest(accountId: number, charId: number, kind: WebRequest["kind"], arg: string): Promise<void>;
  /** The account's latest requests, newest first, at most `limit`. */
  webRequests(accountId: number, limit: number): Promise<WebRequest[]>;
  /** The players' accounts that have cleared a Waystone, best tier first, then most guardian kills, at most `limit`. */
  waystoneRecords(limit: number): Promise<WaystoneRecord[]>;
  /** The account's records in each Venture it has any in, by Venture number. */
  accountVentures(accountId: number): Promise<VentureRecord[]>;
}
