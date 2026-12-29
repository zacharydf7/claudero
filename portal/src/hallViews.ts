// The Journal's Proving Hall tab: the account's heaviest trial, a candle for each god's Favor, and its characters' bests.

import { html, raw } from "hono/html";
import type { HallBest, HallData, HallRecord } from "./hall.ts";
import { jobName } from "./jobs.ts";
import { classIcon, count } from "./views.ts";

export const HALL_STYLE = `
  .hall-gods { display: grid; grid-template-columns: repeat(auto-fill, minmax(15rem, 1fr)); gap: 1rem; list-style: none;
    padding: 0; }
  .hall-gods li { border: 1px solid var(--line); border-radius: 7rem 7rem 0.5rem 0.5rem; padding: 1.5rem 1rem 0.75rem; }
  .hall-gods li > svg { display: block; width: 2.5rem; margin: 0 auto 0.5rem; }
  .hall-gods h3 { margin: 0; text-align: center; }
  .hall-gods .god { margin: 0 0 0.75rem; text-align: center; }
  .hall-gods p { margin: 0.5rem 0 0; }
`;

const candle = (lit: boolean) => html`<svg viewBox="0 0 40 56" aria-hidden="true">
  ${lit ? html`<circle cx="20" cy="16" r="15" fill="var(--gold)" opacity="0.2"/>
    <path d="M20 4q9 10 0 18q-9-8 0-18" fill="var(--gold)"/>` : html`<path d="M20 22q-4-5 0-9t0-8" fill="none"
    stroke="var(--muted)" stroke-width="1.5" opacity="0.6"/>`}
  <rect x="14" y="26" width="12" height="28" rx="2" fill="${lit ? "var(--text)" : "var(--muted)"}" opacity="0.75"/>
  <path d="M20 26v-4" stroke="var(--muted)" stroke-width="1.5"/></svg>`;

/** The tab's body. */
export function hallTab({ trials }: HallData, { best, courses, favors }: HallRecord, characters: HallBest[]) {
  return html`<style>${raw(HALL_STYLE)}</style>
    <div class="card"><h2>Your weight</h2>
      <p>The heaviest trial you've won was <strong>${count(best)}%</strong> of your own weight. You've finished
        ${courses === 1 ? "one course" : `${courses ? count(courses) : "no"} courses`}.</p>
      ${characters.length ? html`<table class="data"><thead><tr><th>Character</th><th>Heaviest trial</th></tr></thead><tbody>
        ${characters.map((row) => html`<tr><td>${classIcon(row.character.classId)}${row.character.name}
          <span class="muted">${jobName(row.character.classId)}</span></td><td>${count(row.best)}%</td></tr>`)}
        </tbody></table>` : ""}
      <p>The <a href="/guide/hall">Proving Hall guide</a> has the details.</p></div>
    <div class="card"><h2>The gods who watch</h2>
      <p>You have ${favors.filter(Boolean).length} of their ${trials.length} Favors. Manage a trial's feat once, and its god's
        Favor can turn up for you from then on, in the hall and in the Labyrinth.</p>
      <ul class="hall-gods">${trials.map((trial, i) => html`<li>${candle(favors[i])}
        <h3>${trial.name}</h3><p class="god muted">${trial.god}</p>
        <p>${trial.rule}</p>
        <p><strong>Feat:</strong> ${trial.feat}</p>
        <p><strong>${trial.favor.name}:</strong> ${trial.favor.text}${favors[i] ? ""
          : html` <span class="muted">You haven't earned this one yet.</span>`}</p></li>`)}</ul></div>`;
}
