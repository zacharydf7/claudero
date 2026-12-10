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
- Every unique has to earn its place with a mechanic that changes how you play, even a weak, low-level one: kills
  that explode or raise skeletons, charges that build up as you kill, another class's skill, an aura for the party, a
  trade-off like an element change or a drawback. A plain stat bonus isn't a unique; stats come on top, big enough to
  matter, since a stat point or two does little in RO. They roll within ranges, like Diablo 2's, so a second copy can
  still be an upgrade, and a Radiant Shard rerolls them.
- The level 1 uniques are for leveling, when a new character or an alt has no gear yet: each should make early
  progress faster or more fun (a key skill at max level, AoE, sustain without sitting, speed, experience), or make you
  want to try a build ("a Novice with Bash 10", "any job with a cart"). Every first job has a few, monsters below
  level 30 drop uniques three times as often, and most drops are ones the killer's job can wear.
- Rare drops should be noticeable when they happen, through server announcements, effects or colored names.
- Most loot can drop from almost any monster, at different rates. Beyond its own drop list, each monster rolls on
  shared pools chosen by its level, so higher-tier pools are gated by monster level and the rarest chase items can
  come from any monster strong enough to roll them.
- Gear comes in four tiers by base item (a Knife is tier 1, a Damascus tier 4), and a higher tier rolls bigger
  bonuses, like Diablo 2's item levels. Monsters drop gear of the tier their level reaches, and elites one tier
  higher, so loot keeps pace with the character.
- Set items drop like uniques: each piece has a small bonus of its own, and wearing more pieces of a set adds bigger
  ones, like Diablo 2's sets. A full set should be worth chasing next to uniques, so it adds a mechanic too: a
  skill, an effect on kill or on being hit, or a class's playstyle (Cloaking for the Nightstalker's Garb, a second
  Double Strafe for the Sharpshooter's Kit).
- Charms, like Diablo 2's, are small items that only carry bonuses. They go in the six shadow gear slots, which
  pre-renewal leaves empty, so they add power without replacing gear: Fang (weapon, offense), Ward (shield, defense),
  Heart (armor, life), Stride (shoes, speed), Whisper (earring, spellcasting) and Star (pendant, fortune). Each has
  its own bonus pool, drops in the monster's tier with 1 to 3 bonuses, and works with the Artificer and Salvager.
- The shared pools drop the server's own Health and Mana Potions, sized by monster level, rather than official
  potions, so loot doesn't flood the market with valuable ones like Blue Potions.

## Elites

Elites should feel like Diablo 2's champion and unique packs: a rare, tougher group that's worth stopping for.

- Any normal monster on any map can spawn as an elite: giant and much tougher, with a few minions that follow it.
  Bosses and MVPs never do.
- Elites and minions give more experience and better chances at every drop, and an elite always drops gear with a
  bonus.
- Each elite rolls one to three modifiers (Swift, Vampiric, Burning, Blinking and so on, listed in AFFIXES.md), shared
  with its minions and shown in its name. Each modifier past the first raises the pack's experience and drop rates by
  half again, and the elite's gear drop has at least one bonus per modifier.

## Marks

Marks give players agency over rare finds: a lucky shard can be traded toward something they choose.

- Marks are the Cash Shop's currency, shared by an account's characters. The Shard Broker pays them for crafting
  shards, one way, by rarity.
- The Cash Shop sells uniques, set items and shards for Marks, and doubles as a catalog of the custom items.
- The Gambler, like Diablo 2's gambling, sells a random unidentified item of a type the player picks. For Marks it's
  always a unique or set item. For zeny, a steep price that grows with level, it's usually plain gear, sometimes with
  bonuses and rarely a unique or set item. The zeny gamble only offers gear whose shop price is at most its cost, so
  selling the winnings to NPCs never turns a profit.

## Crafting

Crafting should feel like Path of Exile 2's currencies: shards that drop as loot and change an item's bonuses at
random, so gear keeps improving between drops and there's a reason to keep every plain item.

- An item is Normal with no bonuses, Magic with 1 or 2 and Rare with 3 or more, matching its drop pillar.
- Each shard does one thing: give a Normal item a bonus, add a bonus, reroll one, reroll the values, and so on.
  Results are random to start with; guaranteed options (choosing a bonus, locking one) can come later.
- Shards are also the currency between players, so NPCs pay little for them.
- Rarer shards drop less often. Shards show a pillar of light: blue for the common Awakening Shard (the same as
  gear with 1 bonus), green for rarer ones and red for the rarest.
- For now the Artificer in the starter camp works on equipped items. A proper item window can come later.
- The Salvager breaks unwanted loot gear into Shard Dust, more for higher tiers and more bonuses, and trades the dust
  for shards. It gives every drop some worth, and it never takes anything worn, favorited, refined or carded.

## Card Fusion

Card fusion gives common cards a purpose and gives players recipes to work toward, like Diablo 2's runewords. It
uses its own names, since not every player knows Diablo 2, and calls cards cards, as RO players know them.

- Twelve common cards are fusion cards, numbered 1 to 12. They fit any equipment and still give their usual bonuses.
  Only their own monsters drop them, as RO players expect, but more often than other cards: card 1 about once in
  200 kills, card 12 once in 2,000, so they don't drop like candy. The top four are announced.
- The Card Fuser turns a plain weapon of a recipe's family with its cards in order from the first slot into a named
  fused weapon: its own item with a stronger base's stats and sprite, the cards' bonuses and a bigger one of its own.
  It keeps the weapon's refine. Fused weapons never drop, and the Artificer won't change them.
- Cheap weapons have the most slots, so card fusion turns plain early bases into endgame-worthy weapons. Fused armor
  needs a way to add slots first, since the loot's armor has none.

## Direction

- ARPG ideas in the spirit of Diablo 2 are welcome: random affixes on drops, elite and champion monsters, uniques
  and sets, reusing existing sprites rather than needing new art.
- Each such feature should be playable on its own, so it can be tried and tuned before the next one.

## Ideas

Not built yet; noted so they aren't lost.

- Itemization plans, in this order: a corruption shard that either pushes an item past the normal limits or locks
  it, and fused armor (a socketing service first). Unique charms with mechanics of their own could follow.
- Map juicing, like Path of Exile's map device or Diablo 2 Resurrected's Terror Zones: an NPC where players spend
  Marks or shards to boost a map for everyone for a while (experience, drops, elite chance, extra monster spawns, or
  one monster type), announced to the server. Personal boosts fit better as consumable scrolls. A free version could
  rotate a boosted map every hour.
- More storage from the Cash Shop. Storage already holds 600 items; rAthena can add whole extra storages
  (conf/inter_server.yml, opened with openstorage2), which a Cash Shop item could unlock for the account. Growing
  one storage's size per account would need a server change.
- Permanent progression outside gear: ranked perks bought with points, such as weight capacity, NPC shop discounts,
  Max HP or SP, movement speed and extra storage. Points could come from a bestiary (kill milestones per monster
  species) and from very rare tome drops. Combat perks should stay small and capped since they stack with everything
  (movement speed at about +10%); quality-of-life perks can be generous. They could apply in OnPCStatCalcEvent, which
  takes the same bonuses as gear. Quality-of-life perks might be shared across an account and combat perks kept per
  character.
