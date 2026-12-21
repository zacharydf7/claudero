// The shadow sets (deploy/uniques/spec.py, PROGRESSION.md phase 3b), for the pace report and the balance gate.

/**
 * Each shadow set (deploy/uniques/spec.py) with the band it drops in, what it's for and the classes it's for. Damage sets
 * are measured by kill speed, survival sets by EHP, since the calculator has no healing. Arch Bishops are support, so the
 * magic set leaves them out.
 */
export const SHADOW_SETS = [
  { name: "Warcry Shadows", band: "tidefall", items: [62047, 62048, 62049], role: "damage",
    jobs: ["Rune_Knight", "Ranger", "Guillotine_Cross", "Sura", "Mechanic", "Shadow_Chaser", "Rebellion", "Genetic"] },
  { name: "Spellweave Shadows", band: "tidefall", items: [62050, 62051, 62052], role: "damage",
    jobs: ["Warlock", "Sorcerer", "Soul_Reaper"] },
  { name: "Bastion Shadows", band: "tidefall", items: [62053, 62054, 62055], role: "survival",
    jobs: ["Royal_Guard", "Rune_Knight", "Sura"] },
  { name: "Mending Shadows", band: "tidefall", items: [62056, 62057, 62058], role: "survival",
    jobs: ["Arch_Bishop", "Minstrel", "Wanderer"] },
] as const;
