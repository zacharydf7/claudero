import assert from "node:assert/strict";
import { test } from "node:test";
import { DOCX, fileType, imageType, MAX_FILE_BYTES, MAX_FILES, parseFiles, PDF, TEXT } from "../src/files.ts";

const PNG = Uint8Array.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a, 0, 0, 0, 0]);
const bytes = (text: string) => Uint8Array.from(text, (char) => char.charCodeAt(0));
const DOCX_BYTES = bytes("PK\x03\x04....[Content_Types].xml....word/document.xml....");

test("imageType_ShouldNameTheFormat_WhenGivenImageSignatures", () => {
  assert.equal(imageType(PNG), "image/png");
  assert.equal(imageType(Uint8Array.from([0xff, 0xd8, 0xff, 0xe0])), "image/jpeg");
  assert.equal(imageType(bytes("GIF89a....")), "image/gif");
  assert.equal(imageType(bytes("RIFF....WEBPVP8 ")), "image/webp");
});

test("imageType_ShouldReturnNull_WhenGivenOtherFiles", () => {
  assert.equal(imageType(bytes("<svg xmlns=")), null);
  assert.equal(imageType(bytes("<html>")), null);
  assert.equal(imageType(new Uint8Array()), null);
});

test("fileType_ShouldNameTheFormat_WhenGivenDocuments", () => {
  assert.equal(fileType("shot.txt", PNG), "image/png");
  assert.equal(fileType("plan.pdf", bytes("%PDF-1.7\n")), PDF);
  assert.equal(fileType("Plan.DOCX", DOCX_BYTES), DOCX);
  assert.equal(fileType("notes.txt", new TextEncoder().encode("Café menu: ✓")), TEXT);
  assert.equal(fileType("notes.md", bytes("# Plan\n")), TEXT);
});

test("fileType_ShouldReturnNull_WhenGivenUnsupportedOrDisguisedFiles", () => {
  assert.equal(fileType("page.html", bytes("<html>")), null);
  assert.equal(fileType("notes", bytes("plain words")), null);
  assert.equal(fileType("archive.docx", bytes("PK\x03\x04....other.xml")), null);
  assert.equal(fileType("plan.zip", DOCX_BYTES), null);
  assert.equal(fileType("run.bat", bytes("%PDF-1.7\n@echo off")), null);
  assert.equal(fileType("binary.txt", Uint8Array.from([0x41, 0, 0x42])), null);
  assert.equal(fileType("latin1.txt", Uint8Array.from([0x43, 0x61, 0x66, 0xe9])), null);
});

test("parseFiles_ShouldTypeFilesByTheirBytes_WhenGivenFiles", async () => {
  const files = await parseFiles([new File([PNG], "shot.jpg", { type: "image/jpeg" }), "not a file",
    new File([DOCX_BYTES], "plan.docx", { type: "text/plain" })]);
  assert.deepEqual(files, [
    { name: "shot.jpg", contentType: "image/png", data: PNG },
    { name: "plan.docx", contentType: DOCX, data: DOCX_BYTES },
  ]);
});

test("parseFiles_ShouldKeepTheExtension_WhenGivenOverlongName", async () => {
  const files = await parseFiles(new File([DOCX_BYTES], `${"a".repeat(150)}.docx`)) as { name: string }[];
  assert.equal(files[0].name, `${"a".repeat(95)}.docx`);
  const image = await parseFiles(new File([PNG], `a.${"b".repeat(150)}`)) as { name: string }[];
  assert.equal(image[0].name.length, 100);
});

test("parseFiles_ShouldReturnNoFiles_WhenGivenEmptyFileInput", async () => {
  assert.deepEqual(await parseFiles(new File([], "")), []);
  assert.deepEqual(await parseFiles(undefined), []);
});

test("parseFiles_ShouldReturnError_WhenGivenUnsupportedTooManyOrTooLarge", async () => {
  assert.match((await parseFiles(new File(["<svg>"], "x.svg")) as { error: string }).error, /x\.svg isn't/);
  const many = Array.from({ length: MAX_FILES + 1 }, () => new File([PNG], "a.png"));
  assert.ok("error" in await parseFiles(many));
  const large = new Uint8Array(MAX_FILE_BYTES + 1);
  large.set(PNG);
  assert.match((await parseFiles(new File([large], "big.png")) as { error: string }).error, /big\.png is over 5 MB/);
});
