# Affixes

Every bonus gear can roll, and ideas for more. Rolled bonuses are random options: each is an ID in
[db/import/item_randomopt_db.yml](db/import/item_randomopt_db.yml), and the client names it from
[addrandomoptionnametable.lub](client-patch/data/luafiles514/lua%20files/datainfo/addrandomoptionnametable.lub).
[npc/custom/bonuses.txt](npc/custom/bonuses.txt) groups them into families, each with a value range per item tier and a
weight in each of five pools: melee weapons, ranged weapons (bows, instruments, whips and guns), magic weapons (staves
and books), accessories and armor (everything else). Every family can roll on any gear, but armor leans defensive and
weapons and accessories lean offensive (#63). HP and SP drain are the exception and stay on weapons: on armor or
accessories, each item's chance and amount would add into one drain, so two items would drain twice as much twice as
often. A roll picks a family by weight, then one of its options the item doesn't have yet. An item's tier, 1 to 6, comes
from the level its base item needs (tier 6 from level 170, tier 5 from level 100, #183) or else from its shop price
(under 5,000, under 20,000, under 45,000, and above). The player's level caps the tier a roll uses: tier 1 up to level
40, 2 up to 70, 3 up to 98, 4 up to 149, 5 up to 199 and 6 from 200. A Rare item (3 or 4 bonuses) rolls
each value twice and keeps the better, so its bonuses lean toward the top of the ranges. Even the lowest roll should be
worth having: no tier rolls a single stat below +5. The ranges below are for drops. A bonus added or rerolled by a
crafting shard rolls from the middle of its range to a quarter past its top (at least 1 past), so a tier 4 STR bonus
that drops at +12 to +24 comes out of crafting at +18 to +30.

## In the game

Weights are relative within a pool; a blank means the family isn't in that pool.

| Bonus | IDs | Tier 1 | Tier 2 | Tier 3 | Tier 4 | Tier 5 | Tier 6 | Melee weapons | Ranged weapons | Magic weapons | Armor | Accessories |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| STR, AGI, VIT, INT, DEX, LUK | 3-8 | +5 to +10 | +7 to +14 | +9 to +18 | +12 to +24 | +15 to +30 | +18 to +36 | 30 | 30 | 30 | 30 | 30 |
| All Stats | 237 | +2 to +4 | +3 to +6 | +4 to +8 | +5 to +10 | +6 to +12 | +8 to +15 | 2 | 2 | 2 | 2 | 2 |
| Max HP | 1 | +150 to +300 | +300 to +600 | +550 to +1,100 | +900 to +1,800 | +1,440 to +2,880 | +2,160 to +4,320 | 2 | 2 | 2 | 12 | 3 |
| Max SP | 2 | +35 to +70 | +60 to +120 | +100 to +200 | +160 to +320 | +256 to +512 | +384 to +768 | 1 | 1 | 3 | 6 | 3 |
| Max HP | 9 | +5% to +10% | +7% to +14% | +9% to +18% | +12% to +24% | +14% to +29% | +17% to +34% | 2 | 2 | 2 | 6 | 3 |
| Max SP | 10 | +5% to +10% | +7% to +14% | +10% to +20% | +13% to +26% | +16% to +31% | +18% to +36% | 1 | 1 | 5 | 4 | 3 |
| HP recovery | 11 | +20% to +40% | +30% to +60% | +40% to +80% | +55% to +110% | +66% to +132% | +77% to +154% | 1 | 1 | 1 | 3 | 1 |
| SP recovery | 12 | +20% to +40% | +30% to +60% | +40% to +80% | +55% to +110% | +66% to +132% | +77% to +154% | 1 | 1 | 3 | 3 | 2 |
| ATK | 17 | +15 to +30 | +25 to +50 | +40 to +80 | +60 to +120 | +96 to +192 | +144 to +288 | 10 | 10 | 1 | 2 | 8 |
| ATK | 13 | +4% to +8% | +6% to +12% | +8% to +16% | +11% to +22% | +13% to +26% | +15% to +31% | 5 | 5 | 1 | 1 | 4 |
| MATK | 19 | +15 to +30 | +25 to +50 | +40 to +80 | +60 to +120 | +96 to +192 | +144 to +288 | 1 | 1 | 10 | 2 | 8 |
| MATK | 14 | +4% to +8% | +6% to +12% | +8% to +16% | +11% to +22% | +13% to +26% | +15% to +31% | 1 | 1 | 6 | 1 | 4 |
| HIT | 18 | +10 to +20 | +15 to +30 | +22 to +44 | +30 to +60 | +48 to +96 | +72 to +144 | 6 | 6 | 1 | 2 | 5 |
| CRIT | 24 | +4 to +8 | +6 to +12 | +8 to +16 | +11 to +22 | +13 to +26 | +15 to +31 | 6 | 6 | 1 | 2 | 5 |
| Critical damage | 164 | +15% to +30% | +20% to +40% | +28% to +56% | +35% to +70% | +42% to +84% | +49% to +98% | 4 | 4 | 1 | 1 | 3 |
| Attack speed | 16 | +4% to +6% | +6% to +9% | +8% to +12% | +10% to +15% | +11% to +16% | +12% to +18% | 5 | 5 | 1 | 2 | 4 |
| Melee physical damage | 219 | +5% to +10% | +7% to +14% | +10% to +20% | +13% to +26% | +16% to +31% | +18% to +36% | 4 | 1 | 1 | 1 | 3 |
| Ranged physical damage | 166 | +5% to +10% | +7% to +14% | +10% to +20% | +13% to +26% | +16% to +31% | +18% to +36% | 1 | 4 | 1 | 1 | 3 |
| Damage against a race (Formless, Undead, Brute, Plant, Insect, Fish, Demon, Demi-Human, Angel, Dragon) | 97-106 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | +30% to +60% | +35% to +70% | 10 | 10 | 1 | 2 | 6 |
| Damage against a size (Small, Medium, Large) | 157-159 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | +30% to +60% | +35% to +70% | 6 | 6 | 1 | 1 | 4 |
| Damage against an element (Neutral, Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead) | 37, 39, 41, 43, 45, 47, 49, 51, 53, 55 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | +30% to +60% | +35% to +70% | 6 | 6 | 1 | 1 | 4 |
| Damage against bosses | 148 | +7% to +14% | +10% to +20% | +14% to +28% | +18% to +36% | +22% to +43% | +25% to +50% | 3 | 3 | 1 | 1 | 2 |
| Weapon element (Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead), one at most | 176-184 | yes | yes | yes | yes | yes | yes | 2 | 2 | 1 | 1 | 1 |
| HP drain: chance to drain 5% of damage dealt as HP | 173 | 3% to 5% | 4% to 6% | 5% to 8% | 7% to 11% | 8% to 12% | 8% to 13% | 3 | 3 | 1 |  |  |
| SP drain: chance to drain 2% of damage dealt as SP | 174 | 3% to 5% | 4% to 6% | 5% to 8% | 7% to 11% | 8% to 12% | 8% to 13% | 2 | 2 | 1 |  |  |
| Life leech: a share of all damage dealt, including spells, healed as HP | 212 | 1% to 2% | 2% to 3% | 2% to 4% | 3% to 5% | 3% to 6% | 4% to 7% | 4 | 4 | 3 | 1 | 3 |
| HP on each kill | 213 | +20 to +40 | +40 to +80 | +70 to +140 | +120 to +240 | +192 to +384 | +288 to +576 | 2 | 2 | 2 | 3 | 2 |
| Magic damage against a race (Formless, Undead, Brute, Plant, Insect, Fish, Demon, Demi-Human, Angel, Dragon) | 107-116 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | +30% to +60% | +35% to +70% | 1 | 1 | 8 | 1 | 5 |
| Magic damage against a size (Small, Medium, Large) | 187-189 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | +30% to +60% | +35% to +70% | 1 | 1 | 4 | 1 | 2 |
| Magic damage against an element (Neutral, Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead) | 57, 59, 61, 63, 65, 67, 69, 71, 73, 75 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | +30% to +60% | +35% to +70% | 1 | 1 | 5 | 1 | 3 |
| Magic skill damage of an element (Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead) | 222-230 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | +30% to +60% | +35% to +70% | 1 | 1 | 5 | 1 | 3 |
| Magic damage against bosses | 152 | +7% to +14% | +10% to +20% | +14% to +28% | +18% to +36% | +22% to +43% | +25% to +50% | 1 | 1 | 2 | 1 | 2 |
| Cast time | 170 | -6% to -9% | -8% to -12% | -11% to -17% | -14% to -21% | -15% to -23% | -17% to -25% | 1 | 1 | 4 | 2 | 3 |
| After-cast delay | 171 | -6% to -9% | -8% to -12% | -11% to -17% | -14% to -21% | -15% to -23% | -17% to -25% | 1 | 1 | 3 | 2 | 3 |
| SP consumption | 172 | -7% to -11% | -9% to -14% | -11% to -17% | -14% to -21% | -15% to -23% | -17% to -25% | 3 | 3 | 4 | 3 | 3 |
| Healing skills | 168 | +8% to +16% | +12% to +24% | +16% to +32% | +22% to +44% | +26% to +53% | +31% to +62% | 1 | 1 | 3 | 2 | 2 |
| Healing received from skills and potions | 169 | +8% to +12% | +10% to +15% | +13% to +20% | +17% to +26% | +20% to +31% | +24% to +36% | 1 | 1 | 1 | 5 | 2 |
| DEF | 20 | +20 to +35 | +30 to +45 | +40 to +60 | +50 to +80 | +80 to +130 | +120 to +190 | 2 | 2 | 2 | 6 | 1 |
| MDEF | 21 | +4 to +7 | +6 to +9 | +8 to +12 | +10 to +16 | +16 to +26 | +24 to +38 | 2 | 2 | 2 | 5 | 1 |
| FLEE | 22 | +10 to +20 | +15 to +30 | +22 to +44 | +30 to +60 | +48 to +96 | +72 to +144 | 1 | 1 | 1 | 6 | 2 |
| Perfect Dodge | 23 | +3 to +5 | +4 to +6 | +6 to +9 | +8 to +12 | +9 to +13 | +10 to +14 | 1 | 1 | 1 | 3 | 2 |
| Resistance to an element (Neutral, Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead) | 25-34 | +12% to +18% | +16% to +24% | +20% to +30% | +25% to +38% | +28% to +42% | +30% to +46% | 2 | 2 | 2 | 8 | 2 |
| Resistance to every element | 193 | +5% to +8% | +7% to +10% | +8% to +12% | +10% to +15% | +11% to +16% | +12% to +18% | 1 | 1 | 1 | 4 | 1 |
| Resistance to a race (Formless, Undead, Brute, Plant, Insect, Fish, Demon, Demi-Human, Angel, Dragon) | 87-96 | +8% to +12% | +10% to +15% | +14% to +21% | +18% to +27% | +20% to +30% | +22% to +32% | 1 | 1 | 1 | 6 | 1 |
| Resistance to bosses | 150 | +6% to +9% | +8% to +12% | +10% to +15% | +13% to +20% | +14% to +22% | +16% to +24% | 1 | 1 | 1 | 2 | 1 |
| Resistance to ranged physical damage | 167 | +6% to +9% | +8% to +12% | +10% to +15% | +13% to +20% | +14% to +22% | +16% to +24% | 1 | 1 | 1 | 3 | 1 |
| Resistance to melee physical damage | 220 | +6% to +9% | +8% to +12% | +10% to +15% | +13% to +20% | +14% to +22% | +16% to +24% | 1 | 1 | 1 | 3 | 1 |
| Damage from monsters | 149 | -3% to -5% | -4% to -6% | -5% to -8% | -7% to -10% | -8% to -11% | -8% to -12% | 1 | 1 | 1 | 3 | 1 |
| Resistance to a status (stun, freeze, stone curse, sleep, silence, blind, curse, poison) | 117-124 | +10% to +20% | +15% to +30% | +20% to +40% | +30% to +60% | +33% to +66% | +36% to +72% | 1 | 1 | 1 | 6 | 2 |
| Zeny Find (coins are worth more) | 243 | +50% to +100% | +65% to +130% | +80% to +160% | +100% to +200% | +120% to +240% | +140% to +280% | 3 | 3 | 3 | 3 | 3 |
| Item Find (better drop chances) | 244 | +20% to +30% | +26% to +39% | +32% to +48% | +40% to +60% | +48% to +72% | +56% to +84% | 3 | 3 | 3 | 3 | 3 |
| Shard Find (shards and catalysts drop more often, on top of Item Find) | 238 | +20% to +30% | +26% to +39% | +32% to +48% | +40% to +60% | +48% to +72% | +56% to +84% | 3 | 3 | 3 | 3 | 3 |
| Experience | 242 | +10% to +15% | +12% to +18% | +14% to +21% | +16% to +24% | +19% to +29% | +22% to +34% | 3 | 3 | 3 | 3 | 3 |
| Skill power: one skill's damage (healing for Heal and Sanctuary) | 15, 35, 36-74 (even), 125-126, 160-162, 165, 185-186, 190-192, 194-203, 206-211, 214-218 | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | +30% to +60% | +35% to +70% | 4 | 4 | 4 | 2 | 3 |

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

## Skill bonuses

The third, fourth and expanded classes' skills (#183) roll seven kinds of bonus, each a family in the table above's
terms: damage, healing (heals only), variable cast time, fixed cast time (rarer), after-cast delay, cooldown and SP
cost. A skill rolls only the kinds that do something for it, judged from db/re/skill_db.yml at its top level: an attack
(or a skill that hits through a helper skill the engine counts as its own), a heal whose healing bonus the engine reads
(not Coluceo Heal or Tuna Belly), at least 0.5 s of cast time, 0.3 s of fixed cast time, 0.5 s of after-cast delay or 1
s of cooldown, and any SP cost. Each option is one skill and one kind, IDs 258 and up, past the client's own (the
patch's enumvar.lub). Like skill power, they roll only for the skill's class line, and a fourth class also rolls its
third class's. The traits roll only for fourth classes. [deploy/skill_affixes/build.py](deploy/skill_affixes/build.py)
writes the options, the client text and the table of skills below from
[deploy/skill_affixes/skills.txt](deploy/skill_affixes/skills.txt).

| Bonus | Tier 1 | Tier 2 | Tier 3 | Tier 4 | Tier 5 | Tier 6 | Melee weapons | Ranged weapons | Magic weapons | Armor | Accessories |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Damage | +10% to +20% | +14% to +28% | +18% to +36% | +25% to +50% | +30% to +60% | +35% to +70% | 4 | 4 | 4 | 2 | 3 |
| Healing | +8% to +16% | +12% to +24% | +16% to +32% | +22% to +44% | +26% to +53% | +31% to +62% | 1 | 1 | 3 | 2 | 2 |
| Cast time | -5% to -10% | -7% to -14% | -9% to -18% | -12% to -24% | -14% to -28% | -16% to -32% | 2 | 2 | 3 | 2 | 2 |
| Fixed cast time | -5% to -10% | -7% to -14% | -9% to -18% | -12% to -24% | -14% to -28% | -16% to -32% | 1 | 1 | 1 | 1 | 1 |
| After-cast delay | -5% to -10% | -7% to -14% | -9% to -18% | -12% to -24% | -14% to -28% | -16% to -32% | 2 | 2 | 2 | 1 | 2 |
| Cooldown | -4% to -8% | -6% to -12% | -8% to -16% | -10% to -20% | -12% to -24% | -14% to -28% | 2 | 2 | 2 | 1 | 2 |
| SP cost | -5% to -10% | -7% to -14% | -10% to -20% | -13% to -26% | -16% to -31% | -18% to -36% | 1 | 1 | 2 | 2 | 2 |
| Fourth-class traits (POW, STA, WIS, SPL, CON, CRT, P.ATK, S.MATK, RES, MRES; IDs 981-990) | +1 to +2 | +1 to +2 | +1 to +3 | +2 to +4 | +2 to +5 | +3 to +6 | 3 | 3 | 3 | 3 | 3 |

<!-- Skill bonuses (#183): generated by deploy/skill_affixes/build.py -->
| Class line | Skills (kinds) |
|---|---|
| Rune Knight | Sonic Wave (damage, after-cast delay, cooldown, SP cost); Hundred Spear (damage, after-cast delay, cooldown, SP cost); Wind Cutter (damage, after-cast delay, SP cost); Ignition Break (damage, cast time, cooldown, SP cost); Dragon Breath (damage, cast time, fixed cast time, after-cast delay, SP cost) |
| Royal Guard | Cannon Spear (damage, cooldown, SP cost); Banishing Point (damage, SP cost); Over Brand (damage, fixed cast time, after-cast delay, SP cost); Ray of Genesis (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Shield Press (damage, cooldown, SP cost) |
| Warlock | Comet (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Crimson Rock (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Jack Frost (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Chain Lightning (damage, cast time, fixed cast time, after-cast delay, SP cost); Soul Expansion (damage, cast time, after-cast delay, SP cost); Hell Inferno (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost) |
| Sorcerer | Psychic Wave (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Varetyr Spear (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Diamond Dust (damage, cast time, after-cast delay, cooldown, SP cost); Earth Grave (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Cloud Kill (damage, cast time, after-cast delay, cooldown, SP cost) |
| Ranger | Arrow Storm (damage, cast time, fixed cast time, cooldown, SP cost); Aimed Bolt (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Cluster Bomb (damage, SP cost); Warg Strike (damage, SP cost); Warg Bite (damage, after-cast delay, cooldown, SP cost) |
| Minstrel and Wanderer | Severe Rainstorm (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Reverberation (damage, cast time, fixed cast time, after-cast delay, SP cost); Metallic Sound (damage, cast time, after-cast delay, cooldown, SP cost); Great Echo (damage, cast time, fixed cast time, cooldown, SP cost) |
| Arch Bishop | Adoramus (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Judex (damage, cast time, fixed cast time, after-cast delay, SP cost); Duple Light (damage, cast time, fixed cast time, after-cast delay, SP cost); Highness Heal (healing, cast time, after-cast delay, cooldown, SP cost); Coluceo Heal (cast time, cooldown, SP cost) |
| Sura | Tiger Cannon (damage, cast time, after-cast delay, cooldown, SP cost); Knuckle Arrow (damage, after-cast delay, SP cost); Sky Net Blow (damage, after-cast delay, SP cost); Rampage Blaster (damage, after-cast delay, cooldown, SP cost); Fallen Empire (damage, SP cost); Gate of Hell (damage, cast time, after-cast delay, SP cost) |
| Mechanic | Arm Cannon (damage, cast time, after-cast delay, SP cost); Axe Tornado (damage, after-cast delay, cooldown, SP cost); Power Swing (damage, after-cast delay, SP cost); Vulcan Arm (damage, SP cost); Flame Launcher (damage, cast time, fixed cast time, after-cast delay, SP cost); Boost Knuckle (damage, SP cost) |
| Genetic | Cart Tornado (damage, after-cast delay, cooldown, SP cost); Cart Cannon (damage, cast time, after-cast delay, SP cost); Crazy Weed (damage, cast time, after-cast delay, cooldown, SP cost); Spore Explosion (damage, cast time, after-cast delay, cooldown, SP cost); Demonic Fire (damage, cast time, after-cast delay, cooldown, SP cost); Cart Boost (cast time, after-cast delay, SP cost) |
| Guillotine Cross | Cross Impact (damage, after-cast delay, SP cost); Rolling Cutter (damage, SP cost); Cross Ripper Slasher (damage, SP cost); Counter Slash (damage, after-cast delay, SP cost); Dark Illusion (damage, after-cast delay) |
| Shadow Chaser | Triangle Shot (damage, SP cost); Fatal Menace (damage, after-cast delay, SP cost); Feint Bomb (damage, cast time, cooldown, SP cost) |
| Star Emperor | Solar Burst (damage, after-cast delay, SP cost); Full Moon Kick (damage, cooldown, SP cost); New Moon Kick (damage, cast time, fixed cast time, cooldown, SP cost); Falling Star (cast time, fixed cast time, SP cost); Nova Explosion (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost) |
| Soul Reaper | Espa (damage, cast time, fixed cast time, SP cost); Esha (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Eswhoo (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Curse Explosion (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Soul Explosion (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost) |
| Rebellion | Fire Dance (damage, after-cast delay, SP cost); Hammer of God (damage, after-cast delay, cooldown, SP cost); Fire Rain (damage, after-cast delay, cooldown, SP cost); Round Trip (damage, after-cast delay, cooldown, SP cost); Dragon Tail (damage, cast time, after-cast delay, cooldown, SP cost); Banishing Buster (damage, cast time, fixed cast time, cooldown, SP cost) |
| Kagerou and Oboro | Kunai Splash (damage, after-cast delay, SP cost); Cross Slash (Kagerou and Oboro) (damage, cooldown, SP cost); Swirling Petal (damage, cast time, after-cast delay, cooldown, SP cost); Rapid Throw (damage, cast time, cooldown, SP cost); Kunai Explosion (damage, cast time, after-cast delay, cooldown, SP cost) |
| Summoner | Picky Peck (damage, cast time, after-cast delay, SP cost); Lunatic Carrot Beat (damage, fixed cast time, after-cast delay, cooldown, SP cost); Scar of Tarou (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Catnip Meteor (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Tuna Belly (fixed cast time, after-cast delay, cooldown, SP cost) |
| Dragon Knight | Hack and Slasher (damage, SP cost); Dragonic Breath (damage, cast time, fixed cast time, SP cost); Storm Slash (damage, after-cast delay, SP cost); Madness Crusher (damage, fixed cast time, after-cast delay, SP cost); Servant Weapon Phantom (damage, fixed cast time, SP cost) |
| Imperial Guard | Grand Judgement (damage, cast time, fixed cast time, SP cost); Shield Shooting (damage, cast time, fixed cast time, after-cast delay, SP cost); Cross Rain (damage, cast time, fixed cast time, cooldown, SP cost); Overslash (damage, fixed cast time, after-cast delay, SP cost); Radiant Spear (damage, cast time, fixed cast time, after-cast delay, SP cost) |
| Arch Mage | Crystal Impact (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Rock Down (damage, cast time, fixed cast time, after-cast delay, SP cost); Storm Cannon (damage, cast time, fixed cast time, after-cast delay, SP cost); Soul Vulcan Strike (damage, cast time, fixed cast time, after-cast delay, SP cost); Destructive Hurricane (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost) |
| Elemental Master | Diamond Storm (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Lightning Land (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Venom Swamp (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Conflagration (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Terra Drive (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost) |
| Windhawk | Gale Storm (damage, cast time, fixed cast time, SP cost); Crescive Bolt (damage, cast time, fixed cast time, after-cast delay, SP cost); Hawk Rush (damage, SP cost); Hawk Boomerang (damage, cast time, fixed cast time, after-cast delay, SP cost) |
| Troubadour and Trouvere | Metallic Fury (damage, after-cast delay, SP cost); Rose Blossom (damage, cast time, fixed cast time, SP cost); Rhythm Shooting (damage, cast time, SP cost); Sound Blend (damage, cast time, SP cost) |
| Cardinal | Petitio (damage, after-cast delay, SP cost); Framen (damage, cast time, fixed cast time, after-cast delay, SP cost); Arbitrium (damage, cast time, fixed cast time, after-cast delay, SP cost); Dilectio Heal (healing, fixed cast time, after-cast delay, SP cost); Mediale Votum (healing, cast time, fixed cast time, cooldown, SP cost) |
| Inquisitor | Oleum Sanctum (damage, cooldown, SP cost); Massive Flame Blaster (damage, after-cast delay, cooldown, SP cost); Explosion Blaster (damage, after-cast delay, SP cost); First Brand (damage, SP cost); Second Flame (damage, SP cost); Third Punish (damage, after-cast delay, SP cost) |
| Meister | Axe Stomp (damage, after-cast delay, SP cost); Rush Quake (damage, cooldown, SP cost); Spark Blaster (damage, cast time, fixed cast time, SP cost); Triple Laser (damage, cast time, fixed cast time, SP cost); Mighty Smash (damage, after-cast delay, SP cost) |
| Biolo | Acidified Zone Water (damage, cast time, fixed cast time, SP cost); Explosive Powder (damage, SP cost); Mayhemic Thorns (damage, cast time, fixed cast time, SP cost); Dust Explosion (damage, after-cast delay, SP cost) |
| Shadow Cross | Savage Impact (damage, SP cost); Eternal Slash (damage, after-cast delay, SP cost); Impact Crater (damage, cooldown, SP cost); Cross Slash (Shadow Cross) (damage, after-cast delay, cooldown, SP cost); Dancing Knife (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost) |
| Abyss Chaser | Abyss Dagger (damage, after-cast delay, SP cost); Unlucky Rush (damage, after-cast delay, SP cost); Chain Reaction Shot (damage, cast time, fixed cast time, cooldown, SP cost); From the Abyss (damage, cooldown, SP cost); Deft Stab (damage, after-cast delay, SP cost) |
| Sky Emperor | Rising Sun (damage, after-cast delay); Noon Blast (damage, after-cast delay, SP cost); Sunset Blast (damage, after-cast delay, SP cost); Rising Moon (damage, after-cast delay); Midnight Kick (damage, cast time, fixed cast time, SP cost); Dawn Break (damage, cast time, fixed cast time, SP cost) |
| Soul Ascetic | Exorcism of Malicious Soul (damage, cast time, fixed cast time, cooldown, SP cost); Talisman of Black Tortoise (damage, cast time, fixed cast time, SP cost); Talisman of Red Phoenix (damage, cast time, fixed cast time, SP cost); Talisman of White Tiger (damage, cast time, fixed cast time, SP cost); Talisman of Blue Dragon (damage, cast time, fixed cast time, SP cost) |
| Night Watch | The Vigilante at Night (damage, fixed cast time, after-cast delay, SP cost); Only One Bullet (damage, fixed cast time, after-cast delay, SP cost); Spiral Shooting (damage, fixed cast time, after-cast delay, SP cost); Magazine for One (damage, fixed cast time, after-cast delay, SP cost); Wild Fire (damage, fixed cast time, after-cast delay, SP cost); Basic Grenade (damage, fixed cast time, SP cost) |
| Shinkiro and Shiranui | Shadow Hunting (damage, SP cost); Huuma Shuriken: Construct (damage, cast time, fixed cast time, SP cost); Dark Dragon: Nightmare (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Mirage (damage, cast time, fixed cast time, cooldown, SP cost); Kunai: Rotation (damage, after-cast delay, cooldown, SP cost) |
| Hyper Novice | Double Bowling Bash (damage, fixed cast time, after-cast delay, SP cost); Mega Sonic Blow (damage, after-cast delay, SP cost); Spiral Pierce Max (damage, cast time, fixed cast time, after-cast delay, SP cost); Jupitel Thunderstorm (damage, cast time, fixed cast time, after-cast delay, cooldown, SP cost); Jack Frost Nova (damage, cast time, fixed cast time, cooldown, SP cost); Napalm Vulcan Strike (damage, cast time, fixed cast time, after-cast delay, SP cost) |
| Spirit Handler | Hogogong Strike (damage, fixed cast time, SP cost); Hyunrok Cannon (damage, cast time, fixed cast time, SP cost); Chulho Sonic Claw (damage, after-cast delay, SP cost); Howling of Chulho (damage, fixed cast time, cooldown, SP cost) |

<!-- End of the generated skill bonuses -->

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
one Essence at most, and uniques, set items and mythics don't take them. Values roll in the crafted range for the
item's tier, from the ranges below; no pool rolls these families, so drops never have them.

| Essence | IDs | Goes into | Bonus | Tier 1 | Tier 2 | Tier 3 | Tier 4 | Tier 5 | Tier 6 |
|---|---|---|---|---|---|---|---|---|---|
| Haste | 232 | Shoes | Movement speed (doesn't stack with Increase AGI: the higher counts) | +4% to +6% | +5% to +7% | +6% to +10% | +8% to +12% | +9% to +13% | +10% to +14% |
| Embers | 233 | Weapons | Chance on attack to cast Fire Bolt Lv 5 | 2% to 4% | 3% to 5% | 4% to 6% | 5% to 8% | 6% to 9% | 6% to 10% |
| Frost | 234 | Weapons | Chance on attack to cast Cold Bolt Lv 5 | 2% to 4% | 3% to 5% | 4% to 6% | 5% to 8% | 6% to 9% | 6% to 10% |
| Storms | 235 | Weapons | Chance on attack to cast Lightning Bolt Lv 5 | 2% to 4% | 3% to 5% | 4% to 6% | 5% to 8% | 6% to 9% | 6% to 10% |
| Warding | 236 | Body armor and shields | Chance when hit to cast Kyrie Eleison Lv 5 on the wearer | 2% to 4% | 3% to 5% | 4% to 6% | 5% to 8% | 6% to 9% | 6% to 10% |

## Catalysts

A catalyst steers a shard toward a group of bonuses (#73). At the Artisan, after choosing an Awakening, Growth,
Ascension or Turmoil Shard, the player can add one: the bonus the shard adds then has a one in three chance of coming
from the catalyst's group (any of its options the item's pool can roll and doesn't already have), and otherwise rolls
as usual. A Radiant Shard only rerolls values, so it takes no catalyst. The catalyst is used up either way.

Two catalysts can go in together (#233). Two of the same raise the chance to two in three. A Skill Catalyst with an
element's keeps one in three, but only for its skills of that element: Force and Fire together aim at the class line's
fire skills. A skill's element is the one it attacks or heals with (.SkillElement$, from deploy/skill_affixes/build.py).
No other pair goes together, and neither does one whose group has nothing the item can still take.

Three of an Awakening, Growth, Ascension or Turmoil Shard find three different bonuses instead of adding one, each with
the catalysts' chance, and the player picks one or none. A Turmoil Shard's bonus to lose is drawn first, so it shows
with the three. The pick is saved with the character and waits, in the game or on the portal, and until it's settled no
other shard can be used and no job that changes the piece's bonuses or replaces it (Essences, attuning, re-forging,
moving a bonus, Temporal Boots, Moonlit and Ambered pieces) can be done.

| Catalyst | Items | Dropped by | Group |
|---|---|---|---|
| Race (Formless to Dragon) | 60186-60195 | Monsters of that race | Damage and magic damage against the race, resistance to it (97-116, 87-96) |
| Element (Neutral to Undead) | 60196-60205 | Monsters of that element | Damage and magic damage against the element, resistance to it, magic damage of the element and the weapon element (37-75, 25-34, 222-230, 176-184; Neutral has neither of the last two) |
| Force Skill | 60406 | Elites, mini-bosses and MVPs | Skill damage, skill healing and skill power, of the receiver's class line only (#183) |
| Flow Skill | 60407 | Elites, mini-bosses and MVPs | Skill cast time, fixed cast time, after-cast delay, cooldown and SP cost, of the receiver's class line only (#183) |
| Offering | 10,000 to 1,000,000 zeny by item tier | | Experience, Zeny Find, Item Find, Shard Find (242-244, 238) |

Each kill has a 0.3% chance at the monster's race catalyst and the same at its element catalyst, 4% from elites, 15%
from mini-bosses and one of each from MVPs, raised by Item Find and Shard Find. Elites, mini-bosses and MVPs also drop
a Skill Catalyst, Force or Flow, at their race catalyst's chance. Sizes, bosses and other groups can get catalysts
later.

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
| Overgrown | Greenwood Road | 20% more HP and 20% slower, with 3 extra Clovers and twice an elite's usual chance at a unique. Half as many elites spawn there |
| Sporebound | Spore Hollow | Drops 3 extra Glowcaps and 5 Spore Caps, and leaves a spore cloud where it dies: 2 seconds in it puts you to Sleep |

Ideas: extra minions, aura modifiers that buff minions, an explosion on death.

