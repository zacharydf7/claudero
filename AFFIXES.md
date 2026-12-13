# Affixes

Every bonus gear can roll, and ideas for more. Rolled bonuses are random options: each is an ID in
[db/import/item_randomopt_db.yml](db/import/item_randomopt_db.yml), and the client names it from
[addrandomoptionnametable.lub](client-patch/data/luafiles514/lua%20files/datainfo/addrandomoptionnametable.lub).
[npc/custom/bonuses.txt](npc/custom/bonuses.txt) groups them into families, each with a value range per item tier and a
weight in each of five pools: melee weapons, ranged weapons (bows, instruments, whips and guns), magic weapons (staves
and books), accessories and armor (everything else). Every family can roll on any gear, but armor leans defensive and
weapons and accessories lean offensive (#63). HP and SP drain are the exception and stay on weapons: on armor or
accessories, each item's chance and amount would add into one drain, so two items would drain twice as much twice as
often. A roll picks a family by weight, then one of its options the item doesn't have yet. An item's tier, 1 to 4, comes
from its base item's shop price (under 5,000, under 20,000, under 45,000, and above). A Rare item (3 or 4 bonuses) rolls
each value twice and keeps the better, so its bonuses lean toward the top of the ranges. Even the lowest roll should be
worth having: no tier rolls a single stat below +5. The ranges below are for drops. A bonus added or rerolled by a
crafting shard rolls from the middle of its range to a quarter past its top (at least 1 past), so a tier 4 STR bonus
that drops at +12 to +24 comes out of crafting at +18 to +30.

## In the game

Weights are relative within a pool; a blank means the family isn't in that pool.

| Bonus | IDs | Tier 1 | Tier 2 | Tier 3 | Tier 4 | Melee weapons | Ranged weapons | Magic weapons | Armor | Accessories |
|---|---|---|---|---|---|---|---|---|---|---|
| STR, AGI, VIT, INT, DEX, LUK | 3-8 | +5 to +10 | +7 to +14 | +9 to +18 | +12 to +24 | 30 | 30 | 30 | 30 | 30 |
| All Stats | 237 | +2 to +4 | +3 to +6 | +4 to +8 | +5 to +10 | 2 | 2 | 2 | 2 | 2 |
| Max HP | 1 | +150 to +300 | +300 to +600 | +550 to +1,100 | +900 to +1,800 | 2 | 2 | 2 | 12 | 3 |
| Max SP | 2 | +35 to +70 | +60 to +120 | +100 to +200 | +160 to +320 | 1 | 1 | 3 | 6 | 3 |
| Max HP | 9 | +5% to +10% | +7% to +14% | +9% to +18% | +12% to +24% | 2 | 2 | 2 | 6 | 3 |
| Max SP | 10 | +5% to +10% | +7% to +14% | +10% to +20% | +13% to +26% | 1 | 1 | 5 | 4 | 3 |
| HP recovery | 11 | +20% to +40% | +30% to +60% | +40% to +80% | +55% to +110% | 1 | 1 | 1 | 3 | 1 |
| SP recovery | 12 | +20% to +40% | +30% to +60% | +40% to +80% | +55% to +110% | 1 | 1 | 3 | 3 | 2 |
| ATK | 17 | +15 to +30 | +25 to +50 | +40 to +80 | +60 to +120 | 10 | 10 | 1 | 2 | 8 |
| ATK | 13 | +4% to +8% | +6% to +12% | +8% to +16% | +11% to +22% | 5 | 5 | 1 | 1 | 4 |
| MATK | 19 | +15 to +30 | +25 to +50 | +40 to +80 | +60 to +120 | 1 | 1 | 10 | 2 | 8 |
| MATK | 14 | +4% to +8% | +6% to +12% | +8% to +16% | +11% to +22% | 1 | 1 | 6 | 1 | 4 |
| HIT | 18 | +10 to +20 | +15 to +30 | +22 to +44 | +30 to +60 | 6 | 6 | 1 | 2 | 5 |
| CRIT | 24 | +4 to +8 | +6 to +12 | +8 to +16 | +11 to +22 | 6 | 6 | 1 | 2 | 5 |
| Critical damage | 164 | +15% to +30% | +20% to +40% | +28% to +56% | +35% to +70% | 4 | 4 | 1 | 1 | 3 |
| Attack speed | 16 | +4% to +6% | +6% to +9% | +8% to +12% | +10% to +15% | 5 | 5 | 1 | 2 | 4 |
| Melee physical damage | 219 | +5% to +10% | +7% to +14% | +10% to +20% | +13% to +26% | 4 | 1 | 1 | 1 | 3 |
| Ranged physical damage | 166 | +5% to +10% | +7% to +14% | +10% to +20% | +13% to +26% | 1 | 4 | 1 | 1 | 3 |
| Damage against a race (Formless, Undead, Brute, Plant, Insect, Fish, Demon, Demi-Human, Angel, Dragon) | 97-106 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | 10 | 10 | 1 | 2 | 6 |
| Damage against a size (Small, Medium, Large) | 157-159 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | 6 | 6 | 1 | 1 | 4 |
| Damage against an element (Neutral, Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead) | 37, 39, 41, 43, 45, 47, 49, 51, 53, 55 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | 6 | 6 | 1 | 1 | 4 |
| Damage against bosses | 148 | +7% to +14% | +10% to +20% | +14% to +28% | +18% to +36% | 3 | 3 | 1 | 1 | 2 |
| Weapon element (Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead), one at most | 176-184 | yes | yes | yes | yes | 2 | 2 | 1 | 1 | 1 |
| HP drain: chance to drain 5% of damage dealt as HP | 173 | 3% to 5% | 4% to 6% | 5% to 8% | 7% to 11% | 3 | 3 | 1 |  |  |
| SP drain: chance to drain 2% of damage dealt as SP | 174 | 3% to 5% | 4% to 6% | 5% to 8% | 7% to 11% | 2 | 2 | 1 |  |  |
| Life leech: a share of all damage dealt, including spells, healed as HP | 212 | 1% to 2% | 2% to 3% | 2% to 4% | 3% to 5% | 4 | 4 | 3 | 1 | 3 |
| HP on each kill | 213 | +20 to +40 | +40 to +80 | +70 to +140 | +120 to +240 | 2 | 2 | 2 | 3 | 2 |
| Magic damage against a race (Formless, Undead, Brute, Plant, Insect, Fish, Demon, Demi-Human, Angel, Dragon) | 107-116 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | 1 | 1 | 8 | 1 | 5 |
| Magic damage against a size (Small, Medium, Large) | 187-189 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | 1 | 1 | 4 | 1 | 2 |
| Magic damage against an element (Neutral, Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead) | 57, 59, 61, 63, 65, 67, 69, 71, 73, 75 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | 1 | 1 | 5 | 1 | 3 |
| Magic skill damage of an element (Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead) | 222-230 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | 1 | 1 | 5 | 1 | 3 |
| Magic damage against bosses | 152 | +7% to +14% | +10% to +20% | +14% to +28% | +18% to +36% | 1 | 1 | 2 | 1 | 2 |
| Cast time | 170 | -6% to -9% | -8% to -12% | -11% to -17% | -14% to -21% | 1 | 1 | 4 | 2 | 3 |
| After-cast delay | 171 | -6% to -9% | -8% to -12% | -11% to -17% | -14% to -21% | 1 | 1 | 3 | 2 | 3 |
| SP consumption | 172 | -7% to -11% | -9% to -14% | -11% to -17% | -14% to -21% | 3 | 3 | 4 | 3 | 3 |
| Healing skills | 168 | +8% to +16% | +12% to +24% | +16% to +32% | +22% to +44% | 1 | 1 | 3 | 2 | 2 |
| Healing received from skills and potions | 169 | +8% to +12% | +10% to +15% | +13% to +20% | +17% to +26% | 1 | 1 | 1 | 5 | 2 |
| DEF | 20 | +4 to +7 | +6 to +9 | +8 to +12 | +10 to +16 | 2 | 2 | 2 | 6 | 1 |
| MDEF | 21 | +4 to +7 | +6 to +9 | +8 to +12 | +10 to +16 | 2 | 2 | 2 | 5 | 1 |
| FLEE | 22 | +10 to +20 | +15 to +30 | +22 to +44 | +30 to +60 | 1 | 1 | 1 | 6 | 2 |
| Perfect Dodge | 23 | +3 to +5 | +4 to +6 | +6 to +9 | +8 to +12 | 1 | 1 | 1 | 3 | 2 |
| Resistance to an element (Neutral, Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead) | 25-34 | +12% to +18% | +16% to +24% | +20% to +30% | +25% to +38% | 2 | 2 | 2 | 8 | 2 |
| Resistance to every element | 193 | +5% to +8% | +7% to +10% | +8% to +12% | +10% to +15% | 1 | 1 | 1 | 4 | 1 |
| Resistance to a race (Formless, Undead, Brute, Plant, Insect, Fish, Demon, Demi-Human, Angel, Dragon) | 87-96 | +8% to +12% | +10% to +15% | +14% to +21% | +18% to +27% | 1 | 1 | 1 | 6 | 1 |
| Resistance to bosses | 150 | +6% to +9% | +8% to +12% | +10% to +15% | +13% to +20% | 1 | 1 | 1 | 2 | 1 |
| Resistance to ranged physical damage | 167 | +6% to +9% | +8% to +12% | +10% to +15% | +13% to +20% | 1 | 1 | 1 | 3 | 1 |
| Resistance to melee physical damage | 220 | +6% to +9% | +8% to +12% | +10% to +15% | +13% to +20% | 1 | 1 | 1 | 3 | 1 |
| Damage from monsters | 149 | -3% to -5% | -4% to -6% | -5% to -8% | -7% to -10% | 1 | 1 | 1 | 3 | 1 |
| Resistance to a status (stun, freeze, stone curse, sleep, silence, blind, curse, poison) | 117-124 | +10% to +20% | +15% to +30% | +20% to +40% | +30% to +60% | 1 | 1 | 1 | 6 | 2 |
| Zeny Find (coins are worth more) | 243 | +50% to +100% | +65% to +130% | +80% to +160% | +100% to +200% | 3 | 3 | 3 | 3 | 3 |
| Item Find (better drop chances) | 244 | +20% to +30% | +26% to +39% | +32% to +48% | +40% to +60% | 3 | 3 | 3 | 3 | 3 |
| Shard Find (shards and catalysts drop more often, on top of Item Find) | 238 | +20% to +30% | +26% to +39% | +32% to +48% | +40% to +60% | 3 | 3 | 3 | 3 | 3 |
| Experience | 242 | +10% to +15% | +12% to +18% | +14% to +21% | +16% to +24% | 3 | 3 | 3 | 3 | 3 |
| Skill power: one skill's damage (healing for Heal and Sanctuary) | 15, 35, 36-74 (even), 125-126, 160-162, 165, 185-186, 190-192, 194-203, 206-211, 214-218 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | 4 | 4 | 4 | 2 | 3 |

Skill power rolls only skills of the class line of the player the item drops for, or who crafts or buys it, so a
Knight's drop can name Bowling Bash but never Storm Gust. A first class's skills go to its second classes too, and
Super Novices get the first-class skills they can learn. A class line includes its transcendent class, so a Knight can
find Spiral Pierce before rebirth. Gear made with no player attached never rolls it. The skills, one to seven per
class line:

| Class line | Skills |
|---|---|
| Swordman (and Super Novice) | Bash, Magnum Break |
| Knight | Bowling Bash, Brandish Spear, Spiral Pierce |
| Crusader | Grand Cross, Holy Cross, Shield Boomerang, Shield Chain |
| Mage (and Super Novice) | Fire Bolt, Cold Bolt, Lightning Bolt, Soul Strike |
| Wizard | Storm Gust, Lord of Vermilion, Meteor Storm, Jupitel Thunder, Napalm Vulcan, Heaven's Drive, Earth Spike |
| Sage | Heaven's Drive, Earth Spike |
| Archer | Double Strafe, Arrow Shower |
| Hunter | Blitz Beat, Focused Arrow Strike |
| Bard and Dancer | Arrow Vulcan |
| Acolyte (and Super Novice) | Heal |
| Priest | Sanctuary, Magnus Exorcismus |
| Monk | Asura Strike, Occult Impaction, Throw Spirit Sphere, Raging Thrust, Chain Crush Combo |
| Merchant | Mammonite (Super Novices too), Cart Revolution |
| Blacksmith | Cart Termination |
| Alchemist | Acid Terror, Bomb, Acid Demonstration |
| Assassin | Sonic Blow, Venom Splasher, Soul Destroyer, Meteor Assault |
| Rogue | Back Stab, Sightless Mind, Double Strafe |
| Taekwon | Tornado Kick, Roundhouse Kick |
| Soul Linker | Esma |
| Gunslinger | Desperado, Tracking, Full Buster |
| Ninja | Crimson Fire Petal, Throw Huuma Shuriken, Raging Fire Dragon |

## Charms

Charms, the shadow gear in loot.txt, roll from six pools of their own instead, one per slot. Every family in a charm's
pool has the same weight, and values use the table's ranges for the charm's tier.

| Charm | Slot | Families |
|---|---|---|
| Fang | Shadow weapon | ATK, ATK %, MATK, MATK %, HIT, CRIT, critical damage, damage against a race, size or bosses, magic damage against a race |
| Ward | Shadow shield | DEF, MDEF, Max HP, resistance to an element, race or bosses, resistance to ranged and melee physical damage |
| Heart | Shadow armor | Max HP, Max HP %, Max SP, Max SP %, HP recovery, SP recovery, stats, All Stats |
| Stride | Shadow shoes | FLEE, Perfect Dodge, attack speed, HIT, stats |
| Whisper | Shadow earring | MATK, MATK %, cast time, after-cast delay, SP consumption, healing skills, magic skill damage of an element, Max SP %, SP recovery |
| Star | Shadow pendant | Zeny Find, Item Find, Shard Find, Experience, CRIT, Perfect Dodge, stats |

## Essences

Bonuses only crafting gives (#73). The Artisan makes an Essence from 2 Growth Shards, 1 Ascension Shard and 50 Shard
Dust, and sets it into worn gear that has room for another bonus. It uses one of the item's 4 bonus slots, an item holds
one Essence at most, and uniques, set items and fused items don't take them. Values roll in the crafted range for the
item's tier, from the ranges below; no pool rolls these families, so drops never have them.

| Essence | IDs | Goes into | Bonus | Tier 1 | Tier 2 | Tier 3 | Tier 4 |
|---|---|---|---|---|---|---|---|
| Haste | 232 | Shoes | Movement speed (doesn't stack with Increase AGI: the higher counts) | +4% to +6% | +5% to +7% | +6% to +10% | +8% to +12% |
| Embers | 233 | Weapons | Chance on attack to cast Fire Bolt Lv 5 | 2% to 4% | 3% to 5% | 4% to 6% | 5% to 8% |
| Frost | 234 | Weapons | Chance on attack to cast Cold Bolt Lv 5 | 2% to 4% | 3% to 5% | 4% to 6% | 5% to 8% |
| Storms | 235 | Weapons | Chance on attack to cast Lightning Bolt Lv 5 | 2% to 4% | 3% to 5% | 4% to 6% | 5% to 8% |
| Warding | 236 | Body armor and shields | Chance when hit to cast Kyrie Eleison Lv 5 on the wearer | 2% to 4% | 3% to 5% | 4% to 6% | 5% to 8% |

## Catalysts

A catalyst steers a shard toward a group of bonuses (#73). At the Artisan, after choosing an Awakening, Growth,
Ascension or Turmoil Shard, the player can add one: the bonus the shard adds then has a one in three chance of coming
from the catalyst's group (any of its options the item's pool can roll and doesn't already have), and otherwise rolls
as usual. A Radiant Shard only rerolls values, so it takes no catalyst. The catalyst is used up either way.

| Catalyst | Items | Dropped by | Group |
|---|---|---|---|
| Race (Formless to Dragon) | 60186-60195 | Monsters of that race | Damage and magic damage against the race, resistance to it (97-116, 87-96) |
| Element (Neutral to Undead) | 60196-60205 | Monsters of that element | Damage and magic damage against the element, resistance to it, magic damage of the element and the weapon element (37-75, 25-34, 222-230, 176-184; Neutral has neither of the last two) |
| Offering | 10,000 to 300,000 zeny by item tier | | Experience, Zeny Find, Item Find, Shard Find (242-244, 238) |

Each kill has a 0.3% chance at the monster's race catalyst and the same at its element catalyst, 4% from elites, 15%
from mini-bosses and one of each from MVPs, raised by Item Find and Shard Find. Sizes, bosses and other groups can get
catalysts later.

## Ideas

Not built yet.

- Armor element (official 76-85, named): makes the wearer that element, which can be very strong
- Plus levels to one skill (as some uniques do)

## Elite modifiers

Each elite rolls one modifier, with a 25% chance at a second and then a third (`elite_extra_modifier_chance`). Its
minions share them, and its name shows as many as fit in 23 characters ("Swift Vampiric Orc Warrior" is too long, so
that one shows as "Swift Orc Warrior"), or "Elite <name>" when none fits. Each modifier past the first raises the
pack's experience and drop rates by half again (`elite_modifier_reward_rate`), and the elite's gear drop has at least
one bonus per modifier. The code is `e_elite_modifier` in src/map/mob.hpp.

| Modifier | Effect |
| --- | --- |
| Swift | Moves 50% faster and attacks 33% faster |
| Stoneskin | DEF and MDEF a third of the way to 99, about a third less damage taken |
| Mighty | Attack +50% |
| Vampiric | Heals 20% of the damage it deals |
| Thorned | Returns 20% of melee damage to the attacker |
| Burning | Fire element (attacks and armor); 10% chance on hit to cast Fire Bolt 3 |
| Frigid | Water element; 5% chance on hit to freeze for 3 seconds |
| Shocking | Wind element; 10% chance on hit to cast Lightning Bolt 3 |
| Venomous | Poison element; 15% chance on hit to poison |
| Blinking | Teleports next to whoever hits it from 4 or more cells away, at most every 4 seconds |

Only one of Burning, Frigid, Shocking and Venomous can roll. Their element replaces the monster's own (at level 1), so
an undead or ghost monster loses its usual weaknesses and immunities.

Some maps add a modifier of their own to every elite, on top of the rolled ones and named first. It doesn't count
toward the reward rates.

| Modifier | Maps | Effect |
| --- | --- | --- |
| Possessed | Haunted Woods | Sheds a Wisp at each quarter of its HP lost, up to three. If every Wisp dies before the elite, each looter gets one more gear piece |

Ideas: extra minions, aura modifiers that buff minions, an explosion on death.

## Card fusion

Fusion cards are cards that fit any equipment (db/import/item_db.yml). Only their own monsters drop them, but
npc/custom/loot.txt gives those monsters an extra roll, and npc/custom/fusion.txt fuses weapons with them. Chances are
per kill of one of the card's monsters, before elite and Item Find boosts and on top of its usual 1 in 10,000.

| Fusion card | Card | Chance |
| --- | --- | --- |
| 1 | Poring | 1 in 200 |
| 2 | Fabre | 1 in 220 |
| 3 | Drops | 1 in 250 |
| 4 | Lunatic | 1 in 290 |
| 5 | Chonchon | 1 in 330 |
| 6 | Picky | 1 in 400 |
| 7 | Willow | 1 in 500 |
| 8 | Thief Bug | 1 in 670 |
| 9 | Rocker | 1 in 830 |
| 10 | Hornet | 1 in 1,000 |
| 11 | Baby Desert Wolf | 1 in 1,250 |
| 12 | Roda Frog | 1 in 2,000 |

| Fused weapon | Weapon | Cards | Base | Own bonus (on top of the cards') |
| --- | --- | --- | --- | --- |
| Whisper | Dagger | Poring, Drops, Lunatic | Stiletto | AGI +3, Critical +5, ASPD +5% |
| Valor | One-handed sword | Fabre, Drops, Fabre | Scimitar | VIT +2, Max HP +5%, ATK +15, Bash +20% |
| Kindling | Staff | Drops, Poring, Lunatic | Staff | INT +3, MATK +10%, cast time -5% |
| Gale | Bow | Drops, Drops, Lunatic | Crossbow | DEX +3, ranged damage +5%, ASPD +5% |
| Penance | Mace | Picky, Willow, Chonchon | Morning Star | STR +3, INT +3, heals +10%, +15% vs Undead and Demon |
| Lancefall | Spear | Chonchon, Picky, Thief Bug | Trident | STR +4, ATK +25, +15% vs large, Pierce +25% |
| Ironpalm | Knuckle | Lunatic, Picky, Thief Bug | Finger | STR +3, AGI +3, ASPD +8%, Max SP +60 |
| Encore | Instrument | Willow, Lunatic, Chonchon | Gumoongoh | DEX +3, AGI +2, Musical Strike +30%, Max SP +10% |
| Snarecord | Whip | Willow, Chonchon, Lunatic | Whip (Lv 3) | DEX +3, AGI +2, Slinging Arrow +30%, Max SP +10% |
| Anvilsong | Axe | Picky, Thief Bug, Picky | Buster | STR +4, ATK +30, Cart Revolution +30%, indestructible |
| Kingsbane | Two-handed sword | Rocker, Hornet, Thief Bug | Two-Handed Sword | STR +5, ATK +40, +12% vs all, Bowling Bash +30% |
| Silent Verdict | Katar | Hornet, Rocker | Jamadhar | AGI +4, Critical +10, critical damage +20%, Sonic Blow +20% |
| Grand Treatise | Book | Baby Desert Wolf, Willow, Roda Frog | Tablet | INT +5, MATK +15%, cast time -10%, Max SP +10% |
