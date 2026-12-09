# Design pillars

What this server is aiming for, so changes can be checked against it. Revise it as play shows what works.

## Players

A private server for a few friends, built for solo and small-party play rather than a populated world.

- Every class should be able to play solo from the early game through the endgame, MVPs included.
- Parties can earn a bonus (more experience or better drops per extra member), but the solo rate is the baseline:
  playing alone should never feel like a penalty.

## Pacing

- Leveling should feel steady: faster than classic RO's long grinds, slow enough that levels still mean something.
- Starting point: 10x base and job experience (see [conf/import/battle_conf.txt](conf/import/battle_conf.txt)),
  tuned over time from how play feels.

## Identity

- It should still look and feel like RO through its sprites, monsters, maps and items.
- Classic content isn't sacred. Official quests, NPCs and systems can be changed, replaced or dropped when they
  don't serve the pillars, and there's no need to keep them up to date with official servers.

## Loot

Loot should feel like Diablo 2: enough drops to gear up steadily, plus a few very rare finds that are worth farming for
and exciting to see.

- Common and affixed gear drops often enough that characters keep improving without trading.
- Better tiers get steeply rarer, so a good roll or a named item stands out.
- A small set of chase items (uniques, top-tier rolls, the rarest cards) stays very rare on purpose. They give a
  reason to farm specific monsters and maps, and finding one should be memorable.
- Rare drops should be noticeable when they happen, through server announcements, effects or colored names.
- Most loot can drop from almost any monster, at different rates. Beyond its own drop list, each monster rolls on
  shared pools chosen by its level, so higher-tier pools are gated by monster level and the rarest chase items can
  come from any monster strong enough to roll them.

## Direction

- ARPG ideas in the spirit of Diablo 2 are welcome: random affixes on drops, elite and champion monsters, uniques
  and sets, reusing existing sprites rather than needing new art.
- Each such feature should be playable on its own, so it can be tried and tuned before the next one.
