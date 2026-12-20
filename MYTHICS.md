# Mythics

A mythic is a class's chase item: one weapon built around one iconic skill, strong enough to change how that build plays
and to carry it into content made to be hard. Mythics are rarer and stronger than any unique, and each new one is
measured against the ones before it, starting with Last Rite. The standards below keep them comparable; change them here
first when a mythic shows they're wrong. PROGRESSION.md's phase 7 rebuilds the mythics, and its rules win where the two
differ.

## Standards

- **One skill, one class.** Each mythic is built around one iconic skill of a transcendent class and goes on that
  class's own weapon (a katar for Soul Destroyer). Only that class can use it, but it can be traded, so a drop is
  never wasted on the wrong character. A class can have several mythics, each pushing a different skill, and each is
  designed on its own.
- **Fixed lines.** A mythic has no random rolls: every copy is the same, so players know what they're chasing. Like a
  unique, it takes more card slots from the Socket Shard; its socketed copies come with its drop sources.
- **Power.** It raises the build's sustained output with the skill by about 10 to 20 times over the same character
  without it: damage a second for an attack skill, healing or protection a second for a support skill. Measure it on a
  level 99 transcendent character with ordinary stats for the build, the skill at its highest level, no buffs.
- **What it's made of:**
  - the skill's own effect at least doubled (damage +100%, or healing +100%);
  - the skill's limit cut by about three-quarters: after-cast delay, cast time, cooldown or SP, whichever holds the
    build back;
  - +20 to each of the two stats the skill grows from;
  - up to three signatures that change how the skill plays, crafted for that class and skill rather than filled in
    from a template: start from what really holds the skill back and from what the class already does (its
    resource, its buffs, its combos). Reusing another mythic's bonus is fine when it truly fits, but no two mythics
    should play alike. Signatures can need engine changes.
- **Outside the caps.** Unique tiers and power-score caps don't apply. Content past Act 4 may assume a player with a
  mythic, and the hardest custom content can be built around them.
- **Rarity.** Mythics drop only from the hardest content and are far rarer than a Tier 4 unique (which drops about
  once in 100,000 kills). Every mythic drop comes from one shared roll per kill, so adding mythics doesn't make each
  kill more likely to drop one. They aren't sold anywhere. Mythics launch in groups: until several are ready, they
  have no drop source.
- **Refining** grows a mythic's damage bonus and stats by 10% a level up to +10 and 5% past it, like a unique's, but
  never its
  signatures (src/map/script.cpp, script_refine_scaled).
- **Look.** A mythic's description starts with "Mythic" in its own color (crimson, ^C0143C). Once mythics drop,
  finding one is announced to the whole server in that color.
- **Where they live.** IDs 66000-66999 in db/import/item_db.yml and client-patch/SystemEN/itemInfo_C.lua, written by
  hand. Crafting treats them like uniques (F_FixedPower in npc/custom/crafting.txt): shards and Essences add no
  bonuses. The signatures are item bonuses, so a later mythic can reuse one when it
  truly fits: bSkillReap, bSkillEcho (for single-target skills: it repeats each hit), and each mythic's own, such as
  bBreakerWill or Tenfold Fury's bUnboundSpirit, bHundredBeads and bFistOfFury.

## Last Rite (Assassin Cross, Soul Destroyer)

A katar (ID 66001) with Attack 200, weapon level 4, level 90, for Assassin Cross only. No drop source yet.

- Soul Destroyer damage +100%.
- Soul Destroyer after-cast delay -0.75 seconds, 75% of its 1 second (bSkillDelay).
- STR +20, INT +20.
- **Reaping** (bSkillReap): a Soul Destroyer kill makes the next Soul Destroyer within 5 seconds cast instantly, with no
  SP cost and no after-cast delay. One charge at a time.
- **Soul Echo** (bSkillEcho): each Soul Destroyer has a 50% chance to strike its target again at once. An echo can't
  echo, but its kills count for Reaping.
- **Unbroken Will** (bBreakerWill): Soul Destroyer always rolls the weapon's highest Attack, and STR and INT raise its
  damage five times as much.

By the portal's damage calculator, an ordinary Assassin Cross (level 99, STR 90, INT and DEX 60, a +7 katar) deals about
8 times the damage a second with an unrefined Last Rite, and Soul Echo's 50% makes that about 12. With Last Rite at +7
too, it's about 14 times, or 20 with Soul Echo. Reaping adds more while it kills.

## Tenfold Fury (Champion, Throw Spirit Sphere)

A knuckle (ID 66002) with Attack 160, weapon level 4, level 90, for Champion only. No drop source yet.

Throw Spirit Sphere (Finger Offensive) is held back by its 1-second cast, half of which no DEX shortens, and by costing
one sphere a throw however many the Champion holds. Its signatures answer those and tie the skill to Fury, the
Champion's own buff, rather than borrowing Last Rite's kill chain and echo.

- Throw Spirit Sphere damage +100%.
- STR +20, DEX +20.
- **Unbound Spirit** (bUnboundSpirit): Throw Spirit Sphere has no cast time. This is its limiter cut: only its 1-second
  cooldown is left.
- **Hundred Beads** (bHundredBeads): you can hold 10 spirit spheres, Zen summons all 10, and Throw Spirit Sphere throws
  every sphere you hold, one hit each for half of a usual throw's damage (src/map/skills/acolyte/zen.cpp and
  throwspiritsphere.cpp).
- **Fist of Fury** (bFistOfFury): while Fury is active, every Throw Spirit Sphere hit is a critical hit: it never
  misses, rolls the weapon's highest Attack and deals 40% more damage, and the target's LUK can't lower the chance.

Measured like Last Rite, with Tenfold Fury unrefined: a throw of 10 spheres deals 16 to 17 times an ordinary Champion's.
The ordinary Champion throws every 1.7 seconds and casts Zen once in five throws. Tenfold Fury casts Zen before each
throw, starting it during the throw's cooldown, so it throws every 1.5 seconds, about 20 times the damage a second in
all. At +7 a throw deals about 27 times as much, over 30 times the damage a second, which is past the standard above;
phase 7 of PROGRESSION.md sets the mythics' power again. Fury's critical hits add 40% on top. Spheres and SP stay the
Champion's to manage.
