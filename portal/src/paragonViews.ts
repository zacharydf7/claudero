import { html, raw } from "hono/html";
import { jobName } from "./jobs.ts";
import { nodeIcon } from "./icons.ts";
import {
  FREE_RESETS, keystoneNeeds, keystonesHeld, nextLevelAt, nodeText, pathPoints, resetCost, topLevel, withKeystone,
  type ParagonData,
} from "./paragon.ts";
import type { OwnParagonCharacter, WebRequest } from "./store.ts";
import { classIcon, count, FLOURISH, powerText, REACHING_PARAGON, time } from "./views.ts";

/** How many of a character's latest requests its board's log lists. */
const REQUESTS_SHOWN = 3;

const STYLE = `
  .paragon { --parchment: #fdf8f1; --parchment-edge: #e6d5b5; --navy: #1d2f5e; }
  @media (prefers-color-scheme: dark) { .paragon { --parchment: #161d2e; --parchment-edge: #3a3f52;
    --navy: #c9d7ff; } }
  .page-head.paragon { background: linear-gradient(180deg, #7fb2e5 0, #b9d8f4 60%, #dcecf8 100%); }
  .page-head img { position: absolute; bottom: 0; height: 100%; }
  .page-head .art-left { left: 0; -webkit-mask-image: linear-gradient(90deg, #000 70%, transparent);
    mask-image: linear-gradient(90deg, #000 70%, transparent); }
  .page-head .art-right { right: 0; -webkit-mask-image: linear-gradient(90deg, transparent, #000 22%);
    mask-image: linear-gradient(90deg, transparent, #000 22%); }
  .page-head.paragon .inner { max-width: 1480px; padding: 1.4rem 1rem 0 15rem; }
  .page-head.paragon p { max-width: 27rem; }
  main:has(.paragon-layout) { max-width: 1480px; }
  .paragon-layout { display: grid; grid-template-columns: 210px minmax(0, 1fr); gap: 1.25rem; align-items: start; }
  .side-nav { display: flex; flex-direction: column; gap: .6rem; }
  .side-nav a { display: flex; align-items: center; gap: .5rem; padding: .6rem .8rem; border-radius: 8px;
    font: 1.05rem var(--serif); color: var(--navy); text-decoration: none; background: var(--parchment);
    border: 1px solid var(--parchment-edge); box-shadow: 0 1px 3px rgb(60 40 10 / 12%); }
  .side-nav a:hover { border-color: var(--gold); }
  .side-nav a.here { color: #fff; background: linear-gradient(180deg, #3d5a92, #2a4275); border-color: var(--gold); }
  .side-nav .class-icon { margin: 0; }
  .side-art { margin-top: .4rem; border-radius: 10px; overflow: hidden; -webkit-mask-image: linear-gradient(180deg,
    transparent, #000 18%); mask-image: linear-gradient(180deg, transparent, #000 18%); }
  .side-art img { display: block; width: 100%; height: auto; }
  .paragon-main { container-type: inline-size; position: relative; margin-top: -3.5rem; background: var(--parchment);
    border: 1px solid var(--parchment-edge); border-radius: 12px;
    padding: 1rem; box-shadow: 0 4px 14px rgb(60 40 10 / 12%); }
  main:has(.paragon-layout)::before { display: none; }
  .paragon-main::before { content: ""; position: absolute; top: -8px; left: 50%; width: 12px; height: 12px;
    background: #ffd76a; border: 2px solid var(--parchment); transform: translateX(-50%) rotate(45deg); }
  .paragon h2, .paragon h3 { font-family: var(--serif); font-weight: 400; color: var(--navy); }
  .intro { display: grid; grid-template-columns: 200px minmax(0, 1fr) 300px; gap: 1rem; align-items: center;
    padding: .75rem 1rem; margin-bottom: 1rem; border: 1px solid var(--parchment-edge); border-radius: 10px;
    background: linear-gradient(90deg, #fbf1df, var(--parchment) 40%, var(--parchment)); }
  .intro h2 { grid-column: 1 / -1; display: flex; align-items: center; gap: .6rem; margin: 0; font-size: 1.5rem;
    padding-bottom: .35rem; border-bottom: 1px solid var(--parchment-edge); }
  .intro p { margin: 0; font-size: .92rem; }
  .intro .chibis { width: 100%; height: auto; mix-blend-mode: multiply; }
  .intro .crystal { width: 100%; height: auto; border-radius: 6px; -webkit-mask-image: linear-gradient(90deg,
    transparent, #000 25%); mask-image: linear-gradient(90deg, transparent, #000 25%); }
  @media (prefers-color-scheme: dark) { .intro { background: var(--parchment); }
    .intro .chibis { mix-blend-mode: normal; } }
  .pchar { padding: 1rem; margin-bottom: 1rem; border: 1px solid var(--parchment-edge); border-radius: 10px;
    background: var(--card); scroll-margin-top: 5rem; }
  .pchar-head { display: flex; flex-wrap: wrap; align-items: center; gap: .4rem .75rem; }
  .pchar-head h2 { margin: 0; font-size: 1.35rem; }
  .pchar-head .facts { color: var(--muted); font-size: .9rem; margin-right: auto; }
  .online-dot { display: inline-block; width: .55rem; height: .55rem; border-radius: 50%; background: #2fa84f;
    vertical-align: middle; margin-left: .2rem; }
  .pill { font-weight: 500; color: var(--text); border-color: var(--parchment-edge); background: var(--parchment);
    padding: .2rem .65rem; font-size: .82rem; }
  .bar { height: 7px; border-radius: 4px; background: var(--raised); overflow: hidden; margin: .7rem 0 .4rem; }
  .bar span { display: block; height: 100%; background: linear-gradient(90deg, #2c62bd, #4f8ee6); }
  .points-row { display: flex; flex-wrap: wrap; align-items: center; gap: .5rem 1rem; min-height: 2.3rem;
    margin: .5rem 0 .9rem; }
  .points-row p { margin: 0 auto 0 0; }
  details.reset { position: relative; }
  details.reset summary { list-style: none; cursor: pointer; padding: .35rem .85rem; border-radius: 6px;
    border: 1px solid var(--parchment-edge); background: var(--parchment); color: var(--navy); font-weight: 600; }
  details.reset summary::-webkit-details-marker { display: none; }
  details.reset .pop { position: absolute; right: 0; top: calc(100% + .4rem); z-index: 5; width: 18rem; padding: .75rem;
    border: 1px solid var(--parchment-edge); border-radius: 8px; background: var(--card);
    box-shadow: 0 6px 18px rgb(30 40 70 / 22%); }
  details.reset .pop p { margin: 0 0 .6rem; font-size: .88rem; }
  .paths { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: .6rem; }
  .path { border: 1px solid var(--parchment-edge); border-radius: 10px; background: var(--parchment);
    overflow: hidden; }
  .path h3 { display: flex; align-items: center; gap: .45rem; margin: 0; padding: .45rem .55rem; font-size: 1.12rem;
    border-bottom: 1px solid var(--parchment-edge); }
  .path h3 img { width: 30px; height: 30px; object-fit: contain; mix-blend-mode: multiply; }
  .path h3 small { font: .78rem system-ui, sans-serif; color: var(--muted); white-space: nowrap; }
  .path.might h3 { background: linear-gradient(90deg, #f6d9cf, transparent 70%); }
  .path.sorcery h3 { background: linear-gradient(90deg, #e6dcf3, transparent 70%); }
  .path.precision h3 { background: linear-gradient(90deg, #f7e3cc, transparent 70%); }
  .path.bulwark h3 { background: linear-gradient(90deg, #f3e6c4, transparent 70%); }
  .path.flow h3 { background: linear-gradient(90deg, #d8e7f6, transparent 70%); }
  @media (prefers-color-scheme: dark) { .path h3 { background: none !important; }
    .path h3 img { mix-blend-mode: normal; border-radius: 6px; } }
  .node { display: grid; grid-template-columns: 26px minmax(0, 1fr) auto; gap: .5rem; align-items: center;
    padding: .5rem .55rem; border-bottom: 1px solid var(--parchment-edge); font-size: .82rem; }
  .node:last-child { border-bottom: 0; }
  .node .node-icon { width: 24px; height: 24px; color: var(--muted); }
  .node.taken .node-icon { color: var(--accent); }
  .node.full { background: color-mix(in srgb, var(--gold) 10%, transparent); }
  .node.full .node-icon { color: var(--gold); }
  .node-count { color: var(--muted); }
  .node.queued { outline: 2px dashed color-mix(in srgb, var(--gold) 75%, transparent); outline-offset: -3px; }
  .node-queued { color: #9a6b00; font-weight: 600; }
  @media (prefers-color-scheme: dark) { .node-queued { color: var(--gold); } }
  .queue { margin: 0 0 .9rem; padding: .6rem .8rem; border: 1px dashed var(--gold); border-radius: 8px;
    background: color-mix(in srgb, var(--gold) 8%, transparent); font-size: .88rem; }
  .queue p { margin: 0 0 .3rem; }
  .queue ul { list-style: none; padding: 0; margin: 0 0 .3rem; }
  .queue li { display: flex; align-items: center; justify-content: space-between; gap: .5rem; padding: .15rem 0; }
  .queue form { margin: 0; }
  .queue button { padding: .15rem .6rem; font-size: .8rem; }
  .node-buttons { display: flex; gap: .25rem; }
  .node-buttons form { margin: 0; }
  .paragon button.small, .paragon .pop button { background: linear-gradient(180deg, #4c86de, #2f63bd); color: #fff;
    box-shadow: inset 0 1px 0 rgb(255 255 255 / 30%); }
  .paragon button.small { min-width: 1.9rem; padding: .15rem .4rem; font-size: .8rem; }
  .paragon button.busy { position: relative; color: transparent; cursor: default; opacity: 1; }
  .paragon button.busy::after { content: ""; position: absolute; inset: 0; margin: auto; width: .8rem; height: .8rem;
    border: 2px solid #fff; border-right-color: transparent; border-radius: 50%; animation: spin .7s linear infinite; }
  @keyframes spin { to { transform: rotate(360deg); } }
  .keystones { padding: .5rem .55rem .6rem; background: color-mix(in srgb, var(--gold) 6%, transparent); }
  .keystones h4 { margin: 0 0 .15rem; font: 400 1rem var(--serif); color: var(--navy); }
  .keystones .key-at { margin: .45rem 0 .25rem; font-size: .76rem; color: var(--muted); }
  .keystones form { margin: 0 0 .3rem; }
  .paragon button.keystone { display: block; width: 100%; padding: .4rem .55rem; border-radius: 8px; text-align: left;
    font-size: .8rem; font-weight: 400; line-height: 1.35; color: var(--text); background: var(--card);
    border: 1px solid var(--parchment-edge); box-shadow: none; }
  .paragon button.keystone strong { display: block; color: var(--navy); }
  .paragon button.keystone:hover:not(:disabled) { border-color: var(--gold); }
  .paragon button.keystone:disabled { opacity: .85; border-style: dashed; }
  .paragon button.keystone.held { border: 2px solid var(--gold); opacity: 1;
    background: color-mix(in srgb, var(--gold) 16%, var(--card)); }
  .paragon button.keystone.held strong::after { content: " \\2713"; color: var(--gold); }
  .paragon button.keystone.busy { color: transparent; }
  .paragon button.keystone.busy strong { color: transparent; }
  .paragon button.keystone.busy::after { border-color: var(--navy); border-right-color: transparent; }
  details.log { margin-top: .9rem; font-size: .88rem; }
  details.log summary { cursor: pointer; color: var(--muted); }
  details.log ul { list-style: none; padding: 0; margin: .4rem 0 0; }
  .toast { position: fixed; right: 1rem; bottom: 1rem; z-index: 20; max-width: 22rem; padding: .7rem 1rem;
    border-radius: 8px; border-left: 4px solid var(--up); background: var(--card); color: var(--text);
    box-shadow: 0 8px 24px rgb(20 30 60 / 28%); }
  .toast.bad { border-left-color: var(--down); }
  .toast:empty { opacity: 0; pointer-events: none; }
  @container (max-width: 1050px) { .intro { grid-template-columns: 170px minmax(0, 1fr); }
    .intro .crystal { display: none; } }
  @container (max-width: 620px) { .intro { grid-template-columns: 1fr; } .intro .chibis { display: none; } }
  @media (max-width: 1100px) { .paragon-layout { grid-template-columns: 1fr; }
    .side-nav { flex-direction: row; flex-wrap: wrap; } .side-art { display: none; }
    .page-head.paragon .inner { padding-left: 1rem; } .page-head .art-left { display: none; }
    .page-head .art-right { opacity: .4; } .paragon-main { margin-top: 0; }
    main:has(.paragon-layout)::before { display: block; } .paragon-main::before { display: none; } }
`;

// The board's buttons send their form in the background, so a click changes the board at once: the node's count,
// its path's total and the points to spend. The character's card is then fetched again: the corner notice says what
// the game did as soon as it applies the change, and the card is swapped in once the game has saved it. Without
// scripts, the forms post as usual.
const SCRIPT = `(() => {
  const toast = document.querySelector(".toast");
  let hide;
  const say = (text, bad) => {
    toast.textContent = text;
    toast.className = bad ? "toast bad" : "toast";
    clearTimeout(hide);
    hide = setTimeout(() => { toast.textContent = ""; }, 7000);
  };
  const plural = (n, word) => n === 1 ? word : word + "s";
  const settle = (card) => {
    const free = Number(card.dataset.free);
    const level = Number(card.dataset.level);
    card.querySelector(".free").textContent = free;
    card.querySelector(".free-word").textContent = plural(free, "point");
    card.querySelector(".spent").textContent = level - free;
    card.querySelectorAll(".path").forEach((path) => {
      const points = [...path.querySelectorAll(".node")].reduce((sum, node) => sum + Number(node.dataset.points), 0);
      path.querySelector(".path-points").textContent = "(" + points + " " + plural(points, "point") + ")";
    });
    card.querySelectorAll(".node").forEach((node) => {
      const points = Number(node.dataset.points);
      const room = Number(node.dataset.max) - points;
      const step = Number(node.dataset.step);
      node.querySelector(".node-label").textContent = points
        ? node.dataset.text.replace("%d", points * step) : node.dataset.text.replace("%d", step) + " per point";
      node.querySelector(".node-count").textContent = points + " / " + node.dataset.max;
      node.classList.toggle("taken", points > 0);
      node.classList.toggle("full", room === 0);
      const [one, many] = node.querySelectorAll("form");
      const most = Math.min(free, room);
      one.hidden = most < 1;
      many.hidden = most < 2;
      many.elements.points.value = most;
      many.querySelector("button").textContent = "+" + most;
      many.querySelector("button").setAttribute("aria-label",
        "Spend " + most + " points on " + node.dataset.text.replace("%d", step) + " per point");
    });
    // A keystone can be taken with the points in its path and one of the places left, or the other one's place.
    const held = card.querySelectorAll(".keystone.held").length;
    card.querySelector(".keys-held").textContent = held;
    card.querySelectorAll(".key-row").forEach((row) => {
      const points = [...row.closest(".path").querySelectorAll(".node")]
        .reduce((sum, node) => sum + Number(node.dataset.points), 0);
      const room = held < Number(card.dataset.keys) || row.querySelector(".held");
      row.querySelectorAll(".keystone").forEach((button) => {
        const on = button.classList.contains("held");
        button.disabled = !on && (points < Number(row.dataset.at) || !room);
        button.setAttribute("aria-pressed", on);
        button.form.elements.take.value = on ? 0 : 1;
      });
    });
  };
  const sending = new Map();
  const clicks = new Map();
  const watching = new Set();
  const watch = async (id) => {
    if (watching.has(id)) return;
    watching.add(id);
    // The game's answers already on the card are old news.
    const told = new Set([...document.querySelectorAll("#c" + id + " details.log li:not(.muted)")]
      .map((li) => li.dataset.id));
    for (;;) {
      await new Promise((done) => setTimeout(done, 1500));
      if (sending.get(id)) continue;
      const click = clicks.get(id);
      let response;
      try { response = await fetch("/ascendancy/" + id + "/card"); } catch { continue; }
      if (!response.ok || response.redirected) {
        location.reload();
        return;
      }
      const fresh = document.createElement("template");
      fresh.innerHTML = await response.text();
      // A click while the card was on its way makes it out of date.
      if (clicks.get(id) !== click) continue;
      // The log lists the newest first: of the answers that are news, a refusal matters most.
      const news = [...fresh.content.querySelectorAll("details.log li:not(.muted)")]
        .filter((li) => !told.has(li.dataset.id));
      news.forEach((li) => told.add(li.dataset.id));
      const shown = news.find((li) => li.classList.contains("error")) || news[0];
      if (shown) say(shown.firstChild.textContent.trim(), shown.classList.contains("error"));
      // The card says itself whether the game still has to apply or save a change.
      const card = fresh.content.firstElementChild;
      if (card.dataset.waiting === "1") continue;
      document.getElementById("c" + id).replaceWith(card);
      localTimes(card);
      break;
    }
    watching.delete(id);
  };
  document.addEventListener("submit", async (event) => {
    const form = event.target;
    const card = form.closest(".pchar");
    if (!card) return;
    event.preventDefault();
    const id = card.dataset.char;
    clicks.set(id, (clicks.get(id) || 0) + 1);
    // Read before settle(), which rewrites the +N form's points for the next click.
    const body = new URLSearchParams(new FormData(form));
    if (form.classList.contains("spend")) {
      const node = form.closest(".node");
      const points = Number(form.elements.points.value);
      node.dataset.points = Number(node.dataset.points) + points;
      card.dataset.free = Number(card.dataset.free) - points;
    } else if (form.classList.contains("reset")) {
      card.querySelectorAll(".node").forEach((node) => { node.dataset.points = 0; });
      card.querySelectorAll(".keystone.held").forEach((button) => { button.classList.remove("held"); });
      card.dataset.free = card.dataset.level;
    } else if (form.classList.contains("key")) {
      const on = form.elements.take.value === "1";
      form.closest(".key-row").querySelectorAll(".held").forEach((button) => { button.classList.remove("held"); });
      form.querySelector(".keystone").classList.toggle("held", on);
    }
    settle(card);
    // Until the site has the click, the clicked button spins, shown even if the click used up what it spends, and
    // the card's other buttons wait.
    const clicked = event.submitter;
    form.hidden = false;
    const buttons = [...card.querySelectorAll("button")].filter((button) => !button.disabled);
    buttons.forEach((button) => { button.disabled = true; });
    clicked.classList.add("busy");
    sending.set(id, (sending.get(id) || 0) + 1);
    let response = null;
    try {
      response = await fetch(form.action, { method: "POST", body,
        headers: { "X-Fetch": "1" } });
    } catch {}
    sending.set(id, sending.get(id) - 1);
    clicked.classList.remove("busy");
    buttons.forEach((button) => { button.disabled = false; });
    settle(card);
    if (form.closest("details")) form.closest("details").open = false;
    // Disabling the clicked button took the keyboard's focus away.
    if (!form.hidden && document.activeElement === document.body) clicked.focus();
    const sent = response && response.status === 204;
    if (sent) {
      say(form.classList.contains("cancel") ? "Taken back." : card.dataset.online === "1"
        ? "Sent: the game applies it in a few seconds." : "Sent: the game applies it when " + card.dataset.name
        + " logs in.");
    } else {
      say(response && response.status === 400 ? await response.text() : "That didn't go through. Try again.", true);
    }
    // The card fetched again shows what's still waiting.
    watch(id);
  });
  document.querySelectorAll(".pchar[data-waiting='1']").forEach((card) => watch(card.dataset.char));
})();`;

/**
 * A request's line in its character's log: what the game did with it, or that it's waiting. An offline character's
 * waiting requests are in its queue instead.
 */
function requestLine(request: WebRequest) {
  if (request.state === "pending") {
    return html`<li class="muted" data-id="${request.id}">Sent: the game applies it in a few seconds.</li>`;
  }
  const state = request.state === "done" ? "notice" : "error";
  return html`<li class="${state}" data-id="${request.id}">${request.message}
    <span class="muted">${time(request.createdAt)}</span></li>`;
}

/**
 * A node's row: its icon, text and count, with the `queued` points of those still waiting for the game, and its +1
 * and +N buttons, hidden while they can't be used.
 */
function paragonNode(c: OwnParagonCharacter, data: ParagonData, index: number, free: number, points: number,
  queued: number) {
  const node = data.nodes[index];
  const most = Math.min(free, node.max - points);
  const spend = (amount: number, shown: boolean) => html`<form class="spend" method="post"
      action="/ascendancy/${c.charId}/spend"${shown ? "" : raw(" hidden")}>
      <input type="hidden" name="node" value="${index}"><input type="hidden" name="points" value="${amount}">
      <button class="small" type="submit"
        aria-label="${`Spend ${amount} ${amount === 1 ? "point" : "points"} on ${nodeText(node, 1)} per point`}"
        >+${amount}</button>
    </form>`;
  return html`<div class="node${points ? " taken" : ""}${points === node.max ? " full" : ""}${queued ? " queued" : ""}"
    data-text="${node.text}" data-step="${node.step}" data-max="${node.max}" data-points="${points}">
    ${nodeIcon(node.text)}
    <div>
      <div class="node-label">${points ? nodeText(node, points) : `${nodeText(node, 1)} per point`}</div>
      <div class="node-count">${points} / ${node.max}</div>
      ${queued ? html`<div class="node-queued">${queued} of them waiting</div>` : ""}
    </div>
    <div class="node-buttons">${spend(1, most >= 1)}${spend(Math.max(most, 2), most >= 2)}</div>
  </div>`;
}

/**
 * The character's board as it will be once the game applies its waiting `requests` (newest first, as the store gives
 * them), worked out as the game does: oldest first, a reset clears the board, and a spend adds what fits in the points
 * left and the node's room, and a keystone is taken or let go of (withKeystone). `queued` holds each node's points still
 * waiting.
 */
function plannedBoard(c: OwnParagonCharacter, data: ParagonData, level: number, requests: WebRequest[]) {
  const ranks = data.nodes.map((_, i) => c.ranks[i] ?? 0);
  const queued = ranks.map(() => 0);
  let keys = c.keys;
  for (const request of requests.filter((r) => r.state === "pending").reverse()) {
    if (request.kind === "ParagonReset") {
      ranks.fill(0);
      queued.fill(0);
      keys = 0;
      continue;
    }
    if (request.kind === "ParagonKey") {
      const [key, take] = request.arg.split(",").map(Number);
      keys = withKeystone(data, keys, ranks, key, take === 1);
      continue;
    }
    const [node, want] = request.arg.split(",").map(Number);
    const free = level - ranks.reduce((sum, points) => sum + points, 0);
    const add = Math.max(0, Math.min(want, free, data.nodes[node].max - ranks[node]));
    ranks[node] += add;
    queued[node] += add;
  }
  return { ranks, queued, keys };
}

/** What a waiting request will do, for the queue. */
function requestText(request: WebRequest, data: ParagonData) {
  if (request.kind === "ParagonReset") return "Reset every point";
  const [index, amount] = request.arg.split(",").map(Number);
  if (request.kind === "ParagonKey") return `${amount ? "Take" : "Let go of"} ${data.keystones[index].name}`;
  return `${amount} ${amount === 1 ? "point" : "points"} on ${nodeText(data.nodes[index], 1)} per point`;
}

/** A path's keystones: two to choose from at each of the board's thresholds, `inPath` points into it. */
function pathKeystones(c: OwnParagonCharacter, data: ParagonData, path: number, inPath: number, keys: number) {
  const perPath = 2 * data.keyAt.length;
  const full = keystonesHeld(data, keys).length >= data.keyMost;
  return html`<div class="keystones"><h4>Keystones</h4>
    ${data.keyAt.map((at, row) => {
      const pair = [0, 1].map((side) => perPath * path + 2 * row + side);
      const open = inPath >= at && (!full || pair.some((key) => keys & 1 << key));
      return html`<div class="key-row" data-at="${at}">
        <div class="key-at">At ${at} points, one of:</div>
        ${pair.map((key) => {
          const held = (keys & 1 << key) !== 0;
          return html`<form class="key" method="post" action="/ascendancy/${c.charId}/key">
            <input type="hidden" name="key" value="${key}"><input type="hidden" name="take" value="${held ? 0 : 1}">
            <button class="keystone${held ? " held" : ""}" type="submit" aria-pressed="${held}"${
              held || open ? "" : raw(" disabled")}><strong>${data.keystones[key].name}</strong>
              ${data.keystones[key].text}</button>
          </form>`;
        })}
      </div>`;
    })}
  </div>`;
}

/** An offline character's waiting requests, oldest first, each with a button that takes it back. */
function queuePanel(c: OwnParagonCharacter, data: ParagonData, waiting: WebRequest[]) {
  const cancel = (label: string, id: number | null, about: string) => html`<form class="cancel" method="post"
    action="/ascendancy/${c.charId}/cancel">${id === null ? "" : html`<input type="hidden" name="request" value="${id}">`}
    <button type="submit" aria-label="${about}">${label}</button></form>`;
  return html`<div class="queue">
    <p><strong>Waiting for ${c.name} to log in.</strong> The board below shows these as done already.</p>
    <ul>${[...waiting].reverse().map((r) => {
      const text = requestText(r, data);
      return html`<li><span>${text}</span>${cancel("Take back", r.id,
        r.kind === "ParagonReset" ? `Take back ${c.name}'s reset`
          : r.kind === "ParagonKey" ? `Take back ${c.name}'s keystone change: ${text}` : `Take back ${text} for ${c.name}`)}</li>`;
    })}</ul>
    ${waiting.length > 1 ? cancel("Take back all", null, `Take back all of ${c.name}'s waiting changes`) : ""}
  </div>`;
}

/**
 * A character's card: its level, points and board, its reset, and its latest requests. `waiting` says the game still
 * has to apply or save one of them, and the page's script fetches the card again until it hasn't.
 */
export function paragonCard(c: OwnParagonCharacter, data: ParagonData, requests: WebRequest[], marks: number,
  nowSeconds: number, waiting: boolean) {
  const level = c.level;
  const { ranks, queued, keys } = plannedBoard(c, data, level, requests);
  const spent = ranks.reduce((sum, points) => sum + points, 0);
  const free = Math.max(0, level - spent);
  const perPath = data.nodes.length / data.paths.length;
  const cost = data.fees ? resetCost(c, nowSeconds) : 0;
  const top = topLevel(data, c.classId);
  const pending = c.online ? [] : requests.filter((r) => r.state === "pending");
  const shown = requests.filter((r) => !pending.includes(r)).slice(0, REQUESTS_SHOWN);
  return html`<section class="pchar" id="c${c.charId}" data-char="${c.charId}" data-name="${c.name}"
    data-online="${c.online ? 1 : 0}" data-level="${level}" data-free="${free}" data-keys="${data.keyMost}"
    data-waiting="${waiting ? 1 : 0}">
    <div class="pchar-head">
      <h2>${classIcon(c.classId)}${c.name}</h2>
      <span class="facts">${jobName(c.classId)}, Ascendancy level ${level} of ${top}${powerText(c.power)}${
        c.online ? html`, online <span class="online-dot" aria-hidden="true"></span>` : ""}</span>
    </div>
    <p class="muted" style="margin: 0;">${level < top
      ? `The next Ascendancy level comes at base level ${nextLevelAt(data, level)}.` : "At the highest Ascendancy level."}</p>
    <div class="points-row">
      <p><strong class="free">${free}</strong> <span class="free-word">${free === 1 ? "point" : "points"}</span> to
        spend, <span class="spent">${spent}</span> of ${level} spent. Keystones held: <span class="keys-held">${
        keystonesHeld(data, keys).length}</span> of ${data.keyMost}.</p>
      ${spent
        ? html`<details class="reset">
            <summary>Reset Points</summary>
            <div class="pop">
              <p>${cost
                ? `Resetting gives back every point and clears your keystones, for ${cost} Marks. You have ${
                  count(marks)}.`
                : !data.fees ? "Resetting gives back every point and clears your keystones. It's free."
                : `Resetting gives back every point and clears your keystones. It's free ${FREE_RESETS - c.resets} more
                  ${FREE_RESETS - c.resets === 1 ? "time" : "times"}, then it costs Marks.`}</p>
              <form class="reset" method="post" action="/ascendancy/${c.charId}/reset">
                <input type="hidden" name="cost" value="${cost}">
                <button type="submit"${cost > marks ? raw(" disabled") : ""}>Reset ${c.name}'s points</button>
              </form>
            </div>
          </details>`
        : ""}
    </div>
    ${pending.length ? queuePanel(c, data, pending) : ""}
    <div class="paths">${data.paths.map((path, p) => {
      const inPath = pathPoints(data, ranks, p);
      // Each path's header takes its color and its icon in static/paragon from its name.
      return html`<div class="path ${path.toLowerCase()}">
        <h3><img src="/static/paragon/${path.toLowerCase()}.png" alt="">${path}
          <small class="path-points">(${inPath} ${inPath === 1 ? "point" : "points"})</small></h3>
        ${Array.from({ length: perPath }, (_, i) => paragonNode(c, data, perPath * p + i, free, ranks[perPath * p + i],
          queued[perPath * p + i]))}
        ${pathKeystones(c, data, p, inPath, keys)}
      </div>`;
    })}</div>
    ${shown.length
      ? html`<details class="log">
          <summary>Recent changes</summary>
          <ul class="requests">${shown.map(requestLine)}</ul>
        </details>`
      : ""}
  </section>`;
}

/** The Paragon page's header band: its title over the mockup's art. */
export const PARAGON_HEAD = html`<div class="page-head paragon">
  <img class="art-left" src="/static/paragon/head-left.jpg" alt="">
  <img class="art-right" src="/static/paragon/head-right.jpg" alt="">
  <div class="inner"><div class="head-text">
    <h1>Ascendancy Board</h1>${FLOURISH}
    <p>Keep growing past base level 99. Earn Ascendancy levels, unlock gradual bonuses and strengthen all of your
      characters.</p>
  </div></div>
</div>`;

/**
 * The account's characters at Paragon, each with its board. `requests` holds the account's latest requests,
 * `waiting` the characters whose cards the page keeps fetching, and `error` explains a request the site refused.
 */
export function paragonPage(characters: OwnParagonCharacter[], data: ParagonData, requests: WebRequest[],
  marks: number, nowSeconds: number, waiting: Set<number>, yourPage: boolean, error: string | null = null) {
  return html`<style>${raw(STYLE)}</style>
  <div class="paragon paragon-layout">
    <nav class="side-nav" aria-label="Ascendancy">
      <a class="here" href="#top">Ascendancy Board</a>
      ${characters.map((c) => html`<a href="#c${c.charId}">${classIcon(c.classId)}${c.name}</a>`)}
      <a href="#how">How It Works</a>
      ${yourPage ? html`<a href="/your-page">Your Page</a>` : ""}
      <div class="side-art" aria-hidden="true"><img src="/static/paragon/side.jpg" alt=""></div>
    </nav>
    <div class="paragon-main" id="top">
      <section class="intro" id="how">
        <h2><img src="/static/paragon/emblem.png" alt="" width="51" height="26">Your Ascendancy</h2>
        <img class="chibis" src="/static/paragon/chibis.jpg" alt="">
        <p>${REACHING_PARAGON} It gains an Ascendancy level for every ${data.every} base levels past ${data.from}, and
          each Ascendancy level gives a point to spend on the board's five paths. At ${data.keyAt[0]}, ${data.keyAt[1]} and
          ${data.keyAt[2]} points a path opens a choice of two keystones, rules that change how you play; you can hold
          ${data.keyMost} in all, and changing them is free. Spend points here or with @ascendancy in the game.</p>
        <img class="crystal" src="/static/paragon/crystal.jpg" alt="">
      </section>
      ${error ? html`<p class="error">${error}</p>` : ""}
      ${characters.length
        ? characters.map((c) => paragonCard(c, data, requests.filter((r) => r.charId === c.charId), marks,
          nowSeconds, waiting.has(c.charId)))
        : html`<p class="muted">None of your characters has reached Ascendancy yet.</p>`}
    </div>
  </div>
  <div class="toast" role="status" aria-live="polite"></div>
  <script>${raw(SCRIPT)}</script>`;
}
