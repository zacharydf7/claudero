import { readFileSync } from "node:fs";
import type { CharacterLook } from "./store.ts";

/** Where each piece of a character's look sits, written by deploy/looks/build.py with the pictures it serves under
 * /img/look/: by kind, then by sex (M or F) and class, hairstyle or headgear view, [left, top, anchor x, anchor y],
 * the picture's edges measured from the character's feet. A body or head has a picture in each color. */
export interface LooksData {
  body: Record<string, [number, number, number, number]>;
  head: Record<string, [number, number, number, number]>;
  gear: Record<string, [number, number, number, number]>;
}

/** A picture of a character's look, placed from its feet. */
export interface LookPiece {
  src: string;
  left: number;
  top: number;
}

export function loadLooks(): LooksData {
  return JSON.parse(readFileSync(new URL("./looks.json", import.meta.url), "utf8"));
}

/** The class each class rides a Peco Peco as, which has its own body. */
const RIDING: Record<number, number> = { 7: 13, 14: 21, 4008: 4014, 4015: 4022, 4030: 4036, 4037: 4044 };

/** A character's pictures, bottom first: its body, then its head and its headgear, each moved by the difference of
 * its anchor and the body's to sit where the game draws it. None if the client has no body for its class and sex. */
export function lookPieces(data: LooksData, classId: number, look: CharacterLook): LookPiece[] {
  const shown = look.riding ? RIDING[classId] ?? classId : classId;
  const body = data.body[`${look.sex}${shown}`];
  if (!body) return [];
  const [, , anchorX, anchorY] = body;
  const placed = (kind: "head" | "gear", key: string, file = key) => {
    const piece = data[kind][key];
    return piece ? [{ src: `/img/look/${kind}/${file}.png`, left: piece[0] + anchorX - piece[2],
      top: piece[1] + anchorY - piece[3] }] : [];
  };
  return [{ src: `/img/look/body/${look.sex}${shown}_${look.clothesColor}.png`, left: body[0], top: body[1] },
    ...placed("head", `${look.sex}${look.hair}`, `${look.sex}${look.hair}_${look.hairColor}`),
    // The game draws the lower headgear first and the upper last; a piece worn in two slots shows once.
    ...[...new Set([look.bottom, look.middle, look.top])].filter((view) => view)
      .flatMap((view) => placed("gear", `${look.sex}${view}`))];
}
