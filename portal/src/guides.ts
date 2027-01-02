import { readFileSync } from "node:fs";

/** A player guide from src/guides: its title, its first paragraph as a summary, and its page as HTML. */
export type Guide = { slug: string; title: string; summary: string; html: string };

/** The guides in the order the Guide page lists them, by file name without .md. */
export const GUIDE_ORDER = ["getting-started", "greenwood", "farm", "hollow", "moss", "den", "hills", "gulch", "fen", "woods", "grove", "hollows", "gloamhaven", "flats", "spires", "crypt", "canyon", "burrow", "wastes", "oasis", "wells", "valley", "road", "descent", "sun-coins", "strangler", "briarwood", "webwood", "grotto", "rootdeep", "jungle", "sinkmire", "ruins", "archive", "coast", "shipgraveyard", "cove", "isle", "temple", "throne", "heath", "moor", "fields", "shore", "ford", "cathedral", "city", "deep", "pale", "heights", "cloudbreak", "roost", "rimeholt", "valhall", "einherjar", "ember", "glass", "tide", "soul", "sky", "forge", "fourth", "unmade", "root", "standstill", "vacancy", "anvil", "morrow", "as-meant", "hall", "reckoning", "commands", "camp",
  "loot", "troves", "garden", "gathering", "shadow-gear", "training", "masterworks", "stars", "crafting", "hatter", "marks", "album", "legacy", "mastery", "lasting", "armory",
  "ascendancy", "ventures", "waystones", "rifts", "relics", "christmas"];

/** The guides hidden until the account has met their feature in the game: the account variable that says so, and the value
 * it's open from, or the one bit that opens it. */
export const GUIDE_OPENS: Record<string, { key: string } & ({ from: number } | { bit: number })> = {
  "sun-coins": { key: "#A2SunCoin", from: 2 },  // Ayla, npc/custom/mirage_oasis.txt
  "fourth": { key: "#Reforged", from: 1 },  // Svava, npc/custom/forges_heart.txt
  "unmade": { key: "#A6Reached", from: 1 },  // Nib's hole, npc/custom/forges_heart.txt
  "root": { key: "#UnmadeLegacy", bit: 4096 },  // Which Way Is Down, npc/custom/world_root.txt
  "standstill": { key: "#UnmadeLegacy", bit: 8192 },  // Slack Water, npc/custom/standstill.txt
  "vacancy": { key: "#VacancyLegacy", bit: 1 },  // Position Vacant, npc/custom/vacancy.txt
  "anvil": { key: "#AnvilLegacy", bit: 1 },  // Mind the Blow, npc/custom/anvil.txt
  "morrow": { key: "#Morrow", from: 1 },  // the door in Evenfall, npc/custom/last_blow.txt
  "as-meant": { key: "#Features", bit: 1024 },  // the first drawing beaten, npc/custom/as_meant.txt
  "hall": { key: "#UnmadeLegacy", bit: 16777216 },  // Roll Call, npc/custom/proving_hall.txt
  "troves": { key: "#Troves", from: 1 },  // the first one opened, npc/custom/troves.txt
  "gathering": { key: "#GatherHats", from: 1 },  // Fennel, npc/custom/gathering.txt
  "training": { key: "#Features", bit: 64 },  // The Wooden Guard, npc/custom/training_grounds.txt
};

export function loadGuides(): Guide[] {
  return GUIDE_ORDER.map((slug) => {
    const guide = parseGuide(slug, readFileSync(new URL(`./guides/${slug}.md`, import.meta.url), "utf8"));
    const ids: string[] = [];
    return { ...guide, html: guide.html.replace(HEADING, (_, level, title) => {
      ids.push(headingId(title, ids));
      return `<h${level} id="${ids.at(-1)}">${title}</h${level}>`;
    }) };
  });
}

const HEADING = /<h([23])>(.+?)<\/h\1>/g;

/** The ID a link reaches a heading by, such as "the-splash", numbered if one before it on the page has the same. */
export function headingId(title: string, taken: string[]) {
  const name = title.toLowerCase().replace(/<[^>]+>|&#?\w+;/g, "").replace(/[^a-z0-9]+/g, "-");
  const same = taken.filter((id) => id === name || new RegExp(`^${name}-\\d+$`).test(id)).length;
  return same ? `${name}-${same + 1}` : name;
}

/** A guide from its Markdown: a "# Title" line, then the text renderMarkdown takes. */
export function parseGuide(slug: string, text: string): Guide {
  const [first, ...rest] = text.replaceAll("\r\n", "\n").split("\n");
  const title = /^# (.+)$/.exec(first)?.[1];
  if (!title) throw new Error(`Guide ${slug} must start with a "# Title" line.`);
  const body = rest.join("\n");
  const summary = body.split(/\n\s*\n/).map((block) => block.trim()).find((block) => block && !block.startsWith("#"));
  return { slug, title, summary: inline(summary ?? ""), html: renderMarkdown(body) };
}

const escape = (text: string) =>
  text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");

/** **bold**, `code`, [text](link) and >!spoiler!< in escaped text. */
export function inline(text: string) {
  return escape(text.replace(/\s*\n\s*/g, " "))
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, '<a href="$2">$1</a>')
    .replace(/&gt;!(.+?)!&lt;/g,
      '<label class="spoiler"><input type="checkbox" aria-label="Show the spoiler"><span>$1</span></label>');
}

/** A table's row: "| one | two |". */
const cells = (line: string, tag: "th" | "td") =>
  `<tr>${line.slice(1, -1).split("|").map((cell) => `<${tag}>${inline(cell.trim())}</${tag}>`).join("")}</tr>`;

/** The blocks of a text without boxes (renderMarkdown). */
function renderBlocks(text: string) {
  const out: string[] = [];
  for (const block of text.split(/\n\s*\n/).map((b) => b.trim()).filter(Boolean)) {
    const heading = /^(#{2,3}) (.+)$/.exec(block);
    const picture = /^!\[(.+)\]\((\S+)\)$/s.exec(block);
    if (heading) out.push(`<h${heading[1].length}>${inline(heading[2])}</h${heading[1].length}>`);
    else if (block.startsWith("- ")) {
      const items = block.split(/\n(?=- )/).map((item) => `<li>${inline(item.slice(2))}</li>`);
      out.push(`<ul>${items.join("")}</ul>`);
    } else if (block.startsWith("1. ")) {
      const items = block.split(/\n(?=\d+\. )/).map((item) => `<li>${inline(item.replace(/^\d+\. /, ""))}</li>`);
      out.push(`<ol>${items.join("")}</ol>`);
    } else if (block.startsWith("|")) {
      const [head, , ...rows] = block.split("\n");     // the second line only marks the first as the heading
      out.push(`<div class="wide"><table class="data"><thead>${cells(head, "th")}</thead><tbody>${
        rows.map((row) => cells(row, "td")).join("")}</tbody></table></div>`);
    } else if (picture) {
      out.push(`<figure><img src="${picture[2]}" alt="" loading="lazy"><figcaption>${inline(picture[1])}</figcaption>`
        + "</figure>");
    } else out.push(`<p>${inline(block)}</p>`);
  }
  return out.join("\n");
}

/**
 * The guides' and the wiki's Markdown as HTML: "## " and "### " headings, "- " and "1. " lists, tables, pictures
 * (![caption](file), alone in their block), and paragraphs (lines up to a blank one), each with the inline marks above.
 * ":::spoiler <title>" hides everything up to a ":::" line until it's clicked, under a title that says so, and ":::fold <title>" folds it away.
 * Nothing else: the pages are written for it.
 */
export function renderMarkdown(text: string) {
  const out: string[] = [];
  let end = 0;
  for (const box of text.matchAll(/^:::(spoiler|fold) (.+)\n([\s\S]*?)^:::$/gm)) {
    const title = inline(box[2]), inside = renderBlocks(box[3]);
    out.push(renderBlocks(text.slice(end, box.index)), box[1] === "fold"
      ? `<details><summary>${title}</summary>${inside}</details>`
      : `<div class="spoiler-box"><label><input type="checkbox"> Spoiler: ${title}</label><div>${inside}</div></div>`);
    end = box.index + box[0].length;
  }
  return [...out, renderBlocks(text.slice(end))].filter(Boolean).join("\n");
}
