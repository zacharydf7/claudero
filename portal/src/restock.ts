import type { Database, DbItem } from "./database.ts";
import type { ItemUses } from "./items.ts";
import type { ItemStack, RestockEntry } from "./store.ts";

/** The item types that don't stack, which Restock lists leave out, as npc/custom/stash.txt does. */
const UNSTACKABLE = new Set(["Armor", "Weapon", "Petegg", "Petarmor", "ShadowGear"]);
/** The most items a Restock list holds: as many as fit in a bag. */
export const MAX_RESTOCK = 100;
/** The most of one item a Restock list keeps, the size of a full stack in the bag. */
export const MAX_RESTOCK_AMOUNT = 30000;

/** Whether a Restock list can keep the item: one the database knows that stacks. */
export function restockable(database: Database, itemId: number) {
  const item = database.item.get(itemId);
  return !!item && !UNSTACKABLE.has(item.type);
}

/** The stackable items in a bag with how many of each it holds, by item ID: what the game's "Set my Restock list to
 * what I carry" saves. */
export function carriedSupplies(database: Database, inventory: ItemStack[]): RestockEntry[] {
  const amounts = new Map<number, number>();
  for (const stack of inventory) {
    if (restockable(database, stack.itemId)) amounts.set(stack.itemId, (amounts.get(stack.itemId) ?? 0) + stack.amount);
  }
  return [...amounts].sort(([a], [b]) => a - b)
    .map(([itemId, amount]) => ({ itemId, amount: Math.min(amount, MAX_RESTOCK_AMOUNT) }));
}

/** The shops Restock buys from, as $@RestockShop in npc/custom/stash.txt lists their stock. */
const RESTOCK_SHOPS = new Set(["Tool Dealer", "Alchemy Supplier"]);

/** An item Restock buys from the Tool Dealer or the Alchemy Supplier, and its price there. */
export type RestockPurchase = { item: DbItem; price: number };

/** The items on a Restock list that Restock buys from the Tool Dealer or the Alchemy Supplier when storage lacks
 * them, each with that shop's price (its Shop row in items.json). */
export function restockPurchases(database: Database, uses: ItemUses, list: RestockEntry[]): RestockPurchase[] {
  return list.flatMap((entry) => {
    const price = uses.sources[entry.itemId]
      ?.find((row) => row.how === "Shop" && RESTOCK_SHOPS.has(row.name ?? ""))?.zeny;
    const item = database.item.get(entry.itemId);
    return item && price ? [{ item, price }] : [];
  });
}

/** The bits of LOCKER_KINDS that items that stack can have: Cards, Supplies, and Materials and loot. */
export const RESTOCK_KINDS = 0b111;
/** The types of the items that stack which F_LockerKind (npc/custom/lockers.txt) calls Supplies. */
const SUPPLY_TYPES = new Set(["Healing", "Usable", "Delayconsume", "Cash", "Ammo"]);

/** The stacks Restock can take from, as F_Restock (npc/custom/stash.txt) does: Kafra storage, and in each of
 * `lockers` the items that stack of the kinds its rules take. */
export function restockSources(database: Database, storage: ItemStack[],
  lockers: { kinds: number; stored: ItemStack[] }[]) {
  const kind = (type: string | undefined) => (type === "Card" ? 0 : SUPPLY_TYPES.has(type ?? "") ? 1 : 2);
  return [...storage, ...lockers.flatMap((locker) => locker.stored.filter((stack) => restockable(database, stack.itemId)
    && locker.kinds & (1 << kind(database.item.get(stack.itemId)?.type))))];
}

/** The items the Restock card offers to add: the stackable ones in the bag or in `storage`, the stacks Restock can take
 * from, that aren't on the list yet, by name. */
export function restockChoices(database: Database, list: RestockEntry[], inventory: ItemStack[],
  storage: ItemStack[]) {
  const listed = new Set(list.map((entry) => entry.itemId));
  const ids = new Set([...inventory, ...storage].map((stack) => stack.itemId)
    .filter((id) => !listed.has(id) && restockable(database, id)));
  return [...ids].map((id) => database.item.get(id)!).sort((a, b) => a.name.localeCompare(b.name));
}

/** A Restock list as "<item ID>:<amount>,...", which the copy's confirm page sends back so the copy saves only the
 * list it showed. */
export const restockShown = (list: RestockEntry[]) => list.map((entry) => `${entry.itemId}:${entry.amount}`).join(",");

const AMOUNT_ERROR = `Amounts are whole numbers from 1 to ${MAX_RESTOCK_AMOUNT.toLocaleString("en-US")}.`;

const amountOf = (value: unknown) => (typeof value === "string" && /^\d+$/.test(value) ? Number(value) : null);

/**
 * The Restock list after one of the Restock card's forms, or why it can't change. `form.do` picks the form: "save"
 * sets each listed item to its amount-<item ID> field, taking off those set to 0; "add" puts `form.item` on the list
 * at `form.amount`, or changes its amount if it's there; "copy" replaces the list with the bag's stackable items.
 */
export function restockChange(database: Database, list: RestockEntry[], inventory: ItemStack[], name: string,
  form: Record<string, unknown>): RestockEntry[] | string {
  if (form.do === "save") {
    const amounts = list.map((entry) => ({ itemId: entry.itemId, amount: amountOf(form[`amount-${entry.itemId}`]) }));
    if (amounts.some((entry) => entry.amount === null || entry.amount > MAX_RESTOCK_AMOUNT)) {
      return `Amounts are whole numbers from 0 to ${MAX_RESTOCK_AMOUNT.toLocaleString("en-US")}. Set one to 0 to take `
        + "it off the list.";
    }
    return amounts.filter((entry) => entry.amount) as RestockEntry[];
  }
  if (form.do === "add") {
    const itemId = amountOf(form.item);
    const amount = amountOf(form.amount);
    if (itemId === null || !restockable(database, itemId)) return "Only items that stack can go on a Restock list.";
    if (!amount || amount > MAX_RESTOCK_AMOUNT) return AMOUNT_ERROR;
    const others = list.filter((entry) => entry.itemId !== itemId);
    if (others.length >= MAX_RESTOCK) return `A Restock list holds at most ${MAX_RESTOCK} items.`;
    return [...others, { itemId, amount }].sort((a, b) => a.itemId - b.itemId);
  }
  if (form.do === "copy") {
    const carried = carriedSupplies(database, inventory);
    return carried.length ? carried : `${name} isn't carrying anything that stacks.`;
  }
  return "That change isn't valid. Reload the page and try again.";
}
