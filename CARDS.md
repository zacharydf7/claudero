# Cards

A pass over every card that drops, so cards stay worth wanting next to uniques and rolled gear. New effects go in
[db/import/item_db.yml](db/import/item_db.yml) as script overrides, and their client descriptions in `tbl_override` in
[client-patch/SystemEN/itemInfo_C.lua](client-patch/SystemEN/itemInfo_C.lua). 449 cards drop in pre-renewal: 112
from monsters up to level 30, 158 from 31 to 60, 121 from 61 to 80 and 58 above, 84 of them from bosses. The pass
goes in batches, by act and monster level.

## Rules of thumb

Cards follow the power fantasy pillar in [DESIGN.md](DESIGN.md): characters should get strong and feel strong, and
when in doubt a card takes the stronger version.

- A card is worth about two or three top rolls of its monster's tier, so a carded item clearly beats an uncarded one.
- Not every card just gets bigger numbers. A dull card gets a mechanic that fits its monster: a spell on attack, a
  heal or buff when hit, a burst of speed, immunity, reflection or a stat threshold.
- Procs fire often enough to notice, usually 10% to 15%, at skill levels that matter.
- Old downsides go, like Ghostring's slower HP recovery or Vitata's SP cost.
- Boss and MVP cards come closer to a unique.
- Damage against a race or element, which a weapon can stack four of, goes to about 30%.
- The fusion cards (1 to 12) change together with the fused weapons that copy their bonuses.

## Drop rates

Every card drops at 0.1% from normal monsters, 0.5% from minibosses and 1% from MVPs (`item_rate_card*` in
[conf/import/battle_conf.txt](conf/import/battle_conf.txt); official rates are 0.01%). The fusion cards' extra chance
in [npc/custom/loot.txt](npc/custom/loot.txt) comes on top.

## Reworked cards

Every card from monsters up to level 21, the rest of Act 1's, and the Moonlight Flower Card, which the Moonlit Lady
(level 36) drops. Level is the lowest level of a monster that drops it.

| Card | Level | Slot | Was | Now |
|---|---|---|---|---|
| Mastering | 2 | Garment | LUK +1 | LUK +8; Perfect Dodge +8; FLEE +15 |
| Pupa | 2 | Armor | Max HP +700 | Max HP +1500; DEF +4 |
| Peco Peco Egg | 3 | Weapon | +20% against Formless | Damage against Formless monsters +30% |
| Santa Poring | 3 | Weapon | +20% against Shadow | Damage against Shadow monsters +30%; Damage against Undead monsters +15% |
| Andre Egg | 4 | Shield | Max HP +5% | Max HP +12% |
| Picky Egg | 4 | Armor | VIT +1, Max HP +100 | VIT +5; Max HP +500; Natural HP recovery +30% |
| Thief Bug Egg | 4 | Shield | Max HP +400 | Max HP +1000 |
| Condor | 5 | Garment | FLEE +10 | FLEE +25 |
| Eclipse | 6 | Garment | VIT +1 | VIT +8; Max HP +15% |
| Savage Babe | 7 | Weapon | 5% Stun | ATK +15; 15% chance to Stun the target on attack |
| Dragon Fly | 8 | Garment | AGI +1 | AGI +8; ASPD +8% |
| Familiar | 8 | Weapon | 5% Blind, ATK +5 | ATK +10; 10% chance to Blind the target on attack; 15% chance to drain 5% of damage dealt as HP |
| Antonio | 10 | Armor | When hit, 5% chance to cast Teleport | Max HP +500; When hit, 10% chance to cast Heal level 5 on yourself |
| Female Thief Bug | 10 | Weapon | AGI +1, FLEE +1 | AGI +4; 5% chance on attack to gain ASPD +25% for 5 seconds |
| Plankton | 10 | Weapon | 5% Sleep, ATK +5 | ATK +20; 15% chance to put the target to Sleep on attack |
| Skeleton | 10 | Weapon | ATK +10, 2% Stun | ATK +30; 10% chance to Stun the target on attack |
| Toad | 10 | Garment | Perfect Dodge +1 | LUK +6; Perfect Dodge +10 |
| Kukre | 11 | Accessory | AGI +2 | AGI +5; FLEE +8 |
| Tarou | 11 | Accessory | STR +2 | STR +5; ATK +10 |
| Mandragora | 12 | Weapon | +20% against Wind | Damage against Wind monsters +30%; 10% chance to cast Earth Spike level 5 on attack |
| Ambernite | 13 | Shield | DEF +2 | DEF +6; Damage taken from melee physical attacks -15% |
| Hydra | 14 | Weapon | +20% against Demi-Human | Damage against Demi-Human monsters and players +30% |
| Poporing | 14 | Accessory | Detoxify | Enables Detoxify; Immune to Poison; Damage taken from Poison attacks -25% |
| Wormtail | 14 | Accessory | DEX +2 | DEX +5; HIT +10 |
| Boa | 15 | Weapon | 5% Poison, ATK +5 | ATK +15; 15% chance to Poison the target on attack; 10% chance to cast Envenom level 10 on attack |
| Marin | 15 | Accessory | Jellopy and Poring drops | LUK +4; Max HP +500; Resistance to Freeze +50% |
| Shell Fish | 15 | Weapon | ATK +5, +30% against Crabs | ATK +25; Damage against Water monsters +15% |
| Zombie | 15 | Footgear | HP recovery +20% | Max HP +500; Natural HP recovery +100%; Gain 50 HP for each monster you kill |
| Creamy | 16 | Accessory | Teleport 1 | Enables Teleport level 1; AGI +3; FLEE +8 |
| Spore | 16 | Accessory | VIT +2 | VIT +5; Resistance to Poison +50% |
| Stainer | 16 | Headgear | 20% Silence resistance, DEF +1 | Resistance to Silence +60%; DEF +3; MDEF +3 |
| Andre | 17 | Weapon | ATK +20 | ATK +50 |
| Coco | 17 | Headgear | 20% Sleep resistance, DEF +1 | Resistance to Sleep +60%; DEF +3; AGI +3 |
| Muka | 17 | Accessory | HP recovery +10% | Natural HP recovery +50%; Max HP +300 |
| Rafflesia | 17 | Shield | -30% Fish damage taken | Damage taken from Fish monsters -35%; Damage taken from Water attacks -15% |
| Steel Chonchon | 17 | Armor | -10% Wind damage taken, DEF +2 | Damage taken from Wind attacks -25%; DEF +6; Reflects 10% of melee physical damage taken |
| Aster | 18 | Weapon | ATK +5, +30% against Crabs | ATK +20; Critical +8 |
| Ghostring | 18 | Armor | Ghost armor, HP recovery -25% | Armor becomes Ghost element; FLEE +20; Max HP +10% |
| Horn | 18 | Shield | -35% ranged damage taken | Damage taken from ranged physical attacks -40%; DEF +3 |
| Martin | 18 | Headgear | 20% Blind resistance, DEF +1 | Resistance to Blind +60%; DEF +3; HIT +8 |
| Smokie | 18 | Accessory | Hiding | Enables Hiding; AGI +3; Perfect Dodge +4 |
| Vocal | 18 | Garment | MDEF +3 | MDEF +8; Max SP +150 |
| Male Thief Bug | 19 | Footgear | AGI +2 | AGI +5; FLEE +10 |
| Peco Peco | 19 | Armor | Max HP +10% | Max HP +20% |
| Poison Spore | 19 | Accessory | Envenom 3 | Enables Envenom level 10; 5% chance to Poison the target on attack |
| Vadon | 19 | Weapon | +20% against Fire | Damage against Fire monsters +30% |
| Yoyo | 19 | Accessory | Perfect Dodge +5, AGI +1 | Perfect Dodge +8; AGI +4 |
| Angeling | 20 | Armor | Holy armor | Armor becomes Holy element; Max HP +15%; When hit, 5% chance to cast Heal level 10 on yourself |
| Crab | 20 | Weapon | ATK +5, +30% against Aster | ATK +25; Damage against Fish monsters +15% |
| Elder Willow | 20 | Headgear | INT +2 | INT +5; Max SP +150 |
| Vitata | 20 | Accessory | Heal 1, SP costs +25% | Enables Heal level 5 |
| Dustiness | 21 | Garment | -30% Wind damage taken, FLEE +5 | Damage taken from Wind attacks -40%; FLEE +15 |
| Marina | 21 | Weapon | 5% Freeze, ATK +5 | ATK +20; 15% chance to Freeze the target on attack |
| Orc Baby | 21 | Garment | -10% Neutral damage taken, FLEE +10 (more at +9) | Damage taken from Neutral attacks -15%; FLEE +20; At refine +9 or higher: Neutral damage taken -20% and FLEE +25 instead |
| Raggler | 21 | Footgear | STR +1, VIT +1 | STR +4; VIT +4 |
| Vagabond Wolf | 24 | Garment | STR +1 | STR +8; Damage against Brute monsters +25% |
| Bigfoot | 25 | Shield | -30% Insect damage taken | Damage taken from Insect monsters -35%; Max HP +600 |
| Wolf | 25 | Weapon | ATK +15, Critical +1 | ATK +40; Critical +15 |
| Flora | 26 | Weapon | +20% against Fish | Damage against Fish monsters +40%; Damage against Water monsters +20% |
| Mantis | 26 | Accessory | STR +3 | STR +6; ATK +15 |
| Soldier Skeleton | 29 | Weapon | Critical +9 | Critical +20; Critical damage +20% |
| Munak | 30 | Shield | 15% Stone Curse resistance, -5% Earth damage taken, DEF +1 | Immune to Stone Curse and Freeze; Damage taken from Undead monsters -20%; DEF +3 |
| Archer Skeleton | 31 | Weapon | Ranged damage +10% | Ranged physical damage +25%; HIT +15 |
| Bongun | 32 | Accessory | 2% chance to cast Bash 1, which knocks back | STR +3; 8% chance to cast Bash level 10 on attack; Bash pushes the target back 5 cells |
| Dokebi | 33 | Armor | Wind armor, DEF +1 | Armor becomes Wind element; DEF +4; Max HP +10% |
| Sohee | 33 | Footgear | Max SP +15%, SP recovery +3% | Max SP +25%; Natural SP recovery +50% |
| Giant Whisper | 34 | Garment | FLEE +10; at 80 STR, VIT or LUK: ATK +20, Max HP +3%, Critical +3 | FLEE +25; With base STR 60 or more: ATK +50; With base VIT 60 or more: Max HP +10%; With base LUK 60 or more: Critical +10 |
| Horong | 34 | Accessory | Sight | Enables Sight; 8% chance to cast Fire Bolt level 5 on attack |
| Moonlight Flower | 36 | Footgear | Movement speed +25% | Movement speed +25%; AGI +8; FLEE +20; When hit, 5% chance to cast Increase AGI level 10 on yourself |

## Fusion cards

The twelve fusion cards fit any equipment and are the commonest cards, so they stay mostly stats. Each fused weapon
copies its cards' bonuses, so all thirteen grew with them; their own bonuses didn't change.

| Card | Fusion card | Was | Now |
|---|---|---|---|
| Poring | 1 | LUK +2, Perfect Dodge +1 | LUK +6; Perfect Dodge +6 |
| Fabre | 2 | VIT +1, Max HP +100 | VIT +4; Max HP +400 |
| Drops | 3 | DEX +1, HIT +3 | DEX +4; HIT +12 |
| Lunatic | 4 | LUK +1, Critical +1, Perfect Dodge +1 | LUK +4; Critical +6; Perfect Dodge +3 |
| Chonchon | 5 | AGI +1, FLEE +2 | AGI +5; FLEE +12 |
| Picky | 6 | STR +1, ATK +10 | STR +4; ATK +30 |
| Willow | 7 | Max SP +80 | Max SP +200; Natural SP recovery +30% |
| Thief Bug | 8 | AGI +1 | AGI +6; FLEE +12 |
| Rocker | 9 | DEX +1, ATK +5 | DEX +4; ATK +20 |
| Hornet | 10 | STR +1, ATK +3 | STR +4; ATK +15; 10% chance to Poison the target on attack |
| Baby Desert Wolf | 11 | INT +1 | INT +5; MATK +8% |
| Roda Frog | 12 | Max HP +400, Max SP +50 | Max HP +1000; Max SP +150 |

## Next

- Monsters 22 to 45, then the rest of the 31-60 band, with the ones Act 2 will likely use first.
