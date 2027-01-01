# Rift Collections

The card album's sets for the Memory Rifts (#331): every card that drops in a rift, except those an area
set holds already, is in exactly one. [build.py](build.py) writes this from the rules in
[rift_sets.py](rift_sets.py), and reads it back so that a card keeps its set when the maps of the rifts change.

54 sets hold 904 cards, 497 of them regular. A set is full with its regular cards; the rare ones raise its bonus.

| Set | Regular | Rare |
|---|---|---|
| Poring Family | 11 | 17 |
| Orc Horde | 8 | 7 |
| Goblins and Kobolds | 6 | 9 |
| Rattling Bones | 7 | 7 |
| Shambling Dead | 6 | 6 |
| Serpents and Scales | 11 | 13 |
| Of a Feather | 9 | 10 |
| Fur and Claw | 12 | 19 |
| Wolf Pack | 6 | 5 |
| On the Wing | 8 | 9 |
| Things That Crawl | 12 | 13 |
| Too Many Legs | 7 | 9 |
| Root and Stem | 15 | 14 |
| Living Stone | 6 | 6 |
| Dragonkin | 9 | 10 |
| Prontera Culverts | 6 | 6 |
| Byalan Island | 17 | 9 |
| Pyramid and Sands | 6 | 12 |
| Sphinx | 7 | 5 |
| Payon | 8 | 6 |
| Geffen and Geffenia | 10 | 13 |
| Glast Heim Castle | 8 | 5 |
| Under Glast Heim | 13 | 13 |
| Polluted Glast Heim | 8 | 3 |
| Clock Tower | 12 | 14 |
| Amatsu | 8 | 5 |
| Kunlun | 8 | 5 |
| Louyang | 7 | 5 |
| Ayothaya and Malaya | 9 | 6 |
| Moscovia | 5 | 4 |
| Turtle Island | 7 | 4 |
| Comodo's Shores | 9 | 7 |
| Umbala | 7 | 4 |
| Winter Lands | 9 | 9 |
| Nogg Road and Thor | 11 | 11 |
| Einbroch's Smoke | 11 | 9 |
| Beneath Einbech | 14 | 2 |
| Somatology Lab F1-F2 | 7 | 4 |
| Somatology Lab F3-F4 | 13 | 2 |
| Thanatos Tower | 5 | 23 |
| Fallen Temples | 5 | 6 |
| Rachel Sanctuary | 12 | 7 |
| Kiel and Juperos | 11 | 9 |
| Manuk and El Dicastes | 7 | 11 |
| Splendide and Bifrost | 11 | 9 |
| Niflheim | 16 | 4 |
| Guild Dungeons | 10 | 14 |
| Rudus | 17 | 2 |
| Varmundt's Mansion | 13 | 3 |
| Varmundt's Power Plant | 10 | 0 |
| Verus | 6 | 0 |
| Outlaws and Jailers | 6 | 1 |
| Gray Wolf Forest and Oz | 7 | 1 |
| Forgotten Time Zone | 8 | 0 |

## Poring Family

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4001 | Poring | Poring | 1 | regular | family | Act 1 |
| 4545 | Novice Poring | Little Poring | 1 | regular | family | Act 1 |
| 4004 | Drops | Drops | 2 | regular | family | Act 1 |
| 4033 | Poporing | Poporing | 30 | regular | family | Act 1, Act 2 |
| 4196 | Marin | Marin | 37 | regular | family | Act 1 |
| 4341 | Metaling | Metaling | 81 | regular | family | Act 1, Act 2 |
| 4424 | Stapo | Stapo | 95 | regular | family | Act 1 |
| 4589 | Jejeling | Jejeling | 100 | regular | family | Emberfall |
| 4467 | Heavy Metaling | Heavy Metaling | 107 | regular | family | Act 4 |
| 4432 | Magmaring | Magmaring | 110 | regular | family | Act 1, Act 2, Act 4 |
| 300219 | Ashring | Ashring | 185 | regular | family | The Forge's Heart |
| 4197 | Mastering | Mastering | 42 | rare | family | Act 1 |
| 4054 | Angeling | Angeling | 77 | rare | family | Act 1 |
| 4241 | Arc Angeling | Arc Angeling | 84 | rare | family | Act 1 |
| 4047 | Ghostring | Ghostring | 90 | rare | family | Act 1, Act 2, Act 3 |
| 63463 | Poring Ringleader | Poring Ringleader | 1 | rare | a kind of Poring: family | Act 1 |
| 64272 | Furious Poring | Furious Poring | 1 | rare | a kind of Poring: family | Act 1 |
| 64273 | Elusive Poring | Elusive Poring | 1 | rare | a kind of Poring: family | Act 1 |
| 64274 | Swift Poring | Swift Poring | 1 | rare | a kind of Poring: family | Act 1 |
| 63464 | Drops Ringleader | Drops Ringleader | 2 | rare | a kind of Drops: family | Act 1 |
| 63476 | Poporing Ringleader | Poporing Ringleader | 30 | rare | a kind of Poporing: family | Act 1 |
| 64276 | Furious Poporing | Furious Poporing | 30 | rare | a kind of Poporing: family | Act 1 |
| 64277 | Elusive Poporing | Elusive Poporing | 30 | rare | a kind of Poporing: family | Act 1 |
| 64321 | Furious Marin | Furious Marin | 37 | rare | a kind of Marin: family | Act 1 |
| 63486 | Metaling Ringleader | Metaling Ringleader | 81 | rare | a kind of Metaling: family | Act 1 |
| 64316 | Solid Metaling | Solid Metaling | 81 | rare | a kind of Metaling: family | Act 1 |
| 63499 | Stapo Ringleader | Stapo Ringleader | 95 | rare | a kind of Stapo: family | Act 1 |
| 64327 | Swift Magmaring | Swift Magmaring | 110 | rare | a kind of Magmaring: family | Act 1 |

## Orc Horde

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4375 | Orc Baby | Orc Baby | 43 | regular | family | Act 1 |
| 4066 | Orc Warrior | Orc Warrior | 44 | regular | family | Act 1, Act 2 |
| 4255 | Orc Lady | Orc Lady | 45 | regular | family | Act 1, Act 2 |
| 4071 | Orc Zombie | Orc Zombie | 51 | regular | family | Act 1 |
| 4085 | Orc Skeleton | Orc Skeleton | 53 | regular | family | Act 1 |
| 4096 | Zenorc | Zenorc | 54 | regular | family | Act 1 |
| 4256 | Orc Archer | Orc Archer | 78 | regular | family | Act 1, Act 2 |
| 4322 | High Orc | High Orc | 81 | regular | family | Act 2 |
| 4143 | Orc Hero | Orc Hero | 50 | rare | family | Act 1, Act 2 |
| 4135 | Orc Lord | Orc Lord | 55 | rare | family | Act 1 |
| 64291 | Furious Orc Warrior | Furious Orc Warrior | 44 | rare | a kind of Orc Warrior: family | Act 1 |
| 64294 | Solid Orc Lady | Solid Orc Lady | 45 | rare | a kind of Orc Lady: family | Act 1 |
| 64292 | Elusive Orc Zombie | Elusive Orc Zombie | 51 | rare | a kind of Orc Zombie: family | Act 1 |
| 64293 | Swift Orc Skeleton | Swift Orc Skeleton | 53 | rare | a kind of Orc Skeleton: family | Act 1 |
| 64353 | Solid High Orc | Solid High Orc | 81 | rare | a kind of High Orc: family | Act 2 |

## Goblins and Kobolds

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4060 | Goblin | Goblin | 44 | regular | family | Act 1 |
| 4192 | Rotar Zairo | Rotar Zairo | 48 | regular | family | Act 1 |
| 4157 | Goblin Archer | Goblin Archer | 55 | regular | family | Act 1 |
| 4156 | Goblin Steamrider | Goblin Steamrider | 66 | regular | family | Act 1 |
| 4091 | Kobold | Kobold | 101 | regular | family | Act 1, Act 2 |
| 4292 | Kobold Archer | Kobold Archer | 108 | regular | family | Act 1, Act 2 |
| 4310 | Panzer Goblin | Panzer Goblin | 52 | rare | family | Act 1 |
| 4155 | Goblin Leader | Goblin Leader | 55 | rare | family | Act 1 |
| 4291 | Kobold Leader | Kobold Leader | 112 | rare | family | Act 1, Act 2, Soulfall |
| 64359 | Elusive Goblin | Elusive Goblin | 48 | rare | a kind of Goblin: family | Act 1 |
| 64360 | Swift Goblin | Swift Goblin | 48 | rare | a kind of Goblin: family | Act 1 |
| 64338 | Solid Kobold | Solid Kobold | 107 | rare | a kind of Kobold: family | Act 2 |
| 64337 | Swift Kobold Archer | Swift Kobold Archer | 108 | rare | a kind of Kobold Archer: family | Act 2 |
| 64362 | Furious Dark Hammer Kobold | Furious Dark Hammer Kobo | 142 | rare | a kind of Dark Hammer Kobold: family | Soulfall |
| 64363 | Elusive Dark Hammer Kobold | Elusive Dark Hammer Kobo | 142 | rare | a kind of Dark Hammer Kobold: family | Soulfall |

## Rattling Bones

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4025 | Skeleton | Skeleton | 27 | regular | family | Act 1 |
| 4086 | Soldier Skeleton | Soldier Skeleton | 34 | regular | family | Act 1 |
| 4092 | Skeleton Worker | Skeleton Worker | 44 | regular | family | Act 1 |
| 4073 | Pirate Skeleton | Pirate Skeleton | 48 | regular | family | Act 1, Act 2 |
| 4094 | Archer Skeleton | Archer Skeleton | 50 | regular | family | Act 1 |
| 4222 | Skeleton Prisoner | Skeleton Prisoner | 91 | regular | family | Act 2 |
| 4221 | Skeleton General | Skeleton General | 139 | regular | family | Act 1, Soulfall |
| 4137 | Drake | Drake | 91 | rare | family | Act 2 |
| 63477 | Soldier Skeleton Ringleader | Soldier Skeleton Ringlea | 34 | rare | a kind of Soldier Skeleton: family | Act 1 |
| 64235 | Furious Soldier Skeleton | Furious Soldier Skeleton | 34 | rare | a kind of Soldier Skeleton: family | Act 1 |
| 64244 | Elusive Skeleton Worker | Elusive Skeleton Worker | 44 | rare | a kind of Skeleton Worker: family | Act 1 |
| 64257 | Swift Sailor Skeleton | Swift Sailor Skeleton | 48 | rare | a kind of Sailor Skeleton: family | Act 2 |
| 63539 | Skeleton General Ringleader | Skeleton General Ringlea | 139 | rare | a kind of Skeleton General: family | Soulfall |
| 64243 | Furious Skeleton General | Furious Skeleton General | 139 | rare | a kind of Skeleton General: family | Soulfall |

## Shambling Dead

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4038 | Zombie | Zombie | 17 | regular | family | Act 1 |
| 4110 | Ghoul | Ghoul | 61 | regular | family | Act 1, Act 2, Act 3 |
| 4275 | Zombie Prisoner | Zombie Prisoner | 89 | regular | family | Act 2 |
| 4274 | Zombie Master | Zombie Master | 119 | regular | family | Act 3 |
| 4436 | Ragged Zombie | Ragged Zombie | 123 | regular | family | Act 3, Act 4 |
| 4435 | Zombie Slaughter | Zombie Slaughter | 124 | regular | family | Act 3, Act 4 |
| 64203 | Furious Zombie | Furious Zombie | 17 | rare | a kind of Zombie: family | Act 1 |
| 64366 | Furious Ghoul | Furious Ghoul | 61 | rare | a kind of Ghoul: family | Act 3 |
| 64367 | Elusive Ghoul | Elusive Ghoul | 61 | rare | a kind of Ghoul: family | Act 1 |
| 64202 | Solid Zombie Prisoner | Solid Zombie Prisoner | 89 | rare | a kind of Zombie Prisoner: family | Act 2 |
| 63508 | Zombie Master Ringleader | Zombie Master Ringleader | 119 | rare | a kind of Zombie Master: family | Act 3 |
| 64201 | Swift Zombie Slaughter | Swift Zombie Slaughter | 124 | rare | a kind of Zombie Slaughter: family | Act 4 |

## Serpents and Scales

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4014 | Roda Frog | Roda Frog | 13 | regular | family | Act 1 |
| 4037 | Snake | Boa | 18 | regular | family | Act 1 |
| 4058 | Thara Frog | Thara Frog | 40 | regular | family | Act 1, Act 2 |
| 4377 | Grove | Grove | 55 | regular | family | Act 1, Act 2 |
| 4088 | Frilldora | Frilldora | 57 | regular | family | Act 1 |
| 4252 | Alligator | Alligator | 57 | regular | family | Act 1, Act 2 |
| 4180 | Driller | Driller | 65 | regular | family | Act 1, Act 2 |
| 4117 | Sidewinder | Side Winder | 70 | regular | family | Act 1, Act 2 |
| 4120 | Sky Petite | Petite | 79 | regular | family | Act 1, Act 2 |
| 4118 | Earth Petite | Petite | 86 | regular | family | Act 1, Act 2 |
| 4062 | Anacondaq | Anacondaq | 100 | regular | family | Act 1, Act 2 |
| 4306 | Toad | Toad | 27 | rare | family | Act 1, Act 2 |
| 63468 | Roda Frog Ringleader | Roda Frog Ringleader | 13 | rare | a kind of Roda Frog: family | Act 1 |
| 64259 | Furious Roda Frog | Furious Roda Frog | 13 | rare | a kind of Roda Frog: family | Act 1 |
| 63471 | Boa Ringleader | Boa Ringleader | 18 | rare | a kind of Boa: family | Act 1 |
| 64225 | Elusive Thara Frog | Elusive Thara Frog | 40 | rare | a kind of Thara Frog: family | Act 1 |
| 64355 | Elusive Grove | Elusive Grove | 55 | rare | a kind of Grove: family | Act 1 |
| 64427 | Solid Alligator | Solid Alligator | 57 | rare | a kind of Alligator: family | Act 2 |
| 64384 | Furious Driller | Furious Driller | 65 | rare | a kind of Driller: family | Act 1 |
| 63483 | Side Winder Ringleader | Side Winder Ringleader | 70 | rare | a kind of Side Winder: family | Act 1 |
| 64246 | Solid Side Winder | Solid Side Winder | 70 | rare | a kind of Side Winder: family | Act 1 |
| 64285 | Swift Petite | Swift Petite | 86 | rare | a kind of Petite: family | Act 1 |
| 64286 | Solid Petite | Solid Petite | 86 | rare | a kind of Petite: family | Act 1 |
| 64425 | Furious Anacondaq | Furious Anacondaq | 100 | rare | a kind of Anacondaq: family | Act 1 |

## Of a Feather

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4007 | Peco Peco Egg | Peco Peco Egg | 7 | regular | family | Act 1 |
| 4008 | Picky | Picky | 9 | regular | family | Act 1 |
| 4011 | Picky Egg | Picky | 10 | regular | family | Act 1 |
| 4015 | Condor | Condor | 12 | regular | family | Act 1 |
| 4031 | Peco Peco | Peco Peco | 25 | regular | family | Act 1 |
| 4186 | Raggler | Raggler | 48 | regular | family | Act 1 |
| 4161 | Grand Peco | Grand Peco | 75 | regular | family | Act 1, Act 2 |
| 4325 | Harpy | Harpy | 83 | regular | family | Act 1, Act 2 |
| 4345 | Hill Wind | Hill Wind | 101 | regular | family | Act 1, Act 2 |
| 4163 | Gryphon | Gryphon | 105 | rare | family | Act 2 |
| 64283 | Furious Picky | Furious Picky | 10 | rare | a kind of Picky: family | Act 1 |
| 64288 | Elusive Peco Peco | Elusive Peco Peco | 25 | rare | a kind of Peco Peco: family | Act 1 |
| 64270 | Elusive Raggler | Elusive Raggler | 48 | rare | a kind of Raggler: family | Act 1 |
| 63484 | Grand Peco Ringleader | Grand Peco Ringleader | 75 | rare | a kind of Grand Peco: family | Act 2 |
| 64357 | Solid Grand Peco | Solid Grand Peco | 75 | rare | a kind of Grand Peco: family | Act 1 |
| 63488 | Harpy Ringleader | Harpy Ringleader | 83 | rare | a kind of Harpy: family | Act 1 |
| 64354 | Furious Harpy | Furious Harpy | 83 | rare | a kind of Harpy: family | Act 1 |
| 64351 | Elusive Hill Wind | Elusive Hill Wind | 101 | rare | a kind of Hill Wind: family | Act 1 |
| 64352 | Swift Hill Wind | Swift Hill Wind | 101 | rare | a kind of Hill Wind: family | Act 2 |

## Fur and Claw

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4006 | Lunatic | Lunatic | 3 | regular | family | Act 1 |
| 4017 | Savage Babe | Savage Babe | 14 | regular | family | Act 1 |
| 4063 | Caramel | Caramel | 25 | regular | family | Act 1 |
| 4044 | Smokie | Smokie | 29 | regular | family | Act 1 |
| 4074 | Bigfoot | Bigfoot | 29 | regular | family | Act 1 |
| 4041 | Coco | Coco | 38 | regular | family | Act 1 |
| 4051 | Yoyo | Yoyo | 38 | regular | family | Act 1 |
| 4046 | Martin | Martin | 39 | regular | family | Act 1 |
| 4285 | Choco | Choco | 48 | regular | family | Act 1 |
| 4078 | Savage | Savage | 59 | regular | family | Act 1 |
| 4150 | Goat | Goat | 80 | regular | family | Act 1, Act 2 |
| 4422 | Roween | Roween | 95 | regular | family | Act 1, Act 2 |
| 4266 | Eclipse | Eclipse | 31 | rare | family | Act 1 |
| 4423 | Galion | Galion | 100 | rare | family | Act 1, Act 2 |
| 63465 | Lunatic Ringleader | Lunatic Ringleader | 3 | rare | a kind of Lunatic: family | Act 1 |
| 64328 | Solid Lunatic | Solid Lunatic | 3 | rare | a kind of Lunatic: family | Act 1 |
| 64253 | Swift Savage Babe | Swift Savage Babe | 14 | rare | a kind of Savage Babe: family | Act 1 |
| 64408 | Swift Caramel | Swift Caramel | 25 | rare | a kind of Caramel: family | Act 1 |
| 63475 | Bigfoot Ringleader | Bigfoot Ringleader | 29 | rare | a kind of Bigfoot: family | Act 1 |
| 64239 | Furious Smokie | Furious Smokie | 29 | rare | a kind of Smokie: family | Act 1 |
| 64205 | Swift Yoyo | Swift Yoyo | 38 | rare | a kind of Yoyo: family | Act 1 |
| 64206 | Solid Yoyo | Solid Yoyo | 38 | rare | a kind of Yoyo: family | Act 1 |
| 64401 | Swift Coco | Swift Coco | 38 | rare | a kind of Coco: family | Act 1 |
| 64402 | Solid Coco | Solid Coco | 38 | rare | a kind of Coco: family | Act 1 |
| 64320 | Solid Martin | Solid Martin | 39 | rare | a kind of Martin: family | Act 1 |
| 63480 | Savage Ringleader | Savage Ringleader | 59 | rare | a kind of Savage: family | Act 1 |
| 64254 | Solid Savage | Solid Savage | 59 | rare | a kind of Savage: family | Act 1 |
| 63485 | Goat Ringleader | Goat Ringleader | 80 | rare | a kind of Goat: family | Act 2 |
| 64361 | Solid Goat | Solid Goat | 80 | rare | a kind of Goat: family | Act 2 |
| 64258 | Solid Roween | Solid Roween | 95 | rare | a kind of Roween: family | Act 1 |
| 64371 | Elusive Galion | Elusive Galion | 100 | rare | a kind of Galion: family | Act 1 |

## Wolf Pack

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4023 | Baby Desert Wolf | Baby Desert Wolf | 14 | regular | family | Act 1, Act 2 |
| 4029 | Wolf | Wolf | 45 | regular | family | Act 1 |
| 4082 | Desert Wolf | Desert Wolf | 103 | regular | family | Act 1, Act 2 |
| 4640 | Frozen Wolf | Frozen Wolf | 140 | regular | family | Soulfall |
| 300223 | Phantom Wolf | Phantom Wolf | 186 | regular | family | The Forge's Heart |
| 300220 | Grey Wolf | Grey Wolf | 187 | regular | family | The Forge's Heart |
| 4183 | Vagabond Wolf | Vagabond Wolf | 93 | rare | family | Act 1 |
| 4425 | Atroce | Atroce | 113 | rare | family | Act 1, Act 2, Soulfall |
| 63469 | Baby Desert Wolf Ringleader | Baby Desert Wolf Ringlea | 14 | rare | a kind of Baby Desert Wolf: family | Act 2 |
| 64392 | Furious Baby Desert Wolf | Furious Baby Desert Wolf | 14 | rare | a kind of Baby Desert Wolf: family | Act 1 |
| 64209 | Swift Wolf | Swift Wolf | 45 | rare | a kind of Wolf: family | Act 1 |

## On the Wing

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4009 | Chonchon | Chonchon | 5 | regular | family | Act 1, Soulfall |
| 4019 | Hornet | Hornet | 11 | regular | family | Act 1 |
| 4040 | Creamy | Creamy | 23 | regular | family | Act 1 |
| 4042 | Steel Chonchon | Steel Chonchon | 48 | regular | family | Act 1 |
| 4056 | Dustiness | Dustiness | 62 | regular | family | Act 1 |
| 4115 | Hunter Fly | Hunter Fly | 63 | regular | family | Act 1, Act 2 |
| 4178 | Dragon Tail | Dragon Tail | 86 | regular | family | Act 1, Act 2 |
| 4344 | Anopheles | Anopheles | 95 | regular | family | Act 1, Act 2 |
| 4179 | Dragon Fly | Dragon Fly | 47 | rare | family | Act 1 |
| 4132 | Mistress | Mistress | 78 | rare | family | Act 1, Act 3 |
| 64404 | Elusive Chonchon | Elusive Chonchon | 5 | rare | a kind of Chonchon: family | Act 1 |
| 64347 | Elusive Hornet | Elusive Hornet | 11 | rare | a kind of Hornet: family | Act 1 |
| 64398 | Swift Creamy | Swift Creamy | 23 | rare | a kind of Creamy: family | Act 1 |
| 64231 | Solid Steel Chonchon | Solid Steel Chonchon | 48 | rare | a kind of Steel Chonchon: family | Act 1 |
| 64381 | Furious Dustiness | Furious Dustiness | 62 | rare | a kind of Dustiness: family | Act 1 |
| 64346 | Furious Hunter Fly | Furious Hunter Fly | 63 | rare | a kind of Hunter Fly: family | Act 1 |
| 64386 | Swift Dragon Tail | Swift Dragon Tail | 86 | rare | a kind of Dragon Tail: family | Act 2 |

## Things That Crawl

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4003 | Pupa | Pupa | 4 | regular | family | Act 1 |
| 4002 | Fabre | Fabre | 6 | regular | family | Act 1 |
| 4021 | Rocker | Rocker | 15 | regular | family | Act 1 |
| 4032 | Ambernite | Ambernite | 19 | regular | family | Act 1 |
| 4039 | Stainer | Stainer | 21 | regular | family | Act 1 |
| 4013 | Andre Egg | Ant Egg | 28 | regular | family | Act 1 |
| 4043 | Andre | Deniro | 31 | regular | family | Act 1 |
| 4045 | Horn | Horn | 32 | regular | family | Act 1 |
| 4053 | Vitata | Vitata | 35 | regular | family | Act 1 |
| 4057 | Metaller | Metaller | 55 | regular | family | Act 1 |
| 4307 | Beetle King | Beetle King | 55 | regular | family | Act 1 |
| 4079 | Mantis | Mantis | 65 | regular | family | Act 1, Act 2 |
| 4211 | Vocal | Vocal | 18 | rare | family | Act 1 |
| 4146 | Maya | Maya | 55 | rare | family | Act 1, Soulfall |
| 63466 | Fabre Ringleader | Fabre Ringleader | 6 | rare | a kind of Fabre: family | Act 1 |
| 64376 | Solid Fabre | Solid Fabre | 6 | rare | a kind of Fabre: family | Act 1 |
| 64260 | Elusive Rocker | Elusive Rocker | 15 | rare | a kind of Rocker: family | Act 1 |
| 64426 | Elusive Ambernite | Elusive Ambernite | 19 | rare | a kind of Ambernite: family | Act 1 |
| 64233 | Elusive Stainer | Elusive Stainer | 21 | rare | a kind of Stainer: family | Act 1 |
| 64393 | Elusive Deniro | Elusive Deniro | 31 | rare | a kind of Deniro: family | Act 1 |
| 64349 | Solid Horn | Solid Horn | 32 | rare | a kind of Horn: family | Act 1 |
| 64424 | Solid Andre | Solid Andre | 33 | rare | a kind of Andre: family | Act 1 |
| 64315 | Swift Metaller | Swift Metaller | 55 | rare | a kind of Metaller: family | Act 1 |
| 64339 | Furious Beetle King | Furious Beetle King | 55 | rare | a kind of Beetle King: family | Act 1 |
| 64323 | Swift Mantis | Swift Mantis | 65 | rare | a kind of Mantis: family | Act 1 |

## Too Many Legs

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4068 | Scorpion | Scorpion | 16 | regular | family | Act 1 |
| 4075 | Argos | Argos | 47 | regular | family | Act 1 |
| 4308 | Tri Joint | Tri Joint | 66 | regular | family | Act 2 |
| 4114 | Argiope | Argiope | 75 | regular | family | Act 1 |
| 4337 | Porcellio | Porcellio | 85 | regular | family | Act 1, Act 2 |
| 4240 | Arclouze | Arclouze | 107 | regular | family | Act 2, Act 3 |
| 4270 | Giant Spider | Giant Spider | 117 | regular | family | Act 3 |
| 4336 | Ungoliant | Ungoliant | 94 | rare | family | Act 1, Act 2 |
| 64252 | Elusive Scorpion | Elusive Scorpion | 16 | rare | a kind of Scorpion: family | Act 1 |
| 64416 | Furious Argos | Furious Argos | 47 | rare | a kind of Argos: family | Act 1 |
| 64417 | Elusive Argiope | Elusive Argiope | 75 | rare | a kind of Argiope: family | Act 1 |
| 64418 | Swift Argiope | Swift Argiope | 75 | rare | a kind of Argiope: family | Act 1 |
| 64275 | Solid Porcellio | Solid Porcellio | 85 | rare | a kind of Porcellio: family | Act 1 |
| 63497 | Ungoliant Ringleader | Ungoliant Ringleader | 94 | rare | a kind of Ungoliant: family | Act 2 |
| 63503 | Arclouze Ringleader | Arclouze Ringleader | 107 | rare | a kind of Arclouze: family | Act 2 |
| 64419 | Solid Arclouze | Solid Arclouze | 107 | rare | a kind of Arclouze: family | Act 3 |

## Root and Stem

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4010 | Willow | Willow | 8 | regular | family | Act 1 |
| 4030 | Mandragora | Mandragora | 13 | regular | family | Act 1 |
| 4034 | Wormtail | Wormtail | 17 | regular | family | Act 1 |
| 4022 | Spore | Spore | 18 | regular | family | Act 1 |
| 4036 | Muka | Muka | 23 | regular | family | Act 1 |
| 4048 | Poison Spore | Poison Spore | 26 | regular | family | Act 1 |
| 4052 | Elder Willow | Elder Willow | 34 | regular | family | Act 1 |
| 4076 | Magnolia | Magnolia | 53 | regular | family | Act 1 |
| 4080 | Flora | Flora | 59 | regular | family | Act 1, Act 2 |
| 4280 | Geographer | Geographer | 73 | regular | family | Act 1, Act 2 |
| 4224 | Stem Worm | Stem Worm | 84 | regular | family | Act 1 |
| 4083 | Rafflesia | Rafflesia | 86 | regular | family | Act 1 |
| 4173 | Demon Pungus | Demon Pungus | 91 | regular | family | Act 1, Act 2 |
| 4421 | Drosera | Drosera | 101 | regular | family | Act 1, Act 2 |
| 4420 | Muscipular | Muscipular | 105 | regular | family | Act 1, Act 2 |
| 63467 | Willow Ringleader | Willow Ringleader | 8 | rare | a kind of Willow: family | Act 1 |
| 64324 | Solid Mandragora | Solid Mandragora | 13 | rare | a kind of Mandragora: family | Act 1 |
| 63470 | Wormtail Ringleader | Wormtail Ringleader | 17 | rare | a kind of Wormtail: family | Act 1 |
| 63474 | Muka Ringleader | Muka Ringleader | 23 | rare | a kind of Muka: family | Act 1 |
| 64279 | Solid Poison Spore | Solid Poison Spore | 26 | rare | a kind of Poison Spore: family | Act 1 |
| 64379 | Swift Elder Willow | Swift Elder Willow | 34 | rare | a kind of Elder Willow: family | Act 1 |
| 64380 | Solid Elder Willow | Solid Elder Willow | 34 | rare | a kind of Elder Willow: family | Act 1 |
| 64326 | Elusive Magnolia | Elusive Magnolia | 53 | rare | a kind of Magnolia: family | Act 1 |
| 64368 | Swift Geographer | Swift Geographer | 73 | rare | a kind of Geographer: family | Act 1 |
| 64369 | Solid Geographer | Solid Geographer | 73 | rare | a kind of Geographer: family | Act 1 |
| 64230 | Swift Stem Worm | Swift Stem Worm | 84 | rare | a kind of Stem Worm: family | Act 1 |
| 64271 | Swift Rafflesia | Swift Rafflesia | 86 | rare | a kind of Rafflesia: family | Act 1 |
| 64383 | Solid Drosera | Solid Drosera | 101 | rare | a kind of Drosera: family | Act 1 |
| 64304 | Elusive Muscipular | Elusive Muscipular | 105 | rare | a kind of Muscipular: family | Act 1 |

## Living Stone

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4072 | Golem | Golem | 61 | regular | family | Act 1 |
| 4101 | Sandman | Sandman | 61 | regular | family | Act 1, Act 2 |
| 4200 | Megalith | Megalith | 65 | regular | family | Act 2 |
| 4223 | Stalactic Golem | Stalactic Golem | 68 | regular | family | Act 2 |
| 4228 | Sleeper | Sleeper | 81 | regular | family | Act 1, Act 2 |
| 4472 | Bradium Golem | Bradium Golem | 133 | regular | family | Act 5, The Tidefall |
| 64255 | Furious Sandman | Furious Sandman | 61 | rare | a kind of Sandman: family | Act 1 |
| 64358 | Furious Golem | Furious Golem | 61 | rare | a kind of Golem: family | Act 1 |
| 64232 | Furious Stalactic Golem | Furious Stalactic Golem | 68 | rare | a kind of Stalactic Golem: family | Act 2 |
| 64240 | Elusive Sleeper | Elusive Sleeper | 81 | rare | a kind of Sleeper: family | Act 2 |
| 64241 | Swift Sleeper | Swift Sleeper | 81 | rare | a kind of Sleeper: family | Act 1 |
| 64411 | Elusive Bradium Golem | Elusive Bradium Golem | 133 | rare | a kind of Bradium Golem: family | Act 5 |

## Dragonkin

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4382 | Yellow Novus | Novus | 84 | regular | family | Act 2, Act 3 |
| 4383 | Red Novus | Novus | 90 | regular | family | Act 2, Act 3 |
| 4471 | Draco Egg | Draco Egg | 101 | regular | family | Act 4 |
| 4444 | Draco | Draco | 114 | regular | family | Act 4 |
| 4385 | Dragon Egg | Dragon Egg | 119 | regular | family | Act 2, Act 3 |
| 4380 | Red Ferus | Ferus | 126 | regular | family | Act 3 |
| 4381 | Green Ferus | Ferus | 126 | regular | family | Act 3 |
| 4378 | Gold Acidus | Acidus | 130 | regular | family | Act 3 |
| 4379 | Blue Acidus | Acidus | 130 | regular | family | Act 3 |
| 4384 | Hydrolancer | Hydrolancer | 121 | rare | family | Act 3 |
| 4386 | Detardeurus | Detardeurus | 135 | rare | family | Act 3 |
| 63494 | Novus Ringleader | Novus Ringleader | 90 | rare | a kind of Novus: family | Act 2 |
| 64296 | Elusive Novus | Elusive Novus | 90 | rare | a kind of Novus: family | Act 2 |
| 64297 | Swift Novus | Swift Novus | 90 | rare | a kind of Novus: family | Act 2 |
| 64298 | Solid Novus | Solid Novus | 90 | rare | a kind of Novus: family | Act 2 |
| 64387 | Solid Draco | Solid Draco | 114 | rare | a kind of Draco: family | Act 4 |
| 64373 | Furious Ferus | Furious Ferus | 126 | rare | a kind of Ferus: family | Act 3 |
| 63516 | Acidus Ringleader | Acidus Ringleader | 130 | rare | a kind of Acidus: family | Act 3 |
| 64431 | Solid Acidus | Solid Acidus | 130 | rare | a kind of Acidus: family | Act 3 |

## Prontera Culverts

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4012 | Thief Bug Egg | Thief Bug Egg | 20 | regular | home | Act 1 |
| 4016 | Thief Bug | Thief Bug | 21 | regular | home | Act 1, Act 2, The Tidefall, Soulfall |
| 4028 | Tarou | Tarou | 22 | regular | home | Act 1 |
| 4020 | Familiar | Familiar | 24 | regular | home | Act 1 |
| 4026 | Female Thief Bug | Thief Bug Female | 28 | regular | home | Act 1 |
| 4050 | Male Thief Bug | Thief Bug Male | 30 | regular | home | Act 1 |
| 4128 | Golden Thief Bug | Golden Thief Bug | 65 | rare | home | Act 1 |
| 63472 | Thief Bug Ringleader | Thief Bug Ringleader | 21 | rare | a kind of Thief Bug: home | Act 1 |
| 64223 | Solid Thief Bug | Solid Thief Bug | 21 | rare | a kind of Thief Bug: home | Act 1 |
| 64224 | Furious Thief Bug | Furious Thief Bug | 21 | rare | a kind of Thief Bug: home | Act 1 |
| 63473 | Tarou Ringleader | Tarou Ringleader | 22 | rare | a kind of Tarou: home | Act 1 |
| 64374 | Elusive Familiar | Elusive Familiar | 24 | rare | a kind of Familiar: home | Act 1 |

## Byalan Island

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4035 | Hydra | Hydra | 34 | regular | home | Act 1, Act 2 |
| 4024 | Plankton | Plankton | 40 | regular | home | Act 1 |
| 4027 | Kukre | Kukre | 42 | regular | home | Act 1, Act 2 |
| 4055 | Marina | Marina | 42 | regular | home | Act 1 |
| 4049 | Vadon | Vadon | 45 | regular | home | Act 1 |
| 4095 | Marse | Marse | 47 | regular | home | Act 1 |
| 4061 | Cornutus | Cornutus | 48 | regular | home | Act 1 |
| 4084 | Marine Sphere | Marine Sphere | 51 | regular | home | Act 1, Act 2 |
| 4077 | Phen | Phen | 52 | regular | home | Act 1 |
| 4093 | Obeaune | Obeaune | 53 | regular | home | Act 1 |
| 4105 | Marc | Marc | 56 | regular | home | Act 1 |
| 4089 | Swordfish | Swordfish | 57 | regular | home | Act 1, Act 2 |
| 4199 | Merman | Merman | 60 | regular | home | Act 1, Act 2, Act 3 |
| 4111 | Strouf | Strouf | 61 | regular | home | Act 2 |
| 4521 | Sedora | Sedora | 110 | regular | home | Emberfall |
| 4522 | Sropho | Sropho | 113 | regular | home | Emberfall |
| 4523 | Pot Dofle | Pot Dofle | 115 | regular | home | Emberfall |
| 4125 | Deviace | Deviace | 60 | rare | home | Act 2 |
| 4524 | King Dramoh | King Dramoh | 117 | rare | home | Emberfall |
| 4525 | Kraken | Kraken | 124 | rare | home | Emberfall |
| 64280 | Furious Plankton | Furious Plankton | 40 | rare | a kind of Plankton: home | Act 1 |
| 64221 | Solid Vadon | Solid Vadon | 45 | rare | a kind of Vadon: home | Act 1 |
| 64399 | Solid Cornutus | Solid Cornutus | 48 | rare | a kind of Cornutus: home | Act 1 |
| 64284 | Elusive Phen | Elusive Phen | 52 | rare | a kind of Phen: home | Act 1 |
| 64317 | Furious Merman | Furious Merman | 60 | rare | a kind of Merman: home | Act 2 |
| 64251 | Furious Sedora | Furious Lamp Rey | 110 | rare | a kind of Sedora: home | Emberfall |

## Pyramid and Sands

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4107 | Verit | Verit | 52 | regular | home | Act 2 |
| 4106 | Mummy | Mummy | 55 | regular | home | Act 1, Act 2 |
| 4126 | Minorous | Minorous | 58 | regular | home | Act 2, Act 3 |
| 4116 | Isis | Isis | 59 | regular | home | Act 1, Act 2 |
| 4081 | Hode | Hode | 63 | regular | home | Act 1 |
| 4248 | Ancient Mummy | Ancient Mummy | 114 | regular | home | Act 2 |
| 4144 | Osiris | Osiris | 68 | rare | home | Act 2 |
| 4236 | Amon Ra | Amon Ra | 69 | rare | home | Act 2 |
| 4121 | Phreeoni | Phreeoni | 71 | rare | home | Act 1 |
| 64305 | Swift Mummy | Swift Mummy | 55 | rare | a kind of Mummy: home | Act 2 |
| 64306 | Solid Mummy | Solid Mummy | 55 | rare | a kind of Mummy: home | Act 1 |
| 64311 | Elusive Minorous | Elusive Minorous | 58 | rare | a kind of Minorous: home | Act 2 |
| 64312 | Swift Minorous | Swift Minorous | 58 | rare | a kind of Minorous: home | Act 3 |
| 64342 | Solid Isis | Solid Isis | 59 | rare | a kind of Isis: home | Act 2 |
| 64350 | Furious Hode | Furious Hode | 63 | rare | a kind of Hode: home | Act 1 |
| 64307 | Furious Incarnation of Morocc | Furious Incarnation of M | 132 | rare | a kind of Incarnation of Morocc: home | Act 5 |
| 64308 | Elusive Incarnation of Morocc | Elusive Incarnation of M | 132 | rare | a kind of Incarnation of Morocc: home | Act 4 |
| 64309 | Swift Incarnation of Morocc | Swift Incarnation of Mor | 132 | rare | a kind of Incarnation of Morocc: home | Act 1 |

## Sphinx

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4069 | Drainliar | Drainliar | 47 | regular | as many there as under the Clock Tower, and the smaller of the two sets | Act 1, Act 2 |
| 4097 | Matyr | Matyr | 58 | regular | home | Act 1, Act 2 |
| 4064 | Zerom | Zerom | 70 | regular | home | Act 1 |
| 4104 | Requiem | Requiem | 71 | regular | home | Act 1 |
| 4112 | Marduk | Marduk | 73 | regular | home | Act 2 |
| 4099 | Pasana | Pasana | 79 | regular | home | Act 2, Act 3 |
| 4138 | Anubis | Anubis | 105 | regular | home | Act 2, Act 3 |
| 4148 | Pharaoh | Pharaoh | 85 | rare | home | Act 2 |
| 64385 | Elusive Drainliar | Elusive Drainliar | 47 | rare | a kind of Drainliar: as many there as under the Clock Tower, and the smaller of the two sets | Act 1 |
| 64266 | Solid Requiem | Solid Requiem | 71 | rare | a kind of Requiem: home | Act 1 |
| 64322 | Elusive Marduk | Elusive Marduk | 73 | rare | a kind of Marduk: home | Act 2 |
| 64289 | Swift Pasana | Swift Pasana | 79 | rare | a kind of Pasana: home | Act 2 |

## Payon

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4070 | Eggyra | Eggyra | 53 | regular | home | Act 1 |
| 4283 | Greatest General | Greatest General | 55 | regular | home | Act 1, Act 2 |
| 4090 | Munak | Munak | 58 | regular | home | Act 1, Act 2 |
| 4212 | Bongun | Bongun | 59 | regular | home | Act 1 |
| 4100 | Sohee | Sohee | 64 | regular | home | Act 1 |
| 4103 | Horong | Horong | 66 | regular | home | Act 1, Act 2 |
| 4098 | Dokebi | Dokebi | 68 | regular | home | Act 1 |
| 4159 | Nine Tail | Nine Tail | 72 | regular | home | Act 1, Act 2 |
| 4123 | Eddga | Eddga | 65 | rare | home | Act 1, Act 2, Soulfall |
| 4303 | Giant Whisper | Giant Whisper | 66 | rare | home | Act 1, Act 2 |
| 4131 | Moonlight Flower | Moonlight Flower | 79 | rare | home | Act 1, Act 3 |
| 64356 | Swift Greatest General | Swift Greatest General | 55 | rare | a kind of Greatest General: home | Act 1 |
| 64237 | Swift Sohee | Swift Sohee | 64 | rare | a kind of Sohee: home | Act 1 |
| 64388 | Furious Dokebi | Furious Dokebi | 68 | rare | a kind of Dokebi: home | Act 1 |

## Geffen and Geffenia

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4129 | Bapho Jr. | Baphomet Jr. | 57 | regular | a small demon of the same kind; its maze has no set | Act 1 |
| 4109 | Jakk | Jakk | 63 | regular | home | Act 1 |
| 4127 | Nightmare | Nightmare | 69 | regular | home | Act 1, Act 2 |
| 4113 | Marionette | Marionette | 90 | regular | home | Act 2 |
| 4122 | Deviruchi | Deviruchi | 93 | regular | home | Act 2 |
| 4316 | False Angel | False Angel | 105 | regular | home | Act 3, Act 4 |
| 4204 | Mini Demon | Mini Demon | 117 | regular | home | Act 3, Act 4 |
| 4209 | Violy | Violy | 118 | regular | home | Act 3, Act 4 |
| 4218 | Succubus | Succubus | 119 | regular | home | Act 3, Act 4 |
| 4269 | Incubus | Incubus | 120 | regular | home | Act 3, Act 4 |
| 4134 | Dracula | Dracula | 75 | rare | home | Act 1 |
| 4142 | Doppelganger | Doppelganger | 77 | rare | home | Act 2, Act 3 |
| 4147 | Baphomet | Baphomet | 81 | rare | three maps have one, so it goes with its son | Act 1, Act 3, Soulfall |
| 4250 | Executioner | Executioner | 101 | rare | home | Act 3, Act 4 |
| 4254 | Ogretooth | Ogretooth | 114 | rare | home | Act 3, Act 4 |
| 4320 | Bloody Knight | Bloody Knight | 116 | rare | home | Act 3, Act 4 |
| 4207 | Mysteltainn | Mysteltainn | 130 | rare | home | Act 3, Act 4, Soulfall |
| 63493 | Marionette Ringleader | Marionette Ringleader | 90 | rare | a kind of Marionette: home | Act 2 |
| 64391 | Solid Deviruchi | Solid Deviruchi | 93 | rare | a kind of Deviruchi: home | Act 2 |
| 64375 | Swift False Angel | Swift False Angel | 105 | rare | a kind of False Angel: home | Act 3 |
| 64215 | Elusive Violy | Elusive Violy | 118 | rare | a kind of Violy: home | Act 3 |
| 64216 | Swift Violy | Swift Violy | 118 | rare | a kind of Violy: home | Act 3 |
| 64217 | Solid Violy | Solid Violy | 118 | rare | a kind of Violy: home | Act 4 |

## Glast Heim Castle

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4219 | Sage Worm | Sage Worm | 70 | regular | home | Act 2 |
| 4170 | Dark Frame | Dark Frame | 76 | regular | home | Act 2 |
| 4187 | Raydric Archer | Raydric Archer | 82 | regular | home | Act 2, Act 3 |
| 4288 | Carat | Carat | 103 | regular | home | Act 2 |
| 4133 | Raydric | Raydric | 115 | regular | home | Act 2, Act 3 |
| 4136 | Khalitzburg | Khalitzburg | 118 | regular | home | Act 2, Act 3 |
| 4210 | Wanderer | Wanderer | 120 | regular | home | Act 2, Act 3 |
| 4140 | Abysmal Knight | Abysmal Knight | 122 | regular | one of its knights, though more of them stand in Geffenia | Act 1, Act 2, Act 3, Act 4 |
| 4300 | Chimera | Chimera | 70 | rare | home | Act 3, Soulfall |
| 64407 | Elusive Carat | Elusive Carat | 103 | rare | a kind of Carat: home | Act 2 |
| 64267 | Swift Raydric | Swift Raydric | 115 | rare | a kind of Raydric: home | Act 3 |
| 64268 | Solid Raydric | Solid Raydric | 115 | rare | a kind of Raydric: home | Act 2 |
| 64214 | Furious Wanderer | Furious Wanderer | 120 | rare | a kind of Wanderer: home | Act 3 |

## Under Glast Heim

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4102 | Whisper | Whisper | 46 | regular | home | Act 2, Act 3 |
| 4190 | Wraith | Wraith | 77 | regular | home | Act 1, Act 2 |
| 4141 | Evil Druid | Evil Druid | 80 | regular | home | Act 2, Act 3 |
| 4264 | Wind Ghost | Wind Ghost | 80 | regular | home | Act 1, Act 2 |
| 4268 | Injustice | Injustice | 95 | regular | home | Act 2 |
| 4171 | Dark Priest | Dark Priest | 98 | regular | home | Act 2 |
| 4194 | Rybio | Rybio | 98 | regular | home | Act 2 |
| 4149 | Gargoyle | Gargoyle | 100 | regular | home | Act 1, Act 2, Act 3 |
| 4329 | Phendark | Phendark | 102 | regular | home | Act 2 |
| 4226 | Sting | Sting | 104 | regular | home | Act 2, Act 3 |
| 4201 | Majoruros | Majoruros | 107 | regular | home | Act 3 |
| 4234 | Anolian | Anolian | 109 | regular | home | Act 2 |
| 4189 | Wraith Dead | Wraith Dead | 121 | regular | home | Act 3, Emberfall |
| 4168 | Dark Lord | Dark Lord | 96 | rare | home | Act 2, Emberfall, Soulfall |
| 4277 | Zealotus | Zealotus | 105 | rare | home | Act 2 |
| 64213 | Solid Whisper | Solid Whisper | 46 | rare | a kind of Whisper: home | Act 2 |
| 64210 | Solid Wind Ghost | Solid Wind Ghost | 80 | rare | a kind of Wind Ghost: home | Act 1, Act 2 |
| 64378 | Elusive Evil Druid | Elusive Evil Druid | 80 | rare | a kind of Evil Druid: home | Act 2 |
| 64343 | Furious Injustice | Furious Injustice | 95 | rare | a kind of Injustice: home | Act 2 |
| 64396 | Furious Dark Priest | Furious Dark Priest | 98 | rare | a kind of Dark Priest: home | Act 2 |
| 63500 | Gargoyle Ringleader | Gargoyle Ringleader | 100 | rare | a kind of Gargoyle: home | Act 1 |
| 64370 | Furious Gargoyle | Furious Gargoyle | 100 | rare | a kind of Gargoyle: home | Act 2 |
| 64229 | Elusive Sting | Elusive Sting | 104 | rare | a kind of Sting: home | Act 2 |
| 64325 | Furious Majoruros | Furious Majoruros | 107 | rare | a kind of Majoruros: home | Act 3 |
| 64422 | Furious Anolian | Furious Anolian | 109 | rare | a kind of Anolian: home | Act 2 |
| 64300 | Elusive Nightmare Wraith Dead | Elusive Wraith Dead (Nig | 110 | rare | a kind of Nightmare Wraith Dead: home | Emberfall |

## Polluted Glast Heim

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 27357 | Polluted Sting | Contaminated Sting | 180 | regular | home | The Forge's Heart |
| 27355 | Polluted Raydric Archer | Contaminated Raydric Ar | 184 | regular | home | The Forge's Heart |
| 27354 | Polluted Raydric | Contaminated Raydric | 185 | regular | home | The Forge's Heart |
| 27356 | Frozen Gargoyle | Frozen Gargoyle | 186 | regular | home | The Forge's Heart |
| 27358 | Prison Breaker | Prison Breaker | 186 | regular | home | The Forge's Heart |
| 27361 | Polluted Wanderer | Corrupted Wanderer | 187 | regular | home | The Forge's Heart |
| 27359 | Ice Ghost | Ice Ghost | 189 | regular | home | The Forge's Heart |
| 27360 | Flame Ghost | Flame Ghost | 189 | regular | home | The Forge's Heart |
| 27363 | Polluted Dark Lord | Corrupted Dark Lord | 194 | rare | home | The Forge's Heart |
| 27362 | Polluted Queen Spider | Corrupted Spider Queen | 195 | rare | home | The Forge's Heart |
| 64301 | Swift Nightmare Wander Man | Swift Wanderer (Nightm | 151 | rare | a kind of Nightmare Wander Man: home | Soulfall |

## Clock Tower

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4213 | Brilight | Brilight | 71 | regular | home | Act 2 |
| 4185 | Rideword | Rideword | 74 | regular | home | Act 2, Act 3 |
| 4299 | Clock | Clock | 81 | regular | home | Act 2, Act 3 |
| 4296 | Cramp | Cramp | 82 | regular | home | Act 1, Act 2 |
| 4313 | Punk | Punk | 82 | regular | home | Act 2 |
| 4314 | Penomena | Penomena | 85 | regular | home | Act 2, Act 3 |
| 4119 | Bathory | Bathory | 86 | regular | home | Act 2 |
| 4244 | Alarm | Alarm | 88 | regular | home | Act 3 |
| 4139 | Joker | Joker | 90 | regular | home | Act 2 |
| 4628 | Neo Punk | Neo Punk | 155 | regular | home | Soulfall |
| 4626 | Big Ben | Big Ben | 160 | regular | home | Soulfall |
| 4627 | Big Bell | Big Bell | 163 | regular | home | Skyfall |
| 4229 | Tower Keeper | Clock Tower Manager | 90 | rare | home | Act 2, Act 3 |
| 4630 | Nightmare Timer Keeper | Time Keeper | 165 | rare | home | Skyfall, Soulfall |
| 4629 | Arc Elder | Arc Elder | 168 | rare | home | Soulfall |
| 4631 | Owl Viscount | Owl Viscount | 168 | rare | home | Skyfall, Soulfall |
| 4625 | Time Holder | Time Holder | 170 | rare | home | Skyfall |
| 4632 | Owl Marquees | Owl Marquis | 170 | rare | home | Skyfall |
| 64261 | Swift Rideword | Swift Rideword | 74 | rare | a kind of Rideword: home | Act 2 |
| 64262 | Solid Rideword | Solid Rideword | 74 | rare | a kind of Rideword: home | Act 2 |
| 63487 | Clock Ringleader | Clock Ringleader | 81 | rare | a kind of Clock: home | Act 3 |
| 64403 | Furious Clock | Furious Clock | 81 | rare | a kind of Clock: home | Act 2 |
| 63489 | Penomena Ringleader | Penomena Ringleader | 85 | rare | a kind of Penomena: home | Act 2 |
| 64287 | Furious Penomena | Furious Penomena | 85 | rare | a kind of Penomena: home | Act 2 |
| 64413 | Furious Bathory | Furious Bathory | 86 | rare | a kind of Bathory: home | Act 2 |
| 64429 | Elusive Alarm | Elusive Alarm | 88 | rare | a kind of Alarm: home | Act 3 |

## Amatsu

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4286 | Karakasa | Karakasa | 72 | regular | home | Act 1 |
| 4287 | Kapha | Kapha | 83 | regular | home | Act 1 |
| 4208 | Miyabi Doll | Miyabi Doll | 85 | regular | home | Act 1, Act 2, Act 3 |
| 4175 | Poisonous Toad | Poisonous Toad | 87 | regular | home | Act 1, Act 2 |
| 4160 | Firelock Soldier | Firelock Soldier | 88 | regular | home | Act 2, Act 3 |
| 4230 | Shinobi | Shinobi | 95 | regular | home | Act 2, Act 3 |
| 4172 | The Paper | The Paper | 97 | regular | home | Act 2, Act 3 |
| 4282 | Tengu | Tengu | 98 | regular | home | Act 3 |
| 4263 | Samurai Spector | Samurai Specter | 100 | rare | home | Act 3 |
| 64341 | Swift Karakasa | Swift Karakasa | 72 | rare | a kind of Karakasa: home | Act 1 |
| 63490 | Miyabi Doll Ringleader | Miyabi Doll Ringleader | 85 | rare | a kind of Miyabi Doll: home | Act 2 |
| 64278 | Swift Poisonous Toad | Swift Poison Toad | 87 | rare | a kind of Poisonous Toad: home | Act 2 |
| 64247 | Furious Shinobi | Furious Shinobi | 95 | rare | a kind of Shinobi: home | Act 3 |

## Kunlun

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4154 | Dumpling Child | Dumpling Child | 60 | regular | home | Act 1 |
| 4233 | Baby Leopard | Baby Leopard | 68 | regular | home | Act 1, Act 2 |
| 4232 | Hermit Plant | Hermit Plant | 90 | regular | home | Act 2 |
| 4281 | Zipper Bear | Zipper Bear | 90 | regular | home | Act 2 |
| 4217 | Enchanted Peach Tree | Enchanted Peach Tree | 92 | regular | home | Act 2 |
| 4327 | Bloody Butterfly | Bloody Butterfly | 94 | regular | home | Act 2 |
| 4262 | Cloud Hermit | Taoist Hermit | 96 | regular | home | Act 2 |
| 4258 | Evil Nymph | Evil Nymph | 97 | regular | home | Act 2 |
| 4330 | Evil Snake Lord | Evil Snake Lord | 105 | rare | home | Act 2 |
| 63481 | Dumpling Child Ringleader | Dumpling Child Ringleade | 60 | rare | a kind of Dumpling Child: home | Act 1 |
| 64332 | Solid Enchanted Peach Tree | Solid Enchanted Peach Tr | 92 | rare | a kind of Enchanted Peach Tree: home | Act 2 |
| 64412 | Swift Bloody Butterfly | Swift Bloody Butterfly | 94 | rare | a kind of Bloody Butterfly: home | Act 2 |
| 64212 | Elusive Evil Nymph | Elusive Evil Nymph | 97 | rare | a kind of Evil Nymph: home | Act 2 |

## Louyang

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4162 | Grizzly | Grizzly | 66 | regular | home | Act 2, Act 3 |
| 4265 | Jing Guai | Jing Guai | 80 | regular | home | Act 2 |
| 4272 | Zhu Po Long | Zhu Po Long | 82 | regular | home | Act 2, Act 3 |
| 4373 | Green Maiden | Green Maiden | 82 | regular | home | Act 3 |
| 4231 | Mi Gao | Mi Gao | 83 | regular | home | Act 1, Act 2 |
| 4328 | Yao Jun | Yao Jun | 87 | regular | home | Act 2, Act 3 |
| 4202 | Mao Guai | Mao Guai | 89 | regular | home | Act 3 |
| 4372 | White Lady | White Lady | 97 | rare | home | Act 3 |
| 64334 | Elusive Jing Guai | Elusive Jing Guai | 80 | rare | a kind of Jing Guai: home | Act 2 |
| 64397 | Elusive Zhu Po Long | Elusive Zhu Po Long | 82 | rare | a kind of Zhu Po Long: home | Act 3 |
| 64344 | Elusive Mi Gao | Elusive Mi Gao | 83 | rare | a kind of Mi Gao: home | Act 1 |
| 63492 | Yao Jun Ringleader | Yao Jun Ringleader | 87 | rare | a kind of Yao Jun: home | Act 2 |

## Ayothaya and Malaya

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4195 | Leaf Cat | Leaf Cat | 64 | regular | home | Act 1, Act 2 |
| 4295 | Kraben | Kraben | 70 | regular | home | Act 1, Act 2 |
| 4304 | Tamruan | Tamruan | 73 | regular | home | Act 2 |
| 4584 | Manananggal | Manananggal | 107 | regular | home | Emberfall |
| 4585 | Mangkukulam | Mangkukulam | 110 | regular | home | Emberfall |
| 4588 | Wakwak | Wakwak | 111 | regular | home | Emberfall |
| 4586 | Tikbalang | Tikbalang | 115 | regular | home | Emberfall |
| 4582 | Bungisngis | Bungisngis | 121 | regular | home | Emberfall |
| 4583 | Engkanto | Engkanto | 125 | regular | home | Emberfall |
| 4376 | Lady Tanee | Lady Tanee | 80 | rare | home | Act 2 |
| 63482 | Leaf Cat Ringleader | Leaf Cat Ringleader | 64 | rare | a kind of Leaf Cat: home | Act 2 |
| 64228 | Furious Tamruan | Furious Tamruan | 73 | rare | a kind of Tamruan: home | Act 2 |
| 64222 | Elusive Tiyanak | Elusive Tiyanak | 105 | rare | a kind of Tiyanak: home | Emberfall |
| 63540 | Manananggal Ringleader | Manananggal Ringleader | 107 | rare | a kind of Manananggal: home | Emberfall |
| 64409 | Solid Bungisngis | Solid Bungisngis | 121 | rare | a kind of Bungisngis: home | Emberfall |

## Moscovia

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 27157 | Wood Goblin | Leshij | 81 | regular | home | Act 2 |
| 27158 | Les | Lesavka | 82 | regular | home | Act 2 |
| 27161 | Mavka | Mavka | 84 | regular | home | Act 2 |
| 27159 | Uzhas | Kikimora | 85 | regular | home | Act 2 |
| 27160 | Vavayaga | Baba-Yaga | 87 | regular | home | Act 2 |
| 27162 | Gopinich | Gopinich | 97 | rare | home | Act 2 |
| 64208 | Elusive Leshij | Elusive Wood Goblin | 81 | rare | a kind of Leshij: home | Act 2 |
| 64335 | Swift Lesavka | Swift Les | 82 | rare | a kind of Lesavka: home | Act 2 |
| 64219 | Elusive Baba-Yaga | Elusive Vavayaga | 87 | rare | a kind of Baba-Yaga: home | Act 2 |

## Turtle Island

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4227 | Spring Rabbit | Spring Rabbit | 88 | regular | home | Act 2 |
| 4315 | Pest | Pest | 89 | regular | home | Act 1, Act 2, Act 3 |
| 4311 | Permeter | Permeter | 90 | regular | home | Act 2, Act 3 |
| 4220 | Solider | Solider | 92 | regular | home | Act 3 |
| 4319 | Freezer | Freezer | 94 | regular | home | Act 3 |
| 4331 | Heater | Heater | 98 | regular | home | Act 3 |
| 4246 | Assaulter | Assaulter | 100 | regular | home | Act 3 |
| 4305 | Turtle General | Turtle General | 110 | rare | home | Act 3 |
| 64234 | Solid Solider | Solid Solider | 92 | rare | a kind of Solider: home | Act 3 |
| 63498 | Freezer Ringleader | Freezer Ringleader | 94 | rare | a kind of Freezer: home | Act 3 |
| 63501 | Assaulter Ringleader | Assaulter Ringleader | 100 | rare | a kind of Assaulter: home | Act 3 |

## Comodo's Shores

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4153 | Crab | Crab | 43 | regular | home | Act 1 |
| 4152 | Galapago | Galapago | 45 | regular | home | Act 1 |
| 4067 | Megalodon | Megalodon | 46 | regular | home | Act 1 |
| 4312 | Seal | Seal | 47 | regular | home | Act 1 |
| 4326 | Sea-Otter | Sea Otter | 48 | regular | home | Act 1 |
| 4247 | Aster | Aster | 50 | regular | home | Act 1 |
| 4273 | Shell Fish | Shellfish | 50 | regular | home | Act 1 |
| 4167 | Nereid | Nereid | 98 | regular | home | Act 1, Act 2, Act 3 |
| 4124 | Medusa | Medusa | 102 | regular | home | Act 3 |
| 4317 | Mobster | Mobster | 58 | rare | home | Act 1 |
| 4203 | Mutant Dragonoid | Mutant Dragonoid | 65 | rare | home | Act 2 |
| 4302 | Tao Gunka | Tao Gunka | 110 | rare | home | Act 3 |
| 64372 | Swift Seal | Swift Seal | 47 | rare | a kind of Seal: home | Act 1 |
| 63479 | Sea Otter Ringleader | Sea Otter Ringleader | 48 | rare | a kind of Sea Otter: home | Act 1 |
| 64249 | Swift Shellfish | Swift Shellfish | 50 | rare | a kind of Shellfish: home | Act 1 |
| 64319 | Swift Medusa | Swift Medusa | 102 | rare | a kind of Medusa: home | Act 3 |

## Umbala

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4225 | Stone Shooter | Stone Shooter | 64 | regular | home | Act 1, Act 2 |
| 4260 | Wootan Shooter | Wootan Shooter | 67 | regular | home | Act 1, Act 2 |
| 4261 | Wootan Fighter | Wootan Fighter | 67 | regular | home | Act 1, Act 2 |
| 4177 | Dryad | Dryad | 68 | regular | home | Act 2 |
| 4257 | Wild Rose | Wild Rose | 70 | regular | home | Act 1 |
| 4259 | Wooden Golem | Wooden Golem | 72 | regular | home | Act 1, Act 2 |
| 4309 | Parasite | Parasite | 76 | regular | home | Act 2 |
| 64207 | Furious Wootan Fighter | Furious Wootan Fighter | 67 | rare | a kind of Wootan Fighter: home | Act 1 |
| 64382 | Swift Dryad | Swift Dryad | 68 | rare | a kind of Dryad: home | Act 2 |
| 64211 | Furious Wild Rose | Furious Wild Rose | 70 | rare | a kind of Wild Rose: home | Act 1 |
| 64290 | Solid Parasite | Solid Parasite | 76 | rare | a kind of Parasite: home | Act 2 |

## Winter Lands

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4293 | Cookie | Cookie | 35 | regular | home | Act 1 |
| 4235 | Christmas Cookie | Christmas Cookie | 37 | regular | home | Act 1 |
| 4206 | Myst Case | Myst Case | 39 | regular | home | Act 1 |
| 4297 | Cruiser | Cruiser | 41 | regular | home | Act 1 |
| 4216 | Sasquatch | Sasquatch | 72 | regular | home | Act 1 |
| 4416 | Siroma | Siroma | 98 | regular | home | Act 2 |
| 4415 | Snowier | Snowier | 103 | regular | home | Act 2 |
| 4418 | Gazeti | Gazeti | 106 | regular | home | Act 2 |
| 4417 | Ice Titan | Ice Titan | 110 | regular | home | Act 2 |
| 4284 | Chepet | Chepet | 42 | rare | home | Act 1 |
| 4318 | Stormy Knight | Stormy Knight | 92 | rare | home | Act 1 |
| 4323 | Hatii Babe | Baby Hatii | 94 | rare | home | Act 1 |
| 4324 | Hatii | Hatii | 98 | rare | home | Act 1 |
| 63478 | Cookie Ringleader | Cookie Ringleader | 35 | rare | a kind of Cookie: home | Act 1 |
| 64303 | Furious Myst Case | Furious Myst Case | 39 | rare | a kind of Myst Case: home | Act 1 |
| 64245 | Swift Siroma | Swift Siroma | 98 | rare | a kind of Siroma: home | Act 2 |
| 64238 | Solid Snowier | Solid Snowier | 103 | rare | a kind of Snowier: home | Act 2 |
| 64345 | Swift Ice Titan | Swift Ice Titan | 110 | rare | a kind of Ice Titan: home | Act 2 |

## Nogg Road and Thor

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4065 | Kaho | Kaho | 98 | regular | home | Act 2, Act 3 |
| 4165 | Gig | Gig | 100 | regular | home | Act 3 |
| 4267 | Explosion | Explosion | 100 | regular | home | Act 3 |
| 4215 | Blazer | Blazer | 101 | regular | home | Act 3 |
| 4184 | Lava Golem | Lava Golem | 103 | regular | home | Act 3 |
| 4182 | Diabolic | Diabolic | 104 | regular | home | Act 3 |
| 4158 | Sky Deleter | Deleter | 105 | regular | home | Act 2, Act 3 |
| 4279 | Earth Deleter | Deleter | 105 | regular | home | Act 2, Act 3 |
| 4166 | Nightmare Terror | Nightmare Terror | 107 | regular | home | Act 3 |
| 4434 | Knocker | Knocker | 126 | regular | home | Act 2 |
| 4433 | Imp | Imp | 129 | regular | home | Act 2, Act 4 |
| 4428 | Bow Guardian | Bow Guardian | 132 | rare | home | Act 2, Act 4, Act 5 |
| 4427 | Sword Guardian | Sword Guardian | 133 | rare | home | Act 2, Act 4, Act 5 |
| 4426 | Byorgue | Byrogue | 135 | rare | home | Act 4, Act 5 |
| 4431 | Kasa | Kasa | 135 | rare | home | Act 4, Act 5 |
| 4429 | Salamander | Salamander | 138 | rare | home | Act 2, Act 4, Act 5 |
| 4430 | Ifrit | Ifrit | 146 | rare | home | Act 5 |
| 64377 | Furious Explosion | Furious Explosion | 100 | rare | a kind of Explosion: home | Act 3 |
| 64299 | Furious Nightmare Terror | Furious Nightmare Terror | 107 | rare | a kind of Nightmare Terror: home | Act 3 |
| 63513 | Knocker Ringleader | Knocker Ringleader | 126 | rare | a kind of Knocker: home | Act 2 |
| 64340 | Elusive Kasa | Elusive Kasa | 135 | rare | a kind of Kasa: home | Act 4 |
| 64256 | Elusive Salamander | Elusive Salamander | 138 | rare | a kind of Salamander: home | Act 5 |

## Einbroch's Smoke

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4087 | Giearth | Giearth | 42 | regular | one of the miners; its own mines have no set | Act 1 |
| 4108 | Myst | Myst | 49 | regular | gas from a mine, like the Noxious and the Venomous | Act 1 |
| 4343 | Holden | Holden | 85 | regular | home | Act 1, Act 2 |
| 4333 | Venomous | Venomous | 87 | regular | home | Act 1, Act 2 |
| 4334 | Noxious | Noxious | 87 | regular | home | Act 1, Act 2 |
| 4335 | Pitman | Pitman | 90 | regular | home | Act 1, Act 2 |
| 4340 | Teddy Bear | Teddy Bear | 91 | regular | home | Act 1, Act 2, Act 3 |
| 4332 | Waste Stove | Old Stove | 92 | regular | home | Act 2, Act 3 |
| 4390 | Breeze | Breeze | 92 | regular | home | Act 1, Act 2 |
| 4339 | Mineral | Mineral | 96 | regular | home | Act 3 |
| 4338 | Obsidian | Obsidian | 97 | regular | home | Act 3 |
| 4342 | RSX-0806 | RSX-0806 | 100 | rare | home | Act 3 |
| 64310 | Solid Holden | Solid Holden | 85 | rare | a kind of Holden: home | Act 2 |
| 63491 | Venomous Ringleader | Venomous Ringleader | 87 | rare | a kind of Venomous: home | Act 2 |
| 64295 | Furious Noxious | Furious Noxious | 87 | rare | a kind of Noxious: home | Act 2 |
| 64281 | Elusive Pitman | Elusive Pitman | 90 | rare | a kind of Pitman: home | Act 2 |
| 64226 | Swift Teddy Bear | Swift Teddy Bear | 91 | rare | a kind of Teddy Bear: home | Act 1 |
| 63495 | Breeze Ringleader | Breeze Ringleader | 92 | rare | a kind of Breeze: home | Act 2 |
| 64410 | Furious Breeze | Furious Breeze | 92 | rare | a kind of Breeze: home | Act 1 |
| 64313 | Solid Mineral | Solid Mineral | 96 | rare | a kind of Mineral: home | Act 3 |

## Beneath Einbech

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 300001 | Poisonous | Poisonous | 188 | regular | home | The Forge's Heart |
| 300002 | Toxious | Toxious | 188 | regular | home | The Forge's Heart |
| 300003 | White Porcellio | White Porcellio | 188 | regular | home | The Forge's Heart |
| 300004 | Neo Mineral | Green Mineral | 190 | regular | home | The Forge's Heart |
| 300005 | Abyssman | Abyssman | 190 | regular | home | The Forge's Heart |
| 300006 | Jewelry Ant | Jewelry Ant | 191 | regular | home | The Forge's Heart |
| 300254 | Amitera | Amitera | 227 | regular | home | The Unmade |
| 300255 | Litus | Litus | 228 | regular | home | The Unmade |
| 300256 | Fillia | Fillia | 229 | regular | home | The Unmade |
| 300257 | Vanilaqus | Vanilaqus | 230 | regular | home | The Unmade |
| 300258 | Lavaeter | Lavaeter | 243 | regular | home | The Unmade |
| 300259 | Fulgor | Fulgor | 244 | regular | home | The Unmade |
| 300260 | Napeo | Napeo | 244 | regular | home | The Unmade |
| 300261 | Galensis | Galensis | 244 | regular | home | The Unmade |
| 300007 | Jeweled Ungoliant | Jungoliant | 197 | rare | home | The Forge's Heart |
| 300262 | The One | The One | 245 | rare | home | The Unmade |

## Somatology Lab F1-F2

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4353 | Remover | Remover | 121 | regular | home | Act 2, Act 3 |
| 4348 | Wickebine Tres | Wickebine Tres | 132 | regular | home | Act 2, Act 3 |
| 4349 | Errende Ebecee | Errende Ebecee | 133 | regular | home | Act 2, Act 3 |
| 4350 | Laurell Weinder | Laurell Weinder | 133 | regular | home | Act 2, Act 3 |
| 4347 | Armeyer Dinze | Armeyer Dinze | 134 | regular | home | Act 2, Act 3 |
| 4351 | Kavach Icarus | Kavach Icarus | 135 | regular | home | Act 2, Act 3 |
| 4346 | Egnigem Cenia | Egnigem Cenia | 136 | regular | home | Act 2, Act 3 |
| 4354 | Gemini-S58 | Gemini-S58 | 135 | rare | home | Act 2, Act 3 |
| 4352 | General Egnigem Cenia | Egnigem Cenia | 141 | rare | home | Act 3 |
| 63510 | Remover Ringleader | Remover Ringleader | 121 | rare | a kind of Remover: home | Act 2 |
| 63518 | Laurell Weinder Ringleader | Laurell Weinder Ringlead | 133 | rare | a kind of Laurell Weinder: home | Act 3 |

## Somatology Lab F3-F4

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4360 | Eremes Guile | Eremes Guile | 140 | regular | home | Act 3, Act 5 |
| 4364 | Margaretha Sorin | Margaretha Sorin | 140 | regular | home | Act 5 |
| 4366 | Kathryne Keyron | Kathryne Keyron | 141 | regular | home | Act 5 |
| 4368 | Cecil Damon | Cecil Damon | 141 | regular | home | Act 5 |
| 4568 | Celia | Celia | 141 | regular | home | Soulfall |
| 4569 | Chen | Chen | 141 | regular | home | Soulfall |
| 4570 | Flamel | Flamel | 141 | regular | home | Soulfall |
| 4571 | Gertie | Gertie | 141 | regular | home | Soulfall |
| 4572 | Randel | Randel | 141 | regular | home | Soulfall |
| 4358 | Seyren Windsor | Seyren Windsor | 142 | regular | home | Act 5 |
| 4362 | Howard Alt-Eisen | Howard Alt-Eisen | 142 | regular | home | Act 5 |
| 4567 | Alphoccio | Alphoccio | 142 | regular | home | Soulfall |
| 4573 | Trentini | Trentini | 142 | regular | home | Soulfall |
| 63541 | Celia Ringleader | Celia Ringleader | 141 | rare | a kind of Celia: home | Soulfall |
| 64250 | Solid Cecil Damon | Solid Cecil Damon | 141 | rare | a kind of Cecil Damon: home | Act 5 |

## Thanatos Tower

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4205 | Mimic | Mimic | 56 | regular | home | Act 2, Act 3 |
| 4251 | Elder | Elder | 92 | regular | home | Act 2, Act 3 |
| 4387 | Ancient Mimic | Ancient Mimic | 112 | regular | home | Act 3, Act 4 |
| 4388 | Death Word | Death Word | 114 | regular | home | Act 3, Act 4 |
| 4389 | Plasma | Plasma | 115 | regular | home | Act 2, Act 3, Act 4 |
| 4237 | Owl Duke | Owl Duke | 92 | rare | home | Act 2, Act 3 |
| 4238 | Owl Baron | Owl Baron | 120 | rare | home | Act 2, Act 3 |
| 4391 | Baroness of Retribution | Baroness of Retribution | 121 | rare | home | Act 3, Act 4 |
| 4394 | Lady Solace | Lady Solace | 123 | rare | home | Act 2, Act 4 |
| 4393 | Mistress of Shelter | Mistress of Shelter | 125 | rare | home | Act 3, Act 4 |
| 4392 | Dame of Sentinel | Dame of Sentinel | 127 | rare | home | Act 3, Act 4 |
| 4395 | Maero of Thanatos | Maero of Thanatos | 129 | rare | home | Act 3, Act 4 |
| 4396 | Odium of Thanatos | Odium of Thanatos | 129 | rare | home | Act 4 |
| 4397 | Despero of Thanatos | Despero of Thanatos | 129 | rare | home | Act 4 |
| 4398 | Dolor of Thanatos | Dolor of Thanatos | 129 | rare | home | Act 3, Act 4 |
| 64314 | Elusive Mimic | Elusive Mimic | 56 | rare | a kind of Mimic: home | Act 2 |
| 63496 | Owl Duke Ringleader | Owl Duke Ringleader | 92 | rare | a kind of Owl Duke: home | Act 3 |
| 63504 | Ancient Mimic Ringleader | Ancient Mimic Ringleader | 112 | rare | a kind of Ancient Mimic: home | Act 3 |
| 63506 | Death Word Ringleader | Death Word Ringleader | 114 | rare | a kind of Death Word: home | Act 3 |
| 64394 | Swift Death Word | Swift Death Word | 114 | rare | a kind of Death Word: home | Act 3 |
| 64395 | Solid Death Word | Solid Death Word | 114 | rare | a kind of Death Word: home | Act 3 |
| 63507 | Plasma Ringleader | Plasma Ringleader | 119 | rare | a kind of Plasma: home | Act 2 |
| 64263 | Furious Baroness of Retribution | Furious Baroness of Retr | 121 | rare | a kind of Baroness of Retribution: home | Act 4 |
| 64264 | Elusive Baroness of Retribution | Elusive Baroness of Retr | 121 | rare | a kind of Baroness of Retribution: home | Act 4 |
| 64265 | Swift Baroness of Retribution | Swift Baroness of Retrib | 121 | rare | a kind of Baroness of Retribution: home | Act 4 |
| 64236 | Elusive Lady Solace | Elusive Lady Solace | 123 | rare | a kind of Lady Solace: home | Act 4 |
| 64248 | Elusive Mistress of Shelter | Elusive Mistress of Shel | 125 | rare | a kind of Mistress of Shelter: home | Act 4 |
| 63515 | Dame of Sentinel Ringleader | Dame of Sentinel Ringlea | 127 | rare | a kind of Dame of Sentinel: home | Act 4 |

## Fallen Temples

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4437 | Hell Poodle | Hellhound | 115 | regular | home | Act 3 |
| 4439 | Flame Skull | Flame Skull | 121 | regular | home | Act 3, Act 4 |
| 4404 | Skogul | Skogul | 126 | regular | home | Act 2, Act 3 |
| 4405 | Frus | Frus | 128 | regular | home | Act 2, Act 3 |
| 4438 | Banshee | Banshee | 130 | regular | home | Act 3, Act 4 |
| 4406 | Skeggiold | Skeggiold | 131 | rare | home | Act 2, Act 3 |
| 4441 | Fallen Bishop Hibram | Falling Bishop | 138 | rare | home | Act 4 |
| 4407 | Randgris | Valkyrie Randgris | 141 | rare | home | Act 2 |
| 64242 | Solid Skogul | Solid Skogul | 126 | rare | a kind of Skogul: home | Act 3 |
| 64415 | Swift Banshee | Swift Banshee | 130 | rare | a kind of Banshee: home | Act 3 |
| 63519 | Necromancer Ringleader | Necromancer Ringleader | 133 | rare | a kind of Necromancer: home | Act 4 |

## Rachel Sanctuary

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4466 | Beholder Master | Beholder Master | 106 | regular | home | Act 4 |
| 4464 | Aunoe | Aunoe | 110 | regular | home | Act 4 |
| 4355 | Gremlin | Gremlin | 118 | regular | home | Act 3 |
| 4450 | Banshee Master | Banshee Master | 118 | regular | home | Act 4 |
| 4356 | Beholder | Beholder | 120 | regular | home | Act 3 |
| 4465 | Fanat | Fanat | 120 | regular | home | Act 4 |
| 4413 | Hodremlin | Hodremlin | 122 | regular | home | Act 3 |
| 4411 | Vanberk | Vanberk | 123 | regular | home | Act 3 |
| 4412 | Isilla | Isilla | 124 | regular | home | Act 3 |
| 4414 | Seeker | Seeker | 124 | regular | home | Act 3 |
| 4410 | Echio | Echio | 126 | regular | home | Act 3 |
| 4409 | Agav | Agav | 128 | regular | home | Act 3 |
| 4408 | Gloom Under Night | Gloom Under Night | 139 | rare | home | Act 3 |
| 64414 | Elusive Banshee Master | Elusive Banshee Master | 118 | rare | a kind of Banshee Master: home | Act 4 |
| 63511 | Hodremlin Ringleader | Hodremlin Ringleader | 122 | rare | a kind of Hodremlin: home | Act 3 |
| 64220 | Swift Vanberk | Swift Vanberk | 123 | rare | a kind of Vanberk: home | Act 3 |
| 63512 | Isilla Ringleader | Isilla Ringleader | 124 | rare | a kind of Isilla: home | Act 3 |
| 63514 | Echio Ringleader | Echio Ringleader | 126 | rare | a kind of Echio: home | Act 3 |
| 64430 | Swift Agav | Swift Agav | 128 | rare | a kind of Agav: home | Act 3 |

## Kiel and Juperos

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4253 | Alice | Alice | 100 | regular | home | Act 2, Act 3, Soulfall |
| 4400 | Aliza | Aliza | 112 | regular | home | Act 3 |
| 4402 | Aliot | Aliot | 112 | regular | home | Act 3 |
| 4369 | Venatu | Venatu | 113 | regular | home | Act 4 |
| 4475 | Cobalt Mineral | Cobalt Mineral | 113 | regular | home | Act 4 |
| 4401 | Alicel | Alicel | 115 | regular | home | Act 3 |
| 4474 | Zakudam | Zakudam | 115 | regular | home | Act 4 |
| 4370 | Dimik | Dimik | 116 | regular | home | Act 4 |
| 4371 | Archdam | Archdam | 119 | regular | home | Act 4 |
| 4242 | Apocalipse | Apocalypse | 121 | regular | home | Act 4 |
| 4477 | Hell Apocalypse | Hell Vesper | 121 | regular | home | Act 4 |
| 4403 | Kiel-D-01 | Kiel D-01 | 125 | rare | home | Act 3 |
| 4374 | Vesper | Vesper | 128 | rare | home | Act 4 |
| 64400 | Furious Constant | Furious Constant | 108 | rare | a kind of Constant: home | Act 3 |
| 63505 | Aliza Ringleader | Aliza Ringleader | 112 | rare | a kind of Aliza: home | Act 3 |
| 64218 | Furious Venatu | Furious Venatu | 113 | rare | a kind of Venatu: home | Act 4 |
| 64204 | Elusive Zakudam | Elusive Zakudam | 115 | rare | a kind of Zakudam: home | Act 4 |
| 64428 | Furious Alicel | Furious Alicel | 115 | rare | a kind of Alicel: home | Act 3 |
| 64390 | Swift Dimik | Swift Dimik | 116 | rare | a kind of Dimik: home | Act 4 |
| 64420 | Furious Apocalypse | Furious Apocalypse | 121 | rare | a kind of Apocalypse: home | Act 4 |

## Manuk and El Dicastes

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4470 | Nepenthes | Nepenthes | 114 | regular | home | Act 4 |
| 4452 | Centipede Larva | Centipede Larva | 118 | regular | home | Act 4, The Tidefall |
| 4453 | Hillsrion | Hillthrion | 123 | regular | home | Act 4, Act 5 |
| 4447 | Centipede | Centipede | 125 | regular | home | Act 4, Act 5, The Tidefall |
| 4442 | Tatacho | Tatacho | 128 | regular | home | Act 5, The Tidefall |
| 4505 | Scaraba | One-Horned Scaraba | 130 | regular | home | The Tidefall |
| 4506 | Dolomedes | Dolomedes | 132 | regular | home | The Tidefall |
| 4508 | Gold Scaraba | Gold One-Horn Scaraba | 130 | rare | home | The Tidefall |
| 4462 | Hardrock Mammoth | Hardrock Mammoth | 137 | rare | home | Act 5 |
| 4507 | Queen Scaraba | Scaraba Queen | 140 | rare | home | The Tidefall |
| 4509 | Gold Queen Scaraba | Gold Queen Scaraba | 140 | rare | home | The Tidefall |
| 64302 | Solid Nepenthes | Solid Nephentes | 114 | rare | a kind of Nepenthes: home | Act 4 |
| 64405 | Swift Centipede | Swift Centipede | 125 | rare | a kind of Centipede: home | The Tidefall |
| 64227 | Solid Tatacho | Solid Tatacho | 128 | rare | a kind of Tatacho: home | Act 5 |
| 64348 | Swift One-Horned Scaraba | Swift Uni-horn Scaraba | 130 | rare | a kind of One-Horned Scaraba: home | The Tidefall |
| 63517 | Dolomedes Ringleader | Dolomedes Ringleader | 132 | rare | a kind of Dolomedes: home | The Tidefall |
| 64421 | Elusive Antler Scaraba | Elusive Antler Scaraba | 136 | rare | a kind of Antler Scaraba: home | The Tidefall |
| 64269 | Furious Rake Scaraba | Furious Rake Scaraba | 139 | rare | a kind of Rake Scaraba: home | The Tidefall |

## Splendide and Bifrost

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4476 | Pinguicula | Pinguicula | 105 | regular | home | Act 4 |
| 4445 | Luciola Vespa | Luciola Vespa | 109 | regular | home | Act 4, Act 5, The Tidefall |
| 4468 | Dark Pinguicula | Dark Pinguicula | 113 | regular | home | Act 4, Act 5 |
| 4469 | Naga | Naga | 117 | regular | home | Act 5 |
| 4448 | Cornus | Cornus | 120 | regular | home | Act 5, The Tidefall |
| 4443 | Aqua Elemental | Aqua Elemental | 121 | regular | home | Act 4 |
| 4510 | Miming | Miming | 140 | regular | home | The Tidefall |
| 4594 | Petal | Petal | 141 | regular | home | Soulfall |
| 4511 | Little Fatum | Little Fatum | 142 | regular | home | The Tidefall |
| 4593 | Menblatt | Menblatt | 143 | regular | home | Soulfall |
| 4514 | Pom Spider | Pom Spider | 145 | regular | home | The Tidefall |
| 4463 | Tendrilrion | Tendrillion | 126 | rare | home | Act 5 |
| 4459 | Rata | Rata | 131 | rare | home | Act 4 |
| 4458 | Duneyrr | Duneyrr | 135 | rare | home | Act 4 |
| 63502 | Pinguicula Ringleader | Pinguicula Ringleader | 105 | rare | a kind of Pinguicula: home | Act 4 |
| 64330 | Elusive Luciola Vespa | Elusive Luciola Vespa | 109 | rare | a kind of Luciola Vespa: home | Act 5 |
| 64282 | Solid Dark Pinguicula | Solid Dark Pinguicula | 113 | rare | a kind of Dark Pinguicula: home | Act 5 |
| 63520 | Miming Ringleader | Miming Ringleader | 140 | rare | a kind of Miming: home | The Tidefall |
| 64333 | Furious Little Fatum | Furious Little Fatum | 142 | rare | a kind of Little Fatum: home | The Tidefall |
| 64318 | Elusive Menblatt | Elusive Menblatt | 143 | rare | a kind of Menblatt: home | Soulfall |

## Niflheim

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4294 | Quve | Quve | 100 | regular | home | Act 2 |
| 4193 | Lude | Lude | 101 | regular | home | Act 2, Act 3 |
| 4321 | Hylozoist | Heirozoist | 102 | regular | home | Act 2, Act 3 |
| 4181 | Disguise | Disguise | 103 | regular | home | Act 2 |
| 4278 | Gibbet | Gibbet | 105 | regular | home | Act 2, Act 3 |
| 4176 | Dullahan | Dullahan | 108 | regular | home | Act 2, Act 3 |
| 4191 | Loli Ruri | Loli Ruri | 109 | regular | home | Act 3 |
| 4214 | Bloody Murderer | Bloody Murderer | 110 | regular | home | Act 3 |
| 300242 | Ghost Cube | Ghost Cube | 213 | regular | home | The Unmade |
| 300243 | Lude Gal | Lude Gal | 213 | regular | home | The Unmade |
| 300241 | Brutal Murderer | Brutal Murderer | 214 | regular | home | The Unmade |
| 300240 | Gan Ceann | Gan Ceann | 215 | regular | home | The Unmade |
| 300246 | Grote | Grote | 253 | regular | home | The Unmade |
| 300244 | Disguiser | Disguiser | 254 | regular | home | The Unmade |
| 300245 | Blue Moon Loli Ruri | Blue Moon Loli Ruri | 255 | regular | home | The Unmade |
| 300247 | Pierrotzoist | Pierrotzoist | 255 | regular | home | The Unmade |
| 300248 | Death Witch | Death Witch | 255 | rare | home | The Unmade |
| 64329 | Furious Lude | Furious Lude | 101 | rare | a kind of Lude: home | Act 2 |
| 64389 | Elusive Disguise | Elusive Disguise | 103 | rare | a kind of Disguise: home | Act 2 |
| 64331 | Swift Loli Ruri | Swift Loli Ruri | 109 | rare | a kind of Loli Ruri: home | Act 3 |

## Guild Dungeons

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 4298 | Creamy Fear | Creamy Fear | 117 | regular | home | Act 3 |
| 4188 | Leib Olmai | Leib Olmai | 118 | regular | home | Act 1, Act 2, Act 3 |
| 4164 | Gullinbursti | Gullinbursti | 120 | regular | home | Act 3 |
| 4271 | Giant Hornet | Giant Hornet | 120 | regular | home | Act 3 |
| 4249 | Ancient Worm | Ancient Worm | 121 | regular | home | Act 3 |
| 4289 | Caterpillar | Caterpillar | 121 | regular | home | Act 3 |
| 4151 | Gajomart | Gajomart | 140 | regular | home | Soulfall |
| 4245 | Am Mut | Am Mut | 141 | regular | home | Act 1, Soulfall |
| 4301 | Killer Mantis | Killer Mantis | 141 | regular | home | Act 1, Soulfall |
| 4513 | Angra Mantis | Angra Mantis | 144 | regular | home | The Tidefall, Soulfall |
| 4290 | Cat O' Nine Tails | Cat o' Nine Tails | 79 | rare | home | Act 1, Act 3 |
| 4169 | Dark Illusion | Dark Illusion | 96 | rare | home | Act 2, Soulfall |
| 4581 | Rudo | Rudo | 135 | rare | home | Soulfall |
| 4579 | Warrior Lola | Warrior Laura | 136 | rare | home | Soulfall |
| 4575 | Armed Guard Soheon | Samurai Soheon | 137 | rare | home | Soulfall |
| 4578 | Angry Student Pyuriel | Angry Student Pyuriel | 141 | rare | home | Soulfall |
| 4574 | General Daehyon | General Daehyun | 142 | rare | home | Soulfall |
| 4580 | Dark Guardian Kades | Dark Guardian Kades | 143 | rare | home | Soulfall |
| 64336 | Solid Leib Olmai | Solid Leib Olmai | 118 | rare | a kind of Leib Olmai: home | Act 3 |
| 63509 | Giant Hornet Ringleader | Giant Hornet Ringleader | 120 | rare | a kind of Giant Hornet: home | Act 3 |
| 64406 | Furious Caterpillar | Furious Caterpillar | 121 | rare | a kind of Caterpillar: home | Act 3 |
| 64423 | Swift Angra Mantis | Swift Angra Mantis | 144 | rare | a kind of Angra Mantis: home | Soulfall |
| 64364 | Swift Dark Shadow | Swift Dark Shadow | 147 | rare | a kind of Dark Shadow: home | Soulfall |
| 64365 | Solid Dark Shadow | Solid Dark Shadow | 147 | rare | a kind of Dark Shadow: home | Soulfall |

## Rudus

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 27306 | Bellare | Heart Hunter Bellare | 120 | regular | home | Emberfall |
| 27308 | Sanare | Heart Hunter Sanare | 120 | regular | home | Emberfall |
| 27312 | Dolor | Dolor | 122 | regular | home | Emberfall |
| 27314 | Venenum | Venenum | 123 | regular | home | Emberfall |
| 27316 | Twin Caput | Twin Caput | 125 | regular | home | Emberfall |
| 27310 | Plaga | Plaga | 164 | regular | home | Skyfall |
| 27307 | Greater Bellare | High Hunter Bellare | 165 | regular | home | Skyfall |
| 27309 | Greater Sanare | High Hunter Sanare | 168 | regular | home | Skyfall |
| 27313 | Mutant Dolor | Mutant Dolor | 173 | regular | home | Skyfall |
| 27317 | Mutant Twin Caput | Mutant Twin Caput | 175 | regular | home | Skyfall |
| 27315 | Mutant Venenum | Mutant Venenum | 176 | regular | home | Skyfall |
| 27311 | Mutant Plaga | Mutant Plaga | 178 | regular | home | Skyfall |
| 300249 | Giant Caput | Giant Caput | 213 | regular | home | The Unmade |
| 300253 | Venedi | Venedi | 213 | regular | home | The Unmade |
| 300250 | Dolorian | Dolorian | 214 | regular | home | The Unmade |
| 300252 | Deadre | Deadre | 214 | regular | home | The Unmade |
| 300251 | Plagarion | Plagarion | 215 | regular | home | The Unmade |
| 27319 | R48-85-BESTIA | R48-85-Bestia | 174 | rare | home | Skyfall |
| 300281 | R001-Bestia | R001-Bestia | 215 | rare | home | The Unmade |

## Varmundt's Mansion

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 27149 | Heart Hunter | Heart Hunter Skirmisher | 130 | regular | home | Skyfall, Soulfall |
| 300121 | Boiling Marc | Boiled Water Marc | 137 | regular | home | The Tidefall |
| 300119 | Boiling Swordfish | Boiled Water Swordfish | 138 | regular | home | The Tidefall |
| 300120 | Boiling Piranha | Boiled Water Piranha | 138 | regular | home | The Tidefall |
| 300118 | Boiling Phen | Boiled Water Phen | 139 | regular | home | The Tidefall |
| 300101 | Broken Cleaner | Broken Cleaner | 143 | regular | home | The Tidefall |
| 300106 | Red Pitaya | Red Pitaya | 162 | regular | home | Skyfall |
| 300122 | Yellow Pitaya | Yellow Pitaya | 164 | regular | home | Skyfall |
| 300123 | Purple Pitaya | Violet Pitaya | 165 | regular | home | Skyfall |
| 300124 | Blue Pitaya | Blue Pitaya | 165 | regular | home | Skyfall |
| 300125 | Green Pitaya | Green Pitaya | 166 | regular | home | Skyfall |
| 300077 | Broken Omega Cleaner | Broken Cleaning Robot Ω | 175 | regular | home | Skyfall |
| 300076 | Broken Beta Guards | Broken Beta Guards | 186 | regular | home | Skyfall |
| 300104 | Bookworm | Bookworm | 141 | rare | home | The Tidefall |
| 300105 | Roaming Spellbook | Roaming Spellbook | 144 | rare | home | The Tidefall |
| 300107 | Boss Pitaya | Boss Meow | 168 | rare | home | Skyfall |

## Varmundt's Power Plant

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 300109 | Sewage Cramp | Sewage Cramp | 140 | regular | home | Soulfall |
| 300110 | Sewage Waterfall | Sewage Waterfall | 141 | regular | home | Soulfall |
| 300108 | Sewage Venenum | Sewage Venenum | 142 | regular | home | Soulfall |
| 300111 | Elite Bellare | Elite Bellare | 143 | regular | home | Soulfall |
| 300113 | Released Spell | Released Spell | 144 | regular | home | Soulfall |
| 300112 | Spell Addicted Dolor | Spell Addicted Dolor | 145 | regular | home | Soulfall |
| 300114 | Spell Addicted Plaga | Spell Addicted Plaga | 192 | regular | home | The Forge's Heart |
| 300116 | Powerful Spell | Powerful Spell | 193 | regular | home | The Forge's Heart |
| 300117 | Sharp Spell | Sharp Spell | 193 | regular | home | The Forge's Heart |
| 300115 | Spell Addicted Sanare | Spell Addicted Sanare | 194 | regular | home | The Forge's Heart |

## Verus

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 27018 | GC109 | Machine Component | 149 | regular | home | Soulfall |
| 27014 | Green Cenere | Green Cenere | 150 | regular | home | Soulfall |
| 27019 | DR815 | Machine Component | 153 | regular | home | Soulfall |
| 27017 | Scrap Robots | Can Robot | 155 | regular | home | Soulfall |
| 27015 | Repair Robot Turbo | Repair Robot Turbo | 158 | regular | home | Skyfall, Soulfall |
| 27016 | Exploration Rover Turbo | Explorer Robot Turbo | 171 | regular | home | Skyfall, Soulfall |

## Outlaws and Jailers

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 27178 | Gaster | Gaster | 141 | regular | home | The Tidefall |
| 4638 | Watcher | Watcher | 145 | regular | home | Soulfall |
| 4639 | Taffy | Taffy | 145 | regular | home | Soulfall |
| 27173 | Elite Shotgun Buffalo Bandit | Elite Buffalo Bandit | 148 | regular | home | The Tidefall |
| 27174 | Elite Revolver Buffalo Bandit | Elite Buffalo Bandit | 151 | regular | home | The Tidefall |
| 27175 | Elite Scimitar Buffalo Bandit | Elite Buffalo Bandit | 152 | regular | home | The Tidefall |
| 27180 | Mechaspider | Spider Chariot | 158 | rare | home | The Tidefall |

## Gray Wolf Forest and Oz

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 300213 | Spark | Spark | 181 | regular | home | The Unmade |
| 300215 | Volcaring | Volcaring | 185 | regular | home | The Unmade |
| 300218 | Ashhopper | Ashhopper | 185 | regular | home | The Forge's Heart |
| 300221 | Tumblering | Tumblering | 185 | regular | home | The Forge's Heart |
| 300222 | Firewind Kite | Firewind Kite | 188 | regular | home | The Forge's Heart |
| 300216 | Lava Toad | Lava Toad | 211 | regular | home | The Unmade |
| 300214 | Hot Molar | Hot Molar | 212 | regular | home | The Unmade |
| 300217 | Burning Fang | Burning Fang | 212 | rare | home | The Unmade |

## Forgotten Time Zone

| ID | Card | Monster | Level | Part | Placed by | Rifts |
|---|---|---|---|---|---|---|
| 63577 | Red Flame Spirit | L Red Flame Spirit | 262 | regular | home | The Unmade |
| 63578 | Hot Water Spirit | L Hot Water Spirit | 262 | regular | home | The Unmade |
| 63579 | Cold Water Spirit | L Cold Water Spirit | 262 | regular | home | The Unmade |
| 63580 | Blue Flame Spirit | L Blue Flame Spirit | 262 | regular | home | The Unmade |
| 63581 | Strong Wind Spirit | L Strong Wind Spirit | 262 | regular | home | The Unmade |
| 63582 | Blue Earth Spirit | L Blue Earth Spirit | 262 | regular | home | The Unmade |
| 63583 | Solid Earth Spirit | L Solid Earth Spirit | 262 | regular | home | The Unmade |
| 63584 | Dry Wind Spirit | L Dry Wind Spirit | 262 | regular | home | The Unmade |
