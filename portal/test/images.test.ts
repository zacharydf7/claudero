import assert from "node:assert/strict";
import { test } from "node:test";
import { imageType, MAX_IMAGE_BYTES, MAX_IMAGES, parseImages } from "../src/images.ts";

const PNG = Uint8Array.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a, 0, 0, 0, 0]);
const bytes = (text: string) => Uint8Array.from(text, (char) => char.charCodeAt(0));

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

test("parseImages_ShouldTypeImagesByTheirBytes_WhenGivenFiles", async () => {
  const images = await parseImages([new File([PNG], "shot.jpg", { type: "image/jpeg" }), "not a file"]);
  assert.deepEqual(images, [{ name: "shot.jpg", contentType: "image/png", data: PNG }]);
});

test("parseImages_ShouldReturnNoImages_WhenGivenEmptyFileInput", async () => {
  assert.deepEqual(await parseImages(new File([], "")), []);
  assert.deepEqual(await parseImages(undefined), []);
});

test("parseImages_ShouldReturnError_WhenGivenNonImageTooManyOrTooLarge", async () => {
  assert.match((await parseImages(new File(["<svg>"], "x.svg")) as { error: string }).error, /x\.svg isn't/);
  const many = Array.from({ length: MAX_IMAGES + 1 }, () => new File([PNG], "a.png"));
  assert.ok("error" in await parseImages(many));
  const large = new Uint8Array(MAX_IMAGE_BYTES + 1);
  large.set(PNG);
  assert.match((await parseImages(new File([large], "big.png")) as { error: string }).error, /big\.png is over 5 MB/);
});
