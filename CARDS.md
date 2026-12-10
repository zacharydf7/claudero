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

Every card from monsters up to level 45, and the Moonlight Flower Card, which the Moonlit Lady (level 36) drops. Level
is the lowest level of a monster that drops it.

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
| Goblin | 22 | Weapon | +20% against Brute | Damage against Brute monsters +30% |
| Metaller | 22 | Weapon | 5% Silence, ATK +5 | ATK +20; 15% chance to Silence the target on attack |
| Thara Frog | 22 | Shield | -30% Demi-Human damage taken | Damage taken from Demi-Human monsters and players -35%; Max HP +300 |
| Anacondaq | 23 | Weapon | +20% against Poison | Damage against Poison monsters +30% |
| Anopheles | 23 | Accessory | Insects drop Anopheles items | AGI +3; 10% chance to drain 3% of damage dealt as HP |
| Caramel | 23 | Weapon | +20% against Insect | Damage against Insect monsters +30% |
| Cornutus | 23 | Armor | Indestructible, DEF +1 | Armor is indestructible; DEF +6; Max HP +5% |
| Stapo | 23 | Accessory | Find Stone and Stone Fling | Enables Find Stone and Stone Fling; VIT +3; Max HP +300 |
| Zerom | 23 | Accessory | DEX +3 | DEX +6; HIT +5 |
| Drainliar | 24 | Weapon | +20% against Water | Damage against Water monsters +30%; 10% chance to drain 5% of damage dealt as HP |
| Eggyra | 24 | Footgear | SP recovery +15% | Natural SP recovery +50%; Max SP +100 |
| Megalodon | 24 | Shield | 20% Freeze resistance, DEF +1 | Resistance to Freeze +60%; DEF +4; Damage taken from Water attacks -10% |
| Orc Warrior | 24 | Shield | -30% Brute damage taken | Damage taken from Brute monsters -35%; Max HP +300 |
| Orc Zombie | 24 | Garment | -30% Undead damage taken, FLEE +5 | Damage taken from Undead attacks -40%; FLEE +15 |
| Scorpion | 24 | Weapon | +20% against Plant | Damage against Plant monsters +30% |
| Vagabond Wolf | 24 | Garment | STR +1 | STR +8; Damage against Brute monsters +25% |
| Argos | 25 | Shield | 20% Stone Curse resistance, DEF +1 | Resistance to Stone Curse and Poison +60%; DEF +4 |
| Bigfoot | 25 | Shield | -30% Insect damage taken | Damage taken from Insect monsters -35%; Max HP +600 |
| Cookie | 25 | Accessory | LUK +2, Holy Light +10% | LUK +5; Holy Light damage +30% |
| Golem | 25 | Weapon | Indestructible, ATK +5 | Weapon is indestructible; ATK +35 |
| Pirate Skeleton | 25 | Accessory | Discount 5 | Enables Discount level 10 and Overcharge level 10 |
| Rotar Zairo | 25 | Weapon | Critical damage +10%, Critical +7 against Fish | Critical damage +20%; Critical +8; ASPD +5% |
| Wolf | 25 | Weapon | ATK +15, Critical +1 | ATK +40; Critical +15 |
| Flora | 26 | Weapon | +20% against Fish | Damage against Fish monsters +40%; Damage against Water monsters +20% |
| Hode | 26 | Garment | -30% Earth damage taken, FLEE +5 | Damage taken from Earth attacks -40%; FLEE +15 |
| Magnolia | 26 | Weapon | 5% Curse, ATK +5 | ATK +20; 15% chance to Curse the target on attack |
| Mantis | 26 | Accessory | STR +3 | STR +6; ATK +15 |
| Metaling | 26 | Weapon | 5% chance to cast Strip Weapon | ATK +15; 10% chance to cast Strip Armor level 5 on attack |
| Phen | 26 | Accessory | Casting is never interrupted, cast time +25% | Casting is never interrupted; INT +2 |
| Savage | 26 | Armor | VIT +3 | VIT +7; Max HP +5% |
| Desert Wolf | 27 | Weapon | +15% against Small, ATK +5 | Damage against small monsters +25%; ATK +10 |
| Dumpling Child | 27 | Accessory | Candy heals more, Demi-Humans drop Rice Cakes | Potions and food heal 25% more; VIT +2 |
| Christmas Cookie | 28 | Footgear | +20% Angel damage taken, +10% experience from Angels | Max HP +500; Max SP +100 |
| Goblin Archer | 28 | Weapon | Critical damage +10%, Critical +7 against Undead | Critical +10; Critical damage +15%; Ranged physical damage +10% |
| Marine Sphere | 28 | Accessory | Magnum Break 3 | Enables Magnum Break level 5; 5% chance to cast Magnum Break level 5 on attack |
| Orc Skeleton | 28 | Weapon | +20% against Holy | Damage against Holy monsters +30% |
| Porcellio | 28 | Armor | ATK +25, DEF -5 | ATK +40 |
| Giearth | 29 | Headgear | Immune to Confusion, -15% Earth damage taken | Immune to Confusion; Damage taken from Earth attacks -20%; VIT +2 |
| Soldier Skeleton | 29 | Weapon | Critical +9 | Critical +20; Critical damage +20% |
| Frilldora | 30 | Garment | Cloaking 1 | Enables Cloaking level 10; AGI +3; FLEE +10 |
| Karakasa | 30 | Armor | When hit, 3% chance to Confuse the attacker | When hit, 15% chance to Confuse the attacker; FLEE +10 |
| Munak | 30 | Shield | 15% Stone Curse resistance, -5% Earth damage taken, DEF +1 | Immune to Stone Curse and Freeze; Damage taken from Undead monsters -20%; DEF +3 |
| Sasquatch | 30 | Armor | When hit, 6% chance to Freeze the attacker | When hit, 15% chance to Freeze the attacker; Max HP +500 |
| Skeleton Worker | 30 | Weapon | +15% against Medium, ATK +5 | Damage against medium monsters +25%; ATK +10 |
| Swordfish | 30 | Armor | Water armor, DEF +1 | Armor becomes Water element; DEF +4; Max HP +10% |
| Archer Skeleton | 31 | Weapon | Ranged damage +10% | Ranged physical damage +25%; HIT +15 |
| Deviling | 31 | Garment | -50% Neutral damage taken, +50% from every other element | Damage taken from Neutral attacks -40%; FLEE +15 |
| Kobold | 31 | Accessory | STR +1, Critical +4 | STR +4; Critical +6 |
| Marse | 31 | Garment | -30% Water damage taken, FLEE +5 | Damage taken from Water attacks -40%; FLEE +15 |
| Matyr | 31 | Footgear | Max HP +10%, AGI +1 | Max HP +15%; AGI +4 |
| Obeaune | 31 | Accessory | Cure | Enables Cure; Resistance to Silence and Blind +50% |
| Orc Lady | 31 | Weapon | +30% against orcs | ATK +20; Damage against Demi-Human and Brute monsters +15% |
| Roween | 31 | Garment | FLEE +5, Perfect Dodge +3, small water and fish bonuses | FLEE +15; Perfect Dodge +6; Critical +5 |
| Zenorc | 31 | Weapon | 4% Poison, ATK +10 | ATK +25; 15% chance to Poison the target on attack |
| Baby Leopard | 32 | Armor | LUK +3 | LUK +7; Critical +5 |
| Bongun | 32 | Accessory | 2% chance to cast Bash 1, which knocks back | STR +3; 8% chance to cast Bash level 10 on attack; Bash pushes the target back 5 cells |
| Tri Joint | 32 | Weapon | SP from killing Formless | ATK +15; Gain 8 SP for each monster you kill |
| Dokebi | 33 | Armor | Wind armor, DEF +1 | Armor becomes Wind element; DEF +4; Max HP +10% |
| Kobold Archer | 33 | Weapon | Critical damage +10%, Critical +7 against Plant | Ranged physical damage +15%; DEX +4 |
| Miyabi Doll | 33 | Footgear | Max SP +10%, Frost Diver +5% | Max SP +15%; Frost Diver damage +25%; Cast time -5% |
| Sohee | 33 | Footgear | Max SP +15%, SP recovery +3% | Max SP +25%; Natural SP recovery +50% |
| Beetle King | 34 | Weapon | SP from killing Fish | ATK +20; Heals 10 HP with each normal attack |
| Giant Whisper | 34 | Garment | FLEE +10; at 80 STR, VIT or LUK: ATK +20, Max HP +3%, Critical +3 | FLEE +25; With base STR 60 or more: ATK +50; With base VIT 60 or more: Max HP +10%; With base LUK 60 or more: Critical +10 |
| Horong | 34 | Accessory | Sight | Enables Sight; 8% chance to cast Fire Bolt level 5 on attack |
| Sandman | 34 | Armor | Earth armor, DEF +1 | Armor becomes Earth element; DEF +4; Max HP +10% |
| Whisper | 34 | Garment | FLEE +20, +50% Ghost damage taken | FLEE +30; Perfect Dodge +3 |
| Cruiser | 35 | Weapon | Critical damage +10%, Critical +7 against Brute | Critical damage +20%; Critical +10 |
| Goblin Steamrider | 35 | Weapon | Critical damage +10%, Critical +7 against Formless | Critical damage +15%; ASPD +8% |
| Noxious | 35 | Garment | -10% ranged and Neutral damage taken | Damage taken from ranged physical attacks -20%; Damage taken from Neutral attacks -10% |
| Requiem | 35 | Weapon | 5% Confusion | ATK +20; 15% chance to Confuse the target on attack |
| Zipper Bear | 35 | Weapon | ATK +30, drains 1 SP per hit | ATK +45 |
| Holden | 36 | Headgear | LUK +2 | LUK +5; Perfect Dodge +3 |
| Lude | 36 | Accessory | Endure when hit, for Novices | FLEE +10; When hit, 5% chance to cast Endure level 10 on yourself |
| Marc | 36 | Armor | Immune to Freeze, -5% Water damage taken | Immune to Freeze; Damage taken from Water attacks -15%; Max HP +5% |
| Moonlight Flower | 36 | Footgear | Movement speed +25% | Movement speed +25%; AGI +8; FLEE +20; When hit, 5% chance to cast Increase AGI level 10 on yourself |
| Mummy | 37 | Weapon | HIT +20 | HIT +25; ATK +15 |
| Jakk | 38 | Garment | -30% Fire damage taken, FLEE +5 | Damage taken from Fire attacks -40%; FLEE +15 |
| Leaf Cat | 38 | Headgear | -10% Water damage taken, Fish drop Fish Tails | Damage taken from Water attacks -20%; AGI +3 |
| Myst | 38 | Garment | -30% Poison damage taken, FLEE +5 | Damage taken from Poison attacks -40%; FLEE +15 |
| Myst Case | 38 | Headgear | Monsters drop Gift Boxes | LUK +4; Monsters drop a Gift Box 1% of the time |
| Verit | 38 | Footgear | Max HP +8%, Max SP +8% | Max HP +12%; Max SP +12% |
| Wild Rose | 38 | Footgear | AGI +1 (Perfect Dodge +5 for Thieves) | AGI +5; Perfect Dodge +5 |
| Wootan Shooter | 39 | Headgear | 20% Confusion resistance, DEF +1 | Resistance to Confusion +60%; DEF +3; HIT +8 |
| Ghoul | 40 | Headgear | 20% Poison resistance, DEF +1 | Resistance to Poison +60%; DEF +3; Max HP +5% |
| Greatest General | 40 | Accessory | Spirit Spheres on attack | STR +2; 5% chance on attack to gain ATK +15% for 10 seconds |
| Magmaring | 40 | Garment | ATK +5, small earth and critical bonuses | ATK +20; Critical +8; Damage taken from Fire attacks -15% |
| Marduk | 40 | Headgear | Immune to Silence | Immune to Silence; INT +3; MDEF +3 |
| Nereid | 40 | Weapon | SP from killing Brute | MATK +5%; Gain 10 SP for each monster you kill |
| Pest | 40 | Armor | When hit, 3% chance to Stone Curse the attacker | When hit, 15% chance to Stone Curse the attacker; INT +3 |
| Quve | 40 | Accessory | Increase AGI when hit, for Novices | DEX +2; When hit, 10% chance to cast Blessing level 10 on yourself |
| Stem Worm | 40 | Accessory | Brutes drop Stem Worm items | STR +3; DEX +3 |
| Argiope | 41 | Armor | Poison armor, DEF +1 | Armor becomes Poison element; DEF +4; Max HP +10% |
| Kapha | 41 | Garment | MDEF +8 below refine +6 | MDEF +10; Damage taken from Water attacks -15% |
| Marionette | 41 | Garment | -30% Ghost damage taken, FLEE +5 | Damage taken from Ghost attacks -40%; FLEE +15 |
| Wootan Fighter | 41 | Headgear | 20% Bleeding resistance, DEF +1 | Resistance to Bleeding +60%; DEF +3; STR +3 |
| Alligator | 42 | Accessory | -5% ranged damage taken | Damage taken from ranged physical attacks -15%; VIT +3 |
| Chepet | 42 | Weapon | 5% chance to cast Heal 5 on yourself on attack | 10% chance to cast Heal level 5 on yourself on attack |
| Hunter Fly | 42 | Weapon | 3% chance to drain 15% of damage as HP | 8% chance to drain 15% of damage dealt as HP; ATK +10 |
| Red Novus | 42 | Armor | When hit, 30% chance to Confuse both sides | Max HP +10%; Damage taken from Fire attacks -15%; Damage taken from Dragon monsters -15% |
| Siroma | 42 | Accessory | Cold Bolt +25%, its cast time -25% | Cold Bolt damage +50%; Cold Bolt cast time -50%; INT +2 |
| Stone Shooter | 42 | Weapon | ATK +10, HIT +10 | ATK +20; HIT +20 |
| Venomous | 42 | Armor | When hit, 30% chance to Poison both sides | When hit, 20% chance to Poison the attacker; Immune to Poison |
| Blazer | 43 | Accessory | Monsters drop food | INT +2; 8% chance to cast Fire Ball level 5 on attack |
| Choco | 43 | Garment | Perfect Dodge +5, FLEE +10 | Perfect Dodge +8; FLEE +20 |
| Dragon Egg | 43 | Accessory | Dragons drop eggs | VIT +4; Max HP +5%; DEF +2 |
| Hill Wind | 43 | Weapon | Thunderstorm, Jupitel Thunder and Lord of Vermilion +5% | Thunderstorm, Jupitel Thunder and Lord of Vermilion damage +20% |
| Pitman | 43 | Weapon | Earth Spike and Heaven's Drive +5% | Earth Spike and Heaven's Drive damage +20% |
| Plasma | 43 | Accessory | Monsters drop elemental stones | MATK +5%; 8% chance to cast Soul Strike level 5 on attack |
| Punk | 43 | Garment | When hit, 5% chance to cast Quagmire | AGI +4; When hit, 10% chance to cast Quagmire level 5 on the attacker |
| Sage Worm | 43 | Accessory | Monsters drop gemstones | INT +4; Cast time -5% |
| Sidewinder | 43 | Weapon | Double Attack 1 (daggers) | 10% chance to attack twice, with any weapon; ATK +10 |
| Yellow Novus | 43 | Armor | Max HP +500, HP recovery +10% | Max HP +1500; Natural HP recovery +40% |
| Bathory | 44 | Armor | Shadow armor | Armor becomes Shadow element; DEF +4; Max HP +10% |
| Earth Petite | 44 | Weapon | +20% against Dragon | Damage against Dragon monsters +30% |
| Galion | 44 | Accessory | HIT +5, +5% against Water | ATK +5%; ASPD +5%; HIT +10 |
| Megalith | 45 | Footgear | MDEF +7 below refine +6 | MDEF +8; DEF +5 |
| Sky Petite | 45 | Shield | -30% Dragon damage taken | Damage taken from Dragon monsters -35%; Max HP +300 |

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

- Monsters 46 to 60, then 61 to 80, then 81 and up, MVPs last.
