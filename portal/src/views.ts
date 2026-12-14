import { html, raw } from "hono/html";
import type { IssueWithComments } from "./digest.ts";
import { formatSize, type DownloadFile } from "./downloads.ts";
import type { AdventureData, Venture } from "./adventures.ts";
import type { Database, DbItem } from "./database.ts";
import type { Guide } from "./guides.ts";
import type { HuntData, HuntItem, HuntPlace } from "./hunt.ts";
import { isImage, MAX_FILE_MB, MAX_FILES, type Attachment } from "./files.ts";
import { isClosed, STATUSES, statusLabel, type Issue, type Kind, type Status } from "./issues.ts";
import { jobName } from "./jobs.ts";
import { nodeIcon } from "./icons.ts";
import {
  FREE_RESETS, nodeText, paragonLevel, paragonNeed, paragonTotal, resetCost, type ParagonData,
} from "./paragon.ts";
import type { ServerState } from "./probe.ts";
import type {
  OnlineCharacter, OwnParagonCharacter, ParagonCharacter, VentureRecord, WaystoneRecord, WebRequest,
} from "./store.ts";
import { splitIssueReferences, type Updates } from "./updates.ts";

const STYLE = `
  :root { color-scheme: light dark; --bg: #eef4f1; --sky: #b9d9f6; --leaf: #3f7d32; --arcane: #6d45c2;
    --card: #fffdf8; --raised: #f7f2e8;
    --text: #1d2433; --muted: #5b6476; --line: #e2dccf; --accent: #2a62c4; --accent-text: #fff; --soft: #e2ebfa;
    --heading: #1c4597; --gold: #b07812; --bar-top: #2a5bb5; --bar-bottom: #1d4490; --bug: #c2410c; --feature: #6d28d9;
    --up: #15803d; --down: #b91c1c; --shadow: 0 1px 3px rgb(40 60 100 / 12%); }
  @media (prefers-color-scheme: dark) { :root { --bg: #0d1220; --sky: #1b2c4f; --card: #151b2b; --raised: #1c2335;
    --leaf: #7cc46a; --arcane: #b9a0f5; --text: #e6e9f0; --muted: #9aa3b6; --line: #29314a; --accent: #86adff;
    --accent-text: #0d1220; --soft: #1f2c4d;
    --heading: #b5cbff; --gold: #f0c060; --bar-top: #243a66; --bar-bottom: #18284a; --bug: #fb923c;
    --feature: #c4b5fd; --up: #4ade80; --down: #f87171; --shadow: none; } }
  * { box-sizing: border-box; }
  body { margin: 0; font: 15px/1.55 system-ui, sans-serif; color: var(--text);
    background: linear-gradient(180deg, var(--sky) 0, var(--bg) 420px) no-repeat, var(--bg); }
  .strip { height: 140px; background: url(/static/hero-1916.jpg) 50% 15% / cover;
    border-bottom: 2px solid var(--gold); }
  @media (max-width: 960px) { .strip { background-image: url(/static/hero-960.jpg); } }
  .strip + main { margin-top: 1.25rem; }
  .banner { position: relative; overflow: hidden; margin-bottom: 1rem; border: 2px solid var(--gold);
    border-radius: 12px; box-shadow: 0 6px 18px rgb(30 50 90 / 25%); background: #1b2c4f; }
  .banner img { display: block; width: 100%; height: auto; }
  .banner-text { position: absolute; left: 0; right: 0; bottom: 0; padding: 5rem 1.5rem 1.25rem; color: #fff;
    background: linear-gradient(180deg, transparent, rgb(10 22 52 / 82%) 35%); }
  .banner h1 { margin: 0 0 .35rem; font-size: 2rem; color: #fff; text-shadow: 0 2px 6px rgb(0 0 0 / 60%); }
  .banner h1 span { color: #ffd76a; }
  .banner .lead { margin: 0 0 .85rem; color: #e8eefc; }
  .banner .button { background: #ffd76a; color: #2b2410; }
  @media (max-width: 700px) { .banner-text { position: static; padding: 1rem 1.25rem; background: #1b2c4f; }
    .banner h1 { font-size: 1.5rem; } }
  a { color: var(--accent); }
  .topbar { position: sticky; top: 0; z-index: 10; color: #fff;
    background: linear-gradient(180deg, var(--bar-top), var(--bar-bottom)); border-bottom: 2px solid var(--gold); }
  .topbar a, .topbar button.link { color: #fff; }
  .topbar a.button { background: #ffd76a; color: #2b2410; }
  .topbar .inner { max-width: 1100px; margin: 0 auto; padding: .55rem 1rem; display: flex; align-items: center;
    gap: .75rem; flex-wrap: wrap; }
  .brand { display: flex; align-items: center; gap: .5rem; font-weight: 750; font-size: 1.05rem; color: inherit;
    text-decoration: none; }
  .brand svg { color: #ffd76a; }
  .site-nav { display: flex; gap: .15rem; flex-wrap: wrap; margin-right: auto; }
  .site-nav a { color: #fff; text-decoration: none; padding: .3rem .6rem; border-radius: 6px;
    font-weight: 550; }
  .site-nav a:hover { background: rgb(0 0 0 / 14%); }
  .site-nav a.here { background: rgb(0 0 0 / 24%); }
  .site-search { display: flex; }
  .site-search input { width: 12rem; padding: .3rem .6rem; color: #fff; background: rgb(0 0 0 / 18%);
    border-color: rgb(255 255 255 / 35%); }
  .site-search input::placeholder { color: rgb(255 255 255 / 85%); }
  .who { display: flex; align-items: center; gap: .75rem; }
  .who form { margin: 0; }
  #menu-toggle, .menu-button { display: none; }
  #menu-toggle:focus-visible + .menu-button { outline: 2px solid #ffd76a; outline-offset: 2px; }
  @media (max-width: 820px) {
    #menu-toggle { display: block; position: absolute; opacity: 0; pointer-events: none; }
    .menu-button { display: inline-block; margin-left: auto; cursor: pointer; padding: .3rem .6rem;
      border: 1px solid rgb(255 255 255 / 40%); border-radius: 6px; font-weight: 600; }
    .site-nav, .site-search, .who { display: none; width: 100%; }
    #menu-toggle:checked ~ .site-nav { display: flex; flex-direction: column; }
    #menu-toggle:checked ~ .site-search, #menu-toggle:checked ~ .who { display: flex; }
    .site-search input { flex: 1; width: auto; }
  }
  main { max-width: 1100px; margin: 1.5rem auto 3rem; padding: 0 1rem; }
  h1 { font-size: 1.4rem; margin: 0 0 .75rem; letter-spacing: -.01em; color: var(--heading); }
  h2 { font-size: 1.05rem; margin: 0 0 .5rem; color: var(--heading); }
  .card > h2:first-child { padding-bottom: .3rem; border-bottom: 2px solid color-mix(in srgb, var(--leaf) 35%,
    transparent); }
  h3 { font-size: .95rem; margin: .75rem 0 .35rem; }
  .card { background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 1rem 1.25rem;
    margin-bottom: 1rem; box-shadow: var(--shadow); }
  .lead { color: var(--muted); max-width: 70ch; }
  .grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); margin-bottom: 1rem; }
  .grid > .card { margin-bottom: 0; }
  a.tile { display: grid; grid-template-columns: 56px 1fr; gap: 0 .85rem; align-items: start; align-content: start;
    color: inherit; text-decoration: none; }
  a.tile:hover { border-color: var(--gold); box-shadow: 0 0 0 3px color-mix(in srgb, var(--arcane) 18%, transparent); }
  .tile .tile-icon { grid-row: span 2; width: 56px; height: 56px; border-radius: 12px; background: var(--raised);
    border: 1px solid var(--line); display: grid; place-items: center; }
  .tile .tile-icon img { width: 48px; height: 48px; image-rendering: pixelated; }
  a.card.character { display: block; color: inherit; text-decoration: none; }
  a.card.character:hover { border-color: var(--gold); }
  a.card.character h2 { color: var(--accent); }
  .guide h2 { margin-top: 1.25rem; }
  .guide p, .guide ul { max-width: 75ch; }
  ul.progress { margin: 0; padding-left: 1.25rem; }
  ul.progress li { margin-bottom: .35rem; }
  ul.options { margin: .2rem 0 0; padding-left: 1.25rem; font-size: .85rem; color: var(--accent); }
  .class-icon { width: 20px; height: 20px; vertical-align: -4px; margin-right: .25rem; }
  .venture-boss { float: right; max-width: 120px; max-height: 120px; margin: 0 0 .5rem 1rem;
    image-rendering: pixelated; }
  a.tile h2 { color: var(--accent); }
  .tile p { margin: 0; color: var(--muted); }
  .row { display: flex; gap: .75rem; align-items: baseline; flex-wrap: wrap; }
  .muted { color: var(--muted); font-size: .875rem; }
  .pill { font-size: .75rem; font-weight: 600; padding: .1rem .5rem; border-radius: 999px; border: 1px solid currentColor; }
  .bug { color: var(--bug); } .feature { color: var(--feature); }
  .up { color: var(--up); } .down { color: var(--down); }
  .error { color: var(--down); font-weight: 600; } .notice { color: var(--up); font-weight: 600; }
  ul.issues { list-style: none; margin: 0; padding: 0; }
  ul.issues li { padding: .6rem 0; border-top: 1px solid var(--line); }
  ul.issues li:first-child { border-top: 0; }
  .text { white-space: pre-wrap; overflow-wrap: anywhere; }
  label { display: block; font-weight: 600; margin: .75rem 0 .25rem; }
  input, textarea, select { width: 100%; font: inherit; padding: .45rem .6rem; border: 1px solid var(--line);
    border-radius: 6px; background: var(--bg); color: inherit; }
  textarea { min-height: 8rem; resize: vertical; }
  button, .button { font: inherit; font-weight: 600; padding: .45rem 1rem; border-radius: 6px; border: 0; cursor: pointer;
    background: var(--accent); color: var(--accent-text); text-decoration: none; display: inline-block; }
  button.link { background: none; color: var(--accent); padding: 0; font-weight: 400; }
  .actions { margin-top: 1rem; display: flex; gap: 1rem; align-items: center; }
  .timeline > div { border-top: 1px solid var(--line); padding: .75rem 0; }
  .images { display: flex; flex-wrap: wrap; gap: .5rem; margin-top: .5rem; }
  .images img { display: block; max-width: 240px; max-height: 180px; border: 1px solid var(--line);
    border-radius: 6px; }
  .files { margin: .5rem 0 0; padding-left: 1.25rem; }
  button.small { padding: .15rem .5rem; font-size: .8rem; }
  button:disabled { opacity: .45; cursor: not-allowed; }
  .bar { height: 6px; border-radius: 3px; background: var(--raised); overflow: hidden; margin: .75rem 0 .35rem; }
  .bar span { display: block; height: 100%; background: var(--accent); }
  ul.requests { list-style: none; padding: 0; margin: 0 0 .75rem; }
  .board { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: .75rem; }
  @media (max-width: 900px) { .board { grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); } }
  .board h3 { margin: 0 0 .4rem; }
  .node { display: grid; grid-template-columns: 30px 1fr; gap: .25rem .5rem; align-items: center; padding: .45rem .5rem;
    margin-bottom: .4rem; border: 1px solid var(--line); border-radius: 8px; background: var(--raised); font-size: .85rem; }
  .node .node-icon { width: 28px; height: 28px; color: var(--muted); }
  .node.taken { border-color: var(--accent); }
  .node.taken .node-icon { color: var(--accent); }
  .node.full { background: var(--soft); }
  .node.full .node-icon { color: var(--gold); }
  .node-buttons { grid-column: 2; display: flex; gap: .35rem; }
  .node-buttons form { margin: 0; }
  details.reset { margin-top: .75rem; }
  details.reset summary { cursor: pointer; color: var(--accent); }
  .tabs { display: flex; gap: .25rem; margin-bottom: .75rem; }
  .tabs a { padding: .3rem .75rem; border-radius: 6px; text-decoration: none; font-weight: 550; color: var(--muted); }
  .tabs a.here { color: var(--accent); background: var(--soft); }
  table.data { width: 100%; border-collapse: collapse; font-size: .9rem; }
  table.data th { text-align: left; color: var(--muted); font-weight: 600; font-size: .8rem; }
  table.data th, table.data td { padding: .35rem .5rem; border-bottom: 1px solid var(--line); vertical-align: middle; }
  .db-icon { display: inline-block; width: 24px; height: 24px; vertical-align: middle; }
  .db-small { display: inline-block; max-width: 40px; max-height: 40px; vertical-align: middle; }
  .db-large { max-width: 160px; max-height: 160px; }
  .db-picture { width: 75px; height: 100px; }
  .db-minimap { width: 200px; height: 200px; border-radius: 8px; border: 1px solid var(--line); }
  .db-head { display: flex; gap: 1.25rem; align-items: flex-start; flex-wrap: wrap; }
  .db-head > div { flex: 1; min-width: 240px; }
  table.data td.pic { width: 48px; text-align: center; }
  .db-head img { image-rendering: pixelated; }
  dl.facts { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: .25rem 1rem;
    margin: .5rem 0; }
  dl.facts div { min-width: 0; }
  dl.facts dt { color: var(--muted); font-size: .8rem; }
  dl.facts dd { margin: 0 0 .25rem; font-weight: 600; }
  .desc { background: var(--raised); border-radius: 8px; padding: .75rem 1rem; margin-top: .75rem; }
  @media (prefers-color-scheme: dark) { .desc span { filter: brightness(1.7); } }
`;

// Dates are rendered in UTC on the server and converted to the reader's local time in the browser.
const LOCAL_TIME_SCRIPT = `document.querySelectorAll("time").forEach(t => {
  t.textContent = new Date(t.dateTime).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" }); });`;

// An image pasted into a text box (a screenshot, say) is added to its form's file field. A clipboard that also holds
// text (Word and Excel add a picture of the selection) pastes as text.
const PASTE_SCRIPT = `document.querySelectorAll("textarea").forEach(area => area.addEventListener("paste", event => {
  const input = area.form && area.form.querySelector("input[type=file]");
  const pasted = [...event.clipboardData.files].filter(file => file.type.startsWith("image/"));
  if (!input || !pasted.length || event.clipboardData.types.includes("text/plain")) return;
  event.preventDefault();
  const files = new DataTransfer();
  [...input.files, ...pasted].forEach(file => files.items.add(file));
  input.files = files.files;
}));`;

function time(date: Date) {
  return html`<time datetime="${date.toISOString()}">${date.toISOString().slice(0, 16).replace("T", " ")} UTC</time>`;
}

// Images show as thumbnails, and other files as links that download them.
function fileList(files: Attachment[]) {
  const images = files.filter(isImage);
  const documents = files.filter((file) => !isImage(file));
  return html`${images.length
    ? html`<div class="images">${images.map((image) => html`<a href="/files/${image.id}" target="_blank">
        <img src="/files/${image.id}" alt="${image.name}" loading="lazy"></a>`)}</div>`
    : ""}${documents.length
    ? html`<ul class="files">${documents.map((file) =>
        html`<li><a href="/files/${file.id}">${file.name}</a></li>`)}</ul>`
    : ""}`;
}

function fileField() {
  return html`<label for="files">Attachments</label>
    <input id="files" name="files" type="file" multiple
      accept="image/png,image/jpeg,image/gif,image/webp,.pdf,.docx,.txt,.md">
    <p class="muted" style="margin: .25rem 0 0;">Up to ${MAX_FILES} files, ${MAX_FILE_MB} MB each: images, PDFs, Word
      documents (.docx) or text files (.txt, .md). You can also paste a screenshot into the text box.</p>`;
}

function kindPill(kind: Kind) {
  return html`<span class="pill ${kind}">${kind === "bug" ? "Bug" : "Feature"}</span>`;
}

/** The site's sections, in the order the top bar lists them; `signedIn` ones show only to a signed-in player. */
const NAV: { href: string; label: string; signedIn: boolean }[] = [
  { href: "/", label: "Home", signedIn: false },
  { href: "/hunt", label: "Hunt", signedIn: false },
  { href: "/adventures", label: "Adventures", signedIn: false },
  { href: "/database", label: "Database", signedIn: false },
  { href: "/guide", label: "Guide", signedIn: false },
  { href: "/characters", label: "Characters", signedIn: true },
  { href: "/paragon", label: "Paragon", signedIn: true },
  { href: "/records", label: "Records", signedIn: true },
  { href: "/board", label: "Board", signedIn: true },
  { href: "/updates", label: "Updates", signedIn: true },
  { href: "/download", label: "Download", signedIn: true },
];

const EMBLEM = html`<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor"
  d="M12 1.5 21 7v10l-9 5.5L3 17V7l9-5.5Zm0 4L7 8.6v6.8l5 3.1 5-3.1V8.6l-5-3.1Z"/></svg>`;

/**
 * The page around `content`. `path` marks the section the page belongs to in the top bar, and whether the
 * page gets the art strip (every page but home).
 */
export function layout(serverName: string, title: string, userid: string | null, content: unknown, path: string,
  refreshSeconds: number) {
  // Board items live under /issues.
  const section = path.startsWith("/issues/") ? "/board" : path.startsWith("/database/") ? "/database"
    : path.startsWith("/guide/") ? "/guide"
    : path.startsWith("/characters/") || path === "/storage" ? "/characters" : path;
  const here = (href: string) => section === href;
  return html`<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${title} · ${serverName}</title>
  ${refreshSeconds ? html`<meta http-equiv="refresh" content="${refreshSeconds}">` : ""}
  <style>${raw(STYLE)}</style>
</head>
<body>
  <header class="topbar"><div class="inner">
    <a class="brand" href="/">${EMBLEM}${serverName}</a>
    <input type="checkbox" id="menu-toggle">
    <label class="menu-button" for="menu-toggle">Menu</label>
    <nav class="site-nav" aria-label="Site">
      ${NAV.filter((item) => userid || !item.signedIn).map((item) =>
        html`<a href="${item.href}"${here(item.href) ? raw(' class="here" aria-current="page"') : ""}>${item.label}</a>`)}
    </nav>
    <form class="site-search" method="get" action="/database" role="search">
      <input name="q" placeholder="Search items" aria-label="Search the database's items">
    </form>
    <div class="who">
      ${userid
        ? html`<a href="/account">${userid}</a>
          <form method="post" action="/logout"><button class="link" type="submit">Sign out</button></form>`
        : html`<a class="button" href="/login">Sign in</a>`}
    </div>
  </div></header>
  ${path === "/" ? "" : html`<div class="strip" aria-hidden="true"></div>`}
  <main>${content}</main>
  <script>${raw(LOCAL_TIME_SCRIPT)}${raw(PASTE_SCRIPT)}</script>
</body>
</html>`;
}

export function loginPage(error: string | null, userid = "") {
  return html`<div class="card" style="max-width: 380px; margin: 3rem auto;">
    <h1>Sign in</h1>
    <p class="muted">Use your game account.</p>
    ${error ? html`<p class="error">${error}</p>` : ""}
    <form method="post" action="/login">
      <label for="userid">Username</label>
      <input id="userid" name="userid" value="${userid}" autocomplete="username" required autofocus>
      <label for="password">Password</label>
      <input id="password" name="password" type="password" autocomplete="current-password" required>
      <div class="actions"><button type="submit">Sign in</button></div>
    </form>
  </div>`;
}

function serverCard(servers: ServerState[], online: OnlineCharacter[] | number) {
  return html`<div class="card">
    <h2>Server</h2>
    <div class="row">
      ${servers.map((s) => html`<span><span class="${s.up ? "up" : "down"}">●</span> ${s.name} ${s.up ? "up" : "down"}</span>`)}
    </div>
    <p class="muted" style="margin-bottom: 0;">
      ${typeof online === "number"
        ? online === 0 ? "Nobody is online." : `${online} ${online === 1 ? "character is" : "characters are"} online.`
        : online.length
        ? html`Online: ${online.map((c, i) => html`${i ? ", " : ""}${classIcon(c.classId)}<strong>${c.name}</strong>
            (${jobName(c.classId)} ${c.baseLevel}/${c.jobLevel}${c.power === null ? "" : `, power ${c.power}`},
            ${c.map})`)}`
        : "Nobody is online."}
    </p>
  </div>`;
}

/** A link to a section, with `item`'s icon from the game. */
function tile(href: string, title: string, text: string, item: DbItem | undefined) {
  return html`<a class="card tile" href="${href}"><span class="tile-icon">${item?.icon ? html`<img
    src="/img/item/${item.icon}.png" alt="" width="24" height="24">` : ""}</span><h2>${title}</h2><p>${text}</p></a>`;
}

/** A character's class icon, from the game's party window. */
export function classIcon(classId: number) {
  return html`<img class="class-icon" src="/img/class/${classId}.png" alt="" width="20" height="20">`;
}

/** The home page's banner: the site's art, with the page's heading and anything else over its foot. */
function banner(content: unknown) {
  return html`<section class="banner">
    <img src="/static/hero-1916.jpg" srcset="/static/hero-960.jpg 960w, /static/hero-1916.jpg 1916w"
      sizes="(max-width: 1100px) 100vw, 1100px" width="1916" height="821" alt="">
    <div class="banner-text">${content}</div>
  </section>`;
}

/** The front page for a visitor who isn't signed in: what's open to everyone, and the server's state. */
export function welcomePage(serverName: string, servers: ServerState[], onlineCount: number, database: Database) {
  return html`${banner(html`<h1>${serverName}</h1>
    <p class="lead">A pre-renewal server with five story acts, Ventures and a Paragon endgame. Sign in with your game
      account to see your characters, the request board and the downloads.</p>
    <a class="button" href="/login">Sign in</a>`)}
  <div class="grid">
    ${tile("/hunt", "Hunt planner", "Where every unique, set piece and card drops, and how strong you need to be there.",
      database.item.get(616))}
    ${tile("/adventures", "Adventures", "The Ventures: where to start each one, its uniques and its five stars.",
      database.item.get(7444))}
    ${tile("/database", "Database", "Every item and monster: stats, drop chances and where each monster spawns.",
      database.item.get(1550))}
  </div>
  ${serverCard(servers, onlineCount)}`;
}

/** How many releases and board items the home page shows. */
const HOME_RELEASES = 3;
const HOME_ISSUES = 5;

/** The front page for a signed-in player: the server, the newest releases and the board's latest activity. */
export function homePage(userid: string, servers: ServerState[], online: OnlineCharacter[], updates: Updates,
  issues: Issue[], database: Database) {
  const active = issues.filter((issue) => !isClosed(issue.status)).slice(0, HOME_ISSUES);
  return html`${banner(html`<h1 style="margin: 0;">Welcome back, <span>${userid}</span></h1>`)}
  <div class="grid">
    ${tile("/paragon", "Paragon", "Your characters' Paragon levels, XP and board.", database.item.get(1000))}
    ${tile("/hunt", "Hunt planner", "Where every unique, set piece and card drops.", database.item.get(616))}
    ${tile("/adventures", "Adventures", "The Ventures with your account's stars and best times.",
      database.item.get(7444))}
    ${tile("/records", "Records", "The highest Paragon levels and best Waystone clears.", database.item.get(2235))}
    ${tile("/database", "Database", "Every item and monster: stats, drop chances and where each monster spawns.",
      database.item.get(1550))}
  </div>
  ${serverCard(servers, online)}
  <div class="card">
    <div class="row" style="margin-bottom: .5rem;">
      <h2 style="margin-right: auto;">Recently released</h2><a href="/updates">All updates</a>
    </div>
    ${updates.released.length ? releaseList(updates.released.slice(0, HOME_RELEASES)) : NOTHING_RECORDED}
  </div>
  <div class="card">
    <div class="row" style="margin-bottom: .5rem;">
      <h2 style="margin-right: auto;">Board activity</h2><a href="/board">The whole board</a>
    </div>
    ${active.length ? issueList(active) : html`<p class="muted">Nothing open on the board.</p>`}
  </div>`;
}

function releaseList(released: Updates["released"]) {
  return html`<ul class="issues">${released.map((release) => html`<li>
      <div>${release.subject}</div>
      <div class="muted">${time(release.date)}</div>
    </li>`)}</ul>`;
}

function issueList(issues: Issue[]) {
  return html`<ul class="issues">${issues.map((issue) => html`<li>
      <div class="row">
        ${kindPill(issue.kind)}
        <a href="/issues/${issue.id}">${issue.title}</a>
      </div>
      <div class="muted">#${issue.id} · ${statusLabel(issue.status)} · ${issue.authorName} · updated ${time(issue.updatedAt)}</div>
    </li>`)}</ul>`;
}

export function boardPage(issues: Issue[], showClosed: boolean) {
  const shown = issues.filter((issue) => showClosed || !isClosed(issue.status));
  const closedCount = issues.filter((issue) => isClosed(issue.status)).length;
  return html`<div class="card">
      <div class="row" style="margin-bottom: .5rem;">
        <h1 style="margin: 0 auto 0 0;">Bugs and requests</h1>
        <a href="${showClosed ? "/board" : "/board?closed=1"}">${showClosed ? "Hide closed" : `Show closed (${closedCount})`}</a>
        <a class="button" href="/issues/new">New</a>
      </div>
      ${shown.length ? issueList(shown) : html`<p class="muted">Nothing here yet.</p>`}
    </div>`;
}

export function newIssuePage(error: string | null, values: { kind?: string; title?: string; body?: string } = {}) {
  return html`<div class="card">
    <h1>New bug or request</h1>
    ${error ? html`<p class="error">${error}</p>` : ""}
    <form method="post" action="/issues" enctype="multipart/form-data">
      <label for="kind">Type</label>
      <select id="kind" name="kind">
        <option value="bug" ${values.kind === "feature" ? "" : "selected"}>Bug: something is broken</option>
        <option value="feature" ${values.kind === "feature" ? "selected" : ""}>Feature: something to add or change</option>
      </select>
      <label for="title">Title</label>
      <input id="title" name="title" maxlength="200" value="${values.title ?? ""}" required>
      <label for="body">Details</label>
      <textarea id="body" name="body" placeholder="What happened, where (map, NPC, skill), and what you expected.">${values.body ?? ""}</textarea>
      ${fileField()}
      <div class="actions"><button type="submit">Submit</button><a href="/board">Cancel</a></div>
    </form>
  </div>`;
}

export function issuePage({ issue, comments, files }: IssueWithComments, error: string | null) {
  return html`<p><a href="/board">← Board</a></p>
  <div class="card">
    <div class="row">${kindPill(issue.kind)}<h1 style="margin: 0;">${issue.title}</h1></div>
    <p class="muted">#${issue.id} · <strong>${statusLabel(issue.status)}</strong> · opened by ${issue.authorName} ${time(issue.createdAt)}</p>
    <div class="text">${issue.body || html`<span class="muted">No details.</span>`}</div>
    ${fileList(files.filter((file) => file.commentId === null))}
  </div>
  ${comments.length
    ? html`<div class="card timeline">${comments.map((comment) => html`<div>
        <div class="muted">
          <strong>${comment.authorName}</strong>
          ${comment.statusTo ? html` moved this to <strong>${statusLabel(comment.statusTo)}</strong>` : ""}
          · ${time(comment.createdAt)}
        </div>
        ${comment.body ? html`<div class="text">${comment.body}</div>` : ""}
        ${fileList(files.filter((file) => file.commentId === comment.id))}
      </div>`)}</div>`
    : ""}
  <div class="card">
    <h2>Add a comment</h2>
    ${error ? html`<p class="error">${error}</p>` : ""}
    <form method="post" action="/issues/${issue.id}/comments" enctype="multipart/form-data">
      <textarea name="body" aria-label="Comment"></textarea>
      ${fileField()}
      <label for="status">Status</label>
      <select id="status" name="status">
        ${STATUSES.map((status: Status) =>
          html`<option value="${status}" ${status === issue.status ? "selected" : ""}>${statusLabel(status)}</option>`)}
      </select>
      <div class="actions"><button type="submit">Post</button></div>
    </form>
  </div>`;
}

export function accountPage(userid: string, isGm: boolean, error: string | null, notice: string | null) {
  return html`<div class="card" style="max-width: 420px;">
    <h1>${userid}</h1>
    ${isGm ? html`<p><a href="/accounts/new">Create a game account</a></p>` : ""}
    <h2>Change password</h2>
    <p class="muted">This is also your game password. Other signed-in browsers will be signed out.</p>
    ${error ? html`<p class="error">${error}</p>` : ""}
    ${notice ? html`<p class="notice">${notice}</p>` : ""}
    <form method="post" action="/account/password">
      <label for="current">Current password</label>
      <input id="current" name="current" type="password" autocomplete="current-password" required>
      <label for="next">New password</label>
      <input id="next" name="next" type="password" autocomplete="new-password" required>
      <label for="confirm">New password again</label>
      <input id="confirm" name="confirm" type="password" autocomplete="new-password" required>
      <div class="actions"><button type="submit">Change password</button></div>
    </form>
  </div>`;
}

/** The GM page that creates player accounts. After a creation, `created` shows the new password, once. */
export function newAccountPage(error: string | null, form: { userid?: string; sex?: string } = {},
  created: { userid: string; password: string } | null = null) {
  return html`<div class="card" style="max-width: 420px;">
    <h1>Create a game account</h1>
    ${created ? html`<p class="notice">Created ${created.userid}.</p>
      <p>Password: <code>${created.password}</code></p>
      <p class="muted">Copy it now: it isn't shown again. They can change it after signing in here, by clicking their
        username at the top.</p>` : ""}
    ${error ? html`<p class="error">${error}</p>` : ""}
    <form method="post" action="/accounts">
      <label for="userid">Username</label>
      <input id="userid" name="userid" value="${form.userid ?? ""}" autocomplete="off" required>
      <p class="muted">4-23 letters, digits or underscores. It's used to sign in to the game and this site.</p>
      <label for="sex">Character gender</label>
      <select id="sex" name="sex">
        <option value="M" ${form.sex === "F" ? "" : "selected"}>Male</option>
        <option value="F" ${form.sex === "F" ? "selected" : ""}>Female</option>
      </select>
      <p class="muted">Every character on the account uses it.</p>
      <div class="actions"><button type="submit">Create account</button></div>
    </form>
  </div>`;
}

const DOWNLOAD_DESCRIPTIONS: Record<string, string> = {
  "client.zip": "The full game client with the launcher. Start here.",
  "Launcher.exe": "Just the launcher, if it gets updated. Replace the one in your client folder.",
};

export function downloadPage(serverName: string, files: DownloadFile[]) {
  return html`<div class="card">
    <h1>Download</h1>
    ${files.length
      ? html`<ul class="issues">${files.map((file) => html`<li>
          <div class="row"><a href="/downloads/${encodeURIComponent(file.name)}">${file.name}</a>
            <span class="muted">${formatSize(file.size)} · updated ${time(file.modifiedAt)}</span></div>
          ${DOWNLOAD_DESCRIPTIONS[file.name] ? html`<div class="muted">${DOWNLOAD_DESCRIPTIONS[file.name]}</div>` : ""}
        </li>`)}</ul>`
      : html`<p class="muted">Nothing to download yet.</p>`}
  </div>
  <div class="card">
    <h2>Installing</h2>
    <ol>
      <li>Create an empty folder for the game, such as <code>C:\\Games\\${serverName}</code>. Avoid Program Files,
        which Windows protects from updates.</li>
      <li><strong>Before downloading</strong>, exclude that folder from Windows Security. Windows flags the game's
        modified client (usually as "Trojan:Win32/Malgent", a generic detection that's common for these clients) and
        deletes it. Open <em>Windows Security</em> → <em>Virus &amp; threat protection</em> → <em>Manage settings</em>
        (under Virus &amp; threat protection settings) → <em>Add or remove exclusions</em> → <em>Add an exclusion</em>
        → <em>Folder</em>, and pick the folder.</li>
      <li>Download <strong>client.zip</strong>. Before opening it, right-click it → <em>Properties</em>, tick
        <em>Unblock</em> at the bottom, and click <em>OK</em>. Otherwise Windows marks every extracted file as
        downloaded from the internet, and can refuse to start the game without saying why.</li>
      <li>Extract client.zip <strong>straight into the game folder</strong>. Extracting into Downloads first lets
        Windows delete the game there.</li>
      <li>Run <strong>Launcher.exe</strong> from that folder. The first time, Windows may say
        "Windows protected your PC" because the launcher isn't code-signed: choose <em>More info</em>, then
        <em>Run anyway</em>.</li>
      <li>Always start the game with <strong>Launcher.exe</strong>. It downloads any updates, then opens the game.</li>
    </ol>
  </div>
  <div class="card">
    <h2>Fixing a missing game</h2>
    <p>If the launcher says the game is missing, Windows Security removed it. Add the exclusion from step 2, then open
      client.zip again and copy the file ending in <code>_Ragexe_….exe</code> into the game folder. Alternatively, in
      Windows Security → <em>Protection history</em>, open the item and choose <em>Restore</em>, though it may restore
      to wherever you first extracted the zip.</p>
    <p>If the game won't start and Windows says the operation was canceled, without asking you anything, right-click
      the <code>_Ragexe_….exe</code> file → <em>Properties</em> → tick <em>Unblock</em> → <em>OK</em>. The launcher
      does this for you, so this only matters when starting the game some other way.</p>
  </div>
  <div class="card">
    <h2>Small text on high-resolution screens</h2>
    <p>The game draws its interface at a fixed pixel size, so it can look tiny on a laptop or 4K screen. To have
      Windows scale the game window up: right-click the <code>_Ragexe_….exe</code> file → <em>Properties</em> →
      <em>Compatibility</em> → <em>Change high DPI settings</em>, tick <em>Override high DPI scaling behavior</em>,
      and set <em>Scaling performed by</em> to <em>System</em>. It's slightly blurry but much easier to read.</p>
    <p>Alternatively, run <strong>Setup.exe</strong> and play full screen at a lower resolution. Setup is in Korean:
      해상도 is the resolution, the first checkbox under it is full screen, and the leftmost button at the bottom is
      OK.</p>
  </div>`;
}

const NOTHING_RECORDED = html`<p class="muted">Nothing recorded yet.</p>`;

function roadmapCard(title: string, lines: string[]) {
  return html`<div class="card">
    <h2>${title}</h2>
    ${lines.length
      ? html`<ul>${lines.map((line) => html`<li>${splitIssueReferences(line).map((part) =>
          typeof part === "number" ? html`<a href="/issues/${part}">#${part}</a>` : part)}</li>`)}</ul>`
      : NOTHING_RECORDED}
  </div>`;
}

export function updatesPage({ released, roadmap }: Updates, waiting: Issue[]) {
  return html`<div class="card">
    <h1>Recently released</h1>
    ${released.length ? releaseList(released) : NOTHING_RECORDED}
  </div>
  ${roadmapCard("In progress", roadmap.inProgress)}
  ${roadmapCard("Next", roadmap.next)}
  <div class="card">
    <h2>${statusLabel("awaiting_feedback")}</h2>
    <p class="muted">Board items waiting on an answer from the player who posted them.</p>
    ${waiting.length
      ? html`<ul class="issues">${waiting.map((issue) => html`<li>
          <div class="row">${kindPill(issue.kind)}<a href="/issues/${issue.id}">${issue.title}</a></div>
          <div class="muted">#${issue.id} · ${issue.authorName} · updated ${time(issue.updatedAt)}</div>
        </li>`)}</ul>`
      : html`<p class="muted">Nothing is awaiting feedback.</p>`}
  </div>`;
}

/** The hunt planner shows this many matching items at most; a wider search asks for more of the name. */
export const HUNT_RESULTS = 20;

/** A place's name, with its act and recommended power when it has them. */
export function huntPlace(place: HuntPlace) {
  const details = [place.act === null ? "" : `Act ${place.act}`, place.power === null ? "" : `power ${place.power}`]
    .filter(Boolean);
  return details.length ? `${place.name} (${details.join(", ")})` : place.name;
}

function huntItem(item: HuntItem, tiers: string[]) {
  const what = item.kind === "card"
    ? "Card"
    : `Tier ${item.tier} ${tiers[item.tier ?? 0]} ${item.kind === "unique" ? "unique" : "set piece"}`;
  const roll = item.roll;
  return html`<div class="card">
    <h2>${item.name}</h2>
    <p class="muted">${what}</p>
    ${roll
      ? html`<p>Drops from any monster of level ${roll.low}${roll.high >= 999 ? " and up" : ` to ${roll.high}`}.
          ${roll.places.length ? "The easiest places for it:" : ""}</p>
        ${roll.places.length
          ? html`<ul class="files">${roll.places.map((place) => html`<li>${huntPlace(place)}</li>`)}</ul>`
          : ""}
        ${roll.total > roll.places.length
          ? html`<p class="muted">And ${roll.total - roll.places.length} more places with stronger monsters.</p>`
          : ""}`
      : ""}
    ${item.monsters
      ? html`<p>${item.monsters.length === 1 ? "Dropped by:" : "Dropped by these monsters:"}</p>
        <ul class="files">${item.monsters.map((monster) => html`<li>
          ${monster.name} (level ${monster.level}${monster.boss ? ", boss" : ""}): ${monster.chance}% each kill,
          ${monster.places.length ? html`in ${monster.places.map(huntPlace).join(", ")}` : "not on any hunting map"}${
            monster.total > monster.places.length
              ? html`, and ${monster.total - monster.places.length} more places` : ""}
        </li>`)}</ul>`
      : ""}
    ${item.event ? html`<p>${item.event.text}. Event maps: ${item.event.places.map(huntPlace).join(", ")}.</p>` : ""}
    ${item.crafted ? html`<p>${item.crafted.text}. Where to go: ${huntPlace(item.crafted.place)}.</p>` : ""}
    ${item.marks ? html`<p class="muted">Also in the Cash Shop for ${item.marks} Marks.</p>` : ""}
  </div>`;
}

export function huntPage(data: HuntData, search: string, found: HuntItem[]) {
  return html`<div class="card">
    <h1>Hunt planner</h1>
    <form method="get" action="/hunt" class="row">
      <input name="q" value="${search}" placeholder="Part of a unique's, set piece's or card's name"
        aria-label="Item name" style="flex: 1; width: auto;" autofocus>
      <button type="submit">Search</button>
    </form>
    ${search
      ? html`<p class="muted">${found.length === 0
          ? `No unique, set piece or card has "${search}" in its name.`
          : found.length > HUNT_RESULTS
          ? `${found.length} items match. Showing the first ${HUNT_RESULTS}: type more of the name to narrow it down.`
          : `${found.length} ${found.length === 1 ? "item matches" : "items match"}.`}</p>`
      : html`<p class="muted">Find where any unique, set piece or card drops and how strong you need to be there.
          Power uses the same scale as @power in the game. Uniques and set pieces drop from any monster in their level
          range, and each one's tier says how rare it is:
          ${data.tiers.slice(1).map((name, i) => `Tier ${i + 1} ${name}`).join(", ")}. In the game, @hunt shows a
          shorter version.</p>`}
  </div>
  ${found.slice(0, HUNT_RESULTS).map((item) => huntItem(item, data.tiers))}`;
}

/** A time in seconds as minutes and seconds (4:07), as the game shows it. */
function runTime(seconds: number) {
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
}

function ventureRecord(record: VentureRecord | undefined) {
  if (!record?.clears) return "Your account hasn't cleared it yet.";
  return [`Your account has cleared it ${record.clears === 1 ? "once" : `${count(record.clears)} times`}`,
    record.bestTime ? `best time ${runTime(record.bestTime)}` : "",
    record.bestTier ? `best Empowered clear at Tier ${record.bestTier}` : ""].filter(Boolean).join(", ") + ".";
}

/** A bit for each of a Venture's stars the account has earned. */
export function earnedStars(record: VentureRecord | undefined) {
  // As the game's star list (F_VenStars): a clear from before stars came in counts as the first.
  return (record?.stars ?? 0) | (record?.clears ? 1 : 0);
}

/** "best clear Tier 5, Nightmare guardian slain 3 times": an account's Waystone records. */
export function waystoneText(bestTier: number, guardianKills: number) {
  return `best clear Tier ${bestTier}${guardianKills === 0 ? ""
    : `, Nightmare guardian slain ${guardianKills === 1 ? "once" : `${count(guardianKills)} times`}`}`;
}

/** A Venture's card, with the account's stars and records when `signedIn`, and its boss's `picture` from the game. */
function ventureCard(venture: Venture, record: VentureRecord | undefined, signedIn: boolean,
  picture: number | undefined) {
  const earned = earnedStars(record);
  const starCount = venture.stars.filter((_, i) => earned & (1 << i)).length;
  const unique = (item: { name: string }) =>
    html`<a href="/hunt?q=${encodeURIComponent(item.name)}">${item.name}</a>`;
  return html`<div class="card">
    ${picture ? html`<img class="venture-boss" src="/img/monster/${picture}.png" alt="">` : ""}
    <h2>${venture.name}</h2>
    <p>Opened by <strong>${venture.npc}</strong> in ${venture.place}${
      venture.act === null ? "" : ` (Act ${venture.act})`}.
      ${venture.waypoint ? `${venture.npc} offers it once you've found ${venture.waypoint.name}.` : ""}
      ${venture.levels
        ? `Levels ${venture.levels[0]} to ${venture.levels[1]}, recommended power ${venture.power}. At Paragon, once
          you can open Waystones, you can also run it Empowered at Waystone tiers 1 to 5.`
        : `Paragon only: once you can open Waystones, you can run it at Waystone tiers 1 to 5. Each tier is as hard as
          a Waystone of the same tier.`}</p>
    <ul class="files">
      <li>Length: ${venture.length.toLowerCase()}</li>
      <li>Known for: ${venture.knownFor}</li>
      <li>Play style: ${venture.style.toLowerCase()}</li>
      <li>Its own uniques: ${venture.uniques.map(unique).reduce((list, link, i, all) =>
        html`${list}${i === 0 ? "" : i === all.length - 1 ? " and " : ", "}${link}`, html``)}, and ${
        unique(venture.chase)} from an Empowered run's boss</li>
    </ul>
    <h3>${signedIn ? `Stars: ${starCount} of 5` : "Stars"}</h3>
    <ul class="files">${venture.stars.map((text, i) => html`<li>${earned & (1 << i)
      ? html`<strong>${text}</strong> (earned)` : text}</li>`)}</ul>
    ${signedIn ? html`<p class="muted">${ventureRecord(record)}</p>` : ""}
  </div>`;
}

/** The Guide page: every guide, with its summary. */
export function guideIndexPage(guides: Guide[]) {
  return html`<div class="card">
    <h1>Guide</h1>
    <p class="lead">How the server's own systems work, from your first camp on.</p>
  </div>
  ${guides.map((guide) => html`<a class="card character" href="/guide/${guide.slug}"><h2>${guide.title}</h2>
    <p class="muted">${raw(guide.summary)}</p></a>`)}`;
}

/** One guide's page. */
export function guidePage(guide: Guide) {
  return html`<div class="card guide">
    <p class="muted"><a href="/guide">Guide</a></p>
    <h1>${guide.title}</h1>
    ${raw(guide.html)}
  </div>`;
}

/** The Ventures; `records` is null for a visitor who isn't signed in. */
export function adventuresPage(data: AdventureData, records: VentureRecord[] | null, database: Database) {
  return html`<div class="card">
    <h1>Adventures</h1>
    <p class="muted">Ventures are runs with a story, a boss of their own and five stars each. All five stars give a
      title, a statue in the Guild Hall and a costume at the Hatter. In the game, @adventure lists the ones your
      character can run now, and the Adventure Boards in every camp and in the Guild Hall list them all with your
      stars.</p>
  </div>
  ${data.ventures.map((venture) =>
    ventureCard(venture, records?.find((r) => r.venture === venture.id), records !== null,
      database.monster.get(venture.boss)?.picture))}`;
}

const REACHING_PARAGON = "A character reaches Paragon at base level 99 on a transcendent second class, or at base " +
  "level 99 and the top job level on a class that can't be reborn.";

export function count(n: number) {
  return n.toLocaleString("en-US");
}

function powerText(power: number | null) {
  return power === null ? "" : `, power ${power}`;
}

export function recordsPage(ladder: ParagonCharacter[], waystones: WaystoneRecord[], data: ParagonData) {
  return html`<div class="card">
    <h1>Records</h1>
    <p class="muted">The highest Paragon levels and the best Waystone clears on the server. Waystone records belong
      to the whole account, so each account is listed under its character with the most Paragon levels.</p>
  </div>
  <div class="card">
    <h2>Paragon</h2>
    ${ladder.length
      ? html`<ul class="issues">${ladder.map((c, i) => html`<li class="row">
          <span>${i + 1}. ${classIcon(c.classId)}<strong>${c.name}</strong></span>
          <span class="muted">${jobName(c.classId)}, Paragon level ${paragonLevel(data, c.level, c.xp)}${
            powerText(c.power)}</span>
        </li>`)}</ul>`
      : html`<p class="muted">No one has a Paragon level yet. ${REACHING_PARAGON}</p>`}
  </div>
  <div class="card">
    <h2>Waystones</h2>
    ${waystones.length
      ? html`<ul class="issues">${waystones.map((r, i) => html`<li class="row">
          <span>${i + 1}. ${classIcon(r.classId)}<strong>${r.name}</strong></span>
          <span class="muted">${jobName(r.classId)}, ${waystoneText(r.bestTier, r.guardianKills)}</span>
        </li>`)}</ul>`
      : html`<p class="muted">No one has cleared a Waystone yet. The Star Atlas in the Guild Hall opens them for
          characters at Paragon who have beaten Act 5.</p>`}
  </div>`;
}

/** A request's line under its character's board: what the game did with it, or that it's waiting. */
function requestLine(request: WebRequest, online: boolean, name: string) {
  if (request.state === "pending") {
    return html`<li class="muted">${online ? "Sent: the game applies it in a few seconds." : `Sent: the game applies
      it when ${name} logs in.`}</li>`;
  }
  return html`<li class="${request.state === "done" ? "notice" : "error"}">${request.message}
    <span class="muted">${time(request.createdAt)}</span></li>`;
}

function paragonNode(c: OwnParagonCharacter, data: ParagonData, index: number, free: number) {
  const node = data.nodes[index];
  const points = c.ranks[index] ?? 0;
  const room = node.max - points;
  const spend = (count: number, label: string) => html`<form method="post" action="/paragon/${c.charId}/spend">
      <input type="hidden" name="node" value="${index}"><input type="hidden" name="points" value="${count}">
      <button class="small" type="submit"
        aria-label="${`${label} ${count === 1 ? "point" : "points"} on ${nodeText(node, 1)} per point`}">${label}</button>
    </form>`;
  return html`<div class="node${points ? " taken" : ""}${room ? "" : " full"}">
    ${nodeIcon(node.text)}
    <div class="node-text">
      <div>${points ? nodeText(node, points) : `${nodeText(node, 1)} per point`}</div>
      <div class="muted">${points} / ${node.max}</div>
    </div>
    ${free && room ? html`<div class="node-buttons">${spend(1, "+1")}${
      Math.min(free, room) > 1 ? spend(Math.min(free, room), `+${Math.min(free, room)}`) : ""}</div>` : ""}
  </div>`;
}

function paragonCard(c: OwnParagonCharacter, data: ParagonData, requests: WebRequest[], marks: number,
  nowSeconds: number) {
  const level = paragonLevel(data, c.level, c.xp);
  const spent = c.ranks.reduce((sum, points) => sum + points, 0);
  const free = Math.max(0, level - spent);
  const into = c.xp - paragonTotal(data, level);
  const need = paragonNeed(data, level + 1);
  const percent = Math.floor(into * 100 / need);
  const perPath = data.nodes.length / data.paths.length;
  const cost = resetCost(c, nowSeconds);
  return html`<div class="card" id="c${c.charId}">
    <div class="row">
      <h2 style="margin: 0;">${classIcon(c.classId)}${c.name}</h2>
      <span class="muted">${jobName(c.classId)}, Paragon level ${level} of ${data.cap}${powerText(c.power)}${
        c.online ? ", online" : ""}</span>
    </div>
    ${level < data.cap
      ? html`<div class="bar" role="img" aria-label="${percent}% of the way to level ${level + 1}">
          <span style="width: ${Math.min(100, percent)}%"></span></div>
        <p class="muted">Paragon XP toward level ${level + 1}: ${count(into)} of ${count(need)}
          (${percent}%).${c.rested > 0
            ? ` Rested: the next ${count(c.rested)} Paragon XP from kills counts double.` : ""}</p>`
      : html`<p class="muted">At the level cap. Paragon XP keeps banking for when the cap rises: ${count(into)} so
          far.</p>`}
    <p><strong>${free}</strong> ${free === 1 ? "point" : "points"} to spend, ${spent} of ${level} spent.</p>
    ${requests.length ? html`<ul class="requests">${requests.map((r) => requestLine(r, c.online, c.name))}</ul>` : ""}
    <div class="board">${data.paths.map((path, p) => {
      const inPath = c.ranks.slice(perPath * p, perPath * (p + 1)).reduce((sum, points) => sum + (points ?? 0), 0);
      return html`<section>
        <h3>${path} <span class="muted">${inPath} ${inPath === 1 ? "point" : "points"}</span></h3>
        ${Array.from({ length: perPath }, (_, i) => paragonNode(c, data, perPath * p + i, free))}
      </section>`;
    })}</div>
    ${spent
      ? html`<details class="reset">
          <summary>Reset points</summary>
          <p>${cost
            ? `Resetting gives back every point for ${cost} Marks. You have ${count(marks)}.`
            : `Resetting gives back every point. It's free ${FREE_RESETS - c.resets} more
              ${FREE_RESETS - c.resets === 1 ? "time" : "times"}, then it costs Marks.`}</p>
          <form method="post" action="/paragon/${c.charId}/reset">
            <input type="hidden" name="cost" value="${cost}">
            <button type="submit"${cost > marks ? raw(" disabled") : ""}>Reset ${c.name}'s points</button>
          </form>
        </details>`
      : ""}
  </div>`;
}

/**
 * The account's characters at Paragon, each with its board. `requests` holds the account's latest requests;
 * `error` explains a request the site refused.
 */
export function paragonPage(characters: OwnParagonCharacter[], data: ParagonData, requests: WebRequest[],
  marks: number, nowSeconds: number, error: string | null = null) {
  return html`<div class="card">
    <h1>Your Paragon</h1>
    <p class="lead">${REACHING_PARAGON} From then on base EXP banks as Paragon XP, and each Paragon level gives a
      point to spend on the Paragon board's five paths. Spend points here or with @paragon in the game. Rested XP on
      this page is from each character's last login.</p>
    ${error ? html`<p class="error">${error}</p>` : ""}
  </div>
  ${characters.length
    ? characters.map((c) => paragonCard(c, data,
      requests.filter((r) => r.charId === c.charId).slice(0, REQUESTS_SHOWN), marks, nowSeconds))
    : html`<div class="card"><p class="muted">None of your characters has reached Paragon yet.</p></div>`}`;
}

/** How many of a character's latest requests its board lists. */
const REQUESTS_SHOWN = 3;

export function messagePage(title: string, message: string) {
  return html`<div class="card"><h1>${title}</h1><p>${message}</p><p><a href="/">Back to the home page</a></p></div>`;
}
