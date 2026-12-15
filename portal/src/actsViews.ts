import { html, raw } from "hono/html";
import { questStatus, type ActQuest, type ActsData, type QuestStatus } from "./acts.ts";
import type { Database } from "./database.ts";
import { itemLink } from "./databaseViews.ts";
import { bitCount } from "./journal.ts";
import { JOURNAL_STYLE } from "./journalViews.ts";
import type { AccountCharacter, ActProgress, CharacterQuest, ItemStack } from "./store.ts";
import { count } from "./views.ts";

const ACTS_STYLE = `
  .quests { list-style: none; margin: 0; padding: 0; }
  .quests > li { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: .25rem 1.5rem;
    padding: .6rem 0; border-bottom: 1px solid var(--line); }
  .quests > li:last-child { border-bottom: 0; }
  .quests ul { margin: .2rem 0 0; padding-left: 1.1rem; }
  @media (max-width: 640px) { .quests > li { grid-template-columns: 1fr; } }
`;

/** What the Acts page shows: the act, the character whose quests it shows, and that character's data. */
export interface ActsView {
  act: number;
  characters: AccountCharacter[];
  character: AccountCharacter | null;
  log: CharacterQuest[];
  /** The character's quest counters (character variables), by name. */
  numbers: Map<string, number>;
  carried: ItemStack[];
  stored: ItemStack[];
  progress: ActProgress[];
}

const actsHref = (act: number, charId: number | undefined) => `/acts?act=${act}${charId ? `&char=${charId}` : ""}`;

function statusCell(quest: ActQuest, status: QuestStatus, database: Database) {
  if (status.state === "new") return html`<div class="muted">Not started</div>`;
  if (status.state === "done") {
    return html`<div><span class="notice">Done</span>${quest.daily
      ? html` <span class="muted">A new bounty is posted each day.</span>` : ""}</div>`;
  }
  const kills = status.kills.map(({ target, done }) => {
    const what = target.mob ? database.monster.get(target.mob)?.name ?? `monster ${target.mob}`
      : `monsters in ${target.map}`;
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

const statusOf = (quest: ActQuest, view: ActsView) => questStatus(quest,
  view.log.find((entry) => entry.questId === quest.id), view.carried, view.stored, view.numbers);

function questList(quests: ActQuest[], view: ActsView, database: Database) {
  return html`<ul class="quests">${quests.map((quest) => html`<li>
    <div><strong>${quest.title}</strong>${quest.daily ? html` <span class="badge">Daily</span>` : ""}
      <div class="muted">${quest.giver} in ${quest.place}${quest.area !== quest.place ? ` · ${quest.area}` : ""}</div>
    </div>
    ${view.character ? statusCell(quest, statusOf(quest, view), database) : ""}</li>`)}</ul>`;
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
    <nav class="tabs" aria-label="Act">${data.acts.map((a) => html`<a href="${actsHref(a.act, charId)}"${a.act
      === view.act ? raw(' class="here" aria-current="page"') : ""}>Act ${a.act}</a>`)}</nav>
    <section class="card">
      <h2>Act ${view.act}${area ? `: ${area.areas[0][1]}` : ""}</h2>
      ${view.characters.length ? html`<nav class="journal-filters" aria-label="Character">${view.characters.map((ch) =>
        html`<a href="${actsHref(view.act, ch.charId)}"${ch.charId === charId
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
    <section class="card"><h2>Side quests</h2>${questList(side, view, database)}</section>`;
}
