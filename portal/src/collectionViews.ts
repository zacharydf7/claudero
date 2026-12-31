// The Uniques page's collection: every unique, set piece and Masterwork, the ones an account has never found as
// silhouettes, and what an item's ranks give now and next.

import { html, raw } from "hono/html";
import { UNIQUE_RANKS } from "./calc/status.ts";
import type { CollectionItem, CollectionKind, CollectionPick, RankLine } from "./collection.ts";
import { itemIcon, option } from "./databaseViews.ts";
import { SLOTS } from "./databaseSearch.ts";
import type { AccountCharacter, ItemStack } from "./store.ts";
import { UNIQUE_TIERS, type UniqueData } from "./uniques.ts";
import { copiesLink, rankBadge } from "./uniquesViews.ts";
import { count } from "./views.ts";

const STYLE = `
  .finds { display: grid; gap: .5rem; grid-template-columns: repeat(auto-fill, minmax(7.5rem, 1fr)); margin: 0 0 1rem; }
  .find { position: relative; display: flex; flex-direction: column; align-items: center; gap: .3rem;
    padding: .6rem .3rem; border: 1px solid var(--line); border-radius: 8px; background: var(--card);
    color: var(--text); font-size: .8rem; line-height: 1.2; text-align: center; text-decoration: none; }
  .find .db-icon { width: 48px; height: 48px; image-rendering: pixelated; }
  .find .badge { position: absolute; top: .3rem; right: .3rem; }
  .find.missing { background: none; border-style: dashed; color: var(--muted); }
  .find.missing .db-icon { filter: brightness(0) opacity(.45); }
  @media (prefers-color-scheme: dark) { .find.missing .db-icon { filter: brightness(0) invert(1) opacity(.18); } }`;

/** The kinds the page can narrow the collection to, and what to show of them. */
const KINDS = { unique: "Uniques", set: "Set pieces", masterwork: "Masterworks" };
const SHOWS = { found: "Found", missing: "Not found yet", owned: "Owned now" };

const select = (name: string, label: string, any: string, choices: [string, string][], picked: string) =>
  html`<select name="${name}" aria-label="${label}" style="width: auto;">${option("", any, !picked)}
    ${choices.map(([value, text]) => option(value, text, picked === value))}</select>`;

/** The collection page. `items` are all of them, `shown` the ones the pick keeps, and an owned one leads to its copies
 * for `character`, the others to the database, which says where they come from. */
export function collectionPage(data: UniqueData, items: CollectionItem[], shown: CollectionItem[], pick: CollectionPick,
  character: AccountCharacter | null) {
  const foundOf = (kind: CollectionKind) => {
    const all = items.filter((item) => item.kind === kind);
    return `${count(all.filter((item) => item.found).length)} of ${count(all.length)}`;
  };
  // Sets come one after another, and the rest by tier.
  const place = ({ kind, tier }: CollectionItem) => Object.keys(KINDS).indexOf(kind) * 10 + (kind === "set" ? 0 : tier);
  const groups = Map.groupBy(shown.toSorted((a, b) => place(a) - place(b)), ({ kind, set, tier }) =>
    kind === "set" ? set : `${KINDS[kind]}, Tier ${tier} ${UNIQUE_TIERS[tier - 1]}`);
  const tile = ({ id, item, rank, copies, found }: CollectionItem) => html`<a class="${`find${found ? "" : " missing"}`}"
    href="${copies && character ? copiesLink(character, id) : `/database/items/${id}`}">${itemIcon(item)}<span>${
    item.name}${found ? "" : html`<span class="visually-hidden">, not found yet</span>`}</span>${rankBadge(rank)}</a>`;
  return html`<style>${raw(STYLE)}</style><div class="card"><h2>Your collection</h2>
    <p>You've found ${foundOf("unique")} uniques, ${foundOf("set")} set pieces and ${foundOf("masterwork")} Masterworks.
      The silhouettes are the ones you haven't found. Pick an item to see where it comes from or, if you have a copy,
      your copies and what its ranks give.</p>
    <form method="get" action="/uniques/collection" class="row">
      ${select("show", "Found or not", "Found or not", Object.entries(SHOWS), pick.show)}
      ${select("kind", "Kind", "Every kind", Object.entries(KINDS), pick.kind)}
      ${select("tier", "Tier", "Every tier", UNIQUE_TIERS.map((name, i) => [String(i + 1), `Tier ${i + 1}, ${name}`]),
        pick.tier ? String(pick.tier) : "")}
      ${select("slot", "Slot", "Any slot", SLOTS.map(({ value, label }) => [value, label]), pick.slot)}
      ${select("wearer", "Who can wear it", "Any wearer", data.wearers.map((name) => [name, `${name} can wear`]),
        pick.wearer)}
      <button type="submit">Show</button></form>
    ${shown.length ? [...groups].map(([name, of]) => html`<h3>${name} <span class="muted">${
      count(of.filter((item) => item.found).length)} of ${count(of.length)}</span></h3>
      <div class="finds">${of.map(tile)}</div>`) : html`<p class="muted">Nothing here matches.</p>`}
    <p><a href="/uniques#ranks">Back to the uniques</a></p></div>`;
}

/** What an item's ranks give on one of the account's `owned` copies, `stack`: each line now, and at the next rank that
 * changes it. `isPiece` is whether it's a piece of a set, whose bonuses the table doesn't have. */
export function rankTable(lines: RankLine[], rank: number, stack: ItemStack, owned: number, isPiece: boolean) {
  if (!lines.length) return html``;
  const which = owned === 1 ? "your copy" : stack.equip ? "the worn copy" : "your first copy";
  return html`<h3>What its ranks give</h3>
    <p>${owned > 1 || stack.refine ? `This is for ${which}${stack.refine ? ` at +${stack.refine}` : ""}. ` : ""}A line
      can take a few ranks to change, since amounts are rounded.${isPiece ? ` The bonuses for wearing several
      pieces aren't in this table. They grow by 1% for each rank past ${UNIQUE_RANKS.full} of the lowest-ranked piece they
      count.` : ""}</p>
    <table class="data"><thead><tr><th>${rank ? `At rank ${rank}` : "Without a rank"}</th><th>Next change</th>
    </tr></thead><tbody>${lines.map(({ now, rank: at, next }) => html`<tr><td>${now
      || html`<span class="muted">No bonus to All stats yet</span>`}</td><td>${at
      ? html`<strong>Rank ${at}:</strong> ${next}` : html`<span class="muted">As high as it goes</span>`}</td></tr>`)}
    </tbody></table>`;
}
