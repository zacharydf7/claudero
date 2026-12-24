// The damage layers gear and account bonuses feed, the ones PROGRESSION.md caps per band: each is a % the build adds,
// read from its bonus totals the way battle_calc_cardfix and the damage formula read them.

import { SIZES } from "./game.ts";
import type { Bonuses, Status } from "./status.ts";

export type Layer = {
  key: string;
  label: string;
  /** Physical or magic damage, or damage taken. */
  kind: "physical" | "magic" | "defense";
};

export const LAYERS: Layer[] = [
  { key: "race", label: "Race damage", kind: "physical" },
  { key: "size", label: "Size damage", kind: "physical" },
  { key: "element", label: "Element damage", kind: "physical" },
  { key: "boss", label: "Boss damage", kind: "physical" },
  { key: "skill", label: "Skill damage", kind: "physical" },
  { key: "atkRate", label: "ATK %", kind: "physical" },
  { key: "range", label: "Melee or ranged damage", kind: "physical" },
  { key: "critDamage", label: "Critical damage", kind: "physical" },
  { key: "patk", label: "P.ATK", kind: "physical" },
  { key: "magicRace", label: "Magic race damage", kind: "magic" },
  { key: "magicSize", label: "Magic size damage", kind: "magic" },
  { key: "magicElement", label: "Magic element damage", kind: "magic" },
  { key: "magicBoss", label: "Magic boss damage", kind: "magic" },
  { key: "magicSkillElement", label: "Spell element damage", kind: "magic" },
  { key: "matkRate", label: "MATK %", kind: "magic" },
  { key: "smatk", label: "S.MATK", kind: "magic" },
  { key: "subRace", label: "Race reduction", kind: "defense" },
  { key: "subElement", label: "Element reduction", kind: "defense" },
  { key: "subSize", label: "Size reduction", kind: "defense" },
  { key: "subBoss", label: "Boss reduction", kind: "defense" },
  { key: "melee", label: "Melee reduction", kind: "defense" },
  { key: "ranged", label: "Ranged reduction", kind: "defense" },
  { key: "magicReduction", label: "Magic reduction", kind: "defense" },
];

/** The bonus each layer reads, by name: the layer its cap comes from. */
export const LAYER_OF: Record<string, string> = { bAddRace: "race", bAddSize: "size", bAddEle: "element",
  bAddClass: "boss", bSkillAtk: "skill", bAtkRate: "atkRate", bShortAtkRate: "range", bLongAtkRate: "range",
  bCritAtkRate: "critDamage", bPAtk: "patk", bSMatk: "smatk", bMagicAddRace: "magicRace",
  bMagicAddSize: "magicSize", bMagicAddEle: "magicElement",
  bMagicAddClass: "magicBoss", bMagicAtkEle: "magicSkillElement", bMatkRate: "matkRate", bSubRace: "subRace",
  bSubEle: "subElement", bSubSize: "subSize", bSubClass: "subBoss", bNearAtkDef: "melee", bLongAtkDef: "ranged",
  bMagicAtkDef: "magicReduction" };

/** What a layer is measured against: a monster's race, size and element, or "All" for any monster. */
export type LayerTarget = { race: string; size: string; element: string };

const RACES = ["Formless", "Undead", "Brute", "Plant", "Insect", "Fish", "Demon", "DemiHuman", "Angel", "Dragon"];
const ELEMENTS = ["Neutral", "Water", "Earth", "Fire", "Wind", "Poison", "Holy", "Dark", "Ghost", "Undead"];

/**
 * The bonus for a target, or the best over every target when none is given, with its catch-all added. A target of
 * "All" reads the catch-all alone.
 */
function pick(b: Bonuses, name: string, prefix: string, all: string, values: readonly string[], value?: string): number {
  const one = (v: string) => v === "All" ? b.get(name, all) : b.with(name, `${prefix}${v}`, all);
  return value !== undefined ? one(value) : Math.max(...values.map(one));
}

/** The highest bonus with this name for any target, as bSkillAtk's skills. */
function best(b: Bonuses, name: string): number {
  return Math.max(0, ...[...b.sums.keys()].filter((key) => key.startsWith(`${name}|`))
    .map((key) => b.get(name, key.slice(name.length + 1))));
}

/** Each layer's value for a status, against a target or at its best. The boss layers always read against bosses. */
export function layerValues(status: Status, target?: LayerTarget): Record<string, number> {
  const b = status.bonuses;
  return {
    race: pick(b, "bAddRace", "RC_", "RC_All", RACES, target?.race),
    size: pick(b, "bAddSize", "Size_", "Size_All", SIZES, target?.size),
    element: pick(b, "bAddEle", "Ele_", "Ele_All", ELEMENTS, target?.element),
    boss: b.with("bAddClass", "Class_Boss", "Class_All"),
    skill: best(b, "bSkillAtk"),
    atkRate: status.atkRate,
    range: status.ranged ? b.get("bLongAtkRate") : b.get("bShortAtkRate"),
    critDamage: b.get("bCritAtkRate"),
    patk: b.get("bPAtk"),
    magicRace: pick(b, "bMagicAddRace", "RC_", "RC_All", RACES, target?.race),
    magicSize: pick(b, "bMagicAddSize", "Size_", "Size_All", SIZES, target?.size),
    magicElement: pick(b, "bMagicAddEle", "Ele_", "Ele_All", ELEMENTS, target?.element),
    magicBoss: b.with("bMagicAddClass", "Class_Boss", "Class_All"),
    magicSkillElement: pick(b, "bMagicAtkEle", "Ele_", "Ele_All", ELEMENTS),
    matkRate: b.get("bMatkRate"),
    smatk: b.get("bSMatk"),
    subRace: pick(b, "bSubRace", "RC_", "RC_All", RACES, target?.race),
    subElement: pick(b, "bSubEle", "Ele_", "Ele_All", ELEMENTS, target?.element),
    subSize: pick(b, "bSubSize", "Size_", "Size_All", SIZES, target?.size),
    subBoss: b.with("bSubClass", "Class_Boss", "Class_All"),
    melee: b.get("bNearAtkDef"),
    ranged: b.get("bLongAtkDef"),
    magicReduction: b.get("bMagicAtkDef"),
  };
}
