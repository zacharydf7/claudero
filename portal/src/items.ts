import { readFileSync } from "node:fs";

/**
 * A row of an item's "Used for" or "Obtained from" table: the NPC or system (`how`) and where it is, and as it
 * applies the quest, set or job (`name`), the other item (what this one makes, or what it's made from), how many of
 * this item, what else it takes, and a note.
 */
export type ItemRow = {
  how: string;
  where: string;
  name?: string;
  item?: number;
  amount?: number;
  /** [item, amount] for each other item it takes. */
  cost?: [number, number][];
  zeny?: number;
  /** Marks, the Cash Shop's currency. */
  marks?: number;
  note?: string;
};

/** Each item's rows, by item ID: what asks for it, and where it comes from besides monsters' drop lists. */
export type ItemUses = {
  uses: Record<string, ItemRow[]>;
  sources: Record<string, ItemRow[]>;
};

/** items.json, written by deploy/items/build.py. */
export function loadItemUses(): ItemUses {
  return JSON.parse(readFileSync(new URL("./items.json", import.meta.url), "utf8"));
}
