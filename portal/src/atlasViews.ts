// The Atlas tree page (#236): the account's nodes and points, with buttons that take a node or give one back in-game.

import { html, raw } from "hono/html";
import { type AtlasData, atlasOffer, atlasPoints, type AtlasProgress, branchTaken, treeAfter } from "./atlas.ts";
import { bitCount } from "./journal.ts";
import type { WebRequest } from "./store.ts";
import { count, requestLog } from "./views.ts";

/** What the page shows: the account's progress and Marks, its latest requests and those the game is still applying, and
 * whether one of its characters is online. */
export type AtlasView = { progress: AtlasProgress; marks: number; requests: WebRequest[]; settling: WebRequest[];
  online: boolean };

const STYLE = `
  .atlas-grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fit, minmax(min(100%, 330px), 1fr));
    margin-bottom: 1rem; }
  .atlas-grid > .card { margin-bottom: 0; }
  .atlas-branch h2 { display: flex; align-items: baseline; gap: .5rem; }
  .atlas-branch h2 small { margin-left: auto; font-size: .85rem; color: var(--muted); font-weight: 400; }
  .atlas-branch ol { list-style: none; margin: 0; padding: 0; }
  .atlas-branch li { position: relative; padding: 0 0 .9rem 1.6rem; }
  .atlas-branch li::before { content: ""; position: absolute; left: 0; top: .3rem; width: .8rem; height: .8rem;
    border: 2px solid var(--line); border-radius: 50%; background: var(--card); z-index: 1; }
  .atlas-branch li:not(:last-child)::after { content: ""; position: absolute; left: .45rem; top: .7rem; bottom: -.3rem;
    width: 2px; background: var(--line); }
  .atlas-branch li.taken::before { background: var(--gold); border-color: var(--gold); }
  .atlas-branch li.taken:not(:last-child)::after { background: var(--gold); }
  .atlas-branch li p { margin: .1rem 0 0; font-size: .92rem; }
  .atlas-branch li form { margin-top: .35rem; }
`;

/** The page. `error` says why a request was refused. */
export function atlasPage(data: AtlasData, view: AtlasView, reloadSeconds = 0, error: string | null = null) {
  const { progress, marks } = view;
  const tree = treeAfter(progress.tree, view.settling);
  const points = atlasPoints(data, progress);
  const name = ({ arg }: WebRequest) => data.nodes[Number(arg)]?.name ?? "a node";
  const button = (node: number) => {
    const kind = atlasOffer(data, progress, tree, marks, node);
    return kind ? html`<form method="post" action="/atlas/change"><input type="hidden" name="node" value="${node}">
      <input type="hidden" name="kind" value="${kind}">${
        kind === "AtlasTake" ? html`<button type="submit" aria-label="Take ${data.nodes[node].name}">Take</button>`
          : html`<button type="submit" class="link" aria-label="Give back ${data.nodes[node].name}">Give back (costs
            ${data.drop} Marks)</button>`}</form>` : "";
  };
  const branch = (title: string, b: number) => {
    const taken = branchTaken(tree, b);
    return html`<section class="card atlas-branch"><h2>${title}<small>${taken} of 5</small></h2><ol>
      ${data.nodes.slice(b * 5, b * 5 + 5).map(({ name, text }, i) => html`<li class="${i < taken ? "taken" : ""}">
        <strong>${name}</strong>${i < taken ? html` <span class="muted">(taken)</span>` : ""}<p>${text}</p>
        ${button(b * 5 + i)}</li>`)}</ol></section>`;
  };
  return html`<style>${raw(STYLE)}</style>
    ${error ? html`<p class="error">${error}</p>` : ""}
    <section class="card"><h2>Your points</h2>
      ${progress.open ? html`<p><strong>${points - bitCount(tree)} of ${points}</strong> left to spend. You have
        ${count(marks)} Marks.</p>` : html`<p>The tree opens with your first Waystones, at the Star Atlas.
        <a href="/guide/waystones">How Waystones work</a></p>`}
      <p>You get up to ${data.most} points:</p>
      <ul>
        <li>1 for every ${data.stars} Map Stars. You have ${progress.stars}.</li>
        <li>1 for every ${data.tiers} Waystone tiers cleared. Your best is ${progress.tier}.</li>
        <li>1 for each band guardian beaten. You've beaten ${progress.guardians} of ${data.guardians.length}.</li>
      </ul>
      <p>A run follows the tree of whoever opens its Waystone, if it's less than ${data.reach} tiers below their
        account's best clear. Free Tier 1 runs and band guardian fights don't follow any tree. The last three
        Instances nodes always follow your own account's tree, whoever opened the run.</p>
      ${requestLog("Your changes", view.requests, (request) =>
        `${request.kind === "AtlasTake" ? "Take" : "Give back"} ${name(request)}`, view.online,
        "Waiting: the game applies it once one of your characters logs in.", "/atlas/cancel")}
    </section>
    <div class="atlas-grid">${data.branches.map(branch)}</div>
    ${reloadSeconds ? html`<script>setTimeout(() => location.reload(), ${reloadSeconds * 1000});</script>` : ""}`;
}
