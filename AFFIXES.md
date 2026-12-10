# Affixes

Every bonus gear can roll, and ideas for more. Rolled bonuses are random options: each is an ID in
[db/import/item_randomopt_db.yml](db/import/item_randomopt_db.yml) with a value range per item tier in
[npc/custom/bonuses.txt](npc/custom/bonuses.txt), which also sets the weapon and armor pools. An item's tier, 1 to 4,
comes from its base item's shop price (under 5,000, under 20,000, under 45,000, and above). The client names each
ID from its random option name table; IDs the official table doesn't name get a name in
[addrandomoptionnametable.lub](client-patch/data/luafiles514/lua%20files/datainfo/addrandomoptionnametable.lub).

## In the game

| ID | Bonus | Tier 1 | Tier 2 | Tier 3 | Tier 4 | Weapons | Armor |
|---|---|---|---|---|---|---|---|
| 1 | Max HP | +10 to +50 | +40 to +120 | +100 to +250 | +200 to +450 | | yes |
| 2 | Max SP | +5 to +20 | +15 to +40 | +30 to +70 | +50 to +110 | | yes |
| 3-8 | STR, AGI, VIT, INT, DEX, LUK | +1 to +3 | +2 to +4 | +3 to +6 | +4 to +8 | yes | yes |
| 17 | ATK | +2 to +10 | +6 to +16 | +12 to +25 | +20 to +35 | yes | |
| 18 | HIT | +2 to +8 | +5 to +12 | +8 to +16 | +12 to +22 | yes | |
| 19 | MATK | +2 to +10 | +6 to +16 | +12 to +25 | +20 to +35 | yes | |
| 20 | DEF | +1 to +3 | +1 to +4 | +2 to +5 | +3 to +7 | | yes |
| 21 | MDEF | +1 to +3 | +2 to +4 | +3 to +6 | +4 to +8 | | yes |
| 22 | FLEE | +2 to +8 | +5 to +12 | +8 to +16 | +12 to +22 | | yes |
| 24 | CRIT | +1 to +3 | +2 to +4 | +3 to +6 | +4 to +8 | yes | |
| 103 | Zeny Find (coins are worth more) | +10% to +40% | +20% to +55% | +30% to +70% | +40% to +90% | yes | yes |
| 104 | Item Find (better drop chances) | +5% to +20% | +8% to +24% | +12% to +28% | +15% to +35% | yes | yes |
| 105 | Experience | +3% to +10% | +4% to +12% | +5% to +14% | +6% to +16% | yes | yes |
| 172 | SP Consumption reduction | -2% to -6% | -3% to -6% | -3% to -7% | -4% to -8% | yes | yes |

## Ideas

Not built yet. The official renewal options marked "named" already have client names, so they need only a server
entry and a range.

- Cast time reduction (official 170, named)
- After-cast delay reduction (official 171, named)
- HP or SP drain on hit (official 173 and 174, named)
- Elemental weapon: fire, water, wind, earth, holy, shadow and so on (official 175-184, named)
- Damage against a race, size or element (named)
- Resistance to a race or element (named)
- Max HP or Max SP percent, HP or SP regeneration (named)
- Attack speed percent (named)
- Healing received or given (official HEAL_VALUE, HEAL_MODIFY_PERCENT, named)
- Movement speed
- Autocast a skill on attack or when hit (as some uniques do)
- Plus levels to one skill, or plus damage to one skill (as some uniques do)

## Elite modifiers

Planned modifiers for elite monsters (see DESIGN.md), shown in their names:

- Swift: faster movement and attacks
- Stoneskin: higher defense
- Fire Enchanted: fire element attacks
- Vampiric: life steal
- Teleporting
