// Writes the bands' caps as db/layer_caps.yml, which the map server reads (LayerCapDatabase in src/map/status.cpp).

import { ACCOUNT_CAP } from "./status.ts";

/** A layer's name in layer_caps.yml. The boss layers cap bonuses against any class of monster. */
const nameOf = (key: string) => (key[0].toUpperCase() + key.slice(1)).replace("Boss", "Class");

const HEADER = `# The most each damage and reduction layer counts for, in %, by band (PROGRESSION.md, Power and caps). Written by
# portal/src/calc/report.ts from the band benchmarks, beside portal/src/calc/caps.json: don't edit it.
#
# - Level             The band's first base level. A character uses the row with the highest level it has reached.
#   Race to MatkRate  Gear's bonuses, cards and affixes included, against one target (src/map/status.hpp has the list).
#   SubRace to MagicReduction  The same for damage taken.
#   AccountDamage     What all account bonuses add to damage together, and to effective HP below.
#   AccountToughness

Header:
  Type: LAYER_CAP_DB
  Version: 1

Body:
`;

export function capsYaml(bands: Array<{ name: string; minLevel: number; caps: Record<string, number> }>): string {
  const rows = bands.map(({ name, minLevel, caps }) => {
    const layers = Object.entries(caps).map(([key, cap]) => `    ${nameOf(key)}: ${cap}\n`);
    return `  # ${name}\n  - Level: ${minLevel}\n${layers.join("")}` +
      `    AccountDamage: ${ACCOUNT_CAP}\n    AccountToughness: ${ACCOUNT_CAP}\n`;
  });
  return HEADER + rows.join("");
}
