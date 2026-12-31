# Handcrafted instances

A design proposal for a catalog of handcrafted, repeatable instances, written from the instance brainstorming brief
(#93, December 2026). Phase A is built, and so is most of phases B and C: eight Ventures are live (section 17).
PROGRESSION.md's plan comes first wherever the two differ. It reviews what the server already has, takes a position on
each idea in the brief (keep, change, merge, defer or drop), and ends with a phased roadmap. It sits beside ENDGAME.md:
Waystones are the endgame's generated runs, and this catalog is the handcrafted half. Names are placeholders unless they
already exist in the game. Section 18 maps each of the brief's 20 questions to the section that answers it, and section
19 lists the decisions the owners still need to make.

## 1. The short version

- **Two halves, one engine.** Waystones (ENDGAME.md, live since phase 1) give endless generated runs. **Ventures**
  (placeholder name) are the handcrafted half: a known place, a story, stages in a set order, a boss with its own
  mechanics and a reward pool you can name. Both run on the instance framework in instances.txt, so every Venture
  gets party scaling, chests, mini-map marks, the daily bonus and the tier scaling for free.
- **One Venture per act, then an endgame catalog.** Each act's pass adds one Venture at the act's levels, from Act 2 on,
  with Act 1 getting a pilot. The endgame (a character at Paragon, which players see as Ascendancy: base level 99 and up
  on a third or fourth class, or a class with no third) gets its own catalog of six to eight. "At 99" below means that.
  That's about a dozen Ventures over the roadmap, not dozens: each one has to be worth replaying.
- **Every leveling Venture stays useful at 99.** Each has an **Empowered** version that runs at a Waystone tier (1 to
  15), with an extra stage or boss phase per band and an endgame-only chase drop.
- **Story once, then Adventure.** The account's first clear plays the full story. Later runs skip the dialog and
  start at the first fight.
- **Rewards you can name.** Each Venture has a reward identity, two to four uniques of its own and an end-of-run
  choice that steers the chest, which is target farming without a trading economy.
- **Mastery uses Map Stars.** Each Venture gets five stars in the style of the maps' stars, rather than a new system.
- **Three framework additions (built):** a stage sequencer (a run as an ordered list of stages), scene helpers (scripted
  dialog and events), and four new objectives (Escort, Defend, Extract and Choice).
- **First milestone (done):** the framework additions, the Poring King's Feast (Act 1 pilot) and the Forgotten Mines
  (extraction and defense), both with Empowered versions.

## 2. What we already have

The act instances (instances.txt) and Waystones (waystones.txt) already provide most of what a Venture needs:

- **Runs:** an instance per player or party, a guide NPC, safe exits, give-up, and a run that closes five minutes
  after its last player leaves. No lockouts and no time limits.
- **Objectives as plug-ins:** Hold the Line (waves at a ward), Relic Hunt, the Braziers, the Boss, the Rift, the Totems,
  the Champions, the Last Stand and the Escort (#176). Each is a function the guide calls with an action ("start",
  "dead", "tick" and so on).
- **Boss phases** at HP thresholds, with calls for help and a speed-up below 25%.
- **Party scaling:** each player past the first, up to six, adds 50% to monster counts and boss HP, set when the run
  starts. Since Renewal, packs are twice as big, at half the EXP and drops per monster.
- **Chests:** one share per player, the daily bonus key (three bonus rolls a day per act for each character; later
  chests pay less), the act's materials.
- **Tier scaling:** F_WayScale raises any spawned monster to a Waystone tier's level, attack, HIT, FLEE and HP, and
  the eight Waystone modifiers apply on top. The kill rewards (loot, uniques, the kill hooks) reach every run monster
  through UMOB_KILLEVENT.
- **Around the runs:** the power score and recommended power per area, the hunt planner (portal and @hunt), Map Stars,
  the Bestiary, Legacy, Paragon and the mercenaries.
- **Memory Instances:** fourteen official instances and eight of ours, four of them on official maps, opened from the
  camps' instance guides (section 4).

What was missing has since been built (section 17): runs with more than one stage, scripted scenes, escorts, choices
that change the run, and a way to find all of it. Allies (Rescue) are still to come.

## 3. Handcrafted and generated (question 7)

The two halves split the work rather than compete:

| | Waystones | Ventures |
|---|---|---|
| Place | Any of many maps, picked by the item | One authored map or a few in sequence |
| Structure | One objective, random | Stages in order, some picked from a small pool |
| Boss | The map's boss or an MVP | A boss made for it, with phases and a mechanic |
| Story | None | First clear per account (the act Ventures) |
| Rewards | High-tier random gear, the map's own uniques | Its own uniques and a steerable reward identity |
| Replay value | Endless variety, tiers, crafting the item | Mastery stars, Empowered tiers, its chase drop |
| Entry | A Waystone, at the Star Atlas | An NPC in the act's camp, or in the Market Square for the endgame ones, free |

They feed each other: Empowered Ventures use Waystone tiers and modifiers, a Venture's chest can drop Waystones,
and both pay EXP and fill the Ledger when it exists. A player who wants a session with a shape picks a
Venture. One who wants to grind a tier or a map picks a Waystone.

## 4. Official instances: what to borrow (questions 1 and 3)

Ventures borrow ideas, not scripts: the official instances assume party compositions we don't have. Fourteen of them are
also open as they are, as Memory Instances (below). The client already has every official instance map, renewal ones
included, and the server's map cache has them too, so any of them can be copied for a Venture at no client cost.

| Official instance | The idea worth keeping | Fits our server? |
|---|---|---|
| Old Glast Heim | A familiar place gone wrong; normal and hard modes with different bosses | Open as a Memory Instance; a Shattered Timeline could rework it |
| Horror Toy Factory | A theme carried by every monster, and a boss that chases you | Yes, as the Cursed Carnival's look |
| Faceworm Nest | Boss phases with eggs that hatch if ignored | Yes: Nests objective plus boss phases |
| Geffen Magic Tournament | Rounds against named opponents, with coins between rounds | Yes, as the Tournament of Champions |
| Geffen Night Arena | A wave arena with rising rounds | Already covered by the Proving Hall (ENDGAME) |
| Sarah's Memory | Story told in short scenes between fights | Yes: scene helpers |
| Sarah and Fenrir | A two-part story across instances | Later, as a story chain |
| Airship Assault | Stages on a moving ship, boarding, an engine to protect | Yes, as the Airship Heist |
| Charleston Crisis | Destroy machines while they keep spawning | Yes: Nests with a different look |
| Central Laboratory, Wolfchev's Laboratory | Experiments and mutations, choices that change the fight | Yes, as the Living Laboratory |
| Ghost Palace | Rescue and protect, then a boss | Yes: Rescue and Escort |
| Nightmarish Jitterbug | Survival in a shrinking space | Yes, as a stage type (the Wake) |
| Hazy Forest | Navigation and finding your way | Partly: mazes are slow in RO's camera, so keep them short |
| Nidhoggur's Nest | A dragon's lair with stages before the dragon | Yes: live as the Dragon's Hoard, and the official Nest is a Memory Instance |
| Bakonawa Extermination | A timed boss that surfaces and dives | Yes, as the Sunken Temple's guardian |
| Sky Fortress, Constellation Tower | Floors that climb | Yes, as the World Root |
| EDDA instances | Short themed runs with weekly rewards | Yes: the Venture catalog's pacing and Omens |

What translates best: story in short scenes, stages that change what you do, bosses that summon or split, things to
destroy or defend, and choices. What doesn't: mechanics that need four specific classes, and long walking puzzles.

**Memory Instances (#173).** Fourteen official instances are open as they are, from the camps' instance guides
(npc/custom/memory_instances.txt). Each has a lowest base level and the party size it was built for:

- **Hunter's Rest:** Bangungot Hospital (level 100, party of 3)
- **Dunewatch:** the Sealed Shrine (75, 4)
- **Vinehaven:** Orc's Memory (30, 3), Nidhogg's Nest (70, 6), Old Glast Heim (130, 5) and, once the Valkyrie Queen
  has fallen, Buwaya Cave (130, 4) and the Malangdo Culvert's hard service (140, 4), the Tidefall's (#205)
- **Lanternhold:** once the Valkyrie Queen has fallen, the Horror Toy Factory (140, 4) and the Isle of Bios (160, 4),
  Soulfall's (#205)
- **Skyreach:** the Endless Tower (50, 4) and, once the Valkyrie Queen has fallen, the Sky Fortress (160, 4) and the
  Temple of the Demon God (170, 4), Skyfall's (#236), and the Water Garden's hard service (185, 4) and the Villa of
  Deception (190, 4), the Forge's Heart's (#237)

They need a party, even a party of one, but skip the official prerequisite quests. They keep the official monsters,
drops and time limits (except in the Horror Toy Factory, where Kimi and her phantom meet halfway when they share HP, only
Kimi drops loot, and the presents hold a fifth of the official card albums), but have no cooldowns, and the guide shows each one's recommended power. Each opens at the camp
of the act or third-class area that matches its monsters' levels. Since runs are unlimited, only the last boss pays boss
loot (F_LootDrop in npc/custom/loot.txt), and the Endless Tower's other MVPs and mini-bosses keep a fifth of their drop
chances. An account's first clear of each pays 1,000 Legacy XP, like an MVP's first kill, and Bangungot Hospital's also
pays the 7 Ancient Grudge its official quest gives, though not that quest's 500,000 EXP. They aren't Ventures: they have
no tiers, party scaling, stars or Adventure Board entry.

After a death, the Endless Tower's Immortal Brazier takes players back up for free to the highest level opened in the same
run (F_TowerUp in EndlessTower.txt), or the one they burned Ashes of Darkness for. Nothing carries over to the next run.

Skyfall's two are changed more (#236), as their official numbers are for a party of geared fourth classes. The
changes are marked Custom in npc/re/instances/SkyFortress.txt and TempleOfDemonGod.txt:

- **Bosses.** Each takes the middle third class 1 to 3 minutes alone. The fortress keeps its official 20 million HP. The
  temple's four go from 56 to 120 million down to 13 to 22, and what they do at certain HP goes by share, not amount.
  The fortress's last boss and every boss of the temple, its apostles included, get half as much HP again for each
  player after the first (F_MemBossHp).
- **What a player alone couldn't beat.** The temple's bosses heal 3% at most every 20 seconds, Morroc of the Sabbath may
  die up to 10 seconds before Morroc of the Genesis, and the Demigod is Neutral, since on Holy one class took 15 times
  as long as another. The fortress's bombs take 40 to 60% of a player's HP instead of all of it, and its last fight has
  at most 8 soldiers.
- **Runs back to back.** The long scenes on the way play only until the account's first clear, the fortress's gold boxes
  hold a fifth of the official card albums, and each of its side rooms costs a relic, the Sky Fortress Key.

The Water Garden is changed the same way (#237), in npc/re/instances/WaterGarden.txt:

- **Monsters.** They have the Forge's Heart's HP and EXP, there are about 100 of them, and the butterflies' Meteor Storms
  and Heaven's Drives deal about a third as much. Gran Papilia has 13 million HP, 3 minutes alone for the middle third class
  and 8 for the slowest, plus half as much for each player after the first. She lost her Earthquake, which took 80,000 HP.
- **Her fight.** Officially she halves everyone's HP every time her butterflies outlive their 15 seconds, and never
  changes. Here (#wg_hard) she can't be hurt while her butterflies are out, at 70% and 35% of her HP, and burning both in
  the lights is worth 10 seconds of 150% damage. Everyone still gets moved into the poison fog, with a warning first.
- **Brewing.** The Forge's Heart has no rich spot for that trade, so every clear also pays 24 of its materials
  ($@MemTrade).

So is the Villa of Deception, in npc/re/instances/VillaofDeception.txt, where one player couldn't get past the first
room:

- **Monsters.** They no longer take only a tenth of the damage, and they have the Forge's Heart's HP and EXP. Schulang
  has 7 million HP and Freyja 12 million, not 2 billion each, plus half as much for each player after the first.
- **Rooms.** A soul that's been touched stays free (officially both had to be touched within 3 seconds, 113 cells
  apart). A patrol takes 15% of max HP, not 50%, and four dishes do what 26 did. Each part says what it wants on the
  screen and marks it on the minimap, which the official client doesn't have.
- **Fights.** Schulang's storm comes every 20 seconds, not 3, and shows the lane it spares before it gets anywhere.
  Freyja lost her Earthquake, stays Dark, and her circles throw players one room back, not five.
- **Drops.** db/import/map_drops.yml turns off its official map drops, 39 weapons among them (PROGRESSION.md, Selected
  official gear). Its relic comes from clears and the chest alone, and it pays Runes as the Water Garden pays Brewing.

**The Fall of Glast Heim (#276)** is the Unmade's, opened by Torhild in Selvage from level 200, once a character has found
the way there. It's ours (npc/custom/glast_fall.txt), on the official map of the castle's last night, with eleven monsters
of its own at levels 204 to 214, and it's made for one player.

- **Four halls.** Each has somebody in trouble and its own format: guards to keep off Sister Agneta's wounded, eight boxes
  to find a boy in before the Searcher does, four roots to cut at once, and a duel with Captain Khalitzburg, who heals on
  four seals until a player stands on each. The infirmary is first, and the rest go in any order.
- **Nothing ends the run.** Whoever is saved helps against King Schmidt, and whoever isn't comes to the throne room as
  an enemy, at 80, 60, 40 and 20% of his HP.
- **The way out** falls in behind the players, 5 rows a second, slower than anybody walks.
- **Pay.** The four, the roots and Schmidt's Guards give no EXP or drops, so a run's worth is the pages, guards and guests
  on the way, the king, and the relics.

**The Tomb of Remorse (#276)** is the Unmade's second, opened by Torhild too, from level 200. It's ours
(npc/custom/tomb_of_remorse.txt), on the official map of the same name, and it's made for one player. Every time Thanatos
got stronger he left a part of himself down here, nine by the end.

- **Three places, one of three to take along in each.** Each of the nine is a boon for the whole party until the run ends,
  and the same thing turned against the players in the last crypt if they leave it. So the pick is between what a build
  wants and what it can't stand to meet, and there are 27 ways to do it.
- **Each place asks for something else.** The house has six rooms to clear, the hall three oaths to stand on for 15 seconds
  each while Small Aches come, and the graves five candles to light in the order he lost the people in them, which the
  stones tell between them and which every run draws anew. A wrong candle costs a fight, never a candle that's lit.
- **Thanatos** fights with the six that were left: two at the start, two at 70% and two at 40% of his HP. Each has 30
  million HP, and what it does ends when it falls, so whom to fight first is the other choice. A line on the floor and the
  dark, which everybody has to spend by a light, come around every 26 seconds.
- **Coming back.** A run waits while nobody's in it, and Corbin takes anybody who had to come in again to where it is.
- **Pay.** The six give no EXP or drops, and wrong candles wake ten Small Aches at most.

**Everyone in Their Places (#308)** is the Standstill's first, opened by Torhild from level 215, once an account knows Tarry's
people (What Were They Doing?). It's ours (npc/custom/lantern_rise.txt), on a map of its own, a street in Tarry, and it works
for one player as well as for four.

- **The players place the people.** Ten of them, four at the start and four of the six who come out later, on 17 chalk
  circles. Each does what they do in Tarry (F_SecondDo) to whatever comes past, and whoever stands close goes right after
  them. Nothing moves until a player says so, and everything can be moved again before each wave.
- **Three waves come down one street,** always the same way and past every circle, so the choice is what should happen to
  them, and in what order. They only fight whoever hits them. Each one that gets to the quay puts out a lantern.
- **Losing costs a wave, nothing else.** When the ten lanterns are out, that wave starts over with everybody in their places.
- **The Latecomer** plays musical chairs. He heads for a chair two seconds before the music stops, and if a player's on it,
  he has none and takes double damage. Being without a chair takes 35% of a player's HP.
- **Pay.** The creatures have two to three times the HP they have on their own maps, and give as many times the EXP, so a
  run is worth what the same time in the field is, plus the relics.

**Five of You (#308)** is the Standstill's second, opened by Torhild from level 225, once an account has finished Clear the
Quay. It's ours too (npc/custom/five_of_you.txt), in the Winding Room, a map of its own, for one player as well as for a party.

- **One minute, five times over.** Everything in the room goes back at the bell. Whoever was there does what they did again
  in every later minute: where they walked, what they hit and how hard, and what they killed.
- **Five jobs, all in sight from the start.** A brake that keeps a gate open, a heap with more HP than one minute takes
  alone, two keys to hold at the same time, and Overtime, whom nothing hurts before the keys have turned. Players choose
  the order, and one good minute can do two jobs.
- **Room for five.** A run has room for five people alone, six for two or three players and two for each player up to
  six. Seven or more are a crew already, so their first minute is the last. The minute that would go over isn't kept, and it's the one that has to win.
- **Losing costs that minute, nothing else.** It can be played again as often as it takes, and Overtime and the heap lose 10%
  of their HP each time, down to half. A minute can be stopped, and the last one taken back.
- **Every class counts the same time.** Whoever keeps hitting one of the two does at least 1,000,000 damage in a beat, and
  he takes 20% more for each body around him after the first, so it pays to have been there before.
- **Pay.** The creatures give twice their EXP the first time a minute is played, and nothing when it's played again.

**Thanatos Tower (#308)** is the Standstill's third, opened by Torhild from level 229, once a character has finished The Clock.
The maps are the official Memory of Thanatos', whose monsters came without stats or a script, so both are ours
(npc/custom/thanatos_tower.txt). The other two are puzzles, so this one is for whoever wants to fight.

- **Every floor is the same job.** Everything on it has to die, then a piece of Thanatos comes and the way up opens. What
  changes is how a floor hurts: pairs that call each other back, fire, healers, quakes under the players' feet.
- **The four memories' order is drawn for each run,** and it's the order in which Thanatos takes them up in the last room, so
  every hazard is learned on its own floor before it comes with him.
- **On Anger's floor the players set the pace.** Four statues wake a boss each, one by one or all at once.
- **Statues instead of a wait.** Officially one of five statues has to be broken and he has to be left alone for a minute at
  the end. Here the one that counts is marked, breaking it brings him there for 20 seconds of double damage, and at 30% only
  what nobody broke comes back. A fast build can ignore them all.
- **HP.** A piece takes the middle fourth class about 20 seconds in the calculator, and Thanatos, with the official 442 million,
  a little over three minutes.

**House Rules (#312)** is the Vacancy's, opened by Torhild from level 240, once a character has finished Three
Signatures. It's ours (npc/custom/house_rules.txt), on a map of its own, an old board game on the Allfather's desk, for
one player as well as for a party, which is one piece.

- **Two dice, and the one you don't take is the House's.** So every turn is a choice between how far you get, what's on
  the square there, and what you hand over. Both squares are named on the dice, and nothing hurries the choice.
- **The House cheats, in the open.** Four times in ten it goes one or two squares farther than its die said, and
  everything needed to notice is on the board: the die lies next to it until it goes, and every square has its number.
  Calling it out is worth three squares, and a wrong call costs as many, so guessing pays nothing.
- **Eight kinds of squares** with eight formats: a fight, a card, a trade, a ladder, a trap, an inn, a duel and a lock.
  The choices in them are always between time, squares and what the House will be like in the middle.
- **Losing the race costs HP, nothing else.** Every square between the two counts for 1% of the House's HP, 25% at most.
- **The House** throws a die every 20 seconds, and only the field with that number is safe. From 70% on, it often calls
  out another one. Its two bets are the only luck in the fight, and can be stood out.
- **HP.** The House takes the middle fourth class about two minutes in the calculator, and a duel's four squares about
  the 15 seconds it lasts.

**Thor Military Base (#312)** is the Vacancy's second, opened by Torhild from level 245, after the same quest as House
Rules. It's on the official map with a run of ours (npc/custom/thor_base.txt), for one player as well as for a party.
The official script isn't loaded, because an instance takes along every NPC that stands on its maps. So Episode 18's
official main quest stops where it would go in there.

- **Nobody attacks until two jobs are done.** The players are the relief, so they walk around in the enemy's base and
  can talk to all of it. Only a mistake starts a fight, a short one, and it never takes a finished step back.
- **Four jobs of four kinds:** a deduction, a push of one's luck, a sneak past two sentries and a matter of timing. Any
  two will do, in any order, and none has a clock.
- **What's left standing is the last fight.** Guards who get up again, a cook who heals him, a flag he's safe beside or
  a horn that calls soldiers: six pairs, chosen by the players, and each has an answer of its own.
- **The players give the orders.** Soldiers who fall in the last room are stripes, and stripes buy one of three orders
  at the base's microphone. Three soldiers come in every 20 seconds for one player as for six. In a party they take less
  damage instead of being more, so that stripes come equally fast.
- **He isn't killed.** He's told.
- **HP.** General Muster has a fifth more than the House, because the players' orders shorten his fight: his own shells
  for up to 6% at a time, and eight seconds at 160% damage for two stripes.

**A Table for Twelve (#313)** is the Last Anvil's, opened by Torhild from level 262 and by the table in Morrow, once a
character has finished The Last Blow. It's ours (npc/custom/supper.txt), on a map of its own, for one player as well as
for a party.

- **The players decide who sits where, and the table is what gets attacked.** Nobody's a tower that stands in the way:
  a guest only helps while the dish is with them or right beside them, so what counts is the order around the table.
- **Sixteen guests from every act, twelve of them at a time,** with eight things to do, two guests for each. Who can't
  stand whom comes from what the players know about them, and the plan and each guest say why. None of them is somebody
  whose fate the players decide.
- **It's never right for long.** At least one quarrel sits side by side from the start, and after each dish two neighbors
  fall out who had nothing against each other. A quarrel costs 10 seconds, a friendship saves 3.
- **Something that has been hit fights back instead of eating,** so a crowd can be held as well as killed. A group
  comes every 8 seconds for as long as the dish is out, so every quarrel costs a group and every friendship saves some.
- **Losing plates only costs damage.** Each one that was kept safe is 1% on The Entertainment, 48% at most.
- **The Entertainment** shows a phrase and plays it, and the three kinds of phrases ask for memory, not speed: one
  quarter a note, two at a time, and backward. A phrase that hits nobody is 7 seconds at half as much damage again.

**Bagot Laboratory (#313)** is the Last Anvil's second, opened by Torhild from level 265, once a character has finished
Unfinished. The official map is used with a run of ours (npc/custom/bagot_lab.txt), for one player as well as for a
party. The game has no official script of it to turn off.

- **The players make what they fight.** Seven of ten ingredients are on the shelf, a different seven every time. Two go
  into the first creature, two into the second, and whatever is left is The Remainder.
- **Nothing on the shelf is only bad.** Each ingredient has something it does to the players and something they can use,
  and its label says both, with its numbers. So the choice is about what goes together, not about which are weak.
- **All of it gets used.** What the players keep out of the first two creatures is in the last one, and what went in
  first of all comes back when that one is down to half its HP.
- **Stars are how hard an ingredient is,** one to three, and they're the players' to spend: 6 of them in The Remainder pay
  one more relic, and 8 pay two. The relics' price goes by one more in a middling run.
- **What goes in first gives a creature its body and its element,** so a party can also mix for what it's good at.
- **HP.** The first two have 350 million each and The Remainder 1.3 billion, less than the House or The Entertainment for
  its band, because an Eggshell or a Lead costs time.

**Relics (#193).** Bangungot Hospital was the pilot for PROGRESSION.md's relic exchanges, and phase 6 gave the other
five theirs, as every one added since has its own: 3 relics for every clear (12 in the Endless Tower, less what its
brazier skips), 5 more in the last boss's locked chest (20), and a unique the boss drops 2% of the time and the relics
always buy. A hospital run ends when Bangungot's Pillar of Spirit breaks, not when he falls: a pillar left standing
brings him back, and after his first fall he leaves nothing. The pillar takes 20 hits for each player inside, up to the
official 250, which few classes land alone in its 30 seconds. Each clear pays everyone inside 3 Ancient Grudge, his
locked chest holds 5 more and a targeted cache for a Fortune charge, and the pillar drops the hospital's unique, the
Night Nurse's Lamp, 2% of the time. The guides trade relics (npc/custom/relics.txt, F_WebRelicBuy), and so does the
portal's Relics page:

| Reward | Price | Clears alone, near the boss's level |
| --- | --- | --- |
| Warband Drape (Orc's Memory) | 180 Heroic Emblem | 60 |
| Hundredfloor Climbers (Endless Tower) | 240 Ashes of Darkness | 15 |
| Last Apostle's Seal (Sealed Shrine) | 180 Cursed Baphomet Doll | 60 |
| Shade of the Root-Gnawer (Nidhogg's Nest) | 190 Darkred Scale Piece | 59 |
| Vest of the Borrowed Hour (Old Glast Heim) | 360 Temporal Crystal | 60 |
| Temporal Boots, plain (Old Glast Heim) | 60 Temporal Crystal | 10 |
| Riverbed Jaw (Buwaya Cave) | 190 Buwaya Doll | 60 |
| Wrathtide Treads (Malangdo Culvert) | 215 Sea God's Wrath | 60 |
| Packer's Smock (Horror Toy Factory) | 180 Kimi's Button | 60 |
| Hood of the Last Hour (Isle of Bios) | 240 Token Of Hero | 60 |
| Stormcoal Sabatons (Sky Fortress) | 335 Sky Fortress Key | 60 |
| Mantle of the Unnamed (Temple of the Demon God) | 180 Condensed Magic Blood | 60 |
| Mothlight Brooch (Water Garden) | 180 Pretty Little Candle | 60 |
| Silver Cloche (Villa of Deception) | 180 Amethyst Fragment | 60 |
| Livery of the Four (the Fall of Glast Heim) | 180 Supper Invitation | 60 |
| The Cape He Forgot (the Tomb of Remorse) | 180 Candle End | 60 |
| Plus One (Everyone in Their Places) | 180 Torn Invitation | 60 |
| Crew of One (Five of You) | 180 Punched Time Card | 60 |
| All Those Stairs (Thanatos Tower) | 180 Worn Stair | 60 |
| Loaded Dice (House Rules) | 180 House Token | 60 |
| Marching Orders (Thor Military Base) | 180 Discharge Papers | 60 |
| Napkin Ring (A Table for Twelve) | 180 Place Card | 60 |
| Second Look (Bagot Laboratory) | 240 Jar Label | 60 |
| Night Nurse's Lamp | 300 Ancient Grudge | 52 |
| Bayani Bangungot Boots of Nightmare | 60 Ancient Grudge, 2 Piece of Bangungot's Spirit, the plain boots | 11 |
| Bangungot Agimat Tattoo | 60 Ancient Grudge, 3 Bangungot Doll | 11 |
| Nurse Cap (the Hatter) | 30 Ancient Grudge, 8 Bangungot Doll, 2 Piece of Bangungot's Spirit, 300,000 zeny | 10 |
| Shard Dust | 1 to 15 dust for each relic | any |

Prices follow two rules: every reward takes at least 10 clears on average, and each unique takes the median player at
most about 15 hours. portal/test/calc.test.ts checks both, at the run lengths the server logs. An instance with fewer
than three logged clears goes by the other Memory Instances' median, so check its price again once it has three.

Old Glast Heim's official enchant NPCs stand where players can't go, so its guide and the Relics page upgrade a worn pair
of Temporal Boots instead (npc/custom/temporal_boots.txt): a stat (30 Temporal Crystal, 15 to change it), a card slot (45),
an enchant in four tiers (10, 25, 50 and 100 Coagulated Spell) and a power (150). Nothing is random and nothing breaks,
and all of it takes about 37 clears, the plain pair included. Every class can wear them, as any can run the instance. The
official stat powers (+200 to a stat) would raise some builds' average damage by half or more once a player can pick one,
so they're tuned down: in the calculator each adds about 3 to 14% to the class that gains most from it. Muscle Fool's DEF
and Speed of Light's ASPD and FLEE are cut too, by eye.

## 5. Assets we can reuse (question 2)

- **Maps.** All official instance maps are in the client and the map cache (Old Glast Heim, the Toy Factory, the
  Faceworm Nest, the Geffen arenas, Sarah's Memory, the Airship, Charleston, the Central Laboratory, Bakonawa Lake,
  the memorial dungeons of Payon and Geffen, Nidhoggur's Nest, the Endless Tower and more), as are the War of
  Emperium castles. deploy/maps.py can copy any of them under a new name, as it does for the rifts and Waystones.
- **Monsters.** Every official sprite is in the client. Official monsters work as they are, and a Venture's are clones
  with our stats. The Biolab's job-sprite monsters (Seyren, Eremes, Howard and the rest) give class-looking opponents
  without new sprites.
- **Scripts.** The official instance scripts (npc/instances and npc/re/instances) are loaded, but only the fourteen
  Memory Instances have a way in. All are worth reading for how each mechanic was done: spawn timing, NPC movement,
  phase triggers.
- **Effects.** Every client effect (specialeffect, misceffect and skill animations cast by a hidden unit) is
  available for telegraphs and set pieces.
- **Our own systems.** Elite modifiers, the Waystone modifiers, the act materials and shards, uniques with their
  tiers and the Hatter's cosmetics.

## 6. Encounter formats that work in RO (questions 8 and 17)

**Practical, with what we have or small additions:**

- **Waves and defense:** Hold the Line already works. Defending a structure is the same with an HP bar on an object
  (a stationary monster on our side doesn't exist, so the structure is an NPC whose HP drops while enemies stand next
  to it).
- **Nests and machines:** stationary monsters that spawn others until destroyed (Faceworm eggs, Charleston machines).
- **Escort:** an NPC walks a path with unitwalk and stops while enemies are near it. Its HP is a script value that
  drops with the enemies around it, so it works without monsters being able to target NPCs.
- **Rescue and allies:** the summon command gives a player a temporary monster that fights for them, which is enough
  for freed captives and soldiers.
- **Extraction and push-your-luck:** stay for more or leave with what you have, as a menu at the exit.
- **Choices:** the party leader picks from a menu (a mutation, a path, a vein), and the run sets its stages from it.
- **Gauntlets and duels:** opponents one at a time in an arena, with a short break between them.
- **Telegraphs:** an effect on the ground, then damage a second later to anyone still in the area. It plays well at
  RO's pace if the warning is long enough (a second or more) and the area is big and readable.
- **Survival:** hold out for a set time while the safe area shrinks (cells blocked step by step) or the dark closes in.
- **Doppelgangers:** the clone command copies a character into a monster with their skills. It needs testing, as
  ENDGAME's Mirror says.

**Hard or not worth it:** precise dodging (the client's movement is click-based and laggy), physics and pushing,
large crowds (keep a run under about 150 live monsters), puzzles that need everyone at once, and anything a small
party can't do.

**Renewal's pace (question 17):** dense packs that die fast, short walks between stages, bosses that change phase
visibly (an effect, a size change, a shout), set pieces made from the client's big effects (meteor showers, lightning,
quakes), chests that burst into drops, and timers that reward speed without demanding it.

## 7. The catalog (question 4)

Each Venture is a short list of stages, one or two mechanics of its own and one boss. Levels follow DESIGN.md's acts.
Lengths are for a geared solo player at the Venture's level.

### Leveling Ventures (one per act)

**The Poring King's Feast** (Act 1 pilot, levels 15 to 25, about 10 minutes; live). Porings have overrun Mossbrook, a
mill village near Hunter's Rest. Stage 1: clear three Poring families (Porings, Drops and Poporings) from three parts of
the village. Stage 2: smash four Poring clutches (Nests) while they keep hatching Porings. Stage 3: the Poring King, a
giant crowned Poring that splits off kinglets at 75%, 50% and 25% HP; they waddle back to him, and each one he eats
heals him by 5% of his HP. It teaches stages, Nests and a boss with a rule. Rewards: the act instances' chest at Act 1,
a Poring Egg on the account's first clear and now and then from a clutch, and the King's two accessories: Poring King's
Signet (a ring that splits off kinglets to fight for you) and the Clutch-Shell Brooch (FLEE, Water and Poison
resistance, and a shell that hardens when hit). Empowered: the King's copies each carry an element, and he eats faster.

**The Last Caravan** (Act 2, levels 45 to 52, about 15 minutes; live). Escort a Caravan Master's pack camel through a
desert while the Sun King's cultists ambush it. It fits the act's story (the Caravan Masters carry players between
acts) and proves the Escort objective. Stops along the way: a sandstorm survival stage, a raider camp to burn (Nests),
and the cult's champion at the oasis. Rewards: Act 2 gear, desert materials and travel gear (movement speed, weight).
Empowered: the camel has less HP and every ambush brings a Raider Captain.

**The Sunken Temple** (Act 3, levels 62 to 70, about 15 minutes; live). A drowned temple in the shape of the moon that
Bakonawa swallowed. Activate three mechanisms (Braziers with a new look), break corrupted crystals that shield the boss,
find an optional treasure chamber behind a hidden switch, then fight the lake's guardian, our own version of Bakonawa,
which dives (becomes untargetable and sends adds) and surfaces on a timer. Rewards: Water gear, water resistance and
aquatic cards. Empowered: the crystals regrow if not broken in time.

**The Forgotten Mines** (Act 4, levels 76 to 84, about 15 to 25 minutes; live). A collapsed mine of five round chambers,
each deeper than the last. Each level: restart a drill and Defend it for a minute, then pick a vein (ore, crystal or
relics), then choose to leave with the haul or go one level deeper. Every level deeper raises a collapse meter: more and
stronger monsters, and if it fills, the party is thrown out with half the haul. Five levels, and the fifth has the Mine
Tyrant. Rewards follow the veins: ore gives Tempering Stones, crystal gives shards and Shard Dust, relics give gear
bases with good rolls. It's the reward-choice Venture: the vein is the target farming. Empowered: the collapse meter
rises faster and the deepest level adds an elite foreman.

**The Fallen Monastery** (Act 5, levels 90 to 99, about 20 minutes; live). St. Capitolina Abbey, five courts around a
great one above the clouds, taken by corrupted monks and priests. Monks gather spirit spheres and unleash Asura Strike
at five (a long telegraph); breaking the spirit orbs around them stops it. Three masters guard the cloister, one at a
time, and the Spirit of the Abbey waits at the altar. It's the class-themed Venture the brief asks for: its uniques are
for Monks, Champions, Priests and High Priests, and its chest sometimes gives a Spiritual Masterwork found nowhere else.
Empowered: the masters fight together, and the Spirit gains a resurrection phase.

### Endgame Ventures (Paragon, shown to players as Ascendancy)

**The Dragon's Hoard** (about 15 to 30 minutes; live). The tunnels under Nidhoggur's nest, which have the shape of a
dragon older and bigger than it. Each chest opened raises the dragon's Wrath. At thresholds dragonkin arrive, and at
full Wrath Nidhoggur's shadow wakes and must be fought or fled. The party can leave at any time with what they've taken.
Rewards: rare treasure, the richest chests in the catalog, and Vault Waystones as a rare find once they exist. It's the
brief's treasure extraction.

**The Tournament of Champions** (about 20 minutes; live). A ring in Geffen's hills and a bracket of eight opponents
built from the Biolab's job-sprite monsters and custom clones: each fights like its class (a Sniper kites and traps, a
High Priest heals and strikes with holy light, a Champion combos). The player picks the next opponent from two each
round. At higher tiers, opponents use our uniques' mechanics (an opponent with Tenfold Fury, one with Last Rite).
Rewards: class-specific uniques for the opponent beaten in the final, and mastery stars per class beaten.

**The Living Laboratory** (about 20 minutes). A copy of the Central Laboratory. Before each of three wings, the party
picks one of two mutations: the monsters gain something (regeneration, splitting, poison clouds) and the chest gains
something matching. The final experiment depends on the mutations picked (three possible bosses). Rewards:
Corruption Shards, experimental uniques with strong upsides and a real cost.

**The Siege of Prontera** (about 25 minutes). A War of Emperium castle copy. Break the invaders' siege engines
(Nests), hold the gates (Defend), rescue soldiers who then fight beside you (Rescue, with summon), and defeat the
invading commanders before they reach the Emperium. This moves ENDGAME's Sieges (phase 5) into the catalog, as a
Venture with a story. Rewards: defensive gear and soldier-themed uniques.

**The Shattered Timeline** (a family of short Ventures, about 10 minutes each). Familiar places gone wrong, on the
official alternate maps: Old Glast Heim for a Glast Heim that fell differently, the Payon and Geffen memorial
dungeons for a fallen Payon and a corrupted Geffen. Each has a familiar MVP reworked with new abilities (the Dark
Lord, Moonlight Flower, Doppelganger). The player picks a timeline by its reward table. New timelines are cheap to add,
since each is one map and one boss.

**The Cursed Carnival** (about 15 minutes). A haunted carnival on the Toy Factory maps. Each run draws three of six
attractions: a shell game of chests (prize or Mimic), a shooting gallery (kill the targets before time runs out), a
hall of mirrors (doppelgangers), a survival ring, a strongman (one elite), and a maze. Then the Carnival Master.
Rewards: charms, autocast gear and costumes (sewn at the Hatter, as cosmetics are). Its random attractions make it
the most replayable Venture, so it belongs at 99, where people replay.

### What happens to the brief's other ideas

- **The Mimic's Vault** merges into Vault Waystones (ENDGAME, section 7) and the Carnival's shell game. A separate
  instance would repeat both.
- **The Celestial Observatory** (choose an element, get its monsters and rewards) is what Waystone catalysts already
  do. Deferred as a Venture: catalysts cover it first.
- **The Hall of Fallen Heroes** becomes the class-themed rung of ENDGAME's pinnacle ladder (section 8), built with
  the Tournament's class opponents. It's a pinnacle, not a catalog entry.
- **The Airship Heist** (a new idea, after Airship Assault): board a sky pirate ship and fight across its decks to the
  captain. It's a strong second Venture for Act 3 or Act 4 once the first five are in.
- **The Wake** (a new idea, after Nightmarish Jitterbug): a survival stage in the dark, where light comes only from
  braziers you keep lit. It's a stage type for any Venture, not a Venture of its own.
- **The Quarry** (a new idea): track three roaming elite beasts through a map by their tracks and kills. It's the
  framework's Commanders objective with a story, usable in any Venture.

## 8. Placement along the campaign (questions 5 and 6)

| Act | Levels | Venture | Unlocked by |
|---|---|---|---|
| Act 1 | 15-25 | The Poring King's Feast | Reaching Wolfrun Hills |
| Act 2 | 45-52 | The Last Caravan | Reaching the Mirage Oasis |
| Act 3 | 62-70 | The Sunken Temple | Reaching the Rootdeep |
| Act 4 | 76-84 | The Forgotten Mines | Reaching the Burning Deep |
| Act 5 | 90-99 | The Fallen Monastery | Reaching Rimeholt |
| 99 | Paragon | The endgame Ventures (so far the Labyrinth, the Dragon's Hoard and the Tournament) | A Paragon character who has beaten Act 5, or whose account has opened Waystones before |

- **Entrances** stand in the southwest of each act's camp, next to the instance guide (MAPS.md has the camps' order).
  The 99 catalog's entrances are in the Market Square, beside the Star Atlas.
- **One per act at first.** A second Venture per act (the Carnival, the Airship) comes only after the first round
  has been played and tuned.
- **Staying relevant at 99:** every leveling Venture has an Empowered version (section 9). Its own uniques keep
  dropping, an Empowered clear adds endgame loot like a Waystone of the same tier, and each Venture gets one
  Empowered-only chase unique that fits its identity (the Poring King's crown, the Mine Tyrant's pick). So the Act 1
  pilot is still worth a run at 99, which is what the brief asks for.

## 9. Difficulty, power and parties (question 11)

- **Normal** is the Venture at its own levels, fixed. It's the version a leveling character plays.
- **Empowered** is the same Venture at a Waystone tier (1 to 45), using F_WayScale. The tiers unlock with the
  account's Waystone progress, so there's one difficulty ladder for the whole endgame, not a second one.
- **Each band changes how it plays,** as the brief prefers to bigger numbers alone:
  - Dread (tiers 1 to 5): one extra stage or more elite packs, written for that Venture.
  - Hell (tiers 6 to 10): a new boss phase and an optional boss.
  - Inferno (tiers 11 to 15): an affliction on the map and the Empowered chase drop at its best rate.
  - Havoc (tiers 16 to 20): the wind's gusts and the whirls elites leave, as on its Waystones' maps.
  - Strife (tiers 21 to 25): monsters yoked in pairs, as on its Waystones' maps.
  - Revision (tiers 26 to 30): packs that are drafts, as on its Waystones' maps.
  - Limbo (tiers 31 to 35): one of each three monsters is Early, as on its Waystones' maps.
  - Oblivion (tiers 36 to 40): one of each three monsters is Acting, as on its Waystones' maps.
  - Ragnarok (tiers 41 to 45): one of each three monsters is Hallmarked, and they're rivals, as on its Waystones' maps.
- **Modifiers:** an Empowered Venture can take Waystone modifiers from a Waystone item used at its entrance, so the
  modifier list, the option names and their rewards are shared.
- **Recommended power** comes from the existing power score: the Venture's level for Normal, the tier's
  recommendation for Empowered, shown at the entrance and on the Adventure Board.
- **Parties** scale as every run already does: +50% monsters and boss HP per extra player, monster damage
  unchanged. Escorts and structures get more HP with the party too. Every stage must be doable alone, and no stage
  may need a particular class.
- **No adaptive scaling:** fixed difficulty, chosen by the player, as ENDGAME's scaling rules say.

## 10. Story and Adventure

- **Story:** the account's first clear of a Venture plays its scenes: the guide's introduction, short scenes
  between stages (npctalk, emotions, NPCs walking with unitwalk, instance_announce) and an ending. It explains the
  Venture's mechanic once, in play.
- **Adventure:** every later run, on any character of the account, skips the scenes and the long dialog, and goes
  straight from the entrance to the first stage. A menu choice at the entrance replays the story for anyone who
  wants it.
- **First-clear reward:** the account's first Normal clear gives a one-time reward (a unique of the Venture's pool at
  the character's tier, or a set of materials), and the first clear in each Empowered band gives one too.
- **Party with mixed progress:** if anyone in the party hasn't seen the story, it plays, with an option for the leader
  to skip it once everyone agrees.

## 11. Rewards and target farming (questions 12, 13 and 16)

**Reward identity.** Each Venture is known for something, and its chest leans that way:

| Venture | Known for |
|---|---|
| The Poring King's Feast | Leveling gear, pets, early accessories |
| The Last Caravan | Desert gear, travel uniques (speed and weight), Act 2 materials |
| The Sunken Temple | Water gear, resistance, aquatic cards |
| The Forgotten Mines | Tempering Stones, shards, gear bases |
| The Fallen Monastery | Its own Monk and Priest uniques, Spiritual Masterworks |
| The Dragon's Hoard | Rare treasure (and Vault Waystones once they exist) |
| The Tournament of Champions | Class-specific uniques |
| The Living Laboratory | Corruption Shards, experimental uniques |
| The Siege of Prontera | Defensive gear, soldier-themed uniques |
| The Shattered Timeline | The reworked MVPs' gear and cards |
| The Cursed Carnival | Charms, autocast gear, costumes |

**Target farming,** without a trading economy:

- **Own uniques.** Each Venture has two to four uniques that drop only there, and the Empowered chase unique (the
  Tournament has eight, one per class). They join the hunt planner, so @hunt and the portal say where to go.
- **Choices steer the chest.** The Mines' veins, the Tournament's final opponent, the Laboratory's mutations and the
  Timeline picked each decide part of what drops. The player chooses the target, and the roll stays random.
- **Raised chances, not exclusivity** for everything else: a Venture can raise an item's chance while it stays
  obtainable elsewhere, as the brief asks.
- **The Codex** (ENDGAME, phase 3) can track a Venture's unique like any other, when it exists.

**Paragon and account power (question 12).** Empowered clears pay EXP like a Waystone of the same tier. Honors exist now
(@honors), but Venture clears don't earn one yet, and their mastery stars will count toward the Atlas tree once it
exists. Whatever either gives has to fit PROGRESSION.md's limit on account-wide power. Normal clears pay less and less
past a Venture's top level: half at 6 levels over, a quarter at 11, a tenth at 16 and nothing at 21. First-clear rewards
always come.

**Builds (question 16).** ENDGAME's immunity rule holds: no required monster is immune to an element. Each
Venture mixes objectives so no single build is shut out, and the Adventure Board says what each one favors (crowds,
single targets, moving). Bosses with untargetable phases send adds, so builds that can't hit the boss still have
something to do.

## 12. Daily and weekly bonuses (question 14)

- **Leveling Ventures:** each character's first clear a day of each Venture adds a bonus roll, like the act
  instances' daily rolls. One a day is enough, since there's one Venture per act.
- **Empowered Ventures** use Fortune charges (ENDGAME, section 9), shared with Waystones and the rest of the endgame, so
  the account decides where its bonuses go. They also keep the Venture's one bonus roll a day per character (the
  Labyrinth has none).
- **Featured Venture:** each Monday's Omens add a featured Venture whose chest pays 50% more for the week.
- **No lockouts.** After the day's bonus, a Venture can be run as often as anyone likes, but its chest pays the EXP in
  full, a quarter of the zeny and Shard Dust and one common find, without the Venture's own haul. An Empowered run keeps
  its Waystone extras, and the Labyrinth's chests don't drop off.

## 13. Mastery (question 15)

An extension of Map Stars, not a new system. Each Venture has five stars:

1. Clear it.
2. Find its secret (a hidden room, an optional boss, a switch).
3. Finish its optional objective (save every soldier, leave the Mines at level five, break every crystal).
4. Clear it Empowered in the Dread band.
5. A challenge written for it (the Feast without letting the King eat, the Caravan without the camel dropping below
   half HP).

Stars are kept apart from the maps' stars for now. They join the account's totals when the Atlas tree counts them. Full
stars on a Venture give a title (once titles have their client patch) and a cosmetic at the Hatter.
Mastery rewards doing something once, never grinding the same thing a hundred times.

## 14. The Adventure Board

The brief's discovery questions (what fits my character, where's my item, what's featured, what's quick) get one
answer in three places:

- **The portal:** an Adventures page listing every Venture with its level, recommended power, length, reward identity,
  its own uniques, this week's featured one, and the account's stars and records. It reads the same data as the item
  pages' "Where to find it" section.
- **@adventure:** the same list in short, filtered to what fits the character.
- **A Board NPC** in each camp and the Market Square, with the same list as a menu and the way to each entrance.

## 15. Framework additions (questions 9 and 10)

To keep each new Venture cheap, the framework grows once and every Venture uses it:

- **Stage sequencer.** A run is a list of stages, each an objective with its parameters (where, which monsters, how
  many). Finishing a stage starts the next, with an optional scene between. Stages can be drawn from a pool (the
  Carnival's three of six). An instance can have several maps (instance_db supports this) for runs that move.
- **Scene helpers.** Short functions for the scenes: an NPC speaks, walks, emotes or appears; an effect plays; the
  run waits a moment. Scenes are skipped in Adventure.
- **New objectives:** Escort (an NPC on a path, HP from enemies nearby), Defend (an NPC structure with HP), Extract
  (leave now or go deeper, with a risk meter) and Choice (the leader picks; the run records it for later stages and
  the chest). Nests, Rescue and Commanders, already planned in ENDGAME, come in as Ventures need them.
- **Allies:** summon for rescued captives and soldiers, and mercenaries as they are today.
- **Records and stars:** each Venture's clears, best times, stars and first clears per band, in the tables the portal
  reads.
- **A Venture is mostly data:** its stages, monsters, texts and reward table, plus one or two functions for its own
  mechanic and its boss. That is how the catalog grows without each Venture costing as much as the first.

## 16. Technical limits that shape the design (question 18)

- **Monsters can't attack NPCs,** so escorts and structures take damage from a script that counts enemies near them.
- **Allies are limited** to summoned monsters, mercenaries and homunculi. There are no friendly NPC fighters, so
  "soldiers fighting beside you" means summons.
- **Kill events:** monsters spawned with an objective's event label run the kill rewards only through UMOB_KILLEVENT
  (built for Waystones). Every Venture monster that should pay kill rewards sets it.
- **One timer per NPC** and a two-second tick in the guide: mechanics that need tighter timing use sleep in their own
  script, and telegraphs give a second or more of warning.
- **No new windows:** NPC menus, the quest window, announcements and the portal carry all information.
- **Client files:** copying an official map for an instance needs no client patch. A new permanent map would.
- **Crowds:** keep a run under about 150 live monsters and spawn in packs, as Hold the Line already does.
- **Clones:** the clone command's AI is basic, so doppelgangers are a seasoning (the Carnival's mirrors), not a
  whole Venture.

## 17. Roadmap (questions 19 and 20)

The order between these phases, ENDGAME's phases and the act passes is the owners' call (section 19). Each phase is
playable on its own.

### Phase A: the framework and two Ventures

- The stage sequencer, scene helpers, Story and Adventure, and the Defend, Extract and Choice objectives.
- **The Poring King's Feast** (Act 1 pilot): cheap to build, proves stages, scenes, Nests and a split boss, and gives
  a leveling Venture that every new character meets.
- **The Forgotten Mines** (Act 4): proves Defend, Extract and Choice, and the reward choice as target farming.
- Both with Empowered versions, and Venture stars.

**Built so far:** the stage sequencer, scenes between stages, Story and Adventure, the Packs and Nests objectives,
records (clears and best time per account) and the Poring King's Feast at its own levels (npc/custom/ventures.txt). It
differs from section 10 for now: whoever begins can skip the story, there's no replay option or ending scene yet, and
the first clear gives the Venture's gift (the Feast's Poring Egg) and one of its uniques, picked at random. All five
stars are in: the Feast's secret is the Apple Thief in a crate on the west road, its optional objective is smashing
every clutch within three minutes, and its challenge is beating the King before he eats a kinglet. Each star gives 300
Legacy XP once. All five give the Venture's title (Feastbreaker, Deepdelver), announced to the server,
and a free costume from any Hatter (a Poring Hat, a Safety
Helmet) that can go in storage but not be traded. Venture stars are kept apart from the maps' stars for
now; they join the account's totals when the Atlas tree counts them.

The Forgotten Mines are in too (Normal), with the Defend, Choice and Extract objectives: Prospector Wyn in Lanternhold
sends players down once the account has found the Burning Deep. Each of the five levels is a round chamber of a mine of
its own: the drill runs for a minute while packs of the mine's four monsters come at it (a drill worn down jams,
shaking the mine and setting it back), then whoever began the run mines one of three veins, worth the level's number,
and chooses to leave or go deeper. The fifth level has no vein: its drill wakes the Mine Tyrant, whose hoard adds two to
each vein's haul. Going deeper adds 12% to the collapse meter, a jam 10%, the Mine Tyrant's calls 5% each and his fight
1% every ten seconds; monsters get one more per pack for every 30% and that much more HP, and at 100% the run ends with
half the haul. The haul pays out at the chest: a Tempering Stone of the act for every two ore, shards and Shard Dust for
crystal, and a piece of gear with three bonuses for every three relics, besides the act's chest, whose experience and
zeny grow with each level. Leaving before the bottom, or a collapse, still counts as a clear but sets no best time. Its
stars: the secret is Old Brann's lamp in the west tunnels (every vein after it is worth one more), the optional
objective is beating the Tyrant, and the challenge is beating him with no drill ever jammed. The Tyrant drops its three
uniques, 3% each: Deepdelver's Lamp (a hat whose wearer digs in against knockback when hit), the Seamfinder Ring
(attacks cast Heaven's Drive) and the Cave-In Shroud (kills bring the ceiling down as Earth Spike).

Both Ventures have their Empowered versions, in the Dread, Hell, Inferno, Havoc, Strife, Revision, Limbo, Oblivion
and Ragnarok bands (Tiers 1 to 45). A character who could open Waystones at the Star Atlas picks "Go in Empowered" at the entrance
and a tier up to one past the account's best Waystone clear, as the Atlas sells them. The run's monsters are raised to
the tier as a Waystone's are (F_WayScale), kills top up the party's experience the same way, and the chest is Act 5's
with a Waystone's extras (finds, a Waystone back most of the time, Fortune charges, EXP), but a clear doesn't raise the
account's best Waystone tier, and the Venture's own uniques drop at their usual rate. In the Mines the chest's
experience and zeny come a fifth for each level reached, and leaving early gives no Waystone back. A full Empowered
clear earns the fourth star and keeps the account's best tier, the account's first one gives another of the Venture's
uniques, and Empowered runs keep no best time. The Feast's twist: each kinglet carries an element and hurries back to
the King faster. The Mines': the collapse meter rises by half again, and the Pit Foreman fights beside the Tyrant. An
Empowered boss sometimes leaves its Venture's chase unique beside the chest, 1% of the time at Tier 1 and up to 3% at
Tier 5: the Poring King's Crown (feasting on kills for stacking ATK and MATK) and the Mine Tyrant's Pick (ignores a
quarter of DEF, Hammer Fall on attacks and a cave-in on kills). An act Venture's entrance NPC also takes a Waystone from
the bag in place of a tier: the run takes its tier, modifiers and corruption, and pays for them as a Waystone run does
(catalysts stay at the Star Atlas). Their chase uniques drop at their best rate at Tier 15.

**Done when** a new character meets the Feast in Act 1, a 99 can run both Empowered for EXP and stars, and
adding the next Venture is mostly data.

### Phase B: the endgame's first Ventures

- **The Labyrinth** first (approved on #93, 2026-12-14): the roguelike Venture where Favors are born. Three floors of a
  few rooms and a floor boss each, rooms drawn from act, rift and Waystone maps. At each door the player picks one of
  two or three rooms by what they give (a Favor, an elite with a better Favor, treasure, a shop, a rest or a cursed
  bargain). After a fight each player picks one of three Favors for the run only, in families (fire, crits, summons,
  kill chains, defense). A Resolve meter that drains on hits replaces lives; each finished floor banks part of the
  reward, and a death keeps what was banked. Solo or in a party, scaled to it. Rewards: EXP, Labyrinth-only uniques from
  the last boss, and a run currency that unlocks new Favors and bargains into the pool for the account. The Proving Hall
  (ENDGAME, section 11) reuses its Favors later. The owners' Favor and bargain ideas go in a list like AFFIXES.md as
  they come in.
  - **How it plays.** The Labyrinth Warden stands in the Market Square beside the Star Atlas and opens a run for a
    Paragon character who could open Waystones, at a Waystone tier up to one past the account's best, like an
    Empowered Venture. Each floor is a copy of an act map: the Rootdeep's first floor, then the Valley of Kings,
    then the Pale Throne. A floor has four rooms and its boss. After each room, a door for each of two or three rooms
    ahead says what's behind it, and the party's leader picks. Every room's monsters come from its map and are
    raised to the tier.
  - **Rooms.** Fight (two packs, then a Favor), Elite (two packs with an elite, then a Greater Favor), Treasure (a
    lightly guarded chest of Threads and gear), Rest (Resolve back), and from the second build Shop (Favors for Threads)
    and Bargain (a big Favor with a curse).
  - **Resolve.** Each player starts with 100. Losing HP drains it: a tenth of Max HP lost costs 5 Resolve, and healing
    doesn't give it back. At 0 the player falls out of the run, like a death. The run goes on while anyone is in.
  - **The bank.** Each floor's boss opens the floor's chest, and each player still in opens it for their share:
    EXP like a Waystone of the tier, Threads and gear. The stairs warn whoever picks the doors while anyone
    hasn't opened it. Falling out keeps what the chests paid.
  - **The Memory Eater** is the third floor's boss, the Labyrinth's own, so its drops stay in the Labyrinth: the Coat
    of Many Doors (Resolve drains a quarter slower in the Labyrinth), Wayfinder's Boots (a quarter more Threads from
    the floors' chests) and the Spindle of Memories (Soul Strike on kills), 3% each. An account's first clear gives an
    Old Card Album and one of the three. Every run has a tier, so the Memory Eater can leave its chase unique, the
    Memory Eater's Veil (stacking damage reduction on kills), in any run: 1% of the time at Tier 1, up to 3% at Tier 5.
  - **Stars**, like the other Ventures': the clear, the secret (someone still in holds a Favor of all five families
    when the Memory Eater falls), an Elite room won on every floor, a clear at Tier 5, and a clear with no one
    falling out or leaving. All five give the title Threadwalker and the Costume
    Evil Wings at the Hatter. The Warden lists them.
  - **Threads** are kept for the account. The Warden trades them for Favors and bargains that join the pool for every
    run after, and the Shop spends the same Threads, so spending power now competes with unlocks later.
  - **Favors** are listed in FAVORS.md. They apply only inside the run, through a stat recalculation,
    and the kill hooks give the ones that act on kills.
  - **Builds.** The first (live 2026-12-14) has the Warden, the three floors and their bosses, Fight, Elite, Treasure
    and Rest rooms, Resolve, the bank and the starting Favors. The second (live 2026-12-14) adds Threads unlocks,
    Shops and Bargains. The third (live 2026-12-14) adds the Memory Eater, its uniques, the stars and mastery.
- **The Dragon's Hoard** next, the treasure extraction.
  - **How it plays.** The Hoard Seeker stands in the Market Square beside the Labyrinth Warden and opens a run the same
    way, at a Waystone tier up to one past the account's best. The map is tunnels in the shape of a dragon's bones, and
    north of them the nest where Nidhoggur's Shadow sleeps. The run starts at the tip of the tail, in the south, where
    the guide waits.
  - **The take.** Twelve treasure piles and four gilded hoards lie through the tunnels, each guarded by dragonkin.
    Opening one takes three seconds and adds it to the party's take. Each share of the chest pays the whole take: zeny,
    Growth Shards and Shard Dust for every pile, an Ascension Shard for every three, and a piece of top gear, a Gold Key
    and an Old Violet Box for every gilded hoard, with a Radiant Shard and a Socket Shard for every two and a Waystone
    of the run's tier one time in three.
  - **Wrath.** Every pile raises the dragon's Wrath by 5 and every gilded hoard by 12, and it rises by 1 every 20
    seconds anyway. At 25, 50 and 75, dragonkin come hunting around each player in the tunnels, the last time with a
    Hoard Warden. All the treasure would add up to more than 100, so a party can't take it all before the dragon
    wakes.
  - **Leaving.** The take is only safe once the party is out. Whoever began the run (or anyone, if they've left) can
    take it out from the guide at the entrance at any time, which brings everyone inside back to the chest. Leaving
    early sets no record and gives no Waystone back, as leaving the Mines early does.
  - **Nidhoggur's Shadow.** At 100 Wrath it wakes, a ledge at the tunnels' north end opens up to the nest, and dragonkin
    pour into the tunnels about every 15 seconds while it lives. The party flees to the guide, or climbs up and fights
    it. Its rule: greed feeds it, so every pile taken gives it 3% more HP. It calls dragonkin at 75%, 50% and 25%.
    Beating it doubles the take and is the full clear, with the chest in the nest.
  - **The Shadow's uniques**, 3% each: Hoardscale Mail (treasure raises Wrath by 1 less), the Wyrmfire Ring
    (dragonfire on kills) and the Shadowwing Mantle (treasure opens in a second). An account's first clear gives an
    Old Card Album and one of the three, and the Shadow can leave its chase unique, Nidhoggur's Hoardheart (stacking
    damage against bosses on kills), 1% of the time at Tier 1, up to 3% at Tier 5.
  - **Stars**, listed at the Hoard Seeker: the clear; the secret (a Dragon Egg in a dead end of the far west
    tunnels hatches a Hoard Hatchling, and beating it lines the take with a quarter more zeny); all sixteen pieces
    taken; the Shadow beaten at Tier 5; and the Shadow beaten within 3 minutes of waking. All five give the title
    Hoardbreaker and the Costume Gold Dragon Helm at the Hatter.
  - **Builds.** The first (live 2026-12-14): the map, the run, Wrath, the take, the Shadow, the chest and the
    uniques, which come first so no account's first-clear unique is missed. The second (live 2026-12-14): the
    stars, the secret and mastery. Vault Waystones, the rare find the catalog promises, come with the Vault
    Waystones themselves (ENDGAME, section 7), and the gilded hoards will hold them then.
- **The Tournament of Champions** next, the duel ladder.
  - **How it plays.** The Tournament Herald stands in the Market Square beside the Hoard Seeker and opens a run the same
    way, at a Waystone tier up to one past the account's best. The map is one ring with stands around three sides and
    the champions' gate in the north. The guide waits at ringside, and the crowd cheers.
  - **The bracket.** Eight champions, one per class: a Lord Knight, a Paladin, a High Wizard, a Sniper, an Assassin
    Cross, a High Priest, a Champion and a Creator, each with a name and the look of its class. A run is five bouts.
    Before each, the guide names two champions the party hasn't faced this run, and whoever began the run picks one.
    Each bout has a 3-minute limit, and each champion is stronger than the one before. Running out of time ends the
    run, and the chest pays for the bouts won, as leaving the Mines early does.
  - **How they fight.** Each fights like its class: the Lord Knight goes all out and Spiral Pierces at half HP, the
    Paladin Grand Crosses and reflects, the High Wizard drops Storm Gust and Meteor Storm behind a Safety Wall, the
    Sniper traps and kites, the Assassin Cross cloaks and Soul Destroys, the High Priest heals itself and strikes with
    holy light (chosen before Renewal, when Magnus Exorcismus couldn't hit players), the Champion combos into Asura
    Strike, and the Creator throws Acid Demonstration and summons plants.
  - **The final.** The fifth bout is the final, and the champion picked for it fights at full strength. That pick
    steers the chest: the final champion leaves its class's unique 3% of the time, so a player hunting one class's
    unique keeps that champion for the final when it's offered.
  - **The chest.** Each bout won adds to the purse: zeny, Shards and Shard Dust, with a piece of top gear and a
    Waystone of the run's tier for the final. Winning the final is the full clear.
  - **The uniques.** Eight, one per champion, each for its class and built around the skill that champion fights
    with, and a chase unique, the Champion's Laurel, that any final champion leaves 1% of the time at Tier 1, up to
    3% at Tier 5. An account's first clear gives an Old Card Album and the final champion's unique, or one of the
    eight if time runs out before the final (a run that wins a bout and runs out of time counts as a clear, as
    leaving the Mines early does).
  - **Stars**, listed at the Herald: the clear; the secret (between bouts, anyone can call the Masked Challenger
    down from the north stands for a 3-minute bout of its own that isn't one of the five; it fights with each class's
    signature in turn, beating it adds a quarter to the purse's zeny, and running out of time only sends it away);
    every one of the eight beaten in a final, across runs; the final won at Tier 5; and all five bouts won with a
    minute to spare in each. All five give the title Grand Champion
    and the Costume Emperor's Laurel Crown at the Hatter.
  - **Signatures.** At Tier 4 and 5 the final champion uses its class's signature every 6 seconds, at once and from
    anywhere in the ring, after our mythics and uniques: Spiral Pierce, Grand Cross and Meteor Storm with no cast
    time; Focused Arrow Strike, Soul Destroyer (Last Rite), Finger Offensive (Tenfold Fury) and Acid Demonstration
    twice in a row; and for the High Priest, a tenth of its HP back with Kyrie Eleison.
  - **Builds.** The first (live 2026-12-14): the map, the run, the eight champions, the chest and the nine uniques,
    so no account's first-clear unique is missed. The second (live 2026-12-14): the stars, the secret, the
    signatures and mastery.
- **The Adventure Board** next, the way to find a Venture (section 14).
  - **One list.** deploy/adventure/build.py writes it from the Ventures' own scripts, plus a short table for what
    they can't say (each one's length and what it favors). For each Venture: its name; who opens it, where and in
    which act; its levels, or Paragon and Waystone tiers 1 to 10 for the endgame ones; its recommended power (the
    entrance's own figure for a Normal run, and as hard as a Waystone of the same tier for an Empowered one); how
    long it takes; what it's known for and what it favors (crowds, single targets, moving); its own uniques and its
    chase unique; and its five stars. The portal reads the list as JSON, and the game as data lines, as with the hunt
    planner.
  - **The portal's Adventures page**: every Venture, with the account's stars (the earned ones marked), clears, best
    time and best Empowered tier. Each unique links to its Database page.
  - **@adventure**: the Ventures the character can run now (a Normal one from its lowest level, the Empowered ones
    once it can open Waystones), each with where to go and the account's stars, and the rest in one line each with
    what opens them.
  - **The Adventure Board**, a notice board beside the leader in each camp and beside the Venture entrances in
    the Market Square, with the same list as a menu. Picking one shows its details and, when its entrance is on the same
    map, marks it on the minimap.
  - **The featured Venture** waits for the Omens (section 12), so the page and the board leave it out until then.
  - **Builds.** One (live 2026-12-14): the list, the page, @adventure and the boards.
- Featured Ventures in the Omens, once the Omens exist.

### Phase C: the rest of the act Ventures

- **The Last Caravan** first, the Escort Venture (Act 2, levels 45 to 52, about 15 minutes).
  - **How it plays.** Merchant Zafir stands in the southwest of Dunewatch and sends players out once the
    account has reached the Mirage Oasis. The map is one long road: out of a dry wash in the southwest, over open dunes,
    through a ridge and a raiders' camp, and along a lake to an oasis in the northeast. Caravan Master Odile
    leads the last caravan that dares the crossing, a pack camel carrying five crates, and walks beside it. A run is
    six stages: the first leg of the road, the sandstorm, the second leg, the raider camp, the last leg and the cult's
    champion.
  - **Escort.** The camel walks the road a few cells at a time, only while a guard is within ten cells of it, and
    stops while any enemy is within six. Its HP is a script value (more for a party) that drops for each enemy within
    two cells of it, as the Mines' drill does. At 0 the caravan loses a crate, and the camel kneels for ten seconds
    and gets back up at half HP; the last crate can't be lost, so a run always reaches the oasis. Ambushes wait at
    set places along each leg: Sun Cultists and Dune Raiders closing in from both sides at once.
  - **The sandstorm.** In the open desert a sandstorm rolls in and the caravan halts for 90 seconds. Anyone more than
    six cells from the camel takes 3% of their max HP every two seconds and is blinded, so the party fights close
    around it while Dust Wraiths ride in on the wind and go for the camel.
  - **The raider camp.** Past the first ridge, the raiders' camp holds four wagons taken from earlier caravans. Each
    keeps sending raiders out until it's smashed (the Nests objective). The caravan waits at the camp's edge, and
    raiders that reach it hurt it as usual.
  - **The champion.** At the oasis, the Sun King's champion, Ashur the Sunbrand, waits by the water. At 75%, 50% and
    25% of his HP he sends zealots running for the camel. Each one that reaches it burns away a fifth of its HP, so
    they have to be cut down on the way, as the Feast's kinglets are.
  - **The chest.** The act's chest at Act 2, plus a share of the cargo for each crate delivered: four of an Act 2
    material and ten Shard Dust, with a piece of gear for every two crates. An account's first clear gives a Baby Desert
    Wolf's egg and one of the uniques.
  - **The uniques.** Three that Ashur drops, 3% each: the Caravaneer's Boots (movement speed and weight limit), the
    Sunbrand Mantle (Fire resistance, and a sun flare at whoever strikes its wearer) and the Camel-Bell Charm (weight
    limit and Max HP, and a bell that slows nearby foes when its wearer is hit). The chase unique is Ashur's spear,
    the Sunbrand, which only an Empowered Ashur leaves (1% of the time at Tier 1, up to 3% at Tier 5).
  - **Empowered.** The camel has two-thirds of its HP, and every ambush brings a Raider Captain.
  - **Stars:** the clear; the secret (the wreck of the caravan before this one lies off the road to the east, and its
    strongbox adds a sixth crate to the cargo); every crate delivered; a full Empowered clear; and the challenge, the
    camel never below half HP. All five give the title Dunewarden and a desert
    costume at the Hatter.
  - **Builds.** One (live 2026-12-14): the map, the run (Escort, the sandstorm, the camp and Ashur), the chest, the
    uniques, the stars, the secret and mastery.
- **The Sunken Temple** next, the shielded-boss Venture (Act 3, levels 62 to 70, about 15 minutes).
  - **How it plays.** Sister Maren, a lake priestess, stands in the southwest of Vinehaven and sends players out once
    the account has reached the Rootdeep. The map is our own (#306): a court in the shape of the moon, in dark water
    with the serpent's coils in it, inside a ring that shows the moon's eight phases. The temple was built to keep
    Bakonawa, the serpent that swallows the moon, asleep under the lake; the Drowned Tyrant's cult has flooded it and
    fed the serpent with corrupted crystals. Diver Talo, the temple's last keeper, leads the run. A run is three stages:
    the tide wheels, the flooded court and Bakonawa.
  - **The tide wheels.** Three stone wheels stand on the ring, west, north and east, and turning all three drains
    the temple. A player starts a wheel by talking to it, and it turns for 20 seconds while a guard stays within four
    cells of it. Drowned acolytes and kappas climb out of the lake at it while it turns, and one that reaches the
    wheel jams it, setting it back five seconds. The wheels can be taken in any order, one at a time or all at once.
  - **The flooded court.** With the water down, the moon's court holds the cult's packs (the Packs objective): kappas,
    swordfish and Temple Mermen, and two Tide Priests.
  - **Bakonawa.** The serpent surfaces at the pier with four corrupted crystals around it. While any crystal stands,
    Bakonawa can't be hurt (the engine's damage immunity) and the crystals glow on the minimap. Breaking all four drops
    the shield. Every 45 seconds above water it dives: it leaves the map for 15 seconds, Bakonawa's Wills rise from the
    lake, and it surfaces at another of its four spots with its HP as it left it and two fresh crystals (three once
    below half HP).
  - **The secret.** A cracked stone in the northeast of the ring is a hidden switch. Pressing it opens the stone door of
    a passage in the northwest, where the temple's treasury holds a reliquary of moon pearls: taking them adds a second
    piece of armor to every share of the chest.
  - **The chest.** The act's chest at Act 3, four each of three Act 3 materials, and a piece of armor with Water
    resistance among its bonuses. The temple's monsters drop official aquatic cards (Kapha, Swordfish, Merman, Marse
    and Marc) at the usual card rates. An account's first clear gives a Medusa's pet egg and one of the uniques.
  - **The uniques.** Three that Bakonawa drops, 3% each: Moon-Eater's Scales (Water property armor with Max HP, and
    Frost Nova when its wearer is hit), the Tidewall Shield (Water and Fish resistance, and Frost Diver at whoever
    strikes its bearer) and the Pearl of the Drowned Moon (a necklace for casters, with Cold Bolt on their magic
    attacks). The chase unique is Bakonawa's Fang, a Water katar with Sonic Blow, which only an Empowered Bakonawa
    leaves (1% of the time at Tier 1, up to 3% at Tier 5).
  - **Empowered.** Broken crystals grow back 30 seconds after the first of a set breaks unless the rest are broken
    by then, so a set has to go down together, and the acolytes carry an element each.
  - **Stars:** the clear; the secret (the treasury); every wheel turned without a jam; a full Empowered clear; and
    the challenge, Bakonawa beaten before its third dive. All five give the title Moonkeeper
    and the Costume Shark Hat at the Hatter.
  - **Builds.** One (live 2026-12-14): the map, the run, the chest, the uniques, the stars, the secret and mastery.
- **The Fallen Monastery** next, the class-themed Venture (Act 5, levels 90 to 99, about 20 minutes).
  - **How it plays.** Brother Anselm, a monk who escaped, stands in the southwest of Skyreach and sends players out once
    the account has reached Rimeholt. The map is our own (#306): five round courts around a great one, like a monk's
    spirit spheres, on a mountaintop above the clouds. Act 4's Ashen Cathedral stood on the Nameless Island abbey then,
    so this Venture takes St. Capitolina instead. The abbey's masters fell to the Valkyrie Queen's crusade and now guard
    its relic for her. A run is three stages: the cloister, the three masters and the Spirit of the Abbey.
  - **The cloister.** Fallen Monks and Fallen Acolytes, custom monsters in the Monk's and Priest's job sprites, hold the
    great court and three of the side courts (the Packs objective). A Fallen Monk with a player within nine cells of it
    gathers a spirit sphere every six seconds, shown as a Spirit Orb floating beside it, up to five. At five it
    announces Asura Strike and casts it four seconds later at the nearest player within nine cells, for 60% of their Max
    HP. Breaking an orb takes a sphere away and stops a strike that's coming.
  - **The masters.** Three masters come to the great court, one at a time, each called by a bell:
    - The Master of the Fist combos and gathers orbs twice as fast.
    - The Master of Litanies brings acolytes and heals them, and lays Evil Land, a corrupted Sanctuary, where players
      stand (chosen before Renewal, when Magnus Exorcismus couldn't hurt players).
    - The Master of the Bell casts Assumptio on itself, raises Safety Walls and marks a player with Lex Aeterna
      before a heavy blow.
  - **The Spirit of the Abbey.** It waits at the altar in the northern court, Neutral 1 under the immunity rule (Ghost
    would cut physical damage to a quarter). At two thirds and one third of its HP it calls an echo of one of the
    masters.
  - **The secret.** Three spirit bells hang around the courts, and a scripture in the altar court names the order
    to ring them, a new order each run. Ringing them in that order unseals the reliquary behind the altar, whose relic
    gives every share of the chest a one in ten chance at one of the Spirit's uniques.
  - **The chest.** The act's chest at Act 5, four each of three Act 5 materials, and a piece of gear. One time in three
    it's a Masterwork of the Spiritual family (#96), which only the Monastery gives. An account's first clear gives a
    Sohee's pet egg and one of the uniques.
  - **The uniques.** Three that the Spirit drops, 3% each (#96 asked for two or three here, with the Spiritual family
    as the Venture's main reward): the First Master's Knuckles (Monk and Champion knuckles: a chance on attack to
    gather a spirit sphere), the Litany Vestment (armor: a chance when hit to cast Kyrie Eleison on its wearer) and
    the Abbot's Rosary (an accessory for healers: more healing and SP). The chase unique is the
    Tolling Bell, a mace that marks its target with Lex Aeterna, which only an Empowered Spirit leaves (1% of the
    time at Tier 1, up to 3% at Tier 5).
  - **Empowered.** The masters fight together, and the Spirit rises once more at a third of its HP after its first
    death.
  - **Stars:** the clear; the secret (the reliquary); no Asura Strike landed by any monk; a full Empowered clear; and
    the challenge, the Spirit beaten within five minutes of the first bell. All five give the title Abbot
    and the Costume Monk Hat at the Hatter.
  - **Builds.** One (live 2026-12-14): the map, the run, the chest, the uniques, the stars, the secret and mastery.
- **The Living Laboratory.**

### Phase D: the big set pieces

- **The Siege of Prontera** (with Rescue and allies).
- **The Shattered Timeline** family, starting with Old Glast Heim.
- **The Cursed Carnival.**

### Later

- Second Ventures per act (the Airship Heist first), the Hall of Fallen Heroes as a pinnacle, a story chain across
  Ventures (after Sarah and Fenrir), and more timelines.

## 18. Where each question is answered

1. Official inspiration: section 4.
2. Reusable maps, monsters, scripts and assets: section 5.
3. Concepts that translate well: section 4.
4. Original concepts: section 7.
5. Distribution through leveling and endgame: section 8.
6. Keeping leveling instances relevant: sections 8 and 9 (Empowered).
7. Complementing Waystones: section 3.
8. Practical mechanics: section 6.
9. Variety without complexity: section 15 ("A Venture is mostly data") and section 7's merges.
10. Reusable infrastructure: section 15.
11. Difficulty, power and party scaling: section 9.
12. Paragon and account-wide power: section 11.
13. Target farming: section 11.
14. Daily and weekly bonuses: section 12.
15. Mastery: section 13.
16. Builds across instances: section 11.
17. Renewal's pace: section 6.
18. Technical limits: section 16.
19. The first instances: section 17, phase A.
20. A phased roadmap: section 17.

## 19. Decisions for the owners

Each has a recommendation; silence means going with it.

1. **When does phase A start?** Settled: it's built. The recommendation was after ENDGAME's phase 1 is finished,
   alternating with the act passes as phase 1 does now. From Act 2 on, each act's Venture is built as part of that act's
   pass.
2. **The pilot pair:** the Poring King's Feast and the Forgotten Mines? Settled: both are live. One is cheap and early,
   the other tests the hardest new objectives.
3. **Story once per account, or once per character?** Recommended: once per account, with a replay option.
4. **Leveling Ventures' daily bonus:** one bonus roll per character per Venture a day? Recommended: yes.
5. **The merges:** the Mimic's Vault into Vault Waystones and the Carnival, the Celestial Observatory into catalysts,
   the Hall of Fallen Heroes into the pinnacle ladder? Recommended: yes.
6. **The Siege earlier:** move ENDGAME's Sieges from phase 5 into this catalog's phase D? Recommended: yes.
7. **Name:** "Ventures" is a placeholder, as are the new Ventures' names. Keep or replace.
