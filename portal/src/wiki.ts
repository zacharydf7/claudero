// The Wiki (#245, #272): in-depth pages in a player's voice, in src/wiki, with their spoilers hidden until they're clicked.
import { readdirSync, readFileSync } from "node:fs";
import { type Database, plainLine } from "./database.ts";
import { type GardenData, type GardenPlant, nextPlot, parentsOf, RESTS } from "./garden.ts";
import { type Guide, parseGuide } from "./guides.ts";
import type { Bestiary, BestiaryMonster } from "./journal.ts";
import type { Obtainable } from "./obtainable.ts";
import { canWear, UNIQUE_TIERS, type UniqueData } from "./uniques.ts";

/** What the Wiki sorts by, in the order it lists them. */
export const WIKI_KINDS = { map: "Maps", quest: "Quests", boss: "Bosses", gear: "Gear and crafting" };
export type WikiKind = keyof typeof WIKI_KINDS;

/** A heading of a page with the text under it, up to the next one: what anybody can read, and what a spoiler hides.
 * What comes before the first heading has no ID. */
export interface WikiSection {
  id: string;
  /** As HTML. */
  title: string;
  level: number;
  open: string;
  hidden: string;
  /** Where its open text links to. */
  links: string[];
}

/** A wiki page: a guide with its kind, the maps it covers, other names people look for it by, the day it was last
 * changed (null for a map whose walkthrough isn't written yet) and its sections. */
export interface WikiPage extends Guide {
  kind: WikiKind;
  maps: string[];
  also: string[];
  updated: string | null;
  sections: WikiSection[];
}

/** Every page in src/wiki, with its tables filled in from the game's data. */
export function loadWiki(garden: GardenData, database: Database, bestiary: Bestiary, uniques: UniqueData,
  obtainable: Obtainable): WikiPage[] {
  const tables = { ...gardenTables(garden, database), ...branchTables(bestiary, database),
    ...synergyTables(uniques, database, (id) => obtainable.isHidden("items", id)) };
  const folder = new URL("./wiki/", import.meta.url);
  return readdirSync(folder).map((file) => parseWiki(file.replace(/\.md$/, ""), readFileSync(new URL(file, folder), "utf8"),
    tables));
}

/** Text from HTML, without its tags. */
export const plainText = (html: string) => html.replace(/<[^>]+>/g, " ").replaceAll("&lt;", "<").replaceAll("&gt;", ">")
  .replaceAll("&quot;", '"').replaceAll("&amp;", "&").replace(/\s+/g, " ").trim();

const INLINE_SPOILER = /<label class="spoiler">.*?<\/label>/g;

/**
 * A page from its Markdown: a "# Title" line, a line for each thing the Wiki keeps about it ("Updated: 2026-12-24", and
 * "Maps: a3_isle" or "Kind: gear", and "Also: other name, another"), and the text renderMarkdown takes, where {{name}} is
 * one of `tables`.
 */
export function parseWiki(slug: string, text: string, tables: Record<string, string>): WikiPage {
  const [head, ...rest] = text.replaceAll("\r\n", "\n").split("\n\n");
  const [title, ...lines] = head.split("\n");
  const about = new Map(lines.map((line) => line.split(": ", 2) as [string, string]));
  const updated = /^\d{4}-\d\d-\d\d$/.exec(about.get("Updated") ?? "")?.[0];
  if (!updated) throw new Error(`Wiki page ${slug} needs an "Updated: 2026-12-24" line under its title.`);
  const list = (name: string) => about.get(name)?.split(", ") ?? [];
  const kind = about.has("Maps") ? "map" : about.get("Kind") ?? "";
  if (!(kind in WIKI_KINDS)) throw new Error(`Wiki page ${slug} needs a "Maps:" line, or a "Kind:" line with a WIKI_KINDS.`);
  const body = rest.join("\n\n").replace(/\{\{(\w+)\}\}/g, (_, name: string) => {
    if (!(name in tables)) throw new Error(`Wiki page ${slug} asks for a table that doesn't exist: ${name}.`);
    return tables[name];
  });
  const guide = parseGuide(slug, `${title}\n\n${body}`);
  const found = findSections(guide.html);
  // The lists and the search show these to everybody.
  if ([guide.summary, ...found.sections.map((section) => section.title)].some((shown) => shown.includes('class="spoiler"'))) {
    throw new Error(`Wiki page ${slug} has a spoiler in its first paragraph or in a heading.`);
  }
  return { ...guide, ...found, kind: kind as WikiKind, maps: list("Maps"), also: list("Also"), updated };
}

/** The sections of a page's HTML, and the HTML with an ID on each one's heading. A heading inside a spoiler starts no
 * section, so that it doesn't show in the contents. */
function findSections(html: string) {
  const sections: WikiSection[] = [{ id: "", title: "", level: 1, open: "", hidden: "", links: [] }];
  const add = (open: string) => {
    const section = sections.at(-1)!;
    section.open += ` ${plainText(open.replace(INLINE_SPOILER, " "))}`;
    section.hidden += ` ${(open.match(INLINE_SPOILER) ?? []).map(plainText).join(" ")}`;
    section.links.push(...[...open.replace(INLINE_SPOILER, "").matchAll(/href="([^"]+)"/g)].map(([, href]) => href));
  };
  let end = 0;
  const parts: string[] = [];
  for (const found of html.matchAll(
    /<div class="spoiler-box">(<label>.*?<\/label>)<div>([\s\S]*?)<\/div><\/div>|<h([23])>(.+?)<\/h\3>/g)) {
    const [whole, label, inside, level, title] = found;
    add(html.slice(end, found.index));
    parts.push(html.slice(end, found.index));
    end = found.index + whole.length;
    if (label) {
      add(label);
      sections.at(-1)!.hidden += ` ${plainText(inside)}`;
      parts.push(whole);
      continue;
    }
    const name = title.toLowerCase().replace(/<[^>]+>|&#?\w+;/g, "").replace(/[^a-z0-9]+/g, "-");
    const same = sections.filter(({ id }) => id === name || new RegExp(`^${name}-\\d+$`).test(id)).length;
    const id = same ? `${name}-${same + 1}` : name;
    sections.push({ id, title, level: Number(level), open: "", hidden: "", links: [] });
    parts.push(`<h${level} id="${id}">${title}</h${level}>`);
  }
  add(html.slice(end));
  return { html: parts.join("") + html.slice(end), sections };
}

const table = (head: string[], rows: (string | number)[][]) =>
  [head, head.map(() => "---"), ...rows].map((row) => `| ${row.join(" | ")} |`).join("\n");
const spoiler = (text: string) => `>!${text}!<`;
const listed = (names: string[]) => new Intl.ListFormat("en-US").format(names);
const box = (title: string, body: string) => `:::spoiler ${title}\n${body}\n:::`;

/** The branches page's tables, by name, in Markdown: what drops each and what it calls up, and the monsters that can
 * answer, by level. */
export function branchTables({ branches, monsters }: Bestiary, database: Database): Record<string, string> {
  const kinds = [["Any ordinary monster", "a monster"], ["Any elite", "an elite"], ["Any MVP", "an MVP"]];
  const pool = (branch: BestiaryMonster["branch"], step: number) => {
    // Monsters that share a name, as Dimiks do, show once a row.
    const levels = new Map<number, Map<string, number>>();
    for (const { id } of monsters.filter((monster) => monster.branch === branch)) {
      const { name, level } = database.monster.get(id)!, from = Math.floor(level / step) * step;
      const row = levels.get(from) ?? new Map<string, number>();
      if (!row.has(name)) row.set(name, id);
      levels.set(from, row);
    }
    return table(["Levels", "Monsters"], [...levels].map(([from, row]) =>
      [`${Math.max(1, from)}–${from + step - 1}`,
        [...row].map(([name, id]) => `[${name}](/database/monsters/${id})`).join(", ")]));
  };
  return {
    branchDrops: table(["Branch", "Dropped by", "Chance", "Calls up"], branches.map(({ item, chance, levels }, kind) =>
      [`[${database.item.get(item)!.name}](/database/items/${item})`, kinds[kind][0], `${chance / 100}%`,
        `${kinds[kind][1]} within ${levels} levels of yours`])),
    branchMobs: pool("normal", 10),
    branchMvps: pool("mvp", 25),
  };
}

/** The uniques the class audit added (#293), which connect the classes: the enablers, then the payoffs. */
const CONNECTING_UNIQUES = Array.from({ length: 12 }, (_, i) => 61725 + i);

/** The synergies page's tables, by name, in Markdown: what each enabler teaches and strengthens and for whom, how many
 * uniques of each tier each class can wear and how many of them it needs an enabler for, leaving out those `hidden` says
 * players can't get, and where the uniques made for synergies drop. */
export function synergyTables(uniques: UniqueData, database: Database, hidden: (id: number) => boolean): Record<string, string> {
  const link = (id: number, name = database.item.get(id)!.name) => `[${name}](/database/items/${id})`;
  const wearers = (jobs: string[]) => {
    const others = uniques.wearers.filter((name) => !jobs.includes(name));
    return jobs.length > others.length ? `Everyone but ${listed(others)}` : listed(jobs);
  };
  const pairs = Map.groupBy(uniques.synergies, ({ enabler, skills, jobs }) => `${enabler} ${skills} ${jobs}`);
  return {
    synergies: table(["Wear", "It teaches", "Strengthened by", "New for"], [...pairs.values()].map((of) => [
      `${link(of[0].enabler, of[0].name)}${of[0].wear.length > 1 ? " (the full set)" : ""}`, of[0].skills.join(", "),
      of.map(({ item }) => link(item)).join(", "), wearers(of[0].jobs)])),
    wearerCounts: table(["Class", ...UNIQUE_TIERS, "Through a synergy"], uniques.wearers.map((name) => {
      const own = uniques.uniques.filter((unique) => canWear(unique, name) && !hidden(unique.id));
      return [name, ...UNIQUE_TIERS.map((_, i) =>
        `[${own.filter(({ tier }) => tier === i + 1).length}](/uniques?tier=${i + 1}&wearer=${encodeURIComponent(name)})`),
        String(own.filter(({ id }) => uniques.synergies.some(({ item, jobs }) => item === id && jobs.includes(name))).length)];
    })),
    connectingUniques: table(["Unique", "What it does", "Drops from"], CONNECTING_UNIQUES.map((id) => {
      const { description, drops } = database.item.get(id)!;
      // Its tier and flavor text come first, and who can wear it last.
      return [link(id), description.slice(2, -1).map(plainLine).join("; "), drops!.map(([monster, chance]) => {
        const { name, maps } = database.monster.get(monster)!;
        return `[${name}](/database/monsters/${monster}) in ${database.mapNames[maps[0][0]]}, ${chance}%`;
      }).join("; ")];
    })),
  };
}

/** The garden page's tables, by name, in Markdown. */
export function gardenTables(garden: GardenData, database: Database): Record<string, string> {
  const { plants, rules, shows } = garden;
  const trade = (number: number) => garden.trades[number - 1];
  const compost = (number: number) => garden.composts[number - 1];
  const item = (id: number) => `[${database.item.get(id)?.name}](/database/items/${id})`;
  const grows = (plant: GardenPlant) => plant.harvest.map(([id]) => item(id)).join(", ");
  const likes = ({ likes: [beside, feed, rest] }: GardenPlant) =>
    [trade(beside), compost(feed), RESTS.find(({ hours }) => hours === rest)!.label].map(spoiler);
  const crosses = plants.filter((plant) => parentsOf(garden, plant));
  const wild = plants.filter((plant) => plant.spot);

  /** What to plant beside a cross's parent: the other parent if that's enough, or else a plant of the right trade. */
  const helper = (plant: GardenPlant, mate: GardenPlant) => plant.likes[0] === mate.trade ? `${mate.name} is enough`
    : `${plants.find(({ trade: of, from }) => of === plant.likes[0] && from === "Fennel")!.name}, or any ${
      trade(plant.likes[0])} plant`;
  /** The plants of one trade that want another beside them, by the trades' numbers. */
  const wants = (of: number, other: number) =>
    plants.filter((plant) => plant.trade === of && plant.likes[0] === other).map(({ name }) => name).join(", ");
  const pairs = garden.trades.flatMap((_, a) => garden.trades.slice(a + 1).map((_, i) => [a + 1, a + 2 + i]))
    .filter(([a, b]) => wants(a, b) && wants(b, a));

  return {
    likes: garden.trades.map((name, t) => `### ${name}\n\n${table(["Plant", "Grows", "Neighbor", "Compost", "Pick it"],
      plants.filter((plant) => plant.trade === t + 1).map((plant) =>
        [crosses.includes(plant) ? spoiler(plant.name) : plant.name, grows(plant), ...likes(plant)]))}`).join("\n\n"),
    pairs: table(["Trades", "These", "Go with these"],
      pairs.map(([a, b]) => [`${trade(a)} and ${trade(b)}`, wants(a, b), wants(b, a)])),
    alone: listed(plants.filter(({ trade: own, likes: [beside] }) => own === beside).map(({ name }) => name)),
    wild: wild.map((plant) => {
      const [map, x, y] = plant.spot!;
      return `### ${plant.name}\n\nTrade: ${trade(plant.trade)}. It grows `
        + `${listed(plant.harvest.map(([id]) => item(id)))}. You'll find it in [${plant.from}](/database/maps/${map}), and the Almanac's clue is: "${plant.clue}"\n\n`
        + box(`Where ${plant.name} is`, `At **${x}, ${y}** in ${plant.from}.\n\n`
          + `![${plant.name} in ${plant.from}](/img/wiki/wild-${plant.id}.webp)\n`);
    }).join("\n\n"),
    crosses: table(["The Almanac's hint", "Cross", "Parents", "Beside the first", "Beside the second"],
      crosses.map((plant) => {
        const [first, second] = parentsOf(garden, plant)!;
        return [`${plant.hint} (${trade(plant.trade)})`, spoiler(plant.name), spoiler(`${first.name} and ${second.name}`),
          spoiler(helper(first, second)), spoiler(helper(second, first))];
      })),
    compost: garden.composts.map((name, k) => {
      const need = rules.compostNeed[k + 1]!;
      const worths = [...Map.groupBy(garden.feeds.filter(([, kind]) => kind === k + 1), ([, , points]) => points)]
        .sort(([a], [b]) => b - a);
      const each = (points: number) => points < need ? `${need / points} for a lot`
        : points === need ? "1 lot each" : `${points / need} lots each`;
      return `:::fold ${name[0].toUpperCase()}${name.slice(1)} compost\n${worths.map(([points, feeds]) =>
        `- **${each(points)}:** ${feeds.map(([id]) => item(id)).join(", ")}.`).join("\n")}\n:::`;
    }).join("\n\n"),
    tiers: table(["Tier", "Perfect harvests", "More of its materials", "Saved when you craft"],
      rules.tierNames.flatMap((name, t) => (name && rules.tierPerfect[t]
        ? [[name, rules.tierPerfect[t], `${rules.tierMore[t]}%`, `${rules.tierSave[t]}%`]] : []))),
    plots: table(["Plot", "Tiers in your Almanac", "Harvests to give", "Zeny"], rules.plotX.map((_, p) => p)
      .filter((p) => p > 3 && p !== rules.plotWest).map((p) => {
        const next = nextPlot(garden, p, 0, { open: true, lodgers: new Map() })!;
        return [p + 1, next.tiers, next.harvests, next.zeny.toLocaleString("en-US")];
      })),
    shows: table(["Showpiece", "One Mastery IV plant of each", "What it does for good"],
      shows.map((show) => [show.name, show.trades.map(trade).join(" and "), spoiler(show.aura)])),
  };
}
