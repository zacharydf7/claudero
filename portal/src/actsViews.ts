import { html, raw } from "hono/html";
import { questStatus, type ActQuest, type ActRespawn, type ActsData, type QuestStatus } from "./acts.ts";
import type { Database } from "./database.ts";
import { itemLink, monsterLink } from "./databaseViews.ts";
import { bitCount } from "./journal.ts";
import { JOURNAL_STYLE } from "./journalViews.ts";
import { riftState } from "./rifts.ts";
import type { AccountCharacter, ActProgress, CharacterQuest, ItemStack, RespawnTimer } from "./store.ts";
import { count } from "./views.ts";

export const ACTS_STYLE = `
  .quests { list-style: none; margin: 0; padding: 0; }
  .quests > li { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: .25rem 1.5rem;
    padding: .6rem 0; border-bottom: 1px solid var(--line); }
  .quests > li:last-child { border-bottom: 0; }
  .quests ul { margin: .2rem 0 0; padding-left: 1.1rem; }
  @media (max-width: 640px) { .quests > li { grid-template-columns: 1fr; } }
`;

// Each respawn timer counts down to when its monster is back.
export const RESPAWN_SCRIPT = `const timers = document.querySelectorAll("[data-back]");
const show = () => timers.forEach(el => {
  const left = Math.max(0, Math.floor((Number(el.dataset.back) - Date.now()) / 1000));
  const h = Math.floor(left / 3600), m = Math.floor(left / 60) % 60, s = String(left % 60).padStart(2, "0");
  el.textContent = !left ? "any moment now" : "in " + (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + s;
});
show();
setInterval(show, 1000);`;

/** The character whose quests a quest list shows, and what the list needs of its data. */
export interface QuestView {
  character: AccountCharacter | null;
  log: CharacterQuest[];
  /** The character's quest counters (character variables), by name. */
  numbers: Map<string, number>;
  carried: ItemStack[];
  stored: ItemStack[];
}

/** What the Acts page shows: the act, the character whose quests it shows, and that character's data. */
export interface ActsView extends QuestView {
  act: number;
  characters: AccountCharacter[];
  progress: ActProgress[];
  /** Whether the respawn timers are every act's, rather than the act's. */
  allActs: boolean;
  /** The dead monsters from the slow spawns shown, the soonest back first. */
  respawns: RespawnTimer[];
}

const actsHref = (act: number, charId: number | undefined, allActs: boolean) =>
  `/acts?act=${act}${charId ? `&char=${charId}` : ""}${allActs ? "&respawns=all" : ""}`;

function statusCell(quest: ActQuest, status: QuestStatus, database: Database) {
  if (status.state === "new") return html`<div class="muted">Not started</div>`;
  if (status.state === "done") {
    return html`<div><span class="notice">Done</span>${quest.daily
      ? html` <span class="muted">A new bounty is posted each day.</span>` : ""}</div>`;
  }
  const kills = status.kills.map(({ target, done }) => {
    const monster = target.mob ? database.monster.get(target.mob) : undefined;
    const what = monster ? monsterLink(monster) : target.mob ? `monster ${target.mob}` : `monsters in ${target.map}`;
    return html`<li${done >= target.count ? raw(' class="up"') : ""}>${count(done)} / ${count(target.count)} ${what}
      </li>`;
  });
  const items = status.items.map(({ itemId, have, need }) => {
    const item = database.item.get(itemId);
    return html`<li${have >= need ? raw(' class="up"') : ""}>${count(Math.min(have, need))} / ${count(need)}
      ${item ? itemLink(item) : `item ${itemId}`}</li>`;
  });
  const counted = status.counted.map(({ label, done, count: goal }) => html`<li${done >= goal ? raw(' class="up"')
    : ""}>${count(done)} / ${count(goal)} ${label}</li>`);
  return html`<div><strong>Under way</strong>
    ${kills.length || items.length || counted.length ? html`<ul>${kills}${items}${counted}</ul>` : ""}
    <div class="muted">${quest.description}</div></div>`;
}

export const statusOf = (quest: ActQuest, view: QuestView) => questStatus(quest,
  view.log.find((entry) => entry.questId === quest.id), view.carried, view.stored, view.numbers);

export function questList(quests: ActQuest[], view: QuestView, database: Database) {
  return html`<ul class="quests">${quests.map((quest) => html`<li>
    <div><strong>${quest.title}</strong>${quest.daily ? html` <span class="badge">Daily</span>` : ""}
      <div class="muted">${quest.giver} in ${quest.place}${quest.area !== quest.place ? ` · ${quest.area}` : ""}</div>
    </div>
    ${view.character ? statusCell(quest, statusOf(quest, view), database) : ""}</li>`)}</ul>`;
}

// How long a spawn takes to come back, in hours from 3 hours on: "20–30 min", "4–4.5 hours".
function waitText(shortest: number, longest: number) {
  const hours = shortest >= 180;
  const [low, high] = [shortest, longest].map((minutes) => hours ? Math.round(minutes / 6) / 10 : minutes);
  return `${low === high ? low : `${low}–${high}`} ${hours ? "hours" : "min"}`;
}

export function respawnRow(act: number | null, spawn: ActRespawn, timers: RespawnTimer[], database: Database) {
  const dead = timers.filter((timer) => timer.map === spawn.map && timer.mobId === spawn.mob);
  const monster = database.monster.get(spawn.mob);
  const [shortest, longest] = spawn.minutes;
  const left = dead.length ? Math.max(0, Math.floor((dead[0].respawnAt.getTime() - Date.now()) / 1000)) : 0;
  const [h, m, s] = [Math.floor(left / 3600), Math.floor(left / 60) % 60, String(left % 60).padStart(2, "0")];
  const status = !dead.length
    ? html`<span class="up">${spawn.amount > 1 ? `All ${spawn.amount} alive` : "Alive"}</span>`
    : html`${spawn.amount > 1 ? `${Math.max(0, spawn.amount - dead.length)} of ${spawn.amount} alive, next back `
      : "Back "}<span class="countdown" data-back="${dead[0].respawnAt.getTime()}">${!left ? "any moment now"
      : `in ${h ? `${h}:${String(m).padStart(2, "0")}` : m}:${s}`}</span>`;
  return html`<tr>${act ? html`<td>${act}</td>` : ""}<td>${monster ? monsterLink(monster) : `Monster ${spawn.mob}`}</td>
    <td><a href="/database/maps/${spawn.map}">${spawn.place}</a></td>
    <td class="muted">${waitText(shortest, longest)}</td><td>${status}</td></tr>`;
}

/** The slow spawns the Respawns card lists: those on the act's own maps, and on its Memory Rift's while open. */
export const listedRespawns = (respawns: ActRespawn[], database: Database) =>
  respawns.filter((spawn) => riftState(database, spawn.map)?.open !== "later");

/** The slow spawns of the act, or of every act, with when each dead one is back. */
function respawnCard(data: ActsData, view: ActsView, database: Database) {
  const charId = view.character?.charId;
  const acts = view.allActs ? data.acts : data.acts.filter((a) => a.act === view.act);
  return html`<section class="card"><h2>Respawns</h2>
    <nav class="journal-filters" aria-label="Respawns">${[false, true].map((all) => html`<a href="${actsHref(view.act,
      charId, all)}"${all === view.allActs ? raw(' class="here" aria-current="page"') : ""}>${all ? "All acts"
      : `Act ${view.act}`}</a>`)}</nav>
    <table class="data"><thead><tr>${view.allActs ? html`<th>Act</th>` : ""}<th>Monster</th><th>Where</th>
      <th>Comes back in</th><th>Now</th></tr></thead><tbody>
      ${acts.flatMap((a) => listedRespawns(a.respawns, database).map((spawn) => respawnRow(view.allActs ? a.act : null,
        spawn, view.respawns, database)))}</tbody></table>
    <p class="muted">Monsters that take 5 minutes or more to come back, including those on the Memory Rift maps open
      this week. A server restart brings them all back.</p>
    <script>${raw(RESPAWN_SCRIPT)}</script></section>`;
}

/** Each act's quests, with where the chosen character stands on each, and how far the account has come there. */
export function actsPage(data: ActsData, database: Database, view: ActsView) {
  const charId = view.character?.charId;
  const act = data.acts.find((a) => a.act === view.act)!;
  const area = database.acts.find((a) => a.act === view.act);
  const found = view.progress.find((p) => p.act === view.act);
  const done = (kind: ActQuest["kind"]) => act.quests.filter((quest) => quest.kind === kind
    && statusOf(quest, view).state === "done").length;
  const main = act.quests.filter((quest) => quest.kind === "main");
  const side = act.quests.filter((quest) => quest.kind === "side");
  return html`<style>${raw(JOURNAL_STYLE)}${raw(ACTS_STYLE)}</style>
    <nav class="tabs" aria-label="Act">${data.acts.map((a) => html`<a href="${actsHref(a.act, charId,
      view.allActs)}"${a.act === view.act ? raw(' class="here" aria-current="page"') : ""}>Act ${a.act}</a>`)}</nav>
    <section class="card">
      <h2>Act ${view.act}${area ? `: ${area.areas[0][1]}` : ""}</h2>
      ${view.characters.length ? html`<nav class="journal-filters" aria-label="Character">${view.characters.map((ch) =>
        html`<a href="${actsHref(view.act, ch.charId, view.allActs)}"${ch.charId === charId
          ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>`
        : html`<p class="muted">Make a character in the game to follow its quests here.</p>`}
      <div class="summary">
        ${area ? html`<div><strong>${bitCount(found?.reached ?? 0)} / ${area.areas.length}</strong> areas found</div>
          <div><strong>${bitCount(found?.waypoints ?? 0)} / ${area.waypoints.length}</strong> waypoints</div>` : ""}
        ${view.character ? html`<div><strong>${done("main")} / ${main.length}</strong> main quests done</div>
          <div><strong>${done("side")} / ${side.length}</strong> side quests done</div>` : ""}
      </div>
      <p class="muted">Areas and waypoints count for the whole account, quests for ${view.character?.name
        ?? "each character"}. Everything here is as the game last saved it.</p>
    </section>
    <section class="card"><h2>Main quests</h2>${questList(main, view, database)}</section>
    <section class="card"><h2>Side quests</h2>${questList(side, view, database)}</section>
    ${respawnCard(data, view, database)}`;
}
