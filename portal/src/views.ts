import { html, raw } from "hono/html";
import { actName } from "./acts.ts";
import type { IssueWithComments } from "./digest.ts";
import { formatSize, type DownloadFile } from "./downloads.ts";
import type { AdventureData, AdventureItem, Venture } from "./adventures.ts";
import type { Database } from "./database.ts";
import type { Guide } from "./guides.ts";
import type { HuntPlace } from "./hunt.ts";
import { isImage, MAX_FILE_MB, MAX_FILES, type Attachment } from "./files.ts";
import { isClosed, STATUSES, statusLabel, type Issue, type Kind, type Status } from "./issues.ts";
import { jobName } from "./jobs.ts";
import type { ServerState } from "./probe.ts";
import type { EventState } from "./events.ts";
import { riftDate } from "./rifts.ts";
import type { OnlineCharacter, ParagonCharacter, VentureRecord, WaystoneRecord, WebRequest } from "./store.ts";
import { splitIssueReferences, type Updates } from "./updates.ts";

const STYLE = `
  :root { color-scheme: light dark; --bg: #eef4f1; --sky: #b9d9f6; --leaf: #3f7d32; --arcane: #6d45c2;
    --card: #fffdf8; --raised: #f7f2e8;
    --text: #1d2433; --muted: #5b6476; --line: #e2dccf; --accent: #2a62c4; --accent-text: #fff; --soft: #e2ebfa;
    --heading: #1c4597; --gold: #b07812; --bar-top: #395588; --bar-bottom: #406294; --bug: #c2410c; --feature: #6d28d9;
    --up: #15803d; --down: #b91c1c; --shadow: 0 1px 3px rgb(40 60 100 / 12%); }
  @media (prefers-color-scheme: dark) { :root { --bg: #0d1220; --sky: #1b2c4f; --card: #151b2b; --raised: #1c2335;
    --leaf: #7cc46a; --arcane: #b9a0f5; --text: #e6e9f0; --muted: #9aa3b6; --line: #29314a; --accent: #86adff;
    --accent-text: #0d1220; --soft: #1f2c4d;
    --heading: #b5cbff; --gold: #f0c060; --bar-top: #243a66; --bar-bottom: #18284a; --bug: #fb923c;
    --feature: #c4b5fd; --up: #4ade80; --down: #f87171; --shadow: none; } }
  @font-face { font-family: "Marcellus"; src: url(/static/fonts/Marcellus-Regular.ttf) format("truetype");
    font-display: swap; }
  @font-face { font-family: "Playfair"; src: url(/static/fonts/PlayfairDisplay-Italic.ttf) format("truetype");
    font-style: italic; font-weight: 400 900; font-display: swap; }
  :root { --serif: "Marcellus", Georgia, serif; --display: "Playfair", Georgia, serif; --bar-h: 3.4rem; }
  * { box-sizing: border-box; }
  body { margin: 0; font: 15px/1.55 system-ui, sans-serif; color: var(--text);
    background: linear-gradient(180deg, var(--sky) 0, var(--bg) 420px) no-repeat, var(--bg); }
  .page-head { position: relative; height: 190px; overflow: hidden; border-bottom: 2px solid var(--gold);
    background: linear-gradient(90deg, rgb(12 28 64 / 72%), rgb(12 28 64 / 25%) 55%, transparent),
      url(/static/hero-1916.jpg) 50% 15% / cover; }
  @media (max-width: 960px) { .page-head { background-image: linear-gradient(90deg, rgb(12 28 64 / 72%),
    rgb(12 28 64 / 25%) 55%, transparent), url(/static/hero-960.jpg); } }
  .page-head .inner { position: relative; max-width: 1100px; margin: 0 auto; padding: 2.2rem 1rem 0; }
  .head-text { display: inline-flex; flex-direction: column; align-items: center; text-align: center; }
  .flourish { width: 300px; max-width: 100%; height: 16px; margin: .3rem 0 0; fill: none; stroke: #ffd76a;
    stroke-width: 1.4; stroke-linecap: round; filter: drop-shadow(0 1px 1px rgb(20 40 90 / 85%)); }
  .flourish .gem, .flourish circle { fill: #ffd76a; }
  .page-head h1, .page-head .band-title { margin: 0; font: 2.6rem/1.1 var(--serif); color: #fff;
    text-shadow: 0 2px 0 #1d2f5e, 0 0 8px rgb(20 40 90 / 70%), 0 0 2px #1d2f5e; }
  .page-head p:not(.band-title) { margin: .5rem 0 0; max-width: 32rem; color: #fff; font-size: 1rem;
    text-shadow: 0 1px 2px rgb(20 40 90 / 90%), 0 0 6px rgb(20 40 90 / 60%); }
  .page-head + main { margin-top: 1.25rem; }
  .page-head + main::before { content: ""; display: block; width: 12px; height: 12px; margin: calc(-1.25rem - 8px)
    auto calc(1.25rem - 8px); background: #ffd76a; border: 2px solid var(--bg); transform: rotate(45deg); }
  @media (max-width: 700px) { .page-head { height: auto; min-height: 120px; padding-bottom: 1.25rem; }
    .page-head .inner { padding-top: 1.5rem; } .page-head h1, .page-head .band-title { font-size: 2rem; } }
  .banner { position: relative; margin: .5rem 0 1.75rem; border: 3px solid #f3d27a; border-radius: 18px;
    background: #1b2c4f; box-shadow: 0 0 0 2px #fff6d8, 0 0 0 4px #c99a3c, 0 8px 24px rgb(30 50 90 / 30%); }
  .banner::before, .banner::after { content: ""; position: absolute; left: 50%; z-index: 1; width: 16px;
    height: 16px; background: linear-gradient(135deg, #fff3c4, #e9b949 55%, #b07812); border: 2px solid #fff6d8;
    box-shadow: 0 0 0 1px #c99a3c, 0 0 8px rgb(255 215 106 / 70%); transform: translate(-50%, -50%) rotate(45deg); }
  .banner::before { top: -3px; }
  .banner::after { top: calc(100% + 3px); }
  .banner img { display: block; width: 100%; height: auto; border-radius: 15px; }
  .banner-text { position: absolute; left: 0; right: 0; bottom: 0; padding: 6rem 1.5rem 1.1rem; color: #fff;
    text-align: center; border-radius: 0 0 15px 15px;
    background: linear-gradient(180deg, transparent, rgb(10 22 52 / 70%) 45%, rgb(10 22 52 / 85%)); }
  .banner-title { display: flex; align-items: center; justify-content: center; gap: .5rem; }
  .banner h1 { margin: 0; font: italic 800 2.6rem/1.15 var(--display); color: #fff; overflow-wrap: anywhere;
    text-shadow: 0 2px 0 #1d2f5e, 0 0 10px rgb(10 22 52 / 80%); }
  .banner h1 span { color: #ffd76a; }
  .home .wing { width: 34px; height: 26px; fill: #f3d27a; stroke: #a77a1c; stroke-width: 1; }
  .tagline { display: flex; align-items: center; gap: .75rem; max-width: 40rem; margin: .35rem auto 0;
    font: 1.05rem var(--serif); color: #f2f5ff; text-shadow: 0 1px 2px rgb(10 22 52 / 90%); }
  .tagline::before, .tagline::after { content: ""; flex: 1; min-width: 1.5rem; height: 1px;
    background: linear-gradient(90deg, transparent, #f3d27a); }
  .tagline::after { background: linear-gradient(90deg, #f3d27a, transparent); }
  .banner .lead { margin: .5rem auto .85rem; color: #e8eefc; }
  .banner .button { background: #ffd76a; color: #2b2410; }
  @media (max-width: 700px) { .banner-text { position: static; padding: 1rem 1.25rem 1.25rem; background: #1b2c4f; }
    .banner img { border-radius: 15px 15px 0 0; } .banner h1 { font-size: 1.8rem; }
    .banner-title .wing { display: none; } }
  a { color: var(--accent); }
  .topbar { position: sticky; top: 0; z-index: 10; color: #fff; border-bottom: 2px solid #f1dc9c;
    background: linear-gradient(180deg, var(--bar-top), var(--bar-bottom));
    box-shadow: 0 2px 10px rgb(10 20 50 / 25%); }
  .topbar a, .topbar button.link { color: #fff; }
  .topbar a.button { background: #ffd76a; color: #2b2410; }
  .topbar .inner { max-width: 1480px; min-height: var(--bar-h); margin: 0 auto; padding: 0 1rem; display: flex;
    align-items: center; gap: .75rem; }
  .brand { display: flex; align-items: center; gap: .1rem; text-decoration: none;
    filter: drop-shadow(0 2px 0 #1d2f5e) drop-shadow(0 0 5px rgb(20 40 90 / 80%)); }
  .wing { width: 30px; height: 24px; flex: none; }
  .wing.right { transform: scaleX(-1); }
  .brand .wing { fill: #f4f8ff; stroke: #8fb0e6; stroke-width: 1; }
  .wordmark { position: relative; padding: .4rem .15rem 0; }
  .wordmark .halo { position: absolute; top: 0; left: 50%; width: 1.8rem; transform: translateX(-50%);
    fill: none; stroke: #ffd76a; stroke-width: 2; }
  .wordmark .name { display: block; font: italic 800 1.8rem/1.1 var(--display); color: #fff;
    background: linear-gradient(180deg, #fff 30%, #cfe2ff 60%, #8fb6f0); -webkit-background-clip: text;
    background-clip: text; -webkit-text-fill-color: transparent; -webkit-text-stroke: .5px #1d2f5e; }
  .site-nav { display: flex; gap: .1rem; margin-right: auto; }
  .more-links { display: none; }
  .site-nav a { display: flex; align-items: center; gap: .35rem; color: #fff; text-decoration: none;
    padding: .45rem .55rem; font-weight: 550; border-bottom: 2px solid transparent; }
  .site-nav a:hover { color: #ffd76a; }
  .site-nav a.here { color: #ffd76a; border-bottom-color: #ffd76a; }
  .nav-icon { width: 18px; height: 18px; flex: none; fill: none; stroke: currentColor; stroke-width: 1.8;
    stroke-linecap: round; stroke-linejoin: round; }
  .site-search { position: relative; width: 2.3rem; height: 2rem; }
  .site-search input { position: absolute; top: 0; right: 0; height: 100%; width: 2.3rem;
    padding: .3rem .3rem .3rem 2rem; color: #fff;
    border-color: rgb(255 255 255 / 35%);
    background: rgb(0 0 0 / 18%) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' \
fill='none' stroke='white' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cpath \
d='m20 20-4-4'/%3E%3C/svg%3E") .55rem 50% / 16px no-repeat; transition: width .2s; }
  .site-search input:focus { width: 12rem; background-color: #1b2f66; }
  .site-search input::placeholder { color: transparent; }
  .site-search input:focus::placeholder { color: rgb(255 255 255 / 85%); }
  /* The bar's links fit with their icons only from about 1720px, and below 1440px only once the squeezed ones move to
     More. */
  @media (max-width: 1759px) { .nav-icon { display: none; } }
  @media (min-width: 1760px) { .topbar .inner { max-width: 1740px; } }
  details.drop .menu a.squeeze { display: none; }
  @media (min-width: 1221px) and (max-width: 1440px) {
    .site-nav a.squeeze { display: none; }
    details.drop .menu a.squeeze { display: inline; }
    details.more summary.squeeze-here { color: #ffd76a; border-bottom-color: #ffd76a; } }
  .who { display: flex; align-items: center; gap: .75rem; }
  .who form { margin: 0; }
  details.drop { position: relative; }
  details.drop summary { list-style: none; cursor: pointer; white-space: nowrap; }
  details.drop summary::-webkit-details-marker { display: none; }
  details.drop summary::after { content: " ▾"; }
  details.account summary { padding: .3rem .75rem; border-radius: 999px; border: 1px solid rgb(255 255 255 / 45%);
    background: rgb(0 0 0 / 16%); font-weight: 600; }
  details.account .name { display: inline-block; max-width: 10rem; overflow: hidden; text-overflow: ellipsis;
    vertical-align: bottom; }
  details.more summary { padding: .45rem .55rem; font-weight: 550; border-bottom: 2px solid transparent; }
  details.more summary:hover { color: #ffd76a; }
  details.more summary.here { color: #ffd76a; border-bottom-color: #ffd76a; }
  details.drop .menu { position: absolute; right: 0; top: calc(100% + .4rem); z-index: 11; min-width: 10rem;
    display: flex; flex-direction: column; gap: .5rem; padding: .75rem 1rem; border-radius: 8px;
    background: var(--card); border: 1px solid var(--line); box-shadow: 0 6px 18px rgb(20 30 60 / 25%); }
  details.drop .menu a, details.drop .menu button.link { color: var(--accent); }
  #menu-toggle, .menu-button { display: none; }
  #menu-toggle:focus-visible + .menu-button { outline: 2px solid #ffd76a; outline-offset: 2px; }
  @media (max-width: 1220px) {
    #menu-toggle { display: block; position: absolute; top: 0; left: 0; width: 1px; height: 1px; margin: 0; opacity: 0;
      pointer-events: none; }
    .menu-button { display: inline-block; margin-left: auto; cursor: pointer; padding: .3rem .6rem;
      border: 1px solid rgb(255 255 255 / 40%); border-radius: 6px; font-weight: 600; }
    .topbar .inner { flex-wrap: wrap; }
    .site-nav, .site-search, .who { display: none; width: 100%; }
    .more-links { display: contents; }
    .more-nav { display: none; }
    #menu-toggle:checked ~ .site-nav { display: flex; flex-direction: column; }
    #menu-toggle:checked ~ .site-search, #menu-toggle:checked ~ .who { display: flex; }
    .site-search { height: auto; }
    .site-search input, .site-search input:focus { position: static; flex: 1; width: auto; }
    .site-search input::placeholder { color: rgb(255 255 255 / 85%); }
    .site-nav .nav-icon { display: block; }
  }
  main { max-width: 1100px; margin: 1.5rem auto 3rem; padding: 0 1rem; }
  h1 { font: 400 1.6rem/1.2 var(--serif); margin: 0 0 .75rem; color: var(--heading); }
  h2 { font: 400 1.25rem/1.3 var(--serif); margin: 0 0 .5rem; color: var(--heading); }
  .card > h2:first-child { padding-bottom: .3rem; border-bottom: 2px solid color-mix(in srgb, var(--leaf) 35%,
    transparent); }
  /* A gold crest (the wing ornament's path, a gem and the wing's mirror) before each section card's heading; a card
     that's a link (a character's, say) is one of a set, and goes without. */
  .card:not(a) > h2:first-child::before { content: ""; display: inline-block; width: 2.6em; height: 1em;
    margin-right: .5rem; vertical-align: -.1em; background: var(--gold);
    mask: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 22'%3E%3Cpath id='w' \
d='M27 13C20 13 12 10 5 2c1 4 3 7 5 9-3 0-6-1-9-3 2 4 6 7 10 8-2 1-5 1-8 0 4 3 10 4 15 3 5-1 8-3 9-6Z'/%3E%3Cuse \
href='%23w' transform='matrix(-1 0 0 1 64 0)'/%3E%3Cpath d='M32 6l4 6-4 6-4-6Z'/%3E%3C/svg%3E")
    center / contain no-repeat; }
  h3 { font-size: .95rem; margin: .75rem 0 .35rem; }
  .card { background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 1rem 1.25rem;
    margin-bottom: 1rem; box-shadow: var(--shadow); }
  .lead { color: var(--muted); max-width: 70ch; }
  .visually-hidden { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%);
    white-space: nowrap; }
  input.switch { position: absolute; opacity: 0; width: 1px; height: 1px; pointer-events: none; }
  .pane { display: none; }
  .grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); margin-bottom: 1rem; }
  .grid > .card { margin-bottom: 0; }
  .home .card { --text: #1d2433; --muted: #5b6476; --line: #e6d4a6; --accent: #2a62c4; --bug: #c2410c;
    --feature: #6d28d9; --up: #15803d; --down: #b91c1c;
    color: var(--text); border: 1px solid #d8bd7c; border-radius: 16px;
    background: linear-gradient(180deg, #fffdf6, #f8efdb);
    box-shadow: inset 0 0 0 4px #fffdf6, inset 0 0 0 5px #ead7a4, 0 4px 14px rgb(40 60 100 / 18%); }
  .home .card h2 { font: italic 700 1.4rem/1.2 var(--display); color: #1c3f8f; }
  .with-rail { display: grid; gap: 0 1.25rem; }
  @media (min-width: 1000px) { .with-rail { grid-template-columns: minmax(0, 1fr) 19rem; align-items: start; } }
  @media (max-width: 999px) { .with-rail .rail { order: -1; } }
  ul.events { list-style: none; margin: 0 0 .5rem; padding: 0; }
  ul.events li { padding: .4rem 0; border-top: 1px solid var(--line); }
  .home-title { display: flex; align-items: center; justify-content: center; gap: .35rem; margin-bottom: .5rem; }
  .home-title h2 { margin: 0; }
  .home .grid { display: flex; flex-wrap: wrap; justify-content: center; margin-bottom: 1.5rem; }
  a.tile { flex: 1 1 180px; max-width: 280px; display: flex; flex-direction: column; align-items: center;
    text-align: center; padding: 1rem .75rem 1.1rem;
    color: inherit; text-decoration: none; transition: transform .15s, box-shadow .15s; }
  a.tile:hover { transform: translateY(-2px);
    box-shadow: inset 0 0 0 4px #fffdf6, inset 0 0 0 5px #e9c66b, 0 0 0 2px #f3d27a, 0 8px 20px rgb(40 60 100 / 25%); }
  .tile-art { width: 100%; max-width: 200px; height: auto; aspect-ratio: 20 / 13;
    mask-image: radial-gradient(closest-side, #000 72%, transparent); }
  .tile .home-title { margin: .35rem 0 .4rem; gap: .2rem; }
  .tile .home-title h2 { font-size: 1.25rem; white-space: nowrap; }
  .tile .home-title .wing { width: 22px; height: 18px; }
  .tile p { flex: 1; margin: 0 0 .9rem; color: var(--muted); }
  .tile .go { padding: .05rem 1.1rem; border: 1px solid #c9a75a; border-radius: 999px; color: #1d2433;
    background: linear-gradient(180deg, #fff, #f3e6c4); box-shadow: 0 1px 2px rgb(120 90 30 / 25%); }
  a.tile:hover .go { background: linear-gradient(180deg, #fff6d8, #f3d27a); }
  .status { text-align: center; }
  .status .row { justify-content: center; }
  @media (min-width: 1400px) { body:has(.home)::before, body:has(.home)::after { content: ""; position: fixed;
    z-index: -1; top: var(--bar-h); bottom: 0; width: 112px; background: url(/static/home/side-left.jpg) 0 0 / cover;
    mask-image: linear-gradient(90deg, #000 70%, transparent); }
    body:has(.home)::before { left: 0; }
    body:has(.home)::after { right: 0; background-image: url(/static/home/side-right.jpg); background-position: 100% 0;
      mask-image: linear-gradient(270deg, #000 70%, transparent); } }
  a.card.character { display: block; color: inherit; text-decoration: none; }
  a.card.character:hover { border-color: var(--gold); }
  a.card.character h2 { color: var(--accent); }
  .look { position: relative; float: right; width: 140px; height: 175px; margin: 0 0 .5rem 1rem; }
  a.card.character .look { float: none; margin: 0 auto .5rem; }
  .look img { position: absolute; image-rendering: pixelated; }
  form.raise { margin: 0; display: inline-flex; gap: .3rem; } form.raise button { padding: .1rem .55rem; }
  /* A skill tree's grid has TREE_COLUMNS (skills.ts) columns, and scrolls sideways on a screen too narrow for them. */
  .skill-grid { display: grid; grid-template-columns: repeat(7, minmax(92px, 1fr)); gap: .4rem; overflow-x: auto;
    padding-bottom: .25rem; }
  .skill-node { display: flex; flex-direction: column; align-items: center; gap: .1rem; padding: .4rem .25rem;
    border: 1px solid var(--line); border-radius: 8px; text-align: center; font-size: .85rem; line-height: 1.25;
    color: var(--text); text-decoration: none; background: var(--raised); }
  .skill-node img { image-rendering: pixelated; }
  .skill-node.locked:not(.learned) { opacity: .5; }
  .skill-node.learned { border-color: color-mix(in srgb, var(--accent) 55%, var(--line)); }
  .skill-node.full { background: color-mix(in srgb, var(--gold) 12%, var(--raised)); border-color: var(--gold); }
  a.skill-node:hover, a.skill-node:focus-visible { border-color: var(--accent); background: var(--soft); }
  .skill-level { color: var(--muted); font-variant-numeric: tabular-nums; }
  .guide h2 { margin-top: 1.25rem; }
  .guide p, .guide ul, .guide ol { max-width: 75ch; }
  .guide h2, .guide h3 { scroll-margin-top: calc(var(--bar-h) + .5rem); }
  .guide figure { margin: 1rem 0; } .guide figure img { display: block; max-width: 100%; height: auto;
    border: 1px solid var(--line); border-radius: 8px; }
  .guide figcaption { margin-top: .3rem; color: var(--muted); font-size: .875rem; }
  .guide .wide { overflow-x: auto; }
  .guide details, .spoiler-box { margin: .75rem 0; padding: .5rem .85rem; border: 1px solid var(--line);
    border-radius: 8px; background: var(--raised); }
  .guide summary, .spoiler-box > label, .all-spoilers { cursor: pointer; font-weight: 600; }
  .contents { display: inline-block; margin: .5rem 0; padding: .6rem 1.1rem; border: 1px solid var(--line);
    border-radius: 8px; background: var(--raised); }
  .contents ol { margin: .3rem 0 0; padding-left: 1.4rem; }
  .all-spoilers { display: block; margin: .75rem 0; }
  .all-spoilers input, .spoiler-box > label input { width: auto; margin: 0 .3rem 0 0; vertical-align: -1px; }
  /* A spoiler is a box to tick, so that it works without scripts. */
  .spoiler-box > div { display: none; }
  .spoiler-box:has(> label input:checked) > div, .wiki:has(.all-spoilers input:checked) .spoiler-box > div {
    display: block; }
  label.spoiler { position: relative; display: inline; border-radius: 4px; background: var(--muted); cursor: pointer;
    box-decoration-break: clone; -webkit-box-decoration-break: clone; padding: .05rem .3rem; }
  label.spoiler input { position: absolute; width: 1px; padding: 0; margin: 0; opacity: 0; }
  label.spoiler span { visibility: hidden; }
  label.spoiler:has(input:focus-visible) { outline: 2px solid var(--accent); outline-offset: 1px; }
  label.spoiler:has(input:checked), .wiki:has(.all-spoilers input:checked) label.spoiler { background: var(--soft);
    cursor: auto; }
  label.spoiler input:checked + span, .wiki:has(.all-spoilers input:checked) label.spoiler span {
    visibility: visible; }
  ul.progress { margin: 0; padding-left: 1.25rem; }
  ul.progress li { margin-bottom: .35rem; }
  ul.options { margin: .2rem 0 0; padding-left: 1.25rem; font-size: .85rem; color: var(--accent); }
  .class-icon { width: 20px; height: 20px; vertical-align: -4px; margin-right: .25rem; }
  .venture-boss { float: right; max-width: 120px; max-height: 120px; margin: 0 0 .5rem 1rem;
    image-rendering: pixelated; }
  .row { display: flex; gap: .75rem; align-items: baseline; flex-wrap: wrap; }
  .muted { color: var(--muted); font-size: .875rem; }
  .pill { font-size: .75rem; font-weight: 600; padding: .1rem .5rem; border-radius: 999px; border: 1px solid currentColor;
    white-space: nowrap; }
  .tag { font-size: .72rem; font-weight: 600; padding: .05rem .4rem; border-radius: 4px; color: #fff;
    background: #59636f; white-space: nowrap; }
  .tag-1 { background: #b3261e; } .tag-2 { background: #a34a00; } .tag-3 { background: #7c5c00; }
  .tag-4 { background: #2f6d2f; } .tag-5 { background: #0b6868; } .tag-6 { background: #1d5cae; }
  .tag-7 { background: #6a43bf; }
  .bug { color: var(--bug); } .feature { color: var(--feature); }
  .up { color: var(--up); } .down { color: var(--down); }
  .meter { height: 7px; border-radius: 4px; background: var(--raised); overflow: hidden; margin: .3rem 0; }
  .meter span { display: block; height: 100%; background: linear-gradient(90deg, #2c62bd, #4f8ee6); }
  .meter.full span { background: linear-gradient(90deg, #b07812, #f0c060); }
  .places { display: grid; grid-template-columns: repeat(auto-fill, minmax(10.5rem, 1fr)); gap: .5rem;
    margin-top: .75rem; }
  .places a { padding: .5rem .65rem; border: 1px solid var(--line); border-radius: 6px; color: inherit; font-weight: 600;
    text-decoration: none; overflow-wrap: anywhere; }
  .places a:hover, .places a.here { border-color: var(--accent); }
  .places a.here { background: var(--soft); }
  .places .muted { display: block; font-weight: 400; }
  .places .meter { display: block; }
  .places .meter.near span { background: linear-gradient(90deg, #b07812, #f0a030); }
  .places .meter.out span { background: var(--down); }
  .items { display: flex; flex-wrap: wrap; gap: .35rem; margin: .75rem 0; }
  .items a { position: relative; display: grid; place-items: center; width: 44px; height: 44px; border-radius: 6px;
    border: 1px solid var(--line); color: inherit; text-decoration: none; }
  .items a:hover { border-color: var(--accent); }
  .items a > span:not(.db-icon), .items label > span:not(.db-icon) { position: absolute; right: 2px; bottom: 0;
    font-size: .7rem; font-weight: 600; }
  .items label { position: relative; display: grid; place-items: center; width: 44px; height: 44px; margin: 0;
    border-radius: 6px; border: 1px solid var(--line); user-select: none; }
  .items label:hover { border-color: var(--accent); }
  .items label input { position: absolute; inset: 0; width: 100%; height: 100%; margin: 0; opacity: 0;
    cursor: pointer; }
  .sides .items label input { cursor: grab; }
  .items label:has(:checked) { border-color: var(--accent); background: var(--soft); }
  .items label:has(:focus-visible) { outline: 2px solid var(--accent); }
  .items .stays { opacity: .5; }
  .sides { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(20rem, 100%), 1fr)); gap: 1rem; }
  .side { border: 1px solid var(--line); border-radius: 8px; padding: .25rem .75rem .75rem; min-height: 12rem; }
  .side.over { border-color: var(--accent); background: var(--soft); }
  .move-form { margin-top: .75rem; }
  .move-form label { margin: 0; font-weight: 400; }
  .move-form input[type="number"] { width: 7rem; }
  .move-form [hidden] { display: none; }
  .move-bar { position: sticky; bottom: 0; padding: .6rem 0; background: var(--card); border-top: 1px solid var(--line); }
  .ticks .part { display: none; margin: .25rem 0 0; font-weight: 400; }
  .ticks tr:has(input[name="stack"]:checked) .part { display: block; }
  .ticks .part input { width: 6rem; }
  mark { background: var(--soft); color: inherit; border-radius: 2px; }
  .countdown { font-variant-numeric: tabular-nums; font-weight: 600; }
  .error { color: var(--down); font-weight: 600; } .notice { color: var(--up); font-weight: 600; }
  ul.issues { list-style: none; margin: 0; padding: 0; }
  ul.issues li { padding: .6rem 0; border-top: 1px solid var(--line); }
  ul.issues li:first-child { border-top: 0; }
  .text { white-space: pre-wrap; overflow-wrap: anywhere; }
  label { display: block; font-weight: 600; margin: .75rem 0 .25rem; }
  form.checks label { display: flex; gap: .4rem; align-items: center; font-weight: 400; margin: .3rem 0; }
  form.checks input[type=checkbox] { width: auto; }
  input, textarea, select { width: 100%; font: inherit; padding: .45rem .6rem; border: 1px solid var(--line);
    border-radius: 6px; background: var(--bg); color: inherit; }
  textarea { min-height: 8rem; resize: vertical; }
  button, .button { font: inherit; font-weight: 600; padding: .45rem 1rem; border-radius: 6px; border: 0; cursor: pointer;
    background: var(--accent); color: var(--accent-text); text-decoration: none; display: inline-block; }
  button.link { background: none; color: var(--accent); padding: 0; font-weight: 400; }
  .journal-filters { display: flex; flex-wrap: wrap; gap: .25rem; margin: 0 0 1rem; }
  .journal-filters a { padding: .15rem .65rem; border: 1px solid var(--line); border-radius: 999px; font-size: .85rem;
    color: var(--muted); text-decoration: none; }
  .journal-filters a.here { color: var(--accent); border-color: var(--accent); background: var(--soft); }
  /* What a search on a loot filter's page found, each a button that adds it. */
  .results { max-height: 24rem; overflow-y: auto; margin: .6rem 0 1rem; }
  .picks { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: .4rem; }
  .pick-group { display: grid; grid-template-columns: 13rem 1fr; gap: .4rem 1rem; padding: .45rem 0;
    border-top: 1px solid var(--line); font-size: .9rem; }
  .pick-group > div { display: flex; flex-wrap: wrap; gap: .35rem; }
  @media (max-width: 640px) { .pick-group { grid-template-columns: 1fr; } }
  button.pick { padding: .25rem .6rem; border: 1px solid var(--line); background: var(--raised); color: var(--text);
    font-weight: 400; font-size: .9rem; text-align: left; }
  button.pick:hover:enabled, button.pick:focus-visible { border-color: var(--accent); background: var(--soft); }
  form:has(select[name=as] option[value="2"]:checked) .pick.unsold { opacity: .45; pointer-events: none; }
  form:has(select[name=as] option[value="2"]:checked) .pick.unsold::after { content: " (can't be sold)"; }
  .actions { margin-top: 1rem; display: flex; gap: 1rem; align-items: center; }
  .timeline > div { border-top: 1px solid var(--line); padding: .75rem 0; }
  ul.request-log { list-style: none; margin: .5rem 0 0; padding: 0; font-size: .9rem; }
  ul.request-log li { display: flex; flex-wrap: wrap; gap: .25rem 1rem; align-items: baseline; padding: .3rem 0;
    border-top: 1px solid var(--line); }
  ul.request-log form { margin: 0; }
  .images { display: flex; flex-wrap: wrap; gap: .5rem; margin-top: .5rem; }
  .images img { display: block; max-width: 240px; max-height: 180px; border: 1px solid var(--line);
    border-radius: 6px; }
  .files { margin: .5rem 0 0; padding-left: 1.25rem; }
  button:disabled { opacity: .45; cursor: not-allowed; }
  .tabs { display: flex; flex-wrap: wrap; gap: .25rem; margin-bottom: .75rem; }
  .tabs a { padding: .3rem .75rem; border-radius: 6px; text-decoration: none; font-weight: 550; color: var(--muted);
    white-space: nowrap; }
  .tabs a.here { color: var(--accent); background: var(--soft); }
  table.data { width: 100%; border-collapse: collapse; font-size: .9rem; }
  table.data th { text-align: left; color: var(--muted); font-weight: 600; font-size: .8rem; }
  table.data th, table.data td { padding: .35rem .5rem; border-bottom: 1px solid var(--line); vertical-align: middle; }
  .db-icon { display: inline-block; width: 24px; height: 24px; vertical-align: middle; }
  .db-small { display: inline-block; max-width: 40px; max-height: 40px; vertical-align: middle; }
  .db-large { max-width: 160px; max-height: 160px; }
  .db-picture { width: 75px; height: 100px; }
  .db-minimap { width: 200px; height: 200px; border-radius: 8px; border: 1px solid var(--line); }
  .spawn-maps { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(340px, 100%), 1fr)); gap: 1rem; }
  .spawn-map { margin: 0; }
  .spawn-map svg { display: block; width: 100%; border-radius: 8px; border: 1px solid var(--line); }
  .spawn-map rect, .spawn-map circle { fill: #ff30c8; }
  .spawn-map circle { stroke: #fff; stroke-width: 1.5; }
  .spawn-map figcaption { margin-top: .35rem; font-size: .9rem; }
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

// Dates are rendered in UTC on the server and converted to the reader's local time in the browser. Pages that swap in
// new markup call localTimes on it.
const LOCAL_TIME_SCRIPT = `function localTimes(root) { root.querySelectorAll("time").forEach(t => {
  t.textContent = new Date(t.dateTime).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" }); }); }
localTimes(document);`;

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

// A link or form that comes back to the same page (a filter, a sort, a button) keeps the reader's place instead of
// opening at the top: the block they used (an element with an id, a labeled nav, or a card found again by its heading)
// comes back to where it was on screen, even when the blocks above it changed. A page without that block opens as it
// would without this script, and a link to an anchor goes to the anchor; a form keeps its place even when the page it
// comes back to names an anchor, as most of the site's buttons do.
const KEEP_PLACE_SCRIPT = `(() => {
  const holderOf = el => el.closest("[id], nav[aria-label], section, .card");
  const keyOf = holder => holder.id ? "#" + holder.id : holder.matches("nav[aria-label]")
    ? "nav:" + holder.getAttribute("aria-label")
    : "card:" + (holder.querySelector("h1, h2, h3")?.textContent.trim() ?? "");
  const find = key => [...document.querySelectorAll("[id], nav[aria-label], section, .card")]
    .find(holder => keyOf(holder) === key);
  // How long after the click the next page load still counts as the click's: a page script that handled the click
  // itself leaves an entry no page load used.
  const freshFor = 30000;
  const save = el => {
    const holder = holderOf(el);
    const key = holder && keyOf(holder);
    if (key && key !== "card:") sessionStorage.setItem("keepPlace", JSON.stringify({ path: location.pathname,
      at: Date.now(), key, top: holder.getBoundingClientRect().top, form: el.tagName !== "A" }));
  };
  document.addEventListener("click", event => {
    const link = event.target.closest("a[href]");
    if (link && !event.defaultPrevented && !event.button && !event.metaKey && !event.ctrlKey && !event.shiftKey
      && !event.altKey && !link.target && !link.hasAttribute("download") && link.origin === location.origin) save(link);
  });
  document.addEventListener("submit", event => { if (!event.defaultPrevented) save(event.submitter ?? event.target); });
  const saved = JSON.parse(sessionStorage.getItem("keepPlace") ?? "null");
  sessionStorage.removeItem("keepPlace");
  if (!saved || saved.path !== location.pathname || location.hash && !saved.form || Date.now() - saved.at > freshFor) {
    return;
  }
  const restore = () => {
    const holder = find(saved.key);
    if (holder) scrollTo(0, scrollY + holder.getBoundingClientRect().top - saved.top);
  };
  restore();
  // The browser jumps to an anchor after this script runs, so a form's place is restored again once the page is in,
  // unless the reader has started scrolling by then.
  if (location.hash) {
    let moved = false;
    for (const type of ["wheel", "touchmove", "keydown"]) {
      addEventListener(type, () => { moved = true; }, { once: true });
    }
    addEventListener("load", () => requestAnimationFrame(() => moved || restore()));
  }
})();`;

/** CSS that shows each radio's pane while it's checked and marks the radio's label. No shared rule can pair a radio
 * with its pane, so each gets its own: radio `id` pairs with the label for it and the element `<id>-pane`. */
export const switchRules = (ids: string[]) => ids.map((id) => `#${id}:checked ~ * #${id}-pane { display: block; }
  #${id}:checked ~ * label[for="${id}"] { border-color: var(--accent); background: var(--soft); }
  #${id}:focus-visible ~ * label[for="${id}"] { outline: 2px solid var(--accent); }`).join("\n");

/** A radio in `group` that shows its pane (switchRules), checked when `on`. */
export const switchInput = (group: string, id: string, on: boolean) =>
  html`<input type="radio" class="switch" name="${group}" id="${id}"${on ? raw(" checked") : ""}>`;

export function time(date: Date) {
  return html`<time datetime="${date.toISOString()}">${date.toISOString().slice(0, 16).replace("T", " ")} UTC</time>`;
}

/**
 * The latest `requests` under `heading`: what the game said about each, or that it's waiting. While `online` is false
 * (for the whole log, or for that request), a waiting one shows `waiting` and can be taken back by posting its ID to
 * `cancelAction`.
 */
export function requestLog(heading: string, requests: WebRequest[], describe: (request: WebRequest) => string,
  online: boolean | ((request: WebRequest) => boolean), waiting: string | ((request: WebRequest) => string),
  cancelAction: string) {
  if (!requests.length) return "";
  return html`<h3>${heading}</h3>
    <ul class="request-log">${requests.map((request) => html`<li>
      <span>${describe(request)}</span>
      ${request.state === "pending"
        ? (typeof online === "function" ? online(request) : online)
          ? html`<span class="muted">Sent: the game applies it in a few seconds.</span>`
          : html`<span class="muted">${typeof waiting === "function" ? waiting(request) : waiting}</span>
            <form method="post" action="${cancelAction}"><input type="hidden" name="request" value="${request.id}">
              <button type="submit" class="link" aria-label="Take back ${describe(request)}">Take
                back</button></form>`
        : html`<span class="${request.state === "done" ? "notice" : "error"}">${request.message}</span>
          <span class="muted">${time(request.createdAt)}</span>`}
    </li>`)}</ul>`;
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

/**
 * The site's sections, in the order the top bar lists them; `signedIn` ones show only to a signed-in player. `icon`
 * is a 24-unit outline path. A section's own page shows `heading` (or its label) and `about` in its header band.
 * `more` puts a link in the More menu; `squeeze` moves it there only on a screen too narrow for the whole bar. A
 * section with a `parent` has no link of its own in the bar: the parent's page links to it, and the parent's link is
 * marked while you're on it.
 */
const NAV: { href: string; label: string; signedIn: boolean; icon: string; heading?: string; about?: string;
  more?: boolean; squeeze?: boolean; parent?: string }[] = [
  { href: "/", label: "Home", signedIn: false, icon: "M3 11 12 3l9 8M5 9.5V21h5v-6h4v6h5V9.5" },
  { href: "/adventures", label: "Adventures", signedIn: false,
    about: "Ventures: story runs, each with its own boss and five stars to earn.",
    icon: "M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3V6Zm6-3v15m6-12v15" },
  { href: "/database", label: "Database", signedIn: false, about: "Look up any item, monster or map in the game.",
    icon: "M4 5c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3Zm0 0v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3"
      + "s8-1.3 8-3" },
  { href: "/crafting", label: "Crafting", signedIn: false,
    about: "Your materials, a workbench for crafting, refining and socketing your gear, and the bonus and refining "
      + "tables.",
    icon: "M14 4l6 6-3 3-6-6 3-3Zm-3 3L4 14v6h6l7-7" },
  { href: "/guide", label: "Guide", signedIn: false,
    about: "How the server's own systems work, from your first camp on.",
    icon: "M12 6c-2-1.5-5-2-9-2v14c4 0 7 .5 9 2 2-1.5 5-2 9-2V4c-4 0-7 .5-9 2Zm0 0v14" },
  { href: "/wiki", label: "Wiki", signedIn: false,
    about: "Step-by-step pages with every answer, by players, for players. Spoilers stay hidden until you click them.",
    icon: "M4 4h12l4 4v12H4V4Zm12 0v4h4M8 12h8M8 16h5" },
  { href: "/characters", label: "Characters", signedIn: true,
    about: "Your characters and their gear, your account's Kafra storage, and how far the account has come.",
    icon: "M12 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8ZM4 21c0-4 3.6-7 8-7s8 3 8 7" },
  { href: "/ascendancy", label: "Ascendancy", signedIn: true, squeeze: true,
    icon: "M12 2l2.2 7.8L22 12l-7.8 2.2L12 22l-2.2-7.8L2 12l7.8-2.2L12 2Z" },
  { href: "/your-page", label: "Your Page", signedIn: true, parent: "/ascendancy",
    icon: "M6 3h9l4 4v14H6V3Zm3 7h7M9 14h7M9 18h4" },
  { href: "/journal", label: "Journal", signedIn: true,
    about: "Your account's bestiary and Map Stars, and the hunting streaks your characters keep.",
    icon: "M5 3h11a3 3 0 0 1 3 3v15H8a3 3 0 0 1-3-3V3Zm0 15a3 3 0 0 1 3-3h11M9 7h6M9 10h4" },
  { href: "/quests", label: "Quests", signedIn: true, squeeze: true,
    about: "Every act's quests by zone, and where each of your characters stands on them.",
    icon: "M6 3h9l4 4v14H6V3Zm3 8 1.5 1.5L13 10m-4 6 1.5 1.5L13 15m2-3h1m-1 5h1" },
  { href: "/acts", label: "Acts", signedIn: true, more: true,
    about: "How far you've come in each act, the areas and waypoints you've found, and when monsters with long "
      + "respawns are back.",
    icon: "M5 21V4m0 1h11l-2 4 2 4H5" },
  { href: "/records", label: "Ranking", signedIn: true, squeeze: true,
    about: "The highest Ascendancy levels and the best Waystone clears on the server.",
    icon: "M7 4h10v5a5 5 0 0 1-10 0V4Zm0 2H3c0 3 2 5 4 5m10-5h4c0 3-2 5-4 5M12 14v4m-4 3h8l-1-3H9l-1 3Z" },
  { href: "/community", label: "Community", signedIn: true, more: true,
    about: "What's happening on the server: the events, the newest releases, the board's latest activity and the top "
      + "players.",
    icon: "M9 4a3 3 0 1 0 0 6 3 3 0 0 0 0-6Zm8 1a2.5 2.5 0 1 0 0 5M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6m2-5.5c2.3.3 4 2.6 4 "
      + "5.5" },
  { href: "/board", label: "Board", signedIn: true, parent: "/community", heading: "Bugs and requests",
    about: "Report a bug or ask for a change, and follow it until it's done.",
    icon: "M9 3h6v3H9V3Zm-3 1.5H5v16.5h14V4.5h-1M8 11h8M8 15h6" },
  { href: "/bonuses", label: "Bonuses", signedIn: true, more: true,
    about: "Every lasting bonus your progress has earned, where each comes from and what's left.",
    icon: "M12 3l2.6 5.6 6.1.7-4.5 4.2 1.2 6L12 16.6 6.6 19.5l1.2-6-4.5-4.2 6.1-.7L12 3Z" },
  { href: "/events", label: "Events", signedIn: true, parent: "/community",
    about: "The calendar events: what's on and when, and where your characters stand in each.",
    icon: "M4 6h16v15H4V6Zm0 5h16M8 3v5m8-5v5" },
  { href: "/updates", label: "Updates", signedIn: true, parent: "/community",
    about: "What's been released, what's being worked on and what's next.",
    icon: "M6 9a6 6 0 0 1 12 0c0 6 3 8 3 8H3s3-2 3-8Zm4 11a2 2 0 0 0 4 0" },
  { href: "/market", label: "Market", signedIn: true, more: true,
    about: "What players have on sale at their stalls in the Market Square.",
    icon: "M3 9l2-5h14l2 5M3 9h18M3 9c0 1.7 1.3 3 3 3s3-1.3 3-3c0 1.7 1.3 3 3 3s3-1.3 3-3c0 1.7 1.3 3 3 3s3-1.3 3-3M5 "
      + "12v9h14v-9" },
  { href: "/uniques", label: "Uniques", signedIn: true, more: true,
    about: "Every unique with its effect, the skills it supports and its price in Marks.",
    icon: "M6 3h12l4 6-10 12L2 9l4-6Zm-4 6h20M9 9l3 12 3-12" },
  { href: "/atlas", label: "Atlas tree", signedIn: true, more: true,
    about: "Nodes that change what your Waystone runs hold, and the points you have for them.",
    icon: "M12 21V10M12 16l-5-4M12 13l5-4M12 3a2 2 0 1 0 0 4 2 2 0 0 0 0-4ZM5 9a2 2 0 1 0 0 4 2 2 0 0 0 0-4Zm14-3a2 2 "
      + "0 1 0 0 4 2 2 0 0 0 0-4Z" },
  { href: "/relics", label: "Relics", signedIn: true, more: true,
    about: "Your relics from Memory Instances, and what they trade for.",
    icon: "M12 3c3 0 5 2 5 5 0 2-1 3-1 5H8c0-2-1-3-1-5 0-3 2-5 5-5Zm-4 13h8m-7 3h6" },
  { href: "/download", label: "Download", signedIn: true, more: true,
    about: "The game client and its launcher, with steps to install them and fix common problems.",
    icon: "M12 3v12m-5-5 5 5 5-5M4 19h16" },
];

/** The sections under `parent`, each with its link and the line about it, for the parent's page to link to. */
export const childSections = (parent: string) =>
  NAV.filter((item) => item.parent === parent).map(({ href, label, about }) => ({ href, label, about: about ?? "" }));

/** A wing ornament: the left one, or the right one mirrored. */
const wing = (right: boolean) => html`<svg class="wing${right ? " right" : ""}" viewBox="0 0 28 22" aria-hidden="true">
  <path d="M27 13C20 13 12 10 5 2c1 4 3 7 5 9-3 0-6-1-9-3 2 4 6 7 10 8-2 1-5 1-8 0 4 3 10 4 15 3 5-1 8-3 9-6Z"/></svg>`;

/** A header band over the site's banner art: the page's heading and, under it, a line about the page. */
function pageHead(heading: string, about = "") {
  return html`<div class="page-head"><div class="inner"><div class="head-text">
    <h1>${heading}</h1>${FLOURISH}${about ? html`<p>${about}</p>` : ""}
  </div></div></div>`;
}

/** The gold flourish under a header band's title: a line out to a curl on each side, with a gem in the middle. */
export const FLOURISH = html`<svg class="flourish" viewBox="0 0 300 16" aria-hidden="true"><path
  d="M139 8H40c-9 0-15-3-15-5.5 0-2 2.5-2.8 4.5-1.6M161 8h99c9 0 15-3 15-5.5 0-2-2.5-2.8-4.5-1.6"/><path class="gem"
  d="m150 2.5 5.5 5.5-5.5 5.5-5.5-5.5Z"/><circle cx="131" cy="8" r="1.6"/><circle cx="169" cy="8" r="1.6"/></svg>`;

/**
 * The page around `content`. `path` marks the section the page belongs to in the top bar and picks the header
 * band: none at home, a section's heading on its own page, and the section's name over a page within it. A page
 * with its own `head` shows that instead. `refreshSeconds` reloads the page only in a browser without scripts: with
 * them, the page's script updates it.
 */
export function layout(serverName: string, title: string, userid: string | null, content: unknown, path: string,
  refreshSeconds: number, head: unknown = null) {
  // Board items live under /issues.
  const section = path.startsWith("/issues/") ? "/board" : path.startsWith("/database/") ? "/database"
    : path.startsWith("/guide/") ? "/guide" : path.startsWith("/wiki/") ? "/wiki"
    : path.startsWith("/characters/") || path.startsWith("/lootfilters") || path.startsWith("/storage") ? "/characters"
    : path;
  const own = NAV.find((item) => item.href === path);
  const within = NAV.find((item) => item.href === section);
  const here = (href: string) => section === href || within?.parent === href;
  const band = path === "/" ? ""
    : own ? pageHead(own.heading ?? own.label, own.about)
    : html`<div class="page-head"><div class="inner">${within
      ? html`<div class="head-text"><p class="band-title">${within.label}</p>${FLOURISH}</div>` : ""}</div></div>`;
  const shown = NAV.filter((item) => (userid || !item.signedIn) && !item.parent);
  const more = shown.filter((item) => item.more);
  const squeezed = shown.filter((item) => item.squeeze);
  const link = (item: (typeof NAV)[number]) => {
    const classes = [item.squeeze ? "squeeze" : "", here(item.href) ? "here" : ""].filter(Boolean).join(" ");
    return html`<a href="${item.href}"${classes ? raw(` class="${classes}"`) : ""}${here(item.href)
      ? raw(' aria-current="page"') : ""}><svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true"><path
      d="${item.icon}"/></svg>${item.label}</a>`;
  };
  return html`<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${title} · ${serverName}</title>
  ${refreshSeconds ? html`<noscript><meta http-equiv="refresh" content="${refreshSeconds}"></noscript>` : ""}
  <style>${raw(STYLE)}</style>
</head>
<body>
  <header class="topbar"><div class="inner">
    <a class="brand" href="/">${wing(false)}<span class="wordmark"><svg class="halo" viewBox="0 0 24 8"
      aria-hidden="true"><ellipse cx="12" cy="4" rx="10" ry="2.6"/></svg><span class="name">${serverName}</span></span>
      ${wing(true)}</a>
    <input type="checkbox" id="menu-toggle">
    <label class="menu-button" for="menu-toggle">Menu</label>
    <nav class="site-nav" aria-label="Site">
      ${shown.filter((item) => !item.more).map(link)}
      ${more.length ? html`<span class="more-links">${more.map(link)}</span>` : ""}
    </nav>
    <form class="site-search" method="get" action="/database" role="search">
      <input name="q" placeholder="Search items" aria-label="Search the database's items">
    </form>
    <div class="who">
      ${more.length ? html`<nav class="more-nav" aria-label="More"><details class="drop more">
          <summary${more.some((item) => here(item.href)) ? raw(' class="here"')
            : squeezed.some((item) => here(item.href)) ? raw(' class="squeeze-here"') : ""}>More</summary>
          <div class="menu">${[...squeezed, ...more].map((item) => html`<a href="${item.href}"${item.squeeze
            ? raw(' class="squeeze"') : ""}${here(item.href) ? raw(' aria-current="page"') : ""}>${item.label}</a>`)}
          </div>
        </details></nav>` : ""}
      ${userid
        ? html`<details class="drop account">
            <summary><span class="name" title="${userid}">${userid}</span></summary>
            <div class="menu">
              <a href="/account">Account</a>
              <form method="post" action="/logout"><button class="link" type="submit">Sign out</button></form>
            </div>
          </details>`
        : html`<a class="button" href="/login">Sign in</a>`}
    </div>
  </div></header>
  ${head ?? band}
  <main>${content}</main>
  <script>${raw(LOCAL_TIME_SCRIPT)}${raw(PASTE_SCRIPT)}${raw(KEEP_PLACE_SCRIPT)}</script>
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
  return html`<div class="card status">
    ${homeTitle("Server status")}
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

/** A home page card's heading, between gold wings. */
export function homeTitle(title: string) {
  return html`<div class="home-title">${wing(false)}<h2>${title}</h2>${wing(true)}</div>`;
}

/** A link to a section, with its picture from static/home/`art`.jpg. */
function tile(href: string, title: string, text: string, art: string) {
  return html`<a class="card tile" href="${href}"><img class="tile-art" src="/static/home/${art}.jpg" alt=""
    width="200" height="130">${homeTitle(title)}<p>${text}</p><span class="go" aria-hidden="true">→</span></a>`;
}

/** A character's class icon, from the game's party window. */
export function classIcon(classId: number) {
  return html`<img class="class-icon" src="/img/class/${classId}.png" alt="" width="20" height="20">`;
}

/** The home page's banner: the site's art in a gold frame, with `heading` and anything else over its foot. */
function banner(heading: unknown, content: unknown) {
  return html`<section class="banner">
    <img src="/static/hero-1916.jpg" srcset="/static/hero-960.jpg 960w, /static/hero-1916.jpg 1916w"
      sizes="(max-width: 1100px) 100vw, 1100px" width="1916" height="821" alt="">
    <div class="banner-text"><div class="banner-title">${wing(false)}<h1>${heading}</h1>${wing(true)}</div>
      ${content}</div>
  </section>`;
}

/** The front page for a visitor who isn't signed in: what's open to everyone, and the server's state. */
export function welcomePage(serverName: string, servers: ServerState[], onlineCount: number) {
  return html`<div class="home">${banner(serverName, html`
    <p class="lead">A renewal server with third and fourth jobs, five story acts, Ventures and an Ascendancy endgame. Sign in with your game
      account to see your characters, the request board and the downloads.</p>
    <a class="button" href="/login">Sign in</a>`)}
  ${serverCard(servers, onlineCount)}
  <div class="grid">
    ${tile("/adventures", "Adventures", "The Ventures: where to start each one, its uniques and its five stars.",
      "adventures")}
    ${tile("/database", "Database",
      "Every item you can get and monster you can meet: stats, drop chances and where each monster spawns.",
      "database")}
  </div></div>`;
}

/** The home page's card for the calendar events: each one's dates, and how many days until it starts or ends. */
export function eventsCard(events: { name: string; state: EventState }[], now: number) {
  const day = 24 * 60 * 60;
  return html`<div class="card">${homeTitle("Events")}<ul class="events">${events.map(({ name, state }) => {
    const until = state.running ? state.last.getTime() / 1000 + day : state.from.getTime() / 1000;
    const days = Math.ceil((until - now) / day);
    return html`<li><strong>${name}</strong> <span class="pill ${state.running ? "up" : "muted"}">${state.running
      ? `${days} ${days === 1 ? "day" : "days"} left` : days === 1 ? "Tomorrow" : `In ${days} days`}</span>
      <div class="muted">${state.running ? `On until ${riftDate(state.last)}` : `Starts ${riftDate(state.from)}`}</div>
    </li>`;
  })}</ul><a href="/events">The events and your progress</a></div>`;
}

/** How many releases and board items the home page shows. */
const HOME_RELEASES = 3;
const HOME_ISSUES = 5;

/**
 * The front page for a signed-in player: the server, the calendar events, the newest releases and the board's latest
 * activity.
 */
export function homePage(serverName: string, userid: string, servers: ServerState[], online: OnlineCharacter[],
  updates: Updates, issues: Issue[], events: { name: string; state: EventState }[], now: number) {
  const active = issues.filter((issue) => !isClosed(issue.status)).slice(0, HOME_ISSUES);
  return html`<div class="home">${banner(html`Welcome back, <span>${userid}</span>`,
    html`<p class="tagline">${serverName} — A classic Ragnarok Online experience, reimagined.</p>`)}
  <div class="with-rail"><div>
  <div class="grid">
    ${tile("/ascendancy", "Ascendancy", "Your characters' Ascendancy levels, XP and board.", "paragon")}
    ${tile("/adventures", "Adventures", "The Ventures with your account's stars and best times.", "adventures")}
    ${tile("/records", "Ranking", "The highest Ascendancy levels and best Waystone clears.", "ranking")}
    ${tile("/database", "Database",
      "Every item you can get and monster you can meet: stats, drop chances and where each monster spawns.",
      "database")}
  </div>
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
  </div></div>
  <aside class="rail">${serverCard(servers, online)}${eventsCard(events, now)}</aside></div></div>`;
}

export function releaseList(released: Updates["released"]) {
  return html`<ul class="issues">${released.map((release) => html`<li>
      <div>${release.subject}</div>
      <div class="muted">${time(release.date)}</div>
    </li>`)}</ul>`;
}

export function issueList(issues: Issue[]) {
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
      <div class="row" style="margin-bottom: .5rem; justify-content: flex-end;">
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

export const NOTHING_RECORDED = html`<p class="muted">Nothing recorded yet.</p>`;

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
    <h2>Recently released</h2>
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

/** A place's name, with its act and recommended power when it has them. */
export function huntPlace(place: HuntPlace) {
  const details = [place.act === null ? "" : actName(place.act), place.power === null ? "" : `power ${place.power}`]
    .filter(Boolean);
  return details.length ? `${place.name} (${details.join(", ")})` : place.name;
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

/** "best clear Tier 10, Dread guardian slain 3 times, Hell guardian slain once": an account's Waystone records. */
export function waystoneText({ bestTier, guardianKills, hellKills, infernoKills, havocKills, strifeKills,
  revisionKills, limboKills, oblivionKills, ragnarokKills }: Omit<WaystoneRecord, "name" | "classId">) {
  const slain = (band: string, kills: number) =>
    kills === 0 ? "" : `, ${band} guardian slain ${kills === 1 ? "once" : `${count(kills)} times`}`;
  return `best clear Tier ${bestTier}${slain("Dread", guardianKills)}${slain("Hell", hellKills)}${
    slain("Inferno", infernoKills)}${slain("Havoc", havocKills)}${slain("Strife", strifeKills)}${
    slain("Revision", revisionKills)}${slain("Limbo", limboKills)}${
    slain("Oblivion", oblivionKills)}${slain("Ragnarok", ragnarokKills)}`;
}

const WAYSTONE_TIERS = "Waystone tiers 1 to 45, as far as your account has opened them";

/** A Venture's card, with the account's stars and records when `signedIn`, and its boss's `picture` from the game. */
function ventureCard(venture: Venture, record: VentureRecord | undefined, signedIn: boolean,
  picture: number | undefined) {
  const earned = earnedStars(record);
  const starCount = venture.stars.filter((_, i) => earned & (1 << i)).length;
  const unique = (item: AdventureItem) => html`<a href="/database/items/${item.id}">${item.name}</a>`;
  return html`<div class="card">
    ${picture ? html`<img class="venture-boss" src="/img/monster/${picture}.png" alt="">` : ""}
    <h2>${venture.name}</h2>
    <p>Opened by <strong>${venture.npc}</strong> in ${venture.place}${
      venture.act === null ? "" : ` (${actName(venture.act)})`}.
      ${venture.waypoint ? `${venture.npc} offers it once you've found ${venture.waypoint.name}.` : ""}
      ${venture.levels
        ? `Levels ${venture.levels[0]} to ${venture.levels[1]}, recommended power ${venture.power}. At Ascendancy, once
          you can open Waystones, you can also run it Empowered at ${WAYSTONE_TIERS}.`
        : `Ascendancy only: once you can open Waystones, you can run it at ${WAYSTONE_TIERS}. Each tier is as hard as a Waystone of the same tier.`}</p>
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

/** The Guide page: the builds, then every guide, with its summary. */
export function guideIndexPage(guides: Guide[]) {
  return html`<a class="card character" href="/guide/builds"><h2>Builds</h2>
    <p class="muted">Complete plans for one way to play a class: stats, skills, gear, and where to level and farm.</p></a>
  ${guides.map((guide) => html`<a class="card character" href="/guide/${guide.slug}"><h2>${guide.title}</h2>
    <p class="muted">${raw(guide.summary)}</p></a>`)}`;
}

/** One guide's page. `walkthrough` is whether the Wiki has one by the same name, and `record` a line about what the
 * account has done of it. */
export function guidePage(guide: Guide, walkthrough: boolean, record: string) {
  return html`<div class="card guide">
    <p class="muted"><a href="/guide">Guide</a></p>
    <h1>${guide.title}</h1>
    ${walkthrough ? html`<p>The <a href="/wiki/${guide.slug}">Wiki</a> has a full walkthrough, with every answer hidden until you
      click it.</p>` : ""}
    ${record && html`<p><strong>${record}</strong></p>`}
    ${raw(guide.html)}
  </div>`;
}

/** The Ventures; `records` is null for a visitor who isn't signed in. */
export function adventuresPage(data: AdventureData, records: VentureRecord[] | null, database: Database) {
  return html`<div class="card">
    <p class="muted" style="margin: 0;">All five stars give a title and a costume at the Hatter. In the game,
      @adventure lists the ones your character can run now, and the Adventure Boards in every camp and in the Market
      Square list them all with your stars.</p>
  </div>
  ${data.ventures.map((venture) =>
    ventureCard(venture, records?.find((r) => r.venture === venture.id), records !== null,
      database.monster.get(venture.boss)?.picture))}`;
}

export const REACHING_PARAGON = "A character reaches Ascendancy at base level 99 on a third or fourth class, or on a " +
  "Kagerou, Oboro, Rebellion or Summoner.";

export function count(n: number) {
  return n.toLocaleString("en-US");
}

export function powerText(power: number | null) {
  return power === null ? "" : `, power ${power}`;
}

export function recordsPage(ladder: ParagonCharacter[], waystones: WaystoneRecord[]) {
  return html`<div class="card">
    <p class="muted" style="margin: 0;">Waystone records belong to the whole account, so each account is listed under
      its character with the most Ascendancy levels.</p>
  </div>
  <div class="card"><h2>Ascendancy</h2>${paragonLadderList(ladder)}</div>
  <div class="card"><h2>Waystones</h2>${waystoneList(waystones)}</div>`;
}

/** The Paragon ladder, top first, or a line saying no one is on it yet. */
export function paragonLadderList(ladder: ParagonCharacter[]) {
  return ladder.length
    ? html`<ul class="issues">${ladder.map((c, i) => html`<li class="row">
        <span>${i + 1}. ${classIcon(c.classId)}<strong>${c.name}</strong></span>
        <span class="muted">${jobName(c.classId)}, Ascendancy level ${c.level}${powerText(c.power)}</span>
      </li>`)}</ul>`
    : html`<p class="muted">No one has an Ascendancy level yet. ${REACHING_PARAGON}</p>`;
}

/** The best Waystone clears, best first, or a line saying no one has one yet. */
export function waystoneList(waystones: WaystoneRecord[]) {
  return waystones.length
    ? html`<ul class="issues">${waystones.map((r, i) => html`<li class="row">
        <span>${i + 1}. ${classIcon(r.classId)}<strong>${r.name}</strong></span>
        <span class="muted">${jobName(r.classId)}, ${waystoneText(r)}</span>
      </li>`)}</ul>`
    : html`<p class="muted">No one has cleared a Waystone yet. The Star Atlas in the Market Square opens them for
        characters at Ascendancy who have beaten Act 5.</p>`;
}

export function messagePage(title: string, message: string) {
  return html`<div class="card"><h1>${title}</h1><p>${message}</p><p><a href="/">Back to the home page</a></p></div>`;
}
