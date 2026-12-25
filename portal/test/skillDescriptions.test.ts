import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { type Target, targetOf } from "../src/calc/battle.ts";
import { atLevel, Game } from "../src/calc/game.ts";
import { SKILLS } from "../src/calc/skills.ts";
import { type Build, computeStatus } from "../src/calc/status.ts";

const FILE = "../../client-patch/data/luafiles514/lua files/skillinfoz/skilldescript.lub";
const NO_STATS = { str: 0, agi: 0, vit: 0, int: 0, dex: 0, luk: 0, pow: 0, sta: 0, wis: 0, spl: 0, con: 0, crt: 0 };
const game = Game.load();
// Of no race, so no skill favors it, and Small, the only size SL_STIN damages.
const MONSTER = { ...targetOf(game.monster(1002)), race: "None", size: "Small" };

/** `later` is a hit after the first, which the calculator keeps as the skill's second hit, or under its name with _ATK if
 * it's a skill of its own. */
type Condition = { sc?: string; target?: Partial<Target>; weapon?: string; later?: boolean };

/** What the descriptions say beside a number that only sometimes applies, for what the calculator can turn on. */
const CONDITIONS: Record<string, Condition> = {
  "Hidden Card: Revolver": { sc: "SC_HIDDEN_CARD", weapon: "Revolver" },
  "Hidden Card: Rifle": { sc: "SC_HIDDEN_CARD", weapon: "Rifle" },
  "Hidden Card: Shotgun": { sc: "SC_HIDDEN_CARD", weapon: "Shotgun" },
  "Hidden Card: Gatling Gun": { sc: "SC_HIDDEN_CARD", weapon: "Gatling" },
  "Hidden Card: Grenade Launcher": { sc: "SC_HIDDEN_CARD", weapon: "Grenade" },
  "Gatling Gun": { weapon: "Gatling" }, Shotgun: { weapon: "Shotgun" }, Pistol: { weapon: "Revolver" },
  "Grenade Launcher": { weapon: "Grenade" }, Rifle: { weapon: "Rifle" }, Bow: { weapon: "Bow" },
  Knuckle: { weapon: "Knuckle" }, "Two-Handed Sword": { weapon: "2hSword" }, "Two-Handed Spears": { weapon: "2hSpear" },
  Spears: { weapon: "2hSpear" }, "Research Report": { sc: "SC_RESEARCHREPORT" }, Chasing: { sc: "SC_CHASING" },
  "Dragonic Aura": { sc: "SC_DRAGONIC_AURA" }, "Shadow Exceed": { sc: "SC_SHADOW_EXCEED" },
  Climax: { sc: "SC_CLIMAX" }, "Axe Stomp": { sc: "SC_AXE_STOMP" }, "Fear Breeze": { sc: "SC_FEARBREEZE" },
  "Moon Slasher": { sc: "SC_OVERBRANDREADY" }, Inspiration: { sc: "SC_INSPIRATION" },
  "Mystic Symphony": { sc: "SC_MYSTIC_SYMPHONY" }, Diluvio: { sc: "SC_SUMMON_ELEMENTAL_DILUVIO" },
  Procella: { sc: "SC_SUMMON_ELEMENTAL_PROCELLA" }, Serpens: { sc: "SC_SUMMON_ELEMENTAL_SERPENS" },
  Ardor: { sc: "SC_SUMMON_ELEMENTAL_ARDOR" }, Terremotus: { sc: "SC_SUMMON_ELEMENTAL_TERREMOTUS" },
  "Commune With Chulho": { sc: "SC_TEMPORARY_COMMUNION" }, "Commune With Hyunrok": { sc: "SC_TEMPORARY_COMMUNION" },
  "Blessing of Four Directions": { sc: "SC_T_FIFTH_GOD" }, Midnight: { sc: "SC_MIDNIGHT_MOON" },
  Moonset: { sc: "SC_DAWN_MOON" }, "M. Flame Blaster": { sc: "SC_MASSIVE_F_BLASTER" },
  "Grand Judgement": { sc: "SC_SPEAR_SCAR" }, "Holy Shield": { sc: "SC_HOLY_S" },
  "Demon/Undead": { target: { race: "Demon" } }, "Undead/Dragon": { target: { race: "Dragon" } },
  "Demi-Human/Angel": { target: { race: "Angel" } }, "Demi-Human/Dragon": { target: { race: "Dragon" } },
  "Demon/Brute": { target: { race: "Demon" } }, "Angel/Demon": { target: { race: "Angel" } },
  "Plant/Insect": { target: { race: "Plant" } }, "Formless/Insect": { target: { race: "Insect" } },
  Boss: { target: { boss: true } },
  Secondary: { later: true }, Explosion: { later: true }, AoE: { later: true }, Field: { later: true }, Caster: {},
};
/** What else they say beside a number: chances, the first number again, and states of the target or caster the
 * calculator doesn't have. */
const UNCHECKED = new RegExp(`(?:${["Chance", "Break", "Bleeding", "Knockback", "Center", "Edge", "Player", "Monster",
  "Fire", "Shadow", "Frost", "Other Weapons", "Marked Target", "Cursed Targets", "Earth Shaker", "Poison Cloud",
  "Oleum Sanctum", "Sound Brand", "Curse of Evil Spirit"].join("|")})$`);

/** Skills whose first number isn't what the calculator gives, and why. */
const OTHER: Record<string, string> = {
  BA_DISSONANCE: "the calculator multiplies by a tenth of the job level",
  SO_CLOUD_KILL: "the calculator adds the Poison weakness the cloud gives",
  GN_CART_TORNADO: "the calculator adds the cart's weight",
  RL_HAMMER_OF_GOD: "the calculator adds 10 coins",
  RL_SLUGSHOT: "the text gives the size's factor apart, and starts with the damage to players",
  RL_H_MINE: "the text adds the explosion",
  SOA_EXORCISM_OF_MALICIOUS_SOUL: "the text gives soul energy's factor apart",
  HN_SPIRAL_PIERCE_MAX: "the text gives the size's factor apart",
  IQ_OLEUM_SANCTUM: "the calculator adds the weakness to ranged attacks it gives",
  WH_CRESCIVE_BOLT: "the calculator assumes the third shot in a row",
  ABC_ABYSS_FLAME: "the text starts with ABC_ABYSS_FLAME_ATK",
};

/** Each skill's description without color codes: its level texts, and all of it. */
function descriptions(): Map<string, { levels: string[]; whole: string }> {
  const text = new TextDecoder("euc-kr").decode(readFileSync(new URL(FILE, import.meta.url)));
  // (?!) skips the empty entries, "[SKID.X] = {},".
  const entries = text.matchAll(/^\s*\[SKID\.(\w+)\]\s*=\s*\{(?!\s*\})([\s\S]*?)\n\s*\}/gm);
  return new Map([...entries].map(([, name, body]) => {
    const lines = [...body.matchAll(/"((?:[^"\\]|\\.)*)"/g)].map(([, line]) => line.replace(/\^[0-9a-f]{6}/gi, ""));
    const whole = lines.join(" ");
    return [name, { whole, levels: whole.split(/(?=\[Lv \d+\])/).slice(1) }];
  }));
}

function condition(words: string): Condition | undefined {
  return Object.entries(CONDITIONS).find(([name]) => words.endsWith(name))?.[1];
}

/** The damage a level text starts with: "ATK 3500%", "MATK 950+(…)%", "350% MATK" or "5% Damage". */
function first(text: string): { words: string; amount: number } | undefined {
  const { words, atk, percent } = (/(?<words>[\w -]*: )?(?:\d+ Hits? of )?M?ATK \(?(?<atk>\d+)/.exec(text) ??
    /(?<percent>\d+)% (?:M?ATK|damage)/i.exec(text))?.groups ?? {};
  return atk || percent ? { words: words?.slice(0, -2) ?? "", amount: Number(atk ?? percent) } : undefined;
}

/** The numbers a level text gives with a condition: "Midnight: ATK 3500+(…)%" and "3500+(…)%(Midnight)". */
function conditional(text: string): Array<{ words: string; amount: number }> {
  const before = text.matchAll(/(?<words>[A-Z][\w.:' -]*): (?:M?ATK )?\(?(?<amount>\d+)\s*(?:%|\+)/g);
  const after = text.matchAll(/(?<amount>\d+)\s*(?:\+\s*\([^%/]*\))?%?(?: per Hit)?\s?\((?<words>[A-Z][^)]*)\)/g);
  return [...before, ...after].map(({ groups }) => ({ words: groups!.words, amount: Number(groups!.amount) }));
}

function context(level: number, { sc, target, weapon }: Condition = {}, skills: Record<string, number> = {}) {
  // Up to base level 99, base level doesn't scale the damage.
  const build: Build = { job: 0, baseLevel: 99, jobLevel: 0, skills: {}, extra: [], stats: NO_STATS, equipment: [] };
  const status = { ...computeStatus(game, build), stats: NO_STATS, maxHp: 0, hp: 0, maxSp: 0, sp: 0 };
  status.build = { ...build, skills };
  if (weapon) status.weapon = { ...status.weapon, type: weapon };
  return { level, status, target: { ...MONSTER, ...target }, sc: sc ? { [sc]: 1 } : {} };
}

/** The skill's damage at `level` in % of ATK or MATK before base level, stats and masteries. */
function damage(name: string, level: number, when: Condition = {}): number {
  const later = when.later ? SKILLS[`${name}_ATK`] ?? SKILLS[name].second : undefined;
  return (later ?? SKILLS[name]).ratio(100, context(level, when));
}

test("SkillDescriptions_ShouldShowTheServersDamage_WhenTheyGiveOne", () => {
  const wrong: string[] = [];
  for (const [name, { levels }] of descriptions()) {
    if (!SKILLS[name] || !levels.some(first)) continue;
    levels.forEach((text, i) => {
      const start = first(text);
      if (!(name in OTHER) && !condition(start?.words ?? "") && start?.amount !== damage(name, i + 1))
        wrong.push(`${name}: ${text} deals ${damage(name, i + 1)}%`);
      for (const { words, amount } of conditional(text)) {
        const when = condition(words);
        if (!when && !UNCHECKED.test(words)) wrong.push(`${name}: what is "${words}"?`);
        else if (when && amount !== damage(name, i + 1, when))
          wrong.push(`${name}: ${text} deals ${damage(name, i + 1, when)}% with ${JSON.stringify(when)}`);
      }
    });
  }
  assert.deepEqual(wrong, []);
});

test("SkillDescriptions_ShouldSayHowOftenItHits_WhenEachHitDealsTheDamage", () => {
  const wrong: string[] = [];
  for (const [name, { levels, whole }] of descriptions()) {
    if (!SKILLS[name] || !levels.some(first)) continue;
    levels.forEach((text, i) => {
      // Each vine of Crazy Weed is a skill of its own. A negative count only splits the damage, and a fraction is the
      // average of hits that fall at random.
      const entry = name === "GN_CRAZYWEED" ? "GN_CRAZYWEED_ATK" : name;
      const hits = SKILLS[entry].hits?.(context(i + 1)) ?? atLevel(game.skill(entry).hits, i + 1, 1);
      const told = /(\d+) Hits? of/.exec(text)?.[1];
      if (told ? Number(told) !== hits
        : hits > 1 && Number.isInteger(hits) && !/per (?:hit|weapon aura)|\d hits?\b|hits: \d|% x2|\d times|twice/i.test(whole))
        wrong.push(`${name}: ${text} hits ${hits} times`);
    });
  }
  assert.deepEqual(wrong, []);
});

test("SkillDescriptions_ShouldShowWhatAMasteryAdds_WhenOnlyOneSkillRaisesTheDamage", () => {
  const wrong: string[] = [];
  for (const [name, { levels }] of descriptions()) levels.forEach((text, i) => {
    const shown = /M?ATK \d+\s*\+\s*\([^)]* Lv x(\d+)\)/.exec(text)?.[1];
    // Novice's self studies also raise the damage by a percentage, which their own descriptions give.
    if (!SKILLS[name] || !shown || name in OTHER || name.startsWith("HN_")) return;
    const read = new Set<string | symbol>();
    const level1 = new Proxy({}, { get: (_, skill) => { read.add(skill); return 1; } });
    const added = SKILLS[name].ratio(100, context(i + 1, {}, level1)) - damage(name, i + 1);
    if (read.size > 1) return;
    if (added !== Number(shown)) wrong.push(`${name}: ${text} adds ${added}% per level`);
  });
  assert.deepEqual(wrong, []);
});
