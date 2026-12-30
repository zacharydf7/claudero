// Your Page (#312): each fourth-class character's own page, with buttons that change its keystone and runes in-game.

import { html, raw } from "hono/html";
import { bitCount } from "./journal.ts";
import type { AccountCharacter, WebRequest } from "./store.ts";
import { classIcon, requestLog } from "./views.ts";
import { type CharacterPage, firstKeystone, type PageRune, pageAfter, runeOpen, type YourPageData } from "./yourPage.ts";

/** A fourth-class character, with what its page says (null while it's blank), its latest requests, newest first, and
 * those of them that the game hasn't applied or saved yet. */
export type PageCharacter = { character: AccountCharacter; page: CharacterPage | null; requests: WebRequest[];
  settling: WebRequest[] };

const STYLE = `
  .your-page h2 { display: flex; align-items: center; gap: .5rem; }
  .your-page h2 small { margin-left: auto; font-size: .85rem; color: var(--muted); font-weight: 400; }
  .page-keys { display: grid; gap: .8rem; grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr)); }
  .page-keys > div { padding: .7rem .8rem; border: 1px solid var(--line); border-radius: 8px; }
  .page-keys > .held { border: 2px solid var(--gold);
    background: color-mix(in srgb, var(--gold) 12%, var(--card)); }
  .page-keys p, .page-runes p { margin: .2rem 0 .5rem; font-size: .92rem; }
  .page-runes { list-style: none; margin: 0; padding: 0; display: grid; gap: .1rem 1.4rem;
    grid-template-columns: repeat(auto-fit, minmax(min(100%, 330px), 1fr)); }
  .page-runes li { padding: .5rem 0; border-top: 1px solid var(--line); }
  .page-runes li.held strong { color: var(--gold); }
`;

const written = html` <span class="muted">(on the page)</span>`;

/** What a request asks for. */
function change(data: YourPageData, { kind, arg }: WebRequest) {
  const [n, take] = arg.split(",").map(Number);
  if (kind === "PageKey") return `Write ${data.keystones[n - 1]?.name ?? "a keystone"}`;
  return `${take ? "Write" : "Rub out"} ${data.runes[n]?.name ?? "a rune"}`;
}

/** A character's card. `favors` has the account's #HallFav bits, which open the gods' runes. */
function characterCard(data: YourPageData, { character, page, requests, settling }: PageCharacter, favors: number) {
  const heading = html`<h2>${classIcon(character.classId)}${character.name}
    <small>Level ${character.baseLevel}</small></h2>`;
  if (!page) {
    return html`<section class="card your-page" id="c${character.charId}">${heading}
      <p>This page isn't open yet. Finish Your Name Here with ${character.name} first: it starts at Window 2, in Folio,
        from level ${data.level} once Position Vacant is done.</p></section>`;
  }
  const { key, runes } = pageAfter(page, settling);
  const first = firstKeystone(data, character.classId)!;
  const post = (action: string, fields: Record<string, number>, label: string, name: string) =>
    html`<form method="post" action="/your-page/${character.charId}/${action}">
      ${Object.entries(fields).map(([field, value]) => html`<input type="hidden" name="${field}" value="${value}">`)}
      <button type="submit" aria-label="${label} ${name}">${label}</button></form>`;
  const keystone = (n: number) => {
    const { name, text } = data.keystones[n - 1];
    return html`<div${n === key ? raw(' class="held"') : ""}><strong>${name}</strong>${n === key ? written : ""}
      <p>${text}</p>${n === key ? "" : post("key", { key: n }, "Write", name)}</div>`;
  };
  const rune = (r: PageRune, i: number) => {
    const held = (runes >> i & 1) > 0;
    const button = held ? post("rune", { rune: i, take: 0 }, "Rub out", r.name)
      : !runeOpen(r, favors) ? html`<p class="muted">Opens with ${r.god}'s feat in the Proving Hall. ${r.trial}:
        ${r.feat}.</p>`
        : bitCount(runes) < data.most ? post("rune", { rune: i, take: 1 }, "Write", r.name) : "";
    return html`<li${held ? raw(' class="held"') : ""}><strong>${r.name}</strong>${held ? written : ""}<p>${r.text}</p>
      ${button}</li>`;
  };
  return html`<section class="card your-page" id="c${character.charId}">${heading}
    <h3>Keystone</h3><div class="page-keys">${keystone(first)}${keystone(first + 1)}</div>
    <h3>Runes (${bitCount(runes)} of ${data.most})</h3>
    <ul class="page-runes">${data.runes.map(rune)}</ul>
    ${requestLog("Changes", requests, (request) => change(data, request), character.online,
      `Waiting: the game applies it once ${character.name} logs in.`, `/your-page/${character.charId}/cancel`)}
  </section>`;
}

/** The page. `error` says why a request was refused. */
export function yourPagePage(data: YourPageData, characters: PageCharacter[], favors: number, reloadSeconds = 0,
  error: string | null = null) {
  return html`<style>${raw(STYLE)}</style>
    ${error ? html`<p class="error">${error}</p>` : ""}
    <section class="card"><p>A fourth class has a page of its own, filed in Folio. It holds one of two keystones made for
      the class, and ${data.most} runes. They come on top of your <a href="/ascendancy">Ascendancy keystones</a>, and
      changing them is free, here or with @page in the game.</p></section>
    ${characters.map((character) => characterCard(data, character, favors))}
    ${reloadSeconds ? html`<script>setTimeout(() => location.reload(), ${reloadSeconds * 1000});</script>` : ""}`;
}
