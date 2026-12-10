# Cards

A pass over every card that drops, so cards stay worth wanting next to uniques and rolled gear. New effects go in
[db/import/item_db.yml](db/import/item_db.yml) as script overrides, and their client descriptions in `tbl_override` in
[client-patch/SystemEN/itemInfo_C.lua](client-patch/SystemEN/itemInfo_C.lua). 449 cards drop in pre-renewal: 112
from monsters up to level 30, 158 from 31 to 60, 121 from 61 to 80 and 58 above, 84 of them from bosses. The pass
goes in batches, by act and monster level.

## Rules of thumb

- A card is worth about two or three top rolls of its monster's tier, so a carded item clearly beats an uncarded one.
- Not every card just gets bigger numbers. A dull card gets a mechanic that fits its monster: a spell on attack, a
  status, immunity, reflection or a stat threshold.
- Boss and MVP cards come closer to a unique.
- When in doubt, take the stronger version (see the power fantasy pillar in [DESIGN.md](DESIGN.md)). Cards a
  weapon can stack four of, like damage against a race or element, still grow, just less than the rest.
- The fusion cards (1 to 12) change together with the fused weapons that copy their bonuses.

## Drop rates

Every card drops at 0.1% from normal monsters, 0.5% from minibosses and 1% from MVPs (`item_rate_card*` in
[conf/import/battle_conf.txt](conf/import/battle_conf.txt); official rates are 0.01%). The fusion cards' extra chance
in [npc/custom/loot.txt](npc/custom/loot.txt) comes on top.

## Batch 1: Act 1

The cards of Act 1's monsters, fusion cards excepted, and the Moonlight Flower Card, which the Moonlit Lady drops.

| Card | Level | Slot | Was | Now |
|---|---|---|---|---|
| Familiar | 8 | Weapon | 5% Blind, ATK +5 | 10% Blind, 10% chance to drain 5% of damage as HP |
| Skeleton | 10 | Weapon | ATK +10, 2% Stun | ATK +20, 5% Stun |
| Mandragora | 12 | Weapon | +20% against Wind | +25% against Wind, 5% chance to cast Earth Spike 3 |
| Poporing | 14 | Accessory | Detoxify | Detoxify, immune to Poison, -20% Poison damage taken |
| Wormtail | 14 | Accessory | DEX +2 | DEX +4, HIT +5 |
| Boa | 15 | Weapon | 5% Poison, ATK +5 | ATK +10, 10% Poison, 5% chance to cast Envenom 5 |
| Zombie | 15 | Footgear | HP recovery +20% | HP recovery +100%, Max HP +400 |
| Creamy | 16 | Accessory | Teleport 1 | Teleport 1, AGI +2, FLEE +5 |
| Spore | 16 | Accessory | VIT +2 | VIT +4, Poison resistance +50% |
| Andre | 17 | Weapon | ATK +20 | ATK +40 |
| Steel Chonchon | 17 | Armor | -10% Wind damage taken, DEF +2 | -20% Wind damage taken, DEF +4, reflects 5% of melee damage |
| Smokie | 18 | Accessory | Hiding | Hiding, AGI +2, Perfect Dodge +3 |
| Poison Spore | 19 | Accessory | Envenom 3 | Envenom 5, 3% Poison |
| Elder Willow | 20 | Headgear | INT +2 | INT +4, Max SP +80 |
| Vagabond Wolf | 24 | Garment | STR +1 | STR +6, +20% against Brute |
| Bigfoot | 25 | Shield | -30% Insect damage taken | -30% Insect damage taken, Max HP +300 |
| Wolf | 25 | Weapon | ATK +15, Critical +1 | ATK +30, Critical +10 |
| Flora | 26 | Weapon | +20% against Fish | +30% against Fish, +15% against Water |
| Mantis | 26 | Accessory | STR +3 | STR +5, ATK +10 |
| Soldier Skeleton | 29 | Weapon | Critical +9 | Critical +15, critical damage +10% |
| Munak | 30 | Shield | 15% Stone Curse resistance, -5% Earth damage taken, DEF +1 | Immune to Stone Curse, Freeze resistance +50%, -15% Undead damage taken, DEF +2 |
| Archer Skeleton | 31 | Weapon | Ranged damage +10% | Ranged damage +20%, HIT +10 |
| Bongun | 32 | Accessory | 2% chance to cast Bash 1, which knocks back | STR +2, 5% chance to cast Bash 5, which knocks back |
| Dokebi | 33 | Armor | Wind armor, DEF +1 | Wind armor, DEF +2, Max HP +5% |
| Sohee | 33 | Footgear | Max SP +15%, SP recovery +3% | Max SP +20%, SP recovery +30% |
| Giant Whisper | 34 | Garment | FLEE +10; at 80 STR, VIT or LUK: ATK +20, Max HP +3%, Critical +3 | FLEE +20; at 60: ATK +40, Max HP +6%, Critical +6 |
| Horong | 34 | Accessory | Sight | Sight, 5% chance to cast Fire Bolt 3 |
| Moonlight Flower | 36 (MVP) | Footgear | Movement speed +25% | Movement speed +25%, AGI +5, FLEE +10 |

## Batch 2: fusion cards

The twelve fusion cards fit any equipment and are the commonest cards, so they stay mostly stats. Each fused weapon
copies its cards' bonuses, so all thirteen grew with them; their own bonuses didn't change.

| Card | Fusion card | Was | Now |
|---|---|---|---|
| Poring | 1 | LUK +2, Perfect Dodge +1 | LUK +6, Perfect Dodge +6 |
| Fabre | 2 | VIT +1, Max HP +100 | VIT +3, Max HP +300 |
| Drops | 3 | DEX +1, HIT +3 | DEX +3, HIT +10 |
| Lunatic | 4 | LUK +1, Critical +1, Perfect Dodge +1 | LUK +3, Critical +5, Perfect Dodge +2 |
| Chonchon | 5 | AGI +1, FLEE +2 | AGI +4, FLEE +10 |
| Picky | 6 | STR +1, ATK +10 | STR +3, ATK +25 |
| Willow | 7 | Max SP +80 | Max SP +150, SP recovery +25% |
| Thief Bug | 8 | AGI +1 | AGI +6, FLEE +10 |
| Rocker | 9 | DEX +1, ATK +5 | DEX +3, ATK +15 |
| Hornet | 10 | STR +1, ATK +3 | STR +3, ATK +10, 5% Poison |
| Baby Desert Wolf | 11 | INT +1 | INT +4, MATK +5% |
| Roda Frog | 12 | Max HP +400, Max SP +50 | Max HP +800, Max SP +100 |

## Next

- The next level band, monsters 31 to 60, starting with the ones Act 2 will likely use.
