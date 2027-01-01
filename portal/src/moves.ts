// Moving items between an account's storages, bags and carts, from the Storage page (#341), and the locks that keep some
// of them out of a big move. The game makes the moves (npc/custom/moves.txt): the site works out what goes where and
// whether it fits, and shows what waits and how the others went. A sale is a move too (selling.ts).

import type { Database } from "./database.ts";
import { GARDEN_CHEST, lockerDefaultName } from "./lockers.ts";
import { restockable } from "./restock.ts";
import type { AccountCharacter, ItemLock, ItemMove, ItemStack, MoveLine, NewLine, NewMove } from "./store.ts";
import type { Held, Place } from "./storage.ts";

/** How many finished moves the Storage page and the page with all of them show. */
export const LATEST_MOVES = 3;
export const PAST_MOVES = 50;

/** A bag's and a cart's number among the game's places, where a storage has its ID, and the hidden storage for what's
 * sold. */
const BAG = -2, CART = -1;
export const SOLD = 15;
export const placeNumber = ({ kind, id }: Place) => (kind === "bag" ? BAG : kind === "cart" ? CART : Number(id));

/** A stack's name in the page's forms and addresses: its place's id and its row in that place's table. */
export const stackName = ({ place, stack }: Held) => `${place.id}.${stack.rowId}`;

/** What a lock on just one copy names it by: its unique ID, which it keeps when it changes, or without one all that sets
 * it apart. */
export const copyName = ({ uniqueId, key }: ItemStack) => (uniqueId !== "0" ? `#${uniqueId}` : key ?? "");

/** Whether what the account set for an item, on every copy or just one, is on a stack of the item `original`. */
export const isOn = ({ itemId, copy }: ItemLock, original: number, stack: ItemStack) =>
  itemId === original && (!copy || copy === copyName(stack));

/** What's locked, for a stack of the item `original`: every copy of it, just this one, or neither. */
export function lockOf(locks: ItemLock[], original: number, stack: ItemStack): Held["locked"] {
  const copies = locks.filter(({ itemId }) => itemId === original).map(({ copy }) => copy);
  return copies.includes("") ? "every" : copies.includes(copyName(stack)) ? "this" : "";
}

/** Whether a waiting move takes a stack from its place. */
export const isMoving = (waiting: ItemMove[], place: Place, stack: ItemStack) => waiting.some(({ charId, lines }) =>
  (place.charId === null || place.charId === charId)
    && lines.some((line) => line.moved === null && line.from === placeNumber(place) && line.stack === stack.key));

/** Whether a stack can go somewhere else: not while it's worn, a favorite or already on its way. */
export const canMove = ({ stack, moving }: Held) => !stack.equip && !stack.favorite && !moving;

/** Whether a storage takes a stack at all, as storage_additem (src/map/storage.cpp) has it. */
export const canStore = ({ item, stack }: Held) => !item?.noStorage && (stack.bound ?? 0) <= 1;

/** A stack somebody picked and how many of it to move. */
export interface Picked { one: Held; amount: number }

/** Whether a stack joins another of its kind in a place instead of taking a slot, given the keys of what's `there`. */
export const joinsAnother = (db: Database, stack: ItemStack, there: { has(key?: string): boolean }) =>
  restockable(db, stack.itemId) && !stack.rental && there.has(stack.key);

/** What a move takes: the moves for the game, one for each character whose bag or cart it's about, and how many free
 * slots its stacks need, of how many. */
export interface MovePlan { moves: NewMove[]; needs: number; free: number }

/** How the picked stacks would go to `target`, or why they can't. A stack that's there already is left out, and one that
 * joins another of its kind there needs no slot. With `fitting`, only as many as fit go. */
export function planMove(db: Database, picked: Picked[], target: Place, fitting: boolean): MovePlan | string {
  if (target.id === String(GARDEN_CHEST)) return "Only your garden's harvests go into the Garden Chest.";
  const going = picked.filter(({ one }) => one.place.id !== target.id);
  if (!going.length) {
    return picked.length ? `Those are in ${target.name} already.` : "First tick the items you want to move.";
  }
  const far = going.find(({ one: { place } }) => place.charId && target.charId && place.charId !== target.charId);
  if (far) {
    return `Items can't go straight from ${far.one.place.name} to ${target.name}. Move them to storage or a locker `
      + "first.";
  }
  const free = Math.max(0, target.slots - target.used), there = new Set(target.items.map(({ key }) => key));
  const byCharacter = new Map<number, NewLine[]>();
  let needs = 0;
  for (const { one: { place, stack }, amount } of going) {
    const joins = joinsAnother(db, stack, there);
    if (!joins) needs++;
    if (!joins && needs > free && fitting) continue;
    there.add(stack.key);
    const charId = place.charId ?? target.charId ?? 0, lines = byCharacter.get(charId) ?? [];
    lines.push({ line: lines.length, from: placeNumber(place), to: placeNumber(target), stack: stack.key!, amount });
    byCharacter.set(charId, lines);
  }
  return { moves: [...byCharacter].map(([charId, lines]) => ({ charId, undoes: 0, bank: false, lines })), needs, free };
}

/** Whether a move is a sale, or buys something back. */
export const isSale = ({ lines }: ItemMove) => lines.some(({ to }) => to === SOLD);
export const isBuyback = ({ lines }: ItemMove) => lines.some(({ from }) => from === SOLD);

/** The move that takes a finished one back: whatever it moved goes where it came from, except into the Garden Chest,
 * which only the garden fills. Null when nothing can, and for a sale or a buyback. */
export function undoOf(move: ItemMove): NewMove | null {
  if (isSale(move) || isBuyback(move)) return null;
  const back = move.lines.filter(({ moved, from }) => moved && from !== GARDEN_CHEST)
    .map(({ line, from, to, stack, moved }) => ({ line, from: to, to: from, stack, amount: moved! }));
  return back.length ? { charId: move.charId, undoes: move.id, bank: false, lines: back } : null;
}

/** Whether one of the account's `moves` takes a move back: one that still waits, or that moved something. */
export const isUndone = ({ id }: ItemMove, moves: ItemMove[]) => moves.some(({ undoes, doneAt, lines }) =>
  undoes === id && (!doneAt || lines.some(({ moved }) => moved)));

/** Whether a waiting move has somebody to make it: its own character or, for a move between storages, any of them. */
const isOnline = ({ charId }: ItemMove, characters: AccountCharacter[]) =>
  characters.some((ch) => ch.online && (!charId || ch.charId === charId));

/** Whether the game is making a waiting move now or in a moment, so it can't be taken back anymore. */
export const isBeingMade = (move: ItemMove, characters: AccountCharacter[]) =>
  !move.doneAt && isOnline(move, characters) && !move.waits;

/** What a waiting move is waiting for. */
export function waitsFor(move: ItemMove, characters: AccountCharacter[]) {
  const name = characters.find(({ charId }) => charId === move.charId)?.name;
  if (!isOnline(move, characters)) {
    return `Waiting for ${move.charId ? name ?? "that character" : "one of your characters"} to log in.`;
  }
  return ["Sent: the game does this in a few seconds.", `Waiting for ${name} to be in a town or camp.`,
    "Waiting for you to close the storage, trade or shop window in the game.",
    "Waiting for a locker to load. The game keeps trying.",
    "Waiting for you to finish the conversation you have open in the game."][move.waits];
}

/** Why a stack of a finished move stayed, by the game's reason: an e_storage_move (deploy/test_moves.py compares them) or
 * what npc/custom/moves.txt adds for zeny. */
const REASONS = ["", "wasn't there anymore, or had been changed, equipped or made a favorite", "can't go there",
  "didn't fit", "was too heavy", "couldn't move because the character had no cart equipped",
  "would have brought in more zeny than there's room for", "cost more zeny than the character or bank you chose had"];
/** The same for a stack that stayed out of a sale, where it reads differently. */
const SALE_REASONS: Record<number, string> = { 2: "can't be sold from here",
  3: "didn't fit, because the space for what you can buy back is full" };

/** How a line of a finished move went, or "" when all of it moved. */
export const lineResult = ({ to, moved, amount, reason }: MoveLine) => (moved === amount ? ""
  : moved ? `only went through in part, since just ${moved.toLocaleString("en-US")} ${moved === 1 ? "was" : "were"} left`
    : (to === SOLD && SALE_REASONS[reason]) || REASONS[reason]);

/** A line's stack as text, such as "+7 Knife" or "Red Potion ×50". */
export function lineText(db: Database, { stack, amount }: MoveLine) {
  const [itemId, , refine] = stack.split(":").map(Number);
  return `${refine ? `+${refine} ` : ""}${db.item.get(itemId)?.name ?? `Item ${itemId}`}${
    amount > 1 ? ` ×${amount.toLocaleString("en-US")}` : ""}`;
}

/** A finished or waiting move as text, such as "40 stacks from Kafra storage to Gear Locker" or "Sale: Knife from
 * Gear Locker". */
export function moveText(db: Database, move: ItemMove, places: Place[]) {
  const { charId, lines } = move;
  const name = (number: number) => places.find((place) => placeNumber(place) === number
    && (place.charId === null || place.charId === charId))?.name
    ?? (number === BAG ? "a bag" : number === CART ? "a cart" : lockerDefaultName(number));
  const among = (end: "from" | "to") => {
    const numbers = new Set(lines.map((line) => line[end]));
    return `${end} ${numbers.size === 1 ? name([...numbers][0]) : `${numbers.size} places`}`;
  };
  const what = lines.length === 1 ? lineText(db, lines[0]) : `${lines.length.toLocaleString("en-US")} stacks`;
  return isSale(move) ? `Sale: ${what} ${among("from")}` : isBuyback(move) ? `Buyback: ${what} ${among("to")}`
    : `${what} ${among("from")} ${among("to")}`;
}

/** The zeny a sale brought in or a buyback cost. */
export const moveZeny = ({ lines }: ItemMove) => lines.reduce((sum, { moved, price }) => sum + (moved ?? 0) * price, 0);
