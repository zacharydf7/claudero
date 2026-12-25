# Mythics

A mythic is a class's chase item: one weapon built around one iconic skill, strong enough to change how that build plays
and to carry it into content made to be hard. Mythics are rarer and stronger than any unique, and each new one is
measured against the ones before it, starting with Last Rite. The standards below keep them comparable; change them here
first when a mythic shows they're wrong. PROGRESSION.md's phase 7 rebuilt them for Renewal, and its rules win where the
two differ.

## Standards

- **One skill, one class.** Each mythic is built around one iconic skill of a transcendent or fourth class and goes on
  that class's own weapon (a katar for Soul Destroyer). Only that class and the reborn classes it becomes can use it,
  since they still have its skills, but it can be traded, so a drop is never wasted on the wrong character. A class can
  have several mythics, each pushing a different skill, and each is designed on its own.
- **Fixed lines.** A mythic has no random rolls: every copy is the same, so players know what they're chasing. Like a
  unique, it takes more card slots from the Socket Shard; its socketed copies come with its drop sources.
- **Power.** With its skill, it deals about 1.5 times the damage a second of the best unique build its class can wear
  otherwise, with the skill that the class's invested benchmark uses. Comparing it with the uniques for its own skill
  alone would leave a mythic for a weak skill behind the class's ordinary gear. portal/src/calc/mythicReport.ts measures
  it at +10 on a reborn invested character in each third-class band, with the best uniques in the other slots, and
  portal/test/calc.test.ts holds the average between 1.4 and 1.6 and every band between 1.25 and 2. The band's caps
  apply, so skill damage past the cap (340% in Emberfall) adds nothing, and effects that need a kill count on neither
  side. A fourth class's mythic is measured in the newest band alone, at base level 200 with no trait points spent,
  against the class's best skill. Measure it again after changing a mythic, the uniques, the caps or the calculator, and
  when a band opens. Mythics aren't re-forged: Last Rite and Tenfold Fury still hold 1.5 in the Forge's Heart without it.
  One whose skill doesn't grow with the character's level by itself gains ATK with it instead, as Tenfold Fury does.
- **What it's made of:**
  - the skill's limit cut by about three-quarters: after-cast delay, cast time, cooldown or SP, whichever holds the
    build back;
  - +20 to each of the two stats or traits the skill grows from;
  - up to three signatures that change how the skill plays, crafted for that class and skill rather than filled in
    from a template: start from what really holds the skill back and from what the class already does (its
    resource, its buffs, its combos). Reusing another mythic's bonus is fine when it truly fits, but no two mythics
    should play alike. Signatures can need engine changes;
  - more damage or healing from the skill, set last, to bring the whole to the power above.
- **Outside the caps.** Unique tiers and power-score caps don't apply. Content past Act 4 may assume a player with a
  mythic, and the hardest custom content can be built around them.
- **Rarity.** Mythics come only from the hardest content, and are far rarer than a Tier 6 unique. The planned source
  (#237): 240 Heartsparks buy one of your choice, and the Last Order and the Tier 25 guardian can also drop a random one,
  1 time in 60 and 1 in 400. One roll covers them all, so adding mythics doesn't make a drop more likely. Nothing sells
  them for Marks. Mythics launch together: they have no source until the owners have approved six.
- **Refining** grows a mythic's damage bonus and stats by 10% a level up to +10 and 5% past it, like a unique's, but
  never its signatures (src/map/script.cpp, script_refine_scaled).
- **Look.** A mythic's description starts with "Mythic" in its own color (crimson, ^C0143C). Once mythics drop,
  finding one is announced to the whole server in that color.
- **Where they live.** IDs 66000-66999 in db/import/item_db.yml and client-patch/SystemEN/itemInfo_C.lua, written by
  hand. Crafting treats them like uniques (F_FixedPower in npc/custom/crafting.txt): shards and Essences add no
  bonuses. The signatures are item bonuses, so a later mythic can reuse one when it
  truly fits: bSkillReap, bSkillEcho (for single-target skills: it repeats each hit), and each mythic's own, such as
  bBreakerWill or Tenfold Fury's bUnboundSpirit, bHundredBeads and bFistOfFury.

## Last Rite (Assassin Cross, Soul Destroyer)

A katar (ID 66001) with Attack 200, weapon level 4, level 90, for Assassin Cross, reborn Guillotine
Cross and Shadow Cross. No drop source yet.

- Soul Destroyer damage +34%.
- Soul Destroyer after-cast delay -0.75 seconds, 75% of its 1 second (bSkillDelay).
- STR +20, INT +20.
- **Reaping** (bSkillReap): a Soul Destroyer kill makes the next Soul Destroyer within 5 seconds cast instantly, with no
  SP cost and no after-cast delay. One charge at a time.
- **Soul Echo** (bSkillEcho): each Soul Destroyer has a 50% chance to strike its target again at once. An echo can't
  echo, but its kills count for Reaping.
- **Unbroken Will** (bBreakerWill): Soul Destroyer always rolls the weapon's highest Attack, and STR and INT raise its
  damage five times as much.

Against the best unique Guillotine Cross build it deals 1.26 times the damage a second in Emberfall, 1.68 in Glassfall,
1.83 in Tidefall, 1.43 in Soulfall, 1.65 in Skyfall and 1.54 in the Forge's Heart, Soul Echo included and Enchant Deadly
Poison up on both. Reaping adds more while it kills.

## Tenfold Fury (Champion, Throw Spirit Sphere)

A knuckle (ID 66002) with Attack 160, weapon level 4, level 90, for Champion, reborn Sura and Inquisitor.
No drop source yet.

Throw Spirit Sphere (Finger Offensive) is held back by its 1-second cast, half of which no DEX shortens, and by costing
one sphere a throw however many the Champion holds. Its signatures answer those and tie the skill to Fury, the
Champion's own buff, rather than borrowing Last Rite's kill chain and echo.

- Throw Spirit Sphere damage +140%.
- ATK +5 for each level past 130, since the skill's own damage doesn't grow with the character's level.
- STR +20, DEX +20.
- **Unbound Spirit** (bUnboundSpirit): Throw Spirit Sphere has no cast time. This is its limiter cut: only its 1-second
  cooldown is left.
- **Hundred Beads** (bHundredBeads): Zen summons 5 more spirit spheres, and Throw Spirit Sphere throws up to 10 at once, one
  hit each for half of a usual throw's damage. Zen brings a Sura under Raising Dragon to 15, but a throw stays at 10, so
  every class gets the same weapon (src/map/skill.cpp, src/map/skills/acolyte/zen.cpp and throwspiritsphere.cpp).
- **Fist of Fury** (bFistOfFury): while Fury is active, every Throw Spirit Sphere hit is a critical hit: it never
  misses, rolls the weapon's highest Attack and deals 40% more damage, and the target's LUK can't lower the chance.

Against the best unique Sura build, which uses Dragon Combo, it deals 1.85 times the damage a second in Emberfall, 1.56
in Glassfall, 1.38 in Tidefall, 1.5 in Soulfall, 1.49 in Skyfall and 1.47 in the Forge's Heart, with Fury up. A throw of
10 spheres comes every 1.5 seconds: its half-second delay, then Zen's 1-second cast, which no DEX shortens. Spheres and
SP stay the Champion's to manage.

## Red Harvest (Dragon Knight, Hack and Slasher)

A two-handed sword (ID 66003) with Attack 200, weapon level 5, level 200, for Dragon Knight. No drop source yet, and
waiting for the owners' approval.

Hack and Slasher hits everything within 3 cells of its target, and its 0.7-second cooldown holds it back. Its signatures
are about working through a crowd without stopping.

- Hack and Slasher damage +10%.
- Hack and Slasher cooldown -0.5 seconds, 71% of its 0.7 (bSkillCooldown). Then the attack motion sets the pace.
- STR +20, POW +20.
- **The Next Row** (bNextRow): each Hack and Slasher within 2 seconds of the last reaches one cell farther, up to 3.
- **Blood Price** (bBloodPrice): Hack and Slasher takes 2% of Max HP instead of its 72 SP, and gives 3 AP. It fails when
  there isn't enough HP left to pay.

Against the best unique Dragon Knight build, which uses Storm Slash, it deals 1.5 times the damage a second in the
Forge's Heart, before counting its reach.

## Crescendo (Windhawk, Crescive Bolt)

A bow (ID 66004) with Attack 240, weapon level 5, level 200, for Windhawk. No drop source yet, and waiting for the
owners' approval.

Crescive Bolt gains 20% damage each time it's cast in a row, up to three times, and its 1-second fixed cast holds it
back. Its signature lets the build-up go on and end in something.

- Crescive Bolt damage +100%.
- Crescive Bolt fixed cast time -0.75 seconds, 75% of its 1 second (bSkillFixedCast).
- DEX +20, CON +20.
- **Crescendo** (bCrescendo): Crescive Bolt builds up six times. The bolt after that hits everything in line for 14
  cells, a cell to each side included, and the build-up starts over. On one target the seven bolts average the
  damage of three steady steps. Walking doesn't end the build-up, as it does with any other bow, but 10 seconds without a
  bolt do. The build-up raises only Crescive Bolt's own SP cost. With any other bow it raises every skill's.

Against the best unique Windhawk build, which uses Hawk Rush, it deals 1.49 times the damage a second in the
Forge's Heart.
