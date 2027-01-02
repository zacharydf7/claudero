# Cards

A pass over every card that drops, so cards stay worth wanting next to uniques and rolled gear. The reworked cards are
data in [deploy/cards/spec.py](deploy/cards/spec.py): after changing it, `python deploy/cards/build.py` writes their
scripts into [db/import/item_db.yml](db/import/item_db.yml), their descriptions into `tbl_override` in
[client-patch/SystemEN/itemInfo_C.lua](client-patch/SystemEN/itemInfo_C.lua) and the table below. 449 cards drop in pre-renewal: 112
from monsters up to level 30, 158 from 31 to 60, 121 from 61 to 80 and 58 above, 84 of them from bosses. All 449
have been reworked.

## Rules of thumb

Cards follow the power fantasy pillar in [DESIGN.md](DESIGN.md): characters should get strong and feel strong, and
when in doubt a card takes the stronger version.

- A card is worth about two or three top rolls of its monster's tier, so a carded item clearly beats an uncarded one.
- Not every card just gets bigger numbers. A dull card gets a mechanic that fits its monster: a spell on attack, a
  heal or buff when hit, a burst of speed, immunity, reflection or a stat threshold.
- Procs fire often enough to notice, usually 10% to 15%, at skill levels that matter.
- Old downsides go, like Ghostring's slower HP recovery or Vitata's SP cost.
- A card does only what its description says. The build empties official unequip penalties (like losing SP when
  the card comes off) and, in [db/import/item_combos.yml](db/import/item_combos.yml), clears every official set of
  cards that has a reworked or common card in it.
- Boss and MVP cards come closer to a unique.
- Damage against a race or element, which a weapon can stack four of, goes to about 30%.

## Drop rates

Every card drops at 0.1% from normal monsters, 0.5% from minibosses and 1% from MVPs (`item_rate_card*` in
[conf/import/battle_conf.txt](conf/import/battle_conf.txt); official rates are 0.01%). Swift, Solid, Furious and Elusive
monsters and Ringleaders count as minibosses here. Renewal's data has higher rates for some low-level monsters;
[db/import/mob_db.yml](db/import/mob_db.yml) sets those back (#328).

A card on the ground shows a pillar of light colored by the strongest monster that drops it (#56,
`mob_set_card_drop_effect` in [src/map/mob.cpp](src/map/mob.cpp)): yellow if that's a normal monster, purple if it's a
miniboss and red if it's an MVP. The client has only five pillar colors, so cards share them with uniques and set items.

## Reworked cards

Every card that drops, 437 besides the twelve common cards. Level is the lowest level of a monster that drops it; the
Moonlight Flower Card's is the Moonlit Lady's.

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
| Ambernite | 13 | Shield | DEF +2 | DEF +6; Damage taken from melee attacks and close-range spells -15% |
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
| Horn | 18 | Shield | -35% ranged damage taken | Damage taken from ranged attacks, spells included, -40%; DEF +3 |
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
| Goblin | 22 | Weapon | +20% against Brute | Damage against Brute monsters and Doram players +30% |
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
| Orc Warrior | 24 | Shield | -30% Brute damage taken | Damage taken from Brute monsters and Doram players -35%; Max HP +300 |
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
| Beetle King | 34 | Weapon | SP from killing Fish | ATK +20; Heals 10 HP with each weapon hit |
| Giant Whisper | 34 | Garment | FLEE +10; at 80 STR, VIT or LUK: ATK +20, Max HP +3%, Critical +3 | FLEE +25; With base STR 60 or more: ATK +50; With base VIT 60 or more: Max HP +10%; With base LUK 60 or more: Critical +10 |
| Horong | 34 | Accessory | Sight | Enables Sight; 8% chance to cast Fire Bolt level 5 on attack |
| Sandman | 34 | Armor | Earth armor, DEF +1 | Armor becomes Earth element; DEF +4; Max HP +10% |
| Whisper | 34 | Garment | FLEE +20, +50% Ghost damage taken | FLEE +30; Perfect Dodge +3 |
| Cruiser | 35 | Weapon | Critical damage +10%, Critical +7 against Brute | Critical damage +20%; Critical +10 |
| Goblin Steamrider | 35 | Weapon | Critical damage +10%, Critical +7 against Formless | Critical damage +15%; ASPD +8% |
| Noxious | 35 | Garment | -10% ranged and Neutral damage taken | Damage taken from ranged attacks, spells included, -20%; Damage taken from Neutral attacks -10% |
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
| Alligator | 42 | Accessory | -5% ranged damage taken | Damage taken from ranged attacks, spells included, -15%; VIT +3 |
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
| Brilight | 46 | Armor | When hit, 6% chance to Silence the attacker | When hit, 15% chance to Silence the attacker; MDEF +3 |
| Deviruchi | 46 | Headgear | STR +1, immune to Blind | STR +4; Immune to Blind |
| Drosera | 46 | Weapon | Critical +15 with ranged attacks | Critical +20 with ranged attacks; Ranged physical damage +10% |
| Explosion | 46 | Footgear | +20% Dragon damage taken, +10% experience from Dragons | Experience from Dragon monsters +15%; STR +3 |
| Hermit Plant | 46 | Accessory | Herbs heal more, Plants drop herbs | Potions and food heal 20% more; Natural HP recovery +30% |
| Poisonous Toad | 46 | Accessory | 2% chance to cast Envenom 1 | 10% chance to Poison the target on attack; 10% chance to cast Envenom level 10 on attack |
| Deviace | 47 | Weapon | +7% against Demi-Human, Brute, Plant and Insect | Damage against Demi-Human, Brute, Plant and Insect monsters and against players +12% |
| Firelock Soldier | 47 | Footgear | STR +2; at refine +9, Max HP and SP +10% | STR +4; Max HP +10%; Max SP +10% |
| Iron Fist | 47 | Footgear | +20% Formless damage taken, +10% experience from Formless | Experience from Formless monsters +15%; VIT +3 |
| Isis | 47 | Garment | -30% Shadow damage taken, FLEE +5 | Damage taken from Shadow attacks -40%; FLEE +15 |
| Gargoyle | 48 | Accessory | Insects drop Gargoyle items | DEX +4; AGI +3 |
| Jing Guai | 48 | Accessory | Angels drop Jing Guai items | STR +3; ATK +3% |
| Strouf | 48 | Weapon | +20% against Demon | Damage against Demon monsters +30% |
| Nightmare | 49 | Headgear | Immune to Sleep, AGI +1 | AGI +4; Immune to Sleep |
| Orc Archer | 49 | Accessory | Demi-Humans drop Orc Archer items | HIT +15; Critical +5 |
| Parasite | 49 | Shield | DEF +1, -5% Formless damage taken | Damage taken from Plant monsters -30%; DEF +4 |
| Bapho Jr. | 50 | Garment | AGI +3, Critical +1 | AGI +7; Critical +5; FLEE +10 |
| Dryad | 50 | Headgear | -10% Earth damage taken, Plants drop Green Live | Damage taken from Earth attacks -20%; VIT +3 |
| Knocker | 50 | Headgear | +5% against Formless, Formless drop ores | Damage against Formless monsters +15%; DEF +2 |
| Kraben | 50 | Armor | When hit, 6% chance to Blind the attacker | When hit, 15% chance to Blind the attacker; FLEE +10 |
| Obsidian | 50 | Armor | VIT +1 for every 18 DEX | VIT +1 for every 10 base DEX; DEF +3 |
| Carat | 51 | Headgear | INT +2, Max SP +150 at refine +9 | INT +5; Max SP +150 |
| Hylozoist | 51 | Accessory | 1% chance to transform a monster | 3% chance on attack to transform the target into another monster; LUK +3 |
| Injustice | 51 | Weapon | 5% chance to cast Sonic Blow 1 | 10% chance to cast Sonic Blow level 5 on attack |
| Mi Gao | 51 | Shield | Defense against a few monsters | Max HP +12%; DEF +3 |
| Mimic | 51 | Accessory | Monsters rarely drop an Old Blue Box | Monsters drop an Old Blue Box 0.5% of the time; LUK +3 |
| Nine Tail | 51 | Garment | AGI +2, FLEE +20 at refine +9 | AGI +5; FLEE +15; At refine +9 or higher: FLEE +20 more |
| Wind Ghost | 51 | Accessory | 2% chance to cast Jupitel Thunder | 10% chance to cast Jupitel Thunder level 5 on attack; INT +2 |
| Wooden Golem | 51 | Armor | DEF +1, HP recovery +30% | DEF +5; Natural HP recovery +60%; Max HP +5% |
| Driller | 52 | Weapon | SP from killing Dragons | ATK +30; Gain 5 SP for each monster you kill |
| High Orc | 52 | Shield | DEF +1, reflects 5% of melee damage | Reflects 15% of melee physical damage taken; DEF +4 |
| Minorous | 52 | Weapon | +15% against Large, ATK +5 | Damage against large monsters +25%; ATK +10 |
| Raydric | 52 | Garment | -20% Neutral damage taken | Damage taken from Neutral attacks -30%; FLEE +10 |
| Raydric Archer | 52 | Accessory | Demons drop Raydric Archer items | DEX +4; Ranged physical damage +8% |
| Skeleton Prisoner | 52 | Armor | When hit, 3% chance to put the attacker to Sleep | When hit, 15% chance to put the attacker to Sleep; Max HP +500 |
| Tamruan | 52 | Shield | DEF +2, Shield Charge and Shield Boomerang +10% | DEF +4; Shield Charge and Shield Boomerang damage +40% |
| Enchanted Peach Tree | 53 | Shield | 2% chance to cast Heal on attack | 10% chance to cast Heal level 10 on yourself on attack |
| Gremlin | 53 | Accessory | Brutes drop Gremlin items | AGI +2; ASPD +5% |
| Merman | 53 | Footgear | HP and SP recovery +10% | Natural HP and SP recovery +50%; Max HP +5% |
| Wraith | 53 | Accessory | Undead drop Wraith items | 8% chance to drain 5% of damage dealt as HP; 5% chance to drain 3% of damage dealt as SP |
| Zombie Prisoner | 53 | Footgear | +20% Undead damage taken, +10% experience from Undead | Experience from Undead monsters +15%; Max HP +5% |
| Grove | 54 | Accessory | Formless drop Grove items | VIT +4; Natural HP recovery +30% |
| Zhu Po Long | 54 | Accessory | AGI +1, Critical +3 | AGI +4; Critical +6 |
| Bloody Butterfly | 55 | Accessory | Casting is never interrupted, cast time +30%, Fire Wall +5% | Casting is never interrupted; Fire Wall damage +40%; INT +2 |
| Disguise | 55 | Armor | When hit, 3% chance to Silence the attacker | When hit, 15% chance to Curse the attacker; Max HP +5% |
| Gazeti | 55 | Accessory | 10% chance to cast Cold Bolt 2 | 10% chance to cast Cold Bolt level 5 on attack; INT +2 |
| Giant Spider | 55 | Armor | When hit, 6% chance to Poison the attacker | When hit, 20% chance to Poison the attacker; DEF +3 |
| Remover | 55 | Armor | Max HP +800, less with refine, HP recovery +10% | Max HP +1600; Natural HP recovery +30% |
| Beholder | 56 | Accessory | Cast Cancel | Enables Cast Cancel; Max SP +10%; Cast time -5% |
| Breeze | 56 | Weapon | 5% Bleeding, ATK +5 | ATK +25; 15% chance to make the target Bleed on attack |
| Cloud Hermit | 56 | Accessory | Plants drop Cloud Hermit items | INT +4; Natural SP recovery +30% |
| Cramp | 56 | Headgear | 1% chance to gain zeny on kill | 10% chance to gain up to 1000 zeny for each monster you kill; LUK +2 |
| Demon Pungus | 56 | Armor | When hit, 6% chance to put the attacker to Sleep | When hit, 15% chance to put the attacker to Sleep; DEF +3 |
| Geographer | 56 | Armor | When hit, 3% chance to cast Blessing | When hit, 10% chance to cast Heal level 7 on yourself; Max HP +5% |
| Giant Hornet | 56 | Headgear | -10% Wind damage taken, Insects drop Wind of Verdure | Damage taken from Wind attacks -20%; AGI +3 |
| Killer Mantis | 56 | Armor | When hit, 6% chance to make the attacker Bleed | When hit, 15% chance to make the attacker Bleed; STR +3 |
| Mineral | 56 | Armor | ATK -25, DEF +3 | DEF +8; Damage taken from melee attacks and close-range spells -10% |
| The Paper | 56 | Weapon | Critical damage +20%, drains 1 SP per hit | Critical damage +30% |
| Yao Jun | 56 | Garment | FLEE +15, Critical +1 | FLEE +25; Critical +5 |
| Joker | 57 | Accessory | Steal 1 | Enables Steal level 10; LUK +3; DEX +2 |
| Muscipular | 57 | Shield | When hit, 10% chance to cast Heal 1 and Increase AGI 1 | When hit, 10% chance to cast Heal level 5 on yourself; When hit, 10% chance to cast Increase AGI level 5 on yourself |
| Penomena | 57 | Shield | -30% Formless damage taken | Damage taken from Formless monsters -35%; Max HP +300 |
| Alarm | 58 | Footgear | Max HP +300, VIT +1, Sight when hit | Max HP +800; VIT +4 |
| Egnigem Cenia | 58 | Armor | STR +1 for every 18 INT | STR +1 for every 10 base INT; ATK +10 |
| Evil Druid | 58 | Armor | Undead armor, INT +1, DEF +1 | Armor becomes Undead element; INT +3; DEF +4; Max HP +10% |
| Gibbet | 58 | Headgear | MDEF +5 below refine +6 | MDEF +6; Max HP +5% |
| Grand Peco | 58 | Headgear | When hit, 5% chance to cast Gloria 1 | When hit, 10% chance to cast Gloria level 5 on yourself; LUK +3 |
| Leib Olmai | 58 | Headgear | -10% Fire damage taken, Brutes drop Red Blood | Damage taken from Fire attacks -20%; STR +3 |
| Spring Rabbit | 58 | Accessory | Meat heals more, Brutes drop meat | AGI +3; Potions and food heal 15% more |
| Arclouze | 59 | Shield | DEF +2, MDEF +3 below refine +6 | DEF +4; MDEF +5; Max HP +5% |
| Dark Frame | 59 | Armor | When hit, 6% chance to Stone Curse the attacker | When hit, 15% chance to Stone Curse the attacker; DEF +3 |
| Errende Ebecee | 59 | Accessory | When hit, 5% chance to cast Pneuma | When hit, 10% chance to cast Pneuma on yourself; Max HP +300 |
| Green Maiden | 59 | Garment | LUK and Critical from refine | LUK +4; Critical +5; LUK and Critical +1 more for each refine level |
| Panzer Goblin | 59 | Weapon | Critical damage +10%, Critical +7 against Demon | Critical damage +20%; Critical +10; ATK +10 |
| Rideword | 59 | Headgear | INT +1 (more for Acolytes) | INT +5; MDEF +3 |
| Sea-Otter | 59 | Accessory | Fish heals more, Fish drop fish | VIT +3; Damage taken from Water attacks -10%; Potions and food heal 10% more |
| Vanberk | 59 | Headgear | STR +2, 0.5% chance on attack of Critical +100 for 5 seconds | STR +4; 3% chance on attack to gain Critical +100 for 5 seconds |
| Ancient Mimic | 60 | Armor | AGI +1 for every 18 LUK | AGI +1 for every 10 base LUK; LUK +3 |
| Arc Angeling | 60 | Headgear | Max HP +300; at 77 LUK, HP and SP recovery +100% | Max HP +10%; Natural HP and SP recovery +100%; Healing skills heal 20% more |
| Clock | 60 | Armor | When hit, 3% chance to cast Auto Guard | When hit, 10% chance to cast Auto Guard level 10 on yourself; Max HP +5% |
| Flame Skull | 60 | Shield | 30% resistance to four statuses, may inflict them when hit | Resistance to Blind, Stun, Curse and Stone Curse +60%; Damage taken from Fire attacks -15% |
| Gig | 60 | Weapon | SP from killing Insects | ATK +20; 10% chance to cast Fire Bolt level 5 on attack |
| Ice Titan | 60 | Footgear | VIT +2, rarely DEF +10 when hit | VIT +5; When hit, 5% chance to gain DEF +20 for 10 seconds |
| Kaho | 60 | Weapon | +20% against Earth | Damage against Earth monsters +30% |
| Kavach Icarus | 60 | Garment | FLEE +20 below refine +5, else +10 | FLEE +25; Perfect Dodge +5 |
| Snowier | 60 | Accessory | Monsters drop Ice Cream | INT +3; 8% chance to cast Frost Diver level 5 on attack |
| Stalactic Golem | 60 | Headgear | DEF +1, 20% Stun resistance | Resistance to Stun +60%; DEF +4; VIT +2 |
| Am Mut | 61 | Footgear | +20% Demi-Human damage taken, +10% experience from Demi-Human | Experience from Demi-Human monsters +15%; LUK +3 |
| Anolian | 61 | Armor | When hit, 3% chance to cast Improve Concentration | When hit, 10% chance to cast Improve Concentration level 10 on yourself; DEX +3 |
| Dragon Tail | 61 | Garment | AGI +1, FLEE +10, Double Strafe and Arrow Shower +5% | AGI +4; FLEE +15; Double Strafe and Arrow Shower damage +25% |
| Galapago | 61 | Accessory | Juice heals more, Insects drop juice | Potions and food heal 20% more; VIT +3 |
| Hatii Babe | 61 | Weapon | 5% chance to cast Frost Diver 3 | ATK +20; 10% chance to cast Frost Diver level 10 on attack |
| Hodremlin | 61 | Shield | -15% damage from every size, rarely Perfect Dodge +30 when hit | Damage taken from monsters of every size -15%; When hit, 5% chance to gain Perfect Dodge +30 for 10 seconds |
| Laurell Weinder | 61 | Weapon | Frost Nova and Storm Gust +3% | Frost Nova and Storm Gust damage +25% |
| Mobster | 61 | Weapon | Critical damage +15% | Critical damage +25%; Critical +10 |
| Pasana | 61 | Armor | Fire armor, DEF +1 | Armor becomes Fire element; DEF +4; Max HP +10% |
| Sting | 61 | Shield | DEF +2, MDEF +5 at refine +9 | DEF +5; MDEF +5; Max HP +5% |
| Alice | 62 | Shield | -40% boss damage taken, +40% from normal monsters | Damage taken from boss monsters -40% |
| Creamy Fear | 62 | Armor | When hit, 6% chance to Confuse the attacker | When hit, 15% chance to Confuse the attacker; AGI +3 |
| Dullahan | 62 | Weapon | Critical damage +10%, Critical +7 against Dragons | Critical damage +25%; Critical +5; ATK +15 |
| Gullinbursti | 62 | Footgear | +20% Fish damage taken, +10% experience from Fish | Experience from Fish monsters +15%; STR +3 |
| Isilla | 62 | Headgear | INT +2, rarely cast time -50% and FLEE +30 on magic attacks | INT +4; 10% chance on magic attacks to gain cast time -50% and FLEE +30 for 5 seconds |
| Mao Guai | 62 | Weapon | +20% against Ghost | Damage against Ghost monsters +30% |
| Wickebine Tres | 62 | Accessory | 5% chance to cast Strip Armor 1 | 10% chance to cast Strip Weapon level 5 on attack; AGI +3 |
| Zombie Master | 62 | Weapon | SP from killing Undead | ATK +20; Gain 80 HP for each monster you kill |
| Evil Nymph | 63 | Headgear | INT +1, Max SP +50 | INT +5; Max SP +150 |
| Gajomart | 63 | Footgear | +20% Plant damage taken, +10% experience from Plant | Experience from Plant monsters +15%; INT +3 |
| Khalitzburg | 63 | Shield | -30% Demon damage taken | Damage taken from Demon monsters -35%; Max HP +5% |
| Permeter | 63 | Headgear | -15% Shadow and Undead damage taken | Damage taken from Shadow and Undead attacks -25%; DEF +2 |
| Seal | 63 | Weapon | FLEE +3, HIT +10 | HIT +20; FLEE +10; Critical +5 |
| Tower Keeper | 63 | Headgear | INT +1, cast time -5% | INT +3; Cast time -10% |
| Zealotus | 63 | Shield | LUK +2, Musical Strike and Slinging Arrow +10% | LUK +5; Musical Strike and Slinging Arrow damage +40% |
| Ancient Mummy | 64 | Shield | When hit, 3% chance to cast Signum Crucis | When hit, 10% chance to cast Signum Crucis level 10; Damage taken from Undead monsters -15% |
| Caterpillar | 64 | Weapon | SP from killing Plants | ATK +30; Gain 10 SP for each monster you kill |
| Elder | 64 | Weapon | +40% against a few monsters | MATK +10%; INT +3 |
| Goblin Leader | 64 | Weapon | +30% against Goblins | ATK +5%; ATK +20 |
| Golden Thief Bug | 64 | Shield | Immune to magic, SP costs +100% | Immune to magic, including healing and support; DEF +5 |
| Death Word | 65 | Weapon | Napalm Beat, Soul Strike and Napalm Vulcan +5% | Napalm Beat, Soul Strike and Napalm Vulcan damage +25% |
| Earth Deleter | 65 | Armor | No natural SP recovery, 10 SP per kill | Gain 15 SP for each monster you kill; Max SP +10% |
| Eddga | 65 | Footgear | Endure, Max HP -25% | Never flinches when hit, as with Endure; Max HP +10% |
| Executioner | 65 | Shield | -25% damage from Large, DEF +1 | Damage taken from large monsters -35%; DEF +4 |
| False Angel | 65 | Weapon | SP from killing Angels | MATK +8%; Gain 10 SP for each monster you kill |
| Kobold Leader | 65 | Weapon | +30% against Kobolds | Critical +10; ATK +4% |
| Mutant Dragonoid | 65 | Weapon | ATK +15, 5% chance to cast Fire Ball | ATK +30; 15% chance to cast Fire Ball level 10 on attack |
| Seeker | 65 | Shield | Stone Curse 1, 30% Stone Curse resistance, MDEF +10 | Enables Stone Curse level 5; Immune to Stone Curse; MDEF +10 |
| Tengu | 65 | Accessory | Monsters drop recovery items | Monsters drop recovery items; STR +3; VIT +3 |
| Apocalipse | 66 | Armor | VIT +2, Max HP +800 at refine +9 | VIT +6; Max HP +1000 |
| Armeyer Dinze | 66 | Accessory | Fish drop Armeyer Dinze items | STR +4; Critical +5 |
| Majoruros | 66 | Armor | When hit, 6% chance to Stun the attacker | When hit, 15% chance to Stun the attacker; STR +4 |
| Sky Deleter | 66 | Armor | No natural HP recovery, 100 HP per kill | Gain 150 HP for each monster you kill; Max HP +5% |
| Ancient Worm | 67 | Footgear | +20% Demon damage taken, +10% experience from Demon | Experience from Demon monsters +15%; VIT +3 |
| Diabolic | 67 | Weapon | SP from killing Demons | ATK +40; 10% chance to Curse the target on attack |
| Sleeper | 67 | Accessory | Fish drop Sleeper items | INT +4; Damage taken from Earth attacks -15% |
| Grizzly | 68 | Armor | When hit, 3% chance to Blind the attacker | When hit, 15% chance to Blind the attacker; Max HP +10% |
| Heater | 68 | Accessory | Critical +3 | Critical +8; STR +2 |
| Mini Demon | 68 | Footgear | +20% Brute damage taken, +10% experience from Brute | Experience from Brute monsters +15%; AGI +3 |
| Waste Stove | 68 | Armor | ATK +5, INT +1 | ATK +25; INT +4 |
| Aliza | 69 | Armor | When hit, 5% chance to cast Charming Wink | When hit, 10% chance to cast Charming Wink on the attacker; LUK +3 |
| Echio | 69 | Armor | ATK +15 (Max HP +500 for Swordmen) | ATK +40; Max HP +500 |
| Frus | 69 | Armor | Reflects 2% of magic damage per refine | 10% chance, plus 2% for each refine level, to reflect single-target spells back at the caster; MDEF +3 |
| Goat | 69 | Armor | DEF +2, MDEF +5 below refine +6 | DEF +5; MDEF +6 |
| Green Ferus | 69 | Footgear | VIT +1, Max HP +10% | VIT +5; Max HP +15% |
| Phreeoni | 69 | Weapon | HIT +100 | HIT +100; Critical +10; ATK +20 |
| Shinobi | 69 | Accessory | AGI +1, Cloaking when hit | AGI +5; Perfect Dodge +3; When hit, 5% chance to cast Cloaking level 10 on yourself |
| Ungoliant | 69 | Headgear | HP recovery +10%, immune to Bleeding | Immune to Bleeding; Natural HP recovery +40%; VIT +3 |
| Chimera | 70 | Armor | When hit, 3% chance to Poison the attacker | When hit, 25% chance to Poison the attacker; Immune to Poison; Max HP +10% |
| Drake | 70 | Weapon | No size penalty | Full damage against monsters of every size; ATK +10% |
| Harpy | 70 | Garment | -15% Neutral damage taken, Napalm Beat +5% | Damage taken from Neutral attacks -20%; FLEE +15 |
| Red Ferus | 70 | Weapon | Fire Pillar and Meteor Storm +5% | Fire Pillar and Meteor Storm damage +25% |
| Skogul | 70 | Armor | When hit, 30% chance to make both sides Bleed | When hit, 20% chance to make the attacker Bleed; AGI +3 |
| Solider | 70 | Armor | DEF +2, MDEF +2 | DEF +6; MDEF +6 |
| Tao Gunka | 70 | Armor | Max HP +100%, DEF and MDEF -50 | Max HP +100% |
| Assaulter | 71 | Weapon | Critical damage +10%, Critical +7 against Demi-Humans | Critical damage +25%; Critical +8 |
| Hell Poodle | 71 | Accessory | HIT +1, meat heals more, rarely Bleed | HIT +10; 10% chance to make the target Bleed with melee attacks |
| Loli Ruri | 71 | Armor | When hit, 5% chance to cast Heal 3 | When hit, 10% chance to cast Heal level 10 on yourself; Max HP +10% |
| Ogretooth | 71 | Shield | -25% damage from Medium, DEF +1 | Damage taken from medium monsters -35%; DEF +4 |
| Rybio | 71 | Armor | When hit, 3% chance to Stun the attacker | When hit, 15% chance to Stun the attacker; DEX +3 |
| Samurai Spector | 71 | Weapon | Ignores normal monsters' DEF, no HP recovery, loses HP | Ignores the DEF of normal monsters; ATK +10 |
| Teddy Bear | 71 | Shield | -30% Undead damage taken | Damage taken from Undead monsters -35%; Max HP +300 |
| Bloody Murderer | 72 | Weapon | Critical damage +10%, Critical +7 against Insects | Critical damage +30%; 10% chance to make the target Bleed on attack |
| Doppelganger | 72 | Weapon | ASPD +10% | ASPD +20%; 10% chance to attack twice, with any weapon |
| Freezer | 72 | Footgear | Max HP +300, Bash +10% at refine +9 | Max HP +800; Bash damage +30% |
| Gemini-S58 | 72 | Headgear | Status resistances at 80 VIT or 90 AGI | Resistance to Silence, Stun, Stone Curse and Sleep +50%; AGI +3; VIT +3 |
| Gryphon | 72 | Weapon | FLEE +2, Critical +7 (Bowling Bash for Swordmen) | Critical +15; FLEE +10; 10% chance to cast Bowling Bash level 5 on attack |
| Venatu | 72 | Armor | LUK +1 for every 18 AGI | LUK +1 for every 10 base AGI; AGI +3 |
| Agav | 73 | Armor | MATK +5%, DEF -10 | MATK +10%; Max SP +100 |
| Evil Snake Lord | 73 | Headgear | INT +3, immune to Blind and Curse | INT +5; Immune to Blind and Curse; MDEF +5 |
| Hatii | 73 | Armor | When hit, 50% chance to Freeze the attacker | When hit, 50% chance to Freeze the attacker; Immune to Freeze; Damage taken from Water attacks -20% |
| Phendark | 73 | Weapon | SP from killing Demi-Humans | Gain 15 SP for each monster you kill; INT +3 |
| Skeleton General | 73 | Footgear | +20% Insect damage taken, +10% experience from Insect | Experience from Insect monsters +15%; DEX +3 |
| Mistress | 74 | Headgear | No gemstones, SP costs +25% | Skills need no gemstones; INT +3 |
| Orc Lord | 74 | Armor | Reflects 30% of melee damage | Reflects 40% of melee physical damage taken; DEF +5 |
| Wanderer | 74 | Garment | Intimidate on attack (FLEE +20 for Thieves) | AGI +5; FLEE +20 |
| Wraith Dead | 74 | Armor | When hit, 6% chance to Curse the attacker | When hit, 15% chance to Curse the attacker; Max HP +10% |
| Alicel | 75 | Armor | FLEE +10, DEF -5 | FLEE +20; DEF +3 |
| Aliot | 75 | Garment | Small bonuses by class | All stats +2; Max HP +5% |
| Anubis | 75 | Shield | -30% Angel damage taken | Damage taken from Angel monsters -35%; Max HP +300 |
| Incubus | 75 | Headgear | Max SP +150, INT -3, SP recovery -20% | Max SP +250; INT +3 |
| Owl Baron | 75 | Accessory | 3% chance to cast Lex Aeterna | 10% chance to cast Lex Aeterna on attack; INT +3 |
| Owl Duke | 75 | Accessory | 0.3% chance to cast Impositio Manus | 5% chance on attack to cast Impositio Manus level 5 on yourself; STR +3 |
| Ragged Zombie | 75 | Accessory | Small bonuses against Demi-Humans | Critical +8; Damage against Demi-Human monsters and players +10% |
| Violy | 75 | Accessory | 2% chance to cast Frost Joker | 10% chance to cast Frost Joker level 5 on attack; DEX +3 |
| Blue Acidus | 76 | Headgear | Max SP +80 below refine +5 | Max SP +12%; Natural SP recovery +30% |
| Cat O' Nine Tails | 76 | Footgear | MDEF +3, reflects 5% of magic damage | MDEF +8; 15% chance to reflect single-target spells back at the caster |
| Imp | 76 | Accessory | Fire Bolt +25%, its cast time -25% | Fire Bolt damage +50%; Fire Bolt cast time -50%; INT +2 |
| Mysteltainn | 76 | Shield | -25% damage from Small, DEF +1 | Damage taken from small monsters -35%; DEF +4 |
| Dark Illusion | 77 | Headgear | Cast time -10%, Max HP and SP -10% | Cast time -15%; MATK +5% |
| Dimik | 77 | Armor | VIT from refine | VIT +4; VIT +1 more for each refine level |
| Lady Solace | 77 | Weapon | Grand Cross on attack, for Priests | 8% chance to cast Grand Cross level 5 on attack (it costs 20% of your HP, as usual); INT +3 |
| Lava Golem | 77 | Weapon | +30% against Golems | ATK +30; Damage against Formless monsters +20% |
| Orc Hero | 77 | Headgear | VIT +3, immune to Stun | VIT +6; Immune to Stun; Max HP +10% |
| Stormy Knight | 77 | Weapon | 2% chance to cast Storm Gust 2, 20% Freeze | 8% chance to cast Storm Gust level 10 on attack; 20% chance to Freeze the target on attack |
| Zombie Slaughter | 77 | Footgear | 50 HP per kill, +1% against Demi-Humans | Gain 150 HP for each monster you kill; Max HP +5% |
| Nightmare Terror | 78 | Armor | When hit, 3% chance to Curse the attacker | When hit, 15% chance to put the attacker to Sleep; Immune to Sleep |
| Osiris | 78 | Accessory | Full HP and SP on respawn | Respawn with full HP and SP; Max HP +10%; VIT +4 |
| Abysmal Knight | 79 | Weapon | +25% against bosses | Damage against boss monsters +30% |
| Archdam | 79 | Armor | ATK +10, cast time +20% | ATK +40; DEF +5 |
| Baroness of Retribution | 79 | Accessory | Angels drop Baroness items | ATK +5%; MATK +5% |
| Dark Priest | 79 | Weapon | 5% chance to burn 10% of the target's SP | 10% chance to cast Soul Strike level 10 on attack; 10% chance to Curse the target on attack |
| General Egnigem Cenia | 79 | Footgear | Max HP and SP +10%, a little HP and SP every 10 seconds | Max HP and Max SP +15%; Recover 200 HP and 20 SP every 5 seconds |
| Medusa | 79 | Shield | -15% Demon damage taken, immune to Stone Curse | Damage taken from Demon monsters -20%; Immune to Stone Curse; MDEF +5 |
| Bow Guardian | 80 | Weapon | With a bow: HIT +5, Critical +5, Double Strafe +50% | Ranged physical damage +20%; Double Strafe damage +50%; HIT +10 |
| Centipede Larva | 80 | Weapon | INT +1, MATK +3 | INT +5; MATK +8% |
| Dark Lord | 80 | Footgear | When hit, 10% chance to cast Meteor Storm 5 | When hit, 10% chance to cast Meteor Storm level 10; INT +5 |
| Fallen Bishop Hibram | 80 | Footgear | MATK +10%, Max SP -50%, magic +50% against Angels and Demi-Humans | MATK +15%; Magic damage against Angel and Demi-Human monsters and Demi-Human players +50% |
| Gold Acidus | 80 | Footgear | Max HP and SP +8% below refine +5 | Max HP and Max SP +12%; Natural HP and SP recovery +30% |
| Mistress of Shelter | 80 | Armor | INT +1 for every 18 STR | INT +1 for every 10 base STR; MATK +5% |
| Banshee | 81 | Headgear | For Mages: Max SP +100, Max HP -100, bolts +20% | INT +5; MATK +5%; Napalm Beat and Soul Strike damage +20% |
| Baphomet | 81 | Weapon | Splash damage, HIT -10 | Normal attacks also hit every enemy around the target; ATK +10% |
| Dame of Sentinel | 81 | Armor | DEX +1 for every 18 VIT | DEX +1 for every 10 base VIT; VIT +3 |
| Maya | 81 | Shield | Reflects 50% of single-target magic | 50% chance to reflect single-target spells back at the caster; MDEF +10 |
| Maya Purple | 81 | Headgear | See hidden enemies | See hidden enemies; DEX +4 |
| Skeggiold | 81 | Weapon | Magic +2% against Demons | Magic damage against Demon monsters +30%; MATK +5% |
| Atroce | 82 | Weapon | ATK +25, rarely ASPD +100% for 10 seconds | ATK +40; 3% chance on attack to gain ASPD +100% for 10 seconds |
| Bloody Knight | 82 | Weapon | 2% chance to cast Meteor Storm 1 | ATK +20; 8% chance to cast Meteor Storm level 10 on attack |
| Cecil Damon | 82 | Weapon | ASPD +5%, HIT -30 | ASPD +10%; Ranged physical damage +15% |
| Draco | 82 | Shield | -20% Earth damage taken, +5% against Earth | Damage taken from Earth attacks -30%; Damage against Earth monsters +15% |
| Aqua Elemental | 83 | Shield | -20% Water damage taken, +5% against Water | Damage taken from Water attacks -30%; Damage against Water monsters +15% |
| Dolor of Thanatos | 83 | Weapon | Magic +10% against Angels | Magic damage against Angel monsters +30%; MATK +8% |
| Howard Alt-Eisen | 83 | Weapon | HIT +30, ASPD -5% | HIT +40; ATK +30 |
| Maero of Thanatos | 83 | Weapon | ATK +5, 5% chance to cast Decrease AGI 3 | ATK +30; 10% chance to cast Decrease AGI level 10 on attack |
| Banshee Master | 84 | Armor | INT +1, MATK +10 | INT +5; MATK +8% |
| Dracula | 85 | Weapon | 10% chance to drain 5% of damage as SP | 15% chance to drain 10% of damage dealt as SP; 15% chance to drain 5% of damage dealt as HP |
| Kasa | 85 | Garment | 2% chance each to cast Fire Ball 5 and Fire Bolt 5 | 10% chance each to cast Fire Ball level 10 and Fire Bolt level 10 on attack; Damage taken from Fire attacks -20% |
| Succubus | 85 | Armor | Max HP +1000, VIT -3, HP recovery -20% | Max HP +1500; 10% chance to drain 5% of damage dealt as HP |
| White Lady | 85 | Headgear | Healing +30%, SP costs +15% | Healing skills heal 40% more; INT +3 |
| Byorgue | 86 | Armor | For Rogues: MATK +10%, +10% against every monster | Damage against every monster and player +10%; MATK +10% |
| RSX-0806 | 86 | Armor | VIT +3, indestructible, no knockback | VIT +6; Armor is indestructible; Cannot be knocked back; Max HP +10% |
| Sword Guardian | 86 | Weapon | With a sword: HIT +5, Critical +5, Bowling Bash +25% | ATK +5%; Critical +10; HIT +10 |
| Eremes Guile | 87 | Weapon | Critical +10 against Demi-Humans | Critical +15; Critical damage +20% |
| Amon Ra | 88 | Footgear | All stats +1, Kyrie Eleison when hit | All stats +4; When hit, 10% chance to cast Kyrie Eleison level 10 on yourself |
| Despero of Thanatos | 88 | Shield | INT from refine | INT +5; INT +1 more for each refine level |
| Necromancer | 88 | Weapon | With a staff: INT +1, ignores 2% of MDEF | INT +5; Magic ignores 20% of the MDEF of every monster and player |
| Gloom Under Night | 89 | Armor | +40% against Holy, Shadow, Angel and Demon | Damage against Holy and Shadow monsters +40%; Damage against Angel and Demon monsters +40%; Max HP +10% |
| Hydrolancer | 89 | Accessory | 10% chance to cast Spell Breaker | 10% chance to cast Spell Breaker on attack; All stats +2 |
| Lady Tanee | 89 | Footgear | Max HP -40%, Max SP +50%, bananas | Max SP +50%; Potions and food heal 30% more |
| Detardeurus | 90 | Armor | MDEF -20, immune to Freeze, Land Protector when hit by magic | Immune to Freeze; When hit by magic, 10% chance to cast Land Protector level 5; MDEF +10 |
| Entweihen Crothen | 90 | Armor | MATK +100 | MATK +100; INT +5 |
| Kiel-D-01 | 90 | Headgear | After-cast delay -30% | After-cast delay -35% |
| Margaretha Sorin | 90 | Headgear | INT +1, Lex Divina when hit by magic | INT +5; When hit by magic, 15% chance to cast Lex Divina level 5 on the attacker |
| Salamander | 91 | Garment | Fire Pillar and Meteor Storm +40% | Fire Pillar and Meteor Storm damage +60%; Damage taken from Fire attacks -20% |
| Seyren Windsor | 91 | Headgear | STR from refine | STR +5; STR +1 more for each refine level |
| Kathryne Keyron | 92 | Headgear | Cast time -1% per refine | Cast time -5%, and -1% more for each refine level; MATK +5% |
| Odium of Thanatos | 92 | Footgear | AGI from refine | AGI +5; AGI +1 more for each refine level; FLEE +10 |
| Pharaoh | 93 | Headgear | SP costs -30% | SP costs -35%; INT +3 |
| Lord of the Dead | 94 | Weapon | 5% chance each of five statuses with melee attacks, rarely Coma | 10% chance each to Stun, Curse, Silence, Poison and make the target Bleed with melee attacks; 0.1% chance to drop a normal monster to 1 HP; ATK +5% |
| Turtle General | 97 | Weapon | +20% against every monster, 3% chance to cast Magnum Break 10 | Damage against every monster and player +25%; 10% chance to cast Magnum Break level 10 on attack |
| Vesper | 97 | Headgear | DEX +2, ignores 30% of boss MDEF | DEX +5; Magic ignores 50% of boss monsters' MDEF and 20% of normal monsters' |
| Berzebub | 98 | Accessory | Cast time -30% | Cast time -40%; MATK +5% |
| Ktullanux | 98 | Armor | +50% against Fire, 2% chance to cast Frost Nova when hit | Damage against Fire monsters +50%; When hit, 5% chance to cast Frost Nova level 10; Immune to Freeze |
| Assassin Cross | 99 | Garment | Cloaking 3 | Enables Cloaking level 10; AGI +6; Critical +10; Perfect Dodge +5 |
| High Priest | 99 | Armor | When hit, 5% chance to cast Assumptio | When hit, 10% chance to cast Assumptio level 5 on yourself; Max HP +10% |
| High Wizard | 99 | Headgear | Ignores normal monsters' MDEF, cast time +100%, no SP recovery | Magic ignores normal monsters' MDEF; INT +3 |
| Ifrit | 99 | Accessory | ATK, Critical and HIT from job level; Earthquake when hit | ATK, Critical and HIT +1 for every 5 job levels; When hit, 5% chance to cast Earthquake level 2 |
| Lord Knight | 99 | Headgear | Frenzy, Max HP -50% | Enables Frenzy; STR +5 |
| MasterSmith | 99 | Weapon | Breaks the target's weapon and armor | Weapon is indestructible; ATK +10%; ATK +20 |
| Memory of Thanatos | 99 | Weapon | More damage against high DEF, DEF and FLEE -30, drains 1 SP per hit | Deals more damage the higher the target's DEF |
| Randgris | 99 | Weapon | Indestructible, +10% against every monster, 5% chance to cast Dispell | Weapon is indestructible; Damage against every monster and player +20%; 5% chance to cast Dispell on attack |
| Sniper | 99 | Weapon | 5% chance to drain 20% of damage as HP, HP recovery -10% | 10% chance to drain 20% of damage dealt as HP; Ranged physical damage +10% |
| Luciola Vespa | 104 | Shield | -20% Wind damage taken, +5% against Wind | Damage taken from Wind attacks -30%; Damage against Wind monsters +15% |
| Hillsrion | 105 | Weapon | ATK +25 | ATK +60; ASPD +5% |
| Tatacho | 106 | Shield | -20% Neutral damage taken, +5% against Neutral | Damage taken from Neutral attacks -30%; Damage against Neutral monsters +15% |
| Cornus | 108 | Shield | -20% Holy damage taken, +5% against Holy | Damage taken from Holy attacks -30%; Damage against Holy monsters +15% |
| Centipede | 110 | Shield | -20% Poison damage taken, +5% against Poison | Damage taken from Poison attacks -30%; Damage against Poison monsters +15% |
| Dark Shadow | 114 | Shield | -20% Shadow damage taken, +5% against Shadow | Damage taken from Shadow attacks -30%; Damage against Shadow monsters +15% |

## Common cards

The twelve common cards fit any equipment and are the commonest cards, so they stay mostly stats.

| Card | Was | Now |
|---|---|---|
| Poring | LUK +2, Perfect Dodge +1 | LUK +6; Perfect Dodge +6 |
| Fabre | VIT +1, Max HP +100 | VIT +4; Max HP +400 |
| Drops | DEX +1, HIT +3 | DEX +4; HIT +12 |
| Lunatic | LUK +1, Critical +1, Perfect Dodge +1 | LUK +4; Critical +6; Perfect Dodge +3 |
| Chonchon | AGI +1, FLEE +2 | AGI +5; FLEE +12 |
| Picky | STR +1, ATK +10 | STR +4; ATK +30 |
| Willow | Max SP +80 | Max SP +200; Natural SP recovery +30% |
| Thief Bug | AGI +1 | AGI +6; FLEE +12 |
| Rocker | DEX +1, ATK +5 | DEX +4; ATK +20 |
| Hornet | STR +1, ATK +3 | STR +4; ATK +15; 10% chance to Poison the target on attack |
| Baby Desert Wolf | INT +1 | INT +5; MATK +8% |
| Roda Frog | Max HP +400, Max SP +50 | Max HP +1000; Max SP +150 |

## Act cards

Monsters native to the act maps have their own cards, defined in full in [db/import/item_db.yml](db/import/item_db.yml)
with their descriptions in `tbl_override` in
[client-patch/SystemEN/itemInfo_C.lua](client-patch/SystemEN/itemInfo_C.lua). They follow the rules of thumb above,
measured against the reworked cards of monsters at the same levels, plus two more:

- Every map has one or two chase cards, each something a build can be made around, such as a proc, lifesteal, a
  stronger skill or damage against a whole race. They're marked below.
- A rare monster's or boss's card is a step above the map's regular cards.

Acts 1, 2 and 3 are done, and Act 4 has begun with Gallows Heath, the Weeping Fields and the Nameless Shore; the
Haunted Woods' cards were already at this level and didn't change. The other acts follow.

| Card | Map | Slot | Bonuses |
|---|---|---|---|
| Dew Slime | Greenwood Road | Armor | Max HP +10%; Natural HP recovery +50%; Gain 30 HP for each monster you kill |
| Clover Grub | Fallowfield Farms | Headgear | LUK +5; Critical +5; Perfect Dodge +3 |
| Hedge Piglet | Greenwood Road | Shield | Damage taken from Brute monsters and Doram players -30%; Max HP +500 |
| Dust Moth | Greenwood Road | Garment | FLEE +15; Damage taken from Wind attacks -25%; When hit, 10% chance to Blind the attacker |
| Brook Toad | Fallowfield Farms | Footgear | Max SP +12%; Natural SP recovery +40%; AGI +2 |
| Thornback Beetle (chase) | Fallowfield Farms | Armor | DEF +4; Reflects 15% of melee physical damage taken; Max HP +300 |
| Nettle Wasp | Greenwood Road | Weapon | ATK +20; 15% chance to Poison the target on attack |
| Roadside Cutpurse | Fallowfield Farms | Accessory | AGI +3; DEX +3; 20% chance to gain 1 to 100 zeny for each monster you kill |
| Burrow Mole | Fallowfield Farms | Weapon | Damage against small monsters +25%; ATK +10 |
| Grove Monkey | Greenwood Road | Accessory | AGI +4; ASPD +5% |
| Briar Spider | Greenwood Road | Shield | Damage taken from Poison attacks -35%; When hit, 10% chance to Poison the attacker; DEF +2 |
| Lucky Hare (chase) | Greenwood Road | Footgear | AGI +5; Perfect Dodge +5; When hit, 5% chance to gain movement speed +25% and FLEE +30 for 5 seconds |
| Old Tusker | Greenwood Road | Armor | Max HP +15%; VIT +4; Cannot be knocked back |
| Briar Matron | Greenwood Road | Garment | Damage taken from Insect monsters -30%; FLEE +15; Max HP +8%; When hit, 10% chance to cast Decrease AGI level 5 on the attacker |
| Capspore | Spore Hollow | Headgear | Resistance to Poison +60%; DEF +3; Max HP +300 |
| Rot Roach | Spore Hollow | Garment | Damage taken from Poison attacks -40%; FLEE +15 |
| Rook | Fallowfield Farms | Headgear | DEX +3; LUK +3; Resistance to Blind +50% |
| Furrow | Fallowfield Farms | Armor | VIT +3; Max HP +8%; Damage taken from Earth attacks -15% |
| Mosshopper | Mossgate Gardens | Shield | Max HP +10%; Damage taken from Earth attacks -20%; DEF +2 |
| Nutthief | Mossgate Gardens | Accessory | DEX +5; AGI +2; HIT +5 |
| Glowfly | Spore Hollow | Weapon | ATK +15; INT +2; 15% chance to put the target to Sleep on attack |
| Rootworm | Mossgate Gardens | Weapon | Damage against Plant monsters +30%; ATK +10 |
| Shriekroot | Spore Hollow | Shield | Damage taken from Plant monsters -35%; MDEF +5; When hit, 10% chance to Silence the attacker |
| Bloomtrap | Mossgate Gardens | Armor | Max HP +800; DEF +3; When hit, 10% chance to Stun the attacker |
| Hollow Bat (chase) | Spore Hollow | Weapon | ATK +10; 15% chance to drain 8% of damage dealt as HP |
| Pearl Snail | Spore Hollow | Shield | DEF +5; Damage taken from ranged attacks, spells included, -35%; Max HP +500 |
| Bloodwing | Spore Hollow | Garment | Damage taken from Shadow attacks -30%; FLEE +15; 5% chance to drain 10% of damage dealt as HP |
| Glowfly Queen (chase) | Spore Hollow | Headgear | Immune to Sleep; INT +4; Cast time -8%; When hit, 10% chance to put the attacker to Sleep |
| Brood Worker | Rotwood Den | Footgear | Weight limit +1000; Max HP +10% |
| Corpse Bloom | Rotwood Den | Weapon | Damage against Undead monsters +30%; 10% chance to Poison the target on attack |
| Brood Soldier | Rotwood Den | Armor | STR +4; DEF +5 |
| Brood Nurse | Rotwood Den | Accessory | Potions and food heal 25% more; VIT +3; Natural HP recovery +25% |
| Dead Delver (chase) | Rotwood Den | Weapon | Critical +12; Critical damage +20% |
| Root Lurker | Mossgate Gardens | Garment | FLEE +15; Damage taken from Brute monsters -20%; Enables Hiding |
| Hoarder | Mossgate Gardens | Accessory | LUK +3; HP recovered from healing items +15% |
| Thornmother | Mossgate Gardens | Shield | DEF +3; Reflects 8% of melee damage taken; Damage taken from Plant monsters -15% |
| Carrion Fly | Mirefen | Headgear | Resistance to Blind +60%; DEX +3; DEF +3 |
| Amber Egg Sac | Rotwood Den | Armor | MDEF +5; Damage taken from Earth attacks -30%; Max HP +12%; VIT +3 |
| Delver Foreman | Rotwood Den | Weapon | Damage against medium monsters +25%; ATK +15 |
| Brood Queen (chase) | Rotwood Den | Footgear | Max HP +12%; Max SP +12%; When hit, 10% chance to Stun the attacker |
| Hill Wolf (chase) | Wolfrun Hills | Weapon | Damage against Brute monsters and Doram players +30%; HIT +10 |
| Cave Bear | Wolfrun Hills | Armor | VIT +5; Max HP +10% |
| Rock Adder | Adderstone Gulch | Garment | Immune to Poison; FLEE +15 |
| Scrub Raccoon | Adderstone Gulch | Footgear | AGI +3; LUK +5; Enables Stone Fling |
| Snow Hare | Adderstone Gulch | Footgear | AGI +2; FLEE +8 |
| Frost Wisp | Adderstone Gulch | Weapon | MATK +10; 8% chance to cast Cold Bolt level 3 on attack |
| Ridge Ape | Adderstone Gulch | Armor | STR +2; VIT +2; Damage taken from Water attacks -10% |
| Whiteface | Adderstone Gulch | Garment | VIT +3; Damage taken from Water attacks -20% |
| Rimecoil | Adderstone Gulch | Weapon | Damage against Water monsters +20%; 5% chance to Freeze the target on attack |
| Reedcutter | Mirefen | Weapon | ATK +10; Damage against Fish monsters +15% |
| Shrineback | Mirefen | Shield | DEF +4; Damage taken from Earth attacks -20% |
| Vashk | Mirefen | Weapon | STR +2; Damage against Demihuman monsters +15%; 8% chance to cast Spear Stab level 3 on attack |
| Shroud Moth | Hangman's Grove | Garment | FLEE +8; Damage taken from Wind attacks -10% |
| Hangman | Hangman's Grove | Weapon | STR +2; Damage against Demihuman monsters +10%; 5% chance to make the target bleed on attack |
| Crag Condor | Wolfrun Hills | Headgear | HIT +10; Damage taken from Wind attacks -20%; DEX +2 |
| Poacher (chase) | Wolfrun Hills | Accessory | DEX +3; Ranged physical damage +12%; Double Strafe damage +25% |
| Poacher Trapper | Wolfrun Hills | Accessory | STR +3; Melee physical damage +10%; 5% chance to Stun the target on melee attack |
| Cairn Golem | Wolfrun Hills | Shield | DEF +6; Max HP +8% |
| Poacher Chief | Wolfrun Hills | Weapon | ATK +25; DEX +4; 15% chance to put the target to Sleep on attack |
| Old Greyback | Wolfrun Hills | Armor | Max HP +12%; Damage taken from Brute monsters -20%; When hit, 5% chance to gain ATK +20% for 10 seconds |
| Pack Leader | Wolfrun Hills | Garment | STR +4; FLEE +10; Damage against Brute monsters and Doram players +20% |
| Pale Newt | Moonlit Hollows | Weapon | ATK +15; 15% chance to Poison the target on attack; HIT +5 |
| Bog Rat | Moonlit Hollows | Footgear | AGI +4; FLEE +10 |
| Moon Jelly | Moonlit Hollows | Headgear | Resistance to Sleep +60%; Max SP +10%; INT +2 |
| Silt Crab | Moonlit Hollows | Shield | Damage taken from Fish monsters -35%; DEF +4 |
| Ink Squid | Moonlit Hollows | Garment | Resistance to Blind +60%; Damage taken from ranged attacks, spells included, -15%; FLEE +10 |
| Gloom Eel (chase) | Moonlit Hollows | Weapon | Damage against Water monsters +30%; Critical +5; 10% chance to cast Lightning Bolt level 5 on attack |
| Mire Kappa | Moonlit Hollows | Accessory | STR +4; Melee physical damage +8% |
| Mossback Turtle | Moonlit Hollows | Armor | DEF +6; Damage taken from Water attacks -20%; Max HP +5% |
| Fen Drake (chase) | Moonlit Hollows | Accessory | INT +3; Cold Bolt and Frost Diver damage +25% |
| Tomb Hopper | Moonlit Hollows F2 and F3 | Weapon | ATK +25; 15% chance to Stun the target on attack |
| Drowned Prisoner | Moonlit Hollows F2 and F3 | Footgear | Max HP +12%; Damage taken from Water attacks -20%; AGI +3 |
| Funeral Puppet (chase) | Moonlit Hollows F2 and F3 | Accessory | INT +3; Soul Strike and Napalm Beat damage +40% |
| Moonstone Sentinel | Moonlit Hollows F2 and F3 | Shield | DEF +6; Damage taken from ranged attacks, spells included, -25%; Max HP +500 |
| Moon Acolyte (chase) | Moonlit Hollows F2 and F3 | Headgear | INT +3; Healing skills heal 20% more; Max SP +10% |
| Chained Mourner | Moonlit Hollows F2 and F3 | Armor | Max HP +10%; VIT +4; When hit, 10% chance to Curse the attacker |
| Moon Fox (chase) | Moonlit Hollows F4 | Weapon | ATK +15; 10% chance on attack to gain ASPD +20% and Critical +20 for 5 seconds |
| Foxfire | Moonlit Hollows F4 | Garment | Damage taken from Fire attacks -40%; FLEE +15; When hit, 10% chance to cast Fire Bolt level 3 on the attacker |
| Masked Dancer (chase) | Moonlit Hollows F4 | Accessory | AGI +4; Perfect Dodge +6; When hit, 5% chance to gain Perfect Dodge +30 for 5 seconds |
| Lady's Sworn | Moonlit Hollows F4 | Armor | DEF +5; Max HP +12%; Damage taken from Demon monsters -15% |
| Deadeye Warden | Moonlit Hollows F2 | Garment | DEX +3; Ranged physical damage +12%; FLEE +10 |
| Moon Hermit | Moonlit Hollows F3 | Footgear | INT +3; DEX +3; Cast time -10% |
| Crypt Warden | Moonlit Hollows F3 | Armor | Max HP +15%; DEF +5; Damage taken from Shadow and Undead attacks -25% |
| Dune Crawler | Sunscorch Flats | Armor | Max HP +12%; DEF +4; Damage taken from Earth attacks -25% |
| Sunscale Lizard | Sunscorch Flats | Footgear | AGI +5; FLEE +12; ASPD +5% |
| Scrapper Kobold | Sunscorch Flats | Weapon | ATK +15; Damage against Insect monsters +30% |
| Kobold Slinger | Sunscorch Flats | Garment | Damage taken from ranged physical attacks -25%; DEX +3; FLEE +8 |
| Glass Scorpion (chase) | Whistling Spires | Weapon | Critical +12; Critical damage +20%; 10% chance to Poison the target on attack |
| Heat Shimmer | Sunscorch Flats | Headgear | FLEE +15; Perfect Dodge +4 |
| Dust Devil | Whistling Spires | Shield | Cannot be knocked back; DEF +4; Max HP +500 |
| Carrion Bat (chase) | Whistling Spires | Accessory | AGI +4; 15% chance to drain 6% of damage dealt as HP |
| Sunback Packleader | Sunscorch Flats | Armor | Max HP +15%; Damage taken from Fire attacks -30%; When hit, 5% chance to cast Fire Bolt level 5 on the attacker |
| Gilded Scarab | Sunscorch Flats | Accessory | LUK +5; Critical +5; 10% chance to gain up to 500 zeny for each monster you kill |
| Dune Wyrm | Sunscorch Flats | Weapon | ATK +25; Damage against Earth monsters +25%; 10% chance to cast Heaven's Drive level 3 on attack |
| Spirewing | Whistling Spires | Garment | AGI +4; FLEE +15; Damage taken from Wind attacks -15% |
| Embalmer's Acolyte | Embalmer's Crypt | Headgear | INT +3; Max SP +10%; Cast time -5% |
| Jackal Warden (chase) | Embalmer's Crypt | Weapon | Damage against Undead monsters +30%; HIT +10 |
| Asp Matron (chase) | Embalmer's Crypt | Garment | Immune to Poison and Curse; FLEE +10 |
| Sun Priest | Embalmer's Crypt | Accessory | INT +2; MATK +3%; Fire magic damage +10% |
| Crypt Mummy | Embalmer's Crypt | Armor | Max HP +10%; Damage taken from Shadow attacks -15% |
| Bound Servant | Embalmer's Crypt | Footgear | VIT +3; Max HP +400; 5% chance to Curse the attacker when hit by a physical attack |
| Crypt Ghoul | Embalmer's Crypt | Shield | Max HP +8%; Damage taken from Undead monsters -15%; 5% chance to Poison the attacker when hit by a physical attack |
| Jackal Lord | Embalmer's Crypt | Accessory | STR +2; AGI +2; ASPD +5% |
| Tomb Guardian | Embalmer's Crypt | Weapon | ATK +20; 5% chance to cast Magnum Break level 5 on attack |
| Embalmer | Embalmer's Crypt | Armor | VIT +3; Max HP +10%; Restores 1% of Max HP every 5 seconds |
| Canyon Chitterer | Chittering Canyon | Armor | AGI +2; VIT +2; Max HP +8% |
| Spine Cactus | Chittering Canyon | Shield | Reflects 5% of melee damage taken; DEF +3; Damage taken from Insect monsters -15% |
| Cliff Hornet | Chittering Canyon | Garment | AGI +3; FLEE +10; Damage taken from Wind attacks -15% |
| Shellback Beetle | Chittering Canyon | Footgear | VIT +3; DEF +4; Max HP +300 |
| Dustwing | Whistling Spires | Headgear | Immune to Sleep; AGI +2; FLEE +5 |
| Canyon Strider | Chittering Canyon | Accessory | AGI +3; ASPD +3%; HIT +10 |
| Ridge Mantis (chase) | Chittering Canyon | Weapon | Damage against Brute monsters +30%; Critical +8 |
| Canyon Brute (chase) | The Kings' Road | Garment | STR +4; ATK +5% |
| Scythe Matriarch | Chittering Canyon | Headgear | DEX +3; Critical damage +15% |
| Chirring Elder | Chittering Canyon | Footgear | AGI +4; FLEE +8; Max HP +5% |
| Canyon Chimera | Chittering Canyon | Weapon | ATK +20; Damage against Insect monsters +20%; 10% chance to cast Fire Ball level 5 on attack |
| Burrow Roller | The Burrow | Armor | DEF +4; VIT +2; Damage taken from Insect monsters -10% |
| Hive Drone | The Burrow | Accessory | AGI +2; HIT +8; ASPD +2% |
| Brood Pupa | The Burrow | Headgear | VIT +2; Max HP +5%; HP recovery +10% |
| Glowback Beetle (chase) | The Burrow | Garment | Immune to Blind; INT +3; Damage taken from Fire attacks -15% |
| Chitin Thief | The Burrow | Footgear | AGI +2; LUK +3; FLEE +8 |
| Hive Soldier | The Burrow | Weapon | Damage against Earth monsters +15%; ATK +10 |
| Ironclaw Scorpion (chase) | The Burrow | Armor | STR +3; VIT +3; DEF +5; Damage taken from Insect monsters -10% |
| Crimson Moth | The Burrow | Garment | INT +3; Immune to Sleep; Damage taken from Wind attacks -20% |
| Broodmaw | The Burrow | Armor | VIT +4; Max HP +10%; Damage taken from Poison attacks -25% |
| Hive Regent | The Burrow | Accessory | All stats +2; Damage taken from Insect monsters -15%; Damage against Insect monsters +15% |
| Gravel Viper | The Bitter Wells | Shield | VIT +2; Damage taken from Poison attacks -20%; Max HP +200 |
| Dune Runner | The Kings' Road | Footgear | AGI +3; FLEE +8; Max SP +50 |
| Gale Hound | Windswept Wastes | Accessory | AGI +2; DEX +2; Damage against Brute monsters +5% |
| Scrub Drake | Whistling Spires | Armor | VIT +3; Damage taken from Dragon monsters -15%; Max HP +5% |
| Thornwhip Vine | Windswept Wastes | Headgear | DEX +3; Ranged physical damage +5% |
| Sky Drake | Windswept Wastes | Garment | AGI +3; Damage taken from Wind attacks -15%; FLEE +5 |
| Howling Shade (chase) | Windswept Wastes | Weapon | Damage against Wind monsters +25%; ATK +10 |
| Stormmane Wolf (chase) | Windswept Wastes | Accessory | STR +3; AGI +3; ASPD +5% |
| Galefang | Windswept Wastes | Footgear | AGI +3; Max HP +5%; When hit, 5% chance to gain ASPD +10% for 5 seconds |
| Tempest Drake | Windswept Wastes | Shield | Damage taken from Wind attacks -25%; Damage taken from Dragon monsters -10%; MDEF +3 |
| Gale Serpent | Windswept Wastes | Garment | AGI +3; Damage taken from Wind attacks -15%; 10% chance to cast Lightning Bolt level 5 on attack |
| Mire Toad | The Bitter Wells | Footgear | AGI +2; Max HP +300; Damage taken from Water attacks -10% |
| Oasis Sundew | Mirage Oasis | Headgear | Immune to Poison; VIT +2; Max HP +3% |
| Shore Crab | Mirage Oasis | Shield | DEF +3; Damage taken from Fish monsters -15%; VIT +2 |
| Mirage Mote | Mirage Oasis | Accessory | INT +3; MATK +3%; Max SP +5% |
| Date Thief | Mirage Oasis | Garment | LUK +3; Perfect Dodge +3; AGI +2 |
| Miasma Cloud | The Bitter Wells | Armor | INT +2; MDEF +5; Damage taken from Poison attacks -15% |
| Reed Siren (chase) | Mirage Oasis | Accessory | INT +3; Cast time -5%; Magic attacks have a 10% chance to put the target to Sleep |
| Bladefin (chase) | Mirage Oasis | Weapon | Damage against Fire monsters +25%; ATK +10 |
| Grand Toad | Mirage Oasis | Armor | STR +4; HIT +15; Max HP +5%; Attacks have a 10% chance to Poison the target |
| Oasis Leviathan | Mirage Oasis | Garment | DEX +4; FLEE +12; When hit, 10% chance to gain FLEE +30 for 5 seconds |
| Old Sawtooth | Mirage Oasis | Weapon | STR +3; Damage against Water monsters +30%; Attacks have a 10% chance to Stun the target |
| Bitter Leech | The Bitter Wells | Footgear | VIT +2; Max HP +300; Attacks have a 3% chance to drain 5% of damage dealt as HP |
| Deepdrinker | The Bitter Wells | Armor | VIT +4; Max HP +10%; Damage taken from Poison attacks -20% |
| Tomb Legionnaire | Valley of Kings | Accessory | STR +2; Max HP +200; Damage taken from Undead monsters -10% |
| Bone Archer | Valley of Kings | Garment | Damage taken from ranged physical attacks -10%; DEX +2; AGI +1 |
| Burial Doll | The Kings' Road | Accessory | INT +2; DEX +2; Max SP +100 |
| Obelisk Golem | Valley of Kings | Shield | DEF +3; VIT +2; Damage taken from Earth attacks -10% |
| Tomb Wraith | Valley of Kings | Headgear | Immune to Curse; INT +2; Max SP +5% |
| Tomb Charger | The Kings' Road | Footgear | AGI +2; FLEE +5; Damage taken from Dark attacks -15% |
| Gorgon (chase) | Valley of Kings | Weapon | ATK +15; Attacks have a 10% chance to Stone Curse the target; Damage against Demi-Human monsters and players +15% |
| Royal Guard (chase) | Valley of Kings | Armor | VIT +3; Reflects 15% of melee physical damage taken; Damage taken from Demi-Human monsters and players -15% |
| Tomb Champion | Valley of Kings | Shield | DEF +4; MDEF +3; Damage taken from Undead monsters -20%; When hit, 10% chance to Stun the attacker |
| Tomb Hierophant | Valley of Kings | Headgear | INT +4; MATK +6%; Max SP +8%; Magic attacks have a 10% chance to Curse the target |
| Pharaoh's Shade | Valley of Kings | Armor | VIT +3; MDEF +5; Max HP +8%; When hit, 10% chance to cast Soul Strike level 5 on the attacker |
| Last Vizier | The Kings' Road | Headgear | All Stats +1; Damage against Undead and Demon monsters +6% |
| Ember Wisp | Sun King's Descent | Accessory | DEX +2; MATK +3%; Max SP +50 |
| Cinder Scorpion | Sun King's Descent | Garment | Damage taken from Fire attacks -15%; AGI +2; FLEE +5 |
| Forge Drudge | Sun King's Descent | Armor | VIT +2; Max HP +6% |
| Furnace Hound | Sun King's Descent | Footgear | AGI +2; Max HP +5%; DEX +1 |
| Sun Djinn | Sun King's Descent | Headgear | INT +2; Attacks have a 5% chance to cast Fire Bolt level 3; MDEF +2 |
| Ash Drake | Sun King's Descent | Weapon | STR +2; ATK +10; Damage against Dragon monsters +15% |
| Pyre Spirit | Sun King's Descent | Shield | Damage taken from Fire attacks -20%; MDEF +3; INT +1 |
| Brand Imp (chase) | Sun King's Descent | Weapon | ATK +10; Damage against Earth monsters +20%; Attacks have a 5% chance to cast Fire Bolt level 5 |
| Magma Colossus (chase) | Sun King's Descent | Armor | Armor becomes Fire element; VIT +3; Max HP +5% |
| Molten Salamander | Sun King's Descent | Garment | Damage taken from Fire attacks -25%; Max HP +8%; FLEE +10 |
| Cinderhorn | Sun King's Descent | Footgear | AGI +3; DEX +2; Max HP +8%; Max SP +8% |
| Sun Courtier | Sun King's Sanctum | Headgear | INT +2; Resistance to Sleep +50%; Max SP +5% |
| Gilded Sentinel | Sun King's Sanctum | Armor | VIT +2; DEF +2; Damage taken from Neutral attacks -5% |
| Royal Mummy (chase) | Sun King's Sanctum | Garment | Max HP +8%; Damage taken from Undead monsters -20%; When hit, 5% chance to Curse the attacker |
| Gilded Mimic (chase) | Sun King's Sanctum | Accessory | LUK +4; Critical +8; Damage against Formless monsters +20% |
| Sun King | Sun King's Sanctum | Weapon | STR +3; ATK +5%; Damage against Undead monsters +20%; Attacks have a 5% chance to cast Fire Bolt level 5 |
| Vine Iguana | Strangler's Path | Footgear | AGI +3; Max HP +6%; FLEE +5 |
| Leafcat Stalker | Strangler's Path | Weapon | AGI +2; Critical +8; Damage against Brute monsters +15% |
| Quillback | The Briarwood | Armor | VIT +3; DEF +4; When hit, 5% chance to make the attacker bleed |
| Canopy Beetle | Strangler's Path | Shield | DEF +1; Damage taken from Insect monsters -20%; Max HP +4% |
| Thornrose | The Briarwood | Garment | Damage taken from Wind attacks -20%; FLEE +8; AGI +2 |
| Mandrake Shrieker | Strangler's Path | Headgear | INT +2; Resistance to Silence +50%; Max SP +5% |
| Strangler Vine (chase) | Strangler's Path | Accessory | STR +3; DEX +3; Attacks have a 10% chance to Poison the target; Damage against Plant monsters +20% |
| Bramble Bear (chase) | Strangler's Path | Armor | VIT +3; Max HP +8%; Damage taken from Brute monsters -15% |
| Briarhide | Strangler's Path | Garment | VIT +4; Max HP +8%; Reflects 5% of melee damage taken |
| The Green Shadow | Strangler's Path | Weapon | AGI +4; Critical +12; Damage against Earth monsters +20% |
| Briarking Hob | The Briarwood | Shield | VIT +2; Damage taken from Plant monsters -20%; When hit, 5% chance to heal 150 HP a second for 5 seconds |
| Root Weevil | The Rootdeep | Footgear | VIT +3; Max HP +6%; DEF +1 |
| Rootborer | The Rootdeep | Weapon | STR +2; Damage against Earth monsters +15%; ATK +10; HIT +5 |
| Blindroot Mole | The Rootdeep | Headgear | DEX +3; Resistance to Blind +50%; HIT +5 |
| Rot Nymph | The Rootdeep | Garment | Damage taken from Dark attacks -20%; MDEF +3; INT +2 |
| Lost Digger | The Rootdeep | Armor | VIT +2; DEF +3; Damage taken from Undead monsters -10% |
| Root Gnome | The Rootdeep | Shield | Damage taken from Earth attacks -20%; Max HP +4%; VIT +1 |
| Bloodroot (chase) | The Rootdeep | Accessory | VIT +4; Max HP +8%; Attacks have a 10% chance to restore 10% of the damage dealt as HP; Damage taken from Fire attacks -10% |
| Rot Miasma (chase) | The Sinkmire | Weapon | STR +2; Attacks have a 10% chance to Poison the target and a 5% chance to Curse it; Damage against Plant and Brute monsters +15% |
| Heartrot Leech | The Rootdeep | Weapon | ATK +3%; MATK +3%; HP recovery from skills and healing items -5% |
| Elder Rootworm | The Rootdeep | Garment | AGI +1; Max HP +8%; Damage taken from Earth attacks -25%; Damage taken from Plant monsters -15% |
| Grave Collector | The Rootdeep | Accessory | STR +3; DEX +3; Damage against Undead monsters +20%; Attacks have a 10% chance to Curse the target; Gain 30 HP for each monster you kill |
| Rotheart | The Rootdeep | Armor | VIT +3; Max HP +10%; Damage taken from Earth attacks -20%; When hit, 5% chance to cast Heaven's Drive level 3 on the attacker |
| Ironhide Warrior | Deep Jungle | Weapon | STR +2; ATK +10; HIT +10; Damage against Demi-Human monsters and players +10% |
| Ironhide Hunter | Deep Jungle | Headgear | DEX +4; Ranged physical damage +5%; HIT +5 |
| Canopy Ape | Deep Jungle | Footgear | AGI +4; FLEE +10; Critical +5 |
| Jungle Viper | Deep Jungle | Garment | Damage taken from Poison attacks -20%; Resistance to Poison +50%; AGI +1 |
| Vine Orc | Deep Jungle | Armor | VIT +3; Max HP +6%; DEF +1 |
| Mudback Bear | The Sinkmire | Shield | Damage taken from Brute monsters -20%; Max HP +4%; VIT +1 |
| Bog Hydra (chase) | The Sinkmire | Weapon | Damage against Earth and Fire monsters +15%; Attacks have a 10% chance to cast Cold Bolt level 3 |
| War Totem (chase) | Deep Jungle | Accessory | STR +3; ATK +10; Attacks have a 10% chance to Stun the target; Damage against Demi-Human monsters and players +20% |
| Warboss Grukk | Deep Jungle | Weapon | ATK +5%; Attacks have a 5% chance to hit everything within 1 cell of the target for 5 seconds |
| Chief Ironhide | Deep Jungle | Footgear | STR +4; ATK +5%; Max HP +10%; Damage taken from Demi-Human monsters and players -10% |
| Mire Hag | The Sinkmire | Headgear | INT +3; Poison and Water magic damage +10% |
| Silk Moth | Webwood | Headgear | INT +2; Resistance to Sleep +50%; MDEF +3 |
| Blood Gnat | Webwood | Accessory | AGI +4; FLEE +10; Critical +5; Attacks have a 5% chance to restore 5% of the damage dealt as HP |
| Webwood Weaver | Webwood | Shield | Damage taken from Poison attacks -20%; VIT +2; Max HP +3% |
| Webwood Centipede | The Briarwood | Weapon | Attacks have a 5% chance to Poison the target; Damage against Insect monsters +20%; ATK +10 |
| Webbed Treant | Webwood | Armor | Max HP +8%; Damage taken from Earth attacks -10%; VIT +1 |
| Lichenback Tortoise | The Briarwood | Footgear | DEF +3; VIT +2; Max HP +4% |
| Silk Matriarch (chase) | Webwood | Garment | Damage taken from Insect monsters -20%; Max HP +5%; Resistance to Poison +50% |
| Cocoon Imp (chase) | Webwood | Accessory | Attacks have a 10% chance to Curse the target; Damage against Demon monsters +20%; INT +3; DEX +3 |
| Cocooned Knight | Webwood | Armor | VIT +2; Max HP +8%; When hit, 5% chance to take 25% less damage from monsters for 4 seconds |
| Grotto Spider | Spider Grotto | Footgear | AGI +3; FLEE +10; Max HP +5% |
| Brood Crawler | Spider Grotto | Weapon | Attacks have a 5% chance to Blind the target; Damage against Shadow monsters +20%; ATK +10 |
| Silkfly | The Briarwood | Headgear | Resistance to Silence +50%; AGI +3; FLEE +8 |
| Grotto Centipede | Spider Grotto | Armor | Damage taken from Poison attacks -15%; Max HP +7%; VIT +1 |
| Grotto Hornet | Spider Grotto | Accessory | DEX +3; ASPD +5%; HIT +10 |
| Venom Spore | Spider Grotto | Shield | Damage taken from Demon monsters -15%; Resistance to Confusion +50%; VIT +1 |
| Spider Egg Sac | Spider Grotto | Garment | Max HP +7%; Natural HP recovery +30%; VIT +3 |
| Pitcher Trap (chase) | The Sinkmire | Weapon | Damage against Insect monsters +25%; ATK +20; Attacks have a 10% chance to Poison the target |
| Bog Fume (chase) | The Sinkmire | Armor | Damage taken from Poison attacks -20%; Resistance to Curse +50%; Max HP +3%; VIT +1 |
| Venomhide | Spider Grotto | Footgear | Max HP +6%; Resistance to Poison +50%; Damage taken from Poison attacks -15% |
| Grandweaver | Spider Grotto | Shield | VIT +2; Damage taken from Insect monsters -25%; When hit, 5% chance to web the attacker in place |
| Temple Warden | Overgrown Ruins | Armor | Resistance to Stun +50%; Max HP +3%; DEF +2 |
| Ruin Raider | Overgrown Ruins | Weapon | ATK +20; Critical +5; ASPD +3%; Attacks have a 5% chance to make the target Bleed |
| Rubble Crawler | Overgrown Ruins | Footgear | Damage taken from Earth attacks -15%; VIT +3; Max HP +4% |
| Mossy Colossus | Overgrown Ruins | Shield | Damage taken from Formless monsters -15%; DEF +3; VIT +2 |
| Vine Dryad | Overgrown Ruins | Headgear | Resistance to Sleep +50%; INT +3; Natural SP recovery +20%; Max SP +3% |
| Vine-Choked Statue | Overgrown Ruins | Garment | Damage taken from ranged attacks -10%; Resistance to Blind +50%; VIT +1 |
| Raider Captain Sella | Overgrown Ruins | Accessory | Flee +8; Damage against Demi-Human monsters +6%; When hit, 5% chance to blind the attacker |
| Mossbound Idol | Overgrown Ruins | Armor | Max HP +8%; Damage taken from Earth attacks -12%; Damage taken from Water attacks -12% |
| Lost Temple Blade (chase) | The Sunken Archive | Weapon | Critical +12; ATK +15; Damage against Demon monsters +20% |
| Cursed Scripture (chase) | The Sunken Archive | Accessory | INT +3; MATK +5%; Resistance to Curse +50% |
| Inkling | The Sunken Archive | Garment | FLEE +5; Damage taken from Dark attacks -10%; Resistance to Blind +50% |
| The Late Librarian | The Sunken Archive | Shield | INT +3; Damage taken from Undead monsters -20%; Resistance to Silence +50% |
| Wrecker Cutthroat | Wreckers' Coast | Weapon | ATK +20; Damage against Demi-Human monsters +15%; Critical +5 |
| Bull Seal | Wreckers' Coast | Armor | Max HP +6%; Damage taken from Water attacks -10%; VIT +3 |
| Rockpool Star | Wreckers' Coast | Footgear | Resistance to Freeze +50%; AGI +2; FLEE +8 |
| Barnacle Crawler | Wreckers' Coast | Shield | Damage taken from Fish monsters -15%; DEF +3; VIT +2 |
| Tidewrack Lurker | The Shipgraveyard | Garment | Resistance to Poison +50%; Damage taken from Poison attacks -10%; Max HP +3% |
| Wreck Gull | Wreckers' Coast | Headgear | DEX +4; HIT +10; AGI +2; Critical +3 |
| Beacon Keeper (chase) | Wreckers' Coast | Accessory | INT +4; MATK +7%; Fire Bolt damage +10% |
| Drift Kraken (chase) | The Shipgraveyard | Armor | Damage taken from Ghost attacks -20%; Resistance to Curse +50%; Max HP +5% |
| Lampwing | Wreckers' Coast | Garment | AGI +2; Damage taken from Fire attacks -15%; Resistance to Blind +50% |
| The Keel Widow | Wreckers' Coast | Accessory | INT +2; Water magic damage +10%; Damage taken from Water attacks -5% |
| Drowned Pirate | Smugglers' Cove | Weapon | ATK +20; Damage against Water monsters +15%; STR +2 |
| Drowned Reader | The Sunken Archive | Shield | Damage taken from Water attacks -20%; MDEF +5; INT +2 |
| Smuggler Lookout | Smugglers' Cove | Headgear | DEX +4; Damage with ranged physical attacks +7%; HIT +5 |
| Powder Imp | Smugglers' Cove | Garment | Damage taken from Fire attacks -20%; FLEE +8; AGI +2 |
| Cove Otter | The Shipgraveyard | Footgear | AGI +3; ASPD +4%; FLEE +8 |
| Bilge Squatter | The Shipgraveyard | Armor | VIT +2; DEF +3; Resistance to Stun +30% |
| Smugglers' Mine | Smugglers' Cove | Accessory | STR +3; ATK +15; Resistance to Stun +30% |
| Grotto Pike | The Sunken Archive | Weapon | ATK +20; Attacks have a 5% chance to make the target Bleed; HIT +10; Damage against Fish monsters +10% |
| Drowned Smuggler (chase) | Smugglers' Cove | Garment | Damage taken from Undead monsters -20%; Max SP +10%; Resistance to Confusion +50% |
| Cargo Brute (chase) | Smugglers' Cove | Armor | STR +5; Max HP +10%; Attacks have a 5% chance to Stun the target |
| Quartermaster Rusk | Smugglers' Cove | Armor | VIT +2; Damage taken from Fire attacks -10%; Resistance to Stun +30% |
| Captain Saltbones | Smugglers' Cove | Weapon | STR +2; Critical +5; Damage against Demi-Human monsters +8% |
| The Wreckmonger | The Shipgraveyard | Footgear | LUK +3; Max HP +4%; Damage taken from Water attacks -10% |
| The Hymnbreaker | Drowned Isle | Garment | MDEF +6; Max SP +5%; Resistance to Silence +30% |
| Drowned Pilgrim | Drowned Isle | Armor | VIT +2; Max HP +4%; Resistance to Curse +50% |
| Hymnless Acolyte | Drowned Isle | Headgear | INT +3; MDEF +3; Resistance to Silence +50% |
| Bonefin | Drowned Isle | Weapon | ATK +20; Damage against Undead monsters +10%; HIT +10 |
| Saltmarsh Toad | The Sinkmire | Footgear | AGI +2; Max HP +5%; Resistance to Poison +50% |
| Brine Whelp | The Shipgraveyard | Garment | AGI +2; FLEE +8; Resistance to Freeze +50% |
| Drowned Gunner | Drowned Isle | Accessory | DEX +3; HIT +10; Ranged physical damage +5% |
| Faithless Templar (chase) | Drowned Isle | Weapon | STR +3; Damage against Undead monsters +15%; Ignores 30% of Undead monsters' DEF |
| Tyrant's Hound (chase) | Drowned Isle | Footgear | AGI +4; ASPD +5%; FLEE +10; Attacks have a 5% chance to Freeze the target |
| Drowned Chorister | Drowned Temple | Headgear | INT +2; Max SP +5%; Resistance to Sleep +50% |
| Bell-Bound Penitent | Drowned Temple | Garment | VIT +2; MDEF +3; Resistance to Curse +50% |
| Ossuary Hopper | Drowned Temple | Footgear | VIT +2; Max HP +5%; Resistance to Stun +30% |
| Font Horror | Drowned Temple | Shield | Max HP +4%; Damage taken from Water attacks -10%; Resistance to Poison +50% |
| Font Spawn | Drowned Temple | Footgear | Max SP +4%; Natural SP recovery +25%; MDEF +3 |
| Abyssal Deacon | Drowned Temple | Accessory | INT +3; MATK +4%; MDEF +3 |
| Reliquary Doll | Drowned Temple | Weapon | ATK +25; Damage against Demon monsters +10%; Critical +5 |
| Tidebound Knight (chase) | Drowned Temple | Armor | VIT +4; Max HP +10%; Reflects 10% of melee damage taken |
| Drowned Abbess (chase) | Drowned Temple | Accessory | INT +2; MATK +5%; Cast time -8% |
| Belfry Gremlin | Drowned Temple | Garment | AGI +3; FLEE +15; Damage taken from Demon monsters -20%; Resistance to Silence +50% |
| Font Devourer | Drowned Temple | Weapon | STR +3; Damage against Water monsters +25%; Damage against Demon monsters +15%; Gain 20 HP for each monster you kill |
| Honor Guard | Tyrant's Throne | Footgear | AGI +3; FLEE +10; Max HP +5% |
| Tide Herald | Tyrant's Throne | Garment | Damage taken from Water attacks -10%; FLEE +8; Max HP +3% |
| Coral Bulwark | Tyrant's Throne | Shield | DEF +3; VIT +1; Damage taken from Water attacks -15% |
| Knight of the Deep (chase) | Tyrant's Throne | Weapon | STR +2; ATK +15; Damage against Large monsters +10%; Damage against Water monsters +15% |
| Tide Elemental (chase) | Tyrant's Throne | Headgear | INT +3; MATK +6%; Water magic damage +15% |
| Gallows Tree | Gallows Heath | Garment | Resistance to Curse +50%; Max HP +4%; Damage taken from Shadow attacks -10% |
| Headless Knight | Gallows Heath | Armor | VIT +3; Max HP +5%; Resistance to Stun +30% |
| Moor Butcher | Cauldron Moor | Weapon | ATK +20; Damage against Undead monsters +15%; Attacks have a 5% chance to make the target Bleed |
| Grave Robber | Gallows Heath | Accessory | Resistance to Poison +50%; VIT +2; Max HP +4% |
| Hanged Man | Gallows Heath | Headgear | Resistance to Curse and Silence +30%; INT +2; MDEF +3 |
| Lantern Lad | Gallows Heath | Shield | Damage taken from Undead monsters -15%; DEF +3; VIT +2 |
| Coven Witch (chase) | Cauldron Moor | Accessory | INT +4; MATK +5%; Shadow magic damage +15% |
| Moor Nightmare (chase) | Cauldron Moor | Footgear | AGI +4; FLEE +12; Max HP +5%; Attacks have a 10% chance to put the target to Sleep |
| Fen Shroud | Cauldron Moor | Garment | Damage taken from Undead monsters -20%; Max HP +6%; Resistance to Curse and Blind +50% |
| Headless Rider | Gallows Heath | Footgear | AGI +3; Max HP +6%; Damage taken from Undead monsters -8% |
| Barrow King | Gallows Heath | Weapon | STR +3; Damage against Undead monsters +25%; Damage against Shadow monsters +15%; Attacks have a 3% chance to Stun the target; Max HP +5% |
| Wicker Effigy | Cauldron Moor | Weapon | ATK +15; MATK +15; Attacks have a 3% chance to cast Level 5 Fire Ball |
| Grandam Sourdock | Cauldron Moor | Accessory | VIT +2; INT +2; Healing items restore 25% more |
| Veiled Mourner | Weeping Fields | Garment | Damage taken from Earth attacks -15%; Max HP +4%; FLEE +12 |
| Weeping Widow | Weeping Fields | Headgear | Resistance to Curse and Blind +30%; Max SP +5%; INT +2 |
| River Wraith | Weeping Fields | Armor | Max HP +6%; Damage taken from Undead monsters -10%; VIT +2 |
| Grief Willow | Weeping Fields | Shield | Damage taken from Water attacks -15%; DEF +3; Max HP +3% |
| Mire Pilgrim | Weeping Fields | Footgear | VIT +3; Max HP +5%; Resistance to Poison +30% |
| Barghest | Weeping Fields | Footgear | AGI +3; FLEE +12; Damage taken from Shadow attacks -15%; Max HP +6%; ASPD +4% |
| Will-o'-the-Mire | Weeping Fields | Accessory | INT +3; Damage taken from Water attacks -15%; MATK +6%; Resistance to Blind +50%; Max SP +5% |
| Brinewalker | Nameless Shore | Armor | Max HP +6%; Damage taken from Water attacks -15%; VIT +2 |
| Shore Ghoul | Nameless Shore | Footgear | Max HP +5%; HP recovery +40%; Resistance to Stun +30% |
| Wailing Wife | Nameless Shore | Headgear | Resistance to Silence and Sleep +30%; Max SP +5%; DEX +2 |
| Shellback Crawler | Nameless Shore | Shield | DEF +3; Damage taken from Water attacks -10%; Damage taken from Fish monsters -15% |
| Salt Wight | Nameless Shore | Garment | Damage taken from Water attacks -10%; Resistance to Blind +50%; FLEE +10 |
| Inkmaw | Nameless Shore | Headgear | DEX +4; HIT +18; Resistance to Blind and Poison +50%; Max SP +5% |
| Bosun Crake | Nameless Shore | Armor | Max HP +8%; Damage taken from Undead monsters -15%; Damage taken from melee attacks -6%; Resistance to Stun +50%; VIT +2 |
| Lady of Sorrows (chase) | Drowner's Ford | Weapon | ATK +20; Damage against Undead monsters +25%; Attacks have a 5% chance to turn 5% of the damage dealt into HP; Attacks have a 10% chance to Silence the target |
| Ferryman's Shade (chase) | Drowner's Ford | Accessory | AGI +3; ASPD +5%; Attacks have a 3% chance to cast Soul Strike level 3 on the target |
| Tide Revenant (chase) | Drowner's Ford | Weapon | ATK +20; Damage against Undead monsters +20%; Attacks have a 3% chance to cast Fire Bolt level 3 on the target |
| Bell Siren (chase) | Drowner's Ford | Accessory | INT +3; Cast time -5%; Max SP +5%; Magic attacks have a 5% chance to cast Cold Bolt level 3 on the target |
| Mudlark | Drowner's Ford | Accessory | LUK +3; FLEE +8; 10% chance of up to 300 zeny from each kill |
| Toll-Keeper | Drowner's Ford | Weapon | ATK +20; MATK +20; Damage against boss monsters +5% |
| Charred Monk | Ashen Cathedral | Armor | Max HP +5%; Damage taken from Fire attacks -15%; STR +2 |
| Cinder Nun | Ashen Cathedral | Headgear | Resistance to Blind and Curse +30%; INT +2; Max SP +5% |
| Flagellant | Ashen Cathedral | Footgear | Max HP +6%; AGI +2; FLEE +10 |
| Soot Gargoyle | Ashen Cathedral | Garment | Damage taken from ranged attacks -10%; Damage taken from Wind attacks -15%; DEX +3 |
| Relic Keeper | Ashen Cathedral | Shield | DEF +2; Damage taken from Undead monsters -15%; Resistance to Stone +30% |
| Censer Bearer (chase) | Ashen Cathedral | Weapon | ATK +20; Damage against Demon monsters +20%; Damage against Shadow monsters +10% |
| Ashen Saint (chase) | Ashen Cathedral | Accessory | INT +3; Fire magic damage +15%; Max SP +5%; Magic attacks have a 5% chance to cast Fire Ball level 3 on the target |
| Pyre Abbot | Ashen Cathedral | Footgear | Max HP +8%; Max SP +8%; Damage taken from Fire attacks -10%; INT +2; Resistance to Silence +50% |
| Bellwarden | Ashen Cathedral | Shield | DEF +2; Damage taken from Shadow attacks -15%; Damage taken from Undead monsters -10%; Resistance to Stun and Blind +50% |
| Ash Bishop | Ashen Cathedral | Headgear | INT +3; Fire magic damage +10%; Holy magic damage +10% |
| Fallen Seraph | Damned City | Shield | DEF +2; Damage taken from Demon monsters -15%; Resistance to Silence +30% |
| Pit Imp | Damned City | Headgear | Resistance to Confusion and Sleep +30%; DEX +2; Max SP +5% |
| Damned Sellsword | Damned City | Armor | Max HP +5%; Resistance to Bleeding +30%; STR +2; VIT +1 |
| Gate Hound | Damned City | Footgear | Max HP +5%; Damage taken from Fire attacks -15%; AGI +2 |
| Hell's Jester | Damned City | Accessory | LUK +3; Perfect Dodge +4; Resistance to Curse +30%; Critical +5 |
| Ash Duelist | Damned City | Garment | Perfect Dodge +4; DEX +3; Damage taken from melee attacks -10% |
| Blood Countess (chase) | Damned City | Accessory | Physical attacks have a 10% chance to restore 5% of the damage dealt as HP; Attack speed +5%; STR +3; Damage against Demi-Human monsters +15% |
| Hell Warden (chase) | Damned City | Weapon | ATK +20; Damage against large monsters +20%; Physical attacks have a 5% chance to Stun the target |
| Masked Courtier | Damned City | Garment | Damage taken from Dark, Ghost, Fire and Water attacks -6% |
| Sin-Eater | Damned City | Armor | Max HP +5%; Restores 300 HP when you kill a monster |
| Crowd Shade | Damned City | Accessory | LUK +3; HIT +10; Damage against Ghost monsters +15% |
| Chained Beast | Damned City | Weapon | ATK +20; Physical damage against Medium monsters +15%; Attacks have a 5% chance to make the target bleed |
| Iron Turnkey | Damned City | Armor | Max HP +8%; DEF +3; Damage taken from Demon monsters -15%; Resistance to Stun +50% |
| Painted Duchess | Damned City | Garment | Damage taken from Ghost attacks -20%; Resistance to Curse +50%; INT +3; Max SP +8%; FLEE +10 |
| Pit Champion | Damned City | Headgear | STR +4; HIT +6; Critical +8; Critical damage +15%; Resistance to Stun +50% |
| Hellhound | Burning Deep | Footgear | Max HP +5%; Damage taken from Fire attacks -15%; VIT +2 |
| Cinder Fiend | Burning Deep | Weapon | Damage against Water monsters +10%; Damage against Demon monsters +10%; ATK +20 |
| Ember Skull | Ashen Cathedral | Shield | Damage taken from Fire attacks -15%; Damage taken from Demon monsters -15%; MDEF +3 |
| Hellfire Mule | Burning Deep | Accessory | STR +2; VIT +2; Max HP +5%; Damage taken from Demon monsters -10% |
| Forge Bull | Burning Deep | Garment | Damage taken from Fire attacks -10%; DEF +2; Resistance to Stun +30%; VIT +1 |
| Slag Construct | Burning Deep | Armor | DEF +2; Max HP +5%; Damage taken from large monsters -10% |
| Magma Sprite | Burning Deep | Headgear | INT +2; MATK +5%; Max SP +5% |
| Kiln Knight (chase) | Burning Deep | Armor | Max HP +5%; Damage taken from Fire attacks -20%; STR +3; DEF +1 |
| Ashbound Ronin (chase) | Burning Deep | Weapon | Critical +10; Critical damage +15%; Damage against Demi-Human monsters +10% |
| Slagforged Colossus | Burning Deep | Shield | DEF +2; Damage taken from Fire attacks -20%; Max HP +8%; Resistance to Stun +50% |
| Slag Wyrm | Burning Deep | Footgear | Max HP +8%; Max SP +8%; Damage taken from Fire attacks -15%; AGI +3; FLEE +10 |
| Molten Mass | Burning Deep | Shield | VIT +3; Max HP +3%; Damage taken from Fire attacks -12% |
| Emberlord | Burning Deep | Weapon | ATK +20; MATK +20; Damage against Fire monsters +20% |
| Keening Dowager | Pale Throne | Headgear | INT +2; Damage taken from Shadow attacks -15%; Resistance to Silence +30%; MDEF +2 |
| Throne Guard | Pale Throne | Shield | DEF +2; Damage taken from Undead monsters -15%; Max HP +5% |
| Pallid Shade | Pale Throne | Garment | Damage taken from Ghost attacks -15%; Flee +10; AGI +3 |
| Despair (chase) | Pale Throne | Weapon | Damage against Undead monsters +15%; Damage against Ghost monsters +15%; STR +2; ATK +15 |
| Pale Chamberlain | Pale Throne | Armor | Max HP +8%; Damage taken from Demon monsters -15%; Damage taken from Shadow attacks -10%; VIT +3; MDEF +5 |
| Knight of the Pale | Pale Throne | Garment | STR +2; Max HP +4%; Damage taken from Dark attacks -12% |
| Pale King | Pale Throne | Headgear | STR +3; INT +3; Damage against Undead monsters +10%; Resistance to Stun +30% |
| Storm Harpy | Windscar Heights | Garment | Damage taken from Wind attacks -15%; Flee +10; AGI +2; Max HP +3% |
| Thundergoat | Windscar Heights | Armor | Max HP +6%; DEF +2; Damage taken from Wind attacks -10% |
| Gale Spirit | Windscar Heights and the Allfather's Temple | Accessory | ASPD +5%; AGI +2; DEX +2; Flee +3 |
| Lodestone Golem | Windscar Heights | Footgear | VIT +2; DEF +5; Max HP +5%; Damage taken from Wind attacks -8% |
| Cliffhoof | Cloudbreak Ridge | Footgear | Max HP +7%; AGI +3; Flee +8 |
| Cloud Ray | Cloudbreak Ridge | Garment | AGI +2; Flee +10; Max HP +4%; Damage taken from Water attacks -10% |
| Thunderbeak | Cloudbreak Ridge | Weapon | Damage against Water monsters +15%; Damage against Brute monsters +10%; ATK +15 |
| Storm Eye (chase) | Cloudbreak Ridge | Headgear | DEX +3; INT +3; Ranged physical damage +10% |
| Thunderhead Owl | Windscar Heights | Headgear | DEX +4; INT +3; Damage taken from Wind attacks -20%; Max SP +8%; Cast time -5% |
| Squall Strider | Cloudbreak Ridge | Shield | DEF +2; Damage taken from Wind attacks -20%; Max HP +8%; Resistance to Stun +50% |
| Frost Troll | Rimeholt | Shield | DEF +2; Damage taken from Water attacks -15%; Max HP +5% |
| Hoarfrost Wraith | Rimeholt | Garment | Damage taken from Water attacks -15%; Damage taken from Demon monsters -10%; Flee +8; AGI +2 |
| Rime Giant | Rimeholt | Armor | Max HP +8%; VIT +2; Damage taken from Water attacks -10% |
| Frost Hag | Rimeholt | Headgear | INT +3; MATK +6%; Max SP +5% |
| Rime Shard | Rimeholt | Accessory | INT +2; DEX +3; Cast time -5%; Max SP +3% |
| Rime Mammoth | Rimeholt | Weapon | Damage against Fire monsters +15%; Damage against large monsters +10%; ATK +10 |
| Snow Maiden (chase) | Rimeholt | Footgear | Max HP +7%; Max SP +7%; AGI +3; Damage taken from Water attacks -10% |
| Permafrost Beetle | Rimeholt | Armor | VIT +3; DEF +15; Damage taken from Earth attacks -10% |
| Frostvein Mineral | Rimeholt | Accessory | DEX +4; INT +4; Damage taken from Water attacks -15%; Max SP +7%; Cast time -6% |
| Rimemane Prowler | Rimeholt | Footgear | AGI +4; Max HP +8%; Damage taken from Water attacks -15%; Flee +8; Resistance to Bleeding +30% |
| Fimbul Shade | Rimeholt | Garment | Damage taken from Water attacks -20%; Damage taken from Demon monsters -15%; Max HP +7%; Resistance to Freeze +50% |
| Roost Drake | Wyrm's Roost | Armor | Max HP +5%; Damage taken from Fire attacks -15%; DEF +2 |
| Venom Wyrm | Wyrm's Roost | Garment | Damage taken from Poison attacks -15%; Resistance to Poison +30%; Flee +5; AGI +2 |
| Roost Wyrmling | Wyrm's Roost | Footgear | Max HP +6%; AGI +2; VIT +2; Flee +6 |
| Eggthief Skulk | Wyrm's Roost | Footgear | AGI +3; Flee +10; Max HP +3%; Damage taken from Shadow attacks -10% |
| Gilded Coinswarm | Wyrm's Roost | Garment | LUK +3; Damage taken from Neutral attacks -8%; Damage taken from Ghost attacks -15% |
| Goldscale Drake | Wyrm's Roost | Shield | Damage taken from Dragon monsters -15%; DEF +2; Max HP +5% |
| Roost Tyrant (chase) | Wyrm's Roost | Weapon | Damage against Dragon monsters +15%; Damage against large monsters +10%; STR +2; ATK +15 |
| Greenscale Clutchkeeper | Wyrm's Roost | Headgear | STR +3; VIT +3; Damage taken from Earth attacks -15%; Damage taken from Dragon monsters -10%; Max HP +9% |
| Thrice-Crowned Wyrm | Wyrm's Roost | Shield | Damage taken from Fire attacks -15%; Damage taken from Water attacks -15%; Damage taken from Wind attacks -15%; Max HP +8%; DEF +1; MDEF +1 |
| Einherjar Thrall | Allfather's Temple | Armor | Max HP +6%; VIT +3; DEF +2 |
| Shieldmaiden | Allfather's Temple | Shield | Damage taken from Demon monsters -15%; DEF +2; Max HP +5% |
| Storm Spirit | Allfather's Temple | Garment | Damage taken from Wind attacks -15%; Flee +6; AGI +2; ASPD +3% |
| Valkyrie Sentinel | Allfather's Temple | Headgear | Damage taken from Angel monsters -10%; MDEF +5; INT +2; Max SP +6% |
| Runeblade | Allfather's Temple | Accessory | STR +3; Critical +5; ATK +10; ASPD +3% |
| Temple Herald | Allfather's Temple | Footgear | Max SP +8%; INT +2; DEX +2; Max HP +4% |
| Greedwolf (chase) | Allfather's Temple | Weapon | Damage against Angel monsters +15%; Damage against medium monsters +10%; STR +2; ATK +15 |
| Memory Raven | Allfather's Temple | Headgear | INT +3; SP cost of skills -5% |
| Valhall Warden | Allfather's Temple | Accessory | VIT +3; Max HP +7%; Damage taken from Dark attacks -15%; Natural HP recovery +40%; MDEF +6 |
| Fallen Valkyrie | Allfather's Temple | Armor | STR +3; Max HP +10%; Damage taken from Angel monsters -20%; Critical +5; DEF +1 |
| Hlidskjalf Watcher | Allfather's Temple | Headgear | DEX +4; INT +3; Damage taken from Wind attacks -15%; Ranged physical damage +8%; HIT +10 |
| Einherjar Knight | Einherjar Forge | Armor | STR +3; VIT +2; Max HP +5%; DEF +1 |
| Einherjar Assassin | Einherjar Forge | Garment | Critical +6; AGI +3; Flee +5; ASPD +3% |
| Einherjar Smith | Einherjar Forge | Weapon | ATK +15; STR +2; Damage against large monsters +8%; Max HP +3% |
| Einherjar Priestess | Einherjar Forge | Headgear | Heal power +8%; INT +2; Max SP +6%; MDEF +4 |
| Einherjar Archer | Einherjar Forge | Accessory | Ranged damage +8%; DEX +3; HIT +6 |
| Einherjar Sorceress (chase) | Einherjar Forge | Footgear | MATK +7%; Jupitel Thunder damage +25%; INT +3 |
| Einherjar Warlord | Einherjar Forge | Weapon | Damage against Demi-Human monsters +15%; Damage against large monsters +10%; STR +3; ATK +20; ASPD +3% |
| Valkyrie Queen | Hall of the Slain | Footgear | ATK +5%; MATK +5%; Max HP +6% |

Emberfall, Act 1's areas for characters who have beaten Act 5, has cards at the end of Act 5's level, made to the
rules above:

| Card | Map | Slot | Bonuses |
|---|---|---|---|
| Ember Boar | Emberfall Road | Armor | Max HP +7%; Damage taken from Fire attacks -15%; VIT +3 |
| Slagback Beetle (chase) | Emberfall Road | Shield | DEF +4; Reflects 15% of melee physical damage taken; Max HP +5% |
| Cinderwasp | Emberfall Road | Weapon | ATK +20; Attacks have a 10% chance to cast Fire Bolt level 5 on the target |
| Scorched Ape | Emberfall Road | Accessory | AGI +3; DEX +2; ASPD +5% |
| Unfinished Einherjar (chase) | Forgefall Crater | Weapon | ATK +25; Damage against Demon monsters +20%; Attacks have a 5% chance to turn 5% of the damage dealt into HP |
| Molten Hare | Emberfall Road | Footgear | LUK +6; Perfect Dodge +6; Critical +5; When hit, 5% chance to gain movement speed +25% and FLEE +30 for 5 seconds |
| Slag Tusker | Emberfall Road | Armor | Max HP +15%; VIT +4; Cannot be knocked back; Damage taken from Fire attacks -10% |
| Emberweaver | Emberfall Road | Garment | Damage taken from Fire attacks -25%; FLEE +15; Max HP +8%; When hit, 10% chance to cast Fire Bolt level 5 on the attacker |
| Soulcap | Emberfall Hollow | Headgear | Resistance to Sleep and Stun +40%; Max SP +6%; INT +2 |
| Kindlefly | Emberfall Hollow | Footgear | Max HP +6%; AGI +3; Damage taken from Fire attacks -10% |
| Coal Roach | Emberfall Hollow | Garment | Damage taken from Fire attacks -20%; FLEE +10; Max HP +3% |
| Blazeroot (chase) | Emberfall Hollow | Accessory | INT +3; MATK +7%; Magic attacks have a 5% chance to cast Fire Ball level 5 on the target |
| Unfinished Archer | Forgefall Crater | Weapon | Ranged physical damage +10%; DEX +3; HIT +10 |
| Crucible Slag | Forgefall Crater | Weapon | ATK +15; Damage against Formless monsters +20%, also with magic; Attacks have a 5% chance to inflict Burning |
| Skyglass Shard | Forgefall Crater | Headgear | LUK +3; Critical +8; Critical damage +8% |
| Cinderdrop | Emberfall Hollow | Weapon | Damage against Plant and Earth monsters +15%; ATK +15; MATK +5% |
| Ashwing | Forgefall Crater | Footgear | AGI +4; FLEE +10; Max HP +5%; Damage taken from Dark attacks -15% |
| Kindled Regent (chase) | Emberfall Hollow | Headgear | INT +4; Fire magic damage +15%; Cast time -8%; Immune to Sleep |
| Heartfire (chase) | Forgefall Crater | Accessory | All stats +3; ATK +3%; MATK +3% |

The Glassfall, Act 2's areas for third classes (#191), has cards a step above Emberfall's:

| Card | Map | Slot | Bonuses |
|---|---|---|---|
| Glassback Crawler | Glassrain Flats | Shield | DEF +5; Damage taken from ranged physical attacks -12%; Max HP +5% |
| Glassfire Salamander | Glassrain Flats | Armor | Max HP +8%; Damage taken from Fire attacks -15%; STR +3 |
| Shardaxe Kobold (chase) | Glassrain Flats | Weapon | ATK +20; Ignores 25% of normal monsters' DEF |
| Prism Moth | Glassrain Flats | Garment | Damage taken from Wind attacks -20%; FLEE +10; Max HP +3% |
| Mirage Caller (chase) | Glassrain Flats | Accessory | INT +3; MATK +5%; When hit, 10% chance to gain FLEE +30 for 5 seconds |
| Shardmane Wolf | Glasstorm Wastes | Footgear | AGI +4; Max HP +6%; Damage taken from Wind attacks -10% |
| Tempest Eye (chase) | Glasstorm Wastes | Headgear | INT +3; Wind magic damage +15%; Cast time -6% |
| Shardwing Gargoyle (chase) | Glasstorm Wastes | Accessory | DEX +3; Ranged physical damage +12%; HIT +10 |
| Glass Wanderer | Glasstorm Wastes | Weapon | ATK +25; Critical +8 |
| Whirling Shard | Glasstorm Wastes | Armor | Max HP +8%; Damage taken from Wind attacks -15%; AGI +3 |
| Sunfire Scarab | Glassrain Flats | Accessory | LUK +5; Perfect Dodge +5; Critical +6; Critical damage +10%; Damage taken from Fire attacks -10% |
| Glasshide Mammoth | Glassrain Flats | Armor | Max HP +15%; VIT +4; Damage taken from Earth attacks -10%; DEF +10 |
| Glassmaw | Glassrain Flats | Garment | Damage taken from Fire and Earth attacks -15%; FLEE +15; Max HP +8%; When hit, 10% chance to cast Heaven's Drive level 5 on the attacker |
| Squall Wisp | Glasstorm Wastes | Weapon | Physical and magic damage against Water monsters +15%; ATK +20; MATK +5% |
| Old Stormfang | Glasstorm Wastes | Shield | Damage taken from Brute and Demon monsters -15%; Max HP +8%; Cannot be knocked back |
| Glasstorm Serpent (chase) | Glasstorm Wastes | Headgear | ATK +6%; MATK +6%; Damage taken from Wind attacks -15%; Immune to Silence |
| Woken Legionnaire | The Sealed Tomb | Weapon | ATK +25; Damage against Undead and Demon monsters +10% |
| Glass-Bound Mummy | The Sealed Tomb | Armor | Max HP +8%; Damage taken from Undead attacks -15%; Immune to Curse |
| Tomb Seer | The Sealed Tomb | Headgear | INT +3; Ghost magic damage +15%; Resistance to Silence +50% |
| Obsidian Sentinel | The Sealed Tomb | Shield | DEF +10; Damage taken from Earth attacks -15%; Max HP +6%; Resistance to Stun +50% |
| The Sealed King (chase) | The Sealed Tomb | Garment | Damage taken from Undead and Dark attacks -20%; Max HP +10%; ATK +4%; MATK +4% |

The Tidefall, Act 3's areas for third classes (#191), has cards a step above the Glassfall's:

| Card | Map | Slot | Bonuses |
|---|---|---|---|
| Mire Nepenthes | Rotmire Mangrove | Garment | Damage taken from Poison attacks -20%; Max HP +3%; MDEF +5 |
| Bogback Toad | Rotmire Mangrove | Armor | Max HP +8%; Damage taken from Water attacks -15%; VIT +3 |
| Rotscale Naga | Rotmire Mangrove | Weapon | ATK +25; Damage against Water monsters +10% |
| Mangrove Louse | Rotmire Mangrove | Footgear | AGI +4; Max HP +6%; Damage taken from Earth attacks -10% |
| Bog Wraith | Rotmire Mangrove | Headgear | INT +3; Water magic damage +15%; Cast time -6% |
| Tideborn Kapha | Stormtide Coast | Shield | DEF +5; Damage taken from Water attacks -12%; Max HP +5% |
| Brine Siren | Stormtide Coast | Accessory | INT +3; MATK +5%; Resistance to Sleep +50% |
| Reef Swordfish | Stormtide Coast | Weapon | ATK +20; Critical damage +10% |
| Drowned Bowman | Stormtide Coast | Accessory | DEX +3; Ranged physical damage +10%; ASPD +5% |
| Coralback Crab | Stormtide Coast | Armor | Max HP +8%; DEF +15; Damage taken from Water attacks -10% |
| Mangrove Dryad | Rotmire Mangrove | Accessory | AGI +5; FLEE +10; Resistance to Poison +30%; Resistance to Silence +30%; Damage taken from Poison attacks -10% |
| Old Mudjaw | Rotmire Mangrove | Armor | Max HP +15%; VIT +4; Damage taken from Water attacks -10%; DEF +10 |
| Drowned Banyan (chase) | Rotmire Mangrove | Garment | Damage taken from Poison and Water attacks -15%; FLEE +15; Max HP +8%; When hit, 10% chance to cast Heaven's Drive level 5 on the attacker |
| Stormcaller Squid | Stormtide Coast | Weapon | Physical and magic damage against Fish monsters +15%; ATK +20; MATK +5% |
| Ironclaw | Stormtide Coast | Shield | Damage taken from Fish and Plant monsters -15%; Max HP +8%; Your armor can't be broken |
| Keelbreaker (chase) | Stormtide Coast | Headgear | ATK +6%; MATK +6%; Damage taken from Water attacks -15%; Immune to Poison |
| Drowned Templar | The Coral Sanctum | Weapon | ATK +25; Damage against Fish and Demon monsters +10% |
| Shrine Gorgon | The Coral Sanctum | Armor | Max HP +8%; Damage taken from Water attacks -15%; Resistance to Stone +50% |
| Tide Oracle | The Coral Sanctum | Headgear | INT +3; Water magic damage +15%; Resistance to Silence +50% |
| Coral Colossus | The Coral Sanctum | Shield | DEF +10; Damage taken from Earth attacks -15%; Max HP +6%; Resistance to Stun +50% |
| The Gorgon Matriarch (chase) | The Coral Sanctum | Garment | Damage taken from Water and Earth attacks -20%; Max HP +10%; ATK +4%; MATK +4% |

Soulfall, Act 4's areas for third classes (#205), has cards a step above the Tidefall's:

| Card | Map | Slot | Bonuses |
|---|---|---|---|
| Restless Bones | Wakeful Heath | Garment | Damage taken from Undead attacks -15%; Max HP +4%; FLEE +10 |
| Gallows Warden | Wakeful Heath | Armor | Max HP +9%; VIT +3; Resistance to Curse +50% |
| Cairn Hound | Wakeful Heath | Weapon | ATK +30; Damage against Undead monsters +10% |
| Cutdown Hulk | Wakeful Heath | Shield | DEF +8; Damage taken from Undead attacks -12%; Max HP +6% |
| Heath Hexer | Wakeful Heath | Headgear | INT +4; Fire magic damage +15%; Cast time -6% |
| Thrice-Hanged Jack | Wakeful Heath | Armor | Max HP +12%; VIT +4; Damage taken from Dark attacks -12%; Resistance to Curse +100% |
| Clinging Shade | Burdened Fields | Garment | Damage taken from Ghost attacks -20%; Max HP +4%; FLEE +12 |
| Mourning Imp | Burdened Fields | Footgear | AGI +5; Max HP +6%; ASPD +3% |
| Grief-Eater | Burdened Fields | Armor | Max HP +10%; HP recovered from healing items +15% |
| Driverless Courser | Burdened Fields | Weapon | ATK +25; Critical damage +12% |
| Pale Keener | Burdened Fields | Accessory | INT +4; MATK +5%; Resistance to Silence +50% |
| The Toll-Taker | Burdened Fields | Garment | Damage taken from Dark attacks -15%; Damage taken from Undead attacks -15%; Max HP +6%; ATK +4%; MATK +4% |
| Sandsworn Blade | Listening Shore | Weapon | ATK +30; Damage against Demihuman monsters +10% |
| Sandsworn Archer | Listening Shore | Accessory | DEX +4; Ranged physical damage +11%; ASPD +5% |
| Deaf Drowned | Listening Shore | Footgear | Max HP +8%; VIT +3; Resistance to Stun +50% |
| Bone Angler | Listening Shore | Shield | DEF +6; Damage taken from Water attacks -15%; Max HP +5% |
| Breaker Brute | Listening Shore | Armor | Max HP +8%; DEF +18; Damage taken from melee attacks -5% |
| Captain Hark | Listening Shore | Weapon | ATK +6%; MATK +6%; After-cast delay -5%; Damage against Undead monsters +10% |
| Burning Debt | Pale Crypt F1 | Garment | Damage taken from Fire attacks -20%; Max HP +4%; FLEE +12 |
| Grinning Lackey | Pale Crypt F1 | Footgear | Max HP +8%; LUK +5; Resistance to Stun +50% |
| Candle Reader | Pale Crypt F1 | Headgear | INT +4; Fire magic damage +18%; Cast time -6% |
| Crypt Bailiff | Pale Crypt F1 | Shield | DEF +10; Damage taken from Neutral attacks -5%; Max HP +6% |
| Headless Usher | Pale Crypt F1 | Weapon | ATK +30; Critical damage +12% |
| The Black Broker | Pale Crypt F1 | Accessory | ATK +5%; MATK +5%; Max SP +10%; SP costs -8% |
| Pardoned Pilgrim | Pale Crypt F2 | Armor | Max HP +9%; Damage taken from Holy attacks -12%; VIT +3 |
| Pardoned Chorister | Pale Crypt F2 | Accessory | INT +4; Holy magic damage +15%; After-cast delay -3% |
| Pardoned Blade | Pale Crypt F2 | Weapon | ATK +30; Damage against Demon monsters +10% |
| Condemned Pair | Pale Crypt F2 | Garment | Damage taken from Dark attacks -20%; Max HP +5%; FLEE +10 |
| Condemned Butcher | Pale Crypt F2 | Weapon | ATK +30; Damage against Angel monsters +12% |
| The False Chooser | Pale Crypt F2 | Armor | Max HP +12%; All stats +3; Damage taken from Holy attacks -12%; Damage taken from Dark attacks -12% |

Skyfall, Act 5's areas for third classes (#236), has cards a step above Soulfall's:

| Card | Map | Slot | Bonuses |
|---|---|---|---|
| Cloudmane Cub | Windscar Adrift | Armor | Max HP +10%; Damage taken from Wind attacks -12%; AGI +3 |
| Driftpetal Moth | Windscar Adrift | Garment | Damage taken from Wind attacks -20%; Max HP +5%; FLEE +12 |
| Updraft Heron | Windscar Adrift | Accessory | INT +4; Wind magic damage +15%; SP costs -5% |
| Skymare | Windscar Adrift | Footgear | Max HP +8%; AGI +5; ASPD +4% |
| Brinkhorn Ram | Windscar Adrift | Shield | DEF +10; Damage taken from Earth attacks -15%; Max HP +5% |
| The Unmoored | Windscar Adrift | Garment | Damage taken from Wind attacks -20%; Damage taken from Neutral attacks -5%; Max HP +6%; ATK +5%; MATK +5% |
| Boltfeather | Cloudbreak Coil | Weapon | ATK +35; Damage against Earth monsters +12% |
| Skerry Ogre | Cloudbreak Coil | Armor | Max HP +11%; VIT +4; Resistance to Stun +50% |
| Storm Scrivener | Cloudbreak Coil | Headgear | INT +5; Wind magic damage +18%; Cast time -6% |
| Screeborer | Cloudbreak Coil | Footgear | Max HP +9%; Damage taken from Earth attacks -10%; LUK +4 |
| Boltstone Brute | Cloudbreak Coil | Shield | DEF +10; Damage taken from Wind attacks -15%; Max HP +6% |
| Riven Jotun | Cloudbreak Coil | Weapon | ATK +30; Critical damage +14% |
| Hollowhorn | Cloudbreak Coil | Accessory | ATK +5%; MATK +5%; Damage taken from bosses -5% |
| Frostfoal | Rimeholt Asunder | Armor | Max HP +10%; Damage taken from Water attacks -12%; STR +3 |
| Glimmerdrift | Rimeholt Asunder | Garment | Damage taken from Water attacks -20%; Max HP +5%; Resistance to Freeze +30% |
| Hoarhorn | Rimeholt Asunder | Accessory | INT +4; Water magic damage +15%; SP costs -5% |
| Snowbell Angler | Rimeholt Asunder | Headgear | DEX +5; Max HP +5%; Resistance to Freeze +50% |
| Avalanche Ape | Rimeholt Asunder | Shield | DEF +10; Damage taken from Water attacks -15%; Max HP +5% |
| The Coldest Guest | Rimeholt Asunder | Armor | Max HP +12%; Resistance to Freeze +100%; ATK +5%; MATK +5% |
| Vault Pilferer | Allfather's Vault F1 | Footgear | Max HP +9%; LUK +5; CRIT +6 |
| Gnashing Heirloom | Allfather's Vault F1 | Weapon | ATK +35; Critical damage +12% |
| Keyhole Sentry | Allfather's Vault F1 | Accessory | INT +4; Fire magic damage +15%; Cast time -5% |
| Gluttonous Coffer | Allfather's Vault F1 | Garment | Damage taken from Dark attacks -20%; Max HP +5%; VIT +4 |
| Halberd Reeve | Allfather's Vault F1 | Shield | DEF +10; Damage taken from Neutral attacks -6%; Max HP +5% |
| The Armsbearer | Allfather's Vault F1 | Weapon | ATK +5%; MATK +5%; Damage against bosses +5% |
| Dying Star | Allfather's Vault F2 | Headgear | All stats +3; Max HP +5% |
| Hearsay Raven | Allfather's Vault F2 | Footgear | Max HP +8%; DEX +5; Ranged damage +8% |
| Runewheel | Allfather's Vault F2 | Accessory | INT +4; Holy magic damage +15%; Max HP +4% |
| Unread Fate | Allfather's Vault F2 | Headgear | INT +5; Neutral magic damage +15%; Resistance to Silence +50% |
| Oathfang | Allfather's Vault F2 | Weapon | ATK +35; Damage against Brute monsters +12% |
| The Seat-Taker | Allfather's Vault F2 | Headgear | ATK +5%; MATK +5%; Max HP +8% |
| Nameless Blade | The Unlit Forge | Weapon | ATK +35; Damage against Demi-Human monsters +12% |
| Nameless Hammer | The Unlit Forge | Shield | DEF +10; Damage taken from Fire attacks -15%; Max HP +5% |
| Nameless Bow | The Unlit Forge | Accessory | DEX +4; Ranged damage +7%; Max HP +4% |
| Nameless Flask | The Unlit Forge | Garment | Damage taken from Earth attacks -20%; Max HP +5%; Resistance to Poison +50% |
| Nameless Shield | The Unlit Forge | Armor | Max HP +10%; Damage taken from Fire attacks -12%; VIT +3 |
| Forge Hand | The Unlit Forge | Headgear | DEX +5; Max HP +5%; Resistance to Stun +50% |
| Piecework | The Unlit Forge | Footgear | ATK +5%; MATK +5%; Max HP +8% |
| Slain Templar | The Restless Hall | Shield | DEF +12; Damage taken from Dark attacks -12%; Max HP +6% |
| Slain Dancer | The Restless Hall | Footgear | Movement speed +5%; Max SP +8%; Resistance to Sleep +50% |
| Slain Piper | The Restless Hall | Accessory | INT +4; Variable cast time -6%; Max HP +4% |
| Slain Warlock | The Restless Hall | Weapon | MATK +35; Magic damage against Demi-Human monsters +12% |
| Slain Cutthroat | The Restless Hall | Garment | Damage taken from Dark attacks -15%; FLEE +12; Resistance to Blind +50% |
| Slain Outrider | The Restless Hall | Armor | Max HP +8%; AGI +3; Can't be knocked back |
| The Third Bench | The Restless Hall | Headgear | All stats +3; Max HP +7%; Max SP +7% |
| Misforged Reaver | The Forge's Heart | Weapon | ATK +35; After-cast delay -4% |
| Misforged Flenser | The Forge's Heart | Garment | Damage taken from Fire attacks -15%; FLEE +10; Resistance to Bleeding +50% |
| Cinder Hoop | The Forge's Heart | Accessory | Fire magic damage +12%; DEX +4 |
| Misforged Maw | The Forge's Heart | Armor | Max HP +8%; Damage taken from Fire attacks -8% |
| Coalpaw | The Forge's Heart | Footgear | Movement speed +4%; AGI +4; Max HP +3% |
| Walking Crucible | The Forge's Heart | Shield | DEF +15; Damage taken from Fire attacks -12%; Resistance to Burning +50% |
| The Last Order | The Forge's Heart | Headgear | ATK +4%; MATK +4%; After-cast delay -5% |
| Halfhatch | The Loose Roots | Garment | FLEE +15; Damage taken from Neutral attacks -5%; Max HP +4% |
| Overlong | The Loose Roots | Footgear | Max HP +10%; AGI +5 |
| Lonesocket | The Loose Roots | Weapon | Ignores 10% of RES; ATK +20 |
| Wrongleg | The Loose Roots | Accessory | Ignores 8% of MRES; MATK +20 |
| Root Cutter | The Loose Roots | Armor | RES +25; MRES +25; Max HP +6% |
| Root Knotter | The Loose Roots | Shield | Damage taken from ranged attacks -10%; VIT +6 |
| Stitchbeak | The Loose Roots | Headgear | ATK +5%; MATK +5%; Ignores 6% of RES; Ignores 6% of MRES |
| Flushling | The Two Vales | Footgear | Max HP +6%; Max SP +6%; VIT +4 |
| Wickmouth | The Two Vales | Shield | Damage taken from Fire attacks -20%; RES +25 |
| Overwound | The Two Vales | Weapon | Attack speed +8%; Ignores 6% of RES |
| Goggler | The Two Vales | Accessory | DEX +5; Long-range physical damage +4% |
| Bruise | The Two Vales | Armor | Damage taken from Shadow attacks -20%; MRES +25; Max HP +4% |
| Afterglow | The Two Vales | Accessory | INT +5; Variable cast time -6% |
| Erratum | The Two Vales | Weapon | Ignores 10% of MRES; MATK +20 |
| Leftover | The Two Vales | Garment | Damage taken from Neutral attacks -8%; RES +15; MRES +15 |
| Twain | The Two Vales | Headgear | All stats +3; Max HP +10%; Ignores 8% of RES; Ignores 8% of MRES |
| Hodman | The Raising Ground | Garment | Max HP +7%; RES +20; Weight limit +200 |
| Sawyer | The Raising Ground | Weapon | ATK +5%; Ignores 7% of RES |
| Plasterer | The Raising Ground | Armor | Damage taken from Water attacks -20%; RES +15; MRES +15 |
| Nailer | The Raising Ground | Accessory | Long-range physical damage +5%; DEX +3 |
| Shutterer | The Raising Ground | Shield | Damage taken from melee attacks -8%; Damage taken from ranged attacks -8% |
| Gaffer | The Raising Ground | Weapon | MATK +5%; Ignores 7% of MRES |
| Overseer | The Raising Ground | Headgear | ATK +6%; MATK +6%; After-cast delay -5% |
| Scribble | First Drafts | Footgear | Max HP +6%; Max SP +6% |
| Doodle | First Drafts | Accessory | All stats +2; FLEE +10 |
| Ditto | First Drafts | Armor | RES +25; MRES +25; Damage taken from Neutral attacks -5% |
| Footnote | First Drafts | Weapon | MATK +4%; Variable cast time -8% |
| Tangle | First Drafts | Garment | Damage taken from Large enemies -10%; Max HP +3% |
| Crossed Out | First Drafts | Weapon | Critical damage +8%; CRIT +5 |
| Master Copy | First Drafts | Shield | All stats +4; ATK +3%; MATK +3% |
| Nibbler | The Gnawed Heart | Accessory | Max SP +5%; After-cast delay -3% |
| Swallow | The Gnawed Heart | Footgear | FLEE +15; Damage taken from Water attacks -10%; Max HP +5% |
| Rindback | The Gnawed Heart | Armor | DEF +80; RES +35 |
| Aftertaste | The Gnawed Heart | Weapon | MATK +30; Ignores 6% of MRES |
| Gap | The Gnawed Heart | Garment | Damage taken from melee attacks -6%; Damage taken from ranged attacks -6% |
| Bellyache | The Gnawed Heart | Shield | Max HP +8%; VIT +8 |
| Gnawer | The Gnawed Heart | Weapon | Ignores 12% of RES; Ignores 12% of MRES; Physical damage against bosses +6%; Magic damage against bosses +6% |

The endgame's guardians (ENDGAME.md) drop cards of their own, a step above the act bosses' cards:

| Card | Source | Slot | Bonuses |
|---|---|---|---|
| Dreadmare | The Dread guardian (Waystone Tier 5) | Garment | Immune to Sleep; Damage taken from Boss monsters -10%; Max HP +8%; 10% chance to put the attacker to Sleep when hit |
| Redline | The Revision guardian (Waystone Tier 30) | Headgear | ATK +4%; MATK +4%; ATK +1% and MATK +1% more for every 3 refine levels of the headgear; Max HP +6% |
| Stalemate | The Limbo guardian (Waystone Tier 35) | Shield | Damage taken from all monsters -4%; Damage taken from all monsters -1% more for every 4 refine levels of the shield; Max HP +6% |
| Nobody in Particular | The Oblivion guardian (Waystone Tier 40) | Footgear | Monsters farther than 3 cells away don't notice you until you attack, and again 6 seconds after you last hit one (bosses always do); Max HP +8%; Max HP +1% more for every 4 refine levels of the footgear |
| The Other Side | The Ragnarok guardian (Waystone Tier 45) | Armor | Damage to Struck monsters +12%, and 1% more for every 2 refine levels of the armor; Max HP +6% |
| The Other End | The World Root, every 25th floor | Garment | Damage taken -5%; Damage taken -1% more for every 3 refine levels of the garment; Max HP +8% |
| Whitecap | The Standing Sea | Armor | Max HP +8%; Damage taken from Water attacks -15%; VIT +5 |
| Flotsam | The Standing Sea | Shield | Damage taken from Large monsters -10%; Max HP +5% |
| White Horse | The Standing Sea | Footgear | Max HP +6%; AGI +8; ASPD +4% |
| Fathom | The Standing Sea | Accessory | MATK +30; Variable Cast Time -6% |
| All Hands | The Standing Sea | Weapon | ATK +30; Physical damage +4% |
| Landfall | The Standing Sea | Garment | Damage taken from bosses -15%; RES +40; MRES +40; Can't be knocked back |
| Minutemoth | Tarry | Armor | Max HP +6%; Damage taken from Wind attacks -15%; AGI +5 |
| Fairing | Tarry | Weapon | ATK +25; Physical damage to Medium monsters +6% |
| Lampion | Tarry | Footgear | Max HP +5%; DEX +8; ASPD +4% |
| Shusher | Tarry | Garment | Damage taken from Shadow attacks -15%; Damage taken from Neutral attacks -8% |
| Upright | Tarry | Shield | Damage taken from Formless monsters -10%; Max HP +5% |
| The Grand Finale | Tarry | Accessory | All stats +8; After Skill Delay -6% |
| Burr | The Splash | Garment | Damage taken from Earth attacks -15%; Damage taken from Small monsters -8% |
| Stray Spark | The Splash | Armor | Max HP +6%; Damage taken from Fire attacks -15%; INT +5 |
| Clodhopper | The Splash | Shield | Damage taken from Plant monsters -10%; Damage taken from ranged attacks -4% |
| Haymaker | The Splash | Weapon | ATK +15; MATK +15; Physical and magic damage +3% |
| Barnstormer | The Splash | Footgear | Max HP +5%; STR +8; INT +8 |
| Aftershock | The Splash | Armor | Max HP +10%; Damage taken from Earth attacks -25%; When you're hit, a 5% chance that you deal 10% more damage for 8 seconds |
| Brook | The Backwater | Accessory | Max HP +3%; Healing received +15% |
| Torch | The Backwater | Weapon | ATK +15; MATK +15; Physical and magic damage to Earth monsters +10% |
| Gust | The Backwater | Footgear | Max SP +8%; After Skill Delay -3% |
| Boulder | The Backwater | Shield | Damage taken from Large monsters -10%; DEF +60 |
| Someday | The Backwater | Weapon | Physical and magic damage +5%, and 1% more for every 35 base levels |
| Ticker | The Last Second | Footgear | ASPD +5%; AGI +5; LUK +5 |
| Ratchet | The Last Second | Garment | Damage taken from Neutral attacks -8%; RES +25; MRES +25 |
| Winder | The Last Second | Accessory | DEX +6; INT +6; Variable Cast Time -5% |
| Mainspring | The Last Second | Weapon | Physical and magic damage to Formless monsters +10%; ATK +2%; MATK +2% |
| Escapement | The Last Second | Armor | Max HP +12%; Damage taken from all monsters -5%; When you're hit, a 3% chance that you get 4% of your HP back every second for 5 seconds |
| Elevenses | The Long Desk | Armor | Max HP and SP +8%; Healing received +10% |
| Blotter | The Long Desk | Shield | Ranged damage taken -8%; Damage taken from Neutral attacks -6%; MRES +20 |
| Inkcap | The Long Desk | Accessory | MATK +40; Variable Cast Time -7% |
| Paperweight | The Long Desk | Garment | Can't be knocked back; RES +30; Damage taken from Large monsters -8% |
| Paper Tiger | The Long Desk | Weapon | Physical and magic damage +8%; Max HP -8% |
| Front-Runner | The Long Desk | Footgear | Max HP +10%; Movement speed +15%; Physical and magic damage to bosses +6% |
| Filing Clerk | Folio | Headgear | All stats +8; Max SP +8% |
| Overdue | Folio | Armor | Max HP +8%; RES +20; MRES +20 |
| Dog-Ear | Folio | Weapon | Critical +12; Critical damage +12% |
| Spinebiter | Folio | Accessory | ATK +40; After Skill Delay -5% |
| Bookend | Folio | Shield | Melee damage taken -8%; Damage taken from Small monsters -8%; RES +20 |
| Registrar | Folio | Headgear | All stats +10; Variable Cast Time -12%; After Skill Delay -8% |
| Odd Sock | Underfoot | Shoes | Max HP +8%; All stats +5 |
| Dust Bunny | Underfoot | Garment | Damage taken from Angel monsters -8%; Magic damage taken -8%; RES +20 |
| Pins and Needles | Underfoot | Weapon | Physical and magic damage against Angel monsters +15% |
| Rummager | Underfoot | Accessory | AGI +8; DEX +8; Attack speed +5% |
| Loose Change | Underfoot | Headgear | All stats +6; 10% chance of up to 2,000 zeny when you kill a monster |
| Loose End | Underfoot | Garment | What you hit is tied to the nearest other monster, and each of the two takes 15% of every hit on the other; ATK +5%; MATK +5% |
| Great-Uncle | The Bottom Drawer | Armor | All stats +6; Max HP +6% |
| Old Flame | The Bottom Drawer | Weapon | Physical and magic damage against Demi-Human monsters +15% |
| Twice Removed | The Bottom Drawer | Garment | Damage taken from ranged attacks -8%; RES +20; MRES +20 |
| Family Dog | The Bottom Drawer | Shoes | AGI +8; FLEE +30; Movement speed +5% |
| Hand-Me-Down | The Bottom Drawer | Shield | Damage taken from melee attacks -8%; Damage taken from Demi-Human monsters -8% |
| Executor | The Bottom Drawer | Accessory | For 20 seconds after you kill a monster, you deal 12% more damage to its race and take 6% less from it; ATK +5%; MATK +5% |
| Aye | The Inkwell | Headgear | All stats +4; Damage to monsters that still have all of their HP +15% |
| Nay | The Inkwell | Shield | Damage taken from Formless monsters -8%; RES +25; MRES +25 |
| Whip | The Inkwell | Accessory | Attack speed +5%; After-cast delay -5% |
| Abstention | The Inkwell | Shoes | Perfect dodge +8; MRES +40 |
| Sergeant-at-Arms | The Inkwell | Armor | Max HP +10%; RES +30 |
| Quorum | The Inkwell | Weapon | Damage to monsters that still have all of their HP +40%; ATK +5%; MATK +5% |
| Turnsole | Evenfall | Weapon | Damage to monsters that aren't facing you +12%; MATK +5% |
| Late Marrow | Evenfall | Shield | Damage taken from Plant monsters -8%; RES +25; MRES +25 |
| Drayman | Evenfall | Armor | Max HP +11%; MRES +30 |
| Dusk Sprout | Evenfall | Accessory | Healing received +15%; Max SP +10% |
| Nightjar | Evenfall | Shoes | Damage to monsters that aren't facing you +8%; Perfect dodge +6 |
| The Weathercock | Evenfall | Headgear | Damage to monsters that aren't facing you +25%; ATK +4%; MATK +4% |
| Grist | The Hammermill | Garment | FLEE +45; AGI +8 |
| Rising Dough | The Hammermill | Armor | Max HP +8%, and 1% more for every 3 refines of the armor |
| Croaker | The Hammermill | Weapon | Water magic damage +15%; MATK +4% |
| Pinch | The Hammermill | Accessory | Damage to Struck monsters +8%; CRIT +12 |
| Mill Ox | The Hammermill | Shield | RES +40; VIT +8; You can't be knocked back |
| Fenja | The Hammermill | Headgear | Damage to Struck monsters +20%; ATK +4%; MATK +4% |
| Menja | The Hammermill | Shoes | After-cast delay -8%; Attack speed +8%; Movement speed +10% |
| Stuffing | The Small Country | Shield | Fire damage taken -10%; Wind damage taken -10%; Earth damage taken -10%; Water damage taken -10%; VIT +8 |
| Tin Soldier | The Small Country | Weapon | Ranged damage +8%; ATK +4% |
| Kickball | The Small Country | Shoes | Max HP +9%; AGI +8 |
| Model Citizen | The Small Country | Accessory | Healing given +20%; MATK +4% |
| Pack Rat | The Small Country | Garment | Your kills drop a Dropped Coin 30% of the time; AGI +8; FLEE +25 |
| Mouser | The Small Country | Weapon | Damage to Struck monsters +20%; Critical damage +15%; ATK +5% |
| Firedog | The Smithy | Garment | Fire damage taken -20%; AGI +8; ASPD +5% |
| Filings | The Smithy | Armor | Max HP +8%; DEF +60; VIT +8 |
| Tongs | The Smithy | Weapon | Melee damage +8%; ATK +4% |
| Pilot Light | The Smithy | Headgear | Fire magic damage +12%; MATK +4%; INT +8 |
| Drop Forge | The Smithy | Shield | Damage taken from Large monsters -12%; Max HP +5%; VIT +8 |
| Odds and Ends | The Smithy | Accessory | All stats +10; ATK +6%; MATK +6%; Max HP +6% |
| Dead End | The Last Anvil | Shield | Damage taken from Large monsters -10%, from Medium ones -6%; Max HP +5% |
| Cliffhanger | The Last Anvil | Garment | FLEE +30; Perfect Dodge +5; AGI +8 |
| Bitter End | The Last Anvil | Headgear | Poison magic damage +12%; MATK +4%; INT +8 |
| To Be Continued | The Last Anvil | Armor | Max HP +8%; HP recovery +60%; VIT +8 |
| Big Finish | The Last Anvil | Weapon | Critical damage +10%; ATK +4%; LUK +8 |
| Happy Ending | The Last Anvil | Accessory | EXP from monsters +8%; All stats +4 |
| The End | The Anvil's Face | Shoes | ATK +8%; MATK +8%; Damage to bosses +10%; Max HP +8% |

Each map also has a card set in [db/import/item_combos.yml](db/import/item_combos.yml): three of its regular cards, in
three different slots, that give a bonus when worn together. Each card's description names the set, the other two
cards and the bonus.

| Set | Map | Cards | Bonus |
|---|---|---|---|
| Road Warden | Greenwood Road | Thornback Beetle, Hedge Piglet, Brook Toad | VIT +3, Max HP +10%, natural HP and SP recovery +30% |
| Sporecaller | Spore Hollow | Glowfly, Capspore, Rot Roach | INT +3, MATK +5%, cast time -5% |
| Deep Delver | Rotwood Den, Mirefen | Dead Delver, Brood Soldier, Carrion Fly | STR +3, Critical +5, critical damage +10% |
| Hillstalker | Wolfrun Hills | Hill Wolf, Poacher, Crag Condor | DEX +3, ranged physical damage +8%, HIT +10 |
| Witchwalker | Haunted Woods | Withered Willow, Wisp, Pumpkin Wraith | AGI +3, FLEE +10, damage taken from Ghost and Shadow attacks -15% |
| Tidewalker | Moonlit Hollows | Mossback Turtle, Silt Crab, Bog Rat | DEF +3, MDEF +3, damage taken from Water attacks -15%, Max HP +8% |
| Gravebound | Moonlit Hollows F2 and F3 | Tomb Hopper, Chained Mourner, Drowned Prisoner | STR +3, Max HP +8%, damage taken from Undead monsters -15% |
| Moonsworn | Moonlit Hollows F4 | Moon Fox, Foxfire, Lady's Sworn | Damage against Demon monsters +15%, FLEE +10, Max HP +5% |
| Desert Walker | Sunscorch Flats, Whistling Spires | Dune Crawler, Sunscale Lizard, Dust Devil | Movement speed +10%, damage taken from Fire and Earth attacks -10% |
| Rites of the Embalmer | Embalmer's Crypt | Embalmer's Acolyte, Sun Priest, Bound Servant | Cast time -10%, SP cost -10%, INT +2 |
| Canyon Hunter | Chittering Canyon | Canyon Chitterer, Cliff Hornet, Shellback Beetle | HIT +10, FLEE +10, damage against Insect monsters +10% |
| Hive Guard | The Burrow | Burrow Roller, Hive Drone, Hive Soldier | DEF +5, ATK +5%, damage taken from Insect monsters -10% |
| Wastes Wanderer | Windswept Wastes, Whistling Spires, the Bitter Wells | Gravel Viper, Scrub Drake, Sky Drake | AGI +3, Max HP +8%, damage taken from Wind attacks -10% |
| Oasis Dweller | Mirage Oasis, the Bitter Wells | Mire Toad, Shore Crab, Date Thief | Max HP +8%, DEF +3, damage taken from Water attacks -10% |
| Valley Delver | Valley of Kings | Tomb Legionnaire, Bone Archer, Tomb Wraith | Max HP +8%, damage against Undead monsters +10%, damage taken from Undead monsters -10% |
| Descent Walker | Sun King's Descent | Ember Wisp, Cinder Scorpion, Furnace Hound | Max HP +8%, damage taken from Fire attacks -10%, damage against Demon monsters +10% |
| Sun Court | Sun King's Sanctum | Sun Courtier, Gilded Sentinel, Royal Mummy | Max SP +8%, damage taken from Fire attacks -10%, damage against Undead monsters +10% |
| Path Strider | Strangler's Path, the Briarwood | Vine Iguana, Leafcat Stalker, Thornrose | Max HP +8%, damage against Brute monsters +10%, damage taken from Brute monsters -10% |
| Rootdeep Digger | The Rootdeep | Root Weevil, Rootborer, Lost Digger | Max HP +8%, damage against Earth monsters +10%, damage taken from Earth attacks -10% |
| Ironhide Raider | Deep Jungle | Ironhide Warrior, Ironhide Hunter, Vine Orc | Max HP +8%, damage against Demi-Human monsters and players +10% |
| Silkbinder | Webwood, the Briarwood | Silk Moth, Webwood Weaver, Webwood Centipede | Max HP +6%, damage taken from Poison attacks -10%, damage against Insect monsters +10% |
| Broodkeeper | Spider Grotto | Grotto Spider, Brood Crawler, Spider Egg Sac | Max HP +6%, damage taken from Insect monsters -10%, damage against Insect monsters +10% |
| Templeguard | Overgrown Ruins | Temple Warden, Mossy Colossus, Vine-Choked Statue | DEF +3, Resistance to Stun +30%, damage taken from Formless monsters -10% |
| Wreckers | Wreckers' Coast | Wrecker Cutthroat, Bull Seal, Barnacle Crawler | Max HP +6%, damage taken from Water attacks -10%, damage against Fish monsters +10% |
| Smugglers' Run | Smugglers' Cove | Drowned Pirate, Drowned Reader, Smuggler Lookout | AGI +4, FLEE +12, damage taken from Water attacks -10% |
| Drowned Order | Drowned Isle | Drowned Pilgrim, Hymnless Acolyte, Drowned Gunner | Max HP +6%, damage taken from Undead monsters -10%, MDEF +3 |
| Temple Choir | Drowned Temple | Drowned Chorister, Bell-Bound Penitent, Abyssal Deacon | Max SP +8%, INT +3, Resistance to Silence +50% |
| Tyrant's Court | Tyrant's Throne | Honor Guard, Coral Bulwark, Knight of the Deep | Max HP +8%, DEF +5, Damage taken from Water attacks -10% |
| Gallows | Gallows Heath, Cauldron Moor | Gallows Tree, Headless Knight, Moor Butcher | Max HP +6%, damage against Undead monsters +10%, damage taken from Undead monsters -10% |
| Mourning | Weeping Fields | Veiled Mourner, Weeping Widow, Grief Willow | Max HP +6%, damage taken from Shadow attacks -10%, damage against Undead monsters +10% |
| Shore | Nameless Shore | Brinewalker, Shore Ghoul, Wailing Wife | Max HP +6%, damage taken from Water attacks -10%, damage against Undead monsters +10% |
| Cathedral | Ashen Cathedral | Charred Monk, Cinder Nun, Flagellant | Max HP +5%, damage taken from Fire attacks -10%, damage taken from Undead monsters -10% |
| Damned | Damned City | Fallen Seraph, Pit Imp, Damned Sellsword | Max HP +5%, damage taken from Demon monsters -10%, damage taken from Shadow attacks -10% |
| Brimstone | Burning Deep | Hellhound, Cinder Fiend, Ember Skull | Damage taken from Fire attacks -10%, Max HP +5%, damage against Fire monsters +10% |
| Pale Court | Pale Throne | Keening Dowager, Throne Guard, Pallid Shade | Damage taken from Undead monsters -10%, Max HP +5%, damage taken from Shadow attacks -12% |
| Windscar | Windscar Heights | Storm Harpy, Thundergoat, Gale Spirit | ASPD +3%, damage taken from Wind attacks -10%, Max HP +5% |
| Rimebound | Rimeholt | Frost Troll, Hoarfrost Wraith, Rime Giant | Damage taken from Water attacks -10%, Max HP +5%, damage against Fire monsters +10% |
| Roostbound | Wyrm's Roost | Roost Drake, Venom Wyrm, Roost Wyrmling | Damage taken from Dragon monsters -10%, Max HP +5%, damage against Dragon monsters +10% |
| Allfather's Guard | Allfather's Temple | Einherjar Thrall, Shieldmaiden, Storm Spirit | Damage taken from Demon monsters -10%, Max HP +5%, damage against Angel monsters +10% |
| Forgeborn | Einherjar Forge | Einherjar Knight, Einherjar Assassin, Einherjar Smith | Max HP +5%, ATK +3%, DEF +2 |
| Forged | Emberfall Road | Ember Boar, Slagback Beetle, Scorched Ape | Max HP +6%, damage taken from Fire attacks -10%, damage against Demon monsters +10% |
| Soulfire | Emberfall Hollow | Soulcap, Kindlefly, Coal Roach | Max HP +5%, Max SP +5%, damage taken from Fire attacks -10% |
| Glassfused | Glassrain Flats | Glassfire Salamander, Shardaxe Kobold, Prism Moth | Max HP +6%, damage taken from Earth attacks -10%, damage against Formless monsters +10% |
| Stormglass | Glasstorm Wastes | Shardmane Wolf, Tempest Eye, Whirling Shard | Max HP +5%, damage taken from Wind attacks -10%, FLEE +10 |
| Sealed | The Sealed Tomb | Woken Legionnaire, Glass-Bound Mummy, Obsidian Sentinel | Max HP +6%, damage taken from Undead monsters -10%, damage against Undead monsters +10% |
| Sunken | The Coral Sanctum | Drowned Templar, Shrine Gorgon, Coral Colossus | Max HP +6%, resistance to Curse +50%, resistance to Stone +50% |
| Rotmire | Rotmire Mangrove | Mire Nepenthes, Bogback Toad, Rotscale Naga | Max HP +6%, damage taken from Poison attacks -10%, damage against Brute monsters +10% |
| Stormtide | Stormtide Coast | Tideborn Kapha, Brine Siren, Reef Swordfish | Max HP +5%, damage taken from Water attacks -10%, damage against Fish monsters +10% |
| Unburied | Wakeful Heath | Restless Bones, Gallows Warden, Cairn Hound | Max HP +6%, damage taken from Undead attacks -10%, damage against Undead monsters +12% |
| Burdened | Burdened Fields | Clinging Shade, Mourning Imp, Driverless Courser | Max HP +6%, damage taken from Ghost attacks -10%, damage against Demon monsters +12% |
| Listening | Listening Shore | Sandsworn Blade, Sandsworn Archer, Deaf Drowned | Max HP +6%, damage taken from Dark attacks -10%, damage against Demihuman monsters +12% |
| Indentured | Pale Crypt F1 | Burning Debt, Candle Reader, Crypt Bailiff | Max HP +6%, damage taken from Fire attacks -10%, damage against Undead monsters +12% |
| Weighed | Pale Crypt F2 | Pardoned Pilgrim, Condemned Pair, Condemned Butcher | Max HP +6%, damage taken from Holy attacks -10%, damage against Angel monsters +12% |
| Adrift | Windscar Adrift | Cloudmane Cub, Skymare, Driftpetal Moth | Max HP +5%, can't be knocked back |
| Embattled | Cloudbreak Coil | Skerry Ogre, Boltfeather, Storm Scrivener | Max HP +5%, damage against Large monsters +10% |
| Surefooted | Rimeholt Asunder | Frostfoal, Snowbell Angler, Hoarhorn | Max HP +5%, resistance to Freeze +50% |
| Catalogued | Allfather's Vault F1 | Vault Pilferer, Gnashing Heirloom, Halberd Reeve | Max HP +5%, damage taken from Neutral attacks -8% |
| Sworn | Allfather's Vault F2 | Hearsay Raven, Oathfang, Runewheel | Max HP +5%, damage against Dragon monsters +10% |
| Assembled | The Unlit Forge | Nameless Blade, Nameless Hammer, Nameless Shield | Max HP +5%, damage against Demi-Human monsters +8%, 3% chance to stun with physical attacks |
| Drinking Song | The Restless Hall | Slain Templar, Slain Piper, Slain Warlock | Variable cast time -8%, Max SP +8%, after-cast delay -4% |
| Hot Metal | The Forge's Heart | Misforged Reaver, Misforged Maw, Walking Crucible | Damage taken from Fire attacks -15%; while you burn, ATK and MATK +5% |
| Unpicked | The Loose Roots | Lonesocket, Wrongleg, Root Knotter | Ignores 5% of RES and MRES; after-cast delay -4% |
| Both Sides | The Two Vales | Overwound, Flushling, Bruise | ATK and MATK +4%; damage taken from Holy and Shadow attacks -10% |
| On the Clock | The Raising Ground | Hodman, Plasterer, Shutterer | RES and MRES +40; Max HP +5% |
| Second Thoughts | First Drafts | Scribble, Doodle, Ditto | All stats +3; after-cast delay -4% |
| Second Helpings | The Gnawed Heart | Nibbler, Swallow, Aftertaste | Max HP +6%; ATK and MATK +4% |
| Not Going Anywhere | The Standing Sea | Whitecap, White Horse, All Hands | Max HP +6%; Physical and magic damage +3% |
| Festival Night | Tarry | Minutemoth, Fairing, Lampion | All stats +4; Physical and magic damage +3% |
| Harvest Home | The Splash | Burr, Clodhopper, Haymaker | Max HP +8%; Physical and magic damage +3% |
| All in Good Time | The Backwater | Brook, Torch, Gust, Boulder | Max HP and SP +8%; Physical and magic damage +4% |
| Once Around | The Last Second | Ticker, Ratchet, Winder, Mainspring | ASPD +4%; After Skill Delay -4%; Physical and magic damage +4% |
| Congregation | The Long Desk | Elevenses, Blotter, Paper Tiger | Physical and magic damage +3% for each follower near the small god you hit, up to 5 |
| Shelf Mark | Folio | Filing Clerk, Dog-Ear, Bookend | Physical and magic damage +4%; Damage taken from all monsters -4% |
| Same Old Dust | Underfoot | Odd Sock, Dust Bunny, Pins and Needles | Damage to monsters on a thread +8% |
| Next of Kin | The Bottom Drawer | Great-Uncle, Old Flame, Hand-Me-Down | Max HP +6%; RES +15; MRES +15 |
| The Ayes Have It | The Inkwell | Aye, Nay, Whip | Damage to monsters that still have all of their HP +10%; ATK +4%; MATK +4% |
| Long Shadows | Evenfall | Turnsole, Drayman, Nightjar | Damage to monsters that aren't facing you +8%; ATK +4%; MATK +4% |
| Daily Bread | The Hammermill | Grist, Rising Dough, Mill Ox | Max HP +5%; RES +20; Healing received +10% |
| Once More Around | The Hammermill | Fenja, Menja | Damage to Struck monsters +10%; After-cast delay -4% |
| Toy Box | The Small Country | Stuffing, Kickball, Tin Soldier | All stats +6; Max HP +5% |
| Strike While It's Hot | The Smithy | Firedog, Tongs, Drop Forge | The first hit on a monster each time it's Struck is critical; Critical damage +15% |
| Famous Last Words | The Last Anvil | Cliffhanger, To Be Continued, Big Finish | Physical and magic damage +8% |

## The Forgotten Time Zones' cards (#313)

The spirits on the two Forgotten Time Zones, in the Unmade's Memory Rift, have no cards officially, so ours are one for
each kind. Every size of a spirit drops the same one, at 0.1%, and the few mutant ones (M) at 0.5%.

| Card | Slot | Effect |
| --- | --- | --- |
| Red Flame Spirit | Accessory | Physical and magic damage to Earth monsters +12%; STR +6; INT +6 |
| Hot Water Spirit | Garment | Fire damage taken -18%; Water damage taken -9%; Max HP +3% |
| Cold Water Spirit | Accessory | Physical and magic damage to Fire monsters +12%; DEX +6; INT +6 |
| Blue Flame Spirit | Garment | Water damage taken -18%; Fire damage taken -9%; Max HP +3% |
| Strong Wind Spirit | Accessory | Physical and magic damage to Water monsters +12%; AGI +6; DEX +6 |
| Blue Earth Spirit | Garment | Wind damage taken -18%; Earth damage taken -9%; Max HP +3% |
| Solid Earth Spirit | Accessory | Physical and magic damage to Wind monsters +12%; VIT +6; STR +6 |
| Dry Wind Spirit | Garment | Earth damage taken -18%; Wind damage taken -9%; Max HP +3% |

Half of them look like one element and are another. Each card set is two that are the same one:

| Set | Cards | Bonus |
| --- | --- | --- |
| Two Kinds of Fire | Red Flame Spirit, Hot Water Spirit | Physical and magic damage to Earth monsters +10% |
| Two Kinds of Water | Cold Water Spirit, Blue Flame Spirit | Physical and magic damage to Fire monsters +10% |
| Two Kinds of Wind | Strong Wind Spirit, Blue Earth Spirit | Physical and magic damage to Water monsters +10% |
| Two Kinds of Earth | Solid Earth Spirit, Dry Wind Spirit | Physical and magic damage to Wind monsters +10% |

## Ringleaders' cards (#329)

The Ringleaders in the Memory Rifts drop cards of their own, at 0.5%. Each does what its kind's card does, about half as
much again, and often something more. They're written by hand in [db/import/item_db.yml](db/import/item_db.yml).

| Card | Level | Slot | Bonus |
|---|---|---|---|
| Poring Ringleader | 1 | Any equipment | LUK +9; Perfect Dodge +9; Potions and food heal 10% more |
| Drops Ringleader | 2 | Any equipment | DEX +6; HIT +18; Ranged damage +3% |
| Lunatic Ringleader | 3 | Any equipment | LUK +6; Critical +9; Perfect Dodge +5; Critical damage +5% |
| Fabre Ringleader | 6 | Any equipment | VIT +6; Max HP +600; DEF +5 |
| Willow Ringleader | 8 | Any equipment | Max SP +300; Natural SP recovery +50%; INT +3 |
| Roda Frog Ringleader | 13 | Any equipment | Max HP +1500; Max SP +225; AGI +3 |
| Baby Desert Wolf Ringleader | 14 | Any equipment | INT +8; MATK +12% |
| Wormtail Ringleader | 17 | Accessory | DEX +8; HIT +15; Ranged damage +5% |
| Boa Ringleader | 18 | Weapon | ATK +25; 25% chance to Poison the target on attack; 15% chance to cast Envenom level 10 on attack |
| Thief Bug Ringleader | 21 | Any equipment | AGI +9; FLEE +18; ASPD +3% |
| Tarou Ringleader | 22 | Accessory | STR +8; ATK +20; Max HP +500 |
| Muka Ringleader | 23 | Accessory | Natural HP recovery +75%; Max HP +600; VIT +4 |
| Bigfoot Ringleader | 29 | Shield | Damage taken from Insect monsters -45%; Max HP +1000; STR +4 |
| Poporing Ringleader | 30 | Accessory | Enables Detoxify; Immune to Poison; Damage taken from Poison attacks -40%; LUK +5 |
| Soldier Skeleton Ringleader | 34 | Weapon | Critical +30; Critical damage +30% |
| Cookie Ringleader | 35 | Accessory | LUK +8; Holy Light damage +45%; Max SP +5% |
| Sea Otter Ringleader | 48 | Accessory | VIT +5; Damage taken from Water attacks -15%; Potions and food heal 20% more |
| Savage Ringleader | 59 | Armor | VIT +10; Max HP +8%; STR +4 |
| Dumpling Child Ringleader | 60 | Accessory | Potions and food heal 40% more; VIT +4 |
| Leaf Cat Ringleader | 64 | Headgear | Damage taken from Water attacks -30%; AGI +5; FLEE +10 |
| Side Winder Ringleader | 70 | Weapon | 15% chance to attack twice, with any weapon; ATK +20; ASPD +3% |
| Grand Peco Ringleader | 75 | Headgear | When hit, 15% chance to cast Gloria level 5 on yourself; LUK +6; Max HP +5% |
| Goat Ringleader | 80 | Armor | DEF +8; MDEF +9; Max HP +5% |
| Clock Ringleader | 81 | Armor | When hit, 15% chance to cast Auto Guard level 10 on yourself; Max HP +8%; DEF +5 |
| Metaling Ringleader | 81 | Weapon | ATK +25; 15% chance to cast Strip Armor level 5 on attack |
| Harpy Ringleader | 83 | Garment | Damage taken from Neutral attacks -30%; FLEE +22 |
| Miyabi Doll Ringleader | 85 | Footgear | Max SP +22%; Frost Diver damage +40%; Cast time -8% |
| Penomena Ringleader | 85 | Shield | Damage taken from Formless monsters -45%; Max HP +800 |
| Venomous Ringleader | 87 | Armor | When hit, 30% chance to Poison the attacker; Immune to Poison; Max HP +5% |
| Yao Jun Ringleader | 87 | Garment | FLEE +38; Critical +10 |
| Marionette Ringleader | 90 | Garment | Damage taken from Ghost attacks -60%; FLEE +22 |
| Novus Ringleader | 90 | Armor | Max HP +15%; Damage taken from Fire attacks -22%; Damage taken from Dragon monsters -22% |
| Breeze Ringleader | 92 | Weapon | ATK +40; 22% chance to make the target Bleed on attack |
| Owl Duke Ringleader | 92 | Accessory | 8% chance on attack to cast Impositio Manus level 5 on yourself; STR +6 |
| Freezer Ringleader | 94 | Footgear | Max HP +1500; Bash damage +45%; STR +4 |
| Ungoliant Ringleader | 94 | Headgear | Immune to Bleeding; Natural HP recovery +60%; VIT +6; Max HP +4% |
| Stapo Ringleader | 95 | Accessory | Enables Find Stone and Stone Fling; VIT +5; Max HP +1000; Your armor can't be broken |
| Assaulter Ringleader | 100 | Weapon | Critical damage +38%; Critical +14 |
| Gargoyle Ringleader | 100 | Accessory | DEX +6; AGI +5; Ranged damage +5% |
| Pinguicula Ringleader | 105 | Weapon | Magic damage against Insect monsters +20%; MATK +5% |
| Arclouze Ringleader | 107 | Shield | DEF +7; MDEF +8; Max HP +8% |
| Manananggal Ringleader | 107 | Weapon | Regain 2 SP with each attack; Max SP +5%; ATK +20 |
| Aliza Ringleader | 112 | Armor | When hit, 15% chance to cast Charming Wink on the attacker; LUK +6; Max HP +5% |
| Ancient Mimic Ringleader | 112 | Armor | AGI +1 for every 7 base LUK; LUK +6 |
| Death Word Ringleader | 114 | Weapon | Napalm Beat, Soul Strike and Napalm Vulcan damage +38% |
| Plasma Ringleader | 119 | Accessory | MATK +8%; 12% chance to cast Soul Strike level 5 on attack |
| Zombie Master Ringleader | 119 | Weapon | ATK +35; Gain 150 HP for each monster you kill |
| Giant Hornet Ringleader | 120 | Headgear | Damage taken from Wind attacks -30%; AGI +6; FLEE +10 |
| Remover Ringleader | 121 | Armor | Max HP +2800; Natural HP recovery +50% |
| Hodremlin Ringleader | 122 | Shield | Damage taken from monsters of every size -20%; When hit, 5% chance to gain Perfect Dodge +45 for 10 seconds |
| Isilla Ringleader | 124 | Headgear | INT +6; 15% chance on magic attacks to gain cast time -50% and FLEE +45 for 5 seconds |
| Echio Ringleader | 126 | Armor | ATK +60; Max HP +1000 |
| Knocker Ringleader | 126 | Headgear | Damage against Formless monsters +22%; DEF +5; STR +4 |
| Dame of Sentinel Ringleader | 127 | Armor | DEX +1 for every 7 base VIT; VIT +6 |
| Acidus Ringleader | 130 | Headgear | Max SP +18%; Natural SP recovery +45%; INT +4 |
| Dolomedes Ringleader | 132 | Headgear | DEX +5; Ranged damage +1% for every 2 refine levels of the headgear; Archer classes: DEX +1 for every 3 |
| Laurell Weinder Ringleader | 133 | Weapon | Frost Nova and Storm Gust damage +38% |
| Necromancer Ringleader | 133 | Weapon | INT +8; Magic ignores 28% of the MDEF of every monster and player |
| Skeleton General Ringleader | 139 | Footgear | Experience from Insect monsters +23%; Damage against Insect monsters +15%; DEX +5 |
| Miming Ringleader | 140 | Weapon | 6% chance to cast Deep Sleep Lullaby on attack; ATK +25; MATK +25 |
| Celia Ringleader | 141 | Garment | FLEE +18; Enables Abracadabra level 3; MATK +3% |

## The kinds' cards (#331)

The Memory Rifts' Swift, Solid, Furious and Elusive monsters drop cards of their own too, at 0.5%: "Swift Poring Card"
does what the Poring Card does, plus what its kind gives, by its monster's level. [deploy/cards/kinds.py](deploy/cards/kinds.py)
writes them, and has what each kind gives, so rerun it after changing the card of a monster with kinds.

| Kind | Up to level 49 | 50 to 99 | 100 to 149 | From 150 |
|---|---|---|---|---|
| Swift | ASPD +2%; Movement speed +5% | ASPD +3%; Movement speed +5% | ASPD +4%; Movement speed +5% | ASPD +5%; Movement speed +5% |
| Solid | Max HP +2%; Damage taken from monsters of every size -1% | Max HP +3%; Damage taken from monsters of every size -2% | Max HP +4%; Damage taken from monsters of every size -2% | Max HP +5%; Damage taken from monsters of every size -3% |
| Furious | ATK and MATK +1% | ATK and MATK +2% | ATK and MATK +3% | ATK and MATK +4% |
| Elusive | FLEE +6; Perfect Dodge +2 | FLEE +10; Perfect Dodge +3 | FLEE +14; Perfect Dodge +4 | FLEE +18; Perfect Dodge +5 |

## The gathering hats' cards (#322)

Cards for gatherers, one for each trade's deposits. Only motherlodes hold them (`npc/custom/gathering.txt`), and they
change how gathering goes rather than give power, so they have no foils and aren't in the album.

| Card | From | Slot | Effect |
|---|---|---|---|
| Overgrown Patch | Motherlodes | Headgear | Every Overgrown Patch you open calls ten monsters that burst into more, as a motherlode's do. On the maps where patches grow, your gathering hat adds no drops to your other kills |

## Gloamhaven Manor (#269)

The manor's monsters and their cards are in the game's data, but nothing spawns the monsters or drops the cards until the
dungeon opens. The bonuses are its design's and will be tuned with it.

| Card | Slot | Bonuses |
|---|---|---|
| Frozen Guest | Armor | Damage taken from Ghost attacks -10%; Resistance to Freeze +5% |
| Footman | Shield | Damage taken from Demi-Human monsters and players -10%; Max HP +100 |
| Portrait Watcher | Headgear | Ranged physical damage +5%; DEX +2 |
| Lace Moth | Garment | Damage taken from Wind attacks -10%; Resistance to Blind +5% |
| Cake Rot | Accessory | HP recovered from healing items +5%; VIT +1 |
| Wallcreeper | Footgear | When hit by melee, 3% chance to root the attacker for 1 second |
| Glasswight | Shield | Reflects 3% of melee physical damage taken |
| Ladies' Maid | Garment | Resistance to Stun +10%; AGI +1 |
| Valet | Weapon | Critical damage +5%; Critical +3 |
| Music Box Dancer | Accessory | ASPD +3% |
| Mildew Widow | Weapon | Attacks have a 3% chance to cast Decrease AGI level 1 |
| Hollow Suit | Armor | Damage taken from Undead attacks -10%; STR +1 |
| Mirespawn | Armor | Damage taken from Water attacks -10%; Resistance to Poison +5% |
| Weeping Bridesmaid | Headgear | Resistance to Silence +10%; Max SP +30 |
| Choir Echo | Weapon | Damage +5% while 2 or more monsters are within 3 cells of you |
| Chapel Candlewisp | Weapon | Attacks have a 3% chance to cast Fire Bolt level 3 |
| Pew Rot | Footgear | Max HP +150; VIT +1 |
| Butler Graves | Accessory | Cast time -5%; Attacks have a 5% chance to Silence the target |
| Gnasher | Footgear | Movement speed +5%; Damage against Brute monsters +10% |
| Lord Corvin Vane | Armor | Damage against Demi-Human monsters and players +10%; Damage against Ghost monsters +10%; When hit, 1% chance to take no damage for 2 seconds while your shadow takes the hits |

## Next

- Playtesting, then tuning. Cards with no monster to drop them (89) are left as they are.
