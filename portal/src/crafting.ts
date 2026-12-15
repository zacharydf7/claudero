import { readFileSync } from "node:fs";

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
  /** By target level 0 to 10: the chance and the Tempering Stone (an index into materials.stones). Each try costs
   * `fee` times the square of the target level; up to `safe` it always works. */
  refine: { chance: number[]; stoneTier: number[]; fee: number; safe: number };
}

export function loadCrafting(): CraftingData {
  return JSON.parse(readFileSync(new URL("./crafting.json", import.meta.url), "utf8"));
}

/** The pools bonuses roll from, by F_AffixPool's numbers. */
export const POOLS = ["Melee weapons", "Ranged weapons", "Magic weapons", "Armor", "Accessories", "Fang Charms",
  "Ward Charms", "Heart Charms", "Stride Charms", "Whisper Charms", "Star Charms"];

/** Every material the crafting hub counts: shards, Shard Dust, Essences, Tempering Stones, the Warding Seal and the
 * catalysts. */
export const materialIds = ({ materials: { shards, dust, essences, stones, seal }, catalysts }: CraftingData) =>
  [...shards, dust, ...essences, ...stones, seal, ...catalysts.map(([id]) => id)];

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
