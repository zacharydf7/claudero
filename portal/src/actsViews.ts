import { html, raw } from "hono/html";
import { actName, questStatus, type ActQuest, type ActRespawn, type ActsData, type QuestStatus } from "./acts.ts";
import type { Database } from "./database.ts";
import { itemLink, monsterLink } from "./databaseViews.ts";
import { bitCount } from "./journal.ts";
import { JOURNAL_STYLE } from "./journalViews.ts";
import { RESPAWN_SCRIPT, respawnStatus, waitText } from "./respawnViews.ts";
import { riftState, type Theme } from "./rifts.ts";
import type { AccountCharacter, ActProgress, CharacterQuest, ItemStack, RespawnTimer } from "./store.ts";
import { count } from "./views.ts";

export const ACTS_STYLE = `
  .quests { list-style: none; margin: 0; padding: 0; }
  .quests > li { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: .25rem 1.5rem;
    padding: .6rem 0; border-bottom: 1px solid var(--line); }
  .quests > li:last-child { border-bottom: 0; }
  .quests ul { margin: .2rem 0 0; padding-left: 1.1rem; }
  .quests summary { cursor: pointer; }
  @media (max-width: 640px) { .quests > li { grid-template-columns: 1fr; } }
`;

/** The character whose quests a quest list shows, and what the list needs of its data. */
export interface QuestView {
  character: AccountCharacter | null;
  log: CharacterQuest[];
  /** The character's quest counters (character variables), by name. */
  numbers: Map<string, number>;
  /** The character's bounty jobs (BOARD_KEYS). */
  board?: Map<string, number[]>;
  carried: ItemStack[];
  stored: ItemStack[];
  /** Where the Wiki walks through each quest that it does, by quest. */
  walkthroughs?: Map<number, string>;
}

/** What the Acts page shows: the act, the account's progress there, and one character's quest log to count from. */
export interface ActsView {
  act: number;
  character: AccountCharacter | null;
  log: CharacterQuest[];
  characters: AccountCharacter[];
  progress: ActProgress[];
  /** Whether the respawn timers are every act's, rather than the act's. */
  allActs: boolean;
  /** The dead monsters from the slow spawns shown, the soonest back first. */
  respawns: RespawnTimer[];
  /** The week's featured maps. */
  themes: Map<string, Theme>;
  /** What players have written on the page in Selvage, on PAGE_ACT's page for an account that has seen what became of
   * the pen. */
  lines: string[] | null;
}

/** The act whose camp the page hangs in (The Page, npc/custom/inkwell.txt). */
export const PAGE_ACT = 6;

const actsHref = (act: number, charId: number | undefined, allActs: boolean) =>
  `/acts?act=${act}${charId ? `&char=${charId}` : ""}${allActs ? "&respawns=all" : ""}`;

function statusCell(quest: ActQuest, status: QuestStatus, database: Database) {
  if (status.state !== "active") {
    return html`<details class="muted"><summary>${status.state === "new" ? "Not started"
      : html`<span class="notice">Done</span>`}</summary>${quest.description}</details>`;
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
  view.log.find((entry) => entry.questId === quest.id), view.carried, view.stored, view.numbers, view.board);

/** Quests with where the character stands on each. `kinds` marks the main quests, for a list with both kinds. */
export function questList(quests: ActQuest[], view: QuestView, database: Database, kinds = false) {
  return html`<ul class="quests">${quests.map((quest) => html`<li>
    <div><strong>${quest.title}</strong>${kinds && quest.kind === "main" ? html` <span class="badge">Main</span>`
      : ""}${quest.daily ? html` <span class="badge">Daily</span>` : ""}
      <div class="muted">${quest.giver} in ${quest.place}${quest.area !== quest.place ? ` · ${quest.area}` : ""}</div>
      ${view.walkthroughs?.has(quest.id) ? html`<a href="${view.walkthroughs.get(quest.id)}">Walkthrough</a>` : ""}
    </div>
    ${view.character ? statusCell(quest, statusOf(quest, view), database) : ""}</li>`)}</ul>`;
}

export function respawnRow(act: number | null, spawn: ActRespawn, timers: RespawnTimer[], database: Database,
  theme?: Theme) {
  const monster = database.monster.get(spawn.mob);
  return html`<tr>${act ? html`<td>${act}</td>` : ""}<td>${monster ? monsterLink(monster) : `Monster ${spawn.mob}`}</td>
    <td><a href="/database/maps/${spawn.map}">${spawn.place}</a></td>
    <td class="muted">${waitText(spawn)}</td><td>${respawnStatus(spawn, timers, theme)}</td></tr>`;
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
      : actName(view.act)}</a>`)}</nav>
    <table class="data"><thead><tr>${view.allActs ? html`<th>Act</th>` : ""}<th>Monster</th><th>Where</th>
      <th>Comes back in</th><th>Now</th></tr></thead><tbody>
      ${acts.flatMap((a) => listedRespawns(a.respawns, database).map((spawn) => respawnRow(view.allActs ? a.act : null,
        spawn, view.respawns, database, view.themes.get(spawn.map))))}</tbody></table>
    <p class="muted">Monsters that take 5 minutes or more to come back, including those on the Memory Rift maps open
      this week. A server restart brings them all back.</p>
    <script>${raw(RESPAWN_SCRIPT)}</script></section>`;
}

const pageCard = (lines: string[]) => html`<section class="card"><h2>The page</h2>
    <p class="muted">It hangs in Selvage, and there's room on it for everybody. Write your line there.</p>
    ${lines.length ? html`<ul>${lines.map((line) => html`<li>${line}</li>`)}</ul>`
      : html`<p>Nobody has written anything yet.</p>`}</section>`;

/** How far the account and the chosen character have come in an act, and when its slow spawns are back. */
export function actsPage(data: ActsData, database: Database, view: ActsView) {
  const charId = view.character?.charId;
  const act = data.acts.find((a) => a.act === view.act)!;
  const area = database.acts.find((a) => a.act === view.act);
  const found = view.progress.find((p) => p.act === view.act);
  const finished = new Set(view.log.filter((entry) => entry.state === 2).map((entry) => entry.questId));
  const questsDone = (kind: ActQuest["kind"]) => {
    const quests = act.quests.filter((quest) => quest.kind === kind);
    return `${quests.filter((quest) => finished.has(quest.id)).length} / ${quests.length}`;
  };
  return html`<style>${raw(JOURNAL_STYLE)}</style>
    <nav class="tabs" aria-label="Act">${data.acts.map((a) => html`<a href="${actsHref(a.act, charId,
      view.allActs)}"${a.act === view.act ? raw(' class="here" aria-current="page"') : ""}>${actName(a.act)}</a>`)}</nav>
    <section class="card">
      <h2>${actName(view.act)}${area ? `: ${area.areas[0][1]}` : ""}</h2>
      ${view.characters.length ? html`<nav class="journal-filters" aria-label="Character">${view.characters.map((ch) =>
        html`<a href="${actsHref(view.act, ch.charId, view.allActs)}"${ch.charId === charId
          ? raw(' class="here" aria-current="page"') : ""}>${ch.name}</a>`)}</nav>`
        : html`<p class="muted">Make a character in the game to follow its quests here.</p>`}
      <div class="summary">
        ${area ? html`<div><strong>${bitCount(found?.reached ?? 0)} / ${area.areas.length}</strong> areas found</div>
          <div><strong>${bitCount(found?.waypoints ?? 0)} / ${area.waypoints.length}</strong> waypoints</div>` : ""}
        ${view.character ? html`<div><strong>${questsDone("main")}</strong> main quests done</div>
          <div><strong>${questsDone("side")}</strong> side quests done</div>` : ""}
      </div>
      <p><a href="/quests?act=${view.act}${charId ? `&char=${charId}` : ""}">See the act's quests</a></p>
      <p class="muted">Areas and waypoints count for the whole account, quests for ${view.character?.name
        ?? "each character"}. Everything here is as the game last saved it.</p>
    </section>
    ${view.lines ? pageCard(view.lines) : ""}
    ${respawnCard(data, view, database)}`;
}
