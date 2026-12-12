import { readFile } from "node:fs/promises";
import { join } from "node:path";

export type Release = { date: Date; subject: string };
export type Roadmap = { inProgress: string[]; next: string[] };
export type Updates = { released: Release[]; roadmap: Roadmap };
export type ReadUpdates = () => Promise<Updates>;

/** Parses released.tsv, one `<ISO date>\t<subject>` line per deployed commit, skipping lines that don't fit. */
export function parseReleased(text: string): Release[] {
  return text.split(/\r?\n/).flatMap((line) => {
    const tab = line.indexOf("\t");
    const date = new Date(line.slice(0, tab));
    return tab > 0 && !Number.isNaN(date.getTime()) ? [{ date, subject: line.slice(tab + 1) }] : [];
  });
}

/**
 * Parses ROADMAP.md: the `- ` items under its "## In progress" and "## Next" headings. An indented line continues the
 * item above it.
 */
export function parseRoadmap(markdown: string): Roadmap {
  const roadmap: Roadmap = { inProgress: [], next: [] };
  let section: string[] | null = null;
  for (const line of markdown.split(/\r?\n/)) {
    if (line.startsWith("## ")) {
      const heading = line.slice(3).trim();
      section = heading === "In progress" ? roadmap.inProgress : heading === "Next" ? roadmap.next : null;
    } else if (section && line.startsWith("- ")) {
      section.push(line.slice(2).trim());
    } else if (section?.length && /^\s+\S/.test(line)) {
      section[section.length - 1] += ` ${line.trim()}`;
    }
  }
  return roadmap;
}

/** Splits text around "#43" style references: even indexes hold text, odd indexes the referenced item numbers. */
export function splitIssueReferences(text: string): (string | number)[] {
  return text.split(/#(\d+)\b/).map((part, index) => (index % 2 ? Number(part) : part));
}

/**
 * Returns a reader that reads released.tsv and ROADMAP.md (written by deploy/update.sh) fresh on each call; a missing
 * file reads as empty.
 */
export function updatesReader(directory: string): ReadUpdates {
  const read = async (name: string) => {
    try {
      return await readFile(join(directory, name), "utf8");
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code === "ENOENT") return "";
      throw error;
    }
  };
  return async () => {
    const [released, roadmap] = await Promise.all([read("released.tsv"), read("ROADMAP.md")]);
    return { released: parseReleased(released), roadmap: parseRoadmap(roadmap) };
  };
}
