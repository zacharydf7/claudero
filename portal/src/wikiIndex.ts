// What the Wiki lists and searches (#272): its pages, a page for every map of the acts, every quest and every boss.
import { type ActQuest, type ActRespawn, type ActsData, questZone } from "./acts.ts";
import type { Database, DbMap, DbMonster } from "./database.ts";
import type { Guide } from "./guides.ts";
import type { Bestiary } from "./journal.ts";
import { plainText, type WikiKind, type WikiPage, type WikiSection } from "./wiki.ts";

/** Something the Wiki lists: a page, or the part of one that covers a quest or a boss. */
export interface WikiEntry {
  kind: WikiKind;
  act: number | null;
  title: string;
  href: string;
  /** What to say about it in a list. */
  note: string;
  /** Whether it has its walkthrough. */
  written: boolean;
  /** Where it stands among those of its kind. */
  order: number;
  main?: boolean;
  /** What a search looks through: other names, what anybody can read and what a spoiler hides. */
  also: string;
  open: string;
  hidden: string;
}

/** What the game's data says about the maps a page covers. */
export interface MapFacts {
  act: number;
  places: DbMap[];
  /** The levels of the monsters that aren't bosses. Mini-bosses are bosses here, too. */
  levels: [number, number];
  bosses: { monster: DbMonster; amount: number; place: DbMap; respawn: ActRespawn | undefined }[];
  quests: ActQuest[];
}

export interface WikiIndex {
  /** The pages, and one for each map that has none yet. */
  pages: WikiPage[];
  facts: Map<WikiPage, MapFacts>;
  entries: WikiEntry[];
  /** Every other section of the pages, for the search. */
  sections: WikiEntry[];
  /** The walkthroughs of the quests that have one, by quest. */
  quests: Map<number, string>;
  /** Where the pages link to each part of the site from open text, by its address. */
  mentions: Map<string, { title: string; href: string }[]>;
}

/** Maps that share a page although their names don't say so: the map, and one of the maps it goes with. */
const GOES_WITH: Record<string, string> = { a2_dun04: "a2_dun03" };  // the Sun King's Sanctum, under his Descent

const bare = (name: string) => name.toLowerCase().replace(/^the /, "").replaceAll(/['\u2019]/g, "");
const slugOf = (name: string) => bare(name).replace(/[^a-z0-9]+/g, "-");

/** Whether a section's heading is a name. For a part of a story ("The Lodgers: Three Complaints") that's also so when the
 * heading is the part ("Part 2: Three Complaints") and the page mentions the story. */
const names = ({ page, section }: { page: WikiPage; section: WikiSection }, name: string) => {
  const heading = bare(plainText(section.title)), [story, part] = name.split(": ");
  // Two bosses who fight together share a section: "Fenja and Menja"
  return heading === bare(name) || heading.split(" and ").includes(bare(name)) || !!part && bare(/^part \d+: (.+)$/.exec(heading)?.[1] ?? "") === bare(part)
    && page.sections.some(({ open }) => open.includes(story));
};

const levelsText = ([from, to]: [number, number]) => from === to ? `Level ${from}` : `Levels ${from} to ${to}`;

const PAGE_LINK = (page: WikiPage, section?: WikiSection) => `/wiki/${page.slug}${section?.id ? `#${section.id}` : ""}`;

export function indexWiki(written: WikiPage[], guides: Guide[], database: Database, acts: ActsData,
  bestiary: Bestiary): WikiIndex {
  const bossIds = new Set(bestiary.monsters.filter(({ kind }) => kind !== "normal").map(({ id }) => id));
  const isBoss = ({ id }: DbMonster) => bossIds.has(id);
  const areas = database.acts.flatMap(({ act, areas }) => areas.map(([map, name]) => ({ act, map, name })))
    .filter(({ map }) => database.place.get(map)?.monsters.length);
  const pages = [...written];
  for (const [first, maps] of Map.groupBy(areas, ({ map, name }) =>
    questZone(areas.find((area) => area.map === GOES_WITH[map])?.name ?? name))) {
    if (pages.some((page) => page.maps.includes(maps[0].map))) continue;
    const guide = guides.find(({ title }) => bare(title) === bare(first));
    pages.push({ slug: guide?.slug ?? slugOf(first), title: first, summary: "", html: "", kind: "map",
      maps: maps.map(({ map }) => map), also: [], updated: null, sections: [] });
  }
  const pageOf = new Map(areas.flatMap(({ map, name }) => {
    const page = pages.find(({ maps }) => maps.includes(map))!;
    return [[name, page], [questZone(name), page]] as [string, WikiPage][];
  }));

  const allQuests = acts.acts.flatMap(({ act, quests }) => quests.map((quest) => ({ act, quest })));
  const facts = new Map<WikiPage, MapFacts>();
  for (const page of pages) {
    const places = page.maps.map((map) => database.place.get(map)!);
    if (!places.length) continue;
    const spawns = places.flatMap((place) => place.monsters.map(([id, amount]) =>
      ({ place, amount, monster: database.monster.get(id)! })));
    const levels = spawns.filter(({ monster }) => !isBoss(monster)).map(({ monster }) => monster.level);
    const { act } = areas.find(({ map }) => map === page.maps[0])!;
    const respawns = acts.acts.find((a) => a.act === act)!.respawns;
    facts.set(page, { act, places, levels: [Math.min(...levels), Math.max(...levels)],
      bosses: spawns.filter(({ monster }) => isBoss(monster)).map((boss) => ({ ...boss,
        respawn: respawns.find(({ map, mob }) => map === boss.place.map && mob === boss.monster.id) })),
      quests: allQuests.filter(({ quest }) => pageOf.get(quest.area) === page).map(({ quest }) => quest) });
  }

  const parts = written.flatMap((page) => page.sections.map((section) => ({ page, section })));
  /** The section about something of an act's, by its name. Two acts can have quests by the same name. */
  const partOf = (act: number, name: string) => parts.find((part) => part.section.id && names(part, name)
    && (facts.get(part.page)?.act ?? act) === act);
  const entries: WikiEntry[] = pages.map((page) => {
    const about = facts.get(page);
    const intro = page.sections[0];
    return { kind: page.kind, act: about?.act ?? null, title: page.title, href: PAGE_LINK(page),
      note: about ? levelsText(about.levels) : plainText(page.summary), written: page.updated !== null,
      order: about ? about.levels[0] + about.levels[1] : 0,
      also: [...page.also, ...about?.places.map(({ name }) => name) ?? []].join(" "),
      open: intro?.open ?? "",
      hidden: intro?.hidden ?? "" };
  });
  const quests = new Map<number, string>();
  for (const { act, quest } of allQuests) {
    const part = partOf(act, quest.title);
    const page = pageOf.get(quest.area);
    if (part) quests.set(quest.id, PAGE_LINK(part.page, part.section));
    entries.push({ kind: "quest", act, title: quest.title, href: quests.get(quest.id)
      ?? (page ? `${PAGE_LINK(page)}#facts` : `/quests?${new URLSearchParams({ act: String(act), q: quest.title })}`),
      note: `${quest.giver} in ${quest.place}${quest.area === quest.place ? "" : ` · ${quest.area}`}`, written: !!part,
      order: quest.id, main: quest.kind === "main", also: "", open: part?.section.open ?? "",
      hidden: part?.section.hidden ?? "" });
  }
  for (const [page, { act, bosses }] of facts) {
    for (const [monster, found] of Map.groupBy(bosses, (boss) => boss.monster)) {
      const part = partOf(act, monster.name);
      entries.push({ kind: "boss", act, title: monster.name, href: part ? PAGE_LINK(part.page, part.section)
        : `${PAGE_LINK(page)}#facts`, note: `Level ${monster.level}, ${[...new Set(found.map(({ place }) => place.name))]
          .join(" and ")}`, written: !!part, order: monster.level, also: "", open: part?.section.open ?? "",
        hidden: part?.section.hidden ?? "" });
    }
  }

  const listed = new Set(entries.map(({ href }) => href));
  const sections = parts.filter(({ page, section }) => section.id && !listed.has(PAGE_LINK(page, section)))
    .map(({ page, section }) => ({ kind: page.kind, act: facts.get(page)?.act ?? null, title: plainText(section.title),
      href: PAGE_LINK(page, section), note: page.title, written: true, order: 0, also: "", open: section.open,
      hidden: section.hidden }));
  const mentions = new Map(written.flatMap((page) => page.maps.map((map) =>
    [`/database/maps/${map}`, [{ title: page.title, href: PAGE_LINK(page) }]])));
  for (const { page, section } of parts) {
    for (const link of new Set(section.links)) {
      mentions.set(link, [...mentions.get(link) ?? [], { href: PAGE_LINK(page, section),
        title: section.id ? `${page.title}: ${plainText(section.title)}` : page.title }]);
    }
  }
  return { pages, facts, entries, sections, quests, mentions };
}

/** What the address asks for. */
export interface WikiPick { act: number | null; kind: WikiKind | null; search: string }

/** Something a search found. `spoiler` says that the words are only in what a spoiler hides. */
export interface WikiFound { entry: WikiEntry; spoiler: boolean }

/** What a pick keeps, in the order the Wiki lists it. */
export const pickEntries = (entries: WikiEntry[], pick: WikiPick) => entries
  .filter((entry) => (pick.act === null || entry.act === pick.act) && (pick.kind === null || entry.kind === pick.kind));

/** What has every word of a pick's search: in its title first, then in its other names, its text and its spoilers. */
export function searchWiki(index: WikiIndex, pick: WikiPick): WikiFound[] {
  const words = bare(pick.search).split(/\s+/).filter(Boolean);
  if (!words.length) return [];
  const rank = (entry: WikiEntry) => {
    const title = bare(entry.title);
    if (title === words.join(" ")) return 0;
    let text = "";
    const found = [title, `${entry.also} ${entry.note}`, entry.open, entry.hidden].findIndex((more) => {
      text += ` ${bare(more)}`;
      return words.every((word) => text.includes(word));
    });
    return found < 0 ? found : found + 1;
  };
  return pickEntries([...index.entries, ...index.sections], pick).map((entry) => ({ entry, rank: rank(entry) }))
    .filter(({ rank }) => rank >= 0)
    .sort((a, b) => a.rank - b.rank || Number(b.entry.written) - Number(a.entry.written)
      || a.entry.title.localeCompare(b.entry.title))
    .map(({ entry, rank }) => ({ entry, spoiler: rank === 4 }));
}
