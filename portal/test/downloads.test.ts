import assert from "node:assert/strict";
import { mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { directoryListing, formatSize } from "../src/downloads.ts";

test("directoryListing_ShouldSkipHiddenAndPartialUploads_WhenListingFolder", async () => {
  const directory = await mkdtemp(join(tmpdir(), "downloads-"));
  try {
    await writeFile(join(directory, "client.zip"), "zip");
    await writeFile(join(directory, "Launcher.exe"), "exe");
    await writeFile(join(directory, "client.zip.part"), "uploading");
    await writeFile(join(directory, ".hidden"), "x");
    const files = await directoryListing(directory)();
    assert.deepEqual(files.map((file) => [file.name, file.size]), [["client.zip", 3], ["Launcher.exe", 3]]);
  } finally {
    await rm(directory, { recursive: true });
  }
});

test("directoryListing_ShouldReturnNothing_WhenFolderDoesNotExist", async () => {
  assert.deepEqual(await directoryListing(join(tmpdir(), "no-such-downloads-folder"))(), []);
});

test("formatSize_ShouldPickReadableUnit_WhenGivenBytes", () => {
  assert.equal(formatSize(4.6 * 1024 ** 3), "4.6 GB");
  assert.equal(formatSize(12 * 1024 ** 2), "12.0 MB");
  assert.equal(formatSize(300), "1 KB");
});
