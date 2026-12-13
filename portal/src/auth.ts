import { createHash, randomInt, timingSafeEqual } from "node:crypto";

/** rAthena stores user_pass as an unsalted MD5 hex digest when use_MD5_passwords is on (production). */
export function md5Hex(value: string): string {
  return createHash("md5").update(value, "utf8").digest("hex");
}

export function passwordMatches(input: string, storedHash: string): boolean {
  const a = Buffer.from(md5Hex(input));
  const b = Buffer.from(storedHash.toLowerCase());
  return a.length === b.length && timingSafeEqual(a, b);
}

// The game client's password box accepts at most 23 characters.
export const PASSWORD_MIN = 8;
export const PASSWORD_MAX = 23;

export function passwordProblem(password: string): string | null {
  if (password.length < PASSWORD_MIN) return `Use at least ${PASSWORD_MIN} characters.`;
  if (password.length > PASSWORD_MAX) return `The game client only accepts up to ${PASSWORD_MAX} characters.`;
  if (!/^[\x21-\x7e]+$/.test(password)) return "Use letters, digits and symbols only (no spaces or accents).";
  return null;
}

export function useridProblem(userid: string): string | null {
  return /^[A-Za-z0-9_]{4,23}$/.test(userid) ? null : "Use 4-23 letters, digits or underscores for the username.";
}

/** The rAthena group of GM accounts; accounts in it or above may create accounts on the portal. */
export const GM_GROUP = 99;

const PASSWORD_ALPHABET = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789";

/** A random password without look-alike characters, for new accounts and resets. */
export function generatePassword(length = 14): string {
  let result = "";
  for (let i = 0; i < length; i++) result += PASSWORD_ALPHABET[randomInt(PASSWORD_ALPHABET.length)];
  return result;
}

export const SESSION_MAX_AGE_SECONDS = 30 * 24 * 60 * 60;

/**
 * The (signed) session cookie holds the account, the issue time and a fragment of the password hash,
 * so changing the password signs out every other session.
 */
export function encodeSession(accountId: number, passwordHash: string, issuedAt: number): string {
  return `${accountId}.${issuedAt}.${passwordHash.slice(0, 8).toLowerCase()}`;
}

export function decodeSession(value: string): { accountId: number; issuedAt: number; hashFragment: string } | null {
  const match = /^(\d+)\.(\d+)\.([0-9a-f]{8})$/.exec(value);
  if (!match) return null;
  return { accountId: Number(match[1]), issuedAt: Number(match[2]), hashFragment: match[3] };
}

export function sessionIsValid(session: { issuedAt: number; hashFragment: string }, passwordHash: string, now: number): boolean {
  const age = now - session.issuedAt;
  return age >= 0 && age <= SESSION_MAX_AGE_SECONDS && passwordHash.slice(0, 8).toLowerCase() === session.hashFragment;
}

/** Counts failed sign-ins per client address within a sliding window. */
export class FailedLoginLimiter {
  private readonly failures = new Map<string, number[]>();
  private readonly limit: number;
  private readonly windowMs: number;

  constructor(limit = 10, windowMs = 15 * 60 * 1000) {
    this.limit = limit;
    this.windowMs = windowMs;
  }

  isBlocked(key: string, now: number): boolean {
    return this.recent(key, now).length >= this.limit;
  }

  recordFailure(key: string, now: number): void {
    this.failures.set(key, [...this.recent(key, now), now]);
  }

  clear(key: string): void {
    this.failures.delete(key);
  }

  private recent(key: string, now: number): number[] {
    const kept = (this.failures.get(key) ?? []).filter((time) => now - time < this.windowMs);
    if (kept.length) this.failures.set(key, kept);
    else this.failures.delete(key);
    return kept;
  }
}
