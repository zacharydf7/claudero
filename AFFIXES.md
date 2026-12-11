# Affixes

Every bonus gear can roll, and ideas for more. Rolled bonuses are random options: each is an ID in
[db/import/item_randomopt_db.yml](db/import/item_randomopt_db.yml), and the client names it from
[addrandomoptionnametable.lub](client-patch/data/luafiles514/lua%20files/datainfo/addrandomoptionnametable.lub).
[npc/custom/bonuses.txt](npc/custom/bonuses.txt) groups them into families, each with a value range per item tier and a
weight in each of four pools: melee weapons, ranged weapons (bows, instruments, whips and guns), magic weapons (staves
and books) and armor (everything else). A roll picks a family by weight, then one of its options the item doesn't have
yet. An item's tier, 1 to 4, comes from its base item's shop price (under 5,000, under 20,000, under 45,000, and above).
A Rare item (3 or 4 bonuses) rolls each value twice and keeps the better, so its bonuses lean toward the top of the
ranges. Even the lowest roll should be worth having: no tier rolls a stat below +3.

## In the game

Weights are relative within a pool; a blank means the family isn't in that pool.

| Bonus | IDs | Tier 1 | Tier 2 | Tier 3 | Tier 4 | Melee weapons | Ranged weapons | Magic weapons | Armor |
|---|---|---|---|---|---|---|---|---|---|
| STR, AGI, VIT, INT, DEX, LUK | 3-8 | +3 to +5 | +4 to +7 | +6 to +9 | +8 to +12 | 30 | 30 | 30 | 30 |
| Max HP | 1 | +40 to +90 | +90 to +180 | +180 to +350 | +350 to +600 |  |  |  | 10 |
| Max SP | 2 | +15 to +35 | +30 to +60 | +60 to +100 | +100 to +160 |  |  |  | 6 |
| Max HP | 9 | +3% to +5% | +4% to +7% | +6% to +9% | +8% to +12% |  |  |  | 5 |
| Max SP | 10 | +3% to +5% | +4% to +7% | +6% to +10% | +8% to +13% |  |  | 5 | 4 |
| HP recovery | 11 | +10% to +20% | +15% to +30% | +25% to +40% | +35% to +55% |  |  |  | 3 |
| SP recovery | 12 | +10% to +20% | +15% to +30% | +25% to +40% | +35% to +55% |  |  | 3 | 3 |
| ATK | 17 | +8 to +15 | +15 to +25 | +25 to +40 | +40 to +60 | 10 | 10 |  |  |
| ATK | 13 | +2% to +4% | +3% to +6% | +5% to +8% | +7% to +11% | 5 | 5 |  |  |
| MATK | 19 | +8 to +15 | +15 to +25 | +25 to +40 | +40 to +60 |  |  | 10 |  |
| MATK | 14 | +2% to +4% | +3% to +6% | +5% to +8% | +7% to +11% |  |  | 6 |  |
| HIT | 18 | +5 to +10 | +8 to +15 | +12 to +22 | +18 to +30 | 6 | 6 |  |  |
| CRIT | 24 | +2 to +4 | +3 to +6 | +5 to +8 | +7 to +11 | 6 | 6 |  | 2 |
| Critical damage | 164 | +8% to +15% | +12% to +20% | +16% to +28% | +22% to +35% | 4 | 4 |  |  |
| Attack speed | 16 | +2% to +4% | +3% to +6% | +5% to +8% | +7% to +10% | 5 | 5 |  | 2 |
| Melee physical damage | 219 | +3% to +5% | +4% to +7% | +6% to +10% | +8% to +13% | 4 |  |  |  |
| Ranged physical damage | 166 | +3% to +5% | +4% to +7% | +6% to +10% | +8% to +13% |  | 4 |  |  |
| Damage against a race (Formless, Undead, Brute, Plant, Insect, Fish, Demon, Demi-Human, Angel, Dragon) | 97-106 | +5% to +10% | +8% to +14% | +12% to +18% | +15% to +25% | 10 | 10 |  |  |
| Damage against a size (Small, Medium, Large) | 157-159 | +5% to +10% | +8% to +14% | +12% to +18% | +15% to +25% | 6 | 6 |  |  |
| Damage against an element (Neutral, Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead) | 37, 39, 41, 43, 45, 47, 49, 51, 53, 55 | +5% to +10% | +8% to +14% | +12% to +18% | +15% to +25% | 6 | 6 |  |  |
| Damage against bosses | 148 | +4% to +7% | +6% to +10% | +8% to +14% | +12% to +18% | 3 | 3 |  |  |
| Weapon element (Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead), one at most | 176-184 | yes | yes | yes | yes | 2 | 2 |  |  |
| HP drain: chance to drain 5% of damage dealt as HP | 173 | 1% to 3% | 2% to 4% | 3% to 5% | 4% to 7% | 3 | 3 |  |  |
| SP drain: chance to drain 2% of damage dealt as SP | 174 | 1% to 3% | 2% to 4% | 3% to 5% | 4% to 7% | 2 | 2 |  |  |
| Magic damage against a race (Formless, Undead, Brute, Plant, Insect, Fish, Demon, Demi-Human, Angel, Dragon) | 107-116 | +5% to +10% | +8% to +14% | +12% to +18% | +15% to +25% |  |  | 8 |  |
| Magic damage against a size (Small, Medium, Large) | 187-189 | +5% to +10% | +8% to +14% | +12% to +18% | +15% to +25% |  |  | 4 |  |
| Magic damage against an element (Neutral, Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead) | 57, 59, 61, 63, 65, 67, 69, 71, 73, 75 | +5% to +10% | +8% to +14% | +12% to +18% | +15% to +25% |  |  | 5 |  |
| Magic skill damage of an element (Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead) | 222-230 | +5% to +10% | +8% to +14% | +12% to +18% | +15% to +25% |  |  | 5 |  |
| Magic damage against bosses | 152 | +4% to +7% | +6% to +10% | +8% to +14% | +12% to +18% |  |  | 2 |  |
| Cast time | 170 | -3% to -6% | -5% to -8% | -7% to -11% | -9% to -14% |  |  | 4 | 2 |
| After-cast delay | 171 | -3% to -6% | -5% to -8% | -7% to -11% | -9% to -14% |  |  | 3 | 2 |
| SP consumption | 172 | -3% to -7% | -5% to -9% | -7% to -11% | -9% to -14% | 3 | 3 | 4 | 3 |
| Healing skills | 168 | +4% to +8% | +7% to +12% | +10% to +16% | +14% to +22% |  |  | 3 | 2 |
| DEF | 20 | +2 to +3 | +2 to +4 | +3 to +6 | +4 to +8 |  |  |  | 6 |
| MDEF | 21 | +2 to +3 | +2 to +4 | +3 to +6 | +4 to +8 |  |  |  | 5 |
| FLEE | 22 | +5 to +10 | +8 to +15 | +12 to +22 | +18 to +30 |  |  |  | 6 |
| Perfect Dodge | 23 | +2 to +3 | +2 to +4 | +3 to +6 | +4 to +8 |  |  |  | 3 |
| Resistance to an element (Neutral, Water, Earth, Fire, Wind, Poison, Holy, Shadow, Ghost, Undead) | 25-34 | +5% to +12% | +8% to +16% | +12% to +20% | +15% to +25% |  |  |  | 8 |
| Resistance to a race (Formless, Undead, Brute, Plant, Insect, Fish, Demon, Demi-Human, Angel, Dragon) | 87-96 | +4% to +8% | +6% to +10% | +8% to +14% | +10% to +18% |  |  |  | 6 |
| Resistance to bosses | 150 | +3% to +6% | +5% to +8% | +6% to +10% | +8% to +13% |  |  |  | 2 |
| Resistance to ranged physical damage | 167 | +3% to +6% | +5% to +8% | +6% to +10% | +8% to +13% |  |  |  | 3 |
| Resistance to melee physical damage | 220 | +3% to +6% | +5% to +8% | +6% to +10% | +8% to +13% |  |  |  | 3 |
| Zeny Find (coins are worth more) | 243 | +20% to +50% | +30% to +65% | +40% to +80% | +50% to +100% | 3 | 3 | 3 | 3 |
| Item Find (better drop chances) | 244 | +8% to +20% | +12% to +26% | +16% to +32% | +20% to +40% | 3 | 3 | 3 | 3 |
| Experience | 242 | +4% to +10% | +5% to +12% | +6% to +14% | +8% to +16% | 3 | 3 | 3 | 3 |

## Charms

Charms, the shadow gear in loot.txt, roll from six pools of their own instead, one per slot. Every family in a charm's
pool has the same weight, and values use the table's ranges for the charm's tier.

| Charm | Slot | Families |
|---|---|---|
| Fang | Shadow weapon | ATK, ATK %, MATK, MATK %, HIT, CRIT, critical damage, damage against a race, size or bosses, magic damage against a race |
| Ward | Shadow shield | DEF, MDEF, Max HP, resistance to an element, race or bosses, resistance to ranged and melee physical damage |
| Heart | Shadow armor | Max HP, Max HP %, Max SP, Max SP %, HP recovery, SP recovery, stats |
| Stride | Shadow shoes | FLEE, Perfect Dodge, attack speed, HIT, stats |
| Whisper | Shadow earring | MATK, MATK %, cast time, after-cast delay, SP consumption, healing skills, magic skill damage of an element, Max SP %, SP recovery |
| Star | Shadow pendant | Zeny Find, Item Find, Experience, CRIT, Perfect Dodge, stats |

## Ideas

Not built yet.

- Armor element (official 76-85, named): makes the wearer that element, which can be very strong
- Movement speed
- Autocast a skill on attack or when hit (as some uniques do)
- Plus levels to one skill, or plus damage to one skill (as some uniques do)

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
