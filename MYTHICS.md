# Mythics

A mythic is a class's chase item: one weapon built around one iconic skill, strong enough to change how that build
plays and to carry it into content made to be hard. Mythics are rarer and stronger than any unique, and each new one
is measured against the ones before it, starting with Last Rite. The standards below keep them comparable; change them
here first when a mythic shows they're wrong.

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
- **Refining** grows a mythic's damage bonus and stats by 10% a level, like other custom gear, but never its
  signatures (src/map/script.cpp, script_refine_scaled).
- **Look.** A mythic's description starts with "Mythic" in its own color (crimson, ^C0143C). Once mythics drop,
  finding one is announced to the whole server in that color.
- **Where they live.** IDs 66000-66999 in db/import/item_db.yml and client-patch/SystemEN/itemInfo_C.lua, written by
  hand. Crafting treats them like uniques (F_FixedPower in npc/custom/crafting.txt): shards and Essences add no
  bonuses, and fusion won't take them. The signatures are item bonuses, so a later mythic can reuse one when it
  truly fits: bSkillReap, bSkillEcho (for single-target skills: it repeats each hit), and each mythic's own, such as
  bBreakerWill or Tenfold Fury's bUnboundSpirit, bHundredBeads and bFistOfFury.

## Last Rite (Assassin Cross, Soul Destroyer)

A katar (ID 66001) with Attack 200, weapon level 4, level 90, for Assassin Cross only. No drop source yet.

- Soul Destroyer damage +100% (both its weapon part and its INT part).
- Soul Destroyer after-cast delay -2.1 seconds, -75% at Lv 10 (bSkillDelay).
- STR +20, INT +20.
- **Reaping** (bSkillReap): a Soul Destroyer kill makes the next Soul Destroyer within 5 seconds cast instantly, with no
  SP cost and no after-cast delay. One charge at a time.
- **Soul Echo** (bSkillEcho): each Soul Destroyer has a 50% chance to strike its target again at once. An echo can't
  echo, but its kills count for Reaping.
- **Unbroken Will** (bBreakerWill): Soul Destroyer's INT part always rolls its highest base (999) and adds STR to INT.

## Tenfold Fury (Champion, Throw Spirit Sphere)

A knuckle (ID 66002) with Attack 160, weapon level 4, level 90, for Champion only. No drop source yet.

Throw Spirit Sphere (Finger Offensive) is held back by two things of its own: in pre-renewal every sphere thrown adds
its base cast time again (6 seconds at Lv 5 before DEX), and it spends the spheres it's counted in, so a Champion casts
Zen before every throw. Its signatures answer those and tie the skill to Fury, the Champion's own buff, rather than
borrowing Last Rite's kill chain and echo.

- Throw Spirit Sphere damage +100%.
- STR +20, DEX +20.
- **Unbound Spirit** (bUnboundSpirit): spirit spheres don't lengthen Throw Spirit Sphere's cast time. This is its
  limiter cut: at Lv 5 the cast goes from 6 seconds to 1 before DEX.
- **Hundred Beads** (bHundredBeads): you can hold 10 spirit spheres, Zen summons all 10, and Throw Spirit Sphere
  throws every sphere you hold, one hit each (src/map/skills/acolyte/zen.cpp and throwspiritsphere.cpp).
- **Fist of Fury** (bFistOfFury): while Fury is active, every Throw Spirit Sphere hit is a critical hit: it never
  misses, ignores DEF and deals its highest damage, and the target's LUK can't lower the chance.

Measured like Last Rite: an ordinary Champion (DEX 60) does Zen, a 3.6-second throw and its 0.5-second delay for 5
hits of 350%. With Tenfold Fury (DEX 80) it does Zen in 0.9 seconds, a 0.5-second throw and the delay for 10 hits of
700%, about 13 times the damage a second. In Fury every hit ignores DEF, which against a well-armored monster (DEF
40) is worth about two-thirds more again. Between throws it still
casts Zen, so spheres and SP stay the Champion's to manage.
