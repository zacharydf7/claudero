// The Wiki (#245): in-depth pages in a player's voice, in src/wiki, with their spoilers hidden until they're clicked.
import { readFileSync } from "node:fs";
import type { Database } from "./database.ts";
import { type GardenData, type GardenPlant, nextPlot, parentsOf, RESTS } from "./garden.ts";
import { type Guide, parseGuide } from "./guides.ts";

/** A wiki page: a guide with its category, the day it was last changed and its sections, by the ID of their heading. */
export type WikiPage = Guide & { category: string; updated: string; sections: { id: string; title: string }[] };

/** The pages by category, in the order the Wiki lists them, by file name without .md. */
export const WIKI_PAGES: Record<string, string[]> = { Maps: ["isle", "temple"],
  "Gathering and crafting": ["garden"] };

/** Every page, with its tables filled in from the game's data. */
export function loadWiki(garden: GardenData, database: Database): WikiPage[] {
  const tables = gardenTables(garden, database);
  return Object.entries(WIKI_PAGES).flatMap(([category, slugs]) => slugs.map((slug) =>
    parseWiki(slug, category, readFileSync(new URL(`./wiki/${slug}.md`, import.meta.url), "utf8"), tables)));
}

/** A page from its Markdown: a "# Title" line, an "Updated: <date>" line and the text renderMarkdown takes, where
 * {{name}} is one of `tables`. */
export function parseWiki(slug: string, category: string, text: string, tables: Record<string, string>): WikiPage {
  const [title, updated, ...rest] = text.replaceAll("\r\n", "\n").split("\n");
  const date = /^Updated: (\d{4}-\d\d-\d\d)$/.exec(updated)?.[1];
  if (!date) throw new Error(`Wiki page ${slug} needs an "Updated: 2026-12-24" line under its title.`);
  const body = rest.join("\n").replace(/\{\{(\w+)\}\}/g, (_, name: string) => {
    if (!(name in tables)) throw new Error(`Wiki page ${slug} asks for a table that doesn't exist: ${name}.`);
    return tables[name];
  });
  const guide = parseGuide(slug, `${title}\n${body}`);
  const sections: WikiPage["sections"] = [];
  const html = guide.html.replace(/<h2>(.+?)<\/h2>/g, (_, heading: string) => {
    const id = heading.toLowerCase().replace(/&#?\w+;/g, "").replace(/[^a-z0-9]+/g, "-");
    sections.push({ id, title: heading });
    return `<h2 id="${id}">${heading}</h2>`;
  });
  return { ...guide, html, category, updated: date, sections };
}

const table = (head: string[], rows: (string | number)[][]) =>
  [head, head.map(() => "---"), ...rows].map((row) => `| ${row.join(" | ")} |`).join("\n");
const spoiler = (text: string) => `>!${text}!<`;
const listed = (names: string[]) => new Intl.ListFormat("en-US").format(names);
const box = (title: string, body: string) => `:::spoiler ${title}\n${body}\n:::`;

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
