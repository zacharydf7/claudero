import assert from "node:assert/strict";
import { test } from "node:test";
import {
  decodeSession, encodeSession, FailedLoginLimiter, generatePassword, md5Hex, passwordMatches, passwordProblem,
  sessionIsValid, SESSION_MAX_AGE_SECONDS,
} from "../src/auth.ts";

test("passwordMatches_ShouldAcceptPassword_WhenGivenItsMd5InEitherCase", () => {
  assert.equal(md5Hex("p1"), "ec6ef230f1828039ee794566b9c58adc");
  assert.ok(passwordMatches("p1", "ec6ef230f1828039ee794566b9c58adc"));
  assert.ok(passwordMatches("p1", "EC6EF230F1828039EE794566B9C58ADC"));
});

test("passwordMatches_ShouldReject_WhenGivenWrongPasswordOrPlaintextHash", () => {
  assert.equal(passwordMatches("p2", md5Hex("p1")), false);
  assert.equal(passwordMatches("p1", "p1"), false);
});

test("passwordProblem_ShouldFlagLengthAndCharacters_WhenGivenInvalidPasswords", () => {
  assert.match(passwordProblem("short") ?? "", /at least 8/);
  assert.match(passwordProblem("a".repeat(24)) ?? "", /up to 23/);
  assert.match(passwordProblem("has a space") ?? "", /no spaces/);
  assert.equal(passwordProblem("Valid-pass1"), null);
});

test("generatePassword_ShouldProduceValidPasswords_WhenCalled", () => {
  for (let i = 0; i < 50; i++) assert.equal(passwordProblem(generatePassword()), null);
});

test("decodeSession_ShouldRoundTrip_WhenGivenEncodedSession", () => {
  const hash = md5Hex("secret-password");
  assert.deepEqual(decodeSession(encodeSession(2000001, hash, 1_000)),
    { accountId: 2000001, issuedAt: 1_000, hashFragment: hash.slice(0, 8) });
  assert.equal(decodeSession("2000001.1000"), null);
  assert.equal(decodeSession("abc.1000.12345678"), null);
});

test("sessionIsValid_ShouldRejectSession_WhenPasswordChangedOrExpired", () => {
  const hash = md5Hex("old-password");
  const session = decodeSession(encodeSession(1, hash, 1_000))!;
  assert.ok(sessionIsValid(session, hash, 1_000 + SESSION_MAX_AGE_SECONDS));
  assert.equal(sessionIsValid(session, hash, 1_001 + SESSION_MAX_AGE_SECONDS), false);
  assert.equal(sessionIsValid(session, md5Hex("new-password"), 2_000), false);
});

test("FailedLoginLimiter_ShouldBlockThenRelease_WhenFailuresReachLimitWithinWindow", () => {
  const limiter = new FailedLoginLimiter(3, 1_000);
  for (const time of [0, 100, 200]) limiter.recordFailure("1.2.3.4", time);
  assert.ok(limiter.isBlocked("1.2.3.4", 300));
  assert.equal(limiter.isBlocked("5.6.7.8", 300), false);
  assert.equal(limiter.isBlocked("1.2.3.4", 1_050), false);
  limiter.recordFailure("5.6.7.8", 0);
  limiter.clear("5.6.7.8");
  assert.equal(limiter.isBlocked("5.6.7.8", 0), false);
});
