# Design pillars

What this server is aiming for, so changes can be checked against it. Revise it as play shows what works.

## Players

A private server for a few friends, built for solo and small-party play rather than a populated world. The War of
Emperium is off: its castles and schedule don't load (npc/pre-re/scripts_main.conf), though guilds themselves work.

- Every class should be able to play solo from the early game through the endgame, MVPs included. Official MVPs take
  full damage here, not the tenth that renewal gives them (db/import/mob_db.yml).
- Parties can earn a bonus (more experience or better drops per extra member), but the solo rate is the baseline:
  playing alone should never feel like a penalty.
- In a party, a kill's drops (official and custom) are rolled once, for the killer, as in official play (#206; it was
  a roll for each member on the map until then, which personal_loot_time can turn back on). When the party shares
  item pickup (the client's "Party Share"), what any member picks up from a monster goes to a random member, and
  the zeny a kill pays is split evenly between the members on the map (#252). Every kill counter (quests, bounties, the
  bestiary, the camps a boss opens) counts for each of them. Each also gets 105% of
  the kill's Legacy XP, and of its experience when the party shares experience evenly, instead of a split.

## Power fantasy

Characters should get strong and feel strong. RO's balance was built for a crowded MMO, and this server doesn't need
to keep it. When a choice is between power and balance, lean toward power: harder content or slower pacing can come
later if things get too easy.

## Pacing

- Leveling should feel steady: faster than classic RO's long grinds, slow enough that levels still mean something.
- Starting point: 10x base and job experience (see [conf/import/battle_conf.txt](conf/import/battle_conf.txt)),
  tuned over time from how play feels.
- New characters start with a starter kit, official novice gear reworked with bonuses: a dagger, armor, shield, shoes,
  garment, hat and armlet, plus potions, wings and Magnifiers. The Job Master adds a first-job weapon with 3 slots,
  ready for cards. Both the kit's and the weapons' bonuses grow with base level up to 40. The kit is also a set,
  with the first-job weapon counting as its weapon: 4 pieces add experience and all 7 add damage and recovery. With
  uniques rare, it carries a character through Act 1 and into Act 2, where tiered drops and rolled gear replace it
  piece by piece.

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
  still be an upgrade, and a Radiant Shard rerolls them, each keeping the higher of its old and new value.
- Uniques and set items take cards too. When a monster drops one, it has one more card slot than usual 4 times in 25
  and two more 1 time in 25. The Socket Shard opens more: up to 4 in a weapon, 3 in body armor and shields and 2 in
  anything else. Each slot count is a copy of the item (deploy/sockets/build.py) that names it as its Original, so
  sets and scripts count the copy as the item itself. deploy/uniques/build.py runs that build, so every unique and
  set item, new ones too, gets its copies.
- The level 1 uniques are for leveling, when a new character or an alt has no gear yet: each should make early
  progress faster or more fun (a key skill at max level, AoE, sustain without sitting, speed, experience), or make you
  want to try a build ("a Novice with Bash 10", "any job with a cart"). Every first job has a few.
- Every skill a build can grow around gets at least one unique that changes how it plays, not just how hard it
  hits: Stone Curse that spreads, a Thunderstorm that follows you, Charge Attack that ends in Magnum Break, free Land
  Mines around every trap. Each drops from around the level its skill can be learned. UNIQUES.md tracks the skills
  and which uniques support them.
- Gear connects the classes: some uniques, sets and cards lend another class's skill (Heal from the Hymnal Locket), and
  any class that can get a skill can wear the uniques that strengthen it. The first time a character wears such a pair, a
  message names it and the account's log keeps it (npc/custom/synergies.txt).
- Mythics sit above every unique: chase weapons built around a class's iconic skills, one per skill, with fixed
  lines, and far rarer than a Tier 6 unique. MYTHICS.md has their standards and each mythic. Four are in the game (Last
  Rite, Tenfold Fury, Red Harvest and Crescendo) but drop nowhere yet: mythics get their sources together, once six are
  approved.
- Uniques and set pieces come in tiers by the lowest monster level they drop from: Tier 1 (Wayfarer) below 30, Tier 2
  (Veteran) from 30, Tier 3 (Heroic) from 45, Tier 4 (Legendary) from 60, Tier 5 (Celestial) from 100, Tier 6 (Empyrean)
  from 170 and Tier 7 (Unwritten) from 200. Each tier's lowest level is also the minimum level requirement of its items.
  Uniques of Tiers 5 to 7 have no rolls: they have fixed lines, an effect with a stronger step at +15, and fusion slots
  (PROGRESSION.md, phase 4). A Tier 6 one's lines, base stats and floors are 10% over those of a Tier 5 one re-forged to
  Skyfall, and a Tier 7 one's 10% over a Tier 6 one re-forged to Selvage, so the next step that re-forges it is the one
  after. Each tier also sets floors for base stats (deploy/uniques/build.py): a weapon's level is at least its tier, up
  to 5, its attack is at least a set amount for its type, mostly about the median of official weapons of that type at
  that level, and an armor piece's defense (accessories aside) is at least a set amount for its slot. No floor is below
  the same floor of the tier under it, and no unique or set piece has less base attack or defense than one of its type
  in a lower tier: the floors rise to the strongest of them. From Tier 2, a unique's own bonuses (its script less what
  its base item gives, the midpoints of its rolls and any aura, scored as Power scores them) also have a floor for its
  slot and tier, 10% over the tier below's median: one under it gets a tier bonus that makes up the rest, ATK% on
  weapons (MATK% on staves and magic weapons), Max HP% on armor and all stats on accessories. One with more than twice
  the next tier's floor (its own floor at Tier 7) belongs a tier up, and deploy/test_uniques.py flags it. Set pieces
  have no bonus floor: their strength is the set. A kill rolls once for each tier its monster's level allows, from about
  one Tier 1 unique in 10,000 kills to one Tier 4 in 100,000 and one each of Tiers 5 to 7 in 50,000. From level 185 Tier
  6 rolls at twice its chances, and from 215 Tier 7 (.ChaseSecond), because its second wave doubles how many share the
  roll. From 235 Tier 7 rolls at three times its chances (.ChaseThird), for its third wave. Elites have far better odds
  at every tier, mini-bosses from Tier 2 (1.5% at Tier 2 down to 0.25% at Tier 4, and 0.5% at Tiers 5 to 7) and MVPs
  from Tier 3 (4%, 1.5%, then 2% at Tiers 5 to 7). A field boss drops its own unique 1.5 to 2.5% of the time and an act
  MVP 4% (#155); Venture bosses 3%, since their runs turned out to take minutes (#195). Map Stars chests can hold
  uniques and set pieces too. Set pieces get a separate roll at the same chance. More uniques in a tier share its drops
  rather than adding to them. A tier's chance doubles after twice its expected kills without a unique, and one drops for
  sure at three times. At least 60% of drops are ones the finder's job can wear, and the tier shows in the description
  and in the announcement, which only the finder sees. Uniques that drop only from their own monsters also come with
  their bonuses rolled and are announced the same way, though not when they drop from quest waves. Finding one doesn't
  reset the bad-luck count. All of a player's Item Find raises their chance, not only what they wear.
- Rare drops should be noticeable when they happen, through server announcements, effects or colored names.
- What ordinary monsters have on their own lists drops at 2x, and what bosses have at 1x (#344; loot was at 3x and 2x
  before). What buys gear outright kept its pace through higher rates of its own: the Vacancy's and the Last Anvil's
  Tempering Stones, Moon Shards and the trophies that go with them, Sun Coins, Illusion Stones and what Bangungot drops.
  Fetch quests that would have taken much longer got quest drops (db/import/quest_db.yml), which go straight into the
  bag.
- A pillar of light is for what's worth walking back for: uniques, set items, cards, Radiant and Corruption Shards,
  treasures, and whatever a monster drops less than 0.5% of the time. Nothing else gets one (#344), since a screen full
  of them says nothing. @rareloot goes by the same 0.5%.
- Most loot can drop from almost any monster, at different rates. Beyond its own drop list, each monster rolls on
  shared pools chosen by its level, so higher-tier pools are gated by monster level and the rarest chase items can
  come from any monster strong enough to roll them.
- Gear comes in six tiers by base item (a Knife is tier 1, a Damascus tier 4, gear that needs level 100 tier 5 and
  level 170 tier 6), and a higher tier rolls bigger bonuses, like Diablo 2's item levels. A character's level caps the
  tier its rolls use (#183). Monsters drop gear of the tier their level reaches, and elites one tier higher, so loot
  keeps pace with the character.
- Set items drop like uniques: each piece has a small bonus of its own, and wearing more pieces of a set adds bigger
  ones, like Diablo 2's sets. A full set should be worth chasing next to uniques, so it adds a mechanic too: a
  skill, an effect on kill or on being hit, or a class's playstyle (Cloaking for the Nightstalker's Garb, a second
  Double Strafe for the Sharpshooter's Kit).
- Charms, like Diablo 2's, are small items that only carry bonuses. They go in the six shadow gear slots, which
  pre-renewal leaves empty, so they add power without replacing gear: Fang (weapon, offense), Ward (shield, defense),
  Heart (armor, life), Stride (shoes, speed), Whisper (earring, spellcasting) and Star (pendant, fortune). Each has
  its own bonus pool, drops in the monster's tier with 1 to 3 bonuses, and the Artisan can use shards on it or salvage
  it.
- Unique charms, like Diablo 2's Annihilus or Gheed's Fortune, are uniques for the charm slots: a mechanic and
  rolled bonuses that sit next to whatever gear a build wears. Bloodlust charges on kill, Assumptio when hit, a
  Magnum Break pulse on kill, Second Wind at low HP, Lord of Vermilion off bolt spells, shards from kills and double
  attack with any weapon (more with the Double Attack skill), plus two level 1 charms for leveling (healing on kill,
  Lightning Bolt on attack). They drop and roll like any unique.
- Masterwork bases (#96, deploy/masterwork/spec.py) sit between a plain base and a unique: gear bases with fixed
  properties of their own, on top of the 0 to 4 random bonuses every dropped base rolls, so they craft like any base.
  Each has inherent bonuses, steps that turn on at a base stat of 50, 70 and 90 (base stats only, so the bonus doesn't
  flicker as other gear changes) and steps at refine +5, +7 and +9. Refining raises only their DEF and turns on their
  refine steps. A tier with Masterworks drops one in place of a plain base 10% of the time. The Salvager takes them
  only one at a time, for twice the dust. The first family fills the gaps in the plain bases: six Tier 3 boots, one
  for each stat, and three Tier 4 garments with refine steps only. Six Tier 4 accessories, one for each stat, fill the
  Tier 4 accessory gap and pair with those pieces: wearing an accessory with its partner adds a small pair bonus,
  worth less than one good bonus of the tier so a well-rolled piece can still beat a pair. The VIT, INT and DEX
  accessories pair with a garment as well as their stat's boots. Accessories can't be refined, so they have no refine
  steps. The Spiritual family (a robe, a hood, a shield and sandals, built around SP, healing and ranged skills, with
  pairs among themselves) is the Fallen Monastery's reward: its chest gives one in place of its piece of gear one
  time in three, and monsters never drop it. Attuning gives each Masterwork a choice of two foci, one-line bonuses
  shared across the families (spec.py's FOCI): the Artisan turns it into its focused form, '<name> of <focus>', an
  item of its own so the client's tooltip shows the focus, for an Ascension Shard and 100 Shard Dust, and changing the
  focus costs the same. A pair bonus counts any form of its partner.
- The shared pools drop the server's own Health and Mana Potions, sized by monster level, rather than official
  potions, so loot doesn't flood the market with valuable ones like Blue Potions. Potions are common: a Health
  Potion about every four kills and a Mana Potion about every eight, enough to carry a hunt without a trip to town.
  Magnifiers drop more often than gear, so finds can be identified in the field.
- Every HP potion Alchemists don't brew heals half again as much as the official one, the Light and Novice Potions and
  the server's own Health Potions included: an Orange Potion heals 158 to 218 HP, and a Health Potion 68 to 98, a
  Medium one 263 to 353 and a Large one 488 to 608. Herbs, food and Mana Potions are unchanged.
- The potions Alchemists brew heal about two thirds more than the server's own Health and Mana Potions of the same
  weight, so brewing is worth it (#140): a Red Potion heals 115 to 165 HP at weight 2, Yellow 440 to 590 at 3, White
  815 to 1015 at 4 and a Blue Potion 120 to 170 SP at 4. The Condensed (Slim) Red, Yellow and White Potions heal as
  much as the regular ones at weight 1, 1 and 2.
- The server's own materials sell for about as much as the better official materials of the monsters that drop
  them: the 75th percentile of the prices of those monsters' official materials with a listed drop rate of 1% or
  more, kept between 5 and 20 zeny per monster level, so hunting them pays like any other map. Past Act 5, where nothing
  official drops, a band's materials sell for about 6 zeny per monster level, or 7 from Skyfall on, whose monsters drop
  one each (#309). The Christmas event's monsters drop nothing official to price against, so its materials sell for a
  flat 10 zeny per monster level, and its currency (Candy Canes and Krampus's Horns) doesn't sell.
- Zeny comes from materials and valuables rather than gear (#309). Shops pay a quarter of what a weapon, a piece of
  armor or shadow gear is worth, whatever bonuses it has (gear_sell_rate), so spare gear is worth more as Shard Dust;
  before, four fifths of the zeny players got from shops was for gear with bonuses. Valuables have no use but their
  price, and say so: one for each level band, from the monsters of its zeny map and from thieves and hoarders elsewhere,
  and eight treasures that any monster can drop (loot.txt), the rare ones with a yellow pillar and the grand ones with a
  red one. They have their own locker kind, and loot filters touch them only by name.

## Elites

Elites should feel like Diablo 2's champion and unique packs: a rare, tougher group that's worth stopping for.

- Any normal monster on any map can spawn as an elite: giant and much tougher, with a few minions that follow it.
  Bosses and MVPs never do.
- Elites and minions give more experience and better chances at every drop, and an elite always drops gear with a
  bonus.
- Each elite rolls one to three modifiers (Swift, Vampiric, Burning, Blinking and so on, listed in AFFIXES.md), shared
  with its minions and shown in its name. Each modifier past the first raises the pack's experience and drop rates by
  half again, and the elite's gear drop has at least one bonus per modifier.
- Elites in the Haunted Woods are also Possessed: they shed Wisps as they lose HP, and killing every Wisp before the
  elite earns one more gear piece.

## Branches

Branches (#294, npc/custom/branches.txt) let a solo player call up one more fight: a Dead Branch an ordinary monster, an
Elite Dead Branch an elite and a Bloody Branch an MVP.

- **Drops:** one rule for every monster on a map's spawn list, whatever its own drop list says: 0.5% from ordinary
  monsters, 5% from elites and 10% from MVPs. Mini-bosses and rare spawns drop none, and neither does anything a
  script or another monster brings, so nothing can be farmed in a loop.
- **What answers:** a random monster within 15 levels of the user (25 for an MVP), who counts as no lower or
  higher than the pool's own ends. The pools are every ordinary monster or MVP on the acts' maps and in the Memory
  Rifts, from the same spawn data as the bestiary, so a new map's monsters join when deploy/bestiary/build.py runs.
- **What it counts for:** loot, experience, cards, the bestiary and card bounties, as in the wild. Never a quest, an
  Armory trial, an act's boss, an Echo or an MVP's first kill, which stay where the monster lives (.Branch$ in
  killhook.txt). The same goes for any helpers it summons.

## Marks

Marks give players agency over rare finds: a lucky shard can be traded toward something they choose.

- Marks are the Cash Shop's currency, shared by an account's characters. The Artisan in each camp pays them for crafting
  shards, one way, by rarity.
- They're the pity system, so they come as a steady stream: about 17 to 25 an hour in every band, against a dearest
  unique of 225 to 675. portal/src/calc/marks.ts adds up what hunting pays, paceReport.ts writes the result for the
  Crafting page's Marks tab, and calc.test.ts checks it against PROGRESSION.md's rule. The weekly kill bounties name
  monsters near the character's level, so they pay a band's players about the same each week.
- The Cash Shop sells uniques, set items and shards for Marks, and doubles as a catalog of the custom items. It also
  sells 30-minute boosts: Battle Manuals (+50% experience), Job Battle Manuals (+50% job experience) and Bubble Gum
  (+100% item drops). Dying costs no experience, so it sells no Life Insurance. Gym Passes are there too: each one, used
  from the inventory, gives a level of Enlarge Weight Limit (+500 weight, up to level 20, with two passes a level past
  10, #343). The shop also sells the +10 stat
  foods (30 minutes), Tokens of Siegfried, Giant Fly Wings, Kafra Cards, Neuralizers, Speed Potions, the elemental
  resist potions and level 10 Increase Agility and Blessing scrolls (#54). All of them stack with the Camp Cook's meals,
  which use statuses the Cash Shop's items don't (npc/custom/meals.txt).
- The Gambler, like Diablo 2's gambling, sells a random unidentified item of a type the player picks. For Marks it's
  always a unique or set item. For zeny, a steep price that grows with level, it's usually plain gear, sometimes with
  bonuses and rarely a unique or set item. The zeny gamble only offers gear whose shop price is at most its cost, so
  selling the winnings to NPCs never turns a profit.

## Crafting

Crafting should feel like Path of Exile 2's currencies: shards that drop as loot and change an item's bonuses at
random, so gear keeps improving between drops and there's a reason to keep every plain item.

- An item is Normal with no bonuses, Magic with 1 or 2 and Rare with 3 or 4, and no pillar of light shows which (#344).
  Every bonus should be worth having, even at the bottom of its range (no stat below +5), and a Rare rolls each value
  twice and keeps the better.
- Crafting has to beat what drops (#73): a bonus added or rerolled by a shard rolls from the middle of the drop range
  to a quarter past its top, so crafting is the only way past the top of the drop range.
- Essences add bonuses no drop has: movement speed on shoes, a bolt cast on attack on weapons, and Kyrie Eleison cast
  when hit on body armor and shields (AFFIXES.md). The Artisan makes them from shards and Shard Dust and sets one into
  an item's free bonus slot. More can follow, such as +1 to a skill's level or armor element.
- Catalysts target a kind of bonus without guaranteeing it (#73): a race's or an element's catalyst, dropped by
  monsters of that race or element, a Skill Catalyst (#183) from elites, mini-bosses and MVPs for the receiver's class
  line's skills, or a zeny offering for the find bonuses, gives the bonus a shard adds a one in three chance of coming
  from its group (AFFIXES.md). Two catalysts narrow it further, and three shards at once offer three bonuses to pick
  one from (#233): both cost more rather than make a result certain.
- Each shard does one thing: give a Normal item a bonus, add a bonus, reroll one, reroll the values, and so on.
  Results are random, but for zeny the Artisan can lock one bonus so a Turmoil or Radiant Shard leaves it alone (not
  on uniques). A lock costs 5,000 to 150,000 zeny by the item's tier, doubling with each earlier lock on the same item,
  so the more a player chases one perfect piece, the more zeny it drains.
- One bonus per item can be picked by hand (#229): the Artisan moves it from a piece in the bag for the same slot, over
  one of the item's own bonuses, and destroys the piece. That gives gear for other classes a use. The other three still
  come from drops and shards, so no one can hand-pick a whole item. The value is capped at the best drop of the
  receiving item's tier, and it costs twice a first lock plus 50 Shard Dust per tier, more than one Turmoil Shard try.
  Corrupted pieces, set items, mythics and Act uniques can't take one. The item's first bonus keeps the mark, next to its
  lock count (F_MovedBonus in crafting.txt).
- Shards are also the currency between players, so NPC shops don't buy them or Shard Dust.
- The Corruption Shard, like Path of Exile's Vaal Orb, is a last gamble on any item, uniques and set items
  included: nothing else (25%), an extra bonus no other shard gives (35%), every bonus half again past its
  range (20%), every bonus rerolled (10%) or a curse (10%). Its line takes the item's fifth bonus slot, shows in the
  item's bonuses as "Corrupted", and no shard changes a corrupted item again.
- Rarer shards drop less often. Only the two rarest, Radiant and Corruption, show a pillar of light (#344).
- One Artisan in each camp does every gear job from one menu: crafting with shards, refining, salvaging, trading four
  of a shard for one of the next kind up, pulling cards, trading shards for Marks and repairing broken gear, which is free
  (#225). Shard crafting works on equipped items for now; a proper item window can come later.
- The Artisan also breaks unwanted loot gear into Shard Dust, more for higher tiers and more bonuses, and trades the
  dust for shards. It gives every drop some worth, and it never takes anything worn, favorited, refined, re-forged or
  carded.
- Crafting trades (npc/custom/trades.txt, #231): the materials the classes craft with, as six trades (Brewing, Poisons,
  Runes, Elements, Cooking and Forging), each a weighted list. Rich spots are maps whose monsters also drop one of a
  trade's materials, from 8% in the Rotwood Den to 35% in the Vacancy, at any level. A character can also ask for a
  materials crate, at a camp guide or on the portal, which every act instance, Venture and Waystone chest then holds for
  them on top of its share. Before, Elder Branches, which nearly every rune takes, and five of the six poison herbs came
  only from a few monsters in the Memory Rifts. The item pages list the sources (deploy/items/build.py), and
  deploy/test_trades.py checks that every material the crafts take can be found. Traps are sold only: nobody crafts
  them.
- The Gathering Garden (npc/custom/garden.txt, #242, which replaced #231's free runs) is a farm without combat that the
  whole account shares: plants take 8 hours, wait forever once they're ripe and never die. Fennel's Almanac has 38 plants
  (deploy/garden/plants.yml), and every trade's material grows on exactly one, except for what a Genetic's bottles take:
  Prickly Fruit, Maneater Root, Maneater Blossom, Mushroom Spore and Fabric, which joined Brewing with #322 and only
  come from kills and crates. Each plant likes a trade beside it, a compost and a way of picking, which players work out
  by trying. A plant's tiers give more of its materials everywhere (F_GardenExtra) and save some when crafting
  (GARDEN_SAVE_VAR in skill_produce_mix). Neither perk is combat power, so both stay outside the limit on account
  bonuses. Harvests go into the Garden Chest, storage 14, which only the garden fills. Compost gives ordinary drops a
  use: a drop's points follow from its drop rate, and what an NPC shop sells makes none.
- Gathering hats (npc/custom/gathering.txt, #322) are for an hour spent on what a class crafts with, since nobody here
  sells it: on a trade's rich spots, an hour gives about 900 of the material the wearer tracks (90 of the kinds that
  come one at a time) at 1,350 kills, the pace of somebody who clears a spot far below their level. About 40% of it
  comes from deposits, which only their finder sees and which need no damage to open, so the hour doesn't depend on the
  class. Deposits are safe unless they turn out to be motherlodes or their finder wears the deposits' card. What the
  hats find weighs next to nothing and sells for so little that no haul comes near a zeny map
  (deploy/test_gathering.py). Fennel sells the hats to those they're for, and nothing announces them: the guide and the
  Almanac's page open with the first.
- Fennel gives an account 12 of the plants. Twelve more grow wild on 12 act maps (npc/custom/garden_finds.txt), each in an
  out-of-the-way spot that the Almanac has a clue for, and the last 14 are crosses. A cross comes up between two studied
  plants of its trade that grow side by side and have each had the neighbor they like: one try each time the two grow
  together, at 10% and 10 points more after each miss. An account's first cross always works, and A New Plant (98006)
  teaches it once two such plants are studied.
- From Mastery I on, a perfect harvest can be a giant (npc/custom/garden_giants.txt): three times as much, at 2% and a
  quarter point more after each miss, counted over all plants, and certain by the 40th. That adds about 11% to what a
  garden gives. The account's first is certain, and A Good Eye (98007) leads to it. garden_giant keeps the biggest of each
  plant on each account for the board, the site and the announcements of a new record. At 40 tiers in the Almanac the
  sprinkler waters every plot. #Features has a bit for each first: 2 for a cross and 4 for a giant.
- Fennel's Wheelbarrow (npc/custom/garden_barrow.txt) comes with four plants at Mastery II and tends the plots the player
  gives it. At noon and midnight UTC it picks what's ripe and plants the same again, for one Coal a harvest and the usual
  compost, so it saves a visit without raising what a garden can make. Its harvests never count for the Almanac, giants or
  crosses. Nothing runs in the background: the rounds are worked out when the garden is next looked at (F_BarrowRounds), and
  the site has the same sums (barrowRounds in portal/src/garden.ts).
- The six showpieces (npc/custom/showpieces.txt, deploy/garden/showpieces.yml) are what Mastery IV is for: each comes from
  two such plants of two trades, takes two plots for three days, and then helps the whole garden from the show bench. They
  give no materials, and a costume each. All six with every plant at Mastery IV fill the Almanac, and the Wheelbarrow's last
  size is the reward: full automation, for which only compost still takes hunting. Six Empty Stands (98011) introduces them.
- The Lodgers (npc/custom/lodgers.txt, 98008 to 98010) starts by itself at eight plots and 60 tiers and opens the east
  house, with eight more plots. One gives 25% more, and one makes giants twice as likely. Each of those has a lodger, a
  neighbor that every plant likes, and the player puts the third lodger beside any other plot. It helps one plot at a time:
  what's still growing where the player picks it up loses it.
- Gardens can be visited (npc/custom/visiting.txt). Each has a guest pot for one plant of a visitor's, and both accounts get
  half of a perfect harvest by their own level, so two friends gain about one plot each and a high-level friend doesn't fill
  a new player's chest. It pays nothing else, so nobody has to visit every day, and Bryony fills the pot of whoever plays
  alone. Both sides can be offline, so the door, the pot, the halves and the slate are tables. Company (98012) introduces it,
  and only to players who know somebody with a garden.
- The Under-Gardener (npc/custom/under_gardener.txt) opens the garden. It's the first quest that opens a feature: it
  starts by itself, teaches each step once at high speed, and is over for the whole account when one character finishes
  it. #Features has a bit for each such feature.
- Since #231 the Catalyst Supplier doesn't sell what players craft or gather for it: Poison Bottles, Blank Scrolls,
  Poison Kits and Amoena. It keeps the elemental points, since skills use those up as they are.

## The Training Grounds

- The Training Grounds (npc/custom/training_grounds.txt, #188) measure a build. A Drill Master in every camp opens a clearing
  for a party or a character, free and at any level, with three dummies that count what they take in 30 seconds and one that
  hits back and counts what it deals. A Training Post by each one sets its level, element, race, size, rank and defenses.
  Beside the middle dummy is a pond to wade into, for spells whose caster has to stand in water (Water Ball).
- The dummies are the engine's (UMOB_DUMMY), not monsters with endless HP: each hit counts in full and then the HP is back
  at its maximum, so effects that go by a monster's HP see a full bar. A dummy gives no EXP, drops or kill effects, since
  it never dies.
- A dummy's "typical monster" is an average of the act maps' monsters that fight, within a few levels of its own
  (area_power.txt). Power's typical monster is one smooth curve over all levels, which is too far off where a band's
  monsters jump, as at level 100. The dummy that hits back swings as often as it takes to deal what that monster would, so
  its number is what one monster does to you, not a map's.
- The Wooden Guard (98013) introduces it right after The Road Out, before a player has gear to compare, because it also
  teaches elements: the Drill Master hands over the fire converters for its second test. It's a feature quest like The
  Under-Gardener, and the two never run at once.

## The rifts' search

- `@rift` (npc/custom/rift_search.txt, #299) and the Journal's Rifts tab find a map in any Memory Rift by name, monster,
  card, kind or level, and go there. It comes before the rifts open more than ten maps a week, since a list of all 346
  would be no use to anybody.
- deploy/rifts.py writes what each map is found by, once for the game ($@RiftFind$ in rift_maps.txt) and once for the site
  (portal/src/rifts.json). Both search it by the same rules: every word starts a word of the same monster or of the map's
  names. Nothing about what's in a map is typed in by hand, so a rift map with new monsters only needs a rerun.
- Going from any town saves the walk, not the climb: a rift still has to be open to the character, and the map this week.
- Something in Mind (98014) teaches it. The log gives it after The Wooden Guard, one feature at a time, but a guide
  gives it to anybody who asks.

## The rifts' featured maps

- Each week a few of a rift's open maps are featured, with a theme until Monday (npc/custom/featured.txt, #299):
  Echoing, Crowded or Lucky. The rotation of ten maps a week stays. A theme changes what happens on a map (elites and
  Echoes, twice the monsters, twice the cards), and none of them is a flat rate on EXP or Item Find.
- The script picks them at random once a week, one from each part of the week's levels, so there's one for most
  characters. It keeps them in $RiftFeatured$, which the site reads. A map isn't featured two weeks in a row as long as
  its rift has another.
- The engine's part is the map's featured flag (src/map/featured.hpp). A Crowded map's spawn lines keep twice as many
  ordinary monsters. When the week ends, those too many don't come back once they fall.
- The golden monster (gild, src/map/bolt.hpp) is what makes somebody look up: after 80 to 120 kills an ordinary one
  nearby turns golden, runs, and has the loot of 20 kills on it (npc/custom/loot.txt repeats its rolls, mob_dead the
  monster's own drops). It has its card's chance only once, but at 5% or more. A miss isn't lost, since the next one is
  worth 20 more.
- Not Like I Remember (98015) introduces them, and nothing is locked behind it.

## The Troves

- Troves (npc/custom/troves.txt, #335) are something to open, next to drops and elites: six kinds of deposit that a kill
  can uncover on any map with stars, about one an hour. The pillar's color gives away how rare it is before anybody can
  see what it is.
- The chance follows the seconds hunted and not the kills, for the map as a whole, so slow and fast builds find the same,
  a party finds as many as one player, and one-hit kills on low maps gain nothing. Nothing raises it. Everybody on the
  map gets the full contents, so company only adds.
- What they add to an hour in a level's band: about 10% of its zeny map's zeny, about 12% of its shards, up to a sixth
  of its Tempering Stones, and 1.6 Marks next to about 20 (deploy/test_troves.py has the zeny). Zeny goes by the opener's
  level, and what upgrades gear by the map's, with the loot rules' roll for somebody far above it.
- A player's first comes within half an hour of their own hunting and is a Coin Pot, with a line on what troves are.
  That's all the teaching there is: no quest, and the site's guide opens with it.
- A trove goes after five minutes, or once everybody on its map has opened it. A dialog that's still open then has two
  more minutes, since a player whose NPC is gone can't move until the dialog times out.
- Their lights are hat effects on the NPC, in files that the client's table names but doesn't have
  (deploy/troves/lights.py), so they show for everybody who comes by later, too.

## Refining

Refining is a second way to improve gear, and a sink for zeny and materials late in the game.

- The Artisan in every camp, and a Refiner in each town refiner's place, take gear to +20. Each level adds the usual
  ATK or DEF and, on a unique or mythic (socketed copies included), 10% of every bonus it has, fixed and rolled, so
  +10 doubles them (#96). Past +10 each level adds 5% of the fixed ones only, up to 2.5 times at +20. Proc chances stay
  the same; their effects scale, those that scripts give (F_Grows) included. A skill's cooldown, after-cast
  delay and variable or fixed cast time keep their values, and so does the Menace's Grin's Perfect Dodge. Other gear's
  bonuses, set bonuses and cards keep theirs too. Every mythic and every unique outside the charm slots can be refined,
  accessories included, so all of them grow the same way and their tiers compare them unrefined (#154).
- Each try costs Tempering Stones and zeny, both growing with the level (#142): 1,000 zeny times the level squared, and
  1 to 4 stones up to +4, then 2 to 5. The stone's tier, one for each act, follows the level aimed at: Rough to +4,
  then plain, Fine, Flawless and Divine. Past +10 it's the third-class bands' own stones, any of them in any mix, so
  stones kept from the last band are never wasted.
- Up to +4 it can't fail, so the Artisan and the Refiners offer to take an item two or more levels short of +4
  straight there for all the stones and zeny at once. Past +4 the chance falls from 75% to 10%, and a failure takes
  one level off, never below +4; nothing ever breaks. A Warding Seal, mostly from elites and bosses, keeps the level.
  Each failure in a row on an item adds 5% to its next try. The pace simulation sets the numbers past +10: one item
  takes about 10 hours in a third-class band from +10 to +15, and 30 more to +20.
- Stones drop from monsters, and the Artisan and the Refiners trade Shard Dust for them. Once a character has outgrown
  a third-class area, its stones also cost 12 Marks each.
- The item tooltip always shows base values, so the Artisan, the Refiners and @refined list the gear's refined bonuses.

## Re-forging

Gear grows with the player instead of being replaced in each third-class band (PROGRESSION.md, Gear growth).

- The Artisan, and the portal, take a worn item into Emberfall and each area after it, one step at a time. A step raises
  its base ATK, MATK and DEF and its affix ranges, and an Act or Celestial unique's own bonuses. db/gear_steps.yml holds
  every number: the engine, the scripts, the portal and the calculator all read it.
- The item keeps its step in its enchant grade, whose official bonuses are switched off. Every item table already stores
  the grade, trades and storage keep it, and the client draws a badge for it, redrawn to show the band. The client has
  four grades, so an item past Soulfall's step shows that step's badge, and the Artisan, @refined and the portal name
  the real one.
- Refine, cards and bonuses stay, because the item is changed where it's worn and never made anew. A rolled value keeps
  its place in the range, up to the best a shard can make, and never falls.
- It costs the band's own Tempering Stones, the ones refining past +10 uses, and half once the account has taken gear
  for the same kind of slot that far. There's no zeny cost and no chance to fail.
- Any act's gear goes straight to the first step, so nothing has to be re-forged for bands the player has passed.
  Celestial uniques start at the first step, Empyrean ones at Skyfall's and Unwritten ones at Selvage's, so a later step
  gives those two only what it adds to the one they start at. Act uniques re-forge only where their skill is among a third class's top three, which is three of
  them (deploy/uniques/spec.py).

## Cards

Cards should stay worth wanting next to uniques and rolled gear. Every card drops at 0.1% from normal monsters, 0.5%
from minibosses and 1% from MVPs, ten to a hundred times the official rate. A pass over every card, tracked in
[CARDS.md](CARDS.md), makes each worth about two or three top rolls of its monster's tier, often with a new mechanic
instead of bigger numbers, and brings boss and MVP cards closer to a unique. The act maps' own cards follow the same
rules, and each map has one or two chase cards that a build can be made around, plus a set of three cards that gives a
bonus when worn together.

The server's own cards sell for about as much as the best regular drop (a listed drop rate of 1% or more) of the
monsters that drop them, kept between 100 and 300 zeny per monster level. Boss cards sell for twice that. Official
cards keep their official 10 zeny.

## Card Slots

- The Artisan also pulls cards out of worn gear for zeny, so a card can move on to better gear. Each card costs 5
  times the square of the player's level. A quick pull crumbles the cards 15% of the time; a safe pull costs four times as much and always works. It's a zeny sink.
- The loot's armor has no slots, so the Socket Shard, like Path of Exile's Jeweller's Orb, opens one at a time at the
  Artisan: up to 4 in a weapon, 3 in body armor and shields and 2 in anything else, keeping the piece's refine, cards and
  bonuses. It works on nearly all the gear players can get (UNSOCKETED in deploy/sockets/build.py lists the exceptions),
  but not on shadow gear or gear with its maker's name on it. Each slot count needs an item of its own, so
  deploy/sockets/build.py writes a copy of each piece per slot count, using the official one-slot item for armor bases
  where there is one. deploy/sockets/gear.txt numbers the copies of the gear that isn't loot, a unique or a set item.

## Power

Power (npc/custom/power.txt, #45, reworked for #69) is one number for how ready a character is, on the same scale as the
areas. It comes from the damage a second a character deals to a typical monster of their level and the damage they can
take from it, from their permanent stats: gear, cards, passive skills and lasting bonuses (the album and legacy), but no
buffs or meals. Hit and dodge chances, DEF, VIT DEF, crits and perfect dodge all count, and a caster's damage goes
through the monster's MDEF. However high FLEE is, at least 30% of monsters' swings count as landing, since they crowd
in. Three rough factors, to be tuned against players' reports, stand in for what stats can't show: how much skills raise
damage, a caster's damage per MATK, and how far potions and healing stretch a character's HP. Attack and defense each
get a power of their own: 20 times the level of the typical act area the character could match if their other side were
just as strong. Power is the average of the two.

- An area's recommended power (deploy/power/areas.py writes npc/custom/area_power.txt) comes from its monsters. It
  takes an attack, the damage a second needed to kill one in 10 seconds, and a defense, the damage a character must be
  able to take to last 20 seconds against it (from its ATK, attack speed and damaging skills; none for monsters that
  never attack, like plants). Each is put on the same scale as a character's, as if the other side matched a typical
  monster's. A map is rated by its strongest regular monsters (the strongest tenth of its spawns, MVPs left out), so
  weak monsters sharing the map don't hide deadly ones, and its power is the higher of the two sides: a character
  whose attack and defense both reach it can handle the map. The act maps' powers, fitted against their monsters'
  levels, set the curve, so an act map shows about 20 power per level, and a map whose monsters are strong for their
  level shows more. On the act maps the two sides are about even; the later acts' rifts take far more defense than
  attack (Splendide Field 1 takes about 1800 attack but 6200 defense), since their monsters hit very hard for their
  HP. Rifts aren't made easier to match; closing that gap is for future progression.
- Each act area and event hunting map shows its power under its name on entry with the character's own power and a word
  for the match: Extremely Dangerous, Dangerous, Challenging, Recommended, Comfortable or Trivial. When it takes half
  again as much of one side as the other, a second line says whether attack or defense matters most there. The waypoint
  menu and the rift menus show the same number beside each map. Where a map's hardest-hitting regular monster (its
  highest ATK, however few of that monster there are) could kill the character with one normal attack, given their Max
  HP, DEF and VIT DEF, the area banner warns of it. Skills can hit harder than the warning allows for. Quests, the
  instance and the event stones, which have no map of their own, still recommend 20 power per level at the midpoint of
  the levels they suit.
- Side quests show their "!" by power instead of level, 20 power for each level they used to need, and the Old
  Delver lowers players into his caverns from power 300. Power is recalculated at login and on each level-up, so the
  quest markers keep up; a gear change shows at the next area entry or @power. Equipment, job changes and mastery ranks
  still go by base level.
- @power shows power with the attack and defense it averages, the two numbers they come from (damage dealt a second
  and the damage the character can take), the smallest single hit that kills the character, and each worn piece's
  gear score (its ATK or DEF and bonuses, refine, cards and rolled bonuses, weighted by deploy/power/weights.py) to
  compare pieces. Gear scores aren't part of power.
- The portal's online list shows each character's power as of their last login, level-up, act area or event map
  entry, quest, instance or event offer, or @power, once the server has saved the character (every few minutes).

## Acts

The early game should play like Diablo 2's acts: a camp with every service, then connected areas that lead from one
to the next, so a new player always knows where to go and never has to look up a leveling guide.

- Five acts are planned, taking a character from level 1 to 99: Act 1 to about 30, Act 2 to 56, Act 3 to 72, Act 4
  to 86 and Act 5 to 99. Each level takes longer than the last, so the later acts cover fewer levels in about as much
  play.
- @act shows how far a player has come in the act they're in, or in the act they name: its waypoints, its map stars,
  the monsters of its areas that live in no other act's areas (discovered and mastered), its act quests and its side
  quests, with an overall percentage complete.
- Act 1 has 79 quests instead of 124 (#345): steps that belonged together are one quest, and hand-ins that only asked
  for a pile of loot are gone, though their people stayed. Kill counts are about half what they were. Each area's story
  ends with one unique of its own (61842 to 61850) in place of some forty fixed pieces, and the small quests pay
  costumes, titles, pets with their incubator, keys and manuals. A quest that was merged or dropped pays what it still
  owed at the next login (QuestsGone in npc/custom/acts.txt). No quest asks for a monster that's hurt but
  alive, or for a status only a monster can give, so all of them work the same at level 20 and at 275.
- A side quest in each act gives a permanent reward on top of its own, like Diablo 2's Lam Esen's Tome and Golden
  Bird: The Survey (Act 1) 2 stat points, The Lost Caravan (Act 1) 500 more weight, The Silted Well (Act 2) Max HP +3%,
  The Drowned Hymns (Act 3) 5 stat points, The Lantern Road (Act 4) Max SP +3% and The Allfather's Questions (Act 5) all
  stats +1. They last through job changes and rebirth. A character who finished one of these quests before it had a
  permanent reward gets the reward at its next login (npc/custom/boons.txt). The act quests' skill points last too:
  rebirth and the Baby change take them with the rest, and they come back with the second class (or an expanded Baby
  class such as Baby Taekwon).
- Fetch quests, recipe NPCs and a few trades count the items in Kafra storage and lockers too, so players don't
  have to carry materials around: the side quests, the Hatter, the Camp Cook, the Woods Hermit and
  Santa's Workshop Elf, the maps' treasure chests (#186), the trades of the Woods Hermit, Santa and the Star Atlas,
  the Shard Dust trades at the Artisan and the Refiners, the Artisan's Shard Exchange and trade of shards for Marks, and
  the Tempering Stones and Warding Seals that refining uses. What the inventory and storage can't cover comes from the
  lockers (plain copies only: not refined, carded, broken or with random options), then the rest from the inventory and
  then storage. Every new hand-in works the same way (npc/custom/fetch.txt).
- Each account has lockers beside its Kafra storage (#150), shared by its characters. It starts with one of 600 slots,
  named Gear Locker and set to take every kind of gear until its owner changes that (#291), and can buy up to nine more
  (#342):
  each unlocks for 250 Marks with 100 slots and grows 100 at a time to 600, for 1M, 2M, 4M, 8M and 16M zeny. Players open
  them with @locker or at a camp Kafra, though not during the War of Emperium or on PvP and GvG maps. Each has a name,
  which its window shows, and rules for the kinds of item Quick Stash puts in it (#263:
  consumables, ammo, cards, crafting materials, monster loot, keys with tokens and relics, weapons, armor, shadow gear,
  uniques with set items and mythics, costumes, Waystones), and it can take anything it already holds. @locker and the camp Kafras open,
  buy and manage them. Hand-ins count what's in them (above), and the rules menu says so.
- In towns and camps, Quick Stash (@stash, or a camp Kafra) puts the bag's loot away in one go: each item to a
  locker whose rules take its kind (one that already holds the same item, if it has room, or else the first with room,
  #247; the first locker comes last), and everything else to Kafra storage. It leaves equipped gear, favorites and the
  items on the character's Restock list, up to their amounts (#226), and as @stash items (or that Kafra's second option)
  all other gear too, but not Waystones. The rules and locks an account made on the site come before all that (#341).
  The Forager's Harness's courier, which runs in the field, also leaves chest keys, and supplies and Restock items no
  locker takes. Restock (@restock, or a camp Kafra) tops each Restock item back up to its amount from the lockers that
  take its kind or that a rule puts it in, then Kafra storage, and with the character's opt-in setting buys what's still
  short from the server's own shops ($@RestockShop$ in stash.txt) and, for the ammo the account has unlocked, the Armory
  (#239). Players set the list in game from what they carry, or item by item on their character's portal page
  (npc/custom/stash.txt).
- Homunculus: client-patch/AI/AI.lua is our own script for what it does by itself. (The client's own left it standing for
  good: it asked for each walk only once, attacked NPCs with a monster's look forever, and didn't hunt as a Homunculus
  S.) While its owner stands, it walks around them and hunts what's within 12 cells of them, about as far as the client
  sees. While they walk, it follows, and only fights what's near them. Lif and Amistr only defend, and help with what their
  owner attacks. Something it can't get to or hit, it leaves alone for 5 seconds, and twice as long each time after, up
  to 2 minutes; if that one attacks, never for more than 5 seconds. So it does with what its hits don't hurt, unless
  that one attacks or its owner attacks it. What can be hit forever, like Rimeholt's braziers, it never touches (PROPS
  in the script). On standby (Alt+T) it only follows. It uses no skills and picks nothing up
  by itself: that's what the Bondkeeper's Locket and the Forager's Harness are for. The Harness only gets it to take
  what lies within 2 cells of it without a beam of light (#344): when it emptied every kill into the bag, other
  characters felt slow next to it, and nobody saw the beams. It never leaves over hunger or too much food: its loyalty
  stops at the lowest (src/map/homunculus.cpp), and once it starves, the chat says what it eats and whether auto-feed
  is on. From level 99, monsters' HP grows much faster than its stats, so its damage to monsters is raised by its
  owner's level (#324, db/homunculus_rates.yml): its own hits kill an ordinary monster of the owner's area in about 10
  seconds, and from level 200 about ten casts of an attack skill do. deploy/homunculus.py works the table out from each
  area's monsters, and its test fails until a new area is in it. The raise never falls as the owner levels, and what a
  monster reflects is worked out without it, except by Magic Mirror. In the fourth-class areas, Dieter's Lava Slide,
  Magma Flow and Blast Forge do about half of another form's cast each time they hit; the rest is how it strengthens
  its owner. Magma Flow rolls its chance once for each hit it takes, not again for each monster around it as rAthena
  does.
- The Market Square (#153; `market`, a map of our own, reached from each camp's Market Porter or @market) holds the shops
  no camp has (npc/custom/market.txt). The endgame's NPCs stand on its north side: the Star Atlas, the Labyrinth Warden,
  the Hoard Seeker and the Tournament Herald, whose runs all lead back out to it. They stood in the Guild Hall until it
  and its Expeditions were removed (#241); accounts keep the variables both used. Its eight NPC stalls, which looked
  like players' shops and sold a changing stock of monster drops, are gone (#240). Its Alchemy Supplier sells what
  alchemists and homunculus owners need, apart from the camps' Tool Dealers: the herbs, priced so a brewed Yellow, White
  or Blue Potion costs about a third of the server's own potion it outheals, the bottles, Medicine Bowls and creation
  guides Prepare Potion takes, Stems and Poison Spores for Alcohol, the Geneticist's books and supplies, the Embryo,
  Stones of Sage and the food of every homunculus. Red, Yellow, White and Blue Potions sell to NPCs for less than their
  ingredients cost there, so brewing them to sell makes no zeny. Its Herb Pouch (1,500 zeny) gives each kill by its
  user's party an 8% chance of an herb for the monster's level, for an hour. Its Catalyst Supplier sells what the
  classes' skills use up or need on hand that the official towns' shops sell (cannonballs, Magic Gear Fuel and Mado Gear
  parts, Special Alloy Traps, paints, the ninja and Rebellion catalysts and more), plus the elemental points, the
  Warlock's spell books, the fourth classes' catalysts and the others nothing on our maps drops. Its Homunculus
  Researcher grows a Geneticist's evolved homunculus at level 99 into the Homunculus S they pick for 50,000 zeny, or a
  random one for free, as the official quest does. For 1,000,000 zeny it grows a Homunculus S into another one, which
  keeps its level, EXP, name and loyalty, has its stats worked out again as if it had been that one from the start, and
  gets its skill points back (homswap). Players sell their own items there through the Consignment Clerk
  (npc/custom/consign.txt): any class, up to 10 listings per character, each on sale for 7 days for a fee of 2% of its
  price, whether the seller is online or not. Twelve stalls go to the sellers with something on sale, first come first
  served, each taking on its seller's name, looks and chosen sign; the clerk and the portal's Market page show every
  seller. A sale's zeny goes straight to the selling character if it's online and otherwise waits at the clerk, as do
  listings that run out or are taken back. Prices can be lowered and listings taken back at the clerk or on the
  character's portal page, but raising a price costs 2% of the raise and happens only at the clerk. Equipped, favorite,
  broken, bound, rental and untradable items and pet eggs can't be listed.
- The five acts' camps are maps made for them, each built from its region's own tiles and buildings, and all share one
  order (MAPS.md): everyone stands in a ring around the fire, fountain or lantern, on the same cells in every camp, so a
  player who knows one knows them all.
- Act 1 takes a character from level 1 to about 30 in two or three hours. It starts in Hunter's Rest, its camp, and
  leads out through Greenwood Road, Spore Hollow, Wolfrun Hills and the Haunted Woods into the Moonlit Hollows. Every exit a
  minimap marks leads somewhere, so the act has side ways too: Rotwood Den is a cave passage from Spore Hollow to Wolfrun
  Hills.
- Greenwood Road, the act's first field (levels 1 to 12), is a sunny forest road where new characters find their feet
  (#199). Its seven monsters live in bands that get harder the farther they are from the camp's gate: Dew Slimes, Hedge
  Piglets, Dust Moths, Nettle Wasps around the hives up the west side, Grove Monkeys, and Briar Spiders in the thorns,
  with Lucky Hares in the meadows. About 205 of them spawn. Each teaches one thing: slimes sometimes split into two Dew
  Droplets; wasps, piglets and monkeys come to the aid of their own kind; a moth's dust makes its prey sneeze, a short
  Blind; wasps poison, but leave you alone until you hit one; monkeys pick up loot; hares never fight and bolt
  when hit; and spiders web the ground. Only the mini-boss and the boss are rare. The Old Tusker, a great boar in the
  southern meadow, calls two piglets once he is attacked, and every 15 seconds he paws the ground for a second and
  then charges where his target stood, so stepping aside avoids it. The Briar Matron, every 22 to 30 minutes, webs the
  ground and calls three Briar Spiders at a time, or five once she's below half HP. Elites are half as common as
  elsewhere and always Overgrown: 20% more HP, 20% slower, 3 extra Clovers and twice the chance at a unique. Four
  uniques drop only there: the Greenwood Bow from the monkeys, Lucky Hare's Foot, the Tuskhide Guard from the Old Tusker
  and Matron's Silk Shawl from the Briar Matron. Greenwood Twigs, Nettle Stingers and Briar Silk turn into arrows with
  Arrow Crafting.
- The road's people and events are in npc/custom/greenwood.txt. The Trail Warden by the gate gives First Steps, four
  optional tasks that each teach something and end at the Briar Matron. The Roadside Tinker makes six pieces of starter
  gear from the road's materials, each with one random bonus. Three side quests about the road's monsters open after the
  first First Step, or at level 12, and signposts give tips. Three Highwaymen (Roadside Cutpurses) ambush each player
  every 20 to 30 minutes, and steal a few zeny that beating them gives back with a bonus. Every 4 to 7 minutes a player
  gets a friendly moment instead: travelers, a signpost's tip, or rarely a rainbow with 5% more drops. The Wishing
  Flower, out in the quiet east, gives 2% more EXP for 5 minutes for 10 zeny, once an hour. For Wanted: The
  Roadside Gang, the gang also waits at three marked places, and walking up to one springs the ambush. The first card,
  chest and star on an account each explain themselves once.
- Fallowfield Farms (levels 2 to 9), off the road's west side, is a lakeside farm having a bad season, with moles coming
  up underfoot and thieves carrying off the harvest (#209, npc/custom/fallowfield.txt). Clover Grubs and Burrow Moles
  roam all of it, and the rest keep to their own part: Thornback Beetles, which roll into a ball before they stun, in
  the orchard in the west; Brook Toads on the lakeshore; and Roadside Cutpurses at their camp in the southern woods.
  Beetles and cutpurses come to the aid of their own kind, and cutpurses pick up loot. A mole from nearby pops up under
  whoever is walking every 12 to 25 seconds. Every elite is Fattened: half again the HP, slow, and spilling potions as
  it loses HP. Rook, the cutpurses' boss, comes back to the camp every 10 minutes, calls more of them and throws pepper
  that blinds, with a second to step aside. Furrow, a giant mole, comes to the big southern field every 15 to 20
  minutes. He digs under and comes up under someone two seconds later, out of reach in between, until half HP, when he
  tires, stays up, swipes faster and calls moles.
  At half past every hour the cutpurses raid the farmyard's four carts for 10 minutes, take a sack each and run. Whoever
  beats five gets a Harvest Basket for each cart that still has a sack, and a Bronze Key if none was lost. Farmer Hale's
  A Bad Season is four tasks: deliver three lunches and follow a trail of spilled grain, steal Rook's ledger without
  being seen, work out from it which trough he feeds something from, and beat Furrow. The side quests are Posy's Lost
  Ducklings, for the Costume Duckling Hat, scarecrows to build and stand up for Mabel, and moles to beat within 5
  seconds of coming up. The farm has no craftsman and no token shop: everything it gives, it gives outright. Four
  uniques drop only there: the Thornback Shell from its beetles, the Cutpurse's Knife from its cutpurses, Rook's Pepper
  Pouch from Rook and Furrow's Claw from Furrow. Its west and south roads are closed.
- Spore Hollow, the next field (levels 12 to 18), is a damp, glowing forest of fungus, reworked for #200 around status
  effects and elements. About 230 monsters of six kinds spawn, weaker by the road and harder to the west: Capspores,
  which puff Sleep at anyone up close; Rot Roaches around the rotting logs, which attack on sight, poison and scatter
  when hurt; Glowflies in groups of three, which come to each other's aid; Pearl Snails at the spring, with shells that
  weapons barely scratch and no defense against magic; Shriekroots, rooted in the south, whose scream stuns whoever comes
  close; and Hollow Bats, the first Dark monsters, which attack on sight and drink blood. The Bloodwing, its mini-boss,
  screeches every 15 seconds and dives a second later on the spot its target stood on. The Glowfly Queen, every 22 to 30
  minutes, calls four Glowflies, blinds everyone near her at half HP and calls six, and below a fifth gathers her light
  into a burst to step out of. Elites are always Sporebound: 3 extra Glowcaps and 5 Spore Caps, and a spore cloud where
  they die that puts anyone who stays in it to Sleep. Every monster has a card of its own. Glowdust, Shriekroot Fiber and
  Mossy Pebbles turn into arrows with Arrow Crafting. Five uniques drop only there: the Sporecap Hat from the Capspores,
  the Shriekroot Staff from the Shriekroots, the Hollow Pearl from the Pearl Snails, the Bloodwing Cloak from the
  Bloodwing and the Glowsilk Robe from the Glowfly Queen.
- The hollow's people and events are in npc/custom/spore_hollow.txt. The Mycologist's Survey is four optional tasks on
  resistances, distance, elements and reading a warning, ending at the Queen. The Mycologist also makes seven pieces of
  gear from the hollow's materials, mostly resistances. Two side quests open after the second survey task, or at level
  16. Every hour, on the hour, the Glow Bloom lights the hollow for 15 minutes: Glowcap patches to pick, 20% more base
  EXP and drops, half as many Glowflies again and no Sleep, with 1 to 3 Bloom Tokens for every 5 patches picked and
  one for 50 monsters beaten. Every 4 to 7
  minutes a player gets a quiet moment, none of which starts a fight.
- Mossgate Gardens (levels 13 to 17), off the hollow's southeast, is a noble's garden laid out in a ring, gone wild,
  that blooms for whoever works out what its beds want (#210, npc/custom/mossgate.txt). Mosshoppers, which leap away at
  half HP, and Rootworms, which come to the aid of their own kind, roam all of it. Nutthieves keep to the north meadow,
  pick up loot and help themselves to a Health Potion each, which they drop when beaten. Bloomtraps, rooted in the east
  and south, hold whoever comes close, and Root Lurkers vanish into the roots of the southwest as they give chase. Every
  elite is Thornclad: every 10 seconds it bristles, and for 3 seconds throws back a third of the melee damage it takes.
  Five beds each suit one of five seeds, which the five kinds of monsters shed. A bed shows two of the three things its
  seed likes (sun, water, stones), and only one way of filling all five works. A wrong seed comes up as a Bloomtrap.
  With all five planted the garden blooms for 15 minutes, with 20% more base EXP and drops, and the Thornmother comes up
  in the southeast; then the beds rest for 20 minutes and change. She never moves: vines come up under players and hold
  them, she grows Bloomtraps at 60% HP, and below 30% her pollen burns everyone within 4 cells. The Hoarder, who comes
  back to the north meadow every 10 minutes, showers nuts and heals from a stash at half HP until someone breaks it.
  There's no token shop. Whoever planted a bed gets tea for the bloom, and counts blooms: the first opens a way between
  the greenhouse and the gatehouse, the third gives a costume, and the fifth a Silver Key and an Album Page.
  Groundskeeper Bryony's The Gardener's Folly is four tasks: see the garden's four sights and plant a window box, beat
  the Hoarder, answer a riddle from the old gardener's journal, and beat the Thornmother. The side quests are Pip's
  timed run around the ring, with a record for the whole server, and flowers for the Lady's statue. The Nutcracker drops
  only from Nutthieves, the Hoarder's Cheek Pouch from the Hoarder and the Thornmother's Vine from the Thornmother. Its
  south road leads on to Wolfrun Hills.
- Rotwood Den (levels 15 to 20), between Spore Hollow and Wolfrun Hills, is an ant nest that swallowed an old mine, and
  ringing the miners' shift bell still wakes it (#208, npc/custom/rotwood_den.txt). Brood Workers carry food along every
  tunnel, and six at a time are laden and drop it. The rest keep to their own part of the den: Brood Soldiers, which
  come to the aid of their own kind, in the north gallery and by the way out to the hills; the Dead Delvers, miners who
  never came out, in the Old Dig in the west; rooted Corpse Blooms, which poison from range and leave a cloud of spores
  where they die, in the green caves in the middle; and Brood Nurses, which heal the hurt, among the Amber Egg Sacs in the
  hatchery in the north-east. An egg sac hatches a Brood Worker once someone has been near it for 30 seconds. Every elite
  is a Broodcaller, which lays two eggs at half HP. The Delver Foreman comes back every 10 minutes: he brings the roof
  down on his target's spot every 15 seconds and whistles up three Dead Delvers at half HP. The den's boss, the Brood
  Queen, comes every 22 to 30 minutes and stuns her prey. She calls Brood Soldiers out of the walls, below 60% HP lays
  clutches of eggs that hatch into more, and below 30% attacks faster, poisons and has nurses come to heal her.
  Anyone can ring the shift bell at the crossroads, once an hour (10 minutes after a loss), and hold it against five
  waves for Swarm Amber; until 15 minutes after the ring the den gives 20% more EXP and drops and has 8 more egg sacs.
  The Shieldwright's forge in the Old Dig makes the Delver's set (Insect damage), the Foreman's Pick and the Broodplate
  Shield from the den's materials, and sets a worn piece of the set in Swarm Amber, its better version. The Mine Clerk's
  The Last Shift is four tasks: find the lost crew's tags and work out from them the order they were lost in, lay the
  crew and the foreman to rest, set three charges and beat the Queen. Two side quests come after its
  first task: a stolen wedding ring, with a choice of whom to give it back to, and nurses to beat before they heal.
  Every monster has a card of its own, the boss included. The den's monsters also drop Brood Chitin and Lamp Oil, which
  Arrow Crafting turns into Iron and Fire Arrows. Five uniques drop only there: the Soldier's Mandible from the Brood
  Soldiers, the Delver's Helm from the Dead Delvers, the Amber Charm from the Amber Egg Sacs, the Foreman's Axe from the
  Delver Foreman and the Brood Queen's Carapace from the Brood Queen.
- Wolfrun Hills (levels 20 to 26), the rocky hills past the Rotwood Den, is the hills of wolves and poachers (#202,
  npc/custom/wolfrun_hills.txt). Hill Wolves, which come to the aid of their own kind, roam everywhere but the outpost,
  thickest on the western slopes. The rest keep to their own part of the hills and take 10 to 25 seconds to come back:
  Crag Condors on the northern crags and the eastern ridge, leaping back after they strike; Poachers, the hills' only
  archers, at their camp in the south-east, running when they're losing, among twice as many Poacher Trappers, who take
  a second to slash and lose the slash if they're hit; Cave Bears in the southern bowl, stunning; and the slow Cairn
  Golems, old waymarkers that woke, among the western cairns, shrugging off every status. Every elite is an Alpha: it
  calls two of its kind (an Alpha Poacher calls Trappers) when it first fights, lifts the attack of the monsters around
  it by 10% while it lives, and drops three Hill Wolf Fangs. Two rare monsters respawn slowly: the Poacher Chief, who
  drugs his prey to sleep, blows his horn for two Poacher Trappers and a Poacher and throws nets that pin whoever stands
  where they land, and Old Greyback, a grizzly that rears up before a roar that stuns everyone near it and calls two
  Cave Bears at half HP. The hills' boss, the Pack Leader, is the old matriarch driven mad by a poacher's arrowhead. She
  comes to the Howling Crown, a ring of standing stones in the north-east, every 15 to 20 minutes, pounces a second
  after she crouches and howls for wolves; at 65% HP she leaps to a ledge out of reach and sends three waves of stronger
  wolves, and below 30% she fights faster and her bites bleed. Each character beats her once to decide her fate, and
  gets a title for it. At half past every hour, a Moonrise Hunt brings 6 more
  Trappers and 2 more Poachers, two running packs of eight wolves, pup cages and snare lines for up to 4 Moon Tokens,
  and 20% more base EXP and drops for 20 minutes. Each player gets a moment every 4 to 7 minutes: a howl, a trapped pup,
  a hidden snare, a warm cairn stone or a passing shepherd. The ranger captain's Wolfrun Hunt (five tasks) ends with
  the Pack Leader, the Quartermaster makes eight pieces of gear from the hills' materials and trades Moon Tokens, and
  Wren wants three wolf pups freed. The regular and rare monsters each have a card of their own, and the Pack Leader has
  hers. The hills' monsters drop Cairn Shards, Bear Sinew, Crag Plumes, Hill Wolf Fangs and Snare Wire; Arrow Crafting
  turns the first three into Steel, Stun and Sharp Arrows. Six uniques drop only there: the Forest Hunter's Recurve from
  the Hill Wolves, the Waymarker Buckler from the Cairn Golems, the Updraft Mantle from the Crag Condors, the Poacher's
  Skinner from the Poacher Chief, the Greyback Hide from Old Greyback and Ulle's Cap from the Pack Leader.
- Adderstone Gulch (levels 16 to 21), off a trail in the hills' west, is a frozen canyon whose hot springs are the only
  warmth, and they're going cold (#211, npc/custom/adderstone.txt). Snow Hares, which bolt when hit, and Scrub Raccoons,
  which stand up for each other, roam all of it. Rock Adders keep to the four springs, and stiffen and crawl once
  they've been led away from one for 10 seconds. Frost Wisps drift through the eastern crevasses and Ridge Apes, which
  knock players back, hold the northeast ridge. The gulch's own condition is Chill: up to five stacks, each slowing a
  player by 6% for a minute, from Frost Wisps, Rimebound elites, both bosses and the storm. Springs, Mountaineer Kessa's
  hut, burning fires and Salted Cocoa clear it. Embers from her stove last 30 seconds and light four braziers, which burn
  for 10 minutes and give new embers. At a quarter to every hour the Whiteout blows them out for 10 minutes: anyone away
  from warmth gains a stack every 20 seconds, base EXP and drops are up 20%, and five of twelve named travelers are
  snowed in as snowmen, each needing an ember brought from fire to fire. There's no token shop. Everyone near a traveler
  who's dug out gets Salted Cocoa and that traveler's name in their page of the guest book, and 4, 8 and 12 names give a
  Bronze Key, a Silver Key and a costume. Whiteface, on the ridge every 10 minutes, throws snowballs that stun and calls
  two apes at half HP. Rimecoil, in the southeast hollow every 15 to 20 minutes, is cased in ice that takes most of what
  hits him, except within 6 cells of a burning fire pit: players light the hollow's three pits and draw him to them,
  while his breath freezes a line and puts out the pits near it, and icicles fall below 40% HP. Kessa's The Cooling
  Springs is four tasks: carry embers to the four braziers, follow a trail of frost, and beat Whiteface and Rimecoil.
  The side quests are Ivo's adders (a hunt where a stiff one counts twice) and a lost rope team's
  tokens (a search with clues). Whiteface's Mantle drops only from Whiteface and Rimecoil's Fang from Rimecoil.
- Memory Rifts (npc/custom/rifts.txt): as the act maps get monsters of their own, the classic ones live on in the rifts.
  Each camp has one, opened by the camp's instance guide, leading onto copies of the official maps, a set for each act,
  kept apart from the rest of the world: 140 in Act 1, 81 in Act 2, 44 in Act 3, 19 in Act 4 and 7 in Act 5. Each copy
  has its official spawns, MVPs included, so the album's sets and the twelve common cards stay collectible, but its rare
  monsters come back about as soon as the act maps' (#238, quicken in deploy/rifts.py) and leave gravestones that call
  them back for Shard Dust. A rift opens onto ten of its act's maps a week, a new ten every Monday, and works through
  them all (Act 5 has only seven, so its rift opens onto every one); its menu gives each map's recommended power (from
  its monsters' stats, see Power) and whether an MVP lives there. The Tidefall has a rift of its own (#205): ten maps
  that only renewal fills, all of them open, which Vinehaven's guide opens for anyone who can enter the Tidefall.
  Skyfall has one too (#236): eight maps at levels 161 to 184, opened by Skyreach's guide once Windscar Adrift is open.
  So does the Forge's Heart (#237): five maps at levels 185 to 193, opened by the same guide with the Unlit Forge.
  And the Unmade (#276): three at levels 200 to 214, opened by Torhild in Selvage. The Standstill's one, at level 228, is
  in it too (#308), since no other official map has monsters between levels 216 and 241, and so are the Vacancy's two, at
  levels 244 and 254 (#312), and the Last Anvil's two, the Forgotten Time Zones at level 263 (#313).
  Emberfall and the Glassfall share one (#299): seven maps at levels 107 to 123, all of them open, which Hunter's Rest's
  guide opens with Emberfall Road. Soulfall's (#299) has seventeen at levels 139 to 157, opened by Lanternhold's guide
  with the Wakeful Heath, and it opens ten a week.
  A later band's goes at the end of BAND_RIFTS (deploy/maps.py), and also needs an option in its camp's guide
  (F_GuideMenu), a case in F_RiftReached, a name in F_BestArea, its number of featured maps ($@RiftFeatures) and a
  region for its stars (RIFT_REGIONS in deploy/stars/build.py).
- The Haunted Woods is the act's darkest field: dim, blue-green light, fog and a haunting track of its own, with about
  230 spawns of ten regular monsters (#201), cloned from official ones and given new names, elements and behaviors. Lost
  Woodsmen, who beg for help, and Wisps, which slip away, are everywhere. The rest keep to places of their own: Ghost
  Wolves hunt in packs of five on the ring of paths around the deep woods, Pumpkin Wraiths and Jack-o'-Lurkers have the
  patch by the east entrance, Weeping Maidens the pond's shore, Wailing Banshees the graveyard in the southeast, and
  Lantern Ghosts, which teleport away when hit, and Night Mares the deep woods in the middle. A few Withered Willows
  stand around the woodcutter's cabin for his quest. The other dead trees, the Grave Spores and the Forest Wraiths moved
  to the Hangman's Grove, and come back for the Witching Hour. Its spirits drop Ectoplasm, and each of its monsters has
  a card of its own. Two bosses haunt it (npc/custom/haunted_woods.txt), the Headless Horseman every 30 to 45 minutes
  and the Hollow King, an MVP, every 30 to 45 too. The Horseman rides a loop through the woods, and the King holds the
  clearing at its heart. At 60% HP the King blinds those near him and raises a Hanging Tree and three Wisps; under 25%
  he flickers around the clearing and calls the Horseman to his side. The Horseman drops the Horseman's Lantern, and the
  King the Hollow King's Crown, a card and Hollow Crown Shards. The woods' monsters also drop five materials, five
  uniques found only there and consumables: Witchlight Candles against Blind, Hollow Tonics against Curse, Spirit Wards
  against Shadow and Ghost damage, Grave Dust that reveals hidden monsters, and Pumpkin Pies. The Woods Hermit by the
  west entrance makes four more uniques from the materials and the King's shards, and sells the candles, tonics and
  wards. Arrow Crafting turns Cursed Bark and the five materials into arrows. Every few minutes the woods scares whoever
  is in it: whispers, a ghost that's gone in a blink, a lost girl who turns into a Weeping Maiden, footsteps, a chest
  that bites, or a candle path that sometimes ends at a cache. Every two hours, or when somebody pays the hermit to
  ring the bells early, once in between (#264), the 20-minute Witching Hour darkens the woods and changes its music,
  doubles its Ghost and Undead monsters and sends a procession of Mourning Spirits along the Horseman's loop; the last
  spirit to fall leaves a Spirit Chest. During it, monsters give 25% more base EXP and drop items 25% more often, and
  every 50 kills earn a token that the hermit trades for a Silver Chest Key or a costume Witch's Hat. Graves, a broken
  wagon and the old chapel's ruins in the King's clearing dress the map. Four side quests (#201) end some of the woods'
  ghost stories: the Weeping Mother by the chapel wants her child's keepsakes from the Weeping Maidens (and the lost
  girl stops appearing to that account), the hermit asks players to follow the candles from five marked places (the
  Lantern of the Lost then costs half), a ghost-hunter at the south entrance wants three Lantern Ghosts and a Possessed
  elite beaten with none of its Wisps left, and a stablehand at the north entrance wants the Horseman beaten while the
  bells toll, in a Witching Hour or when the player pulls the old bell rope.
- The Moonlit Hollows' first floor (levels 22 to 26, #203), a flooded cave past the Haunted Woods, has five monsters of
  its own: Moon Jellies, which slow their prey; Silt Crabs, which hide in the silt until a Moon Jelly dies within 5
  cells of them; Ink Squids, which blind; Mire Kappas, which curse and every 15 seconds of a fight stop to bow for 3
  seconds (hit one while it bows and it spills the water from its dish, fighting at half attack for 10 seconds); and
  Fen Drakes, which strike with splashing water and spit frost. The Giant Dragonfly still comes every 5 minutes; every
  12 seconds of a fight it buzzes, and 2 seconds later it dashes 10 cells through its target, taking 20% HP from
  everyone in its line. Each of the five has a card of its own. Every elite in the Hollows is Moon-touched: every 10
  seconds of a fight it steps to within 5 cells of its target and hits 30% harder for 3 seconds, and where it dies
  moonlight pools for 8 seconds, healing 2% HP and SP a second to whoever stands in it. Each floor has its moments, a
  line and a sound every 4 to 7 minutes (npc/custom/moonlit_hollows.txt).
- Mirefen (levels 16 to 25), a marsh off Spore Hollow's south-west corner, is a drowned village on stilts that the
  Reedcutters have taken over (#212, npc/custom/mirefen.txt). It holds the Pale Newts, Bog Rats, Gloom Eels and Mossback
  Turtles that moved from the Hollows' first floor and the Carrion Flies from the Rotwood Den. Bog Rats and Pale Newts
  are everywhere; Gloom Eels keep to the long eastern boardwalk, turtles to the southeast shore and the isle, flies to
  the northern marsh, and Reedcutters to the village. The fen's own mechanic is the war drums: a Reedcutter in a fight
  near one of the village's three drums runs for it, and if it gets there, every Reedcutter attacks on sight for a
  minute and three come running. Players stop the runner, or cut the drum's skin beforehand, which keeps it quiet for 5
  minutes. There's no elite trait of its own. The Mirelights have no schedule: every monster beaten thickens the mist,
  and at 150 it closes for 10 minutes, with base EXP and drops up 20%, and then rests for 20. Six lights come up in it.
  Four wait for whoever follows them and end over a sunken cache, with a Waterlogged Chest for everyone nearby; two
  never wait, and end in three eels. Shrineback, on the southeast shore every 10 minutes, takes a fifth of the damage
  except for three seconds in every ten, when he rears up before a stomp that stuns. Vashk, in the village's hub every
  15 to 20 minutes, only fights whoever starts it. He sweeps everything 3 to 6 cells from him, so the way out is in;
  below 40% HP he then stabs at his feet, and he sends Reedcutters to the drums himself. Fenwarden Mira's The Drowned
  Village is five tasks: listen at three doors, walk Old Toll home from his cage, beat Shrineback and Vashk, and decide
  whether the Reedcutters stay or go. The side quests are Nell's live eels (a capture with a net) and Toll's
  undelivered letters (a delivery over three maps). Shrine
  Roof drops only from Shrineback and Vashk's Reach from Vashk. It has the Fenstalker album set (Stun resistance).
- The Hangman's Grove (levels 18 to 29, #201, npc/custom/hangmans_grove.txt), off the Haunted Woods' north by the pond,
  is a village that hanged people until the trees got used to it. Withered Willows and Shroud Moths are everywhere,
  Grave Spores have the burial ground in the southeast, Hollow Elders the old orchards in the west and south, Forest
  Wraiths the eastern woods, and Hanging Trees the Gallows Walk in the northwest. The grove's own mechanic is the
  Hanging Trees: they stand still while anybody nearby is looking their way (the way a character's body faces,
  playerdir), and jump two cells closer a second when nobody is. One that reaches somebody from behind takes 12% of
  their Max HP, at most every 5 seconds. Its roots are out of the ground for 3 seconds after it moves, and it takes half
  as much damage again, so players lure one with their back and then turn on it. There's no event and no elite trait.
  The Hangman has no timer: players dress his gallows with rope from the trees and cloth from the moths, and he rests 15
  minutes after he falls. He throws a noose at somebody every 11 seconds, which holds and hurts whoever stays on its
  mark. At two thirds and one third of his HP he hides in a line-up of three hoods that each say something. Exactly one
  of them tells the truth, and that always settles which one he is (the script draws until it does). Pointing him out
  leaves him helpless for 8 seconds, taking half as much damage again; a wrong guess hurts everyone nearby and shuffles
  them. Wat Tolley's and Magistrate Thale's Dead to Rights is five tasks: hear three of the hanged, find what's wrong
  with the court's ledger, walk the condemned's last walk past the trees, beat the Hangman, and give a
  verdict on the magistrate, who hanged them all on his own word: the rope or reading out every name, each with its
  title. The side quests are Tansy's swing, on the one tree of three that nobody was hanged from, and the five exhibits
  of Barnaby Strix, an owl and counsel for the defense. The Black Hood drops only from the Hangman. It has the
  Gallowsbreaker album set.
- Below it, the Moonlit Hollows' drowned crypt (F2 and F3, levels 28 to 32) holds the dead of an old moon-worshipping
  court and their keepers: Tomb Hoppers that curse; Chained Mourners that curse and knock their prey back with Spear
  Stab; Drowned Prisoners that help their own kind, slow their prey and cast Quagmire; Funeral Puppets that cast Soul
  Strike and hold their prey in place; Moon Acolytes that silence casters and, in a fight, make the monsters within 5
  cells hit 15% harder; Moon Hermits that fight only once attacked, then freeze and silence from range and hop back; and
  Moonstone Sentinels that never move but shoot from range. The Moonlit Lady's court on F4 (levels 33 to 36) has her
  Moon Foxes, which come to each other's aid and cast Fire Bolt; Foxfires that cast Fire Bolt and Meteor Storm; Masked
  Dancers that slow their prey; and her dead knights, the Lady's Sworn, who stun. Each of the eleven has a card of its
  own, and all eleven pay the act's best Job experience. They also drop Tarnished Silver, Mourning Veils, Moonstone
  Chips, Foxfire Embers and Lacquer Shards, which Arrow Crafting turns into Silver, Cursed, Crystal, Fire and Sleep
  Arrows. The Deadeye Warden, a dead archer of the court, respawns on F2 every 10 minutes; it shoots twice at a time and
  blinds, and every 15 seconds of a fight it takes aim, then 2 seconds later shoots for 35% HP unless its target is more
  than 14 cells away or behind a wall. At half HP it calls four Tomb Hoppers. The crypt's boss, the Crypt Warden, comes
  to F3 every 20 to 30 minutes; it curses, every 14 seconds chains a target more than 2 cells away to its side and
  raises its hammer, and 2 seconds later slams everyone within 3 cells for 30% HP. It raises four Chained Mourners at
  half HP. The Deadeye Warden and the Crypt Warden have a card of their own. Six uniques drop only in the crypt and the
  court: the Tomb Seal from the Tomb Hoppers, the Puppeteer's Strings from the Funeral Puppets, the Foxfur Wrap from the
  Moon Foxes, the Deadeye's Longbow from the Deadeye Warden, the Moon Hermit's Staff from the Moon Hermit and the
  Warden's Shroud from the Crypt Warden.
- Pilgrim's Rest, at the Hollows' entrance (#203), is the camp of Ilse the moon-silver smith. Every regular monster in
  the Hollows but the Foxfires and Moonstone Sentinels drops a material of its own (20%; the Ink Squid's Ink Sac, the
  Funeral Puppet's Funeral String, the Moon Acolyte's Censer Ash, the Moon Hermit's Hermit Bead and the Moon Fox's Moon
  Fox Tail replace official drops), and Ilse makes three sets from them: the Grotto set from the flooded cave (Water),
  the Gaol set from the crypt (Undead and Ghost) and the Court set from the Lady's court (Demon and Fire). Each set has
  three pieces, one of them an accessory; each piece takes 30 of one material and 10 of another, and all three add a set
  bonus. For 5 Moon Shards she makes a worn piece Moonlit, its stronger version, keeping its refine, cards and options;
  plain and Moonlit pieces mix in the set. Moon-touched elites drop one Moon Shard each, the Giant Dragonfly (40%),
  Deadeye Warden (90%) and Crypt Warden (always) drop them too, and Ilse makes one from 30 Moonstone Chips. The three
  guardians also drop a trophy (60%, 90% and always), and 3 trophies and 3 Moon Shards make its accessory: the Dragonwing
  Brooch, Deadeye Charm and Warden's Seal. The Giant Dragonfly has its own card now (AGI +8, ASPD +8% on a garment), and
  Ink Sacs replace Squid Ink in its tomb, Moon Fox Tails replace Nine Tails in the Hatter's Foxtail and Kitsune Mask.
- The Hollows have five side quests (#203, 91066 to 91073, 100 Legacy XP each through #HollowsLegacy): Relight the Path
  (Sister Avel at Pilgrim's Rest: five Dead Lanterns along the F1 water at 2 Jelly Glows each, the last showing a cache
  with a Bronze Chest Key), Mind Your Manners (the Kappa Elder on his island: the polite greeting, then 3 Mire Kappas
  beaten mid-bow), The Hermit's Riddles (an old hermit in an F3 side chamber: three riddles answered by the floor's four
  Moon Statues, Cracked Bell and Censer, then 5 Moon Hermits; the title Morning Person), The Broken Oath (the Sworn
  captain's grave on F4: 8 Oath Ribbons; the title Captain's Oath, achievement 290002, and an hour of +3% damage
  against Dark monsters) and The Last Dance (a lucid Masked Dancer on F4: 10 Masked Dancers, then five random dance
  steps repeated in order; a Costume Dancer's Fan and a Silver Chest Key). The ghost blacksmith on F2 and the grieving
  puppeteer on F3 make the Mourner's Shackle and the Puppeteer's Spool from their dead's shackles and strings.
- The Moonlit Lady (#203) is level 38 with 90,000 HP and comes every 20 to 25 minutes, with four Lady's Sworn (her only
  summon now). Each Sworn within 9 cells turns aside 15% of the damage she takes, up to 60% (moonlit_hollows.txt heals
  it back each second). Below 60% HP she goes immune on her dais and lights four Moon Lanterns (2,000 HP, no experience
  or drops), each sending out a Foxfire every 10 seconds, up to eight around her court; if any still burn after 60
  seconds she heals 10% and they relight, and if no living player is left in her court she comes down. Below 30% she
  attacks 30% faster, a ring of foxfire hits everyone within 3 cells for 25% HP every 12 seconds, 2 seconds after a
  mark, and two Moon Foxes join her every 30 seconds, up to six. Her official MVP weapons and the Moonlight Flower Card
  gave way to her own card (Fire resistance 15%, Max SP 5% and Decrease AGI on whoever hits, on a garment, at 0.02%),
  Oridecon, an Old Blue Box, an Old Card Album and Moon Shards (50%), the Veil rose from 4% to 6%, and an Old Violet Box
  and a Yggdrasil Berry replace the Fox Tail for the MVP. The kill hook always drops a Lady's Moon Hairpin, and Ilse
  makes the Foxmoon Brooch from 5 of them and 5 Moon Shards. A character's first kill gives the title Moonbreaker
  (achievement 290003) and, once per account, 2,500 Legacy XP.
- The Moonlit Vigil (#203, quests 90004 to 90012) took the place of Beneath the Woods, the Camp Elder's Lady quest.
  The Elder's Missing Pilgrims sends the player to Sister Avel at Pilgrim's Rest, who takes it back and gives the next:
  one quest a floor (#345). F1 is 15 Moon Jellies, 10 Mire Kappas, the satchel the Kappa Elder found (A1Satchel) and the
  Giant Dragonfly; F2 is 15 Drowned Prisoners, 15 Chained Mourners, the Ghostly Clerk's roll (A1Ledger) and the Deadeye
  Warden; F3 is 20 Moon Acolytes and the Crypt Warden; and F4 is 15 Moon Foxes, 10 Lady's Sworn, Brother Oren by the
  court's tea house (A1Pilgrim) and the Lady. Finishing F3's takes the Crypt Warden's Shrine Seal (F_HollowsKill) and
  starts F4's, and F_ActLocked keeps F4's door and waypoint shut until then. The ranger captain at Pilgrim's Rest takes
  the last. Each gives a choice of three pieces from monsters of levels 20 to 40, and Avel's three a Silver Key and
  potions too; she keeps F3's (A1Seal) until the player comes by. Once found, Oren stands by Pilgrim's Rest's waypoint,
  cloaked for everyone else. Characters who had beaten the Lady or finished Beneath the Woods get the Vigil done at
  their next login (the Camp Elder).
- The Lady's Procession (#203) crosses F3 every even hour and the first time each character comes down to F3
  (A1Procession): the Lady's Herald, an NPC, walks from the west halls to the Shrine Door in about 5 minutes with 6
  Masked Dancers and 4 Lady's Sworn that fight only when attacked. Breaking the escort before she gets there drops a
  Moonlit Invitation (60470) at the feet of everyone within 15 cells of her. On F4 the Fox-Sealed Door, at the back
  of the Lady's court, takes one for 10 minutes in the Lady's guest room (a1_guest, a pavilion in her
  lake): a gift box with a Silver chest's loot from F4 (F_StarLoot in stars.txt) and 3 Moon Shards,
  and her diary.
- Emberfall (#164) is the pilot of a world that changes after Act 5: rather than more acts, the acts players already
  know change, with new monsters, quests and secrets for third classes at levels 105 to 112 (95 to 99 until #171). When
  the Valkyrie Queen falls, a burning piece of her Einherjar Forge comes down in the Greenwood. Emberfall Road (levels
  105 to 107) and Emberfall Hollow (106 to 109) are Greenwood Road and Spore Hollow where it burned, with ember-red
  light and music of their own, and they are Act 1's areas like the rest, with waypoints, Map Stars and the Bestiary's
  Devoted and Exalted. A scorched trail in Greenwood Road's north-west corner leads in, and the way back is in the
  same corner of the burned road. Only characters who have beaten the Valkyrie Queen get through or travel there by
  waypoint (F_ActLocked in acts.txt, from $@A1Unlock), and everyone else is turned back by the heat. Scout Ylva, a
  Skyreach scout beside the trail, turns everyone else away and sends those who have beaten the Queen in (The Falling
  Star: 15 Ember Boars and 15 Slagback Beetles). The road has forged versions of Greenwood Road's beasts (Ember
  Boars, Slagback Beetles, Cinderwasps, Scorched Apes and Molten Hares); the
  hollow has Soulcaps, Kindleflies, Coal Roaches, Cinderdrops and rooted Blazeroots that cast Fire Ball. Fire mixes with
  Earth and Ghost, so no one weapon element answers everything. Each has a card; the chase cards are the Slagback
  Beetle's on the road, the Blazeroot's and the Kindled Regent's in the hollow and the Unfinished Einherjar's in the
  crater, and each map has a three-card set. They drop Smoldering Hide, Slag Chitin, Soulfire Spores, Kindled Wings and
  Blazeroot Fiber, and all of them Forge Heartcoal, the Einherjar most often. Map Stars gives Emberfall a region of its
  own after Lutie, so mastering Act 1 never waits on it; @act 1 does count its waypoints, monsters and side quests, so
  Act 1 shows what's left for after Act 5. Once The Falling Star is done, Ylva sends players after three pieces of
  cooling slag, one on the road and two in the hollow (Where the Fire Fell). Finishing it opens a cleft in the hollow's
  south-west roots into Forgefall Crater (levels 107 to 112), the cave where the piece came down, with the Unfinished
  Einherjar who fell with the forge, Unfinished Archers, Crucible Slags, Skyglass Shards and its own waypoint. Hunter's
  Rest's Camp Cook makes two dishes from Emberfall drops for characters who have beaten the Queen (meals.txt): a
  forgefire roast (ATK and MATK +5%) and an ashcap broth (10% less damage from bosses). The camp's Hatter sews those
  characters a Camp Fire Hat from Emberfall drops (VIT, Max HP, ATK and MATK, fire resistance and a Fire Ball when hit).
  The card album lists two Emberfall sets, Emberfall Road and Emberfall Hollow (which takes in the crater's cards),
  under an Emberfall heading after Act 5: they belong to no act, so they don't hold back Act 1's title and bonus.
  Emberfall's unfound monsters already show as ??? in the Bestiary, like every area's. What happens on the three maps is
  the next item's.
- Emberfall's three maps were reworked together (#214) and rebuilt in #352, each with one idea of its own. On the road
  (npc/custom/ember_road.txt) it's fire. Wildfires start along the slag every 30 seconds, grow to 3 cells, burn whoever
  stands in them, monsters included, and don't get past the slag that a Beetle leaves. Two of a kind in the same fight
  melt into one after 5 seconds next to each other, or after 2 in a fire, up to five: the HP they had left, 15% more
  attack for each, 120% of a kill's EXP and 100% of its drop chances for each, and a material back for each one after
  the first ($@Weld<unit>, F_EmberKill). The spawned monsters that went into it are sent home at full HP, so the map
  never empties.
- The Emberweaver (12 minutes) strings webs toward whoever's farthest away and burns them all at half her HP. The Slag
  Tusker (20 minutes) takes half damage until somebody leads him into a wildfire, and his own stamping always starts one
  close by.
- Emberfall Hollow (ember_hollow.txt) is dark (SC_GLOOM), and light is what people carry: a Kindlefly leaves a
  Kindle-light, three at most (SC_KINDLED). The pools and the walking fire give light, too. Twelve flames walk a loop of
  the map in about 11 minutes and leave what they pass Charred for a minute (30% more damage taken, 20% more drops).
  Blazeroots can't be seen without light, and Coal Roaches hit harder from the dark. The Kindled Regent (20 to 25
  minutes) drinks every light around her, and at half her HP there are three of her.
- Forgefall Crater (ember_crater.txt) has a heartbeat every 45 seconds. Each one makes the Unfinished 5% stronger, up to
  five times, and sends fire down the three spokes. Every second one is a breath: 20% of a player's Max HP, and 25% of a
  monster's in a fight, except by the 17 cold vents, by the way in and in the Heartfire's chamber. An Unfinished that's
  fought by a vent is quenched: it loses what the beats gave it and takes 20% more damage. The Ashwing (10 minutes)
  flies around the rim until it's shot down, or until somebody stands still for it.
- The Heartfire (20 minutes, 1,740,000 HP) sleeps until each of its three furnace mouths has been fed 10 Forge
  Heartcoal, and again after 30 minutes. It sends out rings with one gap, people throw quench stones from its basins at
  it, and for the last quarter the whole chamber burns but for one basin. Somebody on The Heart of the Forge wakes it
  with Tova's spark instead of coal.
- Finishing Brandr (quests 91019 and 91110 to 91113) goes through all three maps: Brandr's breastplate needs materials,
  a plate from a melted monster of three or more (A1Weld), 40 seconds beside the walking fire (A1Temper), his name, from
  four maker's marks in the vents (A1Marks), and the Heartfire. Then he stays in the crater (A1Brandr 1: a shield in the
  Heartfire's fight, and a furnace mouth fed for free once a day, A1BrandrDay) or goes (2: two pieces of gear). Scout
  Eir's Roots of Fire counts Blazeroots beaten while Charred (A1Roots).
- Embers from the Sky (quests 91121 to 91126, ember_people.txt) goes on from The Chooser of the Slain. Whoever keeps the
  Hall comes to put the fire out: Sigrun herself, or her herald if she sits in the chair (Hrist, if she was spared, or
  else Hild). Oswin, Perrin and Tova each have one map and two side quests (91127 to 91132). At the end Tova holds the
  Heartfire in two hands: it has one straight side, so it broke off something bigger.
- The elites of all three maps are Smoldering (ember_elites.txt): at half their HP they glow and then burst, and the
  ground burns where they fall. Three kinds of gear are made from what only bosses and elites leave: the Emberworn set
  (Oswin), The Straight Edge and Long Breath (Tova).
- Two rules for every map came with #352. A monster that winds up a blow around itself stands still until it lands
  (act4_blows.txt), or nobody could step away from it. And a script that shortens a monster's attack delay (UMOB_ADELAY)
  shortens its attack motion (UMOB_AMOTION) as much: the engine never lets the delay go below the motion, and a third of
  our monsters would get no faster, or only a little.
- Gloamhaven Manor (#269, levels 38 to 48) is Act 1's dungeon for whoever has beaten the Moonlit Lady (achievement
  290003). Each of its three floors is two maps on one plan, the Living house on the night of the wedding and the Ruined
  one of today (a1_man1l to a1_man3r). The Gloaming Mirror (item 60955, gloam_house.txt) moves whoever uses it to the
  same spot in the other one, or to an open cell within 3, every 10 seconds. That's the way around: doors that are
  locked in one house are broken in the other, and every floor takes four looks (deploy/test_manor.py counts them). Fly
  Wings don't work there, and every floor has a waypoint in both houses. Echoes follow a player through, and the elites,
  Mirrored, step through by themselves. gloam_hall.txt has the guests, Butler Graves and the dinner, gloam_wings.txt the
  music and Gnasher, gloam_chapel.txt the choir and Lord Corvin Vane, and act4_blows.txt everybody's big blows.
- The Lady's Debt (91133 to 91141, gloam_debt.txt) leads there, across all of Act 1. Nothing in it needs a monster
  that's alive, a boss or a clock. Two of its parts are nights of one player's own, solo instances on copies of two maps
  (gloam_night.txt): a1_run, the road past Lord Vane's lanterns, and a1_wed, the wedding. In both nobody fights, so they
  play the same at level 40 and 275. #GloamLegacy has a bit for each of the quests that pay the account. The manor is a
  region of its own on Map Stars (25, last of all), so mastering Act 1 doesn't wait on it, and a part of its own for the
  Ghostwriter (16), for 2,000,000 zeny.
- The Glassfall (#191) is Act 2's second part, for third classes at levels 112 to 125, built like Emberfall. When the
  Valkyrie Queen fell, the forge's fire rained on the desert too and fused the sand into glass. Glassrain Flats (levels
  112 to 115) and the Glasstorm Wastes (116 to 118) are Sunscorch Flats and the Windswept Wastes where it fell, with
  white-gold glare and cold blue storm light. A glittering portal in Sunscorch Flats' north-west pocket, near the road
  from Dunewatch, leads in for characters who have beaten the Valkyrie Queen (F_ActLocked, from $@A2Unlock), and
  Glassrain Flats' east road leads on to the Wastes. Their monsters lean on spells, ranged attacks and skills that
  ignore DEF (#185), so stacking DEF isn't the whole answer: the flats have Glassback Crawlers, Glassfire Salamanders,
  Shardaxe Kobolds, Prism Moths and Mirage Callers, and the wastes Shardmane Wolves, Tempest Eyes, Shardwing Gargoyles,
  Glass Wanderers and Whirling Shards. Everything attacks on sight and the maps are crowded, as on every third-class
  map. Each has a card (CARDS.md) and each map a three-card set. They drop Fused Glass, Prism Dust, Storm Shards and
  Glass-Studded Pelts, and all of them Glassheart Embers. Map Stars gives the Glassfall a region of its own after
  Emberfall. The Sunfire Scarab, the Glasshide Mammoth and Glassmaw on the flats, and the Squall Wisp, Old Stormfang and
  the Glasstorm Serpent in the wastes, are glassed versions of their fields' own rares and bosses, each with a card and
  an exclusive unique. The bosses cast area spells after a warning. Glasswright Nadim on the
  flats wants its glass and embers, and Stormwatcher Samira in the wastes wants spires
  shattered (act2_side.txt). The fire also cracked open the Sealed Tomb (120 to 125), a maze older than the Sun King's
  under the Wastes (the Nightmare Pyramid's maze). Samira then sends players after its three glass seals, one on the
  flats and two in the wastes (The Sealed Door), and the door in the middle of the wastes opens for those who found
  them. Woken Legionnaires, Glass-Bound Mummies, Tomb Seers and Obsidian Sentinels guard it, three of their cards make a
  set, and they drop Sealed Linen and Obsidian Slivers. The Sealed King has Meteor Storm, the Sealed King's Blade and a
  trophy. What happens on the three maps is the next item's. The card album lists three Glassfall sets, Glassrain Flats,
  the Glasstorm Wastes and the Sealed Tomb, under a Glassfall heading after Emberfall's, in no act either. Dunewatch's
  Camp Cook makes characters who have beaten the Valkyrie Queen two dishes from Glassfall drops (meals.txt): a glasshide
  stew (10% less damage from ranged attacks) and a stormglass tea (cast time and after-cast delay 8% shorter). Its
  Hatter sews them a Desert Prince from Glassfall drops (DEX, Max SP, ATK and MATK, wind resistance and a Lightning Bolt
  when hit).
- The Glassfall's three maps were reworked together (#215, npc/custom/glassfall.txt). None has a scheduled event, an
  elite trait or map tokens, and each has one kind of monster that attacks from range. On the flats, five mirrors pass
  one ray of sun along ($@GlassFaces: what each can face, a place or another mirror), and players turn them to choose
  which of six places it ends on (GlassLight). Monsters there don't attack first and give 125% EXP, and up to ten Prism
  Moths fly in. Glassmaw is out of sight and immune (F_GlassSink) unless the light ends on its lair, and each 30 seconds
  of fighting turns the last mirror away. In the wastes, lightning strikes near every player each 12 seconds, after a
  2-second mark, and leaves a glass spire for 90 seconds (GlassStorm). A shattered spire takes 40% of the Max HP of the
  regular monsters in a fight within 4 cells and 10% of the players' (GlassSpire). The fortieth brings the Glasstorm
  Serpent up under whoever broke it, and a spire beside it raises the damage it takes to 150% for 15 seconds. In the
  tomb, the Sealed King rests for 8 minutes and walks the maze for 6 (GlassKing), a room at a time by the shortest way
  (.Open has the maze's 256 rooms), after the nearest player outside the first room. He takes 10% of all damage, then
  40%, 70% and 100% as he steps on the three slabs. The Sunfire Scarab and the Squall Wisp, rare spawns until #215, are
  regular monsters in a corner of their maps with their rare drops cut to match. The Glass Apprentice (quests 92012 to
  92015) goes through all three maps: three panes that can only be read the first time while the light ends on them
  (A2Panes), three strikes caught with Ruya's rod (A2Bolts), 30 seconds within two rooms of the walking king (A2Heard),
  and leading him over the last slab (A2Mirror), which needs no kill. It ends with A2Ruya, a menu at every mirror that
  sends the light straight to a place.
- The Tidefall (#191, reworked in #216) is Act 3's second part, for third classes at levels 125 to 140. When the
  Valkyrie Queen fell, the Drowned Tyrant's sea came back: the Rotmire Mangrove (levels 125 to 129) is the Deep Jungle
  rotted into a mangrove, with murky green-brown light, and the Stormtide Coast (130 to 134) is the Wreckers' Coast
  flooded, under gray-teal storm light. A tidal portal near the Deep Jungle's road from Strangler's Path leads in for
  characters who have beaten the Valkyrie Queen (F_ActLocked, from $@A3Unlock), and the mangrove's east road leads on to
  the coast. Under the mangrove the sea took back the Coral Sanctum (135 to 140), whose stair
  opens for those who found its three bronze bells (The Sanctum Bells, act3_side.txt). Its spawns are in act3.txt and
  everything it does is in npc/custom/tidefall.txt.
- In the mangrove a rot spreads along the chain of fifteen root rings (MangroveRot): a rotten ring's monsters are tougher
  and pay better, and cutting the rot out of its tree salts it, which keeps the rot out and heals. The Drowned Banyan
  stays under until ten rings have rotted, and each one makes it tougher and better paid. On the coast the tide turns
  every six minutes by the clock (TideTable). What's out of its tide is hidden, immune and still until it turns, unless
  it's fighting. In the Sanctum four bells each have an effect, and rung in an order that changes with each of her deaths
  they shut the Gorgon Matriarch's eyes (SanctumSong). Tide Oracles hum parts of the order when they die (F_TideKill),
  and a character's bells list the parts it has heard (A3SongHeard), so they aren't in the quest log.
- The Last Ferry (93012 to 93015) runs over all three maps, its parts in any order, and ends with A3Ferry, which shows a
  character the ferry at nine landings (FerryLanding).
- The Tidefall's monsters each have a card (CARDS.md) and each map a three-card set. They drop Rotmire Peat, Bog Venom,
  Stormtide Pearls, Stormkelp, Shrine Coral and Drowned Prayer Beads, and all of them Tidestones. The mini-bosses and
  bosses, with the Mangrove Dryads and Stormcaller Squids, carry the Tidefall's eighteen Celestial uniques
  (deploy/uniques/spec.py), and the Matriarch Gorgon's Gaze, an exclusive Royal Guard shield. Vinehaven's cook makes two
  dishes from the Sanctum's drops, a salad against poison and silence and a chowder against Water attacks, and Act 3's
  Hatter sews the Octopus Hat from them. Map Stars and the card album give the Tidefall a region of its own after the
  Glassfall's. Vinehaven's instance guide opens Buwaya Cave and the Malangdo Culvert's hard service as Memory Instances
  for the same characters (INSTANCES.md), and their relics buy the Riverbed Jaw and the Wrathtide Treads.
- Soulfall (#205) is Act 4's second part, for third classes at levels 140 to 160. The Valkyrie Queen chose which of the
  dead went up and which went down, and since she fell nobody does. The Wakeful Heath (levels 140 to 143), the Burdened
  Fields (144 to 147) and the Listening Shore (148 to 151) are Gallows Heath, the Weeping Fields and the Nameless Shore
  with the dead piling up on them, under teal, mauve and amber light. The Pale Crypt (152 to 160) under the shore has
  two floors, one by candlelight and one in cold gray light. A portal on Gallows Heath, north of the road
  from Lanternhold, leads in for characters who have beaten the Valkyrie Queen (F_ActLocked, from $@A4Unlock). The spawns
  are in act4.txt, everything the three open maps do is in npc/custom/soulfall.txt, and the crypt and the area's quests
  are in npc/custom/pale_crypt.txt.
- On the heath whatever is killed gets up again after 2.5 seconds, up to three times, hitting harder and worth more each time,
  unless the last blow was Fire or Holy (UMOB_HITELEMENT) or it fell by one of six pyres (HeathRise). Elites stay down.
  In the fields each kill hangs a soul on the killer and their party (SoulBurden): every ten are 6% more EXP and drops
  and 5% more damage taken, they pay at three crossing stones, more for each the more there are, and they stay where
  their carrier dies for 8 minutes. On the shore kills within 12 seconds of each other make a chain (ShoreEcho), and
  every ten wake sleepers near the kill and are 4% more EXP and drops. On the crypt's first floor six ledgers each give
  something and take something (PaleAltar), three at most at once, and pay for being held. On its second the killed drop
  into two pans, the Pardoned and the Condemned (PaleScales): level is worth more EXP and drops, and the side that falls
  behind hits harder and sends for help. The pans keep their count for 10 minutes after the last player
  leaves. All five pay Ferry Pennies, which the Ferryman of the Dead trades for Gold Keys, Warding Seals and Soulfall
  Tempering Stones.
- Their bosses answer to the same rules. Thrice-Hanged Jack gets up four times. The Toll-Taker waits out of sight until
  somebody carries 40 souls, takes them two at a time and gives them back double when he dies. Captain Hark comes up at
  100 kills in a row and can hardly be hurt by anybody without a chain. The Black Broker comes for whoever brings three
  bargains to the north hall, and at half HP offers a chest to be rid of him, or a harder fight for twice the drops with
  every gift called in. The False Chooser comes down at 40 in each pan, and takes less damage the further apart they are.
  Each drops a Celestial unique of their own, whose power comes from kills, and two of the third classes' uniques.
- The Last List (94009 to 94013) is Soulfall's story quest: the Queen's clerk never read out her last list of the dead,
  and each step brings back a piece of it from a different map. It ends with a choice of who keeps the list, and each
  answer pays in Ferry Pennies its own way (A4List).
- Soulfall's monsters each have a card and each map a three-card set (CARDS.md), a Tempering Stone of its own, and the
  fourth re-forging step (db/gear_steps.yml), the last with a badge of its own in the client. Lanternhold's cook makes
  a soup against Undead and Demon monsters and pretzels that give HP and SP for each kill from their drops, and Act 4's
  Hatter the Valkyrie Feather Band. Its instance guide opens the Horror Toy Factory and the Isle of Bios as Memory
  Instances (INSTANCES.md), whose relics buy the Packer's Smock and the Hood of the Last Hour. Skyreach's opens
  Skyfall's, the Sky Fortress and the Temple of the Demon God, for the Stormcoal Sabatons and the Mantle of the Unnamed,
  and the Forge's Heart's, the Water Garden and the Villa of Deception, for the Mothlight Brooch and the Silver Cloche.
- Skyfall (#236) is Act 5's second part, for third classes at levels 160 to 185. Skyreach has broken loose, and Windscar
  Adrift (levels 160 to 164) and Cloudbreak Coil (165 to 169) are its first two maps, eleven islands with
  no bridges between them and a pass coiled round a floating mountain, both hanging in open sky. A portal on Windscar Heights leads
  in for characters who have beaten the Valkyrie Queen ($@A5Unlock). The spawns are in act5.txt, and what the maps do in
  npc/custom/windscar_adrift.txt and npc/custom/cloudbreak_coil.txt.
- On Windscar Adrift players fly from island to island (unitslide), and each landing stuns what's within 7 cells and
  exposes it to 50% more damage (F_Landing), once every 20 seconds. The Ring Run races over the same flights against
  medal times. On Cloudbreak Coil the monsters belong to two armies (Side in mob_db.yml), which attack each other but stop
  at half HP, so a kill stays a player's. A banner from the parley stone puts a player on one side (ArmyBanner): that army
  can't be hurt or hurt them, and the other drops crafting materials. The Long March walks a column of either army through
  the other.
- Their bosses fight in stages: hits can't take one below the next mark until the stage has lasted its shortest time
  (UMOB_HPMARK), so a strong build can't skip the fight. The Unmoored flies on to another island at each mark and is winded
  if somebody lands beside it. Hollowhorn fights one challenger at a time (UMOB_DUELIST), over three rounds with three
  stances to read.
- Rimeholt Asunder (levels 170 to 174) and the two floors of the Allfather's Vault (175 to 179 and 180 to 185) follow, a
  roofless Rimeholt and the Allfather's treasury with the courts above it. Their scripts are rimeholt_asunder.txt,
  allfathers_vault.txt and vault_orders.txt in npc/custom. Rimeholt's monsters have Footing (mob_db.yml): at half HP one
  slips, and the next hit slides it (mob_slide), which the RimeSlide script turns into damage. On the Vault's first floor
  each hall puts its relic's rule on everybody in it (SC_RELIC_RULE, read in battle.cpp), and on the second a voice gives
  each player orders to obey or defy (VaultOrders).
- Their bosses: The Coldest Guest is a tug of war, a step back for each 6% of its HP and a step forward every 20 seconds.
  The Armsbearer takes on the rules of the halls whose shutters are up. The Seat-Taker comes when somebody sits in the
  empty chair and gives orders of its own, half of them false from half HP on.
- Hoarhorns, Avalanche Apes, Keyhole Sentries, Halberd Reeves, Runewheels and Oathfangs, the scarcest monsters of the
  last three maps, carry the first twenty Empyrean class uniques (deploy/uniques/spec.py).
- An Empty Chair (95009 on) is Skyfall's story quest, six parts over its five maps: who cut Skyreach loose, and whose
  voice gives the orders in the Allfather's Vault. Its second part is a choice of sides, kept in A5Side, and that side
  comes to the last fight. Afterward the giants take a stone off re-forging into Skyfall for the account, and the wardens
  save that character from one death an hour (WardensWatch).
- The Forge's Heart (#237) is Act 5's third part, for third classes at levels 185 to 200. The Unlit Forge (levels 185 to
  189, npc/custom/unlit_forge.txt) is its first map, a round factory reached from the south end of the Einherjar Forge.
  Players break five stations (ForgeLine), two at a time, and each takes one thing from every monster on the map until
  Forge Hands have repaired it: SC_FORGE_BREAK, whose bits are read in battle.cpp, status.cpp and mob.cpp, and the
  bursting in F_WorksKill. BossResist keeps bosses out of it.
- Its Commission carries a blank through three stations, whose order decides what comes out: 12 of the 60 orders make
  something, each once a day for the account. Its boss, Piecework, puts on parts that porters bring during the fight,
  and a broken station sends none.
- Nobody's Hammer (95020 on) is its story quest: who is hammering under a forge that nobody lit. In its second part a
  blank tag hides the player with its own bit of SC_RELIC_RULE (F_TagWorn).
- The Restless Hall (levels 190 to 194, npc/custom/restless_hall.txt) is its second map, below the works' hatch, for a
  character who has walked the line. The slain look like the third classes they were (mob_avail.yml). One in ten leaves
  its weapon standing (HallWeapons): whoever walks over it has its kind's bonus for a minute (F_HallKnowing), and one
  nobody takes makes the nearest of another kind Twice-Armed. The Warlock's echo is noted in battle.cpp (SC_RELIC_RULE's
  128). The Feast (HallFeast) is a truce of 4 minutes that players call at most once an hour, with twelve guests who
  trade the area's materials and tell stories, five of them named by each player (95025).
- Its boss, the Third Bench (ThirdBench), is a party of five. The boss monster itself waits hidden while they fight, and
  dies in equal parts to everybody who brought one of them down, so its tomb, trophy, EXP and drops work as ever.
- The Forge's Heart (levels 195 to 200, npc/custom/forges_heart.txt) is its third, down the hall's pit, for a character
  the Third Bench has let through. Five chambers lie in a ring with a valve between each two (HeartValves), and two valves
  are always shut (setwall), so the map is always in two parts and nobody is ever alone in one. A stroke on a chamber's
  anvil turns both on (F_HeartBeat) and walks 4, 8 or 12 of the monsters from behind the valve that opens to that anvil.
- Its boss, the Last Order, falls to hits or to strokes on its own anvil, each 4% of its HP for every class. Whoever is in
  its chamber then gets 6 Heartsparks on the account (#Heartsparks), which a mythic unique will cost. The Strife
  guardian's chest gives 1 (F_WayChest).
- Nameless Bows, Forge Hands, Slain Warlocks, Cinder Hoops, Coalpaws and Walking Crucibles, the scarcest monsters of the
  three maps, carry the second twenty Empyrean class uniques, and each boss its own. Three of them need a rule in the
  source: bSplitTrail, bTrapEncore and bOrderRefused.
- The Unmade (#276, npc/custom/act6.txt) is act 6 in the scripts' tables, a region for fourth classes at levels 200 to
  215, reached through a second hole Nib finds (Outward, 90601). The Christmas event, which had slot 6, moved to 9. Its
  hub, Selvage (a6_camp), is a map made for it, with everybody where the five acts' hubs have them; it grows for each
  account as the story goes on (F_SelvageGrows), in people, lights and goods, since a building can't be hidden from one
  player.
- Its monsters have RES and MRES, with a trait for each map (Unfinished in mob_db.yml, battle_first_touch in battle.cpp).
  In the Loose Roots (loose_roots.txt) the first hit from a player hardens a creature against weapons or magic, SC_HARD_WEAPON
  or SC_HARD_MAGIC, and anything else, SC_SOFT, leaves it with neither and 20% more EXP: a snare, thrown gravel, a Halfhatch
  that bursts, a trap. Its creatures have high DEF and low MDEF, or classes that hit with magic would fall behind.
- The Two Vales (#276, two_vales.txt) are one valley built twice, by day and at dusk, so a cell in one is the same cell
  in the other. A kill leaves a soft copy there (F_ValeKill), which leaves none. What an account does in one vale opens a
  crossing in the other (#A6Ways). Twain's HP is split between a body in each (TwainFight), and only the day one has EXP
  and drops.
- Its Memory Instances are the Fall of Glast Heim (glast_fall.txt) and the Tomb of Remorse (tomb_of_remorse.txt), both in
  INSTANCES.md. Torhild opens them from Selvage, and their relics buy the Livery of the Four and the Cape He Forgot.
- The Raising Ground (#276, raising_ground.txt) has six sites ($@SiteIs). Hodmen carry stones to the open ones (SiteWork),
  and three make one the crew's; three of the players' make it theirs for ten minutes. What stands on a site works through
  first touch where it can: a crossbow softens (F_Soften), a screen hardens. In Topping Out (TopWork), a carrier's stone
  goes to whoever kills it (F_GroundKill). What an account answered in The Blank Half stands in Selvage (#A6Blank).
- First Drafts (#276, first_drafts.txt) keeps a draft for each of its five kinds ($@DraftAt), raised by kills
  (F_DraftKill). DraftWork gives every unhurt creature of the kind its draft's level, HP, ATK, rates and look, since a
  respawn sets HP, ATK and rates back but not the level and look. The Master Copy's draft ($MasterDraft) is saved, one for everybody.
- The Gnawed Heart (#276, gnawed_heart.txt) has 114 hidden #bite NPCs, 46 in its tunnels and 68 across the Gnawer's hall.
  $@BiteIs has each one's state (BiteWork, F_BiteSet), and groundunit, a script command of ours, draws a hole or a grown
  floor over one, a picture that nobody can click, hit or cancel. F_FloorAt says what somebody stands on. An eaten quarter
  of the hall ($@HallEaten) is a hole from wall to wall, whatever its tiles look like. #A6Halfdan is which ending an
  account picked, and F_SelvageGrows shows who that brings to the camp.
- The Unwritten uniques, Tier 7 (#276, deploy/uniques/spec.py), are for fourth classes. Each class's is built on the skill
  the calculator picks for it, and most tie a second fourth-class skill to that one, which nothing in Tier 5 or 6 does. A
  skill they cast costs no AP and needs no status or weapon (uniquecast). Twenty of the Unmade's normal monsters carry
  one each, and each of its bosses has one of its own. The Standstill adds as many again, from level 215: a second way
  to play for each class, mostly around a skill its first one leaves alone, on twenty of its normal monsters. The
  Vacancy adds a third way, from level 235, on twenty of its own (#312). What those do comes from how the skill is used:
  in what order, from where, on whom, with how much HP left or how soon after another. The Pallet Jewel, from the
  Escapement, takes the Last Second's rule to any map (bGoBack, goback.cpp).
- The Standstill (#308, levels 215 to 235) is the second half of act 6 in the scripts' tables, and shares the Unmade's
  hub. Its idea is in the source: SC_STOPPED (stopped.cpp), under which a unit can't act and what hits it goes into a pile
  that lands at once when it goes on, past RES and MRES. The standstill mapflag stops what's around a player who stands
  still. F_StopAround and F_StopPlayer (standstill.txt) do the same from a script, on any map.
- The Standing Sea (#308, standing_sea.txt): each of its creatures has a trick with a second or two of warning (StillWork),
  and stopping it before that's up breaks the trick. Landfall can't be stopped that way. The first player on the line he
  charges down who has stood still for a second stops him (LandFight).
- Tarry (#308, tarry.txt): fourteen townspeople stopped halfway through something. A Spare Second (A6Spare), a count that
  creatures drop, lets one finish, and F_SecondDo does what comes of it: eight kinds, each told where, how far and how
  hard, so it works on any map. Each of them sets off the next ($@TownNext), and a chain is the whole map's, so a party
  can keep one going. A chain of eight wakes the boss (FinaleFight).
- The Splash (#308, splash.txt): farmland that a star has thrown up, and it still hangs there. The echo mapflag
  (echo.cpp) lands every blow again on the same spot 4 seconds later, for players and monsters; UMOB_ECHOED tells a kill
  hook that one did it. F_Again does the same for what scripts drop, with a mark 2 seconds ahead. SC_CAMP_PUDDING gives
  a player's hits a chance of an echo on any map.
- Illusion of Underwater (#326, tale.txt): an official map (a6_tale is iz_d05_i) below the Standing Sea. Its crystals keep
  the IDs of what falls within 7 cells ($@TaleMob), from the kill hook F_TaleKill, which only counts what the map's own
  spawn lines made. F_TaleTold brings them back with more HP and higher EXP and drop rates, twelve of a kind as one
  Whopper, and all five kinds with the Kraken, which has no spawn of its own. Everybody who helped gets Illusion Stones
  for a Whopper or a boss. They pay for Morrigane's Story, a set that's only from here, and for its bonuses: F_TaleAgain
  writes up to three that the player picks into a piece's first three random options, so a Corruption Shard can still have
  the fifth, but never rerolls these (F_Corrupt).
- The Backwater (#308, backwater.txt): a cistern with two waters. The aging mapflag (age.cpp) turns what wades in a gold
  cell into what it grows into (GrowsInto in mob_db.yml), and back in a silver one. A monster without a family gets
  bigger or smaller, and pays by it, so it works on any map. SC_CAMP_CHEESE does it to what a player is the first to
  hit, but not to elites or what a script gave its own stats (Waystones). The cells are in backwater_pools.txt, from the
  drawing of the map.
- The Last Second (#308, last_second.txt): inside the clock. The goback mapflag (goback.cpp) keeps everybody's last 12
  seconds. A monster with GoesBack in mob_db.yml leaves an image where it's first hurt and goes back to it, whole, at a
  third of its HP, unless a player walks through the image. A hit that would kill a player puts them back 5 seconds
  instead, once in as many seconds as the flag says, and SC_CAMP_SECONDS does that once on any map. The scripts have
  goback and unitgoback. $TarrySeconds counts how often the boss has fallen: that's how far time has gone in Tarry.
- The Vacancy (#312, levels 235 to 255) is the third part of act 6 in the scripts' tables, and shares the same hub. Its
  idea is in the source: a monster with Followers in mob_db.yml is a small god (followed.cpp) that calls whatever is free
  around it. Those within 7 cells shield and heal it, and trail whoever beats it, but if an elite stands by, it becomes
  the god. bFollowedRate and bCrowdRate count followers and crowds for a player's gear on any map.
- Ink (#312, ink.cpp): inkboots has a player draw a line, and one that comes back to its start gives what's inside
  SC_CUT_OFF, with the ring's number. ink_apart says whether two monsters are kept from helping each other. Ink in
  mob_db.yml is a monster's habit: one kind drinks lines, and another keeps ink from holding.
- The Long Desk (#312, long_desk.txt): the tricks of what lives there are in vacancy.txt (VacantWork), as they work on any
  map. The Front-Runner (RunnerFight) walks a closed list of points and starts his fight wherever he's attacked.
- Folio (#312, folio.txt) has hats (hats.cpp): a monster with a Hat in mob_db.yml does that hat's job for its own kind,
  loses it at half its HP or when it dies, and whoever picks it up wears it for a minute (SC_HAT), as an item that
  never reaches a bag. TF_THROWSTONE with one on, which the Job Offer casts, hands it to a monster that then works for the
  player (UMOB_HIRED_BY). bHats gives a player's gear those jobs on any map, and SC_CAMP_SOUP the crier's. SpineBooks
  keeps a hidden Spinebiter in each open book. The Auction's gods bid by habits that S_Bid holds, on what a lot's worth.
- Threads (#312, thread.cpp): looseend gives a player an end that ties up to five monsters that come close, and tiethread
  ties some without anybody holding it, bosses too. A hit on one pulls at the rest a moment later, for half of what it
  took off before that monster's own damage rate, past their DEF, RES and element. What tiethread ties takes that half
  whatever its own damage rate is, which is how the Loose End is beaten. bTieNearest ties what gear hits to its
  neighbor and bTiedRate adds damage to what's tied, on any map. laythread only draws one on the floor, for one player
  and their party.
- Runaways (#312, bolt.cpp): Bolts in mob_db.yml sends a monster to the nearest mouse hole (mobhole) with what it has
  taken, or away from everybody, spilling coins (Spills). Pricks hurts whoever hits a monster from close by, and Swaps has
  a small god trade places with a follower.
- Underfoot (#312, underfoot.txt): the Loose End ties herself to her Dust Bunnies with tiethread, so hits on them get
  through to her while she's wound up. Cat's Cradle keeps the player's way around the pins in @cradle and checks each line
  against the ones before.
- Families (#312, family.cpp): monsters with Leaves in mob_db.yml that spawn around the same cell. One that falls leaves its
  strength to the others in equal shares, and all of what it had to each. What mob_db.yml has it drop waits for the last one
  (family_keeps, family_left), rolled at the rates of whoever dropped it, but loot.txt's doesn't, and nobody comes back before that (family_waits). SC_FORGED_WILL
  has the strength go to whoever killed it, for any monster on any map, and bLearns remembers its race (SC_LEARNED).
- The Bottom Drawer (#312, drawer.txt): the Executor reads out what goes to which of four places, and what nobody claims is
  hers, through UMOB_DAMAGETAKEN and her ATK.
- Motions (#312, motions.hpp): rules for everybody on a map, a bit each in MF_MOTION, which keeps SC_MOTION on whoever's
  there. inkwell.txt's InkMotions calls them (motioncall) and counts (motionvotes) those with mob_db.yml's Votes that
  were there and are still alive. PrivateMotion gives a player SC_MOTION on any other map, and then the first blow and the
  harder hits hold for both sides of their fights. bFirstBlow is a first blow of one's own.
- The Quorum (#312, inkwell.txt): one MVP in seven bodies. Six are A6_SISTERs with a day's name, looks and element, and the
  boss waits under the pen (F_BossHide) until today's turn. .Does and .Might keep what each has been left.
- Struck (#313, struck.cpp): a blow marks the ground and lands a moment later on monsters and players alike. SC_STRUCK
  takes away RES and MRES, and a monster that falls Struck gives 20% more EXP. MF_HALLMARK makes one monster of every
  pack (the same spawn cell) Hallmarked, which keeps bringing blows down, and strikeground does it from a script.
- Shadows (#313, shadow.cpp): on maps with MF_SHADOWS a player who stands on a monster's shadow pins it (SC_PINNED), one
  at a time, for five seconds at most. A monster's Shadow in mob_db.yml is its length, or 0 for one that can't be pinned.
- Ancient gear (#313, item_ancient in itemdb.cpp): a sixth bonus, kept in the params of a random option's slots two to
  five. Whatever copies an item's options copies it too, as long as it copies the params. setancient and getancient.
- Which uniques are Ancient (#313, ancient.txt): loot.txt asks F_MakeAncient at both of its unique drops. A unique of level
  100 and up rolls no bonuses, so for those Ancient means the sixth bonus alone.
- Evenfall (#313, evenfall.txt, evening.cpp): a monster's Evening in mob_db.yml is what it does with the low sun: Faces
  (it looks at it, so it doesn't see what's east of it), Mends (from others' shadows), Drops (onto a player's) or Treads
  (on a player's). shadeground marks where nobody has a shadow. The Weathercock is one monster that WeatherFight turns and
  then has walk: only his look and his mode change at half his HP. Harbard, the smith, leaves the shade for a squeak in No
  Such Address, and the name he's given there stays in A6Harbard.
- Running water (#313, current.cpp): a script lays it down in bands (setcurrent), each a box, a way and a pace, and
  current_timer moves whatever stands in one every beat of 250 ms. A player's own walk goes on in between, so clicking on
  the bank works. A monster's Current in mob_db.yml is what it has to do with it: Light, Swells (three hits, and it's too
  heavy; a blow flattens it), Wades, Grips (holds a player it hits, with SC_PINNED) or Reels (pulls one closer).
  washunits throws everything out of a hammer's bed over the sill, and pourpail lays down a band that dries up.
- The Hammermill (#313, hammermill.txt): its bands come from the map's own source (mill.py in the art folder), so they
  have to be read from there again if the race moves. MillRace drops the three hammers in turn with strikeground.
  MillFight walks Fenja and Menja around the stone. Only Menja has a spawn, and Fenja comes and goes with her.
- Scenery (#313, scenery.cpp): NPCs that setpiece makes a piece of. While somebody carries one it walks along with them
  (piece_walk, from unit.cpp), an attack throws it (piece_attack, from clif.cpp) and sitting puts it down. piece_timer runs
  what it does where it lies and takes it home. A mountain is a struck_blow whose owner is the NPC, so it goes on if the
  thrower dies, with `by` set to the player it counts for.
- Toys (#313, toys.cpp): a monster's Toy in mob_db.yml is what it does. One that a Model Citizen stands back up is a new
  monster without a spawn line, with toy.mended set, so nothing can be stood up twice, and it goes away after two minutes.
- The Small Country (#313, small_country.txt): SmallPiece's duplicates are the pieces, named #<kind>-<number>. MouserFight
  compares where everybody, every Kickball and every loose piece is every half second to know who moved last.
- Temper (#313, temper.cpp): sethearth makes an NPC a hearth. What glows is in one list, which temper_timer goes through
  four times a second to see whether it has cooled or stands in water. OnPCTemperEvent tells scripts when it's a player.
- The Smithy (#313, smithy.txt): OddsFight compares the boss's HP every half second to know when a part comes off. Any
  water on the map is a tub, so a new pond on it would be one, too.
- Endings (#313, ending.cpp): a map that a script has asked about (hardesthit) keeps its hits for a minute, each only until a
  harder one lands. GreatHammer (last_anvil.txt) asks for the hardest every 30 seconds and strikes there. A blow goes below
  UMOB_HPMARK and a hit doesn't, which is how The End's last 5% is only the hammer's.
- The End (#313, last_anvil.txt): EndFight runs one of its four endings at a time, and S_Stop puts back everything that one
  changed. Its wall of water is 21 NPCs that walk five cells every half second, and whoever they reach is slid along.
- At the highest level, the EXP a character would have earned adds up in #ExpAtCap (pc_gainexp), for Morrow's Mornings.
  Every MORNING_EXP of it (pc.hpp) is one, #MwJob counts the ones given for each job, and #MwGifts the parcels after that.
- The Last Blow (#313, last_blow.txt): The End goes on until the driven boss is gone, and F_BlowQuiet then calls Harbard up for
  whoever's quest is on. #AnvilLegacy's 2048 says that somebody on the account has done it, which is what F_IsMorning asks.
- Morrow (#313, morrow.txt) is a town without monsters. Everybody and everything in it that isn't there from the start is
  cloaked and shown to each player by F_MorrowStands: a job's five props one by one ($@MwThing$, #MwJob), and the camp's people
  who come with it ($@MwKeeper$, $@MwKeeps). Its night is for one player at a time (setnight), and lasts for a page of dialog.
  #MwHome sends a death or a Butterfly Wing in the region there instead of to Selvage (F_ActHome). The band's list of tunes
  (band_tunes.txt) is written by deploy/morrow/band.py.
- Boss records (#313, bestiary.txt): F_BossRecord keeps an account's best time against each MVP, with its class, and the
  highest level it had. UMOB_FOUGHT is how long the fight took.
- Sunday Best's bonuses depend on the day (F_DaysBlessing), so SundayBest recalculates whoever wears it at midnight.
- Everyone in Their Places (#308, lantern_rise.txt) is a Memory Instance, in INSTANCES.md. Its people are NPCs that the
  players move between circles, and what they do is F_SecondDo from tarry.txt, once a second at most for each (S_Turn). The
  creatures follow a list of points (.WayX) and fight whoever hits them.
- Five of You (#308, five_of_you.txt) is a Memory Instance, in INSTANCES.md. It writes down what each player does in every
  0.6 seconds of a minute: the cell, the damage to each of the two things in the way, with which skill, and what they
  killed. A self is an NPC dressed as the player that does the same in every later minute. unitdamagedby and lasthitskill
  read what a player did, and unitdamage can show another unit as the attacker. Numbers of its own (.Beats, .FoeAt) are all
  in beats.
- Thanatos Tower (#308, thanatos_tower.txt) is a Memory Instance, in INSTANCES.md. A memory's number is its bit in 'Frags,
  'Holds and 'Broken, its floor's map less three, and its place in every list. Its hazard is one function (S_Sorrow,
  S_Despair) for its own floor and for the last room.
- House Rules (#312, house_rules.txt) is a Memory Instance, in INSTANCES.md. One timer drives all of it, and 'Part says
  what it's waiting for. 'Me and 'It are squares, and the House's piece only follows 'It, so a rule can move either at
  any time. The six dice are monsters by ID so that the client has a look for each number (deploy/sprites/dice.py).
- Thor Military Base (#312, thor_base.txt) is a Memory Instance, in INSTANCES.md. One timer drives it, too. A job's
  number is its bit in 'Done, and in 'Left for the ones that are still standing. Everybody who has to fall is in a
  numbered group ('Foe0 to 'Foe9, S_Muster, S_Left), so that a tick can count who's gone. S_Mood is the only place that
  changes what the general may do.
- A Table for Twelve (#313, supper.txt) is a Memory Instance, in INSTANCES.md. One timer drives it, too, and 'Part says
  what it's doing. 'Seat has each seat's guest, 'Foul and 'Fond the pairs that count in this run, and a pair is one number,
  the lower guest times 100 plus the higher. The dish is one NPC that moves from seat to seat ('At) with its picture drawn
  high over its feet (deploy/sprites/supper_things.py, which also makes the piano's notes). The creatures walk with
  F_WalkTo a few cells at a time (S_Walk), as unitwalk refuses longer ways.
- Bagot Laboratory (#313, bagot_lab.txt) is a Memory Instance, in INSTANCES.md. An ingredient's number is its place in
  every list, and 'In has the numbers of what the creature is made of. S_Does is what each does now and then, S_Lands what
  follows a moment later, S_Mode what the creature may do and S_Taken how much damage it takes, so a new ingredient is a
  row in the lists and a case in those. The hard hits that the Second Look repeats go through the echoes (echo.cpp).
- As Meant (#313, as_meant.txt) is in ENDGAME.md, section 8. One script runs every room: 'Who is the villain's place in
  the lists, and a function each does what theirs does every quarter of a second (S_Lady to S_Queen). They have no attacks
  of their own. A mark on the ground goes through F_MeantBlow and every hit through F_MeantHurt, so that the heat and its
  rules count for all of them. Ground that's lit is kept by the server (light.cpp), so what players see is what counts.
- The Proving Hall (#308, proving_hall.txt) is in ENDGAME.md, section 7. 'W1 and 'WN are the player's damage a second
  against one and against eight, S_Weight says what a trial with that many at once goes by, and 'Strength is the percent on
  top. A trial is one function that S_Trial calls four times a second. It returns 1 when it's won and 2 when it's lost by its
  own rule, and 'Slips keeps the feat. The run sits in LabRun and LabFav, as the Labyrinth's does, so F_FavIn finds it and
  every Favor works in both.
- The camps, every field and dungeon floor from Act 1 to the Vacancy and Gloamhaven Manor are maps of our own, and so
  are the five act instances, the Labyrinth's floors, the Ventures, the Waystones, the Reckoning Ring, the Gathering
  Garden, the Training Grounds and the Lady's guest room (#306). The other act maps, the Memory Rifts and the other
  instances are clones of official maps with their own names, monsters and NPCs, so official content stays where it was.
  deploy/maps.py builds all of them on the server and in the client.
- Each area shows its name and recommended power when a player walks in.
- Gravestones (#180, npc/custom/tombs.txt): a rare monster or field boss leaves a gravestone where it fell until it
  respawns, showing who killed it, when, and how long until it returns. For a cost in its own map's materials (Kafra
  storage and lockers count), the gravestone summons another one beside it, which drops like the natural one but leaves
  no gravestone; each player has one summon out at a time, or another 10 minutes after the last. The Hollow King, whose
  phases the Haunted Woods' script runs for one King at a time, can't be summoned, and a summoned Headless Horseman
  doesn't ride the woods' loop. Acts 1 to 5, Emberfall, the rifts and the Christmas maps have them, and the acts'
  rare and boss respawns take half as long as they used to, except that a boss never comes back in under 5 minutes:
  below that it would drop like a normal monster (the Loot guide explains why), so the Embalmer, the Rotheart, the Ash
  Bishop and Rimefang stay at 5. A gravestone needs a boss_monster spawn line, so the rares there no longer roll as
  elites. Most still come back after a fixed time, as before; the bosses that always had a range keep half of it.
- Waypoints work like Diablo 2's, but every map has one near its entrance: touching one discovers it for the whole
  account, and any waypoint travels to the ones discovered in its own act, so each act feels like its own place; the
  Caravan Masters travel between the camps. Entering any map of an act makes its camp the save point, so dying or
  using a Butterfly Wing there returns the player to that camp.
  `@go camp` returns to Hunter's Rest, `@go dune` to Dunewatch, `@go vine` to Vinehaven, `@go lantern` to
  Lanternhold and `@go sky` to Skyreach.
- The Camp Elder explains the basics and gives the act's quests in order, each leading further out with a reward worth
  the walk: clearing Greenwood Road, the Rotwood Den for a skill point (like Diablo 2's Den of Evil), the Wolfrun
  Hills' pack leader for a unique and the Moonlit Hollows' missing pilgrims, whose Moonlit Vigil leads down to the
  act boss, the Moonlit Lady. The quest window
  counts their kills. A quest's unique or set item comes once per account, so new characters can't farm it. A "!" over
  an NPC, with a yellow dot on the minimap, marks a quest to pick up or a place to act on one, and a "?" marks a
  finished quest to hand in.
- Act 1's first side quests (npc/custom/act1_side.txt) give the act more to do between the Elder's quests, each with a
  different objective and a different reward: four lost caravan crates across the fields, some guarded (500 more weight
  for good), a thief hiding in the Rotwood Den (Shard Dust and shards), a daily bounty on five elites (EXP the first
  time, then shards), three waves and a Grave Warden at a ward fire in the Haunted Woods (better gear), and an
  expedition's journal pages in the Moonlit Hollows for the Scholar (a set item, once per account). The later acts got
  their own, harder and better paid. The people whose hand-ins went with #345 still stand where they did, by the
  waypoints and where their materials drop, so the fields feel lived in, and the Fletcher makes arrows from Crag Plumes.
- Quests that send players looking for things (crates, journal pages, cairns, stones, lanterns and the like) mark each
  one still to find, overhead and in purple on the minimap, while the quest is active, so a search means walking to the
  marks, not combing whole maps. Where the right spot is one of several, or the spots must be used in the right order,
  all of them stay marked until that step is done. Act 2's tomb robber trail marks only the next tomb. Quests whose
  puzzle is finding the place (the lost rope team, the Hermit's riddles, the torn strips and the like) mark nothing.
- Side quests should take about one sweep of their map, not a farm. A kill quest asks for about as many of a monster
  as spawn there, and a fetch quest for about what that many kills drop at the server's rates. When the item comes
  from a rare monster, the quest asks for just one.
- A side quest's rare monster keeps to one part of its map, and the quest-giver and the quest log say which. A quest
  that sends players to several places names the ones still left, at its quest-giver and each time the player
  finds a piece.
- Each act gets a repeatable instance at its levels, for one player or a party, as a change from walking the fields.
  They share one script (npc/custom/instances.txt), and each act brings its own map, monsters, boss and dialog: the
  Rotwood Depths under the Rotwood Den (Act 1), the Sphinx Vaults under a buried sphinx (Act 2), the Coral Depths
  under the reefs (Act 3), the Gallows Jail under Lanternhold's gallows (Act 4) and the Hoard Hollow, a dragon's cave
  (Act 5). Each map is our own, made around what the runs ask for (#306): room for a pack on every side
  of the ward, for the last stand around the guide and for the boss, a road of about 70 steps to the boss's lair for
  the escort, and at least two ways to everything. Each has a plan of its own: a ring around a lake with boardwalks
  across it, a straight procession between two wings, an open cave of coral stacks, a round hall with four blocks of
  cells, and a cave that climbs in three steps.
  Each one's entrance NPC stands in the act's camp and also opens the camp's Memory Rift. Each run draws one of nine
  objectives: hold the act's ward against four waves, carry five guarded relics back to the entrance, light four
  braziers in a given order, kill the act's boss (the Rootmother, Tomb Lord, Reef Horror, Head Jailer or Hoardmother, one
  per act), close a rift, break three totems, hunt down three champions, hold out beside the guide for three minutes, or
  escort the guide to the boss's lair. While a run is on, the mini-map marks the ward,
  the relics still to dig, the next brazier to light, the totems, the champions, the boss's lair or, for a last stand or
  an escort, the guide (talking to the guide sends the marks again after a relog). Monster counts and the boss's HP grow with the party, and a wave comes at the ward a pack at a time
  (three monsters for one player), so a player alone isn't swarmed. A clear brings out a chest where the run was won,
  and each player's share grows with the act (#79): Shard Dust (3-6 per act number) and Awakening Shards (one per
  act number), the act's Tempering Stone and a 50% chance at gear. Taking it sends the player back to camp. There's
  no exit portal to walk into by accident (#80): the guide sends anyone back to camp who asks. Each
  character's first three clears a day in each act add a bonus roll: gear with 2 to 4 bonuses, Growth Shards,
  chances at Ascension, Turmoil, Socket and Radiant Shards that rise with the act, and a 1-5% chance at a unique
  of the character's tier. There's no lockout, and no time limit (#82): a run lasts until it's won, and an instance
  closes five minutes after its last player leaves. A run that can't be won anymore (say a relic carrier left) can be
  given up at the guide, and the next visit starts a fresh one.
- Ventures (npc/custom/ventures.txt, INSTANCES.md, #93) are handcrafted runs on the same framework: a known place,
  stages in a set order with short scenes between them, and a boss with a rule of its own. The story plays while
  anyone inside hasn't cleared the Venture yet, and whoever begins can skip it. Each account keeps its clears and best
  time, gets a gift and one of the Venture's uniques on its first clear, and each character has one bonus roll a
  day. The first is the Poring King's
  Feast (Act 1, levels 15 to 25): Farmer Hetty in Hunter's Rest sends players to Mossbrook, a mill village overrun by
  Porings, once the account has found Wolfrun Hills' waypoint. Players clear three Poring families, smash four
  clutches that keep hatching more, then fight the Poring King, who splits off kinglets at 75%, 50% and 25% HP and
  heals by eating the ones that waddle back to him. The first clear gives a Poring Egg, which clutches drop now and
  then too. The King drops two uniques of his own (3% each): Poring King's Signet, a ring whose attacks now and then
  split off a Poring Kinglet to fight beside its wearer, and the Clutch-Shell Brooch.
  Each Venture has five stars, earned once each for 300 Legacy XP: the clear, its secret, its optional objective, a full
  Empowered clear and its challenge. The Feast's secret is an apple crate at the end of Mossbrook's west road that hides
  the Apple Thief; its objective is smashing every clutch within three minutes; its challenge is beating the King before
  he eats a kinglet. Hetty lists the stars and which are earned. All five give the Venture's title, announced to the
  server (Feastbreaker for the Feast, Deepdelver for the Mines) and
  a free costume from any Hatter.
  The second is the Forgotten Mines (Act 4, levels 76 to 84): Prospector Wyn in Lanternhold sends players down once
  the account has found the Burning Deep. Five levels, each a chamber: keep a drill running for a minute, then the
  run's leader mines a vein (ore for Tempering Stones, crystal for shards, relics for gear) and leaves with the haul
  or goes deeper. Each level is worth more and shakes the mine harder; at 100% collapse the run ends with half the
  haul. The fifth level holds the Mine Tyrant instead of a vein: he calls his diggers as he weakens, and his hoard adds
  two to each vein's haul. Only a run to the bottom sets a best time. The Tyrant drops three uniques of his own (3%
  each): Deepdelver's Lamp, a hat that digs in against knockback; the Seamfinder Ring, whose attacks cast Heaven's
  Drive; and the Cave-In Shroud, whose kills bring the ceiling down as Earth Spike.
  Both have Empowered versions for characters who could open Waystones: a Waystone tier from 1 to 10 picked at the
  entrance, monsters raised to it, and Act 5's chest with a Waystone's extras. The Feast's kinglets each carry an
  element and hurry faster, and the Mines collapse half again as fast with a Pit Foreman beside the Tyrant. A full
  Empowered clear earns the fourth star, and the account's first one gives another of the Venture's uniques.
  Empowered, the boss sometimes leaves its chase unique (1% at Tier 1 to 3% at Tier 5): the Poring King's Crown and
  the Mine Tyrant's Pick.
  The third is the Labyrinth (npc/custom/labyrinth.txt, the first endgame Venture), opened by the Labyrinth Warden
  beside the Star Atlas at a Waystone tier from 1 to 10. Its three floors are copies of the Rootdeep's
  first floor, the Valley of Kings and the Pale Throne, with those areas' monsters and bosses raised to the tier
  (deploy/labyrinth.py places the rooms). Each floor has four rooms and its boss; after each, the leader picks the
  next from two or three doors:
  Fight (two waves, then a Favor), Elite (a champion and two waves, then a Greater Favor), Treasure (a guarded cache
  of Threads and a find), Rest (a spring with 30 Resolve), Shop (Favors and Resolve for Threads) and Bargain (a big
  Favor, or more Threads, for a curse that lasts the run). Favors (FAVORS.md) last for the run only. Resolve starts at
  100 and drains 5 for each tenth of Max HP lost; at 0, or on death, the player falls out, keeping what the floors'
  chests gave. Each boss opens a chest with a Waystone's EXP, zeny, shards, gear and Threads (#LabThreads), the
  account's currency: the Warden trades them for five more Favors and two more pacts for every run after. The third
  floor's boss is the Labyrinth's own, the Memory Eater, which drops the Coat of Many Doors, Wayfinder's Boots and the
  Spindle of Memories and sometimes leaves its chase unique, the Memory Eater's Veil. Its five stars (the Warden lists
  them) give the title Threadwalker and the Costume Evil Wings at the Hatter.
  The fourth is the Dragon's Hoard (npc/custom/ventures.txt), opened by the Hoard Seeker beside the Warden at a
  Waystone tier from 1 to 10, in tunnels in the shape of a dragon's bones: the way in is the tail, treasure lies along
  the ribs with a gilded hoard in each foot, and the nest is in the skull. Twelve treasure piles and four gilded
  hoards, each guarded by dragonkin, go into the party's take, which every share of the chest pays in full: zeny,
  shards and Shard Dust for the piles, and gear, Gold Keys, Old Violet Boxes, Radiant and Socket Shards and sometimes
  a Waystone for the gilded hoards. The chest's EXP and zeny grow with the take too. Each piece raises the dragon's
  Wrath (5, or 12 for a gilded hoard), as does every 20 seconds inside, and dragonkin hunt the party at 25, 50 and 75.
  The leader can take the hoard out from the guide at the entrance at any time, which ends the run early. At 100
  Nidhoggur's Shadow wakes in the nest with 3% more HP for every piece taken, the ledges up to it open and dragonkin
  flood the tunnels: the party flees with the take, or beats the Shadow for the full clear and twice the take. The
  Shadow drops Hoardscale Mail, the Wyrmfire Ring and the Shadowwing Mantle and sometimes leaves Nidhoggur's
  Hoardheart. Its secret is a Dragon Egg in the far west tunnels, whose hatchling's nest adds a quarter to the take's
  zeny, and its five stars give the title Hoardbreaker and the Costume Gold Dragon Helm.
  The fifth is the Tournament of Champions (npc/custom/ventures.txt), opened by the Tournament Herald beside the
  Hoard Seeker at a Waystone tier from 1 to 10, in a ring in Geffen's hills with a crowd of forty that cheers and groans
  along (F_TourCheer). Eight champions, one
  per class (Lord Knight, Paladin, High Wizard, Sniper, Assassin Cross, High Priest, Champion and Creator), each with
  its class's skills; a run is five bouts of 3 minutes, each against one of two champions the party hasn't faced,
  picked by the leader at the guide, with a quarter more HP for each bout won. Running out of time ends the run with
  the purse for the bouts won (zeny, Growth and Ascension Shards and Shard Dust, and for the final gear, a Gold Key,
  Radiant and Socket Shards and a Waystone). The final champion drops its class's unique (Caddoc's Pennant, Ysolde's
  Aegis, Orrin's Stormglass, Farshot's Quiver, Vesper's Shroud, Agathe's Rosary, Kai's Wraps or Sabine's Satchel),
  which an account's first clear also gives (one of the eight if time runs out first), and sometimes leaves the
  Champion's Laurel. At Tier 4 and 5 the final champion uses its class's signature every few seconds. Its secret is
  the Masked Challenger in the north stands, who fights with every class's signature in turn and adds a quarter to
  the purse's zeny, and its five stars give the title Grand Champion and the Costume
  Emperor's Laurel Crown.
  The sixth is the Last Caravan (npc/custom/ventures.txt), opened by Merchant Zafir in the Act 2 camp once the
  account has reached the Mirage Oasis, on a desert road for levels 45 to 52. The party
  escorts a pack camel with five crates to the oasis in three legs: the camel walks only while a player is near it
  and no monster is, and ambushes spring at set places along the road. Beaten to its knees, the camel loses a crate
  (never the last) and gets back up at half HP. Between the legs a sandstorm blinds and wears down anyone more than
  six cells from the camel while Dust Wraiths ride in, and at the raiders' camp four wagons send raiders until they're
  smashed. At the oasis Ashur the Sunbrand sends zealots for the camel at 75%, 50% and 25% of his HP, each burning
  away a fifth of its HP if it reaches it. The chest adds Act 2 materials, Shard Dust and gear for each crate
  delivered. Ashur drops the Caravaneer's Boots, the Sunbrand Mantle and the Camel-Bell Charm, and Empowered (the
  camel with two-thirds of its HP, a Raider Captain in every ambush) sometimes leaves Ashur's Sunbrand. Its secret is
  the wreck east of the road, whose strongbox adds a sixth crate, and its five stars give the title Dunewarden
  and the Costume Hat of the Sun God.
  The seventh is the Sunken Temple (npc/custom/ventures.txt), opened by Sister Maren in Vinehaven once the account
  has reached the Rootdeep, on a map of its own, for levels 62 to 70. Three tide wheels on its outer ring drain the
  flooded temple: each turns for 20 seconds while a player stays beside it, and every drowned acolyte that climbs out
  of the lake and reaches it jams it back five seconds. Then the cult's packs in the drained court, and Bakonawa,
  which can't be targeted while any of its corrupted crystals stands, dives every 45 seconds while its Wills rise, and
  surfaces elsewhere with new crystals. The chest adds Act 3 materials and armor with Water resistance, and the
  temple's monsters drop aquatic cards. Bakonawa drops Moon-Eater's Scales, the Tidewall Shield and the Pearl of the
  Drowned Moon, and Empowered (crystals that grow back unless a set is broken within 30 seconds, and acolytes with
  elements) sometimes leaves Bakonawa's Fang. Its secret is a cracked stone in the northeast of the ring that opens the
  treasury, whose pearls add a second piece of armor to every share, and its five stars give the title Moonkeeper
  and the Costume Shark Hat.
  The eighth is the Fallen Monastery (npc/custom/ventures.txt), opened by Brother Anselm in Skyreach once the account
  has reached Rimeholt, on a map of its own above the clouds, for levels 90 to 99. Fallen Monks and Acolytes hold the
  cloister's courts. Each monk near a player gathers a spirit sphere every six seconds, shown as a Spirit Orb beside
  it, and at five it announces Asura Strike, which lands four seconds later on the nearest player within nine cells
  for 60% of their Max HP unless one of its orbs is broken first. Then the abbey bell calls three masters one at a
  time: the Master of the Fist, who gathers spheres twice as fast, the Master of Litanies, who brings acolytes, heals
  them and lays Evil Land under players, and the Master of the Bell, who casts Assumptio and Safety Wall and follows
  Lex Aeterna with a heavy blow. Last, the Spirit of the Abbey at the altar calls an echo of a master at two thirds
  and one third of its HP. The chest adds Act 5 materials and a piece of gear. The Spirit drops the First Master's
  Knuckles, the Litany Vestment and the Abbot's Rosary, and Empowered (the masters together, and a Spirit that rises
  once more at a third of its HP) sometimes leaves the Tolling Bell. Its secret is three spirit bells around the
  courts, rung in the order the scripture in the altar court names, which unseal a reliquary whose relic gives every
  share a one in ten chance at one of the Spirit's uniques. Its five stars give the title Abbot and the
  Costume Monk Hat.
  The Adventure Board (npc/custom/adventure.txt) lists every Venture in one place: deploy/adventure/build.py reads
  each one's entrance, levels, uniques and stars from its scripts, for the portal's Adventures page (with the
  account's stars, clears and best times), @adventure (the Ventures the character can run now) and a board beside
  the leader in each camp and beside the Venture entrances in the Market Square.
- The portal's Database pages (#104) list every item and monster in the databases and every map with monsters:
  deploy/database/build.py writes them to portal/src/database.json, with drop chances scaled as the map server scales
  them and each item's description from the client. It also cuts the pictures out of the game client (item icons and
  pictures, monster sprites, minimaps) into deploy/generated/images, which stays out of the repo:
  deploy/database/publish.sh uploads them, and Caddy serves them under /img/.
- The portal's Wiki (#245) holds long walkthroughs with every answer, written the way a player would write them for
  others: portal/src/wiki/<page>.md, with a "Maps:" or "Kind:" line that says where it's listed. The Guide teaches a
  system and never spoils it; the Wiki answers everything, with `>!spoiler!<` tags and `:::spoiler Title` boxes around
  whatever the game leaves players to find out: the answers to puzzles and riddles, where something is that the game
  makes you look for, what each side of a choice leads to, secret quests and bosses, and how a story turns out. Where
  people stand, what to hunt, what drops where, how a boss fights and how a system works are no spoilers. A box's title,
  a picture's file name and caption, and a page's summary show before anybody clicks, so they can't give an answer away.
  A `{{name}}` line puts in a table made from the game's data, so answers stay right when a system changes.
  deploy/wiki/pictures.py draws the pictures from the client's own maps, models and sprites.
- The Wiki covers everything (#272): portal/src/wikiIndex.ts gives every map of the acts a page from the game's data, with
  its walkthrough once somebody writes it, and lists every quest and boss, pointing to the section whose heading is its
  name. The search looks through titles, other names ("Also:" under a page's title), text and spoilers, and never quotes a
  spoiler. The Quests page, the Guide and the Database link to the walkthroughs by themselves.
  portal/test/wikiMissing.json lists what has no walkthrough yet: writing one takes its names off, and a new map, quest or
  boss without one fails the test. A boss that only a script summons isn't in any map's monster list, so it isn't checked.
- Every camp has a Camp Cook (npc/custom/meals.txt) selling hour-long meals made from an act's common drops plus
  zeny, as a zeny sink. Every cook makes the menu of the furthest act whose camp the character has opened (#192). A
  stew raises every stat and a broth resists every element, Neutral included. A feast that gave
  +40% experience and drops was retired (#138) and no cook offers it. Later acts add one dish each (#64): HIT, FLEE
  and CRIT from Act 2, ATK and MATK from Act 3, Max HP and SP (with recovery) from Act 4, and +40% healing received in
  Act 5. Prices and every boost but healing grow with the act. A player can order everything a
  cook makes at once, or a usual of their own choosing (#91).
- Every camp has a Hire Master who rents Peco Pecos, falcons and pushcarts, gives Rune Knights their dragons, Royal
  Guards their gryphons and Mechanics their Mado Gear for free, and hires out one mercenary (npc/custom/mercenaries.txt,
  #61) for 30 minutes of play, priced by the act the owner's level belongs to: 2,000 zeny up to level 36, then 8,000,
  20,000, 40,000 and 70,000. A Guardian takes the owner's hits with Devotion, a Hunter fights at range, and a Cleric
  heals its owner under 70% HP, cures poison, blindness, silence and confusion, and keeps Blessing and Increase AGI up.
  The 30 official mercenaries are the three roles' 10 tiers, and a hire gets the one nearest the owner's level. They're
  made strong for their level (db/import/mercenary_db.yml): a Hunter deals about 1.2 times a geared player's damage a
  second, and a Guardian has four times that player's HP. Too strong is easier to fix later than useless. The client's
  mercenary AI fights; a server timer casts the Guardian's and Cleric's support, topping up their SP first, so it never
  runs out. Mercenaries don't count as players, so instances don't grow for them. Each role has a rank from 1 to 10 for
  the whole account (#94), trained by every kill the owner or the mercenary makes while it's hired (1 XP, 3 for an
  elite, 10 for an MVP; 100 XP for rank 2 and 11,000 for rank 10, weeks of regular hires). Each rank above 1 makes it 5%
  stronger (not DEF, which caps at 100), hires it for 2 more minutes and 3% less zeny, and ranks 3, 5, 7 and 10 add
  perks that change how it plays. Guardian: Taunt pulls monsters attacking the owner onto it, Second Wind, Brandish
  Spear sweeps and Unbreakable (half damage for it and the owner, half the time). Hunter: Lex Aeterna marks, pins, Arrow
  Shower volleys and falcon strikes. Cleric: Kyrie Eleison, Magnificat and Gloria, Aspersio against Undead and Demons,
  and Saving Grace (a full heal below 25% HP, every 2 minutes; the owner's death still ends a hire). The Hire Master
  lists ranks, progress and perks.
- The Hatter, beside the Artisan in every camp (npc/custom/hatter.txt), keeps hats and costumes apart from the Artisan's
  gear work. It sews favorite official headgear from monster drops plus zeny, each hat with a small bonus of its own and
  materials from one act: the Baseball Cap, Bunny Band, Kitty Band and Renown Detective's Cap from Act 1, the Cowboy
  Hat, Panda Hat, Wandering Minstrel Hat and Romantic Leaf from Act 2, the Sakkat, Pirate Bandana and Romantic Flower
  from Act 3, the Evil Wing Ears from Act 4 and the Angel Wing Ears from Act 5; each act's Hatter sews only its own
  act's hats (#66), and for characters who have beaten the Valkyrie Queen, Act 1's sews the Camp Fire Hat from Emberfall
  drops (#164), Act 2's the Desert Prince from the Glassfall's (#191), Act 3's the Octopus Hat from the Tidefall's
  (#205; AGI, Max HP, ATK and MATK, water resistance and a Frost Diver when hit) and Act 4's the Valkyrie Feather Band
  from Soulfall's. The Romantic Leaf and Flower sit in the lower slot and the Wing Ears in the middle, so any of them
  can be worn with an upper hat. The Baseball Cap, for example, takes 30 Animal Skin, 50 Fluff, 20 Cobweb and 20,000
  zeny, and gives DEX +1, LUK +1, 5% less damage from ranged attacks and spells, and a 2% chance on each weapon attack
  of a "Home run!": Critical +30 for 5 seconds. Tracking a hat puts its recipe in the quest log, and @hats lists the
  tracked hats' materials against what the player has, since the quest log can't count items. The Hatter also turns any
  of these hats into its costume, which shows over the wearer's real headgear but has none of the hat's bonuses; it
  takes only a plain hat (no refine, cards or crafted bonuses), so nothing put into one is lost. An account with all
  five of a Venture's stars gets that Venture's costume from any Hatter for free (the Feast's Poring Hat and the Mines'
  Safety Helmet), again whenever the character has none with them or in storage; it can go in storage but not be traded.
  It also changes a character's hairstyle, hair color and outfit color for free, showing each choice on the player
  before they keep it (#62). Every job has twelve outfit colors (0 to 11): the client's own, two to nine depending on
  the job, and then generated ones that recolor the same parts of the outfit the client's colors change. Generated
  colors match across jobs: wherever the client has no color of its own, 2 is rust, 3 slate, 4 crimson, 5 navy, 6
  forest, 7 violet, 8 charcoal, 9 ivory, 10 gold and 11 teal (deploy/palettes/build.py, #67).
- Side-quest givers stand on the map their quest is about or at the way into it, not in a camp, except those who offer
  something repeatable, such as a Venture.
- Every camp has a Shrine of Plenty (npc/custom/shrine.txt), and they share one offering bowl, a zeny sink for the
  whole server. The player whose offering fills it (1,000,000 zeny) picks +10% experience or +10% drops for everyone
  for an hour, announced with thanks to the top three donors; picking a blessing that's still running adds an hour to
  it.
- Act 2 is a desert for levels 33 to 56. Once a character has beaten the Moonlit Lady, the Caravan Masters travel
  between Hunter's Rest and Dunewatch, a camp with every service Hunter's Rest has. The road leads from Sunscorch
  Flats through Chittering Canyon and the Windswept Wastes to the Valley of Kings and down the Sun King's Descent, with
  the Embalmer's Crypt, the Burrow and the Mirage Oasis to the sides. Its eight fields and seven dungeon floors
  are maps of our own. The Sheriff's quests send players after the act's four
  bosses, each with a unique of its own: the Embalmer for a skill point, the Hive Regent for a unique, Old Sawtooth for
  a set item, and the Sun King.
- Act 2's side quests (npc/custom/act2_side.txt) follow Act 1's, harder and better paid: grit and hair for the Well
  Digger (potions and wings), hides for the Tanner (gear with bonuses), a daily bounty on five Act 2
  elites from Dunewatch's own Bounty Board, three waves and the Oasis Lurker at the Mirage Oasis (Turmoil and Radiant
  Shards), four survey cairns across the fields (zeny and a Socket Shard) and the Sun King's chronicle tablets, which
  lead to his sealed vault (a unique, once per account). The Well Digger, Tanner and Cartographer
  stand by their maps' waypoints.
- Act 2's own coin is the Sun Coin (#217, npc/custom/mirage_oasis.txt): Sunscorched elites pay it on the six maps the Sun
  King's fire still reaches (elite_trails.txt), and so does the Mirage Oasis's bounty board, three jobs a day picked by
  the date from three lists, so they lead to three different maps and one always suits a new arrival. Trademistress Ayla
  trades it for keys, potions, converters and materials from maps the account has been to. A Sunscorched elite leaves fire
  on the ground it walks off, never where it stands, so holding your ground is safe and chasing isn't. The first coin puts
  a log entry up that leads to Ayla, and talking to her opens the site's guide (GUIDE_OPENS in portal/src/guides.ts),
  which stays hidden until then.
- Sunscorch Flats (levels 33 to 38), Act 2's first field, is where the heat lies (#217, npc/custom/sunscorch.txt). Dune
  Crawlers and Sunscale Lizards are everywhere, 50 and 45 of them. Scrapper Kobolds, which come to each other's aid, and
  Kobold Slingers hold the Scrapyard along the old wall, Heat Shimmers the Haze in the middle and Gilded Scarabs, which
  skitter away when hit, the Gilded Sands in the southeast. They keep the drops of the official monsters they look like, so the Well Digger's Grit and
  Blue Hair still drop here. A desert day lasts 80 minutes by the server's clock, and the Noon Stone at the gatehouse
  tells it: the lizards attack on sight only in the hot half. Twelve mirages stand in the Haze, Crawlers, Lizards and
  Scarabs with 1 HP that give nothing and never move, and one in four is a Heat Shimmer underneath. Six false glints lie
  among them. Once a desert day, for 15 minutes, the Noon Glare spreads the mirages over the whole map with 25 more
  Shimmers, 20% more base EXP and drops, and ten glints of which three are real Sun Caches. A cache stays for everyone
  and pays each character once: a Sun Coin and two materials, and a coin more for all three. The Sunglass Lens, a reward
  of the story that works from the bag, marks what's false and what's real on the minimap. The Sunback Packleader basks
  on a rock in the west every 10 minutes: while it's hot he heals 1% a second near it, he breathes fire in a cone, and he
  calls two lizards at half HP. The Dune Wyrm comes every 22 to 30 minutes and fights in three stages that nobody skips
  (UMOB_HPMARK): it hunts from under the sand, then blasts sand in lines and calls Dune Crawlers, then drags everyone
  into its sink. Archivist Nasrin's The Sun Road is five tasks: read three broken mirror towers, dig four brass plates
  out of the Scrapyard, find the real plate among five in the Haze, beat the Packleader who ate the last one, and put
  the six lines in order. They say that the Sun King was never buried. The side quests are Brakk's The Deserter (his
  toolbox goes back to him, and he buys Mirror Brass at the Oasis for Sun Coins, or to his old boss for zeny), Nasrin's
  Mirror, Mirror (a tower mended in three stages, the last of them a pane of glass carried across the map unbroken) and
  Caravan Master Odile's daily Wyrm Bounty. Its new materials are Mirror Brass, Shimmer Dust, Gold Dust, the Packleader's
  Throat Gland and the Wyrm's Teeth, from which Odile has a Wyrmtooth Spear made. Six uniques drop only here: the
  Dunewalker Wraps, the Sunscale Guard, Sunback's Mane, the Gilded Carapace, the Wyrmscale Mail and the Wyrmtooth Spear.
- The Whistling Spires (levels 36 to 43, #217, npc/custom/whistling_spires.txt) lie south of the road from Sunscorch
  Flats to Chittering Canyon, between the two. They took the biggest monsters of the lands around them, which are easier
  to farm here: 40 Glass Scorpions and 40 Dust Devils everywhere, 26 Dustwings in the eastern rocks, 22 Scrub Drakes in
  the west and on the southern sands, and 16 Carrion Bats in the ruins. Flee doesn't stop the scorpions or the drakes.
  Eight spires have a roost, marked on the minimap while it's full. Whoever shakes one has two seconds to step back from
  the falling glass, and then four Carrion Bats and two Dustwings come down, worth 50% more EXP and drops. The roost is
  full again after 8 minutes. Nothing happens to anyone who leaves them alone. When all eight are empty at once,
  Spirewing comes to the last one, at most every 20 minutes. It fights in three stages that nobody skips (UMOB_HPMARK):
  it dives along a marked line, and in the last stage along a second at right angles to the first. Between stages it
  flies to another roost and heals 1% a second there until a player shakes it down. The one side quest is Four Old
  Nests: Tarek, a caravan scout, has a line about each of four hidden nests, and nothing marks them. Spirewing's Roost
  Feathers go into the Spireleap Boots, which it also drops, and the Glass Scorpions drop the Glass Stinger. The Glass
  Scorpion and Carrion Bat cards are the map's chase cards. The Desert Walker set takes the Dune Crawler and Sunscale
  Lizard cards from the flats and the Dust Devil card from here.
- The Embalmer's Crypt (levels 35 to 40, #222, npc/custom/embalmers_crypt.txt) is a workshop of the dead that players
  open one chamber at a time. Its seven monsters each have a card and a room: 26 Embalmer's Acolytes, which curse, in
  the embalming rooms, 18 Bound Servants, which curse too, in the east, 14 Jackal Wardens, which come to each other's
  aid, in the great hall, 14 Crypt Ghouls, which poison, in the ossuary, 12 Sun Priests, which cast Fire Bolt, in the
  chapel, and 10 Asp Matrons, which poison, in the sealed chambers. The 58 Crypt Mummies, which strike twice, are
  everywhere. Seven chambers in the north have no way in but their doors, and each opens for good, per character, to
  the right one of four canopic jars. A carving over the door is the clue, and a wrong jar breaks and has two Asp Matrons come
  out of the wall. A chamber has a tablet and a chest, which opens free once and then for one more jar a day. Jars come
  from Bound Servants (12%), from every Embalmed elite, one for each player who helped, and from Brother Halim, who
  swaps two for one. An Embalmed elite's wraps crawl to the nearest ordinary monster, which then takes 40% less damage
  and drops one more Embalming Resin, unless Fire or Holy did the killing. One of each jar on the altar starts the
  ritual, at most every 20 minutes: the Tomb Guardian comes, and then the Embalmer, who fights in three stages that
  nobody skips (UMOB_HPMARK). In the last he spills oil, which slows players and, once lit by a Fire hit on him or at a
  torch, burns them and him alike. The Jackal Lord respawns in the great hall every 10 minutes and leaps at whoever is
  farthest away. Brother Halim's The Seven Locks is four tasks: one lock learned, six pages of the Embalmer's ledger,
  the other six doors, and the ritual. The clues stay in the quest log word for word. The seventh chamber was made for the Sun King and
  never used. The side quests are Oil and Fire and Light the Crypt, from Halim, and Lost Memories, from Sefu, a ghost
  who died keeping the fourth chamber's door shut. Each boss always drops a material that Halim takes for any jar or,
  five at a time, for that boss's own unique. The Jackal Warden and Asp Matron cards are the crypt's chase cards, and
  the Embalmer's Acolyte, Sun Priest and Bound Servant cards make the Rites of the Embalmer set, for casters. The
  monsters also drop Sunstone Chips, Embalming Resin and Binding Cords, which Arrow Crafting turns into Silver Arrows,
  Arrows of Shadow and Cursed Arrows. Besides the Embalmer's Wrappings, seven more uniques drop only in the crypt: the
  Myrrh-Soaked Biretta from the Embalmer's Acolytes, the Jackal-Hide Boots from the Jackal Wardens, the Coiled Asp
  Necklace from the Asp Matrons, the Sun Priest's Wand from the Sun Priests, the Jackal Lord's Morning Star from the
  Jackal Lord, the Guardian's Falchion from the Tomb Guardian and the Gravecloth Coat from the Crypt Ghouls.
- Chittering Canyon (levels 38 to 43, #218, npc/custom/canyon.txt) is a ring of rock that listens. Every kill adds to
  that player's noise, 2 or 5 by how fast it follows the last one, twice as much for a Canyon Chitterer, and a Shellback
  Beetle takes 3 away. It fades while they kill nothing, and faster while they sit. At 100 a swarm of ten comes for
  them, at half EXP and without drops, and nothing adds to their noise for a minute after. The Chirring Elder comes with
  a swarm at most every 15 minutes, chirps to make everyone near it louder, and pays Sun Coins. Hush Wax halves the
  noise for five minutes. The monsters: 45 Chitterers and 40 Beetles everywhere, 22 Cliff Hornets in the north, 18
  Canyon Striders in the west, 16 Ridge Mantises on the ridge in the middle, and 24 Spine Cacti in the south, which
  burst into needles. Flee doesn't stop the beetles, striders or mantises. The Scythe Matriarch, every 10 minutes, cuts along both diagonals, vanishes to strike whoever is farthest
  away, and calls three mantises at half HP. The Canyon Chimera, in the Bone Pit every 22 to 30 minutes, has three
  stages, one for each head: a roar in front, fire in front and a tail behind, and all of it faster. Nix, who's deaf
  and writes on a slate, has two quests, Quiet Steps (around the ring with 30 kills) and Queen of Blades
  (the Matriarch), and the cull board has a daily one for the Elder. Two caches open once for each character. The Ridge
  Mantis card is the canyon's chase card, and the Canyon Chitterer, Cliff Hornet and Shellback Beetle cards make the
  Canyon Hunter set. The monsters also drop Canyon Spines and Chitin Edges, which Arrow Crafting turns into Sharp Arrows
  and Steel Arrows. The Tanner asks for Animal's Skins from the
  Striders, Tough Scalelike Stems from the Cacti and Solid Shells from the Chitterers and Beetles. Seven uniques drop
  only here: the Shellback Buckler from the Beetles, the Hornet-Wing Muffler from the Hornets, Strider's Shoes from the
  Striders, the Mantis Claw from the Mantises, the Matriarch's Carapace Ring from the Scythe Matriarch, the Cricket-Song
  Circlet from the Chirring Elder and the Chimera-Mane Manteau from the Canyon Chimera. Nix makes the Hushcloth Cape,
  which halves its wearer's noise, and the manteau, and her second quest pays the Matriarch's Scythe.
- The Burrow (levels 43 to 48, #223, npc/custom/burrow.txt) is the hive under the canyon, on two floors. On the first,
  four long tunnels, the hive rolls its waste down seven marked lanes, always eastward: a rumble, dust along the lane,
  and two seconds later a ball that takes 15% of a player's Max HP and half of what a monster has left. Brood Pupae
  don't fight, and each one broken gives +10% ATK and MATK for 30 seconds, up to three times. On the second floor Hive
  Soldiers go by what a player smells of (@scent), one thing at a time: nothing (they attack within 7 cells), Masking
  Musk (never), an alarm (four at a time from 32 cells away, for 25% more base EXP) or a queen. Any water washes it
  off. Elites on both floors are Hivebound: they spray whoever's near with alarm when they die. The monsters: 58 Burrow
  Rollers and 58 Hive Drones in all the tunnels, 34 Glowback Beetles in the third and 20 Pupae in the fourth; below, 54
  Soldiers everywhere, 20 Chitin Thieves in the fungus, which run for the water, 18 Rollers and 16 Glowbacks in the
  big nest and 14 Ironclaw Scorpions in their den. Flee doesn't stop the rollers, glowbacks, soldiers or scorpions.
  The Crimson Moth, every 10 minutes, puts whoever is farthest away to sleep, and a waste ball costs it 2%. The
  Broodmaw, every 15, spits puddles in front of it and digs under once. The Hive Regent, every 20, has three stages: its
  sting along a line, an alarm on one player that calls Soldiers until they wash, and attacks from under the floor,
  after which it's softer. Every two hours is the Nuptial Flight: five Young Queens fly for five vents, and each one
  brought down pays a Sun Coin. Ranger Odo has Bring Rafi Home (guard a mapmaker at four stops) and Royal Feast (Pupae,
  and the Moth on three helpings of jelly). Skitter, a Chitin Thief who talks, has The Brood Chamber, which ends with
  sparing or burning the Regent's young for good (A2Brood), and Shiny Things (five of the act's materials). The choice
  makes Masking Musk or jelly last twice as long and opens the Hive Warden or the Hivebreaker set, three pieces each.
  Three caches open once for each character. The Glowback Beetle and Ironclaw Scorpion cards are the Burrow's chase
  cards, and the Burrow Roller, Hive Drone and Hive Soldier cards make the Hive Guard set. The monsters also drop Glow
  Ichor, Hive Wax and Iron Stingers, which Arrow Crafting turns into Flash Arrows, Silence Arrows and Oridecon Arrows.
  Seven uniques drop only here: the Rolled-Shell Guard from the Rollers, the Drone-Wing Hood from the Drones, Glowback
  Goggles from the Glowbacks, the Thief's Chitin Damascus from the Thieves, the Hive Soldier's Pike from the Soldiers,
  the Crimson Moth's Robe from the Moth and the Broodmaw Fang Clip from the Broodmaw. Skitter makes the last two as
  well, and Shiny Things pays Skitter's Lucky Mandible.
- The Windswept Wastes (levels 41 to 46, npc/custom/wastes.txt) are about the wind (.Wind of the Wastes script). It
  turns every 10 minutes, and every 40 seconds a gust pushes everyone 3 cells downwind who hasn't got a rock within 2
  cells on the side it comes from (S_Shelter). Nobody is pushed near a warp, an NPC or the still pool. Whoever runs with
  the wind is 15% faster. Gale Hounds and Sky Drakes are blown along, a Thornwhip Vine holds whoever lands next to it,
  and a Howling Shade slows attacks. The Tempest comes 75 to 105 minutes after the last one ($A2TempestAt, so a restart
  doesn't put it off) and lasts 15 minutes, with stronger gusts, four sand spouts, 20% more EXP and drops, Storm
  Feathers from everything (Gale Hounds and Sky Drakes always drop them) and the Tempest Drake, which is only there
  then. The weather vane tells the wind and roughly how far off the Tempest is.
- The Wastes have three bosses. Galefang, every 10 minutes, turns the wind toward him and bites whoever it brings. The
  Gale Serpent, every 22 to 30 minutes, runs a loop around the north (.Loop, a walk like the Headless Horseman's), coils
  up and breathes, and then goes up and lands on a mark. The Tempest Drake dives on marked spots. Five of what each one
  always drops make its own ring, coat or a bow (Captain Zenna).
- Zenna's Voices on the Wind (92042 to 92045) is the Wastes' story quest: shelter from three gusts, four names heard at
  the old standards, Galefang, and which regiment each name belongs to, which leads on to the Valley. Feathers in the
  Storm (92047) makes the Stormsail Cape, and Pim's Sail the Sand (92046) is a race on nine flags.
- The Wastes' five monsters each have a card: Gale Hounds, Thornwhip Vines, Sky Drakes, Howling Shades and
  Stormmane Wolves. The Howling Shade and Stormmane Wolf cards are the Wastes' chase cards, and the Sky Drake card makes
  the Wastes Wanderer set with the Scrub Drake card from the Whistling Spires and the Gravel Viper card from the Bitter
  Wells. The monsters also drop Drakescale Flakes and Gale Wisps, which Arrow Crafting turns into Stone Arrows and Arrows
  of Wind. Each of the three bosses has a card too. Six uniques drop only in the Wastes: the Gale Hound Collar from the Gale Hounds, the Thornwood Bow from the Thornwhip Vines, the Skyscale Muffler from the Sky
  Drakes, the Galefang Ring from Galefang, the Tempest Scale Coat from the Tempest Drake and the Gale Serpent's Crown
  from the Gale Serpent.
- The Mirage Oasis (levels 45 to 50, npc/custom/mirage_oasis.txt) is the act's hub, with Ayla's stall and the bounty
  board at the foot of the road from the Wastes, and fewer monsters than a field (MAPS.md allows a hub that). Its ten
  pools in the sand heal whoever stands in them, except the four false ones (.False of the Oasis script), which drain SP
  and wake a Mirage Mote, and change every 10 minutes. A real one glints. Oasis Sundews hold whoever steps next to them,
  and each Reed Siren sings once and draws her listener in. Date Thieves don't steal from players: Mossgate's Nutthieves
  already do.
- The Oasis has three bosses. The Grand Toad, every 10 minutes, pulls in whoever's in line with its mouth. Old Sawtooth,
  every 20 minutes, rolls whoever's in front of him, goes under and comes up along the shore, and then stays up in a
  frenzy. The main quest (90103) and Vex's bet can draw him out at the drowned water carrier, and if somebody else is
  fighting him already, one more comes ($@OaCalled) with the same fight. The Oasis Leviathan only comes for Rare Bait.
  Five of what each one always drops make a blade, a shield or a pouch (Captain Rourke).
- The Oasis's quests set up the rest of the act: Vex Calloway's A Friendly Rivalry (92048) is a bet against the clock, and
  A2Vex counts what he owes the character for later. Rourke's Bait and Patience (92049, 92050) calls the Leviathan. Ayla's
  Sticky Fingers (92051) is a chase, and pays 5% off her keys and the Sunwalker pieces, and Which Water? (92052) wants five
  real pools. Her Sunwalker costume is four pieces for looks, each for Sun Coins and the materials of two maps, so the set
  takes the whole act.
- The Oasis's six monsters each have a card: Oasis Sundews, Shore Crabs, Mirage Motes, Date Thieves, Reed Sirens and
  Bladefins. Oasis Sundews drop the Hatter's Maneater Roots. The Reed Siren and Bladefin cards are the Oasis's chase
  cards, and the Shore Crab and Date Thief cards make the Oasis Dweller set with the Mire Toad card from the Bitter Wells.
  The monsters also drop Brine Pearls and Mirage Frost, which Arrow Crafting turns into Crystal Arrows and Frozen Arrows.
  Each of the three bosses has a card too. Five uniques drop only in the Oasis: the Crabshell Buckler from the Shore Crabs,
  the Mirage Earring from the Mirage Motes, the Date Thief's Hood from the Date Thieves, the Bullfrog Hide from the Grand
  Toad and the Leviathan's Trident from the Oasis Leviathan.
- The Bitter Wells (levels 41 to 48, npc/custom/bitter_wells.txt) are the Oasis's poisoned twin, with one gate, in the
  Oasis's south. Players draw from five wells bucket by bucket and decide when to stop: each bucket holds more than the
  last and is likelier to tip over, which loses the lot and brings monsters up (.Tips of the Wells script). A character can
  draw from each well every 30 minutes (A2WellAt). A fifth bucket may bring up Deepdrinker instead (.Pull), who never walks
  and takes 60% less damage until somebody throws a bucket of water over it.
- Sweet Water (92053) asks for the one well with sweet water at the bottom, which depends on the character's ID, from four
  signs, and for a walk to Ayla with a jar that spills. The jar (A2Jar, A2JarAt) stays where the character died or
  teleported from, so nothing starts over.
- The Wells' monsters are Mire Toads, Miasma Clouds, Gravel Vipers and Bitter Leeches, the only ones that aren't Poison,
  each with a card, as Deepdrinker has. Gravel Vipers drop the Hatter's Snake Scales and the Camp Cook's Shining Scales. The
  monsters also drop Mire Venom, Viper Fangs and Leech Oil. Four uniques drop only here: Toadskin Sandals from the Mire
  Toads, the Miasma Mask from the Miasma Clouds, Viperskin Boots from the Gravel Vipers and Deepdrinker's Gall from
  Deepdrinker. Yusra makes the last and the mask from its pearls.
- The Valley of Kings (levels 47 to 52, npc/custom/valley_of_kings.txt) is about its patrols. Eight squads of four Tomb
  Legionnaires and a Bone Archer walk five roads (.Road$ and .RouteA to E of the Valley script), and whoever hits one has
  all of them to fight. Two Legionnaires side by side take 30% less damage. A squad that fell is back 20 seconds later, at
  the point of its road farthest from everybody. The Tomb Hierophant, every 15 minutes, leads one of them: his squad takes
  20% less, and gets up again unless all six fall within 30 seconds of the first.
- Every hour at :40 is the Race to the Tomb: Vex's crew digs for 8 minutes at one of four tombs, in turn, and whoever puts
  its nine guardians down first gets the Hoard. The Tomb Champion, every 10 minutes, cleaves what's in front of him.
  Pharaoh's Shade, every 22 to 30, has three stages: lights to stand in, a court, and two false pharaohs that heal him when
  they're hit. The Labyrinth's second floor has him too, with less HP and EXP (SHORTER of deploy/labyrinth.py).
- Inspector Farrow's The Robbed Tombs (92004 and 92054 to 92056) is the Valley's story quest: four clues, the robber behind
  the last coffin, a questioning that ends with a choice (A2Robber: 1 handed over, 2 let go), the Champion and the Shade. It
  leads on to the Sun King's Descent, which is open to everybody either way. The robber's buyer pays in old, wet coins, and
  the boat's name, the Cold Lantern, is only for those who let him go. Broken Formation (92057), Don't Look (92058) and the
  Cartographer's Charting the Dead (92059) are the side quests. No quest here starts over: counts are kept, and a
  Gorgon that turns somebody to stone only stops counting for them. The Patrol Map and the Robber's Lockpick work while
  they're in the bag.
- The Valley has six monsters of its own, each with a card. Obelisk Golems wake up 3 cells away, and a Gorgon's gaze
  turns whoever stays in front of her to stone. The Gorgon and Royal Guard cards are the Valley's chase cards, and the Tomb
  Legionnaire, Bone Archer and Tomb Wraith cards make the Valley Delver set. The monsters also drop Tarnished Legion Badges,
  Gorgon Scales, Grave Linen and Obelisk Shards, which Arrow Crafting turns into Silver, Stone, Holy and Oridecon Arrows.
  Each of the three bosses has a card too. Six uniques drop only in the Valley: Gravebone
  Gloves from the Tomb Legionnaires, the Bonestring Bow from the Bone Archers, the Obelisk Brooch from the Obelisk Golems,
  the Champion's Flamberge from the Tomb Champion, the Hierophant's Rod from the
  Tomb Hierophant and the Pharaoh's Diadem from Pharaoh's Shade. Farrow has the last three made from what the bosses always
  drop, and the Hierophant's Standard too.
- The Kings' Road (levels 42 to 50, npc/custom/kings_road.txt) joins the Valley's south to Dunewatch's north gate: desert
  around a walled court. The camp's gate opens once the account has reached the Valley, and then goes to either. Six
  statues along the court's avenue tell whoever is near to kneel, every 45 to 75 seconds: whoever sits down within 2
  seconds has the King's Favor, and whoever doesn't loses HP and has two Burial Dolls to fight. Nobody is asked within 3
  seconds of coming in. The Last Vizier, every 22 to 30 minutes, gives the same order, and then its opposite too, and in
  his last stage the statues' light makes him take more damage. Once he falls the statues are quiet for 10 minutes.
- Six Kings (92060) is Sabri's side quest: sit down in front of each statue (A2Kings, a bit for each) to hear whose it is,
  and then answer three questions. His Rubbing makes the King's Favor last twice as long.
- The road's monsters are the Canyon Brutes and Dune Runners outside the walls, and the Burial Dolls and the Tomb
  Chargers, which drop the Hatter's Horseshoes, inside them. Each has a card, and so has the Last Vizier. The Canyon Brute
  card is the road's chase card. The monsters also drop Brute Horns, Puppet Strings and Obelisk Shards, which Arrow
  Crafting turns into Stun, Immaterial and Oridecon Arrows. Charger's Horseshoes from the Tomb Chargers and the Last Word
  from the Last Vizier drop only here, and Sabri carves the Last Word from his seals too.
- The Sun King's Descent (levels 49 to 54, npc/custom/descent.txt) has a hazard of its own on each floor. On F1, fourteen
  cracks in the ceiling fall 2 seconds after somebody steps under one, on monsters too, which lose half their HP. F2 is
  foggy, and its Ash Drakes notice only who's within 4 cells and not hidden: until then they take double damage, and a
  dead one leaves smoke in which the others forget everybody. On F3, two halls of eight vents each go off in a fixed order.
- The Descent's monsters do one thing each when a player comes close: Ember Wisps and Cinder Scorpions burn whoever they're
  after, Furnace Hounds breathe out and Magma Colossi slam, each at most every 30 seconds, and Pyre Spirits burst when they
  die. Sun Djinns only hit, and Brand Imps and Pyre Spirits cast up close: nothing here attacks from afar. All of the fire takes a
  share of Max HP, and a Cooling Draught halves it for 3 minutes, but not the rocks or Cinderhorn's charge. The draughts
  come from Ayla for Sun Coins, and from the last Sunkeeper for Ember Motes after his quest.
- The Molten Salamander on F2, every 10 minutes, spits lines of lava, leaves burning ground like a Sunscorched elite, and
  dives at half HP. Cinderhorn on F3, every 20 minutes, charges and is then tired and takes 30% more damage, and at half HP
  it makes the south hall's vents twice as fast and calls Pyre Spirits.
- Tools of the Trade (92061) is Bashir's: dig five tools out (A2Tools, a bit for each), two of them under cracks. Breathing
  Room (92062) is the last Sunkeeper's: put out 10 Pyre Spirits (A2Breath), whose bursts hurt. Bashir then
  makes the Sunforged set from Drudge Rivets, Ashen Scales and Royal Resin, and Lava-Walker Boots, the Salamander Muffler
  and the Wyrmfang Lance from what the two bosses always drop.
- The Descent has nine monsters of its own, each with a card, and so has each boss: Forge Drudges, Neutral and slow, are the
  only ones that aren't Fire. The Brand Imp and Magma Colossus cards are the Descent's chase cards, and the Ember Wisp,
  Cinder Scorpion and Furnace Hound cards make the Descent Walker set. The monsters also drop Ember Motes, Ashen Scales,
  Drudge Rivets and Brimstone Lumps, which Arrow Crafting turns into Fire Arrows, Stun Arrows, Steel Arrows and Poison
  Arrows. Six uniques drop only in the Descent: the Cinder Stinger from the Cinder Scorpions, Hound-Hide Boots from the Furnace Hounds, the Djinn's Earring from
  the Sun Djinns, the Ashscale Guard from the Ash Drakes, the Salamander Muffler from the Molten Salamander and the Wyrmfang
  Lance from Cinderhorn.
- The Sun King's Sanctum (levels 53 to 56, npc/custom/sanctum.txt) at the bottom of the Descent pays the act's best
  experience. Its Sun Courtiers cast Fire Bolt and put foes to sleep, and its Gilded Sentinels stun and pierce armor. Four
  vaults have five chests each: one real, two Mimics whose lids breathe, and two empty. They're laid out anew 20 minutes
  after the real one's first opening, and an account gets one prize a day from each (#A2Vault).
- The Sun King, the act's boss, comes every 20 minutes, and whoever has a quest for him can call him with the gong while
  he's dead. His light takes a share of Max HP from everybody he can see, so pillars keep it off (F_InSight). At 35% he
  can't be hurt until four mirrors are turned, or a minute has passed.
- Into the Sun (92064 to 92070, npc/custom/into_the_sun.txt) ends the act's story in seven parts over the four floors, and
  opens after The Robbed Tombs. Vex is dug out or left behind (A2Dug), and the crown is taken or shattered (A2Crown: the
  Whispering Crown, or the Shattered Sunstone and the title Sunbreaker). In Act 3 the Shaman and Captain Saltbones know
  about it, and an unpaid bill in the cove says who wanted it. Act 3 itself opens with The Sun King (90104) as before.
- Every Chest a Question (92063) is the Seneschal's: the real chest of all four vaults (A2Every, a bit for each). The
  Gilded Key names one chest a day while it's in the bag. Bashir makes the Sun King's Crown from the Sun-Etched Discs he
  always drops.
- The Royal Mummy and Gilded Mimic, with fewer spawns, drop the Sanctum's chase cards. Every monster there has a card of its own, and the Sun Courtier, Gilded Sentinel and Royal Mummy cards
  make the Sun Court set. The Sanctum's monsters also drop Courtly Silk, Gilt Rivets and Royal Resin, which Arrow
  Crafting turns into Sleep Arrows, Silver Arrows and Arrows of Shadow. Besides the Sun King's Crown, four uniques
  drop only in the Sanctum: the Courtier's Ribbon from the Sun Courtiers, Sentinel's Gilded Mail from the Gilded
  Sentinels, Royal Funeral Beads from the Royal Mummies and Snapjaw Knuckles from the Gilded Mimics.
- Act 3 is a jungle coast for levels 57 to 72. Once a character has beaten the Sun King, the Caravan Masters also
  travel to Vinehaven, a treehouse village with every service the other camps have. The trail leads from Strangler's
  Path through the Deep Jungle and the Overgrown Ruins to the Wreckers' Coast, where a ferryman rows out to the
  Drowned Isle and its temple. To the sides are the Rootdeep under the village, the Webwood and the Spider Grotto
  west of the jungle, and Smugglers' Cove off the coast. Most of its monsters are official ones of the right level,
  and a few from lower levels are scaled up: the Ironhide tribe, the grotto's spiders, the cove's drowned pirates and
  mermen. The Shaman's quests send players after its four bosses, each dropping a unique of its own: the Rotheart for
  a skill point, Chief Ironhide for a unique, Captain Saltbones for a set item, and the Drowned Tyrant.
- Act 3 has two elite traits, one for each half of the act (#254), so an elite's name says how it fights wherever it's
  found. In the jungle and under it every elite is Junglebred (npc/custom/act3_elites.txt): it lies hidden until somebody
  comes within 4 cells, rustles, and a second later strikes for 12% of their Max HP if they're still that close. It never
  hides again. On the shore and in the Drowned Temple it's Tidecursed (elite_trails.txt), and leaves seawater where it
  walks, which slows whoever steps in it. Both give one more of the map's common material to everyone who helped.
- Act 3's side quests (npc/custom/act3_side.txt) follow Act 2's: poison, honey and tongues for the Jungle Medic's
  antivenom (potions and Yggdrasil Berries), the Ironhide tribe's drops for the Outfitter (gear with bonuses), eight travelers cut
  down from guarded cocoons in the Spider Grotto (Shard Dust, a title and shards), an old tiger baited out with meat in the
  Overgrown Ruins (better gear), a daily bounty on five Act 3 elites from Vinehaven's Bounty Board, three waves and
  the Tide Caller at the wreckers' beacon on the coast (a Corruption Shard and Ascension Shards), four wrecks'
  nameboards on the coast, in the cove and on the isle (zeny and a Socket Shard) and three hymn stones whose words,
  spoken in order, open a reliquary below the Tyrant's throne (a unique, once per account). Every giver but the
  Bounty Board stands by a waypoint on its own map.
- Strangler's Path (levels 57 to 60) has six monsters of its own, each with a card: Vine Iguanas that strike with earth,
  Leafcat Stalkers that strike twice, Canopy Beetles that stun, Mandrake Shriekers that silence but never move, Strangler
  Vines that poison and hold their prey in place, and Bramble Bears that stun and strike twice. The Strangler Vine and
  Bramble Bear cards are the Path's chase cards, and the Vine Iguana and Leafcat Stalker cards make the Path Strider set with
  the Thornrose card from the Briarwood. The Path's monsters also drop Mandrake Sap and Canopy Carapaces, which Arrow
  Crafting turns into Silence Arrows and Stun Arrows. Five uniques drop only from its ordinary monsters: Vinescale Boots from
  the Vine Iguanas, the Stalker's Stiletto from the Leafcat Stalkers, the Carapace Buckler from the Canopy Beetles, the
  Shrieking Root Necklace from the Mandrake Shriekers and the Bramblehide Manteau from the Bramble Bears.
- On Strangler's Path (npc/custom/strangler.txt, #254) thorn walls grow across the paths, most often behind somebody who
  has just walked one: every 3 minutes, for 10 minutes each, and never more than four. Each is checked against the 16
  crossings and the 19 paths between them, so every crossing can always be reached. Any thorn hit five times brings the
  whole wall down and wakes two Strangler Vines, and a Vine Machete brings it down without waking them.
- The Choking comes every 90 to 120 minutes and lasts 20: a wall a minute, the four dead ends closed too, Base EXP and drops
  up by 20%, and a Heartbloom at a crossing far from everybody. Its nectar is the only source of the Strangleroot set's
  third material. When the next one comes is kept over restarts ($A3ChokeAt).
- Canopy Beetles, Leafcat Stalkers and Mandrake Shriekers hide whenever nobody is near, and each comes out its own way: a
  shadow to step out of, a rustle, a scream that calls everything within 10 cells. Strangler Vines hold whoever stays close.
- Briarhide, every 10 minutes in the Bear Dens, slows whoever crosses its thorns. The Green Shadow, every 25 to 35, walks
  unseen from crossing to crossing and leaves prints. At 60% HP it runs along the paths that are still open, bleeding, and
  waits at the end of the trail.
- Lights in the Green (93016 to 93018) is the first of Act 3's stories, one to a map, next to the Shaman's quests. Somebody
  who signs "B." and seals with an open ledger pays for much of what goes wrong in the act. Each seal a character finds puts
  a note in their quest log (A3Seals, F_LedgerSeal in act3_quests.txt), and no quest needs one.
- The Briarwood (levels 58 to 63, #262, npc/custom/briarwood.txt) lies between Strangler's Path and the Webwood and took the
  Path's Quillbacks, whose Quill Barbs Arrow Crafting turns into Sharp Arrows, and its Thornroses, 40 of each, with 25
  Webwood Centipedes, 25 Silkflies and 20 Lichenback Tortoises. The Quillshot Bow and the Thornrose Ring drop here. Every
  tenth monster a character kills (A3Briar) grows a 5x5 patch of thorns where it fell, for 20 seconds: 8% of an ordinary
  monster's HP a second, 4% of an elite's, 2% of the boss's and 3% of a player's. Its kills are the player's (unitdamage)
  but count toward nobody's next patch, or one would feed the next. Six patches at most, and none within 6 cells of a gate, an
  NPC or a cache.
- Briarking Hob, every 10 minutes, grows patches of his own under players and heals in them. A Way Through (93022) follows
  five ribbons to him, and opens Linnet's cut between the two gates for good. Quills for the Quiver (93023) opens her Briar
  Arrows.
- The Rootdeep (levels 58 to 64, #260, npc/custom/rootdeep.txt) has eight monsters of its own across its two floors, each
  with a card: Root Weevils that strike with earth, Rootborers that pierce and break armor, Blindroot Moles that blind,
  Rot Nymphs that put their prey to sleep and curse it, Lost Diggers that stun, Root Gnomes that cast Earth Spike,
  Bloodroots that drink blood but never move, and Heartrot Leeches that drink blood and grow. The Bloodroot card and the
  Rot Miasma card from the Sinkmire are its chase cards, and the Root Weevil, Rootborer and Lost Digger cards make the
  Rootdeep Digger set. They also drop Borer Grit, Rotsilk and Deep Ore, which Arrow Crafting turns into Stone Arrows,
  Cursed Arrows and Steel Arrows. Besides Rotheart's Bark, seven uniques drop only here from ordinary monsters and the two
  mini-bosses, and three more from the bosses, which Foreman Hadley makes too.
- F1: one Rootborer in four leaves a hole open for three minutes, six at most, and a hole leads to another open one. Mapping
  the Dark (93028) opens four for good. The Elder Rootworm (every 10 minutes) uses the same holes from half HP on. Moles are
  blind there and start no fight, but every kill within 9 cells brings them. The Labyrinth's first floor uses the same
  monsters without any of this, and its Elder Rootworm has 20,000 HP.
- F2: the Rotheart (every 20 to 25 minutes, in a chamber in the middle) beats every 30 seconds. Monsters the beat reaches
  heal 5% and take 25% more damage for 5 seconds, players' healing drops 30% for 10 unless they stand where a Bloodroot died
  within 20 seconds, and Heartrot Leeches grow, three times at most. A Leech's drop rate says how often. The Heart of
  the Rot (93024 to 93027) is the story of both floors, with seal 1 of the Open Ledger (F_LedgerSeal).
- The Deep Jungle (levels 59 to 63, #255, npc/custom/deep_jungle.txt) has eight monsters of its own, each with a card:
  Ironhide Warriors and Hunters, Canopy Apes that strike twice and strike with fire, Jungle Vipers that poison, Vine Orcs
  that strike with earth and power up when hurt, War Totems, Warboss Grukk and Chief Ironhide. The War Totem card is the
  jungle's chase card, and the Ironhide Warrior, Ironhide Hunter and Vine Orc cards make the Ironhide Raider set. The
  jungle's monsters also drop Jungle Venom, Smoldering Fur and Ironwood Splinters, which Arrow Crafting turns into Poison
  Arrows, Fire Arrows and Oridecon Arrows. Besides Ironhide's War Mask, six uniques drop only here from ordinary monsters:
  the Ironhide War Axe from the Warriors, the Ironhide Hunting Crossbow from the Hunters, the Ape-Tail Belt from the
  Canopy Apes, the Viperfang Gladius from the Jungle Vipers, the Vinebound Morning Star from the Vine Orcs and Totem War
  Paint from the War Totems. Grukk's Headsplitter and Ironhide's Crest drop from the bosses, and Gaffer Gorl and Nulla
  make them too.
- Both of the jungle's sides are passive in mob_db.yml. Every second the script sends the idle ones within 8 cells of a player
  after them, except those the player is at peace with. 20 kills of one side buy the other's truce for ten minutes (12 after The
  Lost Logger), and one blow ends it. Every three minutes of a truce three of the other side come, with half as much loot again.
  War Totems neither move nor strike, but give the tribe within 7 cells 15% more ATK.
- The Night Raid comes after 150 deaths in the war, at most once an hour: twelve raiders walk from the village to the logging
  camp and burn three log piles, or don't. Whoever takes part is paid in Ironhide Feathers or Orc-Forged Iron, three for the
  side that wins and one for the other, and Nulla and Gaffer Gorl make things from those for whoever is at peace with them.
- Warboss Grukk comes every 10 minutes in the camp, and Chief Ironhide every 15 to 20 at his hut, where he heals from the totems
  around him until he's at 60%. The Peacemaker (93031 to 93033) hears both sides out and holds seal 2 of the Open Ledger.
- The Sinkmire (levels 62 to 67, #262, npc/custom/sinkmire.txt) lies south of the Deep Jungle's glade and took that map's
  Mudback Bears, which stun and strike with earth, and Bog Hydras, which cast Cold Bolt but never move, and the Rootdeep's
  Rot Miasmas. Pitcher Traps and Bog Fumes live here too, and Saltmarsh Toads. The
  Bog Hydra card is its chase card, and the Mudback Hide Coat drops from the Bears.
- 26 patches of mud hold whoever stands still in one: players after 3 seconds, and Bears, Toads and Hydras that are
  fighting, which then take 25% more damage for 4 seconds, elites for 6. The Mire Hag, every 10 minutes, makes three more
  every 15 seconds, which catch after 1 second and catch her too, and once a fight she heals behind a wall. Six Good Frogs
  (93037) and What the Mud Took (93038) are Benno's, and he makes the Mirestaff. No event: a clock with double spawns is
  what MAPS.md wants less of.
- The Webwood (levels 61 to 64, #257, npc/custom/webwood.txt) has six monsters of its own, each with a card: Silk Moths
  that put their prey to sleep and strike with wind, Blood Gnats that drink blood and strike twice, Webwood Weavers that
  poison and web their prey in place, Webbed Treants that stun from range, Silk Matriarchs that poison, web their prey and
  call Weavers, and Cocoon Imps that curse and blind. The Webwood Centipedes and Lichenback Tortoises live in the Briarwood,
  and drop what they always did there. The Silk Matriarch and Cocoon Imp cards are the Webwood's chase cards, and the Silk Moth, Webwood
  Weaver and Webwood Centipede cards make the Silkbinder set. These eight also drop Sleepmoth Powder, Venom
  Silk and Lichenback Scutes, which Arrow Crafting turns into Sleep Arrows, Rusty Arrows and Iron Arrows. Seven
  uniques drop only from them: the Silkmoth Cap from the Silk Moths, Gnat's Proboscis from the Blood Gnats, the
  Weaver's Silk Muffler from the Webwood Weavers, the Hundred-Leg Jur from the Webwood Centipedes, the Webbed Bark
  Guard from the Webbed Treants, the Lichenback Shell Mail from the Lichenback Tortoises and the Silkstring Bow from
  the Silk Matriarchs.
- 24 webs hang across the Webwood's paths, each with a way around it. Whoever is in one or hits it calls every Weaver
  within 12 cells, at most every 10 seconds. Fire takes a web down without a sound for 3 minutes. Weavers that fight in one
  take 25% more damage and drop half as much again. The Weavers and Gnats start no fight of their own: the webs and the
  Gnats' 7 cells do. The Cocooned Knight, every 25 to 35 minutes, takes half damage while an Anchor Web holds him, and at 30%
  HP the Weaver Above has to die before he can. Cut Loose (93039 to 93041) is Squire Dalla's, and goes on in the Spider
  Grotto. Burn It All (93042) is hers too, Gnat Bites (93043) Herbalist Mott's and The Silk Trade (93044) Corso's, who then
  buys 50 pieces of silk or powder a day above a shop's price. Dalla makes Aldric's Oath and Corso the Silkwarden Shawl.
- The Spider Grotto (levels 63 to 66, #258, npc/custom/grotto.txt) keeps its Grotto Spiders and has five monsters of its
  own, each with a card: Brood Crawlers that strike with shadow and blind, Grotto Centipedes that poison and pierce armor,
  Grotto Hornets that strike twice and poison, Venom Spores that poison and confuse, and burst when they die, and Spider Egg
  Sacs that never move. The Silkflies live in the Briarwood, and the Pitcher Traps and Bog Fumes in the Sinkmire. The Grotto
  Spiders drop a card of their own instead of the official Giant Spider Card, and the Grotto Spider, Brood Crawler and Spider
  Egg Sac cards make the Broodkeeper set. The brood also drops Black Eggshells, Silkfly Wings and Grotto Mandibles, which
  Arrow Crafting turns into Arrows of Shadow, Arrows of Wind and Sharp Arrows. Seven uniques drop only from them: Grottoweave
  Boots from the Grotto Spiders, the Broodcrawler Pike from the Brood Crawlers, the Silkfly Wingclip from the Silkflies,
  Centipede Knuckles from the Grotto Centipedes, the Hornet-Sting Sword from the Grotto Hornets, the Sporecloud Wand from the
  Venom Spores and the Pitcher-Vine Robe from the Pitcher Traps.
- Eight cocoons in the Grotto have somebody in them. Whoever cuts one free, with 5 seconds in which nothing hits them, has a
  swordsman, an archer or a priest beside them for a minute (F_UniqueSummon, two at a time). Each cocoon always has the same
  kind, and is full again for that character after 10 minutes (A3Captive). A Spider Egg Sac never hatches by itself. One that
  breaks lets out three spiderlings that give nothing, and calls the Brood Crawlers within 10 cells, which are passive
  otherwise. That's the reverse of Rotwood Den's sacs.
- Venomhide, every 10 minutes in the eastern tunnel, spits along a line, and rolls down the tunnel at half and a quarter of
  its HP. The Grandweaver, every 25 to 35 minutes, sits in the cavern where the Webwood's gate comes out, never walks and
  starts nothing: she webs one of her cavern's two ways in shut, never both, lets down four Egg Clusters, and drops on one of
  three marks. Into the Nest (93045 to 93047, Squire Dalla) ends Cut Loose and holds seal 3 of the Open Ledger. Leave the
  Eggs (93049) is hers too, and A Better Antivenom (93048) is Eskil's, who also makes the Nestbane Greaves and the
  Grandweaver's Bow. The Webwood Ranger's Cocoons in the Grotto (93003) asks for all eight captives.
- The Overgrown Ruins (levels 64 to 68, #256, npc/custom/ruins.txt) have six monsters of their own, each with a card:
  Temple Wardens that stun and break armor, Ruin Raiders that strike twice and cause bleeding, Rubble Crawlers that
  strike with earth and raise Earth Spikes, Mossy Colossi that stun, Vine Dryads that put their prey to sleep from
  range, and Vine-Choked Statues that blind. The Temple Warden, Mossy Colossus and Vine-Choked Statue cards make the
  Templeguard set. Temple Wardens drop the Tengu Noses and Ruin Raiders the Broken Liquor Jars that the Hatter's Act 3
  hats need. The ruins' monsters also drop Crumbled Masonry, Tarnished Sigils and Glowmoss, which Arrow Crafting turns
  into Stone Arrows, Cursed Arrows and Flash Arrows. Six uniques drop only there: Warden's Temple Helm from the Temple
  Wardens, Raider's Hatchet from the Ruin Raiders, the Bedrock Bracer from the Rubble Crawlers, the Colossus Moss Shield
  from the Mossy Colossi, Dryad's Vine Whip from the Vine Dryads and the Statue-Eye Brooch from the Vine-Choked Statues.
- Four sluice gates in the Ruins ($@Water, F_TurnGate) each empty their own canal for ten minutes and flood the next one,
  the last one's water going to the first. Each turns once in ten minutes, and a flooded canal can be emptied, so at most
  three are empty at a time. An empty bed has six piles of salvage, which each player searches once (A3PileBits), six Rubble
  Crawlers, and after a minute five Ruin Raiders who take a pile every 30 seconds. A flooded canal slows players and makes
  the monsters in it take 20% more damage. Rubble Crawlers and Vine-Choked Statues stand still until somebody comes within 3
  cells, Vine Dryads hold whoever hits them, and Ruin Raiders leave whoever wears the Raider's Colors alone.
- Captain Sella, every 10 minutes in the Dig, steps out of her smoke behind whoever is still in it, and has seal 4 of the Open
  Ledger on her. The Mossbound Idol, every 25 to 35 minutes on the temple steps, stomps, wakes a court of statues, and turns
  from Earth 3 to Water 3 at 30% of its HP. Sister Ione has Wolves Among Raiders (93050 to 93053), Drain the Old City (93054),
  which gives the Sluicekeeper's Key, and Statues That Breathe (93056), and makes the Templeborn Mantle. Corin sews the
  Raider's Colors (60705) and makes Sella's Bearing. The Dryad's Grove (93055) is Willa's.
- The Sunken Archive (levels 66 to 69, #262, npc/custom/archive.txt) lies under the Ruins. Lost Temple Blades that
  strike with wind and Cursed Scriptures that curse and silence moved here from there, and have the chase cards. The
  Drowned Readers were the Cove's Reef Mermen, the Grotto Pikes hunt here too, and the Inklings are its own: one splits
  in two small ones that give nothing. The Lost Temple Katana drops from the Lost Temple Blades.
- Whatever dies in the Archive can leave its killers a word, 10% each (A3Words, two bits for each of nine words). Three
  words make a sentence at any of five lecterns: whom it's about, what they do (sleep, burn or pay) and where. One
  sentence stands at a time ($@SayNo and the rest, F_Say), and Archive's timer carries it out and undoes it. The Late
  Librarian, every 10 minutes among the round shelves, says one of his own at half HP that slows players. Thessaly has
  Lost Psalms (93057), and makes the Librarian's Lantern.
- The Wreckers' Coast (levels 63 to 67) has six monsters of its own, each with a card: Wrecker Cutthroats that
  strike twice and cause bleeding, Bull Seals that stun and strike with water, Rockpool Stars that freeze, Barnacle
  Crawlers that break armor, Wreck Gulls that strike twice with wind, and Beacon Keepers that cast fire from range. The
  Beacon Keeper card is the coast's chase card, and the Wrecker Cutthroat, Bull Seal and Barnacle Crawler cards make the
  Wreckers set. Wreck Gulls, Rockpool Stars, Barnacle Crawlers and
  Tidewrack Lurkers make up the three waves at the wreckers' beacon. The coast's monsters also drop Brine Crystals
  and Seal Blubber, which Arrow Crafting turns into Crystal Arrows and Fire Arrows. Six uniques drop only from them: Cutthroat's Knife from the Wrecker Cutthroats, the Seal Hide Coat from the Bull
  Seals, Rockpool Sandals from the Rockpool Stars, the Barnacle Buckler from the Barnacle Crawlers, the
  Gull-Feather Cap from the Wreck Gulls and Beacon-Keeper's Rod from the
  Beacon Keepers.
- Four false beacons on the coast (#259, npc/custom/wreckers_coast.txt) burn until a player puts one out for 15 minutes
  ($@LightTill[], F_LightOut, F_Relight). WreckCoast's timer strengthens the wreckers around a burning one and blinds
  the ones around a dark one. A Sail in the Dark takes a ship past all four, hourly at :20 or from the Signal Lamp. With
  two of them out she pays Harbor Tokens, and otherwise she's lost, which is the only way the Keel Widow comes. The
  Lampwing flies between the beacons and lights them again, and comes when all four are dark, every 10 minutes at most,
  or 2 while somebody is on its quest. Oyelaran has The False Lights (93058 to 93060) and Four in the Dark (93062), and
  Nan What the Tide Leaves (93061).
- Smugglers' Cove (levels 66 to 69) has five monsters of its own, each with a card: Smuggler Lookouts that shoot from
  range and blind, Powder Imps that strike with fire and stun, Smugglers' Mines that sit still and go off when somebody comes close, Drowned
  Smugglers that curse and confuse, and Cargo Brutes that power up and stun. The Drowned Smuggler and Cargo Brute cards
  are the cove's chase cards. The Drowned Pirates drop a card of their own too, and the Drowned Pirate, Drowned Reader
  and Smuggler Lookout cards make the Smugglers' Run set. The cove's monsters also drop Blasting Powder and
  Lantern Soot, which Arrow Crafting turns into Stun Arrows and Arrows of Shadow. Four uniques drop only
  there: Lookout's Longbow from the Smuggler Lookouts, the Powder-Burnt Clip from the Powder Imps, Mine-Plate Boots from the Smugglers' Mines and the
  Drowned Smuggler's Saber from the Drowned Smugglers.
- The Cove is full of powder kegs (#259, npc/custom/cove.txt): monsters of their own that any hit lights, and which
  light the next ones and hurt both sides. SmugglersCove's timer runs them, the ones players carry from the racks
  (60713), the Imps that light them, the Brutes, the Drowned Smugglers and the mines, and the two bosses:
  Quartermaster Rusk, who rolls kegs, and Captain Saltbones, who was a mini-boss before and lights the hold. Jory and
  the bosses have The Buyer (93063), the end of The False Lights, and Brannock has Turncoat (93064), Powder Monkey
  (93065) and the Fused Keg (60714), which works all over Act 3. The Drowned Readers and Grotto Pikes moved to the
  Sunken Archive.
- The Shipgraveyard (levels 66 to 68, #262, npc/custom/shipgraveyard.txt) is eleven ships in a black bay, joined by planks. Its monsters
  come from its neighbors, cards and uniques included: Cove Otters, which pick up what lies around (the Otterskin Muffler),
  Bilge Squatters (the Clamshell Guard), Tidewrack Lurkers that poison from range (the Tidewrack Hood), Drift Krakens that curse
  and drain blood, and Brine Whelps. Kraken Ink becomes Immaterial Arrows and Pike Fangs Sharp
  Arrows.
- Five of the decks are loose wrecks. Twelve kills aboard ($@WreckKills[], F_WreckKill) send one down: for 20 seconds her
  crates and trunk are open ($@WreckDown[] is 1), what a player takes stays in @hold[] until they're off her (F_HoldOut), and
  then she's under for 3 minutes, with both ends of her plank disabled. Shipgraveyard's timer runs them, the Lurkers' hold
  and the Krakens' ink, and the Wreckmonger, whose ghost sells sea materials for a minute. Skipper Nance has What She
  Carried (93066) and makes the Haggler.
- The Drowned Isle (levels 67 to 71) has six monsters of its own, each with a card: Drowned Pilgrims that curse and
  strike with water, Hymnless Acolytes that silence and blind, Bonefins that strike twice and cause bleeding, Drowned
  Gunners that shoot from range with fire, Faithless Templars that stun and break armor, and Tyrant's Hounds that cast
  cold bolts. The Faithless Templar and Tyrant's Hound cards are the isle's chase cards, and the Drowned Pilgrim,
  Hymnless Acolyte and Drowned Gunner cards make the Drowned Order set. The isle's monsters also drop Blessed Salt,
  Rime Fur and Blotted Hymnals, which Arrow Crafting turns into Holy Arrows, Frozen Arrows and Silence Arrows. Five
  uniques drop only there: the Pilgrim's Sodden Robe from the Drowned Pilgrims, the Hymnless Censer from the Hymnless
  Acolytes, the Bonefin Katar from the Bonefins, the Drowned Gunner's Firelock from the Drowned Gunners and the
  Oathbreaker's Claymore from the Faithless Templars.
- Four cannons fire at the isle's road (#261, npc/custom/drowned_isle.txt) while a Gunner stands by them. $@GunState[] says
  who has one: Gunners, nobody, a player for a minute, or nobody for 5 minutes after that. Each has three fixed places,
  because players can't click the ground for a script. A player's shot is F_MobBlast (area_tools.txt), as the Cove's kegs
  are. DrownedIsle's timer runs them, the monsters and the Hymnbreaker. Teodor has The Road Home (93067), and Sister Maren
  makes the Hymnbreaker's mace.
- The Drowned Temple (levels 68 to 73) has nine monsters of its own, each with a card: Drowned Choristers that put
  their prey to sleep and strike with water, Bell-Bound Penitents that silence and curse, Ossuary Hoppers that stun and
  strike twice, Font Horrors that poison and cast cold bolts, Abyssal Deacons that cast soul strikes and blind,
  Reliquary Dolls that petrify and strike with shadow, Tidebound Knights that break armor and cause bleeding,
  Drowned Abbesses that drain blood and curse, and the Font Spawn. The Tidebound Knight and Drowned Abbess cards are the temple's chase
  cards, and the Drowned Chorister, Bell-Bound Penitent and Abyssal Deacon cards make the Temple Choir set. The
  temple's monsters also drop Reliquary Silver, Font Bile and Dirge Candles, which Arrow Crafting turns into Silver
  Arrows, Poison Arrows and Cursed Arrows. Two bosses respawn slowly: the Belfry Gremlin on F1 every 10 minutes and the Font
  Devourer on F2 every 15. Each has a card of its own, and drowned_temple.txt has what they do. Seven uniques drop only in the temple: the Chorister's Hymnbook from the Drowned Choristers, the
  Bell-Bound Rosary from the Bell-Bound Penitents, the Ossuary Sabatons from the Ossuary Hoppers, the Abyssal Stole
  from the Abyssal Deacons, the Reliquary Stiletto from the Reliquary Dolls, the Belfry Clapper from the Belfry
  Gremlin and the Font-Stone Buckler from the Font Devourer.
- Each of the temple's floors has its own trick (#261, npc/custom/drowned_temple.txt). F1's is the dirge: DrownedChoir's
  timer stands three lead singers up, makes the floor's monsters stronger while they sing (S_Louder), and gives whoever
  helped silence two of them a Clear Note. The Belfry Gremlin leads it from half HP. F2's is six fonts: DrownedFonts'
  timer heals the monsters around a foul one and the players around a clean one, and $@FontTill[] says until when each is
  clean. Foul ones also send out Font Spawn (31750), and all six feed the Font Devourer. Old Marit has Ring Them Again
  (93068), and Sister Maren has Still Waters (93069) and makes Holy Salt (60718). deploy/sprites/temple.py draws the
  fonts and the bells.
- The Tyrant's Throne (levels 71 to 76) has five monsters of its own, each with a card: Honor Guards that strike
  twice and stun, Coral Bulwarks that strike with water and brace against ranged attacks, Knights of the Deep that break
  armor and strike with shadow, Tide Elementals that cast Water Ball and Frost Diver, and the Tide Heralds. The Knights of the Deep and
  Tide Elementals spawn in smaller numbers and drop the throne's chase cards, and the Honor Guard, Coral Bulwark and
  Knight of the Deep cards make the Tyrant's Court set. Four uniques drop only in the throne room: the Riptide Katar
  from the Honor Guards, the Coral-Grown Plate from the Coral Bulwarks, the Deepsworn Broadsword from the Knights of
  the Deep and the Undertow Rod from the Tide Elementals. The katar is built for attack speed, HIT and Perfect Dodge
  rather than critical hits. The throne's monsters also drop Barnacled Plates and Abyssal Brine, which Arrow Crafting
  turns into 10 Oridecon Arrows and 25 Crystal Arrows.
- The Throne's trick is the tide (#261, npc/custom/tyrants_throne.txt): it rises from the throne in three rings by
  walking distance, slows players and takes their HP, and heals monsters. deploy/tide/build.py works the rings out from
  the map and writes them into throne_tide.txt, a digit for every four cells. The client can't draw water on a dry floor,
  so foam runs along its edge near each player. A Tide Herald's horn raises it by a ring, and while the Drowned Tyrant
  fights it's his. He has four stages, held at 70, 40 and 15% of his HP: a trident along a line, high tides that leave
  three stones dry, whirlpools, and a tide that stays. He comes every 20 to 30 minutes. Sister Maren has Above the Tide
  (93070) for the Tidewalker Boots (61698), which water doesn't slow anywhere in Act 3: F_WaterSlow
  (area_tools.txt) knows them.
- The Drowned God (93071 to 93075, #261) is the coast's story, with Sister Maren on all three maps: her part of each is in
  that map's script, and A3Done counts for whichever part is open. It ends at the empty camp in the throne's hall, whose letter has
  the last of the Open Ledger's seven seals, and with the Drowned Tyrant. She makes the Tidebound set (62071 to 62074) from
  what the four bosses of the isle, the temple and the throne always leave, and all four pieces halve how much water slows
  you. All seven seals (A3Seals) give the title Paper Trail and a line from the Black Broker in the Pale Crypt.
- Act 4 is the underworld, for levels 73 to 86. Once a character has beaten the Drowned Tyrant, the Caravan Masters also
  travel to Lanternhold, a town of the dead kept in their right minds by its lanterns, and the far end of the Rootdeep
  comes down into the Weeping Fields. The road runs from Gallows Heath through the Weeping Fields, where a ferryman of
  the dead crosses to the Nameless Shore, then up through the Ashen Cathedral into the Damned City and down to the Pale
  Throne, whose back door leads out to camp. The Burning Deep lies below the city's first floor. Its monsters mix
  official ones of the right level with scaled-up clones: gallows trees, headless knights, veiled mourners, ember
  skulls, fallen seraphs, pit imps, hellhounds and cinder fiends. The Lantern Warden's quests send players after its
  four bosses, each dropping a unique of its own: the Headless Rider for a unique, the Ash Bishop for a skill point, the
  Emberlord for a set item, and the Pale King.
- Act 4's side quests (npc/custom/act4_side.txt) follow Act 3's: rope, cloaks and dolls for the Gravedigger on
  Gallows Heath (potions and Yggdrasil Berries), Dullahan plate for the Bonesmith (gear with bonuses), a hunt of 18
  Brinewalkers and 16 Shore Ghouls for the Shore Warden (Shard Dust and shards), a lost boy's soul, found by
  following his crying to one of four faint lights in the Damned City and freed from his Soul Jailer (better gear), a
  daily bounty on five Act 4 elites from Lanternhold's Bounty Board, three waves and the Bellringer at a drowned bell
  on the Nameless Shore (Turmoil and Radiant Shards), four road lanterns relit with Burning Hearts (zeny and two
  Socket Shards) and three epitaphs that spell the Pale King's forgotten name, typed in at his tomb (a unique, once
  per account). The Lamplighter and the Bounty Board are in Lanternhold; every other giver stands by a waypoint on
  its own map.
- Gallows Heath (levels 73 to 77, npc/custom/gallows_heath.txt) tells of the city's headsman, who worked forty years, sent a
  bill, and was paid with his own axe. His head lies in the Great Barrow behind the Barrow King, who comes out for a
  knock. Whoever takes it runs 400 cells over the Hanging Road to the coffin on Execution Hill, past rooted Gallows
  Trees whose nooses pull and hold, with the Headless Rider behind them. He can't be hurt until the head is in
  the coffin. Then he fights in three stages: he charges on his horse, reaches for his head on foot and heals if
  nobody stops him, and at the end swings an axe that wakes the Hanged Men watching from the edge of the hill. Every
  monster shows its big blow before it lands. Sexton Mabry's quest, The Headsman's Due, has five parts: five dug-up
  graves, a robber to follow unheard, a contract signed by B., the run and the Rider. He also wants three Lantern Lads
  herded into the chapel (a title), Widow Hatchell wants her husband cut down (an accessory that nooses don't catch), and
  Lark wants five grave goods buried where they belong (a mace). The King always leaves a Barrow Crown Fragment and the
  Rider a Headsman's Axe Head, from which Mabry makes the Headsman set, the Barrow Circlet and the axe Severance.
  Every elite of Act 4's maps but the Soulfall ones is Gravebound (npc/custom/act4_elites.txt): nothing within 5 cells of it dies
  before it does.
- The heath has monsters of its own beside its Gallows Trees and Headless Knights, each with a card: Grave Robbers that
  poison and stun, Hanged Men that curse and drain blood, and Lantern Lads that strike with fire and shadow. The Gallows
  Trees curse, and the Headless Knights stun and strike with shadow. The Gallows Tree, Headless Knight and Moor Butcher
  cards make the Gallows set. The heath's monsters also drop Hallowed Earth and Lantern Wicks, which Arrow Crafting turns
  into 12 Holy Arrows and 35 Fire Arrows. The Barrow King and the Headless Rider each have a card of their own. Five
  uniques drop only there: Grave Robber's Gloves from the Grave Robbers, the Hanged Man's Shoes from the Hanged Men, the
  Wickstaff from the Lantern Lads, the Gibbet-Wood Guard from the Gallows Trees and the Barrow King's Greatsword from the
  Barrow King.
- Cauldron Moor (levels 74 to 77, npc/custom/cauldron_moor.txt), off the heath's northwest corner, is where a coven
  brews for B.'s client on the Pale Throne. Its three pots brew for 5 minutes and boil for 3, and while one boils every
  monster on the map is faster, takes 30% less damage or mends. Players tip a pot over in 3 seconds, and a boiling one
  leaves a puddle that does the same for them. Four of its monsters came from the heath: Moor Butchers that strike twice
  and make wounds bleed, Coven Witches that throw brew from afar, Moor Nightmares that gallop through people, and Fen
  Shrouds that curse whoever stays near them. Wicker Effigies are its own. Fire makes one burn, run at somebody and go
  off, which hurts players, monsters and the next Effigy, and tips a pot. Grandam Sourdock, every 10 minutes, walks to a
  pot on the boil and drinks from it, and her ladle sticks if somebody tips it first. Yarrow, whose contract keeps her
  on the moor as long as there's a pot on the boil, wants her herbs back and then all three pots over within 2 minutes.
  The moor's monsters drop Cleaver Shards, which Arrow Crafting turns into 25 Steel Arrows, and three uniques drop only
  there: the Moor Butcher's Cleaver, the Shroud of the Hanged from the Fen Shrouds and Sourdock's Ladle, which stirs up
  one of the three brews at random once a minute.
- Act 4's monsters show their big blow before it lands from the heath to the Nameless Shore. Each is a row in
  npc/custom/act4_blows.txt, and a map's script calls F_Blow for the monsters near a player.
- The Weeping Fields (levels 75 to 78, npc/custom/weeping_fields.txt) are where everybody hanged on the heath is buried.
  Veiled Mourners walk the whole map and harm nobody, but every 20 seconds one near a player keens, and everybody within
  6 cells has one more Sorrow, up to 5: 4% slower and 3% less ATK and MATK each, for a minute. Whoever brings down a
  Weeping Widow with Sorrow on them has it back as Catharsis, 5% more damage each for 30 seconds. Letting go of 5 at
  once opens the causeway to the pool's island for good (A4Causeway). Mire Pilgrims walk everywhere,
  Weeping Widows stand in the Grave Field in the north, rooted Grief Willows along the Willow Walk in the west,
  and River Wraiths on the south bank. The pilgrims and the wraiths can't be fully dodged. Each has a card, and the Veiled Mourner, Weeping Widow and Grief Willow cards make
  the Mourning set.
- The Barghest has the Black Lane, in the fields' east: a shadow that howls three times and gives Sorrow each time before
  it's there, unless somebody with Catharsis walks in on it, and three of it at half its HP. The Will-o'-the-Mire wakes
  when somebody reaches for the lantern on the island. It lures people into the pool, calls mourners and a widow out of
  it, and then the island goes under from its edge inward. They rest for 10 and 20 minutes, and 10 Black Crepe in the
  Kennel or 15 River Mist at the lantern wake them at once.
- Keeper Isaura's The Unburied, in five parts, follows B. from the heath: four clerks of the King's counting house, hanged
  for what they couldn't have done, a dog that took the fourth one's body, and the light that has it. He had written down
  what the King owes, and the King had signed it. B. has the half that says how much. Isaura also wants three Gravebound
  elites that don't go alone (a title), Corran twelve willow branches cut quickly (an accessory that holds monsters), and
  Hester her letter read in four places (a garment for when its wearer is badly hurt). Isaura makes the Mourner set, the
  Black Dog Cloak and the Mire-Light Lantern from what the two bosses always leave.
- The fields' monsters also drop Black Crepe and River Mist, which Arrow Crafting turns into 30 Arrows of Shadow and 25
  Immaterial Arrows. Six uniques drop only there: the Widow's Mourning Veil from the Weeping Widows, the Riverbed
  Pendant from the River Wraiths, the Willow-Bark Mail from the Grief Willows, the Pilgrim's Morning Star from the Mire
  Pilgrims, the Barghest Fang from the Barghest and the Mirelight Bow from the Will-o'-the-Mire.
- The Nameless Shore (levels 77 to 80, npc/custom/nameless_shore.txt) is where the sea leaves everybody who drowned
  without a grave. All of its monsters are called Nameless Dead and take 15% less damage, until the account has five
  pieces of their epitaph (one in 20 kills, and the 25th in a row for sure) and Namekeeper Ottilie reads them. From then
  on the whole account sees their name (mobalias) and does 5% more damage to them there, and all five names add 3% to the
  shore's drops. Elites keep their name: they still know it. Brinewalkers and Shore Ghouls are everywhere, Shellback
  Crawlers in the southern coves, Salt Wights on the pans in the east and Wailing Wives in the old chapel yard in the
  west. Each has a card, and the Brinewalker, Shore Ghoul and Wailing Wife cards make the Shore set.
- Inkmaw is rooted in the ink cove. Each of its four arms that's down makes it easier to hurt, it inks everything in
  front of it, and at half its HP it goes under, grabs from below and comes up elsewhere with its arms grown back. Bosun
  Crake comes to his ship's bell, on the wreck's deck: he hooks people to him, whistles for his crew, and then the deck
  lurches and only the masts are safe. He rests for 20 minutes, and 15 Grave Rime call him at once.
- Ottilie's Names for the Nameless, in five parts, follows B. from the Weeping Fields: the four men who worked for him on
  the heath and the moor came on the Bosun's ship with him, and only he walked up the beach. Players tell them apart by
  their hands under twelve sheets, take the strongbox's key from Inkmaw, get the manifest past three Deckhands who only
  see what's in front of them, and account for the Bosun. B. went ashore at the cathedral's steps, to collect something.
  Ottilie also wants five Gravebound elites put down with Holy or Fire (a title), Gravedigger Orla three of the dead
  carried to her yard (an accessory that learns from each kill), and Old Ned his son walked home (a garment that nets
  monsters). Orla makes the Shoreline set, the Inkstained Dagger and Crake's Boathook from what the two bosses always
  leave.
- The shore's monsters also drop Sea Glass and Grave Rime, which Arrow Crafting turns into 30 Crystal Arrows and 25
  Frozen Arrows. Seven uniques drop only there: the Drowned Man's Boots from the Brinewalkers, Ghoul's Talons from the
  Shore Ghouls, the Keening Rod from the Wailing Wives, the Crawler's Carapace from the Shellback Crawlers, the
  Salt-Crusted Cloak from the Salt Wights, the Inkwake Bow from Inkmaw and the Bosun's Cutlass from Bosun Crake. The
  Keening Rod and the Inkwake Bow are for casters and archers who would rather stay alive: they give up damage bonuses
  for Max HP and resistances.
- Drowner's Ford (levels 77 to 80, npc/custom/drowners_ford.txt) lies between the fields and the shore, where the river is
  cut into islands by channels too deep to stand in. A ferry post takes a player across at once for a Ferry Obol, which
  every monster there drops. Gravel bars are the long way around, and swimming means half the speed and 12% of Max HP a
  second. Only a ferry post gets to the sandbar with the Alms Box. Mudlarks (Bolts: Loot in mob_db.yml) never start a fight: they
  pick up etc items a shop buys, run for the nearest burrow (mobhole) and are gone with them, or drop them when killed.
  Tide Revenants are everywhere too, Ferryman's Shades along the channels, Bell Sirens in the Bell Pool, and the Ladies of
  Sorrows look outward at the Willow Bend and curse whoever attacks them from behind. Those four came from the
  fields and the shore, with their cards and the Sorrowing Stiletto.
- The Toll-Keeper, every 10 minutes, holds his hand out every 20 seconds and takes every Obol on whoever is within reach.
  Each makes him hit 3% harder and take 1% less damage, up to 30, and he drops twice what he was paid. Whoever has none is
  hit and shoved away. 15 Obols call him at once, and only he drops The First Obol, which buys its wearer's HP back with
  Obols and lets them swim. Imke Teale, on the Middle Island, needs 20 Obols to take her husband's name to Ottilie, and
  then her locket back from a Mudlark. She saw B. come through with a hatbox, and the four men who were waiting for him.
- The Ashen Cathedral (levels 78 to 83, npc/custom/ashen_cathedral.txt) is a church (F1) and the crypt under it (F2). On F1,
  five hallowed circles hurt the dead and feed the fire: undead and ghosts take 30% more damage in one, by their element,
  and fire monsters have 20% more ATK. Charred Monks and Flagellants are everywhere, and a Flagellant whips itself to up
  to 30% more ATK. Cinder Nuns are in the nave, Ember Skulls in the Bell Corridor, and the Ashen Saints in their cells
  are statues until somebody comes near, and take 50% more damage while they crack. In the crypt, whatever falls leaves a
  body for 15 seconds, unless fire or something holy killed it. Ash Necromancers in the north chapels raise bodies as Ash
  Thralls, and a click burns one first. Soot Gargoyles and Relic Keepers are everywhere, and Censer Bearers in the south
  chapels. Each has a card, and the Charred Monk, Cinder Nun and Flagellant cards make the Cathedral set.
- The Pyre Abbot (10 minutes) burns a line across his chapel and goes back to his own circle below half his HP. The
  Bellwarden (15 minutes) tolls every 15 seconds and raises every body near him. The Ash Bishop (20 minutes, level 83)
  preaches, holds communion and lights the altar. Each always leaves a piece, and Sister Ilse makes the Rosary of
  Cinders, Bellbreaker, the Burnt Miter and the Ashen Vestment set from them. Her quest, The Burning Faith, tells what B.
  came for: the Nail that made the first king's crown stay on. A quest's boss can be called for free next to his place.
  The cathedral's monsters also drop Votive Ash, Scourge Barbs and Bell Bronze, which Arrow Crafting turns into 15 Holy
  Arrows, 30 Sharp Arrows and 25 Stun Arrows. Seven uniques drop only there: the Cinderfist Wraps from the Charred
  Monks, the Ashen Psalter from the Cinder Nuns, the Penitent's Hair Shirt from the Flagellants, the Sootwing Cloak from
  the Soot Gargoyles, the Reliquary Shield from the Relic Keepers, the Pyre Abbot's Vestment from the Pyre Abbot and the
  Bellwarden's Maul from the Bellwarden.
- The Damned City (levels 80 to 85) has a rule for each floor. At the Gate (F1, npc/custom/damned_gate.txt), the Iron
  Turnkey sounds his horn every 3 minutes, and seven portcullises cut the floor into five sections for 45 seconds, with
  a pack of three Gate Hounds for every section somebody is in. Each section but his lodge has a chain that raises its
  own. Fallen Seraphs and Pit Imps are everywhere, Damned Sellswords in the barracks and packs of Gate Hounds in the
  kennels.
- In the Court (F2, damned_court.txt) everybody wears a mask, and every 2 minutes the whole floor changes it, and its
  element with it: Dark, Ghost, Fire and Water, in turn. Masked Courtiers and Hell's Jesters are everywhere. The Jesters
  trade places with somebody else when their big blow lands, Blood Countesses drink from whoever they reach, and Sin-Eaters take
  one blessing with every big blow. Fennick the fiddler goes on to the next dance at once if somebody asks.
- In the Pit (F3, damned_pit.txt) an Ash Duelist who gets to a player has a duel with them, in a ring of fires: nobody
  else can touch either of them. A win is one Renown, which gives 4% more damage and Max HP for 3 minutes, up to five.
  Crowd Shades come to watch, and each that cheers makes the duelist hit 3% harder. Chained Beasts are in the pens, and
  Hell Wardens in the gallery.
- The Iron Turnkey (10 minutes) locks his lodge when a fight starts, and whistles at half his HP for 6 hounds from the
  kennels, one fewer for each killed in the last 5 minutes. The Painted Duchess (10 minutes) changes her face three times, and her element with it, and
  twirls with every Masked Courtier nearby. The Pit Champion (20 minutes, level 85) waits in his ring until somebody
  with 3 Renown strikes the gong. He leaps at players, and lets the crowd in below 60% of his HP and the beasts below
  30%. Each always leaves a piece, and Ysolde the Unbeaten makes the Ring of Every Key, the Masquerade Mask, the
  Champion's Greatsword and the Damned Regalia set from them. Sister Ilse's quest, The Descent, follows B. down: he came
  as an heir, to look over the property, and the King's own court bowed to him. A quest's boss can be called for free
  next to his place.
- All of the city's monsters have cards, and the Fallen Seraph, Pit Imp and Damned Sellsword cards make the Damned set.
  They also drop Sellsword Rivets, Hexed Soulstones and Hellfire Fangs, which Arrow Crafting turns into 12 Oridecon
  Arrows, 30 Cursed Arrows and 20 Rusty Arrows. Seven uniques drop only there: the Sellsword's Greatblade from the
  Damned Sellswords, the Gatechain Collar from the Gate Hounds, the Jester's Cap from the Hell's Jesters, the Ash
  Duelist's Dirk from the Ash Duelists, the Turnkey's Gauntlets from the Iron Turnkey, the Duchess's Painted Wand from
  the Painted Duchess and the Executioner's Axe from the Pit Champion.
- The Burning Deep (levels 79 to 84) is a mine with a forge under it. In the mine (F1, npc/custom/burning_mine.txt) four
  loaded ore carts go around a ring of rails all day. They hit for 15% of Max HP and throw whoever is in the way aside,
  and three hits tip one over at any level. Empty ones take passengers from stop to stop, past the Hellhounds.
  Hellhounds smell a player around a corner. Hellfire Mules are everywhere too, Forge Bulls at the coal face and the
  sidings, and Kiln Knights, who throw slag, at the kilns.
- In the forge (F2, burning_forge.txt) Magma Sprites drift together, and three that touch fuse into a Molten Mass, which
  burns whoever is near it and breaks up into three sprites again. Cinder Fiends are everywhere, Slag Constructs, who
  are Earth, on the casting floor, and Ashbound Ronin in two halls in the east.
- The Slagforged Colossus (10 minutes) slams the ground in his pit, and throws rails below half his HP. A bell sends a
  loaded cart down to him, for 5% of his HP if he's fighting. The Slag Wyrm (15 minutes) dives into the slag heap and
  comes up under somebody, with three sprites. Her shell cracks at half her HP. The Emberlord (20 minutes, level 84)
  blows sprites out of the fire below 60% of his HP, and a Mass that gets to him heals him. Below 30% he forges a blade,
  which one hit with Water stops. Each always leaves a piece, and Bram, the apprentice, makes the Colossus Gauntlets,
  the Wyrmscale Mantle, the Emberforged Hammer and the Smith's Regalia set from them and from the ore off the carts.
- Sister Ilse's quest there, The Crown's Forging, tells what B. had made: the first king's crown and the nail that held
  it on, melted down into a new one. Around the inside it says HEIR TO ALL OF IT, and it fits nobody. A quest's boss can
  be called for free next to his or her place.
- Every monster in the Deep strikes with fire and has a card. The Hellhound, Cinder Fiend and Ember Skull cards make the
  Brimstone set; the Ember Skulls are in the Ashen Cathedral. The Deep's monsters also drop Molten Nails, Slag Ingots
  and Magma Sparks, which Arrow Crafting turns into 40 Fire Arrows, 30 Steel Arrows and 30 Stun Arrows. Six uniques drop
  only there: the Hellfire Horseshoes from the Hellfire Mules, the Bullhorn Lance from the Forge Bulls, the Slagplate
  Hauberk from the Slag Constructs, the Magmaheart Wand from the Magma Sprites, the Slagforged Bulwark from the
  Slagforged Colossus and the Serpentfire Bow from the Slag Wyrm.
- The Pale Throne (levels 84 to 87, npc/custom/pale_throne.txt) is the court at the bottom of the Damned City, and the
  end of Act 4. Its rule is the call to kneel: as long as the Pale Chamberlain is up, the whole court bows every 2
  minutes, and can't do anything for 4 seconds. A player who sits down meanwhile is safe. One who doesn't is lashed
  for 20% of Max HP and gets Defiance, 6% more damage for 150 seconds, up to five times. A bell in the cloister has
  the call made at once.
- Keening Dowagers, in the cloister, keen 6 seconds after they notice somebody and bring Pallid Shades, which are
  everywhere like the Throne Guards. Knights of the Pale ride the galleries, and the Despairs, who drop the map's
  chase card, are in the throne hall.
- The Pale Chamberlain (15 minutes) makes calls of his own in a fight, and two Knights join him at half his HP. The
  Pale King (30 minutes, level 87) can't be hurt while his Chamberlain lives. He judges from his throne, comes down
  and has players kneel, calls his court, and below 15% takes the color out of the hall: everybody loses Max HP until
  he falls, and after 90 seconds he has it for himself. Each always leaves a piece, and Sister Ilse makes the Staff of
  Office, the Pale King's Scepter and the Court Mourning set from them and from the court's materials.
- Sister Ilse's last quest in the act, The Pale Crown (pale_court.txt), ends with B. behind the throne, in an instance
  (The Bearer, the_bearer.txt). "B." stands for bearer: he's whoever holds the paper. He puts the crown on, inherits
  what the court owes, and fights with what he bought from four of the act's fallen. The crown cracks, and he gets
  away. The quest's fourth part lets the player choose one of three uniques (F_QuestChoice in acts.txt), and its fifth
  pays the headsman.
- The court's monsters also drop Widow's Lace, Pale Crests and Grief Motes, which Arrow Crafting turns into 35 Arrows
  of Shadow, 30 Silver Arrows and 30 Immaterial Arrows. Four uniques drop only there: the Matron's Jet Brooch from the
  Keening Dowagers, the Throne Guard's Saber from the Throne Guards, the Griefwoven Mantle from the Pallid Shades and
  the Chamberlain's Katar from the Pale Chamberlain. The Keening Dowager, Throne Guard and Pallid Shade cards make the
  Pale Court set.
- Act 5 is the climb to the gods, for levels 87 to 99. Once a character has beaten the Pale King, the Caravan Masters
  also travel to Skyreach, a mountain town at the foot of the climb. The road runs from Windscar Heights over
  Cloudbreak Ridge, up through the ice caves of Rimeholt to the Allfather's Temple, then across the Einherjar Forge,
  where the Valkyrie Queen remakes the living into her warriors, to the Hall of the Slain, whose back door leads out
  to camp. The Wyrm's Roost lies below the ridge. Few official monsters reach these levels, so all of the act's
  monsters are scaled-up clones: storm harpies, thundergoats, frost trolls, rime giants, drakes and wyrms, valkyrie
  sentinels and the Einherjar, heroes remade in the forge. The Skyward Seer's quests send players after its four
  bosses, each dropping a unique of its own: Stormwing for a unique, Rimefang for a skill point, the Elder Wyrm for a
  set item, and the Valkyrie Queen.
- Act 5's side quests (npc/custom/act5_side.txt) follow Act 4's: glacial hearts, ice and dragon scales for the Rimesmith
  (gear with bonuses), four rune stones on Rimeholt's third floor touched in the order of an old verse to wake the Rune
  Warden (better gear), a daily bounty on five Act 5 elites from Skyreach's Bounty Board, three waves and the Sky Wolf
  at a signal fire on the ridge (Corruption, Turmoil and Radiant Shards), four valkyrie feathers in the Wyrm's Roost,
  Rimeholt and the Allfather's Temple (zeny, Socket Shards and a Corruption Shard) and three rune tablets in the temple
  whose story answers the questions of the Allfather's Hoard in the Hall of the Slain (a unique, once per account). The
  Featherwright and the Bounty Board are in Skyreach; every other giver stands by a waypoint on its own map.
- Windscar Heights (levels 87 to 89, npc/custom/windscar.txt, #346) has three thunderclouds that go round the islands.
  Under one, every monster is faster and hits 15% harder, and a player picks up Static (src/map/storm.hpp), up to five:
  the next hit deals 20% more for each and, with all five, jumps to 4 more monsters. Lightning strikes somebody or
  something under each cloud every 6 seconds, after 2 seconds of sparks. Static adds damage of no element, and more than
  the 8% Wind damage a charge was first meant to, because nearly everything here is Wind.
- Storm Harpies and Thundergoats are all over the Heights, Gale Spirits on the crags in the east, and Lodestone Golems
  on the south island. The goats graze until somebody stands in front of them, and the spirits follow the clouds. The
  Thunderhead Owl (10 minutes), a mini-boss on top of the crags, has a cloud of its own, dives at players and claps
  lightning down on three places at once. It always leaves a piece that Skywarden Orla makes a bow of. Her story, Above
  the Storm (windscar_people.txt), starts the act's own: the clouds wait for Stormwing, who hasn't left the ridge in a
  month.
- Act 5's elites are Stormborn (act5_elites.txt), on every map that has been rebuilt: each quarter of its HP charges one
  up, and 2 seconds later it lets go of it all around itself.
- Cloudbreak Ridge (88 to 90, npc/custom/cloudbreak.txt, #347) has a tide of cloud: every five minutes it comes up over
  the inner ledges, the long bridges and the Needle for a minute and a half. Somebody in it is 15% slower, and no
  monster but a boss sees them from farther than 2 cells, until they hit something (SC_FOGGED, src/map/fog.hpp). Cloud
  Rays go under in it and sting from below, and it leaves Cloudpearls behind, which Hale works. Whoever needs the cloud
  for a quest rings a Fog Bell. Cliffhoofs and Thunderbeaks are all over the Ridge, Storm Eyes, the only ones who shoot,
  in the stones of the north, and the rays on the ledges.
- The Squall Strider (12 minutes) runs around the Ridge's southwest terrace and leaves puddles that crackle, and doesn't
  fight until somebody hits it. Stormwing (20 minutes) has feathers, talons and wings to step away from, and at half her
  HP brings the cloud up into her nest. Her story, The Shed Feather (cloudbreak_people.txt), says what the cloud is: her
  breath. Something with four claws and green and gold scales has thrown her out of the Roost below the ridge. She's
  beaten but never dead, which is why the cloud keeps coming and why she's back in her nest.
- The Storm Harpy, Thundergoat and Gale Spirit cards make the Windscar set. The Harpy, Goat and Breeze cards these
  monsters dropped before still drop in the rifts. The Ridge's own monsters also drop Stormquills, Cliffstone Chips and
  Stormglass Lenses, which Arrow Crafting turns into 25 Arrows of Wind, 35 Stone Arrows and 15 Oridecon Arrows.
- Eight uniques drop only on these two maps: the Harpy-Feather Hood from the Storm Harpies, the Ramhorn Knuckles from
  the Thundergoats, the Lodestone Maul from the Lodestone Golems, the Cliffhoof Sandals from the Cliffhoofs, the
  Thunderbeak Fiddle from the Thunderbeaks, the Stingtail from the Cloud Rays, the Thunderhead Monocle from the
  Thunderhead Owl and the Squallcleaver from the Squall Strider.
- Rimeholt (levels 89 to 93, npc/custom/rimeholt.txt, #349) is a giants' house in which the cold is the enemy. Everybody
  has 100 Warmth (F_Cold in warmth.txt) and loses a point every two seconds, three times as fast in open water, in the
  Prowler's blizzard and in the Great Hall while Rimefang fights. At 30 they're Chilled (SC_CHILLED), and at 0 they
  freeze for a moment every 8 seconds. 35 cold braziers stand on the three floors, and a 36th, Brannoc's, always burns.
  A Fire hit lights one for four minutes, and so does Troll Tallow. Within 6 cells of a fire Warmth comes back and
  monsters do 10% less damage (SC_WARMED). A cold brazier is a monster that never breaks, so that any Fire attack works
  on it, and the script asks for the element of the last hit.
- Frost Trolls are all over the first floor, Rime Mammoths over the second and Rime Giants over the third. Frost Hags
  are the only ones who shoot on the first floor, Snow Maidens on the third, and nobody does on the second. Rime Shards,
  Hoarfrost Wraiths and, in the snow of the second floor, Permafrost Beetles have places of their own. The elites are
  Stormborn, as on the maps above.
- Each floor has its own twist. On the first the hags look out of four mirrors, one after another. On the frozen lake of
  the second, black ice breaks under the third mammoth or one blow of a giant, and it never traps anybody: the cells
  stay walkable. On the third the wraiths put the fires out.
- The Frostvein Mineral (10 minutes) closes itself in at half its HP until the brazier next to it burns. The Rimemane
  Prowler (12 minutes) roars the warmth out of everybody and then has a blizzard around it. The Fimbul Shade (15
  minutes) puts out the fires and splits into three, of which only the real one leaves frost on the floor. Rimefang (20
  minutes) howls at everybody who isn't next to a fire and puts out the hall's four at half his HP, and each one that's
  lit again makes him stagger.
- The Cold Beneath (rimeholt_people.txt) says where the cold comes from that reached the Elder Wyrm: what was left over
  of it when the world was made was put into a wolf, and he was chained in the Great Hall. The chain is cut in one
  stroke, with gold on the edge. Only Valkyries do that, so the story goes on in the Allfather's Temple.
- The Frost Troll, Hoarfrost Wraith and Rime Giant cards make the Rimebound set. The Snowier, Gazeti and Ice Titan cards
  these monsters dropped before still drop in the rifts. Rimeholt's own monsters also drop Rime Splinters, Winter Tears
  and Tusk Slivers, which Arrow Crafting turns into 35 Crystal Arrows, 30 Frozen Arrows and 35 Sharp Arrows.
- Eleven uniques drop only there: the Troll-Knuckle Chain from the Frost Trolls, the Hagthorn Staff from the Frost Hags,
  the First Splinter from the Rime Shards, the Hoarfrost Shroud from the Hoarfrost Wraiths, the Tuskbreaker Trident from
  the Rime Mammoths, the Rimehide Coat from the Rime Giants, the Permafrost Shell from the Permafrost Beetles, the Lute
  of the Long Dark from the Snow Maidens, the Frostvein Earring from the Frostvein Mineral, the Rimemane Jamadhar from
  the Rimemane Prowler and the Fimbulwinter Circlet from the Fimbul Shade.
- Wyrm's Roost (levels 91 to 95, npc/custom/roost.txt, #348) is the nests upstairs and the hoard below. Twelve clutches
  of eggs lie on the first floor, and one that's hit, or has something die next to it, hatches. Eggthief Skulks carry
  eggs off to their tunnels, and one that's caught drops a Stolen Egg. With Veyra's Scent Pouch no wyrm but a boss
  notices a player for a minute, until they hit something (SC_SCENTED, src/map/fog.hpp). On the second floor each
  handful from a heap of gold is a point of Greed, up to ten: monsters drop 3% more for that player and hit them 3%
  harder (SC_GREED), and Goldscale Drakes, Coinswarms and the Elder Wyrm go for whoever has the most. Latch's Strongbox
  turns it into Hoard Coins, with five more for ten at once, and somebody who dies has five minutes to get theirs back.
- Roost Drakes and Roost Wyrmlings are all over the first floor, Goldscale Drakes all over the second. Venom Wyrms, the
  only ones who shoot, live at the pools on both, Skulks at the tunnels, Roost Tyrants in the middle of the second
  floor, and Gilded Coinswarms lie between the heaps. The elites are Stormborn, as on the maps above.
- The Greenscale Clutchkeeper (10 minutes) coils, calls hatchlings and at half her HP lies down around a cold egg. The
  Thrice-Crowned Wyrm (15 minutes) has a crown each for fire, frost and storm. The one that glows attacks, and the one
  that glows at two thirds and at one third of its HP breaks. The Elder Wyrm (20 minutes) goes under the gold at half
  his HP and takes the light away at a quarter.
- Scales in the Nest (roost_people.txt) says who threw Stormwing out: the wyrms always lived on the gold, which kept
  warm, but this year it went cold, and they brought their eggs up to where she used to sleep. The cold comes through
  the back wall, and that wall is Rimeholt's.
- The Roost Drake, Venom Wyrm and Roost Wyrmling cards make the Roostbound set. The Ferus and Acidus cards these
  monsters dropped before still drop in the rifts. The Roost's own monsters also drop Hatchling Teeth, Goldscale Pearls
  and Tyrant Scales, which Arrow Crafting turns into 35 Steel Arrows, 20 Holy Arrows and 20 Oridecon Arrows.
- Nine uniques drop only there: the Drakeflame Greatsword from the Roost Drakes, the Venomscale Bow from the Venom
  Wyrms, the Hatchling-Tooth Dirk from the Roost Wyrmlings, The Late Visitor from the Skulks, the Goldscale Buckler from
  the Goldscale Drakes, Tyrant's Claw from the Roost Tyrants, the Ledger of the Hoard from the Coinswarms, the
  Broodmother's Mantle from the Clutchkeeper and the Thrice-Crowned Sallet from the Thrice-Crowned Wyrm.
- The Allfather's Temple (levels 92 to 96, npc/custom/temple.txt, #350) belongs to people who don't stop. Every kill
  within ten seconds of the last gives a Valor (F_Valor in valor.txt), up to ten, and each is 2% more damage (SC_VALOR).
  With ten a player is Chosen for 20 seconds (SC_CHOSEN): 15% more damage, nothing takes their Valor, and everything
  within ten cells comes for them. It leaves a Valor Token, and three of those are a mug of Einherjar Mead, worth five
  Valor.
- Each floor has something against it. On the first the Memory Ravens take a Valor with every dive and fly off once
  they're hurt. On the second the Temple Heralds' horns end it for everybody within nine cells, unless somebody hits
  them in the two seconds before. On the third the Eye's light goes around the high seat, and whoever it finds has every
  Storm Spirit and Sentinel after them. The Shieldmaidens of the first two floors take less behind their shields, and
  more for three seconds after a rush.
- The three rings around the high seat have a gate of light each. A gate pushes everybody back who comes from outside,
  and lets them in once somebody who's Chosen has opened it for five minutes. It never holds anybody inside.
- The Valhall Warden (10 minutes) seals himself in at half his HP and calls Thralls, until somebody Chosen walks up to
  him. The Fallen Valkyrie (15 minutes) carves a death rune over a player at half hers, and three kills in 12 seconds
  take it away. The Hlidskjalf Watcher (15 minutes) goes from place to place between the rings from half its HP on.
- The Allfather's Silence (temple_people.txt) says who cut Rimefang's chain: Sigrun, on an order that came on a slip of
  paper. Nobody has sat in the high seat for years, and there are a bird's prints in the dust. The Valkyrie Queen gets
  slips of paper, too. Whoever wrote them is for The Vacancy to tell (#312). Whether the Fallen Valkyrie lives
  (A5Sister) is for the next part, in the Einherjar Forge.
- The Thrall, Shieldmaiden and Storm Spirit cards make the Allfather's Guard set. The Frus, Skogul and Skeggiold cards
  these monsters dropped before still drop in the rifts. The Temple's own monsters also drop Runeblade Shards, Herald's
  Plumes and Greedwolf Fangs, which Arrow Crafting turns into 25 Silence Arrows, 25 Flash Arrows and 35 Cursed Arrows.
  Thralls also drop Immortal Hearts, for the Acid Bottles of high-level Alchemists, who no longer have to go back to Act
  2's crypt for them.
- Eleven uniques drop only there: the Thrall's Iron Collar from the Einherjar Thralls, the Shieldmaiden's Rim from the
  Shieldmaidens, the Runeblade Edge from the Runeblades, Memory's Own Hat from the Memory Ravens, the Stormwoven Robe
  from the Storm Spirits, the Herald's Plumed Helm from the Temple Heralds, the Sentinel's Long Watch from the Valkyrie
  Sentinels, Geri's Share from the Greedwolves, the Valhall Gauntlets from the Valhall Warden, the Fallen Valkyrie's
  Lance from the Fallen Valkyrie and the Hlidskjalf Raven Cape from the Hlidskjalf Watcher.
- In the Einherjar Forge (levels 95 to 98, npc/custom/einherjar.txt, #351) nobody stays down. When somebody falls, a
  free Smith within 12 cells goes to get them, drags them to the closest anvil and hammers five times, and what gets up
  is Reforged: 30% more HP and damage, and always a Tempered Ingot. Killing the Smith or hitting the anvil stops it.
  There are 12 Reforged at once at most, and nobody's reforged twice, so it can't be farmed without an end.
- Nine anvils stand in the Forge. At one that nobody's using a Forge Slag puts an edge on a player's weapon: 5% more
  damage for five minutes (SC_TEMPERED), or 15 with the full Einherjar set.
- Sorceresses draw a circle that makes toads of everybody in it, hers and the players', and Priestesses give their own
  back a quarter of their HP unless somebody hits them first. Every type shows its big blow before it lands
  (act4_blows.txt), and the walls of skills that they had before are gone.
- The Einherjar Warlord (10 minutes) keeps the biggest anvil. He sends ranks through three of his hall's four lanes, and
  at half his HP he hammers himself back together unless he's hurt or the anvil is struck in time. Hitting it also calls
  him for the quest.
- The Hall of the Slain (level 99, npc/custom/hall_of_the_slain.txt) has one rule: one at a time. Ten Knights along the
  carpet fight alone for as long as nobody hits a second one, and while one stands, nothing reaches the Valkyrie Queen.
  Sentinels are on the porches and on the upper terrace.
- The Valkyrie Queen (20 minutes, 1,200,000 HP) is the sum of her mountain in four parts, and no hit takes her past the
  next: the temple's Valor, the Heights' storm and Static, Rimeholt's cold and its fires, and at last she chooses. A
  Queen called for Worthy of the Hall alone gives nothing, so that the quest can be tried as often as somebody likes.
- The Chooser of the Slain (einherjar_people.txt) ends the mountain's story. The Queen had it in writing, and her last
  slip says "More." Who wrote it is still for The Vacancy to tell (#312). Sigrun either keeps the Hall and asks people
  what they'd like, or nobody sits in the chair again (A5Throne), and the first embers fall on the Greenwood at the end
  of it. The story gives one of three uniques, one that depends on the choice, 1,500 Legacy XP and the title Einherjar.
- Each of the six Einherjar drops a card of its own in place of the official one (Seyren, Eremes, Howard, Margaretha,
  Cecil and Kathryne still drop theirs in the Biolab rift), and the Sorceress's is the Forge's chase card. The Knight,
  Assassin and Smith cards make the Forgeborn set. The Valkyrie Queen has a card now, too. The Einherjar also drop Forge
  Heartcoals, Venom Pouches and Fallen Memories, which Arrow Crafting turns into 45 Fire Arrows, 20 Poison Arrows and 35
  Immaterial Arrows. The Valkyrie Queen's Brand, a unique, raises up to three Einherjar Knights.
- Eight uniques drop only there: the Slagthrower from the Knights, the Einherjar Shadowfang from the Assassins, the
  Heartcoal Maul from the Smiths, the Einherjar Arbalest from the Archers, the Priestess's Vigil Robe from the
  Priestesses, Mind the Circle from the Sorceresses, the Warlord's Claymore from the Einherjar Warlord and the Valkyrie
  Queen's Brand from the Valkyrie Queen.

## Events

- Christmas runs through December for levels 40 to 50, made for a pair. An Event Courier in every camp rides to Lutie in
  any month, where Santa Claus gives four quests in December: the Present Thieves in the snowfield, the Jacks-in-the-Box
  of the Toy Factory, the Blizzard Knight and Krampus. Lutie, the snowfield and both Toy Factory floors have waypoint
  stones like the acts': once found, each one can be reached from the others. Every event monster drops candy canes,
  which Santa trades for costume hats, Christmas Presents and the event's uniques, and he hands out a daily present.
  Krampus drops his Bell, a unique, and always one of his Horns; 15 Horns buy the Bell, so bad luck never costs more
  than 15 kills. Santa's hat is the reward for beating Krampus. Two rare monsters, tougher than the regulars but not
  bosses, roam three of each at a time, and every one comes back 2.5 minutes after it dies: the Wicked Snowmen on the
  snowfield, which freeze their prey and call Snowdrop Jellies at half HP, and the Patchwork Bears on the Toy Factory's
  first floor, which stun, call Jacks-in-the-Box at half HP and lash out once badly hurt. Each event monster also drops
  a card of its own instead of an official one. The maps stay open all year, so cards and uniques drop about as often as
  from other monsters of these levels (#274), the cards at the usual 0.1%, 0.5% from the Blizzard Knight and 1% from
  Krampus. The Blizzard Knight comes back every 5 to 7.5 minutes and Krampus every 7.5 to 10. None of their drops are
  official items anymore. Besides candy canes and their cards, each drops one or two of six materials of the event's own
  (Frost Gel, Stolen Ribbons, Gingerbread Crumbs, Yeti Fur, Clockwork Cogs and Sugar Frosting), 30% to 75% of the time
  for each player, and now and then a treat; the rare monsters drop several materials and a candy cane, and the two
  bosses at least one. For a little zeny, the Workshop Elf by Santa makes the materials into Hot Cocoa, Gingerbread
  Cookies and Frost Tonics, and for 20 candy canes and 5,000 zeny more, into an Elfspun Scarf, Nutcracker Boots or a
  Candied Holly Ring, each with two random bonuses. A piece of gear takes about an evening's drops. Besides Krampus's
  Bell, the event has six uniques of its own for levels 40 to 46, each with a winter or holiday twist: the Icicle Shiv,
  a dagger that freezes; the Yetiwool Coat, which bristles when hit; the Fireside Shawl, which shares its warmth with
  the party; the Sleighrunner Boots, whose bells cast Increase AGI on the party; the Mistletoe Ring, stronger in a
  party; and the Gingersnap Cap, which bakes Gingerbread Cookies. Each regular monster drops one or two of them, each
  0.1% of the time for each player; the rare monsters drop two, each 0.2% of the time, and the Blizzard Knight and
  Krampus one each, 1% of the time. Santa gives one for his second and third quests (once per account) and for 150 candy
  canes, and the Christmas album set gives the cap when full and the ring when complete. The Christmas Present, the
  event's own gift box, holds only the event's things: mostly materials, treats or candy canes, 0.2% of the time one
  of its uniques and 0.2% a card. Some event monsters drop it now and then, elites on the event's maps always do, Santa sells
  it for 5 candy canes and puts one in each daily present, and the Christmas album set's full tier adds it to every
  monster's drops. On the event's maps, the extra loot every kill rolls is the event's own too: treats and materials in
  place of potions, shards and gear, and one of its uniques in place of the act uniques, 0.01% of the time (0.5% from
  elites, 1.5% from the Blizzard Knight and 4% from Krampus). The Map Stars chests there hold materials, treats, candy
  canes and a Christmas Present, and sometimes a unique (2%) or a card (1%); only the keys that open them are the
  server's usual ones. Kills pay zeny there as on every other map, and every future event's will too (#55). The maps
  stay open all year (#179): only Santa's quests, present and trades and the Workshop Elf wait for December. The Events
  page lists, for each character, his quests and the seven items only he and the Elf give (the four costume hats and the
  Elf's three pieces of gear), marking the ones the character or its storage has. Candy canes, materials and Krampus's
  Horns drop all year and keep until December.

## Direction

- ARPG ideas in the spirit of Diablo 2 are welcome: random affixes on drops, elite and champion monsters, uniques
  and sets, reusing existing sprites rather than needing new art.
- Each such feature should be playable on its own, so it can be tried and tuned before the next one.

## Ideas

Not built yet; noted so they aren't lost, and to be fleshed out over time.

### Itemization

- A reliquary, like Diablo 3's Kanai's Cube: sacrificing a unique teaches its mechanic for good, and a player keeps
  up to three active, one each from a weapon, an armor piece and an accessory (Emberfang's explosions with
  Gravedigger's skeletons and the Featherweight Bandana's Increase AGI, say). It gives duplicate uniques a use and
  plays to their mechanics. The uniques generator could write each mechanic into a callable function as well as the
  item script.
- Build-changing items for every job, to keep the jobs fresh without renewal's third jobs: uniques or sets that change
  how a signature skill plays (more damage, a shorter cast or cooldown, another element, or a skill cast along with
  it) or that grant a skill from another job, so two players of one job can play it differently.

### Dread and Hell maps

Difficulty as places rather than a game-wide setting: harder versions of familiar maps, such as Prontera Field
(Dread) or Payon Dungeon (Hell), so maps players outgrew become worth revisiting, as in Diablo 2.

- Permanent copies, shared and always open with normal respawns. The client needs files for every map name, so the
  client patch would ship copies of the chosen maps' files (and minimaps and display names) under new names. Private
  instances need no client files but suit timed runs better (see Waystones).
- Stronger monsters, in three ways that combine: new spawn lists with higher-level monsters from elsewhere; a custom
  map setting (a server change) that multiplies the HP, damage and DEF of everything on the map; and more elites with
  more modifiers.
- New spawns are the fun part:
  - Themed corruption: an overgrown Prontera Field (Dread) with Mandragoras, Floras and Hunter Flies among buffed
    Porings, or Payon Dungeon (Hell) as a necropolis whose undead bring their own spellcasters.
  - Corrupted versions of monsters (a Dread Poring) as new monster entries that reuse existing sprites, with
    their own stats, element and skills; the client patch adds their names and sprites.
  - Immunities like Diablo 2's Hell, which RO already has: monsters with level 4 elements (Ghost 4 shrugs off
    Neutral, Fire 4 ignores Fire), forcing a second damage type or a weapon swap. Elemental bonuses matter more.
  - A named champion roaming the map, rare MVP spawns, and invasions: an announced pack from another region.
- Experience and loot scale with the difficulty: the per-map bexp and jexp settings for experience (say 150% in
  Dread and 250% in Hell); loot.txt reading the map's difficulty for higher chances, a higher gear tier (a fifth
  tier with bigger ranges in Hell), more bonuses per item and uniques and sets that drop only there; and a server
  change to scale monsters' own drop lists, cards included, on those maps.
- Hell versions of low-level maps scaled to levels 85 to 99, so Prontera Field (Hell) is endgame content.
- Reached through a rift NPC or portal on the normal map, unlocked or just labeled with a recommended level.
- A start: five or six iconic maps along the leveling path (Prontera Field, Payon Dungeon, the Orc Village or Geffen
  fields, Glast Heim), each with Dread and Hell versions, with hand-made spawn lists before any automatic
  scaling.
- Open questions: open at any level or unlocked; whether death in Hell costs more; a few showcase maps or eventually
  every major one.

### Alts and account progression

Making another character should pay off: trying another class, gearing a second character separately or running a
different build should feed the account, and finishing a lot on a main should leave reasons to start again. A player
who sticks to one character shouldn't feel punished, so the rewards add to play rather than gate it. To be discussed
in depth; a few starting points:

- The catch-up bonus (#362, npc/custom/alt_exp.txt): below the highest base level the account has ever had
  (#TopLevel), monsters give 50% more base and job EXP ($@AltExp), or 100% from Legacy level 200 on, added to the other
  EXP bonuses. Quest EXP and Legacy XP stay as they are, so a character with the bonus needs fewer kills and brings
  Legacy less from them (#339).
- Class mastery, the backbone (npc/custom/mastery.txt): taking a class to a milestone gives every character on the
  account a permanent bonus in that class's flavor, so having one of each class adds up. Each of the 18 job lines (Bard
  and Dancer apart) has four ranks: its second job, base level 99, base level 150 on its third class, and its fourth
  class at job level 60 (#184). Ranks 1 to 3 each give about 3% of something (Knight Max HP, Wizard MATK, Hunter ranged
  damage), and rank 4 a perk: a borrowed skill (Priest's Heal, Assassin's Cloaking), a passive (Blacksmith's attacks
  ignore size) or an effect on kill or death. The Mastery Keeper in the camp shows the ranks. Each account starts with
  30 character slots and can buy up to 60 more, 250 Marks each, as Character Slot Expansion Cards in the Cash Shop.
- Legacy (npc/custom/legacy.txt): an account-wide level that every character feeds. Legacy XP comes from kills (0.1% of
  the monster's base EXP plus 0.01% per base level, and from base level 99 twice the monster's level (#184); in a
  party, each member on the map gets 105% of that), mastery
  ranks, each MVP's first kill, waypoints and album set tiers. Each level up to 100 gives every character on the account
  a small bonus from a 10-level cycle (EXP, a stat point, Max HP or SP, Item Find, damage against bosses, movement speed
  or regen, healing received), with a milestone every tenth level. Levels 101 to 300 follow a second cycle with
  bigger bonuses (#184). The Legacy Keeper in each camp and @legacy show it.
- Every 25th Legacy level from 100 to 300 brings a perk (#339, $@LegacyPerk$), which changes what playing is like rather
  than adding to the same percentages: Second Wind at 100, weight limit +1,000 at 125, Teleport and wings that are never
  used up at 150, movement speed at 175, a doubled catch-up bonus at 200, healing items +50% at 225, Item Find +25% at
  250, kills that count twice at 275 and pickup for the whole account at 300. F_LegacyKills lists what counts twice. It
  leaves out quests, which name a number, and Legacy XP and drops, which set how long 300 takes and what gear costs.
  Pickup at 300 is why no unique picks up loot for a class of its own (#344).
- Legacy is the journey over many characters (#339). A level costs 500 * level^1.5, and past 100 up to 1.5 times that,
  at 300: 20 million XP to 100 and 404 million to 300. By the EXP tables, one character's kills from base level 99 to
  275 bring in 85 million on the median monsters near its level, and with the EXP bonuses people really have, 35 to 60
  million (the first account at 216 had needed 0.73 of that table's). Each job line adds 6.8 million more, once: 200,000
  at base level 99, 600,000 at 150, 2 million for job level 60 in its fourth class and 4 million at 275. So one
  character ends at about level 135 to 155. The ones after it have the catch-up bonus (#362), which leaves 29 to 44
  million from their kills, so 300 takes about 8 to 12. Kills and Ascendancy levels pay the same for every character,
  but a second Knight adds none of the class XP.
- The Ghostwriter (#338, npc/custom/ghostwriter.txt): once a character of the account has finished all of an act's main
  and side quests, he finishes what another character has left of them, at any level, for up to 1,000,000 zeny for each
  act up to that one. The daily quests don't count. The areas that only open once the Valkyrie Queen is beaten are parts
  of their own, 6 to 11 (Emberfall to the Forge's Heart), for whoever has beaten her, so an act doesn't cost a new
  character what they pay. Finishing Act 5 counts as beating her, as one of the account's characters has already. Part
  16 is Gloamhaven Manor, for whoever has beaten the Moonlit Lady. In Selvage he writes 12 to 15: the Unmade with the
  World Root's one quest and the Proving Hall's, the Standstill, the Vacancy and the Last Anvil. A part waits for the
  quest of the part before that its own story needs first. The change to a fourth class (95030), Your Name Here (90622)
  and As Meant (99023) aren't part of any. The price falls with the quests that are done already. The character gets
  what those quests open and the permanent boons they give, but not what they pay, and choices are settled the first way
  they can go. Act 3's seals (the Open Ledger, `A3Seals`) stay as they are, so a character that still misses one of the
  first six loses the title Paper Trail.
- Paragon, shown to players as Ascendancy since #184 (npc/custom/paragon.txt, ENDGAME.md section 4): from base level
  99 on a third or fourth class, or a Kagerou, Oboro, Rebellion or Summoner, every two base levels past 99 give a
  Paragon level (#171), up to 50 at base 199, or 88 at base 275 on a fourth class (#184). Each level is a point on a
  board of five paths (Might, Sorcery, Precision, Bulwark and Flow), five nodes each, where every point adds a fixed
  step, spent with @ascendancy (or @paragon). Each level pays 1,000 Legacy XP.
  Resetting the points is free five times, then costs 50 Marks, and 25 more for each paid reset that week.
- The portal's Paragon page (#104) shows each character's board as a tree and spends and resets points too. The
  portal can't change a character the map server holds, so it adds a row to web_request, and
  npc/custom/webrequests.txt applies it within seconds (or at the character's next login), checks it as @paragon
  would, and saves the character with savechar so the page shows the change at once.
- The portal's Storage page (#341) lists everything the account owns and moves it between Kafra storage, lockers, the
  Garden Chest (out only), bags and carts. A move has a queue of its own, web_move and web_move_item, because a locker
  takes a moment to load and one move can be hundreds of stacks. npc/custom/moves.txt makes it with the movestored script
  command, which takes a stack by everything that sets it apart, so the copy that was picked is the one that moves. For a
  move between two lockers, loadstorage loads the second one next to the first. Bags and carts need a town or camp. A
  move that has to wait says why on the page, and undoing one is a new move the other way. Locks (portal_item_lock) are
  the site's own: they keep items out of the moves that take everything a search finds, and out of every sale.
- Selling on the Storage page is a move too, to storage 15 (Sold, table sold), which nobody can open and which keeps
  every copy just as it was. The sellprice script command works out what a shop would pay the character, Overcharge
  included, and the zeny goes to that character or the bank. Buying back is the move that undoes the sale, for what each
  one sold for. The account's next sale deletes what it sold more than 24 hours ago and all but its last 100 sales.
- The portal's character page (#123) draws the character as the select screen does and shows its stats and skill
  trees. Through web_request too, it raises stats and skills as the status and skill windows do (the custom skillup
  script command spends a skill point only where the skill tree allows) and resets them at the Job Master's price.
- Waystones (npc/custom/waystones.txt, ENDGAME.md section 7): the Star Atlas in the Market Square opens a Waystone as a
  run of the act instances' kind on one of twelve maps (Act 4's and Act 5's fields and dungeons, and six classic
  dungeons redrawn as maps of our own), of the Standstill's five from Tier 31 up, of the Vacancy's from Tier 36 up or of
  the Last Anvil's from Tier 41 up, for a character with Paragon who has beaten Act 5. A Waystone is one item per tier (1 to 45, each band of five opened
  by the guardian of the one before) whose random options hold its map and up to four modifiers (more monsters, or
  monsters with more HP, attack, speed, FLEE, DEF or HIT, or a clock that pays for a fast clear). Monsters are raised to
  level 98 plus 4 per tier. A fifth objective, the Rift, fills a kill bar that calls the map's boss. The chest is Act
  5's with EXP and finds that grow with the tier and the modifiers, and usually a Waystone back; the map's own uniques
  drop three times as often. The Atlas opens a plain Tier 1 for free and sells plain Waystones up to one tier past the
  account's best clear for Marks. Monsters on Act 5's maps and in the later Memory Rifts drop Tier 1 to 3 Waystones, and
  those of level 105 and up anywhere ones of about their own level, elites and bosses far more often than the rest. The
  Atlas also works Waystones with the shards, and with catalysts that bring monsters of a race or element with cards; a
  Corruption Shard is final and may change the tier. The Atlas and the run's brief show each Waystone's recommended
  attack and defense power (F_WayRec), from its tier and its Hardened, Armored, Savage and Hasty modifiers; advice only.
- Fortune (npc/custom/fortune.txt, ENDGAME.md section 9): the account gains six charges a day and banks up to 42.
  Each share of a Waystone chest uses one while any are left: twice the draws and finds, plus a cache the player picks
  (a top-tier weapon, armor piece or accessory with 3 or 4 bonuses, a charm, a card of the run's monsters, or rare
  shards). The Star Atlas can save the charges for harder runs.
- The Dread guardian and Honors (npc/custom/waystones.txt and honors.txt, ENDGAME.md sections 5 and 8): once an
  account has cleared Tier 5, a Tier 5 Waystone can call Dreadmare, a guardian that calls monsters, raises Dread
  Shards that mend it and enrages. Killing it is recorded for the account and earns the first Honor, Dread's Bane,
  an account-wide bonus for characters at Paragon; @honors lists the Honors. It also opens the Hell band. Once an
  account has cleared Tier 10, a Tier 10 Waystone can call Hellmaw, the Hell guardian, whose meteors warn with a long
  cast, whose element turns at 75% and 25%, and whose Hellfire Braziers cut its damage taken while they burn. Killing
  it earns the second Honor, Hell's Ward. The guardians are data by band in waystones.txt ($@WayGuardian).
- The Hell band (npc/custom/waystones.txt, ENDGAME.md section 7): Waystone Tiers 6 to 10 (items 60474-60478, monsters
  at level 122 to 138), sold and opened once the account has killed the Dread guardian (F_WayMax). One monster in ten
  is an elite with three modifiers (setunitdata UMOB_ELITE, a custom setter); a third of the run's kinds of monster
  resist one of Fire, Water, Wind or Earth by half (UMOB_RESISTELE and UMOB_RESISTRATE, custom, read in
  battle_attr_fix); and monsters near a player cast a bolt of their element (F_WayCast). The resistance counts as one
  more modifier in the chest's EXP. Empowered Ventures and the Labyrinth reach these tiers too; the resistance needs a
  run's list of monsters, so only the Labyrinth (picked again on each floor) and the Dragon's Hoard have it.
- The Inferno band (npc/custom/waystones.txt, ENDGAME.md section 7): Waystone Tiers 11 to 15 (items 60546-60550,
  monsters at level 142 to 158), opened by killing the Hell guardian. A run keeps the Hell traits and picks an
  affliction (Withering, Cursed ground or Darkness, F_WayAfflict) and an MVP's skill for its elites to cast (F_WayCast).
  Its kills' EXP floor and its chest's EXP follow Soulfall's levels, a full run gives Soulfall Tempering Stones, and
  the map's own uniques drop five times as often. Its guardian, Pyrehowl, heats up until it explodes or is led over a
  Frost Well (F_WayHeat), and earns the third Honor, Inferno's Heart.
- The Havoc band (npc/custom/waystones.txt, #236): Waystone Tiers 16 to 20 (items 60551-60555, monsters at level 162 to
  178), opened by killing the Inferno guardian. It keeps the Hell traits and Inferno's raise to HP and ATK, but not
  Inferno's afflictions or MVP skills, so each band plays its own way: a gust pushes everyone every 14 seconds
  (F_WayGust), and an elite's death pulls the monsters around it together (F_WayWhirl). Its guardian, Skyrender, dives
  along marked lines and gets stuck in walls (F_WayDive), and earns the fourth Honor, Havoc's Stride. What differs
  between bands is in one table per band ($@WayBand..., by F_WayBand), so a new one adds a column.
- The Strife band (npc/custom/waystones.txt, #237): Waystone Tiers 21 to 25 (items 60676-60680, monsters at level 182 to
  198), opened by killing the Havoc guardian. It keeps the Hell traits and has one of its own: monsters that spawn near
  each other are yoked in pairs (F_WayYoke). When one dies the other breaks loose, faster and stronger, and pays three
  times its EXP and drops if it dies within 8 seconds (F_WayLoose). Its guardian, Ironmaul, throws its hammer and has to
  walk over and fetch it, unarmed and taking half again as much damage (F_WayHammer), and earns the fifth Honor,
  Strife's Rhythm.
- The Revision band (npc/custom/waystones.txt, #276): Waystone Tiers 26 to 30 (items 60765-60769, monsters at level 202
  to 218), opened by killing the Strife guardian. It keeps the Hell traits, and its packs are drafts: three monsters
  that come in near each other are one pack (F_WayDraft). When a pack of the run's newest draft falls, every pack nobody
  has hurt gets the next one, with more HP and attack and better pay (F_WayDrafted, F_WayRedraft), and clearing a fair
  copy adds a find to the chest. Its guardian, Redline, gives orders to follow within 4 seconds (F_WayOrder), and earns
  the sixth Honor, Revision's Eye.
- The Limbo band (npc/custom/waystones.txt, #308): Waystone Tiers 31 to 35 (items 60805-60809, monsters at level 222 to
  238), opened by killing the Revision guardian, on copies of the Standstill's five maps, each with its map's own trick
  (standstill, echo, aging and goback, and Tarry's town in #waytown). The maps' monsters already have fourth-class HP
  and ATK, so those of level 200 and up skip the band's raise ($@WayBandOwn). One of every three pack monsters is Early
  (F_WayEarly): when it dies, what's around it stops for 5 seconds and pays twice (F_WayStops).
  Its guardian, Stalemate, plays chess on a board of its own (F_WayBoard), and earns the ninth Honor, Limbo's Tempo.
- The Oblivion band (npc/custom/waystones.txt, #312): Waystone Tiers 36 to 40 (items 60842-60846, monsters at level 242
  to 258), opened by killing the Limbo guardian, on copies of the Vacancy's five maps. What happens there is mostly the
  monsters' own (followers, hats, ink, threads and votes), and the script adds the puddles, the loose ends and mouse
  holes, families from what comes in together (F_WayKin, with setunitdata's UMOB_FAMILY) and the Inkwell's motions for
  the run's own map (#waymotions), and raises an elite that takes a small god's place to the run's level again
  (F_WayAgain). One of every three pack monsters is Acting (F_WayActing). When it dies, its place is vacant for 6
  seconds (F_WayVacant), and a copy of WayPlace sends whoever can have it there with the custom errand command: a
  monster on an errand walks to its cell and doesn't attack or cast on the way, and what can't move stays put. The first
  one there has the job, with all its HP and twice the pay, or three times for the third to hold it. A player on the
  cell takes it instead. Its guardian, Nobody in Particular, forgets the fields of the sheet it's fought on
  (F_WayBlank), and earns the eleventh Honor, Oblivion's Waiver. A guardian whose HP would pass 2.1 billion with a party
  keeps 2.1 billion and takes less damage instead (F_DeepBossUp).
- The Ragnarok band (npc/custom/waystones.txt, #313): Waystone Tiers 41 to 45 (items 60869-60873, monsters at level 262
  to 278), opened by killing the Oblivion guardian, on copies of the Last Anvil's five maps. EvenShade, MillRace,
  SmallPiece, SmithHearth and GreatHammer each go by the map they're on, so their duplicates on the ws_ maps work for
  every run, and the engine forgets a run's current, shade, hits and thrown pieces when its map goes. One of every three
  pack monsters is Hallmarked by setunitdata's UMOB_HALLMARK (F_WayRival), which also makes it a rival (struck.hpp): the
  first of another rival's blows to hit it costs it half its HP and doubles its EXP and drops. What waits out of sight in
  Evenfall and on the anvil's hill comes from as far as a player sees, so that no pack is left with one that nobody
  finds. Its guardian, The Other Side, has riders on a pitch of eight lanes (F_WayPitch), who also ride down the guardian
  itself, and earns the twelfth Honor, Ragnarok's Aftermath.
- Your Page (npc/custom/your_page.txt, src/map/page.cpp, #312): from level 240, Your Name Here (90622) gives a
  fourth-class character a page with one of two keystones made for its class (PageKey, bPage) and two runes (PageRunes'
  bits, bPageRune). The rules are engine code with its own state for each character (s_page_state), called from where
  skills are cast, blows are worked out, monsters die and characters step. page.hpp has most of the
  numbers, and deploy/test_your_page.py compares those with the texts. The script does only Both Cats and Goat for Breakfast. Changing
  the page is free, with @page, at Burin's in Selvage or on the portal (deploy/your_page/build.py writes its data).
- The Atlas tree (npc/custom/atlas.txt, #236): 30 nodes in six branches that change what an account's Waystone runs
  hold, taken at the Star Atlas or on the portal's Atlas tree page with up to 20 points from Map Stars, Waystone tiers
  and guardians. #AtlasTree holds a bit per node, and the scripts ask for one by name (F_AtlasHas). A run copies its
  opener's tree as it opens ('Atlas), within 5 tiers of that account's best clear and never for a free Tier 1 or a
  guardian. The guide's start, tick, kill hook, boss and chest each call one F_Atlas function, and what the nodes earn
  goes in the run's chest for everyone inside. deploy/waystones.py places each map's extra chests and veins, and
  deploy/atlas/build.py writes the tree for the portal.
- Collections (npc/custom/collections.txt): an account-wide log of the uniques, set items and monster cards found,
  each logged the first time a character carries or wears it. Each new entry pays Marks (3 for a unique or set item,
  1 for a card, 15 more for a set's last piece), and the log gives every character on the account All stats +1 for
  every 10 uniques, Item Find +3% for each full set and ATK and MATK +1% for every 25 cards. The Collector in the camp
  shows the log. The reliquary could later keep learned mechanics account-wide.
- Ranks (npc/custom/collections.txt, #268, #340): each unique, set piece and Masterwork has an account-wide rank. Up to
  rank 5 a spare copy and Shard Dust (20 a tier and rank) raise it by one at the Collector or on the site, and
  F_FindCopies looks for the copy everywhere the account keeps items. A rank adds 2% to a unique's or shadow gear
  piece's own bonuses, and 10% to any other set piece's or a Masterwork's, since refining doesn't raise those and most
  are too small for 2% to show. There's no last rank: past 5, rank r takes r - 5 copies and no dust, and adds half as
  much. Every fifth rank from 10 on adds All stats +1 while the item is worn (pc_rank_stats). A set's bonuses grow by 1%
  for each rank past 5 that all of the pieces they count have, and a whole set gives All stats +2 at rank 10 and every
  fifth after it: norefinescale in the pieces' scripts stops the item's own scaling, and refinescale with wornrank sets
  the set's. A Masterwork's pair bonuses don't grow, and its focused forms count for it. F_MergeCopies gives every spare
  at once, but never one somebody put something into (F_CopyLost), and Masterworks only when asked. An item whose effect
  isn't a bonus that scales can have its own rule: up to rank 5 it reaches its limit sooner, and past 5 the limit rises
  (Naturalist's Spectacles so far).
- Bestiary (npc/custom/bestiary.txt): an account-wide record of the monsters hunted, opened with @bestiary or from the
  Bestiary Keeper in each camp. Each monster is discovered at 1 kill (name, level, race, element, maps) and studied at
  25 (stats, the HIT and FLEE it takes, drops over 1%, +10% to its own drops). Mastery I to IV at 100, 250, 500 and
  1,000 kills show every drop and give +20% to +50% to its own drops, +2% to +5% damage to it, -2% to -5% damage from
  it, +3% to +10% experience from it, and 1, 1, 2 and 2 Marks. Bosses and rare spawns reach the six tiers at 1, 3, 10,
  25, 50 and 100 kills, and so does a monster that's under 2.5% of every map it spawns on; under 5% they take about a
  quarter of the usual kills and under 10% half (#327, SCARCE in deploy/bestiary/build.py), out of at least 120
  monsters. Each tier replaces the one before, and the map server applies them (pc_bestiary_bonus). Kills count for
  the whole party on the map. A monster counts as mastered from Mastery I. Milestones pay Marks (50, 100 and 250
  discovered, every monster of an area mastered), and every 50 mastered add +1% damage against all monsters. An act
  area is Devoted for the account once every monster there but its bosses and rare spawns is at Mastery IV, and
  Exalted once its bosses and rare spawns are too, on areas that have any (#99). A Devoted area's hunting streak goes
  up to 25%. While a character of the account is on its map, its elites come twice as often (three times, with at
  least two modifiers, where it's Exalted) and its rare spawns return in half the time. On an Exalted area, 1 elite
  kill in 100 calls up an Echo of one of its bosses (its rare spawns where it has none): the monster itself, keeping
  half its drop chances (UMOB_DROPRATE).
- Card album (npc/custom/album.txt): where the Collector logs the cards found, the album takes them for good. The Album
  Keeper in each camp registers each card once per account and keeps it. Each field and named area of the five acts has
  a set of the cards its monsters drop, a dungeon's floors sharing one (37 sets, #97; npc/custom/album_sets.txt, written
  by deploy/album/sets.py). Emberfall has two more and the Glassfall and the Tidefall three each and Soulfall five, each
  under a heading of its own and in no act (#164, #191, #205). A monster found in several areas belongs to the first one players
  meet, and bosses' cards are a set's boss cards. All of a set's regular cards give a small bonus and a title, and its
  boss cards raise the bonus by half. Every set of an act full gives the act's title, a bigger bonus (EXP +5% and one or
  two more) and 100 Marks, and every act's the title Master Archivist and the Costume Spare Card at the Hatter. The
  cards of the Memory Rifts are in 53 more, the Rift Collections (#331; deploy/album/rift_sets.py), with rare cards in
  place of boss cards, and the rifts' Swift, Solid, Furious and Elusive monsters have cards of their own
  (deploy/cards/kinds.py). Cards found only in Waystones are in no set. The Christmas set, made of the event's own cards, gives a bonus at
  half its regular cards, a bigger one and a title at all of them, and a third with its boss cards; half of the first
  comes at a quarter and half of the second at three quarters (#53), and it doubles its bonuses in December. Each card
  pays 2 Marks (5 for a set's boss card or an MVP's card), each quarter and three-quarter stage 5, and the tiers 10, 40
  and 20. Albums started before #53 are paid their cards' and stages' Marks once, the next time their account visits an
  Album Keeper. The album had 15 themed sets before #97: each account's first login after pays the new sets' stages,
  keeps the old sets' titles it had earned, and pays any Legacy XP the new tiers add. Three spares of one set trade for
  any regular card of that set the player picks, shown as missing or at its rank (#60, #97). Every card also counts
  toward +3% damage against each element the album has a card of, +5% against a size at 10 of its cards, All stats +1
  for every 5 MVP cards, and EXP and Item Find +1% for every 100 cards. Each card also gives a small bonus of its own
  (npc/custom/album_bonuses.txt, written by deploy/album/build.py): a tenth of what it does in a socket, rounded up so
  no card gives nothing, or a close match for what can't shrink, such as an auto-cast's element as magic damage.
  Drawbacks don't carry over. These add up by kind, and EXP, Item Find, Perfect Dodge and movement speed from them stop at
  +25 each. The Album
  Keeper's Card bonuses page lists them (#53). The titles show only in the album and its announcements for now: showing
  them over characters needs a client patch.
- Map Stars (npc/custom/stars.txt): every act area and Memory Rift map (#320), and Lutie's maps while Christmas runs,
  has stars to earn for the account: Hunter (500 kills there, fewer on maps with few monsters), Elite Slayer (10 elites), Explorer (open each of
  its chests once), Bestiary (50 bestiary kills of each of its monsters), Conqueror (each of its bosses once, where one
  spawns) and Chronicler (every one-time quest of the map on one character, #248, listed by deploy/stars/build.py; it
  also adds 5% EXP there). Each star raises every drop on its map by 4%, cards included (Conqueror 8%), and mastering
  the map adds 10% more. A map mastered before it had one of its stars stays mastered. Mastering a map gives 1,000
  Legacy XP (2,000 with a boss), and mastering every map of an act gives 5,000 and another 2% on all of them
  (Emberfall's maps are a region of their own, not Act 1's, and so is each rift). The rifts' maps have no chests or
  quests, and their Bestiary star skips what spawns too slowly to kill 50 of in half an hour. A hunting streak adds 1% to a map's drops for every 50
  kills there, up to 15% (25% where the account is Devoted). A character keeps a streak on up to five maps at once, each
  for an hour after its last kill there (#102), so hunting elsewhere while a boss respawns doesn't lose it; the hour
  doesn't run while the character is logged out (#109). Each field hides one treasure chest and each dungeon floor two,
  each at one of three or four spots (picked by deploy/stars/build.py) chosen again at midnight. A chest needs a Bronze,
  Silver or Gold Key, depending on its monsters' levels, from the bag, storage or a locker (#186), and gives potions,
  the map's materials (but not the official refine ores), its act's Tempering Stone, Shard Dust (#73) and sometimes
  gear, boxes or a card, and refills once a day per account. Keys drop from any monster, more from elites, and always a
  Gold Key from an MVP. The Star Atlas in the Market Square shows every map's stars and trades three keys for one of the
  next tier; @stars shows the map you're on, and @drops everything that raises your drops there. Card luck: each kill
  that misses a card raises its chance for the account, doubling it after as many misses as the card takes on average
  and tripling it, the most it goes, after twice that; the card dropping resets it (#CardLuck, in mob.cpp).
- Armory (npc/custom/armory.txt, #86): an account-wide Marksman rank for ranged characters. Kills with a bow,
  instrument, whip or gun equipped (any weapon for Ninjas) earn Marksman XP: 1 for every 4 kills, 20 for an elite, 100
  for a mini-boss and 300 for an MVP. Act materials donated at the Armory give 3 each, Awakening and Growth Shards 5
  and 10. Ranks 2 to 5, at 2,000, 8,000, 25,000 and 60,000 XP, each give 500 Legacy XP and 1% ranged damage while a
  ranged weapon is equipped (Rank 4 also 5 HIT), and open more ammo at the Armory beside the Tool Dealer in each camp
  and in the Market Square. Most special ammo also needs one of 17 trials: kill tasks, some with a hand-in of act
  materials, which all count at once from the rank that opens them. Ammo costs 1 to 25 zeny, 5% less for each rank
  above its own, with quivers of 500 from Rank 2. Rank 5 opens two custom arrows (Master's and Wyrmbane) and gives
  each character a Master's Quiver accessory.
- Heirlooms: account-bound gear that levels with the character wearing it, so an alt starts strong.
- Faster replays: waypoints are already account-wide, and an act's quests could be quicker after one character has
  done them.
- Open questions: what is account-wide and what stays per character, how large account bonuses get, and whether loot
  can move between characters freely (shared storage already allows it).

### Endgame

- Waystones and a map device, like Path of Exile's maps: waystones of a map and a tier drop from elites and MVPs, and
  the device opens a private instance of that map with modifiers (more elites, extra packs, elites with three or more
  modifiers, casting monsters, no regeneration), each adding item find and experience. Clearing enough of it calls a
  boss that drops a higher waystone. Shards could work on waystones, and corrupted waystones would fit the corruption
  shard.
- Pinnacle bosses, like Diablo 2's Uber Tristram: fragments from specific MVPs combine into a key for a fight against
  buffed MVPs together (Baphomet with Dark Lord, say) that drops exclusive chase uniques.
- Timed rifts, like Diablo 3's Greater Rifts or Diablo 4's Pit: a timed instance where a kill bar fills and calls a
  guardian; each clear raises the next tier, with personal best times. Reuses the waystones' instances.
- Map juicing, like Diablo 2 Resurrected's Terror Zones or Diablo 4's Helltide: an NPC where players spend Marks or
  shards to boost a map for everyone for a while (experience, drops, elite chance, extra monster spawns, or one
  monster type), announced to the server. Personal boosts fit better as consumable scrolls. A free version could
  rotate a boosted map every hour, with monsters scaled to the players and a currency that buys from a chest there.
- Seasons and ladders don't pay off with two players.

### Progression

- Full training (npc/custom/training.txt): a character that leaves its first class at job level 50 rather than 40
  keeps that class's job bonus stats for good, through its second class and rebirth (18 stat points, such as a
  Swordman's STR +7, AGI +2, VIT +4, DEX +3 and LUK +2), plus a bonus in the class's flavor: Swordman Max HP +3%, Mage
  MATK +3%, Archer ranged physical damage +3%, Acolyte Max SP +3%, Merchant ATK +3%, Thief FLEE +5, Taekwon ASPD +3%.
  Doing the same with the transcendent first class adds the flavor bonus a second time. Before a first class below
  job 50 changes jobs, the Job Master says what waiting for job 50 would keep. The Job Master also resets stats,
  skills or both (#81) for 500 zeny a base level each. Lasting bonuses stay: the quests' stat points come back with
  the rest, the act quests' skill points come back with the skills they bought, and the other bonuses aren't points.
- Paragon levels after 99, like Diablo 4's Paragon board or Path of Exile's Atlas tree: experience past the cap keeps
  filling a bar, and each fill gives a point to spend at an NPC on small permanent bonuses in branches that build to
  keystones (Critical damage, more Critical damage, then crits restore SP).
- A higher level cap for transcendent jobs only: an Assassin stops at 99, but an Assassin Cross goes on to 200 or
  more. The engine allows a cap per job (MaxBaseLevel in db/import/job_stats.yml) up to 275, so it's mostly data: the
  base experience, HP and SP tables extended to the new cap for the transcendent jobs. Stats need a decision, since
  every stat stops at 99: raise that cap for transcendent jobs, or give levels past 99 other rewards. Monsters and
  maps past level 99 would have to come with it. It would replace Paragon levels or come before them.
- Permanent progression outside gear: ranked perks bought with points, such as weight capacity, NPC shop discounts,
  Max HP or SP, movement speed and extra storage. Points could come from a bestiary (kill milestones per monster
  species, or per race for damage against that race) and from very rare tome drops. Combat perks should stay small
  and capped since they stack with everything (movement speed at about +10%); quality-of-life perks can be generous.
  They could apply in OnPCStatCalcEvent, which takes the same bonuses as gear, as class mastery's do.
  Quality-of-life perks might be shared across an account and combat perks kept per character.
- Mercenaries like Diablo 2's hirelings: pre-renewal's Mercenary scrolls with auras of their own, or one charm each.

### Other

- More storage from the Cash Shop. Storage already holds 600 items; rAthena can add whole extra storages
  (conf/inter_server.yml, opened with openstorage2), which a Cash Shop item could unlock for the account. Growing
  one storage's size per account would need a server change.
