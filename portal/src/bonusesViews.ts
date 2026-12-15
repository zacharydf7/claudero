import { html, raw } from "hono/html";
import {
  bonusText, bonusTotals, hallBonuses, LEGACY_LAST, legacyBonuses, legacyNeed, legacyNext, masteryBonuses,
  masteryLines, paragonBonuses, signed, trophyBonus, type BonusData, type BonusSource,
} from "./bonuses.ts";
import { bonusesAt, levelText, MAX_LEVEL, type HallData } from "./hall.ts";
import { JOURNAL_STYLE, meter } from "./journalViews.ts";
import { paragonLevel, type ParagonData } from "./paragon.ts";
import type { AccountCharacter, HallRecord, OwnParagonCharacter } from "./store.ts";
import { count } from "./views.ts";

const STYLE = `
  .bonus-grid { display: grid; gap: 1rem; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); }
  .bonus-grid .card { margin: 0; }
  .bonus-grid ul { margin: .4rem 0 0; padding-left: 1.1rem; font-size: .9rem; }
  .bonus-grid li.left { color: var(--muted); }
`;

/** What the Bonuses page shows: the account's lasting progress, and the picked character's own. */
export interface BonusesView {
  characters: AccountCharacter[];
  /** The picked character, or null when the account has none. */
  character: AccountCharacter | null;
  /** The picked character's Paragon board, or null when it isn't at Paragon. */
  paragon: OwnParagonCharacter | null;
  legacy: { level: number; xp: number };
  /** #Mastery: each class line's rank, by index. */
  mastery: number[];
  /** #Honor: each Honor earned, by ID. */
  honors: number[];
  hall: HallRecord;
  /** The Guild Hall trophies the account has. */
  trophies: number;
}

/** The sources the totals add up: the account's systems, then the character's own, named for the character. */
function sources(data: BonusData, paragon: ParagonData, hall: HallData, view: BonusesView): BonusSource[] {
  const found: BonusSource[] = [
    { name: "Legacy", texts: legacyBonuses(data, view.legacy.level) },
    { name: "Class Mastery", texts: masteryBonuses(data, view.mastery) },
    { name: "Guild Hall", texts: hallBonuses(hall, view.hall.levels, view.trophies) },
  ];
  if (view.character && view.paragon) {
    found.push({ name: `${view.character.name}'s Honors`,
      texts: data.honors.filter((honor) => view.honors[honor.id]).map((honor) => honor.bonus) });
    found.push({ name: `${view.character.name}'s Paragon board`, texts: paragonBonuses(paragon, view.paragon.ranks) });
  }
  return found;
}

/** Each bonus summed over every source, with where it comes from. */
function totalsCard(data: BonusData, paragon: ParagonData, hall: HallData, view: BonusesView) {
  const totals = bonusTotals(sources(data, paragon, hall, view));
  return html`<section class="card" id="totals"><h2>Totals</h2>
    <p class="muted">What your progress adds on top of gear and cards, as the game last saved it.
      ${view.character && view.paragon ? `Sources named for ${view.character.name} count only for `
        + `${view.character.name}.` : ""}</p>
    ${totals.length ? html`<table class="data"><thead><tr><th>Bonus</th><th>From</th></tr></thead><tbody>
      ${totals.map((total) => html`<tr><td><strong>${bonusText(total)}</strong></td>
        <td>${total.parts.map((part) => `${part.name} ${signed(part.amount, total.percent)}`).join(", ")}</td></tr>`)}
      </tbody></table>`
      : html`<p class="muted">None yet: Legacy levels, Class Mastery and the Guild Hall all add to this.</p>`}
  </section>`;
}

/** Legacy: the level, the XP to the next, the next bonus, the bonuses so far and the milestones. */
function legacyCard(data: BonusData, { level, xp }: BonusesView["legacy"]) {
  const need = legacyNeed(level + 1);
  const next = legacyNext(data, level);
  const bonuses = legacyBonuses(data, level);
  return html`<section class="card"><h3>Legacy</h3>
    <div><strong>Level ${level}</strong>${level >= 100 ? " (Legend)" : ""}, for the whole account</div>
    ${meter(xp, need, `${count(xp)} of ${count(need)} Legacy XP`)}
    <div class="muted">${count(xp)} / ${count(need)} XP to level ${level + 1}</div>
    <p>${next ? `Next: ${next.reward} at level ${next.level}. The last bonus comes at level ${LEGACY_LAST}, `
      + `${LEGACY_LAST - level} level${LEGACY_LAST - level === 1 ? "" : "s"} to go.` : "Every Legacy bonus is earned."}
    </p>
    ${bonuses.length ? html`<div class="muted">So far:</div><ul>${bonuses.map((text) => html`<li>${text}</li>`)}</ul>`
      : ""}
    <div class="muted">Milestones:</div>
    <ul>${data.legacy.milestones.map((text, i) => html`<li${level >= (i + 1) * 10 ? "" : raw(' class="left"')}>Level
      ${(i + 1) * 10}: ${text}</li>`)}</ul>
  </section>`;
}

/** Class Mastery: the ranks earned of the most, and each line's rank, bonus and perk. */
function masteryCard(data: BonusData, ranks: number[]) {
  const lines = masteryLines(data, ranks);
  const earned = lines.reduce((sum, line) => sum + line.rank, 0);
  return html`<section class="card"><h3>Class Mastery</h3>
    <div><strong>${earned} of ${lines.length * 3} ranks</strong>, for the whole account</div>
    ${meter(earned, lines.length * 3, `${earned} of ${lines.length * 3} ranks`)}
    <ul>${lines.map((line) => html`<li${line.rank ? "" : raw(' class="left"')}><strong>${line.name}</strong>, rank
      ${line.rank} of 3: ${line.bonus ?? `none yet (up to ${line.most})`}${line.rank >= 3 ? `, and ${line.perk}`
        : line.rank ? ` (rank 3: ${line.perk})` : ""}</li>`)}</ul>
  </section>`;
}

/** Honors: each one earned or how to earn it, and whether the picked character can use them. */
function honorsCard(data: BonusData, view: BonusesView) {
  const earned = data.honors.filter((honor) => view.honors[honor.id]).length;
  const name = view.character?.name;
  const ready = name ? `, and ${name} ${view.paragon ? "is" : "isn't yet"}` : "";
  return html`<section class="card"><h3>Honors</h3>
    <div><strong>${earned} of ${data.honors.length}</strong> earned</div>
    <p class="muted">Honors work only on characters at Paragon${ready}.</p>
    <ul>${data.honors.map((honor) => html`<li${view.honors[honor.id] ? "" : raw(' class="left"')}><strong>${honor.name}
      </strong>: ${honor.bonus}${view.honors[honor.id] ? "" : `. ${honor.how}.`}</li>`)}</ul>
  </section>`;
}

/** The picked character's Paragon board: its level, points spent and bonuses. */
function paragonCard(paragon: ParagonData, view: BonusesView) {
  const name = view.character?.name ?? "";
  if (!view.paragon) {
    return html`<section class="card"><h3>Paragon board</h3>
      <p class="muted">${name ? `${name} isn't at Paragon yet.` : "Make a character to see its Paragon board."} The
        board opens at base level 99 and the highest job level.</p></section>`;
  }
  // The stored level lags the XP until the next kill or @paragon, as on the Paragon page.
  const level = paragonLevel(paragon, view.paragon.level, view.paragon.xp);
  const spent = view.paragon.ranks.reduce((sum, rank) => sum + rank, 0);
  const most = paragon.nodes.reduce((sum, node) => sum + node.max, 0);
  const bonuses = paragonBonuses(paragon, view.paragon.ranks);
  return html`<section class="card"><h3>Paragon board</h3>
    <div><strong>${name}: Paragon level ${level}</strong> of ${paragon.cap}</div>
    ${meter(spent, most, `${spent} of ${most} points spent`)}
    <div class="muted">${spent} of ${most} points spent, ${Math.max(0, level - spent)} to spend.</div>
    ${bonuses.length ? html`<ul>${bonuses.map((text) => html`<li>${text}</li>`)}</ul>` : ""}
    <p><a href="/paragon">Spend points on the Paragon page</a></p>
  </section>`;
}

/** The Guild Hall: each building's level, bonuses so far and next level, and the trophy room. */
function hallCard(hall: HallData, record: HallRecord, trophies: number) {
  const nextStep = (trophyBonus(hall, trophies) + 1) * hall.trophyStep;
  return html`<section class="card"><h3>Guild Hall</h3>
    <ul>${hall.names.map((name, b) => {
      const level = record.levels[b];
      const sofar = bonusesAt(hall, b, level);
      return html`<li${level ? "" : raw(' class="left"')}><strong>${name}</strong>, level ${level} of
        ${MAX_LEVEL}${sofar.length ? `: ${sofar.join(", ")}` : ""}${level < MAX_LEVEL
          ? `. Next: ${levelText(hall, b, level + 1)}` : ""}</li>`;
    })}
      <li><strong>Trophies</strong>, ${trophies} of ${hall.trophies.length}: damage against bosses
        +${trophyBonus(hall, trophies)}%${nextStep <= hall.trophies.length ? `, +1% more at ${nextStep}` : ""},
        on top of each trophy's own bonus against its boss's race</li></ul>
    <p><a href="/hall">Donate on the Guild Hall page</a></p>
  </section>`;
}

/** The Bonuses page: a character picker, the totals and a card for each system. */
export function bonusesPage(data: BonusData, paragon: ParagonData, hall: HallData, view: BonusesView) {
  return html`<style>${raw(JOURNAL_STYLE)}${raw(STYLE)}</style>
    <section class="card">
      <p>Most of these bonuses are for the whole account. The Paragon board is each character's own, and Honors,
        though the account earns them, work only on characters at Paragon.
        ${view.characters.length > 1 ? "Pick a character to see its own." : ""}</p>
      ${view.characters.length ? html`<nav class="journal-filters" aria-label="Character">${view.characters.map((ch) =>
        html`<a href="/bonuses?char=${ch.charId}"${ch.charId === view.character?.charId
          ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>` : ""}
    </section>
    ${totalsCard(data, paragon, hall, view)}
    <div class="bonus-grid">${legacyCard(data, view.legacy)}${masteryCard(data, view.mastery)}
      ${honorsCard(data, view)}${paragonCard(paragon, view)}${hallCard(hall, view.hall, view.trophies)}</div>`;
}
