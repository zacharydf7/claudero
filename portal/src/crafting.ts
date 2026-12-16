import { readFileSync } from "node:fs";
import { slotCards } from "./accountViews.ts";
import type { Database, DbItem } from "./database.ts";
import type { AccountCharacter, ItemHolding, ItemStack } from "./store.ts";

/** A family of bonuses as bonuses.txt adds it. */
export interface AffixFamily {
  name: string;
  options: number[];
  /** Its weight in each of the 11 pools (POOLS); 0 leaves it out of that pool. */
  weights: number[];
  /** Its drop range at each tier: low and high for tier 1, then tier 2, 3 and 4. */
  ranges: number[];
  /** An item rolls at most one of its options. */
  exclusive: boolean;
  /** The skill power family: each option rolls only for its class line. */
  skill: boolean;
}

/** What deploy/crafting/build.py reads from the crafting scripts. */
export interface CraftingData {
  materials: { shards: number[]; dust: number; essences: number[]; stones: number[]; seal: number };
  families: AffixFamily[];
  /** The shop prices from which a base item is tier 2, 3 and 4 (F_ItemTier). */
  tierPrices: number[];
  /** Each catalyst item with its group's options. */
  catalysts: [number, number[]][];
  /** The offering of zeny: its options and its price at tiers 1 to 4. */
  offering: { options: number[]; prices: number[] };
  /** The bonus lock's price at tiers 1 to 4, doubled for each lock already on the item (F_LockPrice). */
  lockPrices: number[];
  /** By target level 0 to 10: the chance, the Tempering Stone (an index into materials.stones) and how many a try
   * takes. Each try costs `fee` times the square of the target level; up to `safe` it always works. */
  refine: {
    chance: number[]; stoneTier: number[]; stoneCount: number[]; fee: number; safe: number;
    /** What refine levels 0 to 10 add, in hundredths: armor's DEF, and by weapon level 1 to 4 a weapon's ATK and the
     * most a hit adds on top of it past refine.yml's safe level for that weapon level. */
    bonus: { armor: number[]; weapon: number[][]; weaponRandom: number[][] };
    /** The [first, last] item IDs whose bonuses each refine level raises by 10% (the uniques and mythics). */
    scales: [number, number][];
    /** The rolled options whose amount that raises, and by item ID the amounts in a unique's or mythic's own bonuses
     * that it raises (script_refine_scaled), none of which a bonus it doesn't raise also gives. */
    options: number[];
    amounts: Record<string, number[]>;
  };
  /** The [first, last] item IDs whose power is set (uniques, set items, fused items, mythics and Waystones). */
  fixedPower: [number, number][];
  /** The [first, last] option IDs of the corruptions, which a Corruption Shard writes. */
  corruptions: [number, number];
  /** The [first, last] IDs of the uniques, whose bonuses a Radiant Shard rerolls within their ranges. */
  uniques: [number, number];
  /** Each unique's rolled bonuses as [option, top of its range], in slot order, keyed by the unique's ID. */
  uniqueRolls: Record<string, [number, number][]>;
  /** The items a Socket Shard gives another card slot. */
  socketable: number[];
  /** [copy, original] for each item copied from another, such as a unique with more card slots. */
  originals: [number, number][];
  /** [shard, price in Shard Dust] for each shard the Artisan trades dust for. */
  dustPrices: [number, number][];
  /** The Shard Exchange's line, each shard trading up to the next, and how many of one make one of the next. */
  tradeUp: { line: number[]; cost: number };
  /** The most shards one trade on the portal asks for (F_WebTradeMost). */
  tradeMost: number;
  /** The Card Fuser's recipes, and its fee per card (times the base level squared) and chances for pulling cards. */
  fusion: { recipes: FusionRecipe[]; extractRate: number; safeFactor: number; crumble: number; break: number };
  /** The items the Salvager takes: the loot's gear bases and charms, and its Masterworks, which give twice the dust. */
  salvage: { bases: number[]; masterworks: number[] };
}

/** A fusion recipe (fusion.txt): a plain item of its family with its cards in order becomes its fused item. */
export interface FusionRecipe {
  item: number;
  armor: boolean;
  /** The weapon types, or the places armor is worn, it takes, as the item database names them. */
  family: string[];
  /** The family as the Card Fuser words it, such as "dagger" or "piece of body armor". */
  familyName: string;
  /** The cards in the first three slots, in order; 0 for none. */
  cards: number[];
}

export function loadCrafting(): CraftingData {
  return JSON.parse(readFileSync(new URL("./crafting.json", import.meta.url), "utf8"));
}

/** A worn item as the Artisan sees it. */
export interface GearReview {
  /** Its power is set (F_FixedPower), so most shards won't take to it. */
  fixed: boolean;
  /** It's a unique, or a copy of one. */
  unique: boolean;
  /** The item's tier from its original's shop price; null when its power is set. */
  tier: number | null;
  /** Its bonuses, each with the best value shards give at its tier (null when that isn't known or it has none). */
  bonuses: { option: number; value: number; best: number | null }[];
  /** The percentage its refine scales its bonuses by (refineScale), 0 when it doesn't. */
  scale: number;
  /** The corruption's [option, value], when it has one. */
  corruption: [number, number] | null;
  canSocket: boolean;
}

const within = (id: number, [first, last]: [number, number]) => id >= first && id <= last;

/** The item a copy was made from, such as a unique with more card slots (originalitem); else the item itself. */
const originalOf = (data: CraftingData, id: number) => data.originals.find(([copy]) => copy === id)?.[1] ?? id;

/** An item's tier from its shop price (F_ItemTier). */
const itemTier = (data: CraftingData, db: Database, id: number) =>
  1 + data.tierPrices.filter((price) => (db.item.get(id)?.buy ?? 0) >= price).length;

/** A worn item's tier, bonuses, corruption and card slots, as the Artisan's menus read them (crafting.txt). */
export function reviewGear(data: CraftingData, db: Database, stack: ItemStack): GearReview {
  const original = originalOf(data, stack.itemId);
  const fixed = data.fixedPower.some((range) => within(original, range));
  const tier = fixed ? null : itemTier(data, db, original);
  const corruption = stack.options.find(([option]) => within(option, data.corruptions)) ?? null;
  const bonuses = stack.options.filter(([option]) => !within(option, data.corruptions)).map(([option, value]) => {
    const family = data.families.find((f) => f.options.includes(option));
    const best = tier && family && dropRange(family, tier)[1] ? craftedRange(family, tier)[1] : null;
    return { option, value, best };
  });
  return { fixed, unique: within(original, data.uniques), tier, bonuses, corruption,
    scale: refineScale(data, stack.itemId, stack.refine), canSocket: data.socketable.includes(stack.itemId) };
}

/** The percentage refining to +`level` scales an item's bonuses by, 100 and 10 more a level on a unique or mythic
 * (pc_refine_scale); 0 at +0 or on other gear. */
export function refineScale(data: CraftingData, itemId: number, level: number) {
  return level && data.refine.scales.some((range) => within(originalOf(data, itemId), range)) ? 100 + 10 * level : 0;
}

/** An amount scaled by `scale` percent and rounded half away from zero, as script_refine_scaled does. */
export const scaleAmount = (value: number, scale: number) =>
  Math.trunc((value * scale + (value < 0 ? -50 : 50)) / 100);

/** A rolled option's value on an item whose refine scales its bonuses by `scale` percent (refineScale). */
export const refinedOption = (data: CraftingData, scale: number, option: number, value: number) =>
  scale && data.refine.options.includes(option) ? scaleAmount(value, scale) : value;

/** A signed amount in an effect's text, such as "+80%", not part of a longer number like "-2.1" or "+20,000". */
const AMOUNT = /([+-])(\d+)(?!\d|[.,]\d)(%?)/g;

/** One piece of an effect's text: plain text, or an amount refining raises, with its refined value and the gain. */
export type EffectPart = string | { amount: number; gain: number; percent: boolean };

/**
 * An item's own effects: its description's bonus lines, less the rolled bonuses (those with a range). On an item
 * whose refine scales its bonuses by `scale` percent, each amount its script's bonuses give that refining raises
 * (data.refine.amounts) comes with its refined value. Amounts only words give ("Immune"), amounts worked out as you
 * play, and kill effects' buffs, which refining doesn't raise, stay as written.
 */
export function ownEffects(data: CraftingData, item: DbItem, scale: number): EffectPart[][] {
  const raised = scale ? data.refine.amounts[originalOf(data, item.id)] ?? [] : [];
  return item.description.filter((line) => /^\^C47A00/i.test(line) && !line.includes("~")).map((line) => {
    const text = line.replace(/\^[0-9a-f]{6}/gi, "");
    const parts: EffectPart[] = [];
    let at = 0;
    for (const match of text.matchAll(AMOUNT)) {
      const amount = Number(match[1] + match[2]);
      if (!raised.includes(Math.abs(amount))) continue;
      parts.push(text.slice(at, match.index));
      const refined = scaleAmount(amount, scale);
      parts.push({ amount: refined, gain: refined - amount, percent: match[3] === "%" });
      at = match.index + match[0].length;
    }
    parts.push(text.slice(at));
    return parts.filter((part) => part !== "");
  });
}

/**
 * What an item gains from being refined to +`level`, as text: ATK by its weapon level, with the most a hit adds on top
 * past refine.yml's safe level for that weapon level, or DEF, and on a unique or mythic a tenth more of its own
 * bonuses a level, all but proc and autospell chances (script_refine_scaled). Empty at +0 or for an item that can't be
 * refined.
 */
export function refineGain(data: CraftingData, db: Database, itemId: number, level: number) {
  const item = db.item.get(itemId);
  if (!level || !item?.refineable) return "";
  const { armor, weapon, weaponRandom } = data.refine.bonus;
  const gains = [];
  if (item.type === "Weapon") {
    const random = weaponRandom[item.weaponLevel! - 1][level] / 100;
    gains.push(`+${weapon[item.weaponLevel! - 1][level] / 100} ATK${random ? ` (up to ${random} more a hit)` : ""}`);
  } else gains.push(`+${armor[level] / 100} DEF`);
  if (refineScale(data, itemId, level))
    gains.push(`+${level * 10}% to its own bonuses (proc and autospell chances stay the same)`);
  return gains.join(", ");
}

/** Whether a web request's kind is a shard trade. */
export const isTrade = (kind: string): kind is "ShardBuy" | "ShardUp" => kind === "ShardBuy" || kind === "ShardUp";

/** Whether a web request's kind is one the Crafting page sends: a shard trade, a refine, a fusion, a card pull, a
 * salvage or a shard spent on gear. */
export const isCrafting = (kind: string) => isTrade(kind) || kind === "Refine" || kind === "Fuse"
  || kind === "PullCards" || kind === "Salvage" || kind === "SalvageOne" || kind === "Craft";

// The weapon types whose bonuses roll from the ranged and the magic weapons' pools, and the shadow slots in the order
// of the charms' pools (F_AffixPool), as the item database names them.
const RANGED = ["Bow", "Musical", "Whip", "Revolver", "Rifle", "Gatling", "Shotgun", "Grenade"];
const MAGIC = ["Staff", "2hStaff", "Book"];
const SHADOW = ["Shadow_Weapon", "Shadow_Shield", "Shadow_Armor", "Shadow_Shoes", "Shadow_Right_Accessory",
  "Shadow_Left_Accessory"];
const ACCESSORY = ["Right_Accessory", "Left_Accessory", "Both_Accessory"];

/** The pool an item's bonuses roll from, an index into POOLS (F_AffixPool). */
export function affixPool(db: Database, itemId: number) {
  const item = db.item.get(itemId);
  const locations = item?.locations ?? [];
  const shadow = SHADOW.findIndex((place) => locations.includes(place));
  if (item?.type === "ShadowGear" && shadow >= 0) return 5 + shadow;
  if (item?.type !== "Weapon") return locations.some((place) => ACCESSORY.includes(place)) ? 4 : 3;
  return RANGED.includes(item.sub ?? "") ? 1 : MAGIC.includes(item.sub ?? "") ? 2 : 0;
}

/**
 * Whether an item with the options `held` can still roll one of a catalyst group's options (F_GroupPick): one its
 * pool rolls and it doesn't have, of a family it holds none of when the family allows only one.
 */
export function groupOpen(data: CraftingData, pool: number, held: number[], group: number[]) {
  return group.some((option) => {
    const family = data.families.find((f) => f.options.includes(option));
    return !!family && family.weights[pool] > 0 && !held.includes(option)
      && !(family.exclusive && family.options.some((o) => held.includes(o)));
  });
}

/** What the Artificer can do with shards to a worn item that isn't corrupted (crafting.txt). */
export interface CraftChoices {
  /** The shards that work on it now: the Awakening, Growth, Ascension, Turmoil and Radiant Shards F_CraftRule allows
   * when its power isn't set, or a Radiant Shard on a unique that can still raise a bonus (F_RerollUnique); then a
   * Corruption Shard when it has room for one, and a Socket Shard when it can take another card slot. */
  shards: number[];
  /** A bonus lock's price, when it has 2 or more bonuses for a Turmoil or Radiant Shard to leave one alone; else
   * null. */
  lockPrice: number | null;
  /** The catalysts the character has whose group it can still roll, as indexes into the crafting data's catalysts. */
  catalysts: number[];
  /** The offering's price, when it can still roll from the offering's group; else null. */
  offering: number | null;
}

/** How many of an item `character` has in its bag and Kafra storage, as F_Have counts them. */
export const haveIn = (holdings: ItemHolding[], character: AccountCharacter) => (id: number) => holdings
  .filter((h) => h.itemId === id && (h.place === "storage" || (h.place === "inventory"
    && h.character === character.name))).reduce((sum, h) => sum + h.amount, 0);

/** The Artificer's choices for a worn item, with `have` counting a catalyst in the bag and Kafra storage (F_Have). */
export function craftChoices(data: CraftingData, db: Database, stack: ItemStack, have: (id: number) => number):
  CraftChoices | null {
  const review = reviewGear(data, db, stack);
  if (review.corruption) return null;
  const count = stack.options.length;
  const [awakening, growth, ascension, turmoil, radiant, corruption, socket] = data.materials.shards;
  // Corruption takes the fifth option slot, which items made before bonuses were capped at 4 can fill.
  const special = [[corruption, count < 5], [socket, review.canSocket]];
  if (review.fixed) {
    const original = originalOf(data, stack.itemId);
    const rolls = data.uniqueRolls[original] ?? [];
    const raises = rolls.some(([option, top], i) => stack.options[i]?.[0] !== option || stack.options[i][1] < top);
    return { shards: [[radiant, raises], ...special].flatMap(([shard, works]) => (works ? [Number(shard)] : [])),
      lockPrice: null, catalysts: [], offering: null };
  }
  const shards = [[awakening, count === 0], [growth, count === 1], [ascension, count === 2 || count === 3],
    [turmoil, count >= 1], [radiant, count >= 1], ...special]
    .flatMap(([shard, works]) => (works ? [Number(shard)] : []));
  const tier = itemTier(data, db, stack.itemId);
  const pool = affixPool(db, stack.itemId);
  const held = stack.options.map(([option]) => option);
  return {
    shards,
    lockPrice: count >= 2 ? data.lockPrices[tier - 1] * 2 ** Math.min(stack.locks, 10) : null,
    catalysts: data.catalysts.flatMap(([id, group], i) => (have(id) && groupOpen(data, pool, held, group) ? [i] : [])),
    offering: groupOpen(data, pool, held, data.offering.options) ? data.offering.prices[tier - 1] : null,
  };
}

/**
 * The recipe a carried item matches, as F_FuseMatch checks it: an unworn weapon or piece of armor with no bonuses or
 * set power, of the recipe's family, with the recipe's cards in order from its first slot and the rest empty. A foil
 * card counts as its card.
 */
export function fusionRecipe(data: CraftingData, db: Database, stack: ItemStack) {
  const item = db.item.get(stack.itemId);
  const original = originalOf(data, stack.itemId);
  if (!item || stack.equip || (item.type !== "Weapon" && item.type !== "Armor") || stack.options.length
    || stack.cards[3] || data.fixedPower.some((range) => within(original, range))) return null;
  // Both_Accessory is the database's name for both accessory slots.
  const family = item.type === "Weapon" ? [item.sub] : (item.locations ?? [])
    .flatMap((place) => place === "Both_Accessory" ? ["Left_Accessory", "Right_Accessory"] : [place]);
  return data.fusion.recipes.find((recipe) => recipe.armor === (item.type === "Armor")
    && recipe.family.some((name) => family.includes(name)) && recipe.cards.every((card, i) => originalOf(data, stack.cards[i]) === card))
    ?? null;
}

/**
 * The Shard Dust the Salvager gives for a carried item (F_SalvageYield): its tier times 1 plus its bonuses, twice that
 * for a Masterwork; 0 when it isn't the loot's or is worn, a favorite, refined, carded or rented. With `bulk`, 0 for
 * a Masterwork too, since the Salvager takes those one at a time.
 */
export function salvageYield(data: CraftingData, db: Database, stack: ItemStack, bulk = false) {
  const base = data.salvage.masterworks.includes(stack.itemId) ? 2 : data.salvage.bases.includes(stack.itemId) ? 1 : 0;
  if (!base || (bulk && base === 2) || stack.equip || stack.favorite || stack.refine || stack.cards.some(Boolean)
    || stack.rental) return 0;
  return itemTier(data, db, stack.itemId) * base * (1 + stack.options.length);
}

/** The carried items with at most `most` bonuses that the Salvager's bulk choices take (F_SalvageAll), and their
 * dust. */
export function salvageAll(data: CraftingData, db: Database, inventory: ItemStack[], most: number) {
  const stacks = inventory.filter((stack) => salvageYield(data, db, stack, true) && stack.options.length <= most);
  return { stacks, dust: stacks.reduce((sum, stack) => sum + salvageYield(data, db, stack, true), 0) };
}

/**
 * What pulling the cards out of a worn item costs a character at `baseLevel` (F_WebPullCards): its card count and the
 * quick and safe pulls' zeny, or null when it has no cards.
 */
export function pullCost(data: CraftingData, db: Database, stack: ItemStack, baseLevel: number) {
  const count = slotCards(stack).filter((card) => db.item.get(card)?.type === "Card").length;
  if (!count) return null;
  const quick = count * baseLevel * baseLevel * data.fusion.extractRate;
  return { count, quick, safe: quick * data.fusion.safeFactor };
}

/**
 * Refining an item at +`level` as F_WebRefine does: one level, or with `go` every level up to the safe level in one
 * go. Gives the level it reaches, how many stones of each tier (an index into materials.stones) and how much zeny it
 * takes, and its chance with the Guild Hall's `hallBonus` (100 for a try that can't fail), or null when the Refiner
 * can't.
 */
export function refineTry(data: CraftingData, level: number, go: boolean, hallBonus: number) {
  const { chance, stoneTier, stoneCount, fee, safe } = data.refine;
  if (level >= chance.length - 1 || (go && level + 1 >= safe)) return null;
  const to = go ? safe : level + 1;
  const stones: number[] = [];
  let zeny = 0;
  for (let l = level + 1; l <= to; l++) {
    stones[stoneTier[l]] = (stones[stoneTier[l]] ?? 0) + stoneCount[l];
    zeny += fee * l * l;
  }
  return { to, stones, zeny, chance: Math.min(100, chance[to] + hallBonus) };
}

/**
 * A trade on the portal (F_WebShardBuy, F_WebShardUp): `amount` of `shard` for Shard Dust, or `amount` of the shard
 * after `shard` in the Shard Exchange's line for some of `shard`. Gives the shard it gets, the item it gives and how
 * many, or null when the Artisan doesn't make that trade.
 */
export function shardTrade(data: CraftingData, kind: "ShardBuy" | "ShardUp", shard: number, amount: number) {
  if (!Number.isInteger(amount) || amount < 1 || amount > data.tradeMost) return null;
  if (kind === "ShardBuy") {
    const price = data.dustPrices.find(([id]) => id === shard)?.[1];
    return price === undefined ? null : { get: shard, give: data.materials.dust, cost: price * amount };
  }
  const { line, cost } = data.tradeUp;
  const step = line.indexOf(shard);
  return step < 0 || step === line.length - 1 ? null : { get: line[step + 1], give: shard, cost: cost * amount };
}

/** The pools bonuses roll from, by F_AffixPool's numbers. */
export const POOLS = ["Melee weapons", "Ranged weapons", "Magic weapons", "Armor", "Accessories", "Fang Charms",
  "Ward Charms", "Heart Charms", "Stride Charms", "Whisper Charms", "Star Charms"];

/** The materials the crafting hub counts, in the material pouch's groups: shards with Shard Dust, Essences, Tempering
 * Stones with the Warding Seal, and the catalysts. */
export const materialGroups = ({ materials: { shards, dust, essences, stones, seal }, catalysts }: CraftingData):
  [string, number[]][] => [["Shards", [...shards, dust]], ["Essences", essences], ["Refining", [...stones, seal]],
  ["Catalysts", catalysts.map(([id]) => id)]];

/** Every material the crafting hub counts. */
export const materialIds = (data: CraftingData) => materialGroups(data).flatMap(([, ids]) => ids);

/** A family's range at a tier when a monster drops it. */
export const dropRange = (family: AffixFamily, tier: number): [number, number] =>
  [family.ranges[(tier - 1) * 2], family.ranges[(tier - 1) * 2 + 1]];

/** A family's range at a tier when a shard adds or rerolls it (F_BonusValue): from the middle of the drop range to a
 * quarter above its top. */
export function craftedRange(family: AffixFamily, tier: number): [number, number] {
  const [low, high] = dropRange(family, tier);
  return [Math.floor((low + high + 1) / 2), high + Math.max(1, Math.floor(high / 4))];
}

/** A family's or an option's chance of being a Normal item's first bonus, without and with a catalyst. */
export interface Share {
  family: AffixFamily;
  share: number;
  /** With the catalyst, when one is picked and the pool rolls any of its options; else equal to `share`. */
  withCatalyst: number;
}

/**
 * The chance of each family a pool rolls being a Normal item's first bonus, the likeliest first, without and with the
 * catalyst group `group` (F_AddBonuses and F_GroupPick): one roll in three picks one of the group's options the pool
 * rolls, the rest roll as usual. `options` gives the same for each of those options; with none (`options` empty), the
 * Artisan doesn't offer the catalyst.
 */
export function poolShares(data: CraftingData, pool: number, group: number[] = []) {
  const rolled = data.families.filter((family) => family.weights[pool] > 0);
  const total = rolled.reduce((sum, family) => sum + family.weights[pool], 0);
  const open = group.flatMap((option) => {
    const family = rolled.find((f) => f.options.includes(option));
    return family ? [{ option, family }] : [];
  });
  const withCatalyst = (share: number, picked: number) =>
    (open.length ? picked / open.length / 3 + share * 2 / 3 : share);
  const families: Share[] = rolled.map((family) => {
    const share = family.weights[pool] / total;
    return { family, share,
      withCatalyst: withCatalyst(share, open.filter((entry) => entry.family === family).length) };
  });
  const options = open.map(({ option, family }) => {
    const share = family.weights[pool] / total / family.options.length;
    return { option, family, share, withCatalyst: withCatalyst(share, 1) };
  });
  return { families: families.sort((a, b) => b.share - a.share), options };
}
