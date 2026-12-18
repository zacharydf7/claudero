import assert from "node:assert/strict";
import { test } from "node:test";
import { lookPieces, type LooksData } from "../src/looks.ts";

// A body whose anchor is 2 right of and 50 above its feet; a head and a headgear anchored 1 right and 40 above theirs.
const DATA: LooksData = {
  body: { F4010: [-10, -60, 2, -50], F4014: [-20, -70, 2, -60], F4080: [-30, -80, 2, -60] },
  head: { F2: [-8, -70, 1, -40] },
  gear: { F1: [-9, -75, 1, -40], F5: [-6, -50, 1, -40] },
};
const LOOK = { sex: "F" as const, hair: 2, hairColor: 3, clothesColor: 4, riding: false, top: 1, middle: 0, bottom: 0 };

test("lookPieces_ShouldMoveTheHeadAndGearOntoTheBodysAnchor_WhenGivenALook", () => {
  assert.deepEqual(lookPieces(DATA, 4010, LOOK), [
    { src: "/img/look/body/F4010_4.png", left: -10, top: -60 },
    { src: "/img/look/head/F2_3.png", left: -7, top: -80 },
    { src: "/img/look/gear/F1.png", left: -8, top: -85 }]);
});

test("lookPieces_ShouldDrawTheLowerHeadgearFirstAndATwoSlotPieceOnce_WhenGivenSeveralHeadgears", () => {
  const pieces = lookPieces(DATA, 4010, { ...LOOK, top: 1, middle: 5, bottom: 5 });
  assert.deepEqual(pieces.slice(2).map((piece) => piece.src), ["/img/look/gear/F5.png", "/img/look/gear/F1.png"]);
});

test("lookPieces_ShouldDrawTheMountedBody_WhenGivenARidingLordKnight", () => {
  assert.deepEqual(lookPieces(DATA, 4008, { ...LOOK, riding: true })[0],
    { src: "/img/look/body/F4014_4.png", left: -20, top: -70 });
});

test("lookPieces_ShouldDrawTheDragon_WhenGivenARidingRuneKnight", () => {
  assert.deepEqual(lookPieces(DATA, 4054, { ...LOOK, riding: true })[0],
    { src: "/img/look/body/F4080_4.png", left: -30, top: -80 });
});

test("lookPieces_ShouldLeaveOutWhatHasNoPicture_WhenGivenAnUnknownHeadgearOrClass", () => {
  assert.equal(lookPieces(DATA, 4010, { ...LOOK, top: 999 }).length, 2);
  assert.deepEqual(lookPieces(DATA, 4011, LOOK), []);
});
