// A saved character as a calculator build: its char row, equipped inventory and learned skills, as the game's tables
// hold them.

import type { Game } from "./game.ts";
import type { Build, Equipped, Slot } from "./status.ts";

/** Each slot's bit in inventory.equip (enum equip_pos in src/common/mmo.hpp). */
export const EQUIP_BITS: Record<Slot, number> = {
  EQI_HEAD_LOW: 0x1, EQI_HAND_R: 0x2, EQI_GARMENT: 0x4, EQI_ACC_R: 0x8, EQI_ARMOR: 0x10, EQI_HAND_L: 0x20,
  EQI_SHOES: 0x40, EQI_ACC_L: 0x80, EQI_HEAD_TOP: 0x100, EQI_HEAD_MID: 0x200, EQI_AMMO: 0x8000,
  EQI_SHADOW_ARMOR: 0x10000, EQI_SHADOW_WEAPON: 0x20000, EQI_SHADOW_SHIELD: 0x40000, EQI_SHADOW_SHOES: 0x80000,
  EQI_SHADOW_ACC_R: 0x100000, EQI_SHADOW_ACC_L: 0x200000,
};

export type CharacterRow = {
  class: number;
  base_level: number;
  job_level: number;
  str: number;
  agi: number;
  vit: number;
  int: number;
  dex: number;
  luk: number;
  pow: number;
  sta: number;
  wis: number;
  spl: number;
  con: number;
  crt: number;
};

export type InventoryRow = {
  nameid: number;
  equip: number;
  refine: number;
  enchantgrade?: number;
  card0: number;
  card1: number;
  card2: number;
  card3: number;
  [option: `option_id${number}` | `option_val${number}`]: number;
};

export type SkillRow = { id: number; lv: number };

/** The slot an equipped item sits in: a two-handed weapon covers both hands and counts as the right one. */
export function slotOf(equip: number): Slot | undefined {
  return (Object.entries(EQUIP_BITS) as Array<[Slot, number]>).find(([, bit]) => equip & bit)?.[0];
}

export function buildFromRows(game: Game, row: CharacterRow, inventory: InventoryRow[], skills: SkillRow[]): Build {
  const equipment: Equipped[] = [];
  for (const item of inventory) {
    const slot = slotOf(item.equip);
    if (!slot || !game.items.has(item.nameid)) continue;
    const options = [0, 1, 2, 3, 4, 5].map((i) => ({ id: item[`option_id${i}`], value: item[`option_val${i}`] }))
      .filter((option) => option.id > 0);
    const cards = [item.card0, item.card1, item.card2, item.card3].filter((card) => game.items.get(card)?.type === "Card");
    equipment.push({ slot, item: item.nameid, refine: item.refine, step: item.enchantgrade, cards, options });
  }
  const learned: Record<string, number> = {};
  for (const skill of skills) {
    const name = game.skills.get(skill.id)?.name;
    if (name) learned[name] = skill.lv;
  }
  return {
    job: row.class, baseLevel: row.base_level, jobLevel: row.job_level, skills: learned, equipment,
    stats: { str: row.str, agi: row.agi, vit: row.vit, int: row.int, dex: row.dex, luk: row.luk, pow: row.pow,
      sta: row.sta, wis: row.wis, spl: row.spl, con: row.con, crt: row.crt },
  };
}
