// The Journal's World Root tab: the account's root drawn as deep as it has gone, its characters' best floors by party
// size, and the letters found on the way.

import { html, raw } from "hono/html";
import { jobName } from "./jobs.ts";
import { LANDING_FLOORS, type RootData, type RootDepths, type RootRecord, rootReached, rootStarts } from "./root.ts";
import { classIcon, count } from "./views.ts";

export const ROOT_STYLE = `
  .root-map { display: flex; flex-wrap: wrap; gap: 1.5rem; align-items: flex-start; }
  .root-map svg { width: 17rem; max-width: 100%; height: auto; flex: none; }
  .root-map > div { flex: 1; min-width: 14rem; }
  .root-map text { fill: var(--text); font: 11px sans-serif; }
  .root-map .ground { fill: var(--muted); font-style: italic; }
  .root-letters { list-style: none; padding: 0; }
  .root-letters li { padding: 0.5rem 0; border-top: 1px solid var(--line); }
`;

/** A floor's height in the drawing, the drawing's width, and each ground's color. */
const FLOOR = 12, WIDTH = 240, TINTS = ["#5d8f3f", "#c99a45", "#3f8fb0", "#7d74c4"];
/** Where the root is at a floor's end. */
const at = (floor: number): [number, number] =>
  [96 + 30 * Math.sin(floor * 0.55) + 14 * Math.sin(floor * 1.35 + 1), 14 + floor * FLOOR];
const points = (from: number, to: number) => Array.from({ length: (to - from) * 4 + 1 }, (_, i) =>
  at(from + i / 4).map((n) => n.toFixed(1)).join(",")).join(" ");

/** The root from the hole in Selvage as deep as the account has been, with a dot at the deepest floor it finished and the
 * landings on the way: one to start from is filled, and one with the account's own lantern has it. */
function drawing(record: RootRecord, starts: number[], { grounds }: RootData) {
  const { best, lanterns } = record;
  const reached = rootReached(record);
  const deepest = Math.max(reached, LANDING_FLOORS);
  const height = 14 + (deepest + 3) * FLOOR;
  const [x, y] = at(best);
  const landings = Array.from({ length: Math.floor(reached / LANDING_FLOORS) }, (_, i) => (i + 1) * LANDING_FLOORS);
  return html`<svg viewBox="0 0 ${WIDTH} ${height}" role="img" aria-label="${`Your root, ${count(reached)} floors deep`}">
    ${Array.from({ length: Math.ceil(deepest / 10) }, (_, i) => html`<rect x="0" y="${14 + i * 10 * FLOOR}" width="${WIDTH}"
      height="${Math.min(10 * FLOOR, height - 14 - i * 10 * FLOOR)}" fill="${TINTS[i % TINTS.length]}" opacity="0.16"/>
      <text class="ground" x="6" y="${28 + i * 10 * FLOOR}">${grounds[i % grounds.length]}</text>`)}
    ${Array.from({ length: Math.floor(reached / 3) }, (_, i) => {
      const [rx, ry] = at(i * 3 + 2);
      const side = i % 2 ? 1 : -1;
      return html`<path d="${`M${rx.toFixed(1)} ${ry}q${side * 14} 2 ${side * 20} 13`}" fill="none" stroke="var(--leaf)"
        stroke-width="2" stroke-linecap="round" opacity="0.7"/>`;
    })}
    <polyline points="${points(0, reached)}" fill="none" stroke="var(--leaf)" stroke-width="7" stroke-linecap="round"
      stroke-linejoin="round"/>
    <circle cx="${x.toFixed(1)}" cy="${y}" r="7" fill="var(--gold)"/>
    ${landings.map((floor) => {
      const [lx, ly] = at(floor);
      const own = lanterns.includes(floor);
      return html`<circle cx="${lx.toFixed(1)}" cy="${ly}" r="5" fill="${starts.includes(floor + 1) ? "var(--gold)" : "var(--card)"}"
        stroke="var(--leaf)" stroke-width="2"/>${own ? html`<path
        d="${`M${(lx - 26).toFixed(1)} ${ly - 5}h10l2 11h-14zm2 0q3-8 6 0`}" fill="var(--gold)" stroke="var(--text)"/>` : ""}
        <text x="168" y="${ly + 4}">Floor ${floor}</text>`;
    })}</svg>`;
}

/** The tab's body. */
export function rootTab(data: RootData, record: RootRecord, characters: RootDepths[]) {
  const starts = rootStarts(record);
  const passed = Math.min(Math.floor(rootReached(record) / LANDING_FLOORS), data.letters.length);
  const floors = Array.from({ length: passed }, (_, i) => (i + 1) * LANDING_FLOORS);
  const sizes = [...new Set(characters.flatMap(({ depths }) => depths.map(([players]) => players)))].sort((a, b) => a - b);
  return html`<style>${raw(ROOT_STYLE)}</style>
    <div class="card"><h2>Your root</h2>
      <div class="root-map">${drawing(record, starts, data)}<div>
        <p>The deepest you've finished is <strong>floor ${count(record.best)}</strong>.</p>
        <p>You can start from ${starts.length > 1 ? "floors " : "floor "}${starts.length > 1
          ? `${starts.slice(0, -1).join(", ")} and ${starts.at(-1)}` : starts[0]}. A gold landing is one you can start
          from, and the ones with a lantern are where you hung your own.</p>
        <p>The <a href="/guide/root">World Root guide</a> has the details.</p></div></div></div>
    <div class="card"><h2>Deepest floors</h2>
      ${characters.length ? html`<table class="data"><thead><tr><th>Character</th>${sizes.map((players) =>
        html`<th>${players === 1 ? "Alone" : `${players} players`}</th>`)}</tr></thead><tbody>
        ${characters.map(({ character, depths }) => html`<tr><td>${classIcon(character.classId)}${character.name}
          <span class="muted">${jobName(character.classId)}</span></td>${sizes.map((players) =>
          html`<td>${depths.find(([size]) => size === players)?.[1] ?? ""}</td>`)}</tr>`)}</tbody></table>`
        : html`<p class="muted">None yet.</p>`}</div>
    <div class="card"><h2>Letters</h2>
      <p>There's a string at every landing, and somebody ties a letter to it.</p>
      ${floors.length ? html`<ul class="root-letters">${floors.map((floor) => html`<li>
        <span class="muted">Floor ${floor}</span><br>${record.letters.includes(floor)
          ? `“${data.letters[floor / LANDING_FLOORS - 1]}”`
          : html`<span class="muted">You haven't read this one yet.</span>`}</li>`)}</ul>`
        : html`<p class="muted">The first landing is below floor ${LANDING_FLOORS}.</p>`}</div>`;
}
