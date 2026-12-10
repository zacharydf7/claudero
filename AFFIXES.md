# Affixes

Every bonus gear can roll, and ideas for more. Rolled bonuses are random options: each is an ID in
[db/import/item_randomopt_db.yml](db/import/item_randomopt_db.yml) with a value range in
[npc/custom/bonuses.txt](npc/custom/bonuses.txt), which also sets the weapon and armor pools. The client names each
ID from its random option name table; IDs the official table doesn't name get a name in
[addrandomoptionnametable.lub](client-patch/data/luafiles514/lua%20files/datainfo/addrandomoptionnametable.lub).

## In the game

| ID | Bonus | Range | Weapons | Armor |
|---|---|---|---|---|
| 1 | Max HP | +10 to +50 | | yes |
| 2 | Max SP | +5 to +20 | | yes |
| 3-8 | STR, AGI, VIT, INT, DEX, LUK | +1 to +3 | yes | yes |
| 17 | ATK | +2 to +10 | yes | |
| 18 | HIT | +2 to +8 | yes | |
| 19 | MATK | +2 to +10 | yes | |
| 20 | DEF | +1 to +3 | | yes |
| 21 | MDEF | +1 to +3 | | yes |
| 22 | FLEE | +2 to +8 | | yes |
| 24 | CRIT | +1 to +3 | yes | |
| 103 | Zeny Find (coins are worth more) | +10% to +40% | yes | yes |
| 104 | Item Find (better drop chances) | +5% to +20% | yes | yes |
| 105 | Experience | +3% to +10% | yes | yes |
| 172 | SP Consumption reduction | -2% to -6% | yes | yes |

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
