import { html } from "hono/html";
import { ASSUMPTIONS, WINDOW, type Power } from "./calc/benchmark.ts";
import type { BuildCheck, CheckRow } from "./calc/check.ts";
import type { Game } from "./calc/game.ts";
import { ACCOUNT_CAP } from "./calc/status.ts";
import { facts } from "./databaseViews.ts";
import { jobName } from "./jobs.ts";
import type { AccountCharacter } from "./store.ts";
import { classIcon, count } from "./views.ts";

/** Whether a power is inside a window: actions to kill in its range and each hit at most its share of Max HP. */
function inside(window: { minActions: number; maxActions: number; maxHit: number }, power: Power) {
  return power.actions >= window.minActions && power.actions <= window.maxActions && power.hitTaken <= window.maxHit;
}

/** One map's table: each build's best action against its monsters, and whether it's inside the window. */
function powerCard(game: Game, heading: string, maps: string[], mapNames: Record<string, string>, rows: CheckRow[],
  window: typeof WINDOW.fresh, about: string) {
  const action = (power: Power) => power.skill ? game.skill(power.skill).description : "Plain attacks";
  const links = maps.map((map) => html`<a href="/database/maps/${map}">${mapNames[map] ?? map}</a>`);
  return html`<div class="card">
    <h2>${heading}: ${links.map((link, i) => html`${i ? " and " : ""}${link}`)}</h2>
    <p>${about} should kill the monsters here in ${window.minActions === window.maxActions ? window.maxActions
      : `${window.minActions} to ${window.maxActions}`} actions on average and lose at most ${window.maxHit}% of Max HP
      to any of their hits.</p>
    <table class="data"><thead><tr><th>Build</th><th>Best action</th><th>Damage</th><th>Actions to kill</th>
      <th>Damage a second</th><th>Hit taken</th><th>Effective HP</th><th>On target</th></tr></thead><tbody>
      ${rows.map(({ label, power }) => html`<tr><td>${label}</td><td>${action(power)}</td>
        <td>${count(Math.round(power.damage))}</td><td>${power.actions}</td><td>${count(Math.round(power.dps))}</td>
        <td>${power.hitTaken.toFixed(1)}% of Max HP</td><td>${count(Math.round(power.ehp))}</td>
        <td>${inside(window, power) ? "Yes" : "No"}</td></tr>`)}
    </tbody></table>
  </div>`;
}

/** The build check page: the character against its band's window, its class's benchmarks and the band's caps. */
export function buildCheckPage(game: Game, character: AccountCharacter, check: BuildCheck,
  mapNames: Record<string, string>) {
  const { band, account } = check;
  /** An account bonus as the game counts it, up to the cap. */
  const counts = (rate: number) => Math.min(rate, ACCOUNT_CAP);
  const benchmarked = check.benchmarkJob ? jobName(game.jobIds[check.benchmarkJob.toUpperCase()]) : undefined;
  return html`<div class="card">
    <p class="muted"><a href="/characters/${character.charId}">${character.name}</a></p>
    <h1>${classIcon(character.classId)}Build check</h1>
    ${facts([["Class", jobName(character.classId)], ["Base level", character.baseLevel],
      ["Band", `${band.name}, levels ${band.minLevel} to ${band.maxLevel}`], ["Benchmarks", benchmarked]])}
    <p>How hard ${character.name} hits and how much damage it takes in its band, worked out from its saved stats,
      skills and gear with the game's damage formula. Its best action is the skill or plain attack that deals the most
      damage a second. The benchmarks are the plain builds the game is balanced around: fresh is just entering the band
      in the previous band's gear, invested is finishing the band in gear from it, and capped has every bonus at the
      band's cap.</p>
    <p>The tables below average over a map's monsters, counting the common ones more. Hit taken is the exception: it's
      from the monster that hits you hardest. Bosses and monsters that take a minute or more to respawn aren't
      counted.</p>
    <p>The numbers, yours and the benchmarks', count the buffs each character has learned and can keep up on itself
      alone, like Blessing or Two-Hand Quicken. If some of them can't be up together, only one of those counts. Buffs
      from other players, potions and other items aren't counted, but your gear's own bonuses are.</p>
    <p class="muted">Everything here is as the game last saved it.</p>
    ${benchmarked ? "" : html`<p class="muted">No band has benchmarks for ${jobName(character.classId)}, so this shows
      only your own numbers.</p>`}
  </div>
  ${powerCard(game, `Entering ${band.name}`, check.entryMaps, mapNames, check.entry, WINDOW.fresh,
    "A character entering the band")}
  ${powerCard(game, `Finishing ${band.name}`, check.referenceMaps, mapNames, check.reference, WINDOW.invested,
    "A character finishing the band in gear from this band")}
  <div class="card">
    <h2>Bonuses by kind</h2>
    <p>Each kind of bonus multiplies separately, so spreading bonuses across kinds beats stacking one. The table
      shows your highest bonus of each kind, next to the invested benchmark's and the cap: the most that counts at your
      base level. For race damage, for example, that's the race you have the biggest bonus against. The caps cover gear,
      cards and the temporary bonuses items trigger, while skills and buffs add on top. Many of the caps go up when you
      reach a new band.</p>
    <table class="data"><thead><tr><th>Bonus</th><th>Yours</th><th>Invested benchmark</th><th>Cap</th></tr>
      </thead><tbody>
      ${check.layers.map(({ layer, you, invested, cap }) => html`<tr><td>${layer.label}</td>
        <td>${you}%${cap !== undefined && you > cap ? html` <strong>(${cap}% counts)</strong>` : ""}</td>
        <td>${invested === undefined ? "" : `${invested}%`}</td><td>${cap === undefined ? "None" : `${cap}%`}</td></tr>`)}
    </tbody></table>
    <h3>Account bonuses</h3>
    <p>Progress that isn't gear, such as class mastery, Ascendancy, the Guild Hall and albums, adds up to one bonus of at
      most ${ACCOUNT_CAP}% damage and ${ACCOUNT_CAP}% survival, which is Max HP and damage taken together.
      ${account ? html`${character.name} has ${counts(account.melee)}% melee, ${counts(account.ranged)}% ranged and
      ${counts(account.magic)}% magic damage and ${counts(account.hp + account.reduction)}% survival against any monster.
      Bonuses that work only against some monsters, only on critical hits, or only against one kind of attack aren't in
      these figures, but they count toward the same limits.`
        : `${character.name} gets figures here after the next login; until then, only class mastery and full training
      count.`} The benchmarks assume ${ASSUMPTIONS.accountLayer.invested}%, or ${ACCOUNT_CAP}% for the capped
      one.</p>
  </div>`;
}
