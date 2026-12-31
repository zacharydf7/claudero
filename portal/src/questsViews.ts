import { html, raw } from "hono/html";
import { actName, questStory, questZone, type ActQuest, type ActsData, type QuestStatus } from "./acts.ts";
import { ACTS_STYLE, questList, statusOf, type QuestView } from "./actsViews.ts";
import type { Database } from "./database.ts";
import { JOURNAL_STYLE } from "./journalViews.ts";
import type { AccountCharacter } from "./store.ts";
import { count } from "./views.ts";

const QUESTS_STYLE = `
  .story { margin: 1rem 0 0; }
  .story + .quests { padding-left: 1rem; border-left: 2px solid var(--line); }
`;

export type QuestShow = "all" | QuestStatus["state"];
export const QUEST_SHOWS: { show: QuestShow; label: string }[] = [
  { show: "all", label: "All" }, { show: "active", label: "Under way" }, { show: "new", label: "Not started" },
  { show: "done", label: "Done" }];

/** What the Quests page shows: one act's quests, or every act's (null), from one zone if any, that match the search. */
export interface QuestsView extends QuestView {
  act: number | null;
  zone: string | null;
  show: QuestShow;
  query: string;
  characters: AccountCharacter[];
  /** The acts the Ghostwriter can write for the account, a bit for each (#ActsWritten, npc/custom/ghostwriter.txt). */
  written: number;
}

const questsHref = (view: QuestsView, change: Partial<Pick<QuestsView, "act" | "zone" | "show" | "character">>) => {
  const { act, zone, show, character, query } = { ...view, ...change };
  const params = new URLSearchParams({ act: act === null ? "all" : String(act) });
  if (zone) params.set("zone", zone);
  if (show !== "all") params.set("show", show);
  if (query) params.set("q", query);
  if (character) params.set("char", String(character.charId));
  return `/quests?${params}`;
};

const link = (href: string, here: boolean, label: unknown) =>
  html`<a href="${href}"${here ? raw(' class="here" aria-current="page"') : ""}>${label}</a>`;

/** An act's quests by zone, in the order the game lists its areas, with those for no one area last. */
export function questZones(act: ActsData["acts"][number], database: Database) {
  const areas = (database.acts.find((a) => a.act === act.act)?.areas ?? []).map(([, name]) => questZone(name));
  const place = (zone: string) => areas.includes(zone) ? areas.indexOf(zone) : areas.length;
  const zones = Map.groupBy(act.quests, (quest) => questZone(quest.area));
  return [...zones].map(([zone, quests]) => ({ zone, quests })).sort((a, b) => place(a.zone) - place(b.zone));
}

const inState = (quests: ActQuest[], show: QuestShow, view: QuestsView) =>
  quests.filter((quest) => show === "all" || statusOf(quest, view).state === show);

/** A zone's quests: those on their own, then each story with its parts together. */
function zoneQuests(quests: ActQuest[], view: QuestsView, database: Database) {
  const stories = [...Map.groupBy(quests, questStory)].filter(([story, parts]) => story !== null && parts.length > 1);
  const parted = new Set(stories.flatMap(([, parts]) => parts));
  const single = quests.filter((quest) => !parted.has(quest));
  return html`${single.length ? questList(single, view, database, true) : ""}
    ${stories.map(([story, parts]) => html`<h3 class="story">${story}</h3>
      ${questList(parts.map((quest) => ({ ...quest, title: quest.title.slice(story!.length + 2) })), view, database,
        true)}`)}`;
}

/** What the Ghostwriter would ask to finish the rest of an act for the character (npc/custom/ghostwriter.txt). */
function ghostwriter(act: ActsData["acts"][number], view: QuestsView, database: Database) {
  const quests = act.quests.filter((quest) => !quest.daily && !quest.feature && !quest.later);
  const left = quests.length - inState(quests, "done", view).length;
  if (!(view.written & 1 << act.act - 1) || !left) return "";
  return html`<p>The <a href="/guide/camp">Ghostwriter</a> in
    ${database.acts.find((a) => a.act === act.act)?.areas[0][1]} can finish the ${left} of ${quests.length} quests that
    ${view.character!.name} has left here, for ${count(Math.floor(1_000_000 * act.act * left / quests.length))} zeny.
    You don't get their experience, zeny, items or titles. Daily quests don't count, and neither do those that only open
    once you've beaten the Valkyrie Queen.</p>`;
}

/** Every act's quests, by act and zone, with where the chosen character stands on each. */
export function questsPage(data: ActsData, database: Database, view: QuestsView) {
  const words = view.query.toLowerCase().split(/\s+/).filter(Boolean);
  const matches = (quest: ActQuest) => {
    const text = `${quest.title} ${quest.giver} ${quest.place} ${quest.area} ${quest.description}`.toLowerCase();
    return words.every((word) => text.includes(word));
  };
  const zones = data.acts.filter((a) => view.act === null || a.act === view.act)
    .flatMap((a) => questZones(a, database).map((z) => ({ act: a.act, ...z })));
  const matched = zones.filter(({ zone }) => view.zone === null || zone === view.zone)
    .map((z) => ({ ...z, quests: z.quests.filter(matches) }));
  const amount = (show: QuestShow) => inState(matched.flatMap((z) => z.quests), show, view).length;
  const shown = matched.map((z) => ({ ...z, quests: inState(z.quests, view.show, view) }))
    .filter(({ quests }) => quests.length);
  return html`<style>${raw(JOURNAL_STYLE)}${raw(ACTS_STYLE)}${raw(QUESTS_STYLE)}</style>
    <nav class="tabs" aria-label="Act">${data.acts.map((a) => link(questsHref(view, { act: a.act, zone: null }),
      a.act === view.act, actName(a.act)))}${link(questsHref(view, { act: null, zone: null }), view.act === null,
      "All acts")}</nav>
    <section class="card">
      ${view.characters.length ? html`<nav class="journal-filters" aria-label="Character">${view.characters.map((ch) =>
        link(questsHref(view, { character: ch }), ch.charId === view.character?.charId, ch.name))}</nav>`
        : html`<p class="muted">Make a character in the game to follow its quests here.</p>`}
      <form class="codex-search" method="get" action="/quests">
        <input type="hidden" name="act" value="${view.act ?? "all"}">
        ${view.zone ? html`<input type="hidden" name="zone" value="${view.zone}">` : ""}
        ${view.show === "all" ? "" : html`<input type="hidden" name="show" value="${view.show}">`}
        ${view.character ? html`<input type="hidden" name="char" value="${view.character.charId}">` : ""}
        <input type="search" name="q" value="${view.query}" placeholder="Search by quest, giver or place"
          aria-label="Search quests">
        <button type="submit">Search</button>
      </form>
      ${view.act === null ? "" : html`<nav class="journal-filters" aria-label="Zone">${link(questsHref(view,
        { zone: null }), view.zone === null, "Every zone")}${zones.map(({ zone, quests }) => link(questsHref(view,
        { zone }), zone === view.zone, html`${zone} <small>${view.character
          ? `${inState(quests, "done", view).length}/` : ""}${quests.length}</small>`))}</nav>`}
      ${view.character ? html`<nav class="journal-filters" aria-label="Status">${QUEST_SHOWS.map(
        ({ show, label }) => link(questsHref(view, { show }), show === view.show, `${label} (${amount(show)})`))}</nav>
        ${data.acts.filter((a) => a.act === view.act).map((a) => ghostwriter(a, view, database))}
        <p class="muted">Everything here is as the game last saved it.</p>` : ""}
    </section>
    ${shown.length ? shown.map(({ act, zone, quests }) => html`<section class="card">
      <h2>${view.act === null ? `${actName(act)}: ` : ""}${zone}</h2>${zoneQuests(quests, view, database)}</section>`)
      : html`<section class="card"><p class="muted">No quests match.</p></section>`}`;
}
