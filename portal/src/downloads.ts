import { readdir, stat } from "node:fs/promises";
import { join } from "node:path";

export type DownloadFile = { name: string; size: number; modifiedAt: Date };
export type ListDownloads = () => Promise<DownloadFile[]>;

/**
 * Lists the files Caddy serves under /downloads/. Hidden files and *.part uploads still in progress are skipped,
 * and a missing folder just means nothing has been published yet.
 */
export function directoryListing(directory: string): ListDownloads {
  return async () => {
    let entries;
    try {
      entries = await readdir(directory, { withFileTypes: true });
    } catch (error) {
      if ((error as NodeJS.ErrnoException).code === "ENOENT") return [];
      throw error;
    }
    const files = entries.filter((entry) => entry.isFile() && !entry.name.startsWith(".") && !entry.name.endsWith(".part"));
    const listed = await Promise.all(files.map(async (entry) => {
      const info = await stat(join(directory, entry.name));
      return { name: entry.name, size: info.size, modifiedAt: info.mtime };
    }));
    return listed.sort((a, b) => a.name.localeCompare(b.name));
  };
}

export function formatSize(bytes: number): string {
  if (bytes >= 1024 ** 3) return `${(bytes / 1024 ** 3).toFixed(1)} GB`;
  if (bytes >= 1024 ** 2) return `${(bytes / 1024 ** 2).toFixed(1)} MB`;
  return `${Math.max(1, Math.round(bytes / 1024))} KB`;
}
