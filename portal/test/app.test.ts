import assert from "node:assert/strict";
import { test } from "node:test";
import { createApp } from "../src/app.ts";
import { FailedLoginLimiter, md5Hex } from "../src/auth.ts";
import { MemoryStore } from "./memoryStore.ts";

const ORIGIN = "https://portal.test";

function setup() {
  const store = new MemoryStore();
  store.addAccount("zach", "correct-horse");
  const app = createApp({
    store,
    probe: async () => [{ name: "Login", up: true }, { name: "Map", up: false }],
    listDownloads: async () => [{ name: "client.zip", size: 4.6 * 1024 ** 3, modifiedAt: new Date(Date.UTC(2026, 11, 9)) }],
    serverName: "TestRO",
    secret: "x".repeat(32),
    publicOrigin: ORIGIN,
    limiter: new FailedLoginLimiter(3, 60_000),
  });
  const post = (path: string, fields: Record<string, string>, cookie = "", origin = ORIGIN) =>
    app.request(ORIGIN + path, {
      method: "POST",
      body: new URLSearchParams(fields),
      headers: { "content-type": "application/x-www-form-urlencoded", origin, cookie },
    });
  const get = (path: string, cookie = "") => app.request(ORIGIN + path, { headers: { cookie } });
  const signIn = async (password = "correct-horse") => {
    const response = await post("/login", { userid: "zach", password });
    return (response.headers.get("set-cookie") ?? "").split(";")[0];
  };
  return { store, post, get, signIn };
}

test("board_ShouldRedirectToLogin_WhenNotSignedIn", async () => {
  const { get } = setup();
  const response = await get("/");
  assert.equal(response.status, 302);
  assert.equal(response.headers.get("location"), "/login");
});

test("login_ShouldSetSessionAndShowBoard_WhenGivenCorrectPassword", async () => {
  const { get, signIn, store } = setup();
  store.online = [{ name: "Zeny<Hoarder>", classId: 4010, baseLevel: 99, jobLevel: 70, map: "prontera" }];
  const cookie = await signIn();
  assert.match(cookie, /^session=/);

  const body = await (await get("/", cookie)).text();
  assert.match(body, /TestRO/);
  assert.match(body, /Map down/);
  assert.match(body, /Zeny&lt;Hoarder&gt;<\/strong>\s*\(High Wizard 99\/70, prontera\)/);
});

test("login_ShouldRejectAndThenRateLimit_WhenGivenWrongPasswords", async () => {
  const { post } = setup();
  for (let i = 0; i < 3; i++) assert.equal((await post("/login", { userid: "zach", password: "nope" })).status, 400);
  const blocked = await post("/login", { userid: "zach", password: "correct-horse" });
  assert.equal(blocked.status, 429);
});

test("login_ShouldReject_WhenAccountIsBlocked", async () => {
  const { post, store } = setup();
  store.addAccount("banned", "correct-horse", { state: 5 });
  assert.equal((await post("/login", { userid: "banned", password: "correct-horse" })).status, 400);
});

test("post_ShouldBeRefused_WhenOriginIsAnotherSite", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  const response = await post("/issues", { kind: "bug", title: "Forged" }, cookie, "https://evil.test");
  assert.equal(response.status, 403);
  assert.equal(store.issues.length, 0);
});

test("issues_ShouldCreateCommentAndMoveStatus_WhenSignedIn", async () => {
  const { get, post, signIn, store } = setup();
  const cookie = await signIn();

  const created = await post("/issues", { kind: "bug", title: "Poring <script>", body: "It bites" }, cookie);
  assert.equal(created.headers.get("location"), "/issues/1");
  assert.deepEqual([store.issues[0].authorName, store.issues[0].status], ["zach", "open"]);

  await post("/issues/1/comments", { body: "Confirmed fixed", status: "done" }, cookie);
  assert.equal(store.issues[0].status, "done");
  assert.deepEqual([store.comments[0].statusFrom, store.comments[0].statusTo], ["open", "done"]);

  const page = await (await get("/issues/1", cookie)).text();
  assert.match(page, /Poring &lt;script&gt;/);
  assert.match(page, /moved this to <strong>Done<\/strong>/);
  assert.doesNotMatch(page, /Poring <script>/);
});

test("issues_ShouldShowError_WhenGivenInvalidForm", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  const response = await post("/issues", { kind: "bug", title: "" }, cookie);
  assert.equal(response.status, 400);
  assert.match(await response.text(), /Give it a title/);
  assert.equal(store.issues.length, 0);
});

test("issue_ShouldReturnNotFound_WhenGivenUnknownId", async () => {
  const { get, signIn } = setup();
  const cookie = await signIn();
  assert.equal((await get("/issues/99", cookie)).status, 404);
  assert.equal((await get("/issues/abc", cookie)).status, 404);
});

test("changePassword_ShouldStoreMd5AndEndOtherSessions_WhenGivenValidPasswords", async () => {
  const { get, post, signIn, store } = setup();
  const oldCookie = await signIn();
  const otherBrowser = await signIn();

  const response = await post("/account/password",
    { current: "correct-horse", next: "battery-staple", confirm: "battery-staple" }, oldCookie);
  assert.equal(response.status, 200);
  assert.equal(store.accounts[0].passwordHash, md5Hex("battery-staple"));

  const newCookie = (response.headers.get("set-cookie") ?? "").split(";")[0];
  assert.equal((await get("/", newCookie)).status, 200);
  assert.equal((await get("/", otherBrowser)).status, 302);
});

test("changePassword_ShouldRefuse_WhenCurrentPasswordWrongOrConfirmationDiffers", async () => {
  const { post, signIn, store } = setup();
  const cookie = await signIn();
  const original = store.accounts[0].passwordHash;
  const wrong = await post("/account/password", { current: "nope", next: "battery-staple", confirm: "battery-staple" }, cookie);
  assert.match(await wrong.text(), /current password is wrong/);
  const mismatch = await post("/account/password",
    { current: "correct-horse", next: "battery-staple", confirm: "battery-stapler" }, cookie);
  assert.match(await mismatch.text(), /don&#39;t match|don't match/);
  assert.equal(store.accounts[0].passwordHash, original);
});

test("authCheck_ShouldAllowOnlySignedInPlayers_WhenCaddyAsksBeforeServingDownloads", async () => {
  const { get, signIn } = setup();
  assert.equal((await get("/auth/check")).status, 302);
  assert.equal((await get("/auth/check", await signIn())).status, 204);
});

test("downloadPage_ShouldListFilesAndInstructions_WhenSignedIn", async () => {
  const { get, signIn } = setup();
  const body = await (await get("/download", await signIn())).text();
  assert.match(body, /<a href="\/downloads\/client\.zip">client\.zip<\/a>/);
  assert.match(body, /4\.6 GB/);
  assert.match(body, /C:\\Games\\TestRO/);
  assert.match(body, /Add an exclusion/);
  assert.match(body, /Fixing a missing game/);
  assert.match(body, /Override high DPI scaling behavior/);
});
