# The class audit of the uniques and set pieces

Which classes each unique and set piece fits, checked on 2026-12-26 for #293, with every change it made. The rule it
follows is in PROGRESSION.md, deploy/uniques/audit.py applies it, and the site's Wiki lists the synergies.

## Summary

- **Audited:** 798 uniques and set pieces.
- **Opened:** 351 of them, to 28 classes, 2443 new item and class combinations in all.
- **Why:** 2148 combinations need no class skill, 270 use a skill another item grants, and 25 use one the class learns.
- **New uniques:** 12, five that grant a skill and seven that strengthen one.
- **Fixes:** four, listed below.
- **Synergies:** 106 pairs of an item that grants a skill (an enabler) and one that strengthens it (a payoff).
- **Taken away from a class:** nothing.

## Waiting for approval

- **Closing the Headsman's Axe (61007) to Thief:** the client has no picture of a Thief with an axe, so the weapon can't be
  seen in their hand, and the only axes official RO gives Thieves are the Deflation Axe and the Mine Worker's Pickaxe.
  Swordman and Merchant classes, Novice, Super Novice and Assassin would keep it.

These are also open to classes that can't show or use them. The audit recommends leaving them open:

- **Knuckles, for Priests** (Snapjaw Knuckles, Borer Fist, Centipede Knuckles, Ghoul's Talons, Ramhorn Knuckles) and **books, for Star Gladiators** (Tome of Quakes, Chorister's Hymnbook, Daybreak Codex, Supernova Almanac, New Moon's Ledger): official RO gives both classes these weapons, and they work. Only the picture is missing.
- **Shields, for gun classes** (Sentinel's Guard, Drowned Tyrant's Shell, Tuskhide Guard, Sunscale Guard, Rolled-Shell Guard, Ashscale Guard, Marit's Handbell, Webbed Bark Guard, Clamshell Guard, Gibbet-Wood Guard, Borrowed Aegis, Silver Cloche, Stitchbeak's Thimble): guns take both hands, so they can't use a shield and a gun together, but leaving these open does no harm.

## Fixes

| Item | Change | Before | After | Reason |
| --- | --- | --- | --- | --- |
| Hoardscale Mail (61476) | Classes | Only reborn classes | Every class but Novice | It needs no class skill. The limit came from the item it was built from, which is for reborn classes |
| Shadowwing Mantle (61478) | Classes | Only reborn classes | Every class but Novice | It needs no class skill. The limit came from the item it was built from, which is for reborn classes |
| The descriptions of 102 other items | Jobs line | Could name classes that can't wear the item, or leave out some that can | Names exactly the classes that can wear it | Seven axes said "Thief classes", for example, but Assassins are the only Thief class that can wear them |
| Increase AGI from an item | Server code | Could be cast on other players | Works on the wearer only | An enabler's buff is for its own build, and it would replace a Priest's in a party |

## New uniques

| Unique | What it does | Drops from | Fits | Pairs |
| --- | --- | --- | --- | --- |
| Hymnal Locket (61725) | Enables Heal Lv 3; Heal costs 25% less SP; VIT +5~10; Max SP +35~70; SP recovery +20~40%; VIT +2 | Shrineback in Mirefen, 1.4% | All except Novice | 17 |
| Ledger of Coin (61726) | Enables Mammonite Lv 5; Attacks have an 8% chance to Stun the target; Zeny Find +50~100%; STR +5~10; LUK +5~10 | The Hoarder in Mossgate Gardens, 1.4% | All | 3 |
| Viper's Tooth Charm (61727) | Enables Envenom Lv 5; Attacks have an 8% chance to Poison the target; AGI +5~10; ATK +15~30; FLEE +10~20 | Rimecoil in Adderstone Gulch, 1.5% | All | 2 |
| Pilgrim's Sandals (61728) | Enables Increase AGI Lv 3, on yourself only; Movement speed +3%; AGI +5~10; VIT +5~10; Natural HP recovery +20~40% | Giant Dragonfly in Moonlit Hollows F1, 1.5% | All | 2 |
| Shoulder of the Storm (61729) | Enables Magnum Break Lv 5; Damage taken from Fire attacks -5%; STR +5~10; Max HP +150~300; ATK +15~30 | Poacher Chief in Wolfrun Hills, 2.0% | All except Novice | 2 |
| Kindling Gauntlet (61730) | Fire Bolt damage +30%; Fire Bolt has a 15% chance to strike again; MATK +4~8%; INT +5~10; Max SP +35~70; DEX +2 | The Hangman in Hangman's Grove, 1.5% | All except Novice | 3 |
| Spark Ring (61731) | Lightning Bolt and Cold Bolt damage +20%; Lightning Bolt and Cold Bolt each have a 15% chance to call down the other; Cast time -6~10%; INT +5~10; MATK +15~30; STR +2 | Rook in Fallowfield Farms, 1.4% | All except Novice | 2 |
| Mender's Bracer (61732) | Heal heals 15% more; Heal can be cast again 20% sooner; INT +5~10; VIT +5~10; MDEF +4~7; DEX +2 | Old Tusker in Greenwood Road, 1.4% | All except Novice | 4 |
| Toll-Taker's Clasp (61733) | Mammonite and Envenom damage +40%; Envenom has a 30% chance to also strike with Mammonite; STR +7~14; LUK +7~14; HIT +15~30; Max SP +10 | Jackal Lord in Embalmer's Crypt, 2.0% | All except Novice | 3 |
| Brimstone Treads (61734) | Magnum Break and Envenom damage +40%; Magnum Break has a 30% chance to Poison each target; Envenom has a 25% chance to set off Magnum Break; VIT +7~14; Max HP +300~600; FLEE +15~30 | Canyon Chimera in Chittering Canyon, 1.5% | All except Novice | 5 |
| Crucible Cap (61735) | Magnum Break and Mammonite damage +40%; Mammonite has a 25% chance to set off Magnum Break; STR +9~18; ATK +40~80; Max HP +550~1100 | Tempest Drake in Windswept Wastes, 3.0% | All except Novice | 4 |
| Courier's Whistle (61736) | Casting Increase AGI also gives ASPD +10% and FLEE +20 for 2 minutes; AGI +5; AGI +7~14; ASPD +6~9%; FLEE +15~30; Max SP +10 | Spirewing in Whistling Spires, 1.5% | All except Novice | 1 |

The items that grant Mammonite, Envenom, Magnum Break and Increase AGI had only two uniques to pair with, Coinsplitter
and Benediction Bell, so the last four are payoffs for them that the request didn't list. The request also asks that each
new enabler pair with two uniques there were already. Only the Hymnal Locket does; the others reach two with the new
payoffs.

A set's full bonus counts as an enabler, but not as a payoff. That leaves out one pair: the full Sharpshooter's Kit
strengthens Double Strafe, which the Echo Bow grants.

## What each class gained

**Opened** counts the audited items each class can wear now but couldn't before. **Through a synergy** counts the items
that help a skill the class only gets from other gear.

| Class | Opened | Through a synergy |
| --- | --- | --- |
| Super Novice | 327 | 4 |
| Swordman | 42 | 30 |
| Knight | 33 | 30 |
| Crusader | 30 | 16 |
| Mage | 102 | 22 |
| Wizard | 102 | 22 |
| Sage | 104 | 24 |
| Archer | 91 | 23 |
| Hunter | 91 | 23 |
| Bard and Dancer | 77 | 23 |
| Acolyte | 87 | 17 |
| Priest | 87 | 18 |
| Monk | 86 | 17 |
| Merchant | 48 | 27 |
| Blacksmith | 47 | 26 |
| Alchemist | 48 | 27 |
| Thief | 52 | 24 |
| Assassin | 51 | 23 |
| Rogue | 52 | 24 |
| Taekwon | 78 | 24 |
| Star Gladiator | 77 | 24 |
| Soul Linker | 112 | 32 |
| Gunslinger | 72 | 22 |
| Rebellion | 77 | 22 |
| Ninja | 115 | 24 |
| Kagerou and Oboro | 123 | 24 |
| Summoner | 116 | 24 |
| Spirit Handler | 116 | 24 |

## How many each class can wear, by tier

The number in parentheses is how many of them help a skill the class learns or can get from other gear. The rest help
any build.

| Class | Tier 1 | Tier 2 | Tier 3 | Tier 4 | Tier 5 | Tier 6 | Tier 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Super Novice | 112 (12) | 82 (17) | 89 (5) | 217 (9) | 30 (3) | 12 (2) | 7 (1) |
| Swordman | 105 (7) | 73 (8) | 88 (3) | 224 (9) | 27 (3) | 10 (0) | 6 (0) |
| Knight | 105 (7) | 77 (12) | 90 (5) | 228 (13) | 30 (6) | 12 (2) | 7 (1) |
| Crusader | 105 (7) | 75 (8) | 89 (4) | 228 (9) | 31 (4) | 12 (2) | 7 (1) |
| Mage | 102 (9) | 68 (10) | 85 (4) | 190 (10) | 27 (3) | 10 (0) | 6 (0) |
| Wizard | 102 (9) | 72 (14) | 85 (4) | 194 (14) | 30 (6) | 12 (2) | 7 (1) |
| Sage | 102 (9) | 73 (14) | 86 (5) | 194 (13) | 30 (6) | 12 (2) | 7 (1) |
| Archer | 99 (7) | 66 (7) | 86 (4) | 188 (7) | 27 (3) | 10 (0) | 6 (0) |
| Hunter | 99 (7) | 68 (9) | 86 (4) | 191 (10) | 30 (6) | 12 (2) | 7 (1) |
| Bard and Dancer | 99 (7) | 68 (8) | 86 (4) | 195 (12) | 33 (9) | 14 (4) | 8 (2) |
| Acolyte | 96 (10) | 68 (8) | 84 (4) | 192 (6) | 27 (0) | 10 (0) | 6 (0) |
| Priest | 96 (10) | 73 (12) | 86 (4) | 199 (9) | 30 (3) | 12 (2) | 7 (1) |
| Monk | 97 (11) | 71 (11) | 86 (4) | 200 (11) | 30 (3) | 12 (2) | 7 (1) |
| Merchant | 104 (7) | 70 (8) | 85 (3) | 206 (9) | 27 (3) | 10 (0) | 6 (0) |
| Blacksmith | 104 (7) | 70 (8) | 85 (3) | 206 (9) | 30 (6) | 12 (2) | 7 (1) |
| Alchemist | 105 (8) | 72 (9) | 86 (3) | 208 (11) | 30 (6) | 12 (2) | 7 (1) |
| Thief | 100 (5) | 68 (7) | 87 (3) | 195 (6) | 27 (3) | 10 (0) | 6 (0) |
| Assassin | 99 (5) | 70 (10) | 85 (3) | 202 (8) | 30 (6) | 12 (2) | 7 (1) |
| Rogue | 100 (6) | 70 (9) | 88 (4) | 198 (9) | 30 (6) | 12 (2) | 7 (1) |
| Taekwon | 86 (7) | 60 (7) | 80 (3) | 169 (6) | 27 (3) | 10 (0) | 6 (0) |
| Star Gladiator | 86 (7) | 61 (7) | 81 (4) | 170 (6) | 30 (6) | 12 (2) | 7 (1) |
| Soul Linker | 100 (8) | 67 (9) | 86 (5) | 190 (10) | 30 (6) | 12 (2) | 7 (1) |
| Gunslinger | 81 (4) | 62 (10) | 76 (4) | 157 (6) | 28 (5) | 10 (0) | 6 (0) |
| Rebellion | 81 (4) | 62 (10) | 76 (4) | 157 (6) | 29 (6) | 12 (2) | 7 (1) |
| Ninja | 95 (5) | 66 (10) | 83 (4) | 177 (6) | 28 (4) | 10 (0) | 6 (0) |
| Kagerou and Oboro | 95 (5) | 66 (10) | 83 (4) | 177 (6) | 30 (6) | 14 (4) | 8 (2) |
| Summoner | 85 (5) | 60 (7) | 80 (3) | 169 (6) | 30 (6) | 12 (2) | 7 (1) |
| Spirit Handler | 85 (5) | 60 (7) | 80 (3) | 169 (6) | 30 (6) | 12 (2) | 7 (1) |

## Rejected

These failed a test or a judgment call, so they don't need another look unless something changes.

| Item | Kept closed to | Reason |
| --- | --- | --- |
| Forager's Harness (61501) | Every other class | Only an Alchemist has a homunculus |
| Bondkeeper's Locket (61502) | Every other class | Only an Alchemist has a homunculus |
| Understudy's Knife (61560) | Every other class | One of the Super Novice's own endgame uniques; the other classes have their own for these skills |
| Spendthrift's Cap (61561) | Every other class | One of the Super Novice's own endgame uniques; the other classes have their own for these skills |
| Unlikely Vow (61562) | Every other class | One of the Super Novice's own endgame uniques; the other classes have their own for these skills |
| Jack-of-All Charm (61605) | Every other class | One of the Super Novice's own endgame uniques; the other classes have their own for these skills |
| Honest Stick (61649) | Every other class | One of the Super Novice's own endgame uniques; the other classes have their own for these skills |
| Axes | Thief | No picture of one |
| Axes | Rogue | There is a picture, but the only axes official RO gives them are the Deflation Axe and the Mine Worker's Pickaxe, and none of their skills work with one |
| Daggers | Rebellion | The client only has pictures of gun classes with guns |
| Books | Star Gladiator | No picture of one. The five already open to them stay open |
| Knuckles | Priest | No picture of one. The five already open to them stay open |
| Weapons | Summoner classes | Official RO gives them only foxtails, which are already open to them |
| Shields, and gear for a skill only a shield card grants | Gunslinger classes | Guns take both hands, so a shield would never be of use |
| Staves | Everyone but the Mage and Acolyte classes, Super Novice and Soul Linker | No picture of them with one |
| Uniques for a skill nothing grants | Classes that don't learn it | They would do nothing for them |
| Everything | Novice | A first class is only 10 job levels away, and the Novice's own items already fit it |

## Every item opened

The items opened, with who could wear them before and who can now. The pair is what grants the skill, for an item that
needs one, or, for an enabler, how many items it pairs with.

| Item | Before | After | Reason | Pair |
| --- | --- | --- | --- | --- |
| Emberfang (61005) | Swordman, Mage, Archer, Merchant and Thief classes, Novice, Super Novice, Soul Linker and Ninja | Swordman, Mage, Archer, Merchant, Thief and Ninja classes, Novice, Super Novice and Soul Linker | shared: nothing in it needs a class skill | enabler for 2 items |
| Twinspark Rod (61006) | Mage classes and Super Novice | Mage and Acolyte classes, Super Novice and Soul Linker | granted: Fire Bolt from Smoldering Pipe | Smoldering Pipe |
| Grandmother's Paring Knife (61009) | Swordman, Mage, Archer, Merchant and Thief classes, Novice, Super Novice, Soul Linker and Ninja | Swordman, Mage, Archer, Merchant, Thief and Ninja classes, Novice, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Cutthroat's Cutter (61015) | Swordman, Mage, Archer, Merchant and Thief classes, Novice, Super Novice, Soul Linker and Ninja | Swordman, Mage, Archer, Merchant, Thief and Ninja classes, Novice, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Pilgrim's Muffler (61017) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | enabler for 17 items |
| Shoes of the Long Road (61018) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Mirror Buckler (61020) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | enabler for 2 items |
| Mugger's Gauche (61021) | Swordman, Mage, Archer, Merchant and Thief classes, Novice, Super Novice, Soul Linker and Ninja | Swordman, Mage, Archer, Merchant, Thief and Ninja classes, Novice, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Light Fingers Glove (61024) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Bloodthirst Band (61025) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Rosary of Mercy (61026) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Squeaky Brooch (61027) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Smoldering Pipe (61031) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | enabler for 11 items |
| Stormcaller (61033) | Mage classes | Mage and Acolyte classes, Super Novice and Soul Linker | granted: Cold Bolt from Smoldering Pipe (Acolyte classes and Soul Linker); native: learns Cold Bolt (Super Novice) | Smoldering Pipe |
| Prismatic Codex (61034) | Sage | Sage and Priest | granted: Cold Bolt from Smoldering Pipe | Smoldering Pipe |
| Bulwark of Dawn (61038) | Crusader | Super Novice and Crusader | native: learns Shield Boomerang | - |
| Censer of the Faithful (61039) | Swordman, Acolyte and Merchant classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Coinsplitter (61042) | Merchant classes | Swordman and Merchant classes | granted: Mammonite from Ledger of Coin | Ledger of Coin |
| Dented Helm (61043) | Swordman classes | All except Novice | shared: nothing in it needs a class skill | - |
| Veilpiercer (61046) | Rogue | Super Novice and Rogue | native: learns Back Stab | - |
| Last Survivor's Rod (61050) | Mage and Acolyte classes and Soul Linker | Mage and Acolyte classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Gospel of Embers (61051) | Priest | Sage and Priest | granted: Holy Light from Mirror Buckler | Hymnal Locket, Mirror Buckler, Pilgrim's Muffler, Vitata Card |
| Forgefather's Axe (61053) | Merchant classes | Swordman and Merchant classes | granted: Cart Revolution from Packmule's Clip | Packmule's Clip |
| Ironbound Mail (61054) | Swordman, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Robe of the Pilgrim Saint (61055) | Acolyte and Merchant classes | All except Novice | shared: nothing in it needs a class skill | - |
| Shadowstitched Garb (61056) | Thief classes and Ninja | All except Novice | shared: nothing in it needs a class skill | - |
| Windrunner Tights (61057) | Archer classes | All except Novice | shared: nothing in it needs a class skill | - |
| Thornward Sallet (61058) | Swordman, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Aegis of Echoes (61059) | Swordman classes and Star Gladiator | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Rootbound Greaves (61060) | Knight and Crusader | All except Novice | shared: nothing in it needs a class skill | - |
| Mantle of Ash (61062) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Gravedigger's Chain (61063) | Swordman, Acolyte and Merchant classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Ironwood Staff (61066) | Mage and Acolyte classes and Soul Linker | Mage and Acolyte classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Cowl of the Silent Order (61074) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Boots of the Hundred Steps (61075) | Swordman, Archer, Merchant and Thief classes, Taekwon, Star Gladiator and Gunslinger | All except Novice | shared: nothing in it needs a class skill | - |
| Mitre of Absolution (61076) | Acolyte classes | All except Novice | granted: Heal from Pilgrim's Muffler (Mage classes, Archer classes, Merchant classes, Thief classes, Taekwon classes, Gunslinger classes, Ninja classes, Summoner classes, Swordman and Knight); native: learns Heal (Super Novice and Crusader) | Hymnal Locket, Light Epsilon, Pilgrim's Muffler, Vitata Card |
| Warlord's Ring (61077) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Starlight Pendant (61078) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Exile's Plate (61079) | Swordman classes | All except Novice | shared: nothing in it needs a class skill | - |
| Stormstep Wraps (61080) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Shatterfrost (61084) | Swordman, Merchant and Thief classes | Swordman, Merchant and Thief classes and Super Novice | shared: nothing in it needs a class skill | - |
| Deadeye's Revolver (61085) | Gunslinger | Gunslinger classes | native: learns Tracking | - |
| Kasumi's Tanto (61086) | Ninja | Swordman, Mage, Archer, Merchant, Thief and Ninja classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Anvilheart (61091) | Swordman, Acolyte and Merchant classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | enabler for 1 item |
| Thunderhead Crown (61092) | Mage and Acolyte classes and Soul Linker | All except Novice | shared: nothing in it needs a class skill | - |
| Ghostweave Mantle (61094) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Kingslayer (61095) | Knight and Crusader | Swordman classes | shared: nothing in it needs a class skill | - |
| Stormwhisper Charm (61100) | Mage classes and Super Novice | All except Novice | granted: Fire Bolt from Emberfang (Swordman classes, Archer classes, Merchant classes, Thief classes, Ninja classes and Soul Linker); granted: Cold Bolt from Smoldering Pipe (Acolyte classes, Gunslinger classes, Summoner classes, Taekwon and Star Gladiator) | Emberfang, Fireblend, Ice Falchion, Smoldering Pipe |
| Eye of the Storm (61105) | Mage classes | Mage classes and Super Novice | native: learns Thunderstorm | - |
| Gorgon's Earring (61106) | Mage classes | All except Gunslinger classes and Novice | granted: Stone Curse from Seeker Card (Swordman classes, Archer classes, Acolyte classes, Merchant classes, Thief classes, Taekwon classes, Ninja classes and Summoner classes); native: learns Stone Curse (Super Novice) | Seeker Card |
| Falconer's Focus (61109) | Archer classes | All except Novice | granted: Improve Concentration from Ulle's Cap (Swordman classes, Mage classes, Acolyte classes, Merchant classes, Thief classes, Taekwon classes, Gunslinger classes, Ninja classes and Summoner classes); native: learns Improve Concentration (Super Novice) | Ulle's Cap |
| Benediction Bell (61110) | Acolyte classes and Super Novice | Swordman, Acolyte and Merchant classes and Super Novice | granted: Increase AGI from Pilgrim's Sandals | Pilgrim's Sandals |
| Seraph's Vestment (61111) | Acolyte classes | Acolyte classes and Super Novice | native: learns Angelus | - |
| Crucible Rosary (61113) | Acolyte classes | All except Gunslinger classes and Novice | granted: Holy Light from Mirror Buckler (Swordman classes, Mage classes, Archer classes, Merchant classes, Thief classes, Taekwon classes, Ninja classes and Summoner classes); native: learns Signum Crucis (Super Novice) | Mirror Buckler |
| Kindler Wand (61119) | Wizard | Super Novice and Wizard | native: learns Fire Pillar | - |
| Tidecaller's Staff (61121) | Mage classes | Mage and Acolyte classes, Super Novice and Soul Linker | granted: Cold Bolt from Smoldering Pipe (Acolyte classes and Soul Linker); native: learns Cold Bolt (Super Novice) | Smoldering Pipe |
| Rimeward Hood (61122) | Wizard | Super Novice and Wizard | native: learns Ice Wall | - |
| Winterheart Amulet (61123) | Wizard | Super Novice and Wizard | native: learns Frost Nova | - |
| Phantom Quiver (61125) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Font Mace (61128) | Priest | Super Novice and Priest | native: learns Aspersio | - |
| Smithlord's Apron (61129) | Blacksmith | Swordman, Acolyte and Merchant classes and Super Novice | granted: Adrenaline Rush from Anvilheart | Anvilheart |
| Orbcaster's Ring (61136) | Monk | Super Novice and Monk | native: learns Summon Spirit Sphere | - |
| Exorcist's Staff (61143) | Priest | Mage and Acolyte classes, Super Novice and Soul Linker | granted: Turn Undead from Gravewarden's Vigil | Gravewarden's Vigil |
| Veil of the Unseen (61144) | Assassin | All except Novice | granted: Cloaking from Nightstalker's Garb | Frilldora Card, Nightstalker's Garb |
| Juggernaut's Axe (61152) | Merchant classes | Swordman and Merchant classes | granted: Cart Revolution from Packmule's Clip | Packmule's Clip |
| Twinsoul Codex (61156) | Sage | Sage and Priest | granted: Cold Bolt from Smoldering Pipe | Smoldering Pipe |
| Garb of Stolen Things (61160) | Rogue | Super Novice and Rogue | native: learns Back Stab | - |
| Stormstep Boots (61161) | Taekwon and Star Gladiator | Taekwon classes | native: learns Flying Kick | - |
| Riposte Sash (61162) | Taekwon classes | All except Novice | shared: nothing in it needs a class skill | - |
| Embalmer's Wrappings (61173) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hive Regent's Carapace (61174) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Sun King's Crown (61175) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Ulle's Cap (61176) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | enabler for 1 item |
| Rotheart's Bark (61179) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Saltbones' Cutlass (61181) | Swordman, Merchant and Thief classes | Swordman, Merchant and Thief classes and Super Novice | shared: nothing in it needs a class skill | - |
| Headless Rider's Mantle (61183) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Ash Bishop's Crozier (61184) | Mage and Acolyte classes and Soul Linker | Mage and Acolyte classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Emberlord's Heart (61185) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Stormwing's Plume (61187) | Archer classes | All except Novice | shared: nothing in it needs a class skill | - |
| Rimefang's Pelt (61188) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Elder Wyrm's Scale (61189) | Swordman classes | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Valkyrie Queen's Brand (61190) | Knight and Crusader | Swordman classes | shared: nothing in it needs a class skill | - |
| Horseman's Lantern (61209) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hollow King's Crown (61210) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Gravedigger's Spade (61211) | Swordman, Acolyte and Merchant classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Weeping Veil (61212) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Ghost Wolf Treads (61214) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Ghostweave Hood (61216) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Bark Buckler (61217) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Hollow Mantle (61219) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Lucky Hare's Foot (61223) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Matron's Silk Shawl (61225) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hollow Pearl (61229) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Bloodwing Cloak (61230) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Glowsilk Robe (61231) | Swordman, Mage, Acolyte and Merchant classes and Soul Linker | All except Novice | shared: nothing in it needs a class skill | - |
| Delver's Helm (61233) | Swordman, Archer, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Carrion Treads (61234) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Amber Charm (61235) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Brood Queen's Carapace (61237) | Swordman, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Waymarker Buckler (61238) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Updraft Mantle (61239) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Greyback Hide (61241) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Icicle Shiv (61242) | Swordman, Mage, Archer, Merchant, Thief and Ninja classes and Soul Linker | Swordman, Mage, Archer, Merchant, Thief and Ninja classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Yetiwool Coat (61243) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Fireside Shawl (61244) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Sleighrunner Boots (61245) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Tomb Seal (61248) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Puppeteer's Strings (61249) | Mage classes | Mage classes and Super Novice | native: learns Soul Strike | - |
| Foxfur Wrap (61250) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Moon Hermit's Staff (61252) | Mage and Acolyte classes and Soul Linker | Mage and Acolyte classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Warden's Shroud (61253) | Acolyte and Merchant classes | All except Novice | shared: nothing in it needs a class skill | - |
| Dunewalker Wraps (61254) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Sunback's Mane (61257) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Wyrmscale Mail (61259) | Swordman, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Myrrh-Soaked Biretta (61260) | Acolyte classes | All except Novice | shared: nothing in it needs a class skill | - |
| Jackal-Hide Boots (61261) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Coiled Asp Necklace (61262) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Sun Priest's Wand (61263) | Mage and Acolyte classes and Soul Linker | Mage and Acolyte classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Jackal Lord's Morning Star (61264) | Swordman, Acolyte and Merchant classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Gravecloth Coat (61266) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Shellback Buckler (61267) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Hornet-Wing Muffler (61268) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Strider's Shoes (61269) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Matriarch's Carapace Ring (61271) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Cricket-Song Circlet (61272) | Mage and Acolyte classes and Soul Linker | All except Novice | shared: nothing in it needs a class skill | - |
| Chimera-Mane Manteau (61273) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Thief's Chitin Damascus (61277) | Swordman, Mage, Archer, Merchant, Thief and Ninja classes and Soul Linker | Swordman, Mage, Archer, Merchant, Thief and Ninja classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Crimson Moth's Robe (61279) | Swordman, Mage, Acolyte and Merchant classes and Soul Linker | All except Novice | shared: nothing in it needs a class skill | - |
| Viperskin Boots (61281) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Gale Hound Collar (61282) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Skyscale Muffler (61284) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Galefang Ring (61285) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Tempest Scale Coat (61286) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Gale Serpent's Crown (61287) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Crabshell Buckler (61289) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Mirage Earring (61290) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Gravebone Gloves (61295) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Obelisk Brooch (61297) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Charger's Horseshoes (61298) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Champion's Flamberge (61299) | Knight and Crusader | Swordman, Merchant and Thief classes and Super Novice | shared: nothing in it needs a class skill | - |
| Pharaoh's Diadem (61301) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hound-Hide Boots (61303) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Djinn's Earring (61304) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Salamander Muffler (61306) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Sentinel's Gilded Mail (61309) | Swordman, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Royal Funeral Beads (61310) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Vinescale Boots (61312) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Carapace Buckler (61315) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Shrieking Root Necklace (61317) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Bramblehide Manteau (61318) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Nymph's Moldering Robe (61321) | Swordman, Mage, Acolyte and Merchant classes and Soul Linker | All except Novice | shared: nothing in it needs a class skill | - |
| Digger's Work Gloves (61322) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Viperfang Gladius (61329) | Swordman, Mage, Archer, Merchant, Thief and Ninja classes and Soul Linker | Swordman, Mage, Archer, Merchant, Thief and Ninja classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Vinebound Morning Star (61330) | Swordman, Acolyte and Merchant classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Mudback Hide Coat (61331) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Weaver's Silk Muffler (61335) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Lichenback Shell Mail (61338) | Swordman, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Grottoweave Boots (61340) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Sporecloud Wand (61345) | Mage and Acolyte classes and Soul Linker | Mage and Acolyte classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Pitcher-Vine Robe (61346) | Swordman, Mage, Acolyte and Merchant classes and Soul Linker | All except Novice | shared: nothing in it needs a class skill | - |
| Warden's Temple Helm (61347) | Swordman classes | All except Novice | shared: nothing in it needs a class skill | - |
| Bedrock Bracer (61349) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Colossus Moss Shield (61350) | Swordman classes | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Statue-Eye Brooch (61352) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Barnacle Buckler (61358) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Gull-Feather Cap (61360) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Beacon-Keeper's Rod (61361) | Mage classes and Super Novice | Mage and Acolyte classes, Super Novice and Soul Linker | granted: Fire Bolt from Smoldering Pipe | Smoldering Pipe |
| Otterskin Muffler (61364) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Mine-Plate Boots (61366) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Drowned Smuggler's Saber (61368) | Swordman, Merchant and Thief classes | Swordman, Merchant and Thief classes and Super Novice | shared: nothing in it needs a class skill | - |
| Hymnless Censer (61370) | Swordman, Acolyte and Merchant classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Toadstone Ring (61372) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Whelp-Pelt Manteau (61373) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Oathbreaker's Claymore (61375) | Knight and Crusader | Swordman classes | shared: nothing in it needs a class skill | - |
| Bell-Bound Rosary (61377) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Ossuary Sabatons (61378) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Abyssal Stole (61379) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Belfry Clapper (61381) | Acolyte classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Font-Stone Buckler (61382) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Coral-Grown Plate (61384) | Swordman classes | All except Novice | shared: nothing in it needs a class skill | - |
| Undertow Rod (61386) | Mage classes and Super Novice | Mage and Acolyte classes, Super Novice and Soul Linker | granted: Cold Bolt from Smoldering Pipe | Smoldering Pipe |
| Grave Robber's Gloves (61388) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hanged Man's Shoes (61389) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Wickstaff (61390) | Mage classes | Mage and Acolyte classes, Super Novice and Soul Linker | granted: Fire Bolt from Smoldering Pipe (Acolyte classes and Soul Linker); native: learns Fire Bolt (Super Novice) | Smoldering Pipe |
| Shroud of the Hanged (61392) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Barrow King's Greatsword (61393) | Knight and Crusader | Swordman classes | shared: nothing in it needs a class skill | - |
| Riverbed Pendant (61395) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Willow-Bark Mail (61396) | Swordman, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Pilgrim's Morning Star (61397) | Swordman, Acolyte and Merchant classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Drowned Man's Boots (61401) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Keening Rod (61403) | Mage and Acolyte classes and Soul Linker | Mage and Acolyte classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Crawler's Carapace (61404) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Salt-Crusted Cloak (61405) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Bosun's Cutlass (61407) | Swordman, Merchant and Thief classes | Swordman, Merchant and Thief classes and Super Novice | shared: nothing in it needs a class skill | - |
| Ashen Psalter (61409) | Priest | Sage and Priest | granted: Heal from Pilgrim's Muffler | Hymnal Locket, Pilgrim's Muffler, Vitata Card |
| Penitent's Hair Shirt (61410) | Acolyte classes | All except Novice | shared: nothing in it needs a class skill | - |
| Sootwing Cloak (61411) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Reliquary Shield (61412) | Swordman classes | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Pyre Abbot's Vestment (61413) | Swordman, Mage, Acolyte and Merchant classes and Soul Linker | All except Novice | shared: nothing in it needs a class skill | - |
| Bellwarden's Maul (61414) | Priest and Monk | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Gatechain Collar (61416) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Jester's Cap (61417) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Turnkey's Gauntlets (61419) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hellfire Horseshoes (61422) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Slagplate Hauberk (61424) | Swordman, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Magmaheart Wand (61425) | Mage and Acolyte classes and Soul Linker | Mage and Acolyte classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Slagforged Bulwark (61426) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Matron's Jet Brooch (61428) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Throne Guard's Saber (61429) | Swordman, Merchant and Thief classes | Swordman, Merchant and Thief classes and Super Novice | shared: nothing in it needs a class skill | - |
| Griefwoven Mantle (61430) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Troll-Knuckle Chain (61438) | Swordman, Acolyte and Merchant classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Hoarfrost Shroud (61439) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Hagthorn Staff (61441) | Mage and Acolyte classes and Soul Linker | Mage and Acolyte classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Frostvein Earring (61443) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Fimbulwinter Circlet (61445) | Mage and Acolyte classes and Soul Linker | All except Novice | shared: nothing in it needs a class skill | - |
| Goldscale Buckler (61449) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Broodmother's Mantle (61450) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Thrice-Crowned Sallet (61451) | Swordman, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Thrall's Iron Collar (61452) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Shieldmaiden's Rim (61453) | Swordman classes | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Stormwoven Robe (61454) | Swordman, Mage, Acolyte and Merchant classes and Soul Linker | All except Novice | shared: nothing in it needs a class skill | - |
| Runeblade Edge (61455) | Swordman, Merchant and Thief classes | Swordman, Merchant and Thief classes and Super Novice | shared: nothing in it needs a class skill | - |
| Herald's Plumed Helm (61456) | Swordman classes | All except Novice | shared: nothing in it needs a class skill | - |
| Valhall Gauntlets (61457) | Acolyte classes and Crusader | All except Novice | granted: Heal from Pilgrim's Muffler (Mage classes, Archer classes, Merchant classes, Thief classes, Taekwon classes, Gunslinger classes, Ninja classes, Summoner classes, Swordman and Knight); native: learns Heal (Super Novice) | Hymnal Locket, Light Epsilon, Pilgrim's Muffler, Vitata Card |
| Hlidskjalf Raven Cape (61459) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Heartcoal Maul (61461) | Swordman, Acolyte and Merchant classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Priestess's Vigil Robe (61463) | Acolyte and Merchant classes | All except Novice | shared: nothing in it needs a class skill | - |
| Warlord's Claymore (61464) | Knight and Crusader | Swordman classes | shared: nothing in it needs a class skill | - |
| Poring King's Signet (61465) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Clutch-Shell Brooch (61466) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Seamfinder Ring (61468) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Cave-In Shroud (61469) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Poring King's Crown (61470) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Coat of Many Doors (61472) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Wayfinder's Boots (61473) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Spindle of Memories (61474) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Memory Eater's Veil (61475) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Hoardscale Mail (61476) | Swordman, Mage, Archer, Acolyte, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Shadowwing Mantle (61478) | Swordman, Mage, Archer, Acolyte, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Nidhoggur's Hoardheart (61479) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Orrin's Stormglass (61482) | Wizard | Super Novice and Wizard | native: learns Meteor Storm | - |
| Agathe's Rosary (61485) | Acolyte classes and Crusader | All except Novice | granted: Heal from Pilgrim's Muffler (Mage classes, Archer classes, Merchant classes, Thief classes, Taekwon classes, Gunslinger classes, Ninja classes, Summoner classes, Swordman and Knight); native: learns Heal (Super Novice) | Hymnal Locket, Light Epsilon, Pilgrim's Muffler, Vitata Card |
| Champion's Laurel (61488) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Caravaneer's Boots (61489) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Sunbrand Mantle (61490) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Camel-Bell Charm (61491) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Moon-Eater's Scales (61493) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Tidewall Shield (61494) | Swordman classes | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Pearl of the Drowned Moon (61495) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Litany Vestment (61498) | Acolyte classes | All except Novice | shared: nothing in it needs a class skill | - |
| Abbot's Rosary (61499) | Acolyte classes and Crusader | All except Novice | granted: Heal from Pilgrim's Muffler (Mage classes, Archer classes, Merchant classes, Thief classes, Taekwon classes, Gunslinger classes, Ninja classes, Summoner classes, Swordman and Knight); native: learns Heal (Super Novice) | Hymnal Locket, Light Epsilon, Pilgrim's Muffler, Vitata Card |
| Tolling Bell (61500) | Swordman, Acolyte and Merchant classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Wrathtide Treads (61568) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Whiteface's Mantle (61573) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| The Fine Print (61581) | Swordman classes | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Tilted Circlet (61582) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hood of the Last Hour (61584) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Slipwind Greaves (61585) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hollowhorn's Answer (61586) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| The Guest's Shoulder (61607) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Borrowed Aegis (61608) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| The Empty Crown (61609) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Spireleap Boots (61613) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Hushcloth Cape (61615) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Stormsail Cape (61617) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Sawtooth Blade (61621) | Swordman, Merchant and Thief classes | Swordman, Merchant and Thief classes and Super Novice | shared: nothing in it needs a class skill | - |
| Leviathan Shield (61622) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Grand Toad Pouch (61623) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Deepdrinker's Gall (61624) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hierophant's Standard (61625) | Swordman, Acolyte, Merchant and Thief classes, Bard and Dancer | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Robber's Fireproof Gloves (61627) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Lava-Walker Boots (61628) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Whispering Crown (61629) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Shattered Sunstone (61630) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| The Missing Part (61651) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Seat of Five (61652) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Thornhide Mantle (61658) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Collector's Clasp (61662) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Heartwood Staff (61663) | Mage and Acolyte classes and Soul Linker | Mage and Acolyte classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Pulseward Charm (61666) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Totem Breaker (61667) | Swordman, Acolyte and Merchant classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Mirestaff (61673) | Mage and Acolyte classes and Soul Linker | Mage and Acolyte classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Aldric's Oath (61675) | Knight and Crusader | Swordman, Merchant and Thief classes and Super Novice | shared: nothing in it needs a class skill | - |
| Silkwarden Shawl (61676) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Dalla's Silk Cloak (61678) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Nestbane Greaves (61679) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Temple Guardian's Seal (61682) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Templeborn Mantle (61683) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Librarian's Lantern (61685) | Mage classes and Soul Linker | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Psalm of Still Water (61686) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Harbor Watch Coat (61687) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Tidepicker's Gloves (61688) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Wrecker's Hook (61689) | Swordman, Mage, Archer, Merchant, Thief and Ninja classes and Soul Linker | Swordman, Mage, Archer, Merchant, Thief and Ninja classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Keelsong (61690) | Mage and Acolyte classes and Soul Linker | Mage and Acolyte classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Smuggler's Sash (61691) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Saltbones' Tricorn (61692) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| The Haggler (61693) | Swordman, Merchant and Thief classes | Swordman, Merchant and Thief classes and Super Novice | shared: nothing in it needs a class skill | - |
| Nance's Lifeline (61694) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Pilgrim's Shell (61695) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hymnbreaker (61696) | Acolyte classes | Swordman, Acolyte and Merchant classes and Super Novice | shared: nothing in it needs a class skill | - |
| Tidewalker Boots (61698) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Wanderer's Shoes (62003) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Fang of Dusk (62004) | Swordman, Mage, Archer, Merchant and Thief classes, Novice, Super Novice, Soul Linker and Ninja | Swordman, Mage, Archer, Merchant, Thief and Ninja classes, Novice, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Fang of Dawn (62005) | Swordman, Mage, Archer, Merchant and Thief classes, Soul Linker and Ninja | Swordman, Mage, Archer, Merchant, Thief and Ninja classes, Super Novice and Soul Linker | shared: nothing in it needs a class skill | - |
| Stormwatch Coat (62006) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Stormwatch Cloak (62007) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Stormwatch Boots (62008) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Gravewarden's Cowl (62009) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | enabler for 1 item |
| Gravewarden's Shroud (62011) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Sharpshooter's Boots (62014) | Swordman, Archer, Merchant and Thief classes, Taekwon, Star Gladiator and Gunslinger | All except Novice | shared: nothing in it needs a class skill | - |
| Nightstalker's Patch (62015) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | enabler for 1 item |
| Nightstalker's Coat (62016) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Nightstalker's Boots (62017) | Swordman, Archer, Merchant and Thief classes, Taekwon, Star Gladiator and Gunslinger | All except Novice | shared: nothing in it needs a class skill | - |
| Tidebreaker's Helm (62018) | Swordman classes | All except Novice | shared: nothing in it needs a class skill | - |
| Tidebreaker's Plate (62019) | Swordman classes | All except Novice | shared: nothing in it needs a class skill | - |
| Tidebreaker's Shield (62020) | Swordman classes | All except Gunslinger classes and Novice | shared: nothing in it needs a class skill | - |
| Tidebreaker's Greaves (62021) | Swordman, Archer, Merchant and Thief classes, Taekwon, Star Gladiator and Gunslinger | All except Novice | shared: nothing in it needs a class skill | - |
| Pathfinder's Cap (62028) | Swordman, Archer, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Pathfinder's Boots (62030) | Swordman, Archer, Merchant, Thief and Gunslinger classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Bloodsworn Helm (62031) | Swordman, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Bloodsworn Mail (62032) | Swordman, Merchant and Thief classes | All except Novice | shared: nothing in it needs a class skill | - |
| Bloodsworn Mantle (62033) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Bloodsworn Signet (62034) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Conclave Circlet (62035) | Mage and Acolyte classes and Soul Linker | All except Novice | shared: nothing in it needs a class skill | - |
| Conclave Robe (62036) | Swordman, Mage, Acolyte and Merchant classes and Soul Linker | All except Novice | shared: nothing in it needs a class skill | - |
| Conclave Mantle (62037) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Conclave Sigil (62038) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Dragonslayer's Helm (62039) | Swordman classes | All except Novice | shared: nothing in it needs a class skill | - |
| Dragonslayer's Plate (62040) | Swordman classes | All except Novice | shared: nothing in it needs a class skill | - |
| Dragonslayer's Manteau (62041) | Swordman, Merchant and Thief classes, Taekwon and Star Gladiator | All except Novice | shared: nothing in it needs a class skill | - |
| Dragonslayer's Greaves (62042) | Knight and Crusader | All except Novice | shared: nothing in it needs a class skill | - |
| Wraithwalker's Hood (62043) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Wraithwalker's Coat (62044) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Wraithwalker's Boots (62045) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Wraithwalker's Brooch (62046) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hive Warden's Mail (62059) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hive Warden's Mantle (62060) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hive Warden's Greaves (62061) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hivebreaker's Coat (62062) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hivebreaker's Wrap (62063) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Hivebreaker's Boots (62064) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Sunforged Mail (62065) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Sunforged Mantle (62066) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Sunforged Greaves (62067) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Strangleroot Vest (62068) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Strangleroot Wrap (62069) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Strangleroot Boots (62070) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Tidebound Mail (62071) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Tidebound Mantle (62072) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Tidebound Greaves (62073) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
| Tidebound Signet (62074) | All except Novice and Super Novice | All except Novice | shared: nothing in it needs a class skill | - |
