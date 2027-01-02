import { readFileSync } from "node:fs";
import { NOT_CARDS, slotCards, STAT_NAMES } from "./accountViews.ts";
import type { GearStep } from "./calc/game.ts";
import {
  firstStep, rankBonus, rankItem, rankOf, refineScale as scaleAt, refineScales, rolledScaleMax, stepScale, stepStats,
  UNIQUE_RANKS,
} from "./calc/status.ts";
import { type Database, type DbItem, plainLine } from "./database.ts";
import type { AccountCharacter, ItemHolding, ItemStack } from "./store.ts";
import type { UniqueData } from "./uniques.ts";

/** A family of bonuses as bonuses.txt adds it. */
export interface AffixFamily {
  name: string;
  options: number[];
  /** Its weight in each of the 11 pools (POOLS); 0 leaves it out of that pool. */
  weights: number[];
  /** Its drop range at each tier: low and high for tier 1, then tiers 2 to 6. */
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
  /** The equip levels from which a base item is tier 5 and 6, whatever its price (F_ItemTier). */
  tierLevels: number[];
  /** The third-class bands' gear steps, in order (db/gear_steps.yml). */
  steps: GearStep[];
  /** The Act uniques that re-forge (F_NextStep). */
  reforged: number[];
  /** The highest character level that rolls bonuses at most at tier 1, 2, 3, 4 and 5 (F_RollTier). */
  rollLevels: number[];
  /** Each catalyst item with its group's options. */
  catalysts: [number, number[]][];
  /** The class lines skill bonuses roll for, each as its job IDs, and by option ID each skill bonus's class line (an
   * index into them) and its skill's element, or -1 (.SkillElement$). */
  skillLines: number[][];
  skillOptions: Record<string, [line: number, element: number]>;
  /** The offering of zeny: its options and its price at tiers 1 to 6. */
  offering: { options: number[]; prices: number[] };
  /** The bonus lock's price at tiers 1 to 6, doubled for each lock already on the item (F_LockPrice). */
  lockPrices: number[];
  /** By target level 0 to 20: the chance, the Tempering Stone (an index into materials.stones; `bandTier` stands for
   * any stone from there on) and how many a try takes. Each try costs `fee` times the square of the target level; up
   * to `safe` it always works, and no failure takes an item below it. Each failure in a row adds `pity` to the item's
   * next chance. `dust` is what each stone and then the seal cost in Shard Dust. From `stoneLevel` on, the stones from
   * `bandTier` up also cost `stoneMarks` Marks each. */
  refine: {
    chance: number[]; stoneTier: number[]; stoneCount: number[]; fee: number; safe: number;
    pity: number; bandTier: number; dust: number[]; stoneLevel: number[]; stoneMarks: number;
    /** What refine levels 0 to 20 add, in hundredths: armor's DEF, and by weapon level 1 to 5 a weapon's ATK and the
     * most a hit adds on top of it past refine.yml's safe level for that weapon level. */
    bonus: { armor: number[]; weapon: number[][]; weaponRandom: number[][] };
    /** The [first, last] item IDs whose bonuses refining raises (the uniques and mythics). */
    scales: [number, number][];
    /** The rolled options whose amount that raises, and by item ID the amounts in a unique's or mythic's own bonuses
     * that it raises (script_refine_scaled), none of which a bonus it doesn't raise also gives. */
    options: number[];
    amounts: Record<string, number[]>;
    /** By item ID, the amounts of its own bonuses that refining raises but that something it doesn't raise, such as a
     * skill's cooldown, gives too. */
    shared: Record<string, number[]>;
  };
  /** What moving a bonus into gear that rolls its own costs: this many first locks' zeny, and this much Shard Dust for
   * each of its tiers (F_FusePrice, F_FuseDust). */
  move: { locks: number; dust: number };
  /** The Shard Dust a unique's next rank takes, for each of its tier and rank (F_RankDust). */
  rankDust: number;
  /** Deepwood Knots, which take a spare unique's place, and how many a rank costs for each of its tier and rank
   * (F_RankKnots). */
  rankKnots: [item: number, each: number];
  /** The [first, last] item IDs whose power is set (uniques, set items, mythics and Waystones). */
  fixedPower: [number, number][];
  /** The option IDs of the bonuses that Essences give. */
  essenceBonuses: number[];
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
  /** The Card Remover's fee per card (times the base level squared) and chances for pulling cards. */
  pull: { extractRate: number; safeFactor: number; crumble: number };
  /** The items the Salvager takes: the loot's gear bases and charms, and its Masterworks, which give twice the dust. */
  salvage: { bases: number[]; masterworks: number[] };
  /** The gear, Masterworks and charms that monsters drop at random. */
  randomGear: RandomGear[];
}

/** What monsters from level `low` to `high` drop at random, and elites of the levels in `elites`: a null `high` or
 * second level means there's no end, and null `elites` that no elite does (F_LootGear in loot.txt). */
export type RandomGear = { low: number; high: number | null; elites: [number, number | null] | null; items: number[] };

export function loadCrafting(): CraftingData {
  return JSON.parse(readFileSync(new URL("./crafting.json", import.meta.url), "utf8"));
}

let steps: GearStep[] | undefined;

/** The Masterwork an attuned one was made from, if the item is one: .MwForms has two for each of .Masterworks. */
export function attunedFrom({ salvage: { masterworks } }: CraftingData, id: number): number | undefined {
  const pieces = masterworks.length / 3, form = masterworks.indexOf(id) - pieces;
  return form < 0 ? undefined : masterworks[Math.floor(form / 2)];
}

/** The band a gear step stands for, such as "Emberfall" for 1 (F_StepName). */
export const gearStepName = (step: number) => (steps ??= loadCrafting().steps)[step - 1].name;

/** A worn item as the Artisan sees it. */
export interface GearReview {
  /** Its power is set (F_FixedPower), so most shards won't take to it. */
  fixed: boolean;
  /** It's a unique, or a copy of one. */
  unique: boolean;
  /** The item's tier from its original (F_ItemTier); null when its power is set. */
  tier: number | null;
  /** The tier the character rolls its bonuses at, capped by the character's level (F_RollTier); null when its power is
   * set. */
  rolls: number | null;
  /** Its bonuses, each with the best value shards give at the tier it rolls at, or for a unique's own the top of its
   * range (null when that isn't known or it has none). */
  bonuses: { option: number; value: number; best: number | null }[];
  /** The percentage its refine, gear step and rank scale its own bonuses by (refineScale), 0 when they don't, and its
   * rolled or fused ones by. */
  scale: number;
  rolledScale: number;
  /** The account's rank for a unique or set piece; 0 for none. */
  rank: number;
  /** The corruption's [option, value], when it has one. */
  corruption: [number, number] | null;
  canSocket: boolean;
}

const within = (id: number, [first, last]: [number, number]) => id >= first && id <= last;

/** The item a copy was made from, such as a unique with more card slots (originalitem); else the item itself. */
export const originalOf = (data: CraftingData, id: number) => data.originals.find(([copy]) => copy === id)?.[1] ?? id;

/** Whether an item's power is set (F_FixedPower), given its original. */
const isFixed = (data: CraftingData, original: number) => data.fixedPower.some((range) => within(original, range));

/** An item's tier at a gear step (F_ItemTier): 5 or 6 from the level it needs, 5 once it's re-forged, else 1 to 4 from
 * its shop price. */
export const itemTier = (data: CraftingData, db: Database, id: number, step: number) => {
  const item = db.item.get(id);
  const byLevel = data.tierLevels.filter((level) => (item?.level ?? 0) >= level).length || (step ? 1 : 0);
  return byLevel ? 4 + byLevel : 1 + data.tierPrices.filter((price) => (item?.buy ?? 0) >= price).length;
};

/** The tier a character of level `level` rolls bonuses at on an item of tier `tier` (F_RollTier). */
export const rollTier = (data: CraftingData, tier: number, level: number, step = 0) =>
  Math.min(tier, Math.max(step ? 5 : 1, 1 + data.rollLevels.filter((top) => level > top).length));

/** A worn item's tier, bonuses, corruption and card slots, as the Artisan's menus read them (crafting.txt), for a
 * character of level `playerLevel` (with none, its bonuses roll at the item's own tier, as F_RollTier's do with no
 * player) whose account has the unique or set piece at `rank`. */
export function reviewGear(data: CraftingData, db: Database, stack: ItemStack, playerLevel = Infinity, rank = 0):
  GearReview {
  const original = originalOf(data, stack.itemId);
  const fixed = isFixed(data, original);
  const tier = fixed ? null : itemTier(data, db, original, stack.step);
  const share = stepRange(data, stack.step);
  const rolls = tier && rollTier(data, tier, playerLevel, stack.step);
  const corruption = stack.options.find(([option]) => within(option, data.corruptions)) ?? null;
  const ownRolls = data.uniqueRolls[original] ?? [];
  const bonuses = stack.options.filter(([option]) => !within(option, data.corruptions)).map(([option, value], i) => {
    if (ownRolls[i]?.[0] === option) return { option, value, best: ownRolls[i][1] };
    const family = data.families.find((f) => f.options.includes(option));
    const best = rolls && family && dropRange(family, rolls)[1] ? craftedRange(family, rolls, share)[1] : null;
    return { option, value, best };
  });
  const level = db.item.get(original)?.level ?? 0;
  const stepped = stepScale(data.steps, original, level, stack.step, ranked(db, original, rank));
  const scale = Math.trunc((refineScale(data, stack.itemId, stack.refine) || (stepped > 100 ? 100 : 0)) * stepped / 100);
  const most = rolledScaleMax(original, level);
  return { fixed, unique: within(original, data.uniques), tier, rolls, bonuses, corruption,
    scale, rolledScale: refineScales(original)
      ? Math.min(scale, most === 100 ? 100 : Math.trunc(most * stepped / 100)) : 0,
    rank, canSocket: data.socketable.includes(stack.itemId) && !NOT_CARDS.includes(stack.cards[0]) };
}

/** The percentage `rank` adds to an item's own bonuses. */
const ranked = (db: Database, original: number, rank: number) =>
  rankBonus(original, db.item.get(original)?.type ?? "", rank);

/** An account's rank for a unique, a set piece or a copy of one, from its #UniqueRank (F_UniqueRank). */
export const uniqueRank = (data: CraftingData, ranks: number[], itemId: number) =>
  rankOf(ranks, originalOf(data, itemId));

/** A unique, set piece or Masterwork an account owns: how many copies are alike, the places they're in, the item they
 * count as (`unique`), its tier, what keeps them from being used up (copyNote) and what would be lost with them
 * (copyLost). `rank` is that item's next one, which brings its rank bonus to `bonus` percent. It takes `needs` copies,
 * `given` of them so far, and `dust` Shard Dust. `knots` Deepwood Knots can take a copy's place, or none can if it's 0.
 * */
export interface OwnedCopy {
  stack: ItemStack; count: number; places: string[]; unique: number; tier: number; note: string; lost: string;
  rank: number; needs: number; given: number; dust: number; bonus: number; knots: number;
}

/** The copies a rank takes, and its Shard Dust for an item of a tier (F_RankDust). */
const rankCopies = (rank: number) => Math.max(rank - UNIQUE_RANKS.full, 1);
const rankDust = (data: CraftingData, tier: number, rank: number) =>
  rank > UNIQUE_RANKS.full ? 0 : data.rankDust * tier * rank;

/** Items in one place, such as "Kafra storage", in the order F_FindCopies searches the places. */
export interface ItemPlace { where: string; items: ItemStack[] }

/** Whether a copy can go toward its item's next rank. */
export const canRank = ({ note }: OwnedCopy) => !note;

/** Whether Deepwood Knots can raise a copy's item instead, however the copy is. */
export const canKnot = ({ knots }: OwnedCopy) => knots > 0;

/** A rank paid for with Deepwood Knots, as F_WebUniqueRank takes it. */
export const knotKey = ({ unique, rank }: OwnedCopy) => `${unique},${rank},knots`;

/** The uniques, set pieces and Masterworks in an account's `places` (F_FindCopies), with those alike in item, bonuses
 * and notes as one. `given` has the copies the account gave toward each one's next rank, as `ranks` has its rank. */
export function ownedCopies(data: CraftingData, db: Database, { uniques, setTiers }: UniqueData, places: ItemPlace[],
  ranks: number[], given: number[] = []) {
  const copies = new Map<string, OwnedCopy>();
  for (const { where, items } of places) for (const stack of items) {
    const unique = rankItem(originalOf(data, stack.itemId));
    const tier = data.salvage.masterworks.includes(unique) ? itemTier(data, db, unique, 0)
      : setTiers[unique] ?? uniques.find((entry) => entry.id === unique)?.tier;
    if (!tier) continue;
    const rank = uniqueRank(data, ranks, unique) + 1;
    const note = copyNote(stack), lost = copyLost(data, db, stack);
    const key = `${spareKey({ stack, rank })},${note},${lost}`;
    const alike = copies.get(key);
    if (alike) {
      alike.count++;
      if (!alike.places.includes(where)) alike.places.push(where);
    } else copies.set(key, { stack, count: 1, places: [where], unique, tier, note, lost, rank, needs: rankCopies(rank),
      given: uniqueRank(data, given, unique), dust: rankDust(data, tier, rank), bonus: ranked(db, unique, rank),
      knots: within(unique, data.uniques) && rank <= UNIQUE_RANKS.full ? data.rankKnots[1] * tier * rank : 0 });
  }
  return [...copies.values()];
}

/** What tells a spare from others: the item, the rank it goes toward and its bonuses, refine, gear step and Ancient
 * bonus, as F_WebUniqueRank takes them. */
export const spareKey = ({ stack, rank }: Pick<OwnedCopy, "stack" | "rank">) =>
  `${stack.itemId},${rank},${entryBonuses(stack)},${stack.refine},${stack.step},${stack.ancient?.join(":") ?? ""}`;

/** What keeps a copy from raising a rank, such as "worn, a favorite", or "" (F_CopyNote). */
const copyNote = (stack: ItemStack) => stack.identified ? notes(stack.equip && "worn", stack.favorite && "a favorite",
  stack.cards.some(Boolean) && "carded", stack.rental && "rented") : "not identified";

/** What somebody put into a copy, or found with it, that's lost when it raises a rank (F_CopyLost). */
const copyLost = (data: CraftingData, db: Database, stack: ItemStack) => notes(
  stack.refine && `refined to +${stack.refine}`, stack.step && "re-forged",
  originalOf(data, stack.itemId) !== stack.itemId && "socketed",
  attunedFrom(data, originalOf(data, stack.itemId)) && "attuned", stack.locks && "a locked bonus",
  stack.moved >= 0 && "a moved bonus",
  stack.options.some(([option]) => data.essenceBonuses.includes(option)) && "an Essence",
  stack.options.some(([option]) => within(option, data.corruptions)) && "corrupted", stack.ancient && "Ancient",
  stack.options.some(([option]) => !within(option, data.corruptions))
    && isEndgame(data, db, originalOf(data, stack.itemId)) && "fused");

/** How good a copy's rolled bonuses are: the sum of each one's percentage of the best a drop of its tier can have
 * (F_CopyScore). */
const copyScore = (data: CraftingData, db: Database, { stack, unique }: OwnedCopy) =>
  stack.options.reduce((sum, [option, value]) => {
    const family = data.families.find((f) => f.options.includes(option));
    const best = family ? dropRange(family, itemTier(data, db, unique, 0))[1] : 0;
    return sum + (best ? Math.trunc(value * 100 / best) : 100);
  }, 0);

/** What merging an item's spare copies does: how many go, which ones, the ranks before and after, the copies it then
 * has toward the next and the Shard Dust. */
export interface Merge {
  unique: number; used: number; goes: OwnedCopy[]; from: number; to: number; given: number; dust: number;
}

/** What merging every spare in `copies` does, leaving `keep` of each item and spending at most `dust` Shard Dust
 * (F_MergeCopies). It takes no copy that has a note or would lose something, and starts with the worst bonuses. */
export function mergePlan(data: CraftingData, db: Database, copies: OwnedCopy[], keep: number, dust: number): Merge[] {
  return [...Map.groupBy(copies, ({ unique }) => unique)].flatMap(([unique, of]) => {
    const total = of.reduce((sum, copy) => sum + copy.count, 0);
    const spares = of.filter(({ note, lost }) => !note && !lost)
      .sort((a, b) => copyScore(data, db, a) - copyScore(data, db, b)).flatMap((copy) => Array(copy.count).fill(copy));
    const [{ rank, given }] = of;
    const merge: Merge = { unique, used: 0, goes: [], from: rank - 1, to: rank - 1, given, dust: 0 };
    for (const copy of spares.slice(0, Math.max(total - keep, 0))) {
      const cost = rankDust(data, copy.tier, merge.to + 1);
      if (cost > dust) break;
      dust -= cost;
      merge.dust += cost;
      merge.used++;
      merge.given++;
      if (!merge.goes.includes(copy)) merge.goes.push(copy);
      if (merge.given >= rankCopies(merge.to + 1)) {
        merge.given = 0;
        merge.to++;
      }
    }
    return merge.used ? [merge] : [];
  });
}

/** The longest argument a web request takes (web_request in npc/custom/webrequests.txt). */
const REQUEST_ARG = 255;

/** The arguments of the requests that do a plan, as F_WebUniqueMerge takes them, with as many items in each as fit. */
export function mergeRequests(plan: Merge[], keep: number): string[] {
  const requests: string[] = [];
  for (const { unique, used } of plan) {
    const item = `,${unique}:${used}`;
    if (requests.length && requests.at(-1)!.length + item.length <= REQUEST_ARG) requests[requests.length - 1] += item;
    else requests.push(`${keep}${item}`);
  }
  return requests;
}

/** The percentage refining to +`level` scales an item's own bonuses by on a unique or mythic (pc_refine_scale); 0 at +0
 * or on other gear. */
export function refineScale(data: CraftingData, itemId: number, level: number) {
  return level && data.refine.scales.some((range) => within(originalOf(data, itemId), range)) ? scaleAt(level) : 0;
}

/** An amount scaled by `scale` percent and rounded half away from zero, as script_refine_scaled does. */
export const scaleAmount = (value: number, scale: number) =>
  Math.trunc((value * scale + (value < 0 ? -50 : 50)) / 100);

/** A rolled option's value on an item whose refine scales its rolled bonuses by `scale` percent (GearReview). */
export const refinedOption = (data: CraftingData, scale: number, option: number, value: number) =>
  scale && data.refine.options.includes(option) ? scaleAmount(value, scale) : value;

/** A signed amount in an effect's text, such as "+80%", not part of a longer number like "-2.1" or "+20,000". */
const AMOUNT = /([+-])(\d+)(?!\d|[.,]\d)(%?)/g;

/** An amount without a sign that says how much of something or how much more, such as "30% less damage", "reflect 10%",
 * "raise MATK by 10%", "drains 5% of all damage dealt as HP" or "80 HP a second". */
const UNSIGNED = [/(?<=\b(?:reflects?|returns|ignores?|another|by) )\d+%/,
  /\b\d+%(?= (?:less|more|stronger|chance to reflect|of melee damage taken is reflected)\b)/,
  /\b\d+%(?= of (?:all|their) damage(?: dealt)? as HP\b)/,
  /\b\d+%(?= of (?:your )?Max [HS]P (?:and \d+% of Max SP )?(?:a second|every)\b)/, /\b\d+(?= HP a second\b)/];
const ANY_AMOUNT = new RegExp([AMOUNT, ...UNSIGNED].map(({ source }) => source).join("|"), "gi");

/** The most that ATK and MATK percentages and less damage count for, at any level (db/layer_caps.yml). */
export const MOST = { attack: 40, element: 45, other: 40 };
/** How an effect says that an amount lowers the damage its wearer takes, and that it's from an element. */
const LESS_DAMAGE = /% less damage$|\bdamage taken[^,.:;]* -\d+%.{0,12}$/i;
const RAISED_ATTACK = /(?<!\.)\bM?ATK (?:\+\d+%.*(?:, | \()up to )?\+\d+%$/;
const ELEMENT_DAMAGE = /\b(?:Neutral|Water|Earth|Fire|Wind|Poison|Holy|Shadow|Dark|Ghost|Undead) (?:attacks|element|damage)\b/;

/** How an effect says that it gives an amount for each of something. */
const PER_UNIT = /\b(?:for (?:every|each)|per charge|each stack|stacking up to)\b/i;

/** One piece of an effect's text: plain text, or an amount refining raises, with its refined value and the gain, and
 * whether it's written without a sign. */
export type EffectPart = string | { amount: number; gain: number; percent: boolean; unsigned?: boolean };

/** An effect's amount as text, such as "+24%". */
export const amountText = ({ amount, percent, unsigned }: Exclude<EffectPart, string>) =>
  `${amount > 0 && !unsigned ? "+" : ""}${amount}${percent ? "%" : ""}`;

/** One line of what an item gives. `when` is what it depends on that the page can tell (condition), and `on` whether
 * that's so now; a condition the page can't tell, such as a weapon type, stays in its text. */
export interface GearEffect { when: string; parts: EffectPart[]; on: boolean }

/** Who wears the gear: their base level and stats (as STAT_NAMES orders them), and everything they wear, with whether
 * it takes both hands. */
export interface Wearer { level: number; stats: number[]; worn: { item: DbItem; bothHands: boolean }[] }

export const NOBODY: Wearer = { level: 0, stats: [], worn: [] };

/** The line that members of the Adventurer's Kit, and of the Grotto, Gaol, Court and Delver's sets, share. The other
 * sets list their pieces. */
const FAMILY = /^(?:Adventurer's Kit: |Part of the \w+ set\. |Delver's set, )/;

/** The pieces of an item's set that are worn, by name. A two-handed weapon counts for the Adventurer's Kit's Shield
 * too, so it comes twice. */
function piecesWorn(item: DbItem, { worn }: Wearer) {
  const family = item.description.map(plainLine).find((line) => FAMILY.test(line));
  if (family) {
    return worn.filter(({ item: { description } }) => description.some((line) => plainLine(line) === family))
      .flatMap(({ item: { name }, bothHands }) => bothHands ? [name, name] : [name]);
  }
  const names = item.description.filter((line) => /^\^777777/.test(line)).map(plainLine);
  return names.filter((name) => worn.some((piece) => piece.item.name === name));
}

/** How many times a condition of a description holds now: 0 or 1, or the count of an "each" one. Undefined if the page
 * can't tell. */
function condition(text: string, item: DbItem, refine: number, wearer: Wearer) {
  const value = (name: string) => /^level/i.test(name) ? wearer.level : wearer.stats[STAT_NAMES.indexOf(name)] ?? 0;
  const level = /^(?:At|At refine|Refine|Refine Level) \+(\d+)(?: or higher)?$/.exec(text);
  if (level) return Number(refine >= Number(level[1]));
  const base = /^(?:Base|With base) (Level|[A-Z]{3})(?: at least)? (\d+)(?: or more)?$/.exec(text);
  if (base) return Number(value(base[1]) >= Number(base[2]));
  const each = /^For each (?:(\d+) )?(?:Refine Levels?|Base (Levels?|[A-Z]{3}))$/i.exec(text);
  if (each) return Math.floor((each[2] ? value(each[2]) : refine) / Number(each[1] ?? 1));
  const pieces = /^(?:(\d) pieces(?: \(.*\))?|Part of the \w+ set\. With all three pieces|All three( ambered)?)$/
    .exec(text);
  if (pieces) {
    const worn = piecesWorn(item, wearer).filter((name) => !pieces[2] || name.startsWith("Ambered "));
    return Number(worn.length >= Number(pieces[1] ?? 3));
  }
  if (/^Delver's set, /.test(text)) return 1;  // the heading of its two "All three" lines
  const partner = /^Worn with (.+) \(any focus\)$/.exec(text);
  if (partner) return Number(wearer.worn.some((piece) => piece.item.name.startsWith(partner[1])));
  return undefined;
}

/** Our own wording of a bonus for each refine level, such as "Cast time -5%, and -1% more for each refine level". */
const EACH_LEVEL = /^(?:(.*?)([+-]\d+%?), and (?=[+-]))?(.*?)(?: more)? for each refine level$/;

/** An item's description lines that say what it gives, each with the conditions in front of it: without its tier, its
 * story, the bonuses it can roll (those with a range), notes, set pieces, the Adventurer's Kit's list and facts such as
 * its jobs. A line that ends in
 * a colon is a condition for the ones below it, down to the next blank line or rule. One right below another adds to
 * it, and the first of the two then goes on after the blank line. */
function effectLines(item: DbItem) {
  const facts = item.description.findIndex((line) => /^\^0000CC\w/i.test(line));
  const lines = item.description.slice(0, facts < 0 ? undefined : facts);
  const rule = lines.findIndex((line) => /^_+$/.test(line));
  const first = /^\^[0-9a-f]{6}Tier \d/i.test(lines[0] ?? "") ? 1 : 0;
  // The story is a line with no color and no amount.
  const story = item.type === "Card" ? 0 : rule >= 0 ? rule + 1 : /^\^|[+-]\d/.test(lines[first] ?? "") ? first
    : first + 1;
  let when: string[] = [];
  let adds = false;  // whether a condition here adds to the ones above it
  return lines.slice(story).flatMap((line) => {
    const text = plainLine(line);
    const header = /:$/.test(text);
    if (header) when = [...adds ? when : when.slice(0, -1), text.slice(0, -1)];
    else if (/^_+$/.test(line)) when = [];
    else if (!text.trim()) when = when.slice(0, -1);
    adds = header || !text.trim();
    // Gray text is a note or a set's piece, unless there's a bonus after it.
    if (header || !text.trim() || text.startsWith("Adventurer's Kit: ")
      || /^_+$|^\^777777[^^]*(?:\^000000)?$|~|^[\w ]+:\^[0-9a-f]{6}/i.test(line)) return [];
    const each = EACH_LEVEL.exec(text);
    if (!each) return [{ when, text }];
    const [, name = "", amount, bonus] = each;
    return [...amount ? [{ when, text: name + amount }] : [],
      { when: [...when, "For each Refine Level"], text: name + bonus }];
  });
}

/** An effect's text with each amount that `change` gives a new value for, and what refining adds to it. */
function changeAmounts(text: string, amounts: RegExp,
  change: (amount: number, before: string) => [amount: number, gain: number] | undefined) {
  const parts: EffectPart[] = [];
  let at = 0;
  for (const match of text.matchAll(amounts)) {
    const end = match.index + match[0].length;
    const changed = change(parseInt(match[0]), text.slice(0, match.index));
    if (!changed) continue;
    const percent = match[0].endsWith("%");
    // Nothing gets more than 100% cheaper or faster.
    const most = LESS_DAMAGE.test(text.slice(at, end + " less damage".length))
      ? MOST[ELEMENT_DAMAGE.test(text) ? "element" : "other"]
      : RAISED_ATTACK.test(text.slice(0, end)) ? MOST.attack
      : percent && (match[1] === "-" || /^ less\b/.test(text.slice(end))) ? 100 : Infinity;
    // An amount that starts past the most stays as it is.
    const over = Math.sign(changed[0])
      * Math.max(Math.abs(changed[0]) - Math.max(most, Math.abs(changed[0] - changed[1])), 0);
    parts.push(text.slice(at, match.index), { amount: changed[0] - over, gain: changed[1] - over, percent,
      ...match[1] ? {} : { unsigned: true } });
    at = end;
  }
  return [...parts, text.slice(at)].filter((part) => part !== "");
}

/**
 * An item's own effects: every bonus line of its description. On an item whose refine scales its bonuses by `scale`
 * percent, each amount its script's bonuses give that refining raises (data.refine.amounts) comes with its refined
 * value, except its set's and those it gives with a partner, which keep theirs. One that something else gives too
 * (data.refine.shared) is raised only in a line that's nothing but bonuses. A bonus for each refine level, base level
 * or base stat comes as what it gives `wearer` at +`refine`, which for a card is the refine of the gear it's in.
 * Amounts only words give ("Immune") and those worked out as you play that the data doesn't list stay as written.
 */
export function ownEffects(data: CraftingData, item: DbItem, scale: number, refine = 0, wearer = NOBODY): GearEffect[] {
  const [own, shared] = [data.refine.amounts, data.refine.shared]
    .map((amounts) => scale ? amounts[originalOf(data, item.id)] ?? [] : []);
  const judge = (name: string) => ({ name, times: condition(name, item, refine, wearer) });
  return effectLines(item).map(({ when, text }) => {
    const [, first, rest] = /^(.+?): (.*)$/.exec(text) ?? [];
    const inline = first !== undefined && judge(first).times !== undefined;
    const conditions = [...when, ...inline ? [first] : []].map(judge);
    const known = conditions.filter(({ times }) => times !== undefined);
    const body = [...conditions.filter((one) => !known.includes(one)).map(({ name }) => name), inline ? rest : text]
      .join(": ");
    const on = known.every(({ times }) => times);
    const raised = plainBonuses(body) ? [...own, ...shared] : own;
    // An amount with a limit, such as "ATK +3 (up to +15 Refine Level)", or without a sign, such as "Increases damage
    // by 3%", stays as written, with its condition.
    const each = on && !/up to/i.test(body) && body.search(AMOUNT) >= 0
      ? known.find(({ name }) => /^For each/.test(name)) : undefined;
    return { when: known.filter((one) => one !== each).map(({ name }) => `${name}: `).join(""), on,
      parts: changeAmounts(body, each ? AMOUNT : ANY_AMOUNT, (amount, before) => {
        if (each) {
          const total = amount * each.times!;
          const refined = raised.includes(Math.abs(amount)) ? scaleAmount(total, scale) : total;
          return [refined, /Refine/.test(each.name) ? refined : 0];
        }
        if (known.some(({ name }) => /pieces|^Worn with/.test(name))) return undefined;
        if (!raised.includes(Math.abs(amount))) return undefined;
        // The game rounds the total of a bonus for each of something, not what each adds.
        const places = PER_UNIT.test(body) && !before.endsWith("up to ") ? 10 : 1;
        const refined = scaleAmount(amount * places, scale) / places;
        return [refined, Math.round((refined - amount) * places) / places];
      }) };
  });
}

/** An effect as plain text. */
export const effectText = ({ when, parts }: GearEffect) =>
  when + parts.map((part) => typeof part === "string" ? part : amountText(part)).join("");

/** One bonus of a list such as "ATK +10%, ASPD +15%": a name with nothing that makes it conditional, and an amount. */
const PLAIN_BONUS = /^([^:%\d]+) ([+-]\d+)(%?)$/;

/** How texts write a bonus that PLAIN_BONUS doesn't match, and how it does: a sentence, an amount in the middle, one
 * amount for two bonuses, and resistances, which are less damage taken. "Undead monster" stays: it's both the race and
 * the element there, and those two don't add up. Nor do fixed casting times: only the best counts. */
const REWORDED: [RegExp, string][] = [[/^Increases ([^:%\d]+?) by (?:additional )?(\d+%?)$/i, "$1 +$2"],
  [/^Decreases (?!Fixed Casting Time)([^:%\d]+?) by (?:additional )?(\d+%?)$/i, "$1 -$2"],
  [/^[Dd]amage of ([A-Z](?!.* elementals? )[^:%\d()]*)(?= [+-]\d)/, "$1 damage"],
  [/Magical Damage with (?!every )([^:%\d]+?) element(?= [+-]\d)/, "$1 magic damage"],
  [/ elemental magical damage(?= [+-]\d)/i, " magic damage"],
  [/(?<= taken from (?!all |monsters of ).*) elemental(?: attacks)?(?= [+-]\d)/, " attacks"],
  [new RegExp(String.raw`(?<=Damage (?:against|taken from) )(?:(?:enemies|monsters) of )?`
    + String.raw`(?!(?:[\w-]+ and )?Undead elemental|Player|every )([\w-]+(?: and [\w-]+)?) (?:race|elemental)`
    + String.raw`(?: monsters)?(?= [+-]\d)`), "$1 monsters"],
  [/(M?ATK) ([+-]\d+%) against +(?!Undead)([^:,%\d]+)/g, "$1 against $3s $2"],
  [/(Huuma Shuriken|Dark Dragon|Kunai): /g, "$1 - "],
  [/Max ?HP(?: and |, )Max ?SP( [+-]\d+%?)/g, "Max HP$1, Max SP$1"],
  [/(?:Natural )?HP and SP recovery(?: rate)?( [+-]\d+%)/gi, "Natural HP recovery$1, Natural SP recovery$1"],
  [/Melee and ranged physical damage( [+-]\d+%)/gi, "Melee physical damage$1, Ranged physical damage$1"],
  [/(?<=^|, )([A-Z]{3,4}) and ([A-Z]\w+)( [+-]\d+%?)/g, "$1$3, $2$3"],  // "LUK and Critical +5"
  [/from the ([^:,%\d]+?) elements?(?= [+-])/g, "from $1 attacks"],
  [/\b(?:(\w+) elemental|(Neutral|Water|Earth|Fire|Wind|Holy|Shadow|Dark|Ghost|Undead)) resistance \+/g,
    "Damage taken from $1$2 attacks -"],
  [/(\w+) monster resistance \+/g, "Damage taken from $1 monsters -"]];

/** What comes before a list, the list and the rest: first "Acid Terror, Bomb and Hack and Slasher damage +8%" and "Fire
 * and Dark magic damage +5%", then "Damage taken from Fire and Wind attacks -6%" and "Resistance to Stun and Curse
 * +20%". */
const NAME = String.raw`(?:Stone )?[A-Z][\w-]*`;
const LISTS = [/()([A-Z][^:%\d()]*?)((?: magic)? damage [+-]\d+%)/g,
  new RegExp(String.raw`((?:^|(?<=, ))(?:[^,:%\d]*[Dd]amage (?:against|taken from)(?=[^:%\d]* (?:monsters|attacks) )`
    + String.raw`(?![^:%\d]*Undead and (?:Dark|Ghost) monsters)|`
    + String.raw`[Rr]esistance to) )((?:${NAME}, )*${NAME} and ${NAME})((?: monsters| attacks)? [+-]\d+%)`, "g")];

/** The bonus of a list, written out for each of its names. Two skills have an "and" of their own. */
const eachName = (_: string, before: string, names: string, rest: string) =>
  names.split(/, |(?<!\bHack|\bHit) and (?=[A-Z])/).map((name) => before + name + rest).join(", ");

/** The bonuses of a text that's nothing but bonuses, each as PLAIN_BONUS matches it; undefined for any other text. */
function plainBonuses(text: string) {
  const reworded = REWORDED.reduce((line, [from, to]) => line.replace(from, to),
    text.replace(/^(?:Tier bonus|\w+ focus|Corrupted): | more$|\.$/g, ""));
  const bonuses = LISTS.reduce((line, list) => line.replace(list, eachName), reworded)
    .split(/, |(?<=\d%?) and /).map((part) => PLAIN_BONUS.exec(part));
  return bonuses.every((bonus) => bonus !== null) ? bonuses : undefined;
}

/** Other names that texts have for a bonus, each with the one it's added up under. */
const SAME_BONUS: [RegExp, string][] = [[/^Max(?=[HS]P$)/, "Max "], [/^attack speed$/i, "ASPD"],
  [/^crit$/i, "Critical"], [/^all basic stats$/i, "All stats"],
  [/^(?:EXP from monsters|experience)$/i, "Experience from monsters"],
  [/^after skill delay$/i, "After-cast delay"], [/^variable cast(?:ing)? time$/i, "Cast time"],
  [/^SP cost(?:s| of skills)?$/i, "SP consumption"], [/^([HS]P) recovery(?: rate)?$/i, "Natural $1 recovery"],
  [/^(?:heal(?:ing)? (?:effectiveness|power|skills|given)|healing skills effectiveness)$/i, "Healing done"],
  [/^melee damage$/i, "Melee physical damage"],
  [/^(?:damage with ranged physical attacks|(?:ranged|long-range) (?:physical )?damage)$/i, "Ranged physical damage"],
  [/^(?:received melee physical damage|melee damage taken|damage taken from melee attacks)$/i,
    "Damage taken from melee physical attacks"],
  [/^(?:received ranged physical damage|ranged physical damage taken|damage taken from ranged attacks)$/i,
    "Damage taken from ranged physical attacks"],
  [/^(\w+) damage taken$/i, "Damage taken from $1 attacks"], [/^([\w ]+) resistance$/i, "Resistance to $1"],
  [/^(Resistance to Stone)$/, "$1 Curse"], [/^Resistance to Freezing$/, "Resistance to Freeze"],
  [/^backstab damage$/i, "Back Stab damage"], [/^Finger Offensive damage$/, "Throw Spirit Sphere damage"],
  [/^Combo Finish damage$/, "Raging Thrust damage"], [/\bDemihuman\b/, "Demi-Human"],
  [/^(?:ATK|Physical damage)(?= against )/i, "Physical damage"],
  [/^(?:MATK|Magical damage)(?= against )/i, "Magic damage"],
  [/^Damage (?:from|taken from all) monsters$/i, "Damage taken from monsters"],
  [/^Damage to monsters$/i, "Damage against all monsters"],
  [/\bboss monsters?$/i, "bosses"], [/\bdragons$/, "Dragon monsters"],
  [/\bShadow(?= (?:attacks|monsters?|magic damage)$)/, "Dark"]];

/** Bonuses, and after them something that can't be added up: a cooldown, a chance or a sentence. */
const WITH_REST = /^(.+? [+-]\d+%?), ((?:cooldown|\d+% chance|[A-Z](?![^,:]* [+-]\d)).*)$/;

/** What several effects, each with where it's from, add up to: the same bonuses summed, in the order they first come,
 * and the effects that can't be, such as chances, as they are. Effects that don't count now are left out, and one that
 * several pieces of a set give counts once. */
export function gearTotals(effects: [string, GearEffect][]) {
  const sums = new Map<string, { label: string; sum: number; unit: string }>();
  const others: [string, string][] = [];
  const sets = new Set<string>();
  for (const [from, effect] of effects) {
    const text = effectText(effect);
    if (!effect.on || sets.has(text)) continue;
    if (/pieces/.test(effect.when)) sets.add(text);
    const body = effectText({ ...effect, when: "" });
    const all = plainBonuses(body);
    const [, first, rest] = all ? [] : WITH_REST.exec(body) ?? [];
    const bonuses = all ?? (first && plainBonuses(first));
    // An amount that still says "For each" comes several times.
    if (bonuses && !/For each/.test(effect.when)) {
      for (const [, name, amount, unit] of bonuses) {
        const label = SAME_BONUS.reduce((text, [other, own]) => text.replace(other, own), name);
        const key = label.toLowerCase() + unit;
        const total = sums.get(key) ?? { label: label[0].toUpperCase() + label.slice(1), sum: 0, unit };
        sums.set(key, { ...total, sum: total.sum + Number(amount) });
      }
      const skill = bonuses[0][1].replace(/ damage$/, "");
      if (rest) others.push([from, effect.when + rest.replace(/^cooldown/, `${skill} cooldown`)]);
    } else others.push([from, text]);
  }
  const totals = [...sums.values()].filter(({ sum }) => sum)
    .map(({ label, sum, unit }) => `${label} ${sum > 0 ? "+" : ""}${sum}${unit}`);
  return { totals, others };
}

/**
 * What an item gains from being refined to +`level`, as text: ATK by its weapon level, with the most a hit adds on top
 * past refine.yml's safe level for that weapon level, or DEF (on shadow gear, what its own bonuses for each level come
 * to instead), and on a unique or mythic what its own and rolled bonuses gain, all but proc and autospell chances
 * (script_refine_scaled). Empty at +0 or for an item that can't be refined.
 */
export function refineGain(data: CraftingData, db: Database, itemId: number, level: number) {
  const item = db.item.get(itemId);
  if (!level || !item?.refineable) return "";
  const { armor, weapon, weaponRandom } = data.refine.bonus;
  const gains = [];
  if (item.type === "Weapon") {
    const random = weaponRandom[item.weaponLevel! - 1][level] / 100;
    gains.push(`+${weapon[item.weaponLevel! - 1][level] / 100} ATK${random ? ` (up to ${random} more a hit)` : ""}`);
  } else if (item.type === "ShadowGear") {
    gains.push(...ownEffects(data, item, 0, level).filter(({ parts }) => parts.some((part) => typeof part !== "string"))
      .map(effectText));
  } else gains.push(`+${armor[level] / 100} DEF`);
  const scale = refineScale(data, itemId, level);
  if (scale) {
    const original = originalOf(data, itemId);
    const rolled = rolledScaleMax(original, db.item.get(original)?.level ?? 0);
    gains.push(`+${scale - 100}% to its own bonuses${scale > rolled && rolled > 100 ? ` and +${rolled - 100}% to its `
      + "rolled ones" : ""} (proc and autospell chances stay the same)`);
  }
  return gains.join(", ");
}

/** The trades the Crafting page sends. */
export type TradeKind = "ShardBuy" | "ShardUp" | "StoneSell" | "StoneMarks";

/** Whether a web request's kind is a trade. */
export const isTrade = (kind: string): kind is TradeKind =>
  ["ShardBuy", "ShardUp", "StoneSell", "StoneMarks"].includes(kind);

/** Whether a web request's kind is one the Crafting page lists: a trade, a unique bought with Marks, a refine, a fusion,
 * a re-forge, a card pull, a salvage or a shard spent on gear. */
export const isCrafting = (kind: string) => isTrade(kind) || kind === "UniqueBuy"
  || ["UniqueRank", "UniqueMerge", "Reforge", "Refine", "Fuse", "PullCards", "Salvage", "SalvageOne", "Craft", "CraftKeep"]
    .includes(kind);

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
  // A Foxtail staff with no MATK is a ranged weapon.
  if (RANGED.includes(item.sub ?? "") || (item.sub === "Staff" && !item.matk)) return 1;
  return MAGIC.includes(item.sub ?? "") ? 2 : 0;
}

/** The first of the ten element catalysts among the crafting data's catalysts, after the ten races' (crafting.txt). */
export const ELEMENTS = 10;

/**
 * The options of a catalyst's group, or null for two that don't go together (F_CatalystGroup). `second` is the catalyst
 * used with it, or -1: another of the same keeps the group and makes it likelier, and an element's with a Skill Catalyst
 * leaves the group's options for skills of that element (#233). Both are indexes into the crafting data's catalysts.
 */
export function catalystGroup(data: CraftingData, catalyst: number, second = -1) {
  const [, group] = data.catalysts[catalyst];
  if (second < 0 || second === catalyst) return group;
  const element = second - ELEMENTS;
  const skill = group.some((option) => data.skillOptions[option]);
  return skill && element >= 0 && element < 10 ? group.filter((option) => data.skillOptions[option]?.[1] === element)
    : null;
}

/** Whether a bonus rolls for a job: a skill bonus only for its class line's (F_SkillFits), any other for all. */
export const fitsJob = (data: CraftingData, option: number, job: number) => {
  const skill = data.skillOptions[option];
  return !skill || data.skillLines[skill[0]].includes(job);
};

/**
 * The options of a catalyst group that an item with the options `held` can still roll for a character of `job`
 * (F_GroupPick): ones its pool rolls and it doesn't have, of a family it holds none of when the family allows only one,
 * that fit the job.
 */
export function openOptions(data: CraftingData, pool: number, held: number[], group: number[], job: number) {
  return group.filter((option) => {
    const family = data.families.find((f) => f.options.includes(option));
    return !!family && family.weights[pool] > 0 && !held.includes(option) && fitsJob(data, option, job)
      && !(family.exclusive && family.options.some((o) => held.includes(o)));
  });
}

/** One or two catalysts to use with a shard, as indexes into the crafting data's catalysts, and how many bonuses their
 * group can still give. */
export interface CatalystChoice { catalysts: number[]; options: number }

/** A catalyst choice as a form and F_WebCraft write it: "20", or "20+13" for two. */
export const catalystKey = ({ catalysts }: CatalystChoice) => catalysts.join("+");

/** How many new bonuses in three come from the catalysts' group: two of the same double it. */
export const catalystThirds = (catalyst: number, second: number) => (catalyst === second ? 2 : 1);

/** What the Artificer can do with shards to a worn item that isn't corrupted (crafting.txt). */
export interface CraftChoices {
  /** The shards that work on it now: the Awakening, Growth, Ascension, Turmoil and Radiant Shards F_CraftRule allows
   * when its power isn't set, or a Radiant Shard on a unique that can still raise a bonus (F_RerollUnique); then a
   * Corruption Shard when it has room for one, and a Socket Shard when it can take another card slot. */
  shards: number[];
  /** A bonus lock's price, when it has 2 or more bonuses for a Turmoil or Radiant Shard to leave one alone; else
   * null. */
  lockPrice: number | null;
  /** The catalysts the character has, alone and in twos, whose group it can still roll. */
  catalysts: CatalystChoice[];
  /** The offering's price, when it can still roll from the offering's group; else null. */
  offering: number | null;
}

/** How many of an item `character` has in its bag, Kafra storage and lockers, as F_Have counts them. */
export const haveIn = (holdings: ItemHolding[], character: AccountCharacter) => (id: number) => holdings
  .filter((h) => h.itemId === id && (h.place === "storage" || h.place === "locker"
    || (h.place === "inventory" && h.character === character.name))).reduce((sum, h) => sum + h.amount, 0);

/** A pick of three waiting for the player's choice (F_CraftApply's CraftOffer): the item it's for, the bonus that goes to
 * make room as [option, value], or null for none, and the bonuses found. */
export interface CraftOffer { item: number; lost: [number, number] | null; bonuses: [number, number][] }

/** The pick of three in a character's CraftOffer variable, or null when none waits. */
export function craftOffer(saved: number[] | undefined): CraftOffer | null {
  if (!saved?.[0]) return null;
  // A 0, such as a weapon element's value, isn't saved.
  const at = (i: number) => saved[i] ?? 0;
  return { item: at(0), lost: at(1) ? [at(3), at(4)] : null,
    bonuses: Array.from({ length: at(2) }, (_, i) => [at(5 + 2 * i), at(6 + 2 * i)]) };
}

/** The Artificer's choices for an item a character of `job` wears, with `have` counting a catalyst as haveIn does. */
export function craftChoices(data: CraftingData, db: Database, stack: ItemStack, job: number,
  have: (id: number) => number): CraftChoices | null {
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
  const tier = itemTier(data, db, stack.itemId, stack.step);
  const pool = affixPool(db, stack.itemId);
  const held = stack.options.map(([option]) => option);
  const catalysts = data.catalysts.flatMap(([id], first) => {
    if (!have(id)) return [];
    const seconds = data.catalysts.flatMap(([other], second) =>
      (have(other) > Number(other === id) && catalystGroup(data, first, second) ? [second] : []));
    return [[first], ...seconds.map((second) => [first, second])];
  }).map((pair) => ({ catalysts: pair,
    options: openOptions(data, pool, held, catalystGroup(data, pair[0], pair[1]) ?? [], job).length }))
    .filter(({ options }) => options);
  return {
    shards,
    lockPrice: count >= 2 ? data.lockPrices[tier - 1] * 2 ** Math.min(stack.locks, 10) : null,
    catalysts,
    offering: openOptions(data, pool, held, data.offering.options, job).length ? data.offering.prices[tier - 1] : null,
  };
}

/** Whether an item is worn, a favorite, refined, re-forged, carded or rented, which keeps it from being used up
 * (F_EntryUsed). */
const isUsed = (stack: ItemStack) => !!(stack.equip || stack.favorite || stack.refine || stack.step
  || stack.cards.some(Boolean) || stack.rental);

/** The reasons that hold, as a list such as "worn, refined to +7". */
const notes = (...reasons: unknown[]) => reasons.filter(Boolean).join(", ");

/**
 * The Shard Dust the Salvager gives for a carried item (F_SalvageYield): its tier times 1 plus its bonuses, twice that
 * for a Masterwork; 0 when it isn't the loot's or is worn, a favorite, refined, re-forged, carded or rented. With
 * `bulk`, 0 for a Masterwork too, since the Salvager takes those one at a time.
 */
export function salvageYield(data: CraftingData, db: Database, stack: ItemStack, bulk = false) {
  const id = originalOf(data, stack.itemId); // a socketed Masterwork as its piece
  const base = data.salvage.masterworks.includes(id) ? 2 : data.salvage.bases.includes(id) ? 1 : 0;
  if (!base || (bulk && base === 2) || isUsed(stack)) return 0;
  return itemTier(data, db, id, 0) * base * (1 + stack.options.length);
}

/** A carried item with a bonus to give, each with the value it would have (F_FuseValue). */
export interface FuseSource { stack: ItemStack; bonuses: [number, number][] }

/** A place a moved bonus can go in a worn item, 0 for its first bonus or fusion slot, and the bonus it replaces there. */
export interface FusePlace { place: number; held?: [number, number] }

/** What moving a bonus into a worn item takes: the zeny and Shard Dust, the places it can go, and the carried items that
 * fit. `endgame` is an endgame unique, which takes it into a fusion slot. */
export interface FuseChoices { endgame: boolean; price: number; dust: number; places: FusePlace[]; sources: FuseSource[] }

/** Whether an item is an endgame unique, which has fusion slots instead of rolled bonuses (F_IsEndgame). */
export const isEndgame = (data: CraftingData, db: Database, id: number) =>
  within(originalOf(data, id), data.uniques) && (db.item.get(id)?.level ?? 0) >= data.tierLevels[0];

/** The slots an item goes in, a two-slot one's as both. */
const places = (item: DbItem) => item.locations?.flatMap((place) => place === "Both_Accessory"
  ? ["Right_Accessory", "Left_Accessory"] : place === "Both_Hand" ? ["Right_Hand", "Left_Hand"] : [place]) ?? [];

/**
 * What the Artisan can move into a worn item (F_Fuse): null for a corrupted item (F_FuseRefusal), gear with no bonus to
 * replace, and anything else whose power is set but an endgame unique. An endgame unique's second fusion slot opens at
 * +20 once the first is filled; other gear with a moved bonus can only replace that one (F_FusePlaces). Each source is an
 * identified item with bonuses that the Salvager would take, of the item's type and slot (F_FuseFits).
 */
export function fuseChoices(data: CraftingData, db: Database, stack: ItemStack, inventory: ItemStack[]):
  FuseChoices | null {
  const worn = db.item.get(stack.itemId);
  const endgame = isEndgame(data, db, stack.itemId);
  const corrupted = ({ options }: ItemStack) => options.some(([option]) => within(option, data.corruptions));
  if (!worn || corrupted(stack)
    || (!endgame && (isFixed(data, originalOf(data, stack.itemId)) || !stack.options.length))) return null;
  const tier = itemTier(data, db, stack.itemId, stack.step);
  const share = stepRange(data, stack.step);
  const sources = inventory.flatMap((source) => {
    const item = db.item.get(source.itemId);
    if (!item || !source.identified || !salvageYield(data, db, source) || item.type !== worn.type
      || (!endgame && corrupted(source)) || !places(item).some((place) => places(worn).includes(place))) return [];
    const bonuses = source.options.flatMap(([option, value]): [number, number][] => {
      const family = data.families.find((f) => f.options.includes(option));
      // Only an endgame unique takes an Essence's bonus, which no pool rolls (F_FuseValue).
      const most = family && (endgame || family.weights.some(Boolean)) ? Math.min(value, dropRange(family, tier, share)[1]) : 0;
      return most ? [[option, most]] : [];
    });
    return bonuses.length ? [{ stack: source, bonuses }] : [];
  });
  const open = endgame ? (stack.refine >= 20 && stack.options.length ? [0, 1] : [0])
    : stack.moved >= 0 ? [stack.moved] : stack.options.slice(0, 4).map((_, i) => i);
  return { endgame, price: data.lockPrices[tier - 1] * (endgame ? 1 : data.move.locks),
    dust: endgame ? 0 : tier * data.move.dust, places: open.map((place) => ({ place, held: stack.options[place] })),
    sources };
}

/** How far a gear step's affix ranges lie from tier 5's to tier 6's, in % (db/gear_steps.yml). */
const stepRange = (data: Pick<CraftingData, "steps">, step: number) => data.steps[step - 1]?.range ?? 0;

/** The gear step an item goes to when it's re-forged (F_NextStep): undefined when it's at the last one or can't be
 * re-forged. */
function nextStep(data: CraftingData, db: Database, stack: ItemStack): GearStep | undefined {
  const type = db.item.get(stack.itemId)?.type;
  if (type !== "Weapon" && type !== "Armor") return undefined;
  const original = originalOf(data, stack.itemId);
  if (isEndgame(data, db, original)) {
    return data.steps[Math.max(stack.step, firstStep(original, db.item.get(original)?.level ?? 0))];
  }
  if (isFixed(data, original) && !data.reforged.includes(original)) return undefined;
  return data.steps[stack.step];
}

/** The kind of slot a weapon or armor goes in, as #ReforgeBest counts them (F_GearKind): 0 a weapon, 1 a shield, 2 body
 * armor, 3 a garment, 4 shoes, 5 headgear and 6 an accessory. */
function gearKind(item: DbItem) {
  if (item.type === "Weapon") return 0;
  const kind = [["Left_Hand"], ["Armor"], ["Garment"], ["Shoes"], ["Head_Top", "Head_Mid", "Head_Low"]]
    .findIndex((group) => places(item).some((place) => group.includes(place)));
  return kind < 0 ? 6 : kind + 1;
}

/** A rolled or fused bonus's value once its item goes from tier `tier` at gear step `from` to step `to` (F_StepValue):
 * it keeps its place in the range, up to the best a shard can make there, and never falls. */
export function stepValue(data: Pick<CraftingData, "families" | "steps">, tier: number, from: number, to: number,
  option: number, value: number) {
  const family = data.families.find((f) => f.options.includes(option));
  if (!family) return value;
  const [low, high] = dropRange(family, tier, stepRange(data, from));
  const share = stepRange(data, to);
  const [newLow, newHigh] = dropRange(family, 5, share);
  if (high <= low) return value;
  const next = value < low ? Math.trunc((value * newLow + Math.trunc(low / 2)) / low)
    : newLow + Math.trunc(((value - low) * (newHigh - newLow) + Math.trunc((high - low) / 2)) / (high - low));
  return Math.max(Math.min(next, craftedRange(family, 5, share)[1]), value);
}

/** What re-forging a worn item does: the step it goes to, the stones it takes and whether that's the half price, the %
 * its base stats and a unique's own bonuses go from and to, each rolled or fused bonus with its new value, and the level
 * wearing it then takes. */
export interface ReforgeReview { to: GearStep; stones: number; half: boolean; stats: [number, number];
  own: [number, number] | null; bonuses: [option: number, from: number, to: number][]; level: number }

/** Skyfall's gear step, which takes one stone fewer (F_ReforgeStones) on an account the giants favor: #ReforgeBest[7]. */
const GIANTS = { step: 5, favor: 7 };

/**
 * Re-forging a worn item (F_Reforge) on an account whose best step by kind of slot is `best`: null when the Artisan
 * can't. Gear needs a rolled bonus. An Act unique's rolls grow with its own bonuses, so only other gear's are listed.
 */
export function reforgeReview(data: CraftingData, db: Database, stack: ItemStack, best: number[], rank = 0):
  ReforgeReview | null {
  const to = nextStep(data, db, stack);
  const item = db.item.get(stack.itemId);
  if (!to || !item) return null;
  const original = originalOf(data, stack.itemId);
  const { fixed, bonuses } = reviewGear(data, db, stack);
  if (!fixed && !bonuses.length) return null;
  const half = (best[gearKind(item)] ?? 0) >= to.step;
  const full = to.stones - (to.step === GIANTS.step && best[GIANTS.favor] ? 1 : 0);
  const tier = itemTier(data, db, original, stack.step);
  const own = (step: number) => stepScale(data.steps, original, item.level ?? 0, step, ranked(db, original, rank));
  const stats = (step: number) => stepStats(data.steps, original, item.level ?? 0, step);
  return { to, half, level: Math.max(item.level ?? 0, to.level), stones: half ? Math.trunc(to.stones / 2) : full,
    stats: [stats(stack.step), stats(to.step)], own: fixed ? [own(stack.step), own(to.step)] : null,
    bonuses: fixed && !isEndgame(data, db, original) ? [] : stack.options.map(([option, value]) =>
      [option, value, stepValue(data, tier, stack.step, to.step, option, value)]) };
}

/** A carried item's bonuses as F_WebFuse takes them (F_EntryBonuses). */
export const entryBonuses = (stack: ItemStack) =>
  stack.options.map(([option, value]) => `${option}:${value} `).join("");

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
  const quick = count * baseLevel * baseLevel * data.pull.extractRate;
  return { count, quick, safe: quick * data.pull.safeFactor };
}

/**
 * Refining an item at +`level` as F_WebRefine does: one level, or with `go` every level up to the safe level in one
 * go. Gives the level it reaches, how many stones of each tier (an index into materials.stones) and how much zeny it
 * takes, its chance after `fails` failures in a row (100 for a try that can't fail),
 * and the level a failure with no Warding Seal leaves it at, or null when the Refiner can't.
 */
export function refineTry(data: CraftingData, level: number, go: boolean, fails = 0) {
  const { chance, stoneTier, stoneCount, fee, safe, pity } = data.refine;
  if (level >= chance.length - 1 || (go && level + 1 >= safe)) return null;
  const to = go ? safe : level + 1;
  const stones: number[] = [];
  let zeny = 0;
  for (let l = level + 1; l <= to; l++) {
    stones[stoneTier[l]] = (stones[stoneTier[l]] ?? 0) + stoneCount[l];
    zeny += fee * l * l;
  }
  return { to, stones, zeny, chance: Math.min(100, chance[to] + pity * fails),
    failsTo: Math.max(level - 1, Math.min(level, safe)) };
}

/** The Tempering Stones that pay for a tier: its own, or past +10 any third-class band's. */
export const tierStones = ({ materials: { stones }, refine: { bandTier } }: CraftingData, tier: number) =>
  tier < bandTier ? [stones[tier]] : stones.slice(bandTier);

/** What the Refiner trades and its price in Shard Dust, as [item, price]. It buys them back for half. */
export const refinerGoods = ({ materials: { stones, seal }, refine: { dust } }: CraftingData): [number, number][] =>
  [...stones, seal].map((id, i) => [id, dust[i]]);

/**
 * A trade on the portal: `amount` of `item`, a shard or one of the Refiner's goods, for Shard Dust (F_WebShardBuy),
 * `amount` of the shard after `item` in the Shard Exchange's line for some of `item` (F_WebShardUp), the Shard Dust the
 * Refiner gives for `amount` of its goods (F_WebStoneSell), or `amount` of a third-class band's stones for Marks
 * (F_WebStoneMarks). Gives what it gets and how many, and what it costs (`give` is null for Marks), or null when nobody
 * makes that trade.
 */
export function craftTrade(data: CraftingData, kind: TradeKind, item: number, amount: number) {
  if (!Number.isInteger(amount) || amount < 1 || amount > data.tradeMost) return null;
  if (kind === "ShardBuy") {
    const price = [...data.dustPrices, ...refinerGoods(data)].find(([id]) => id === item)?.[1];
    return price === undefined ? null : { get: item, amount, give: data.materials.dust, cost: price * amount };
  }
  if (kind === "StoneSell") {
    const price = refinerGoods(data).find(([id]) => id === item)?.[1];
    return price === undefined ? null
      : { get: data.materials.dust, amount: Math.floor(price / 2) * amount, give: item, cost: amount };
  }
  if (kind === "StoneMarks") {
    return data.materials.stones.indexOf(item) < data.refine.bandTier ? null
      : { get: item, amount, give: null, cost: data.refine.stoneMarks * amount };
  }
  const { line, cost } = data.tradeUp;
  const step = line.indexOf(item);
  return step < 0 || step === line.length - 1 ? null : { get: line[step + 1], amount, give: item, cost: cost * amount };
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

/** A family's range at a tier when a monster drops it. A gear step's lies `share` % of the way from tier 5's to tier 6's,
 * and past 100% it goes on beyond tier 6's, which gear of tier 6 grows by too (F_RangeEnd). */
export function dropRange({ ranges }: AffixFamily, tier: number, share = 0): [number, number] {
  const past = tier === 5 ? share : tier === 6 ? Math.max(share - 100, 0) : 0;
  const end = (at: number) => ranges[at]
    + (past ? Math.trunc((ranges[10 + at % 2] - ranges[8 + at % 2]) * past / 100) : 0);
  return [end((tier - 1) * 2), end((tier - 1) * 2 + 1)];
}

/** A family's range at a tier, or a gear step's `share`, when a shard adds or rerolls it (F_BonusValue): from the middle
 * of the drop range to a quarter above its top. */
export function craftedRange(family: AffixFamily, tier: number, share = 0): [number, number] {
  const [low, high] = dropRange(family, tier, share);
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
 * catalyst group `group` (F_AddBonuses and F_GroupPick): `thirds` rolls in three pick one of the group's options the
 * pool rolls, the rest roll as usual. `options` gives the same for each of those options; with none (`options` empty),
 * the Artisan doesn't offer the catalyst. With a `job`, only the bonuses that roll for it count.
 */
export function poolShares(data: CraftingData, pool: number, group: number[] = [], thirds = 1,
  job: number | null = null) {
  const rolled = data.families.map((family) => ({ ...family,
    options: family.options.filter((option) => job === null || fitsJob(data, option, job)) }))
    .filter((family) => family.weights[pool] > 0 && family.options.length);
  const total = rolled.reduce((sum, family) => sum + family.weights[pool], 0);
  const open = group.flatMap((option) => {
    const family = rolled.find((f) => f.options.includes(option));
    return family ? [{ option, family }] : [];
  });
  const withCatalyst = (share: number, picked: number) =>
    (open.length ? picked / open.length * thirds / 3 + share * (3 - thirds) / 3 : share);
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
