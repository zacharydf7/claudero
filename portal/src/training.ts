import { html } from "hono/html";
import { count, time } from "./views.ts";

/** One 30-second test in the Training Grounds (npc/custom/training_grounds.txt), as the character's TrainLog$ keeps it. */
export type TrainingTest = { at: Date; taken: boolean; perSecond: number; total: number; biggest: number; dummy: string };

/** The tests in a character's TrainLog$, newest first: "<time>|<1 if it's damage taken>|<a second>|<total>|<biggest hit>|
 * <the dummy>" each. */
export const trainingTests = (log: string[]): TrainingTest[] => log.map((line) => {
  const [at, taken, perSecond, total, biggest, dummy] = line.split("|");
  return { at: new Date(Number(at) * 1000), taken: taken === "1", perSecond: Number(perSecond), total: Number(total),
    biggest: Number(biggest), dummy };
});

/** The character page's card with its last tests, or nothing before the first. */
export function trainingCard(tests: TrainingTest[]) {
  if (!tests.length) return "";
  return html`<div class="card" id="training">
    <h2>Training Grounds</h2>
    <p class="muted">This character's latest 30-second tests, newest first. The game keeps the last ten.</p>
    <table class="data"><thead><tr><th>When</th><th>Dummy</th><th>Damage a second</th><th>Total</th><th>Biggest hit</th></tr>
      </thead><tbody>
      ${tests.map((test) => html`<tr><td>${time(test.at)}</td><td>${test.dummy}</td>
        <td>${count(test.perSecond)} ${test.taken ? "taken" : "dealt"}</td><td>${count(test.total)}</td>
        <td>${count(test.biggest)}</td></tr>`)}
    </tbody></table>
  </div>`;
}
