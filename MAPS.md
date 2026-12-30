# Map design

The rules and habits for designing or overhauling any map, from the owners' guidelines of 2026-12-21, as revised on
2026-12-25 (#271). They come from the Act 1 overhauls and the feedback on them. The server is built for one player,
sometimes two, so every rule assumes a solo player who farms gear and cards.

They apply to every map from now on: overhauls of Acts 2 to 5 and of the third-class areas (Emberfall first, then the
Glassfall and the Tidefall, each queued as a board item), and every new map or area in a later band from its first
version, so it never needs an overhaul. Where this file and PROGRESSION.md disagree on drops, rewards or power,
PROGRESSION.md wins.

The guidelines have two halves:

- **Rules (Spawns through Audits):** the baseline every map must meet, such as farmable cards, fair fights and tidy NPC
  placement.
- **Variety (Keeping maps from feeling samey, and the Variety and Format registries):** how to break the pattern so maps
  don't look or play like copies. The Act 1 overhauls drifted toward one template (every map with a story quest, a
  4-token-per-hour event, an identical shop and an "Old" mini-boss). The variety half exists to stop that.

The rules are a floor, not a template. A map that meets every rule but feels like the last one has failed the second
half.

## Spawns

Every map balances two kinds of spawn. Map-wide monsters keep the map lively and grindable. Zoned monsters tell the
map's story and give quests a place to happen.

**Map-wide spawns**

- 1-2 types per map, at 40 or more each.
- Usually the simplest or most passive monsters: the filler that's always around.
- Instant respawn is fine.
- The Kings' Road has none on purpose: its wall keeps the desert's beasts out and the dead in.

**Zoned spawns**

- The rest of the roster, each type in a part of the map that fits it (a camp, a nest, a shore, a ridge).
- Never instant respawn. Every zone gets a respawn range, such as 5-40 seconds, so its monsters come back one
  by one at different times instead of all at once. In a spawn line that's the base delay and then the most it
  can add at random (delay1 and delay2): `10000,5000` is 10-15 seconds. deploy/test_acts.py checks it.
- Tune each zone to its monster and space. Don't default every zone to the same count and delay.

| Monster type                     | Count          | Respawn delay   | Example                                                  |
|----------------------------------|----------------|-----------------|----------------------------------------------------------|
| Passive or fragile, in big space | High (30-45)   | Short (5-10 s)  | Frost Wisps in the crevasses                             |
| Normal aggressive monster        | Medium (20-30) | 10-15 s         | Reedcutters in the stilt village                         |
| Tough or dangerous monster       | Low (10-20)    | Long (20-30 s)  | Frostback Apes on the ridge                              |
| Stationary or "planted" monster  | High (30-40)   | Long (30 s+)    | Bloomtraps in the Bloom Beds: clearing a bed is progress |

**Map size and roster**

- About 5 monster types per map. 4 is fine for a small map or a boss floor, and 6 is fine for a large one. Too many
  types make a map feel muddled, so trim crowded maps and give the overflow new maps. A larger roster is fine now and
  then when variety is the map's point, like a puzzle dungeon with different occupants in each chamber.
- Scale total spawns to the map's walkable size. Act 1 fields landed between 140 and 200, and dungeon floors between
  150 and 200.
- A map should never feel empty. If a zone is crowded, cut its count before raising its delay. If the map feels empty,
  add to the map-wide spawns first.
- Keep spawn boxes at least 5 cells from NPCs, chests and paths that quests send players along.

**Familiar groupings**

Watch for rosters that copy a classic RO map's monsters together, even under new names. A renamed Ice Dungeon with
renamed Ice Titans and Gazeti, or a jungle tribe that's Umbala's Wootans with a new chief, is predictable to anyone who
played the original. When a map's sprites read as one classic map, do one of these:

- Swap some sprites so the group no longer matches.
- Replace a monster with a new one built for the map.
- Trim the most recognizable members to a new map where they're mixed with others.

Also avoid a sprite that another monster on the server already uses.

**Third-class bands (Emberfall and later)** are denser and harder, as the owners decided on 2026-12-18: about half again
the spawns of a comparable earlier map, and every monster aggressive (looters, assisters and immobile monsters keep
those traits). There the "passive" row above means fragile monsters that still attack.

## Fair fights for solo players

A solo player has no healer and no tank, so pressure must be readable and escapable.

- **Ranged monsters:** at most one ranged type per map, and never most of a group. Mix melee monsters in with ranged
  ones, the way Wolfrun's Poachers got melee trappers. Nothing should hit from off-screen.
- **Summons and event monsters:** melee or stationary by default. Ranged adds are what made Wolfrun's Poachers
  overwhelming.
- **Warnings:** every big attack has a 1-2 second tell, such as an emote, a ground marker, a sound or a wind-up.
  Players should lose to their own mistakes, not to surprise.
- **Status effects:** keep stuns and roots to 1-3 seconds. Avoid long Freeze or Stone Curse on regular monsters.
- **Flee:** each map has two monsters whose main attack can't be fully dodged (Guided Attack), so Flee builds stay
  strong but not immune.
- **Elements:** give each map a main element lesson and at least one off-element monster, so one weapon never covers a
  whole map. Maps where everything shares one element are allowed, but only as a deliberate theme, like an all-Wind
  map.
- **Safe spots:** big or dangerous maps have places to breathe, such as a spring, a camp or a spawn-free nook.

## Cards, rare spawns and loot

**Cards**

- Every monster's card stays farmable, on its map or another one.
- Trimming crowded maps is encouraged. A removed monster goes to a new map built around it, like Adderstone Gulch, never
  into another existing map. The new home needs enough spawns to farm: a map-wide spawn of 40 or more, or a zone sized
  as in Spawns.
- Delete a moved monster's old spawn lines only after its new map spawns it.
- New monsters and bosses get new cards on free card IDs.

**Rare spawns**

- Avoid single monsters on long timers outside bosses. The game is about farming, and a lone rare spawn is a wait, not a
  hunt.
- Convert a rare spawn into a regular or zoned monster (like the Lucky Hare, Pearl Snail, Moon Hermit and Amber Egg
  Sac), or promote it to a real mini-boss with a fight.
- When converting, divide its rare drops by about how much more often it will die, lower its card to the regular rate,
  and remove key or chest drops.

**Loot value**

- Count loot value as NPC sell value per kill and per hour, with cards left out, the way the Wolfrun notes did.
- An overhauled map stays within about 10% of its old loot per hour from regular monsters. Bosses and events are new
  rewards on top.
- A map with a mostly new roster matches a nearby map of similar level instead.
- One map in each level band is its zeny map (#309), which pays two to three times what most of the band's others do, and
  no other map in the band pays noticeably more: its monsters drop the band's valuable, an item with no use but its
  price. Give a new band one, and add it to the table in the Loot guide. Thieves and hoarders elsewhere drop the band's
  valuable less often. deploy/test_zeny.py checks what the maps pay.
- Passive filler gets low-value drops. The toughest regular monster on a map gets the best regular drops.

## Bosses and elites

**Bosses**

- A map needs a boss for its Conqueror star, and a one-time quest for its Chronicler star. Most maps get a boss, often
  with a mini-boss too, but not every map needs both (see Keeping maps from feeling samey).
- Respawns: mini-bosses about 10 minutes, bosses 15-30 minutes, story finales longer. Very short boss timers (5
  minutes) undercut a boss's drops, so raise them unless the boss is meant as a farm target.
- Boss drops: one guaranteed material per kill, a 0.01% card, and a small chance at a unique of the map's tier.
- Give each boss phases or a gimmick that uses the map, like Vashk ordering his village's drums beaten or the
  Thornmother staying rooted.

**Elites**

- Build elite traits in script, like Wolfrun's Alpha elites, not as new elite modifiers.
- If a prefixed name would pass 23 characters, use the prefix plus the monster's plain name.
- Elite kills count toward map mastery's 10-elite goal.
- A trait should change how the fight plays (a summon, a debuff, a trail, a reflect), not only add stats.

## The Chronicler star

Every map with quests has a Chronicler star in map mastery, earned once per account when one character completes all of
the map's story and side quests. It gives +4% drops and +5% base and job EXP on that map, and counts toward mastering
it. deploy/stars/build.py lists each map's quests from the act's quest list.

- Give every new map enough quests to make the star worth chasing: a story quest or chain and a few side quests.
- Dailies, bounties and repeatables don't count toward it, so keep the map's one-time quests distinct from its
  repeatables.

## Events and rewards

- **Frequency:** a player should see a map's event at least once in a normal session. About hourly is the default for
  timed events, but see Keeping maps from feeling samey for other triggers.
- **Length:** 10-20 minutes, and the event cleans up everything it spawned when it ends.
- **Rewards:** events pay several tokens or rewards per run, not one. The Act 1 baseline is up to about 4 tokens per
  run, with a bonus for a clean run.
- **Shops:** price event shops against the real earn rate. If an event runs more often or pays more, raise shop prices
  to match.
- **No ranged pressure:** extra monsters from an event follow the same ranged limits as the map.
- **Bonus:** a small EXP and drop boost (about 20%) during the event is fine, but it shouldn't be the main reason to
  show up.

## NPC, quest and chest placement

Place NPCs from the map's minimap so they spread out and pull players around the map.

- No more than 2 NPCs within one screen of each other.
- Each warp gets at most one main NPC. Many warps should get none.
- The main quest giver stands at the map's hub (a junction, a camp, a central building), not at the entrance. In the
  Briarwood it's the entrance on purpose: Ranger Linnet's cut starts there, and the first ribbon is in sight.
- Quest givers stand near the zone their quest uses.
- Put chests and lore in dead ends and remote corners, so exploring pays off. A boss's lair is a good place for the
  map's best chest.
- Keep NPCs and chests at least 5 cells outside spawn boxes. Two of the Bitter Wells lie in a den on purpose: what
  sleeps around a well is one of the signs that tell it from the others, and an interrupted draw costs nothing. So do
  the Valley of Kings' tombs, which are only walked up to or fought over, and the first four statues of the Kings'
  Road: kneeling among the dolls is the point. Strangler's Path's beacons, mandrakes and torn pages lie among its
  monsters, and lighting or pulling one unseen is the quest. The Briarwood's ribbons and nests lie in its tunnels, and
  take a click or a moment without a Quillback near. The Webwood's cocoons hang in the Imps' grove, its trail follows
  the paths the Moths drift over, and one cache lies behind the knight: each takes a click or two. The Spider Grotto's
  captives hang among its monsters because cutting them out of there is the map's own trick, and its diggers' tools
  lie in Venomhide's tunnel. Squire Dalla stands in the Grandweaver's cavern, who starts nothing. The Sinkmire's
  frogs, mud and two caches lie among its monsters: the Toads and Bears roam all of it, and the Hydras hold the
  islands. Benno stands by the gate to warn whoever comes in of the mud. The Overgrown Ruins' old statues stand among
  the Vine-Choked ones, which is what they're mistaken for, its salvage lies where the canals are, and Corin's three
  raiders and their tents are in the Dig, because walking in there is the quest. Willa's pond is where the raiders
  come, and its offerings lie behind the Idol. The Sunken Archive's lecterns and hymnals stand among its monsters: a
  sentence is meant for what's around its lectern, and a hymnal takes a moment. Its two caches lie at the back of the
  Inklings' rooms. The Wreckers' Coast's beacons have their guards around them on purpose, and one of its wrecks lies
  near the camp's edge. Smugglers' Cove's kegs and racks stand among its monsters, who are what they're for, and
  Brannock is chained up there, which is his quest. The Shipgraveyard's crates and trunks lie on the loose wrecks among
  their monsters: getting them out in 20 seconds is the map's own trick. The Drowned Isle's
  cannons stand among their Gunners, and Teodor's three things among the Pilgrims who stare at them. Two of the Drowned
  Temple's bells hang among the Hoppers and the Abbesses, because running past them is the quest, and two of its fonts
  stand where the Font Spawn they send out are. The Rootdeep's burrows are the Moles' own, and stopping one among them is
  the quest. Bashir's five tools on the Descent lie among the Drudges and Hounds, two of them under cracks:
  getting them out of there is the quest. The Descent's Chronicle Tablets and its Sealed Vault are older than its
  zones, and take a click or two. Vex lies under a hall among the Ash Drakes, which come to every stone that's moved,
  and the vaults' chests in the Sanctum stand where the Mimics walk. The Tyrant's
  Throne's three dry stones rise among the Knights, because that's where he fights. In the Fall of Glast Heim the Stable
  Hand, the White Knight, Khalitzburg, the feed boxes and the seals stand in their halls among the guests and guards:
  nothing starts before the player says so, and the halls stay empty once they're cleared. In the Tomb of Remorse the
  oaths and the graves stand among its creatures, because standing there while they come is what they ask for. In
  Everyone in Their Places the people stand along the creatures' way, which is the point, and time stands still while
  they're moved. In Five of You the brake and the keys are plates to stand on among the creatures, with no click.
  In Thanatos Tower the last room's statues stand alone on five arms, away from the fight, and he comes to the one that breaks.
  In House Rules nothing is on the board but what the players' own square brings, and its door, dice and offers come and
  go with it. In Thor Military Base nobody attacks while there are people to talk to, and they're gone once somebody
  does. The microphone stands in the last fight on purpose, beside the general's chair, and one click in it is enough.
- On a dead-end map with one warp, make the route itself the journey: put NPCs along the way, not all near the warp.
- The camps are the exception to the spacing above. Players come there for the services, so everyone stands in one ring
  around the fire, fountain or lantern, in the same order and on the same cells in every camp: the services by the fire,
  the leader and boards north, the market northeast, the workshop east, travel southeast, expeditions southwest,
  training west and the keepers northwest. Players arrive at 80, 74, just south of the fire. A new NPC joins the side
  its job belongs to in all of them (deploy/test_camps.py). Players can get on the seats around the fire: a seat's cells
  are open and as high as its top.

## Audits

**Drops**

1. Every drop has at least one use: crafting, a quest, a shop or selling well.
2. No item is named after an official RO monster. Common words like fang, tail or shell are fine, but official proper
   names are not.
3. Bosses and new monsters use custom drop tables only.
4. Each monster has one signature material with at least two uses.

**Names**

- Custom monsters, bosses, items and NPCs never borrow official RO names, even when they use official sprites. King
  Schmidt, Khalitzburg and the White Knight in the Fall of Glast Heim keep theirs: it retells that castle's last night.
  So does Thanatos in the Tomb of Remorse, whose story it is.
- Check that a new name isn't already used on another map or for one of your existing items.

**Quests**

1. Search all NPC scripts for the IDs of every monster and item the change touches.
2. Point quests for moved monsters to their new maps, and update item names in dialogue after renames.
3. Update quests that relied on a converted rare spawn: raise counts, lower rewards.
4. Update the portal guides, and write the map's walkthrough for the Wiki (portal/src/wiki): a page for players who just
   want to know what to do. It says where to go and who to talk to, with coordinates, what to hunt and where it drops,
   the answers to puzzles and choices, and how each boss fights, with pictures. Answers stay folded as spoilers (DESIGN.md's
   Wiki entry says what is one). Give each quest and boss a heading with its name, and take them off
   portal/test/wikiMissing.json.
5. Test every new or changed quest from start to finish on a fresh character.

## Keeping maps from feeling samey

The Act 1 overhauls share one skeleton: map-wide filler plus zones, an "Old" mini-boss and a three-phase boss, a unique
elite trait, an hourly 15-minute event paying 4 tokens to an identical shop, a 6-step kill-count story quest and four
side quests. Each piece is fine. Repeated on every map, they make the world predictable. Use these rules to break the
pattern.

Samey means repeated gameplay as much as repeated looks. A kill-count quest with a new monster's name, or a
collect-for-tokens event in new scenery, is the same content again. Judge variety by what the player does (fight,
defend, chase, gather, search, choose, find the way, solve), not by names, art or story.

### 1. Start from one sentence

Before picking monsters, write the map's pitch in one sentence: what makes it unlike any other map. Examples: "snakes
live in the snow because of the hot springs" or "the gang is feeding the giant mole to ruin the farm." Every system on
the map should serve that sentence. If a feature doesn't, cut it.

### 2. Give each map one signature mechanic

One mechanic players remember the map by, never reused elsewhere. Act 1 examples: the Mire Kappa's bow, Amber Egg Sacs
that hatch if ignored, Rock Adders that slow away from the springs, Mirefen's war drums, the Whiteout's Chill. Check the
registry before choosing.

### 3. Rotate the formats, don't fill every slot

Not every map needs every feature. Each map should skip or change at least two of these:

| Slot          | The default                                  | Ways to vary it                                                                                                                                  |
|---------------|----------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------|
| Event trigger | Hourly, 15 minutes                           | Day or night only, triggered by players (kill a totem, ring a bell), weather, a rare event every 3 hours that's bigger, or no event at all       |
| Event type    | Collect or defend for tokens                 | Escort, hunt one target, survive, solve a puzzle, a procession to intercept, a race, an environmental hazard                                     |
| Rewards       | Map tokens and an identical shop             | A shared regional currency, direct item rewards, a crafting material only the event gives, a cosmetic set built over several maps                |
| Bosses        | Mini-boss plus a three-phase boss on a timer | A boss summoned by ritual, a roaming boss, a pair fought together, an ambush, a stationary boss, a boss with a choice at the end, no mini-boss   |
| Elite trait   | A new trait per map                          | A shared regional trait, or none, with a unique trait saved for the maps where it matters                                                        |
| Story quest   | 6 steps of kill counts ending at the boss    | An investigation, an escort, a choice with consequences (like Wolfrun's Mercy or Bounty), exploration, a puzzle, a quest that spans several maps |
| Side quests   | Four per map                                 | Two strong ones, a repeatable bounty, a hidden quest found by exploring, or a chain that continues on another map                                |

### 4. Vary the pace

Mix the feel of maps across an act:

- A calm map with fewer monsters and more exploration (like the farm).
- A dense grinding map with high map-wide counts.
- A short, intense map built around one hard zone.
- A puzzle or route map where finding the way is the challenge.
- A hub-like map with a camp, traders and a safe area.

No two maps in a row should share the same pace.

### 5. Vary names and characters

- No more than one "Old" mini-boss per act. Act 1 already has Old Tusker and Old Greyback.
- No more than one "Mother" or "Queen" boss per act.
- Vary NPC roles. Act 1 leans on hermits, groundskeepers and fishers. Try a rival adventurer, a merchant with an agenda,
  a child, a monster that talks, or a ghost who lies.
- Vary boss lairs and chest spots. Not every Silver chest should sit in the boss's hut.

### 6. Use the act's shape

Plan an act's maps together, not one by one. Spread mechanics, events and paces across the act, and let a few threads
run through several maps, such as a villain glimpsed early, a currency earned everywhere, or a set collected piece by
piece. A third-class area (Emberfall, the Glassfall, the Tidefall and later ones) counts as an act here. A map built on
an earlier one (Emberfall Road is the Greenwood Road after the fire) shares its story, not its design: it never reuses
its source map's signature mechanic, event type, elite trait or boss format.

### 7. Vary what the player does

Every quest, event and reward loop has a shape, whatever its story. Pick shapes from these lists and record them in the
Format registry, so repeats show up before they're built.

**Quest shapes**

- **Hunt:** kill a number of monsters, or one named target.
- **Gather:** collect drops, or pick things up from the map.
- **Deliver or fetch:** carry something between people or places.
- **Escort or protect:** keep someone or something alive along a route or in place.
- **Investigate:** find clues, question people, work out who or where.
- **Explore:** reach places, find hidden spots.
- **Puzzle:** work out an order, a pattern or a riddle on the map.
- **Choice:** pick a side or an outcome that changes the reward or the map.
- **Timed or unseen:** beat a clock, or get through without being seen or hit.
- **Craft or repair:** make or mend something from what the map gives.

**Event shapes:** defend, escort, intercept, hunt one target, survive waves, gather or harvest, race, follow a trail,
puzzle, environmental hazard, or a choice between two outcomes.

**Reward loops:** map tokens and a shop, a regional currency shared by several maps, direct item rewards, a crafting
material only the event gives, a set or collection built across several maps, or an unlock (a shortcut, a service, a
new area).

- A story quest uses at least three shapes, and no more than half its steps are hunt or gather.
- A map's quests, story and side together, use at least three shapes, and its side quests don't share a shape.
- Within an act, an event shape, a story-quest structure or a reward loop appears on at most two maps, and never on two
  neighboring maps.
- A quest that has players work something out from what they read or hear keeps those clues, word for word, in its quest
  log entry, so nobody has to walk back or take notes. If the clues are gathered during the quest, finding the last one
  gives a second entry that lists them, and finishing the quest removes it. Clues that change from run to run may live
  on the object players have to visit anyway, as the Coral Sanctum's bells list its song.
- No quest makes players wait for something they can't start themselves: a random event, a clock or a chance meeting.
  Whoever takes the quest gets a way to set it off, such as a marked place that springs the ambush, a rope that calls
  the boss, or a monster that always drops what the event drops. The event may still count, or be the faster way. A
  cycle of a few minutes, like the Stormtide Coast's tide, and a boss that players can summon at its gravestone are
  fine.
- A mistake never takes back a step that's done. Each step is kept in a character variable, through deaths, teleports and
  logouts, and what a mistake costs is over within seconds, like the Unlit Forge's blank tag, which slips off for 10.
  Nothing catches a player through a wall or before they've seen it look. Only one short stretch that's a single feat,
  like the way between two marks in the Brood Chamber, starts over.
- Everything a quest sends players across a map to interact with is marked on the minimap while it's still to do, and
  the mark goes when it's done. An NPC or object gets a `questinfo QTYPE_CLICKME, QMARK_PURPLE` line, whose condition
  can depend on the time or on other players (QuestMarks in acts.txt checks it every two seconds). A bare spot or
  something that moves gets `viewpoint` or `viewpointmap`, sent again for players who load the map later. Only a quest
  whose puzzle is finding the place leaves it unmarked, and it says so in a comment. A map event's objects and rewards
  are marked the same way, for everyone, while the event lasts.
- Before reusing a shape, check the Format registry for the act and the one before it, and prefer the shapes they used
  least.
- New names, art or story on a repeated shape don't count as variety.

## Variety registry

Check this table before designing a map, and add a row when one is done. A new map shouldn't repeat a signature
mechanic, event type or elite trait already listed here.

| Map               | Signature mechanic                                                                                     | Event                                                                        | Elite trait                              | Bosses                                                      |
|-------------------|--------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------|------------------------------------------|-------------------------------------------------------------|
| Greenwood Roads   | Overgrown monsters, caravan and Highwayman encounters                                                  | Caravan, Highwayman                                                          | Overgrown                                | Old Tusker, Briar Matron                                    |
| Haunted Woods     | Scares every few minutes: whispers, a girl who turns, candle paths to a cache                          | Witching Hour (a procession to lay to rest), every two hours or called early | Possessed (sheds Wisps)                  | Headless Horseman, the Hollow King                          |
| Spore Hollow      | Glowing spores and the Mycologist's Survey                                                             | Glow Bloom                                                                   | Sporebound                               | Bloodwing, Glowfly Queen                                    |
| Wolfrun Hills     | Alpha packs, and the Mercy or Bounty choice                                                            | Moonrise Hunt (free pups, cut snares)                                        | Alpha                                    | Poacher Chief, Old Greyback, Pack Leader                    |
| Moonlit Hollows   | Mire Kappa bow, the Sworn shielding the Lady                                                           | Lady's Procession (intercept an escort)                                      | Moon-touched                             | Giant Dragonfly, Deadeye Warden, Crypt Warden, Moonlit Lady |
| Rotwood Den       | Egg sacs that hatch if ignored                                                                         | The Shift Bell (hold it against five waves)                                  | Broodcaller (lays eggs)                  | Delver Foreman, Brood Queen                                 |
| Fallowfield Farms | Moles that pop up under whoever walks                                                                  | Harvest Raid (catch thieves running off with sacks), half past               | Fattened (spills potions)                | Rook, Furrow                                                |
| Mossgate Gardens  | Five beds, each with one seed that suits it, and Nutthieves stealing potions                           | The bloom (players fill all five beds); no schedule                          | Thornclad (throws melee damage back)     | The Hoarder, the Thornmother                                |
| Adderstone Gulch  | Chill that builds up in the cold and clears at springs and fires; adders stiffen away from springs     | Whiteout (carry embers to snowed-in travelers), quarter to                   | Rimebound (chills)                       | Whiteface, Rimecoil                                         |
| Mirefen           | War drums: a Reedcutter runs to wake the village unless it's stopped or the drum is cut                | Mirelights (follow the lights that wait to caches); 150 kills on the map     | None                                     | Shrineback, Vashk                                           |
| Hangman's Grove   | Hanging Trees that only move while nobody's looking at them                                            | None                                                                         | None                                     | The Hangman                                                 |
| Emberfall Road    | Two of a kind that touch for too long in a fight melt into one, up to five                             | None                                                                         | None                                     | The Slag Tusker and the Emberweaver                         |
| Emberfall Hollow  | A fire that walks a loop of the map and leaves what it passes Charred                                  | None                                                                         | None                                     | Kindled Queen                                               |
| Forgefall Crater  | The bellows: fire down the tunnels every 90 seconds, except in the cold vents                          | None                                                                         | None                                     | Ashwing, the Heartfire                                      |
| Sunscorch Flats   | Mirages: 1 HP copies of its monsters that never move, among the real ones; a desert day of 80 minutes  | Noon Glare (find 3 real caches among 10 glints), every 80 minutes            | Sunscorched (leaves fire; six maps)      | Sunback Packleader, the Dune Wyrm                           |
| Whistling Spires  | Eight roosts players shake for a flock; empty them all and the boss comes                              | None                                                                         | None                                     | Spirewing, called by the players                            |
| Embalmer's Crypt  | Seven sealed chambers, each opened for good by the right one of four jars                              | None                                                                         | Embalmed (wraps move on unless burned)   | Jackal Lord; Tomb Guardian and the Embalmer, called         |
| Chittering Canyon | Noise: what each player kills, and how fast, adds up until a swarm comes for them                      | None                                                                         | None                                     | Scythe Matriarch, Canyon Chimera; the Chirring Elder        |
| The Burrow F1     | Waste rolling down marked lanes, for players to sidestep and lead monsters into                        | None                                                                         | Hivebound: sprays whoever's near with alarm when it dies | Crimson Moth                                                |
| The Burrow F2     | A scent players put on: it decides if the Soldiers ignore them, hunt them or take them for a queen     | Nuptial Flight, every 2 hours: catch five young queens on their way out      | Hivebound                                | Broodmaw, the Hive Regent                                   |
| Windswept Wastes  | Gusts that push everyone downwind, with shelter behind any rock                                        | The Tempest: longer gusts, sand spouts and a drake, at random every 75 to 105 minutes | Sunscorched (shared)                     | Galefang, the Gale Serpent, which runs a loop               |
| Mirage Oasis      | Ten pools of which four are false, and which four changes                                              | None; the act's bounty board stands here                                              | None                                     | Grand Toad, Old Sawtooth; the Oasis Leviathan, called with bait |
| The Bitter Wells  | Five wells drawn bucket by bucket, richer and worse the deeper you go                                  | None                                                                                  | None                                     | Deepdrinker, pulled up by the fifth bucket                      |
| Valley of Kings   | Eight squads that walk the roads, fight as one and guard each other while they stand together          | Race to the Tomb, hourly: beat a crew to a tomb's Hoard                               | Sunscorched (shared)                     | Tomb Champion, Pharaoh's Shade; the Tomb Hierophant at the head of a squad |
| The Kings' Road   | Statues that tell you to kneel, and make you pay for standing                                          | None                                                                                  | None                                     | The Last Vizier, who orders kneel and rise                                 |
| Sun King's Descent F1 | Cracked ceilings that fall on whoever stands there, monsters too                                       | None                                                                                  | Sunscorched (shared)                     | None                                                                       |
| Sun King's Descent F2 | Smoke that hides you: Drakes that haven't noticed you take double damage                               | None                                                                                  | Sunscorched (shared)                     | Molten Salamander, its lines of lava and its dive                          |
| Sun King's Descent F3 | Vents that go off in a fixed order to walk through                                                     | None                                                                                  | Sunscorched (shared)                     | Cinderhorn, which charges and speeds up the vents                          |
| Sun King's Sanctum    | Vaults of five chests: one real, two that bite, and lids that give them away                           | None                                                                                  | None                                     | The Sun King: a light to hide from, and mirrors that turn it on him        |
| Strangler's Path      | Thorn walls that grow across the paths behind players, for them to cut or go around                    | The Choking, every 90 to 120 minutes: reach a flower through a closing maze           | Junglebred (shared)                      | Briarhide; the Green Shadow, which players track                           |
| The Briarwood         | Every tenth kill grows thorns where it fell, which hurt both sides                                     | None                                                                                  | Junglebred (shared)                      | Briarking Hob, who heals in his own thorns                                 |
| The Webwood           | Webs that call every Weaver near them when touched, burn quietly, and hold the Weavers too             | None                                                                                  | Junglebred (shared)                      | The Cocooned Knight, a puppet with strings to cut; no mini-boss            |
| The Spider Grotto     | Captives to cut free, who fight beside you for a minute; egg sacs that are safe only if left alone     | None                                                                                  | Junglebred (shared)                      | Venomhide, who rolls down its tunnel; the Grandweaver, who shuts her cavern |
| The Rootdeep F1       | Holes that dead Rootborers leave behind link the floor, for players and for the boss                   | None                                                                                  | Junglebred (shared)                      | Elder Rootworm, chased from hole to hole                                   |
| The Rootdeep F2       | A beat every 30 seconds: monsters heal and hang slack, players rot unless they stand on clean ground   | None                                                                                  | Junglebred (shared)                      | Grave Collector; the Rotheart, whose room is the fight                     |
| The Deep Jungle       | Blood debt: 20 kills of one side buy the other's truce, one blow ends it, and the wronged side sends hunters | Night Raid, after 150 deaths in the war: march on the camp or hold it                 | Junglebred (shared)                      | Warboss Grukk; Chief Ironhide, who heals from his totems                   |
| The Sinkmire          | Mud that catches whoever stands still in it for 3 seconds, players and monsters alike                        | None                                                                                  | Junglebred (shared)                      | Mire Hag, who makes more mud and hides behind a wall of it                 |
| The Overgrown Ruins   | Four linked sluice gates: empty one canal for its salvage and flood the next, which slows players and softens monsters | None                                                                                  | Junglebred (shared)                      | Captain Sella, who steps out of her smoke; the Mossbound Idol, which changes element |
| The Sunken Archive    | Words from kills make sentences at lecterns that put to sleep, burn or enrich a kind of monster                        | None                                                                                  | Tidecursed (shared)                      | The Late Librarian, who says a sentence of his own                                   |
| The Wreckers' Coast   | False beacons that strengthen the wreckers around them until players put them out                                      | A Sail in the Dark (guide a ship past four headlands), twenty past, or signaled by players | Tidecursed (shared)                      | The Lampwing, which lights the beacons again; the Keel Widow, who only comes when a ship is lost |
| Smugglers' Cove       | Powder kegs any hit lights: they hurt both sides and set each other off, and players carry and place their own         | None                                                                                       | Tidecursed (shared)                      | Quartermaster Rusk, who rolls kegs that hurt him too; Captain Saltbones, who lights the hold     |
| The Shipgraveyard     | Loose wrecks that go down after twelve kills aboard, with their holds open for 20 seconds                              | None                                                                                       | Tidecursed (shared)                      | The Wreckmonger, who hauls people in, sells half the deck and trades on as a ghost               |
| The Drowned Isle      | Four cannons that fire at the road, until players take one and pick where it fires                                     | None                                                                                       | Tidecursed (shared)                      | The Hymnbreaker, who silences everybody around him; a cannon reaches him                         |
| The Drowned Temple F1 | A dirge that makes the whole floor hit harder and walk faster, until players silence two of its three singers          | None                                                                                       | Tidecursed (shared)                      | The Belfry Gremlin, which stuns with a bell and leads the dirge itself                          |
| The Drowned Temple F2 | Six fonts that heal the monsters around them while they're foul, and players once they're clean                        | None                                                                                       | Tidecursed (shared)                      | The Font Devourer, which every foul font on the floor heals, and which comes early to clean ones |
| The Tyrant's Throne | A tide that rises from the throne in rings, slows and hurts players and heals monsters, and that a Herald's horn raises | None | Tidecursed (shared) | The Drowned Tyrant, an MVP with four stages: a trident, high tides with three dry stones, whirlpools, and a tide that stays |
| Glassrain Flats   | Mirrors players turn to choose which of six places the sunlight ends on, where monsters are dazzled    | None                                                                         | None                                     | Glasshide Mammoth, Glassmaw                                 |
| Glasstorm Wastes  | Lightning leaves glass spires that players shatter beside their enemies                                | None                                                                         | None                                     | Old Stormfang, the Glasstorm Serpent                        |
| The Sealed Tomb   | A warded boss walks the maze after the nearest player                                                  | None                                                                         | None                                     | The Sealed King                                             |
| Rotmire Mangrove  | A rot that spreads from ring to ring along a chain, for players to cut back or farm                    | None                                                                         | None                                     | Old Mudjaw, the Drowned Banyan                              |
| Stormtide Coast   | The tide turns every 6 minutes and swaps which monsters are out                                        | None                                                                         | None                                     | Ironclaw, Keelbreaker                                       |
| The Coral Sanctum | Four bells with an effect each, and a song in an order learned from dying Tide Oracles                 | None                                                                         | None                                     | The Gorgon Matriarch                                        |
| Wakeful Heath     | The killed get up again, angrier and richer, unless fire or holy light ends them                       | None                                                                         | None; elites are the ones that stay down | Thrice-Hanged Jack                                          |
| Burdened Fields   | Souls that cling to their killer: more EXP and drops, more damage taken, and a place to lay them down  | None                                                                         | None; an elite leaves three souls        | The Toll-Taker                                              |
| Listening Shore   | A chain of kills that wakes the sleepers in the sand                                                   | None                                                                         | None                                     | Captain Hark                                                |
| Pale Crypt F1     | Six ledgers, each a gift with a price, three held at once                                              | None                                                                         | None                                     | The Black Broker                                            |
| Pale Crypt F2     | Two pans the killed drop into: even pays, and the side that falls behind gets angry and sends for help | None                                                                         | None                                     | The False Chooser                                           |
| Windscar Adrift   | Flights between islands; every landing knocks what is near it flat                                     | Ring Run, a race over the flights against medal times; started by a player   | None                                     | The Unmoored                                                |
| Cloudbreak Coil   | Two armies that fight each other, and a banner that makes one of them yours                            | The Long March, an escort of one army's column; started by a player          | None                                     | Hollowhorn                                                  |
| Rimeholt Asunder  | Monsters slip at half HP, and the next hit slides them into walls, each other or the sea               | The Rimesmith's Blocks, a sliding puzzle; started by a quest                 | None                                     | The Coldest Guest                                           |
| Vault F1          | Twelve halls, each under the rule of one of six relics, for monsters too                               | The catalogue, one feat for each relic, then one a day; always on            | None                                     | The Armsbearer                                              |
| Vault F2          | A voice orders three kills: obey, or do it backward for more and a hunter                              | None: the orders never stop                                                  | None                                     | The Seat-Taker, called by sitting in its chair              |
| The Unlit Forge   | Five stations to break, two at a time; each takes one thing from every monster until it's repaired     | The Commission, a craft relay where the order matters; started by a player   | None                                     | Piecework                                                   |
| The Restless Hall | Weapons the slain leave standing: take one and know what they knew for a minute, or another of them does | The Feast, a truce of 4 minutes to trade and listen in; started by a player  | Twice-Armed (another one's weapon)       | The Third Bench                                             |
| The Forge's Heart | Strike an anvil: the valves between five chambers turn over, and 4, 8 or 12 monsters come through        | None: the map is one, and nothing in it runs on a clock                      | None                                     | The Last Order                                              |
| The Loose Roots   | What touches a monster first decides what it hardens against; snares, thrown gravel and bursting young touch first | None: nothing in it runs on a clock                                          | None (the first touch is every monster's) | Stitchbeak                                                  |
| The Two Vales     | One valley twice, by day and at dusk: what falls in one leaves a soft copy in the other, and what is done in one has always been so in the other | None: nothing in it runs on a clock | None (the first touch is every monster's) | Twain |
| The Raising Ground | Six sites that whoever brings three stones decides: the crew's work against you, yours for you, for ten minutes | Topping Out: two towers race to twelve stones, started at a bell by anybody | None (the first touch is every monster's) | The Overseer |
| First Drafts | Every twelve that fall bring the kind back a draft better, in looks, level and pay, up to fair copies, then it starts over; a pile of drafts marks it up or rubs it out | None: nothing in it runs on a clock but three quiet minutes, which slip a draft | None (the first touch is every monster's) | The Master Copy |
| The Gnawed Heart | Bites: the floor near a player shakes and is gone for two minutes, softening what stood there; bulbs from everything grow it back as floor that heals | None: the bites follow players and never stop | None (the first touch is every monster's) | The Gnawer |
| The Standing Sea | Stand still and everything close stops: hits pile up on it and land at once when it goes on, and stopping a creature halfway breaks what it was about to do | None: nothing in it runs on a clock | Early (nothing stops them, and everything near one stops when it falls) | Landfall |
| Tarry | Fourteen people stopped halfway through something: give one a second that a creature dropped, and what they do hits, drags or stops what is around, and sets off the next one | None: chains start when a player gives somebody a second | Early (nothing stops them, and everything near one stops when it falls) | The Grand Finale |
| The Splash | Everything lands twice: each blow, a player's or a monster's, falls again on the same spot four seconds later, so fight where the crowd will be and leave where you were hit | A rope that a player cuts, once an hour: a farm comes down on everybody for three minutes, and its wrecks can be searched | Early (nothing stops them, and everything near one stops when it falls) | Aftershock |
| The Backwater | Two waters: what wades in the gold grows an age older, tougher and worth more, and in the silver an age younger. Four families in three ages, so where you fight decides what you fight | A wheel that a player turns, once an hour: for three minutes the gold is everywhere | Early (nothing stops them, and everything near one stops when it falls) | Someday |
| The Last Second | Things go back: a creature leaves an image where it is first hurt, and near a third of its HP it is back there, whole, unless somebody has walked through the image. A player who would be killed goes back five seconds, once a minute. Every twelfth small one a player kills strikes the hour, and stops what is around | None: nothing in it runs on a clock, although it is one | Early (nothing stops them, and everything near one stops when it falls) | The Escapement |
| The Long Desk | Small gods with followers that shield and heal them, and a ring of ink that a player runs around whatever should be cut off from the rest: step in a puddle, and be back where the line starts within twelve seconds | None: nothing in it runs on a clock | Devout (when a god falls, one that still stands by it takes its place) | The Front-Runner |
| Folio | A hat is a job: a nurse's cap heals, a bailiff's helmet shields and a crier's hat calls for more, whoever wears it. They fall off, and a player can put one on or hand it to a monster, which works for them then. Spinebiters that can't be hurt at home until somebody shuts the book behind them, and pairs of Bookends that halve every blow between them | An auction that a player rings in, once an hour: three lots for zeny, against four bidders with a habit each | Devout (when a god falls, one that still stands by it takes its place) | The Registrar |
| Underfoot | A thread: pick up a loose end and walk right up to up to five monsters, and half of what hits one of them gets through to the others, whatever their armor. So the tough one goes on the same thread as the soft one. Thieves that run for the nearest mouse hole with the loot, change that rolls away and spills a coin a hit, and a small god who's never where it was hit | None: nothing in it runs on a clock | Devout (when a god falls, one that still stands by it takes its place) | The Loose End |
| The Bottom Drawer | A family: four to six of them share a home, and whoever falls leaves the others its strength, its letters and card, and what it could do (fire, reach, a grudge, a coat). So it's about who goes when, and the last one has everything. A forged will has it left to the player instead | None: nothing in it runs on a clock | Favorite (it inherits everything alone) | The Executor |
| The Inkwell | A vote: every minute a motion, on which whoever's alive votes, and what's carried is a rule for everybody there until the next one. So it's about who you beat, and when. Some tell the others how to vote, some keep them from it, and one comes for whoever's the loudest | None: the votes come round every minute, whoever's there | Honorable (it has three votes) | The Quorum (MVP) |
| Evenfall | The low sun: every shadow falls to the east, and whoever stands on a creature's pins it. One in each pack is Hallmarked and brings a blow down on its own friends as well as the player, so the thing to do is to stand in the middle and walk out in time. One heals from others' shadows, one drops onto the player's, one can't look away from the sun, and in a building's shade nobody has a shadow | None: it's always the last hour of the day | Finished (the few that the smith ever finished) | The Weathercock |
| The Hammermill | Running water that carries whatever is in it under three hammers that never stop: climb out at the gap right before one, and the pack behind you rides on and comes out Struck. One is too light for it, one swells until it's too heavy and is knocked flat by a blow, one pulls the player into it from the other bank, one holds them in it, and one wades. The bosses are two, with a turning bar between them, who have to sit down within 20 seconds of each other | None: the hammers never stop, one every five seconds each | Finished | Fenja and Menja |
| The Long Game (Waystone guardian's arena) | A chessboard of 64 squares: the squares the guardian's piece can take are marked before it moves, and off the board isn't safe either | None: the guardian moves every 16 seconds, and every 12 near its end | Early, among the monsters it calls | Stalemate |
| The Blank Page (Waystone guardian's arena) | A sheet of paper with nine fields that the guardian forgets one after another: a blank one hurts, and standing on the name in its middle brings it back. So the ground runs out unless somebody goes where it hurts | None: the guardian forgets every 16 seconds, and every 12 near its end | Acting, among the monsters it calls | Nobody in Particular |
| The act instances (five) | The run's objective, one of nine, on a plan of the map's own: a lake to go around or cross, a straight procession with two wings, coral stacks with a way between any two, a round hall with four blocks, a climb in three steps | None: a run starts when the player says so | None | Rootmother, Tomb Lord, Reef Horror, Head Jailer, Hoardmother |
| The Fall of Glast Heim (instance) | The four people a player saves or loses fight in the last room, on whichever side that puts them | None: each hall starts when the player says so | None | King Schmidt |
| The Tomb of Remorse (instance) | Nine parts of one man: one of three to take along in each of three places, as a boon, and the two left stand in the last room with what was turned down | None: every part waits for the player | None | Thanatos |
| Everyone in Their Places (instance) | A street to defend with ten townspeople whom the players put on chalk circles: each does their own thing to what comes past, and sets off whoever stands close | Three waves down one street, each started by a player | None | The Latecomer |
| Five of You (instance) | A minute that starts over, in which everybody who was there before does the same again: hold a gate, clear a heap and turn two keys for yourself | None: the player starts every minute, and its creatures come at the same seconds each time | None | Overtime |
| Thanatos Tower (instance) | Seven floors to clear, four of them in an order each run draws, and what hurt on each comes back with the last boss in the same order | None: every floor waits, and four statues wake a boss each when the players say so | None | Thanatos |
| House Rules (instance) | A race over a board of painted squares: take one of two dice, which gives the other to an opponent who sometimes goes farther than it may, and deal with what's on the square | None: every turn waits for the players to pick a die and walk | None | The House |
| Thor Military Base (instance) | An enemy's base where nobody attacks: put an end to two of four things that keep it going (find who's hiding in bed, spoil a stew but not too much, carry a flag past two sentries, shut five valves as the steam goes by), and the two that are left help the last boss | None: it waits until two of them are done | None | General Muster |
| The Proving Hall (instance) | Everything is as heavy as the player: a weigh-in first, then trials on four floors, each with its own rule, from holding a flag to remembering an order | None: a trial starts when the player walks onto its floor | None | None |
| The World Root (instance) | A root's tip that only grows on what dies next to it, so where a fight happens decides how far the floor goes; then one of four things to a ground: a knock at every bend, jars, a ceiling that washes everything to the tip, a second that sticks and stops a crowd where it stands | None: nothing in it runs on a clock but the bursting ceiling and the sticking second | None | A boss from the lands above every fifth floor, which the fed root grabs; the Other End every 25th |
| Reckoning Ring    | The ground bursts where each player stood, and up to three vows the player swears before a boss fight  | None                                                                         | None                                     | Any third-class boss, called back one at a time             |
| The West Chamber  | One fight against yourself: your class, skills and gear, in a copy only you can enter                  | None                                                                         | None                                     | The casting of whoever comes in, once                       |
| Gathering Garden  | Plants that each want a certain neighbor, compost and way of picking, worked out by trying             | None: plants take 8 hours, wait forever and never die                        | None                                     | None; nothing in it fights                                  |
| Training Grounds  | Dummies that count what they take, and one that counts what it deals                                   | None: a test runs for 30 seconds, whenever somebody starts one               | None                                     | None; the dummies stay where they are                       |

**Already overused in Act 1**

- "Old" mini-bosses (2) and "Queen" or "Mother" bosses (3).
- Collect-for-tokens events with the same shop (Bronze Key 8, Silver Key 20, costume 50).
- 6-step kill-count story quests ending at the boss.
- A unique elite trait on every map.
- Hourly 15-minute event timers, and four side quests on every map.

## Format registry

Record each finished map's gameplay shapes here, one row per map, and check the act's rows and the previous act's before
choosing (Vary what the player does). Act 1 shares one row, from its overhaul skeleton, until each map gets its own.

| Map                         | Event (trigger, shape)                                                                                                   | Story quest                                                                                                                                                                                                  | Side quests                                                                                                 | Rewards                                                                                                          | Boss format                                                                                                       |
|-----------------------------|--------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------|
| Act 1 (the other four maps) | Hourly, 15 minutes; mostly collect or defend, except intercept (Lady's Procession)                                       | 6 kill-count steps ending at the boss                                                                                                                                                                        | Four per map                                                                                                | Map tokens and the same shop                                                                                     | A mini-boss and a three-phase boss on timers                                                                      |
| Wolfrun Hills               | Hourly, 20 minutes; rescue and gather (free caged pups, cut snare lines)                                                 | 7 steps: hunts and a gather, three places to search, and the Mercy or Bounty choice                                                                                                                          | Six: gather, rescue, repair, deliver and two hunts                                                          | Moon Tokens and the Quartermaster's shop                                                                         | Two mini-bosses and a three-phase boss on timers                                                                  |
| Rotwood Den                 | Rung by a player, at most once an hour; survive five waves around a bell                                                 | 5 steps: find five tags, put them in order, a hunt, a run with three charges, and the boss                                                                                                                   | Four: catch a thief, gather, a hunt with a condition, and a stolen ring with a choice of whom to give it to | Swarm Amber, only from the event, upgrades worn pieces of a crafted set; no token shop                           | A mini-boss and a three-phase boss on timers                                                                      |
| Fallowfield Farms           | Hourly, 10 minutes; intercept (thieves taking sacks from four carts)                                                     | 5 steps: deliver, follow a trail, slip in unseen, a riddle about four places, and the boss                                                                                                                   | Three: search, craft and place, and a timed hunt                                                            | Direct items (Harvest Baskets for what was saved); no shop and no crafting                                       | A mini-boss, and a two-phase boss that is out of reach while it digs                                              |
| Mossgate Gardens            | Started by players, no schedule; solve and plant (one seed suits each of five beds)                                      | 5 steps: see four places, plant a seed, a mini-boss, a riddle from a journal, and the boss                                                                                                                   | Three: a timed run, a gather, and flowers cut during the bloom                                              | Unlocks by number of blooms (a shortcut, a costume, a key); no shop and no crafting                              | A mini-boss that heals until its stash is broken, and a boss that never moves                                     |
| Adderstone Gulch            | Hourly, 10 minutes; hazard and timed carry (embers from fire to fire, to five snowed-in travelers)                       | 4 steps: a timed relay, a trail to follow, a mini-boss and the boss                                                                                                                                          | Three: a gather, a hunt with a condition, and a search with clues                                           | A collection (twelve names in a guest book, with gifts at 4, 8 and 12); no shop and no crafting                  | A mini-boss on timers, and a boss that takes little damage except beside fires players keep lit                   |
| Mirefen                     | Started by 150 kills, no schedule, 10 minutes; follow and tell apart (four lights wait for you, two lead into an ambush) | 5 steps: listen at three doors, an escort, a mini-boss, the boss, and a choice of who keeps the village                                                                                                      | Three: a live capture, a delivery over three maps, and a build                                              | Direct items (Waterlogged Chests from caches); no shop and no crafting                                           | A mini-boss with a shell and short openings, and a boss whose safe spot is beside it                              |
| Hangman's Grove             | None; players call the boss when they like                                                                               | 5 steps: three interviews, a riddle in a ledger, a walk past trees that grab at you, the boss, and a verdict with a choice                                                                                   | Two: a build with a judgment (which tree), and a search                                                     | Direct items; no tokens and no shop                                                                              | A boss players call with what the map drops, who hides in a line-up they solve; no mini-boss                      |
| Emberfall Road              | None; push your luck with welds instead                                                                                  | One over all three maps, 5 steps: gather, beat a weld of three or more, walk with the fire, a name riddle from four marks, and the boss with a choice                                                        | None of its own (Emberfall has three over its maps: a hunt, a search, and a hunt with a condition)          | More from bigger welds; no tokens, no shop and no crafting                                                       | A pair that only falls together                                                                                   |
| Emberfall Hollow            | None; the fire is always walking, and players follow it                                                                  | The same                                                                                                                                                                                                     | The same                                                                                                    | More drops from Charred monsters; no tokens, no shop and no crafting                                             | A boss that walks the map behind the fire                                                                         |
| Forgefall Crater            | None; the bellows never stop, and players move from vent to vent                                                         | The same                                                                                                                                                                                                     | The same                                                                                                    | A choice at the quest's end: an ally who feeds a furnace mouth daily, or gear                                    | A mini-boss, and a boss players wake by feeding three furnace mouths                                              |
| Sunscorch Flats             | Every 80 minutes, 15 long, by the map's own sun; tell real from false (three caches among ten glints)                    | 5 steps: read three towers, dig out four plates, find the true plate among five, a mini-boss that ate one, and put six lines in order                                                                        | Three: a fetch with a choice, a repair in three stages, and a daily hunt                                    | Sun Coins from the caches and the hunt, for a stall two maps away; no shop and no set of its own                 | A mini-boss players pull off his rock, and a boss that hunts from under the sand                                  |
| Whistling Spires            | None; the roosts are full until somebody shakes them                                                                     | None                                                                                                                                                                                                         | One: four hidden places from a line about each                                                              | Richer flocks for shaking roosts, and boots from a boss players call                                             | A three-stage boss players call by emptying the map, and shake off its roost between stages                       |
| Embalmer's Crypt            | None; players start the ritual, one of each jar on the altar                                                             | 4 steps: learn one lock, find six pages, answer six riddles, and finish the ritual                                                                                                                           | Two: a ghost's five belongings behind the doors, and a hunt whose last blow must burn                       | Jars: a daily chest in each chamber, and the ritual                                                              | Two bosses in a row, and the second spills oil that burns players and him alike                                   |
| Chittering Canyon           | None; players call the swarm by being loud                                                                               | None                                                                                                                                                                                                         | Two: a walk around the map without waking it, and a hunt; plus a daily for being loud on purpose            | A cape that makes you quieter, and Sun Coins from the Elder                                                      | A boss with three heads that wake one by one, and one that comes to noise                                         |
| The Burrow F1               | None                                                                                                                     | One: hold four stops for a mapmaker                                                                                                                                                                          | One: a feast with a condition                                                                               | A map that warns of the next ball                                                                                | One that puts whoever stays farthest away to sleep, and that a ball can hurt                                      |
| The Burrow F2               | Every 2 hours, for 15 minutes: intercept                                                                                 | 4 parts: sneak, look, a boss, spare or burn                                                                                                                                                                  | One: five shiny things to deliver                                                                           | Two set recipes, one for each choice                                                                             | Three stages: a line, an alarm to wash off, and attacks from below                                                |
| Windswept Wastes            | Random, 15 minutes: survive a hazard                                                                                     | 4 parts: shelter from three gusts, four names heard on the wind, a mini-boss, match names to regiments                                                                                                       | Two: a race, a gather in the storm                                                                          | Storm Feathers, found only in the event                                                                          | Pulled in unless a rock is behind you, a fight on the run, dives onto marks                                       |
| Mirage Oasis                | None                                                                                                                     | None                                                                                                                                                                                                         | Four: a bet against the clock, a bait to make and a boss to call, thieves to catch, pools to tell apart     | The act's shop, three bounties a day, and a costume made from all its maps                                       | Pulled along a line, comes up out of the water somewhere else, dragged to a whirlpool                             |
| The Bitter Wells            | None; players decide how far to go                                                                                       | None                                                                                                                                                                                                         | One: find the clean well from four signs and carry its water home                                           | What's in the bucket, if you stop in time                                                                        | Bitter until somebody throws water over it, a poisoned line, three stages                                         |
| Valley of Kings             | Hourly, 8 minutes: a race against a crew that digs                                                                       | 4 parts: four clues and an ambush, a questioning with a choice, two bosses                                                                                                                                   | Three: a whole squad within 30 seconds, ten Gorgons who never turn you to stone, eight tombs to chart       | 3 Sun Coins for a race won and 1 for one lost; a map that shows the squads                                       | A cleave to sidestep; lights to stand in, a court, and a real one among false ones                                |
| The Kings' Road             | None                                                                                                                     | None                                                                                                                                                                                                         | One: six kings' names to hear sitting down, then three questions about them                                 | More damage to the dead for those who kneel                                                                      | Orders to do the opposite of, and six lights to hit in, three stages                                              |
| Sun King's Descent F1 to F3 | None                                                                                                                     | None                                                                                                                                                                                                         | Two: five tools to dig out, two of them under cracks, and spirits to put out, whose bursts hurt                   | One crafted set, and draughts against the heat                                                                   | A line of lava and a dive, and a charge that leaves it open, two stages                                           |
| Sun King's Sanctum          | None                                                                                                                     | One over the Descent's four floors, 7 parts: a trail, a rescue or not, three questions, three bosses, and a crown to take or shatter                                                                         | One: the real chest in four vaults, among Mimics that bite                                                       | A prize a day from each vault, and one unique or the other for good                                              | A light to hide from, four mirrors to turn while he can't be hurt, and statues that get up, three stages          |
| Strangler's Path            | Every 90 to 120 minutes, 20 long; get to a flower that opens far from everybody, through paths that keep closing         | Three parts: eight beacons to light, eight directions that cross at one place, and a boss to track by its prints                                                                                             | Three: pull five roots unseen, five pages that each say where the next is, and ten walls to cut                  | One crafted set with a material only the event gives; no shop                                                    | A mini-boss on timers, and a boss nobody sees until it leaps, which runs once and has to be followed              |
| The Briarwood               | None; players choose where every tenth kill falls                                                                        | One part: five ribbons that each say where the next is, then the boss who took the sixth; opens a shortcut for good                                                                                          | One: twelve quills from four nests, with no Quillback near                                                       | One piece from the boss's material, and arrows for materials; no shop                                            | A mini-boss on timers, whose ground heals him and whose players bring their own                                   |
| The Webwood                 | None; players call the Weavers to them or keep them away                                                                 | One over two maps, three parts here: six cocoons to open, a trail whose pages each say where the next is, and a boss to free                                                                                 | Three: webs to burn, a swarm to stand in for 40 seconds, and silk to gather                                      | A merchant's standing order, 50 pieces a day, and two single pieces                                              | A boss held up by strings: cut all three and he hangs limp, keep them from being mended, then kill the one who holds them, three stages |
| The Spider Grotto           | None; players choose whom to cut free and when                                                                           | The second half of the Webwood's, three parts: keep four captives alive for a minute each, three tools and a mini-boss, then the boss                                                                        | Three: a craft, a walk past the eggs without breaking one, and all eight captives                                | An antivenom of your own, two single pieces from the bosses, and a title                                         | A mini-boss that rolls and then lies open; a boss that never walks, with a mouth to cut open, clusters to break in time and three marks to stay off, three stages |
| The Rootdeep F1 and F2      | None; players fight to the beat                                                                                          | Four parts over both floors: lamps off thieves, a boss to chase, a dash between beats, and a roll of names to match with worn tags                                                                           | Three: six trips through the holes, six burrows to stop up, a craft with veins to cut in the boss fight          | Shortcuts for good, and a charm that lets one beat a minute pass; single pieces from the bosses' materials       | A chase through the holes; a bundle dropped at half HP; veins to cut and a quickening beat, three stages          |
| The Deep Jungle             | Twelve raiders walk the map to burn three piles, and players take a side by what they kill first                         | Three parts: hear both sides under truce, a rescue and a delivery, two bosses and a crate                                                                                                                    | Three: totems to break, saplings to plant and hold, a captive to walk home across the map                        | Goods from whichever side trusts you, for what the raid pays and the bosses drop                                 | A mini-boss whose help depends on your truce; a chief who heals from his totems, then throws his spear and calls warriors, then hits harder |
| The Sinkmire                | None; players and monsters try to make each other stand in the mud                                                       | None                                                                                                                                                                                                         | Two: frogs that hop away three times, and four lost things to find from directions by letting the mud take you   | One piece from the boss's material; no shop                                                                      | A mini-boss on a timer, whose own ground catches her too, with a wall to walk around at half HP                                             |
| The Overgrown Ruins         | None; players choose which canal to empty, and race the raiders to it                                                    | Four parts: a disguise, listening inside a camp, a verse about the gates, two bosses                                                                                                                         | Three: a search of all four beds, a hunt with your own face on, and telling five sleeping statues from five dead ones | Salvage from a bed you emptied, a disguise, a lasting knack with the gates, four single pieces                   | A mini-boss who turns up behind whoever stays in her smoke; a boss with a stomp, a court and a change of element, three stages              |
| The Sunken Archive          | None; players choose which sentence stands, for everybody                                                                | None                                                                                                                                                                                                         | One: tell six true psalms from three false ones by three rules                                                        | Better drops from a sentence; two single pieces, one from the boss's material                                    | A mini-boss on a timer who marks spots under players, and slows them at half HP until somebody runs to a lectern                            |
| The Wreckers' Coast         | Guide a ship: put lights out before she passes                                                                           | Three parts, and one more in the Cove: look closely, hunt, put a mark together from three pieces                                                                                                             | Two: gather (Brine Crystals, storage counts), and four beacons to put out, each guarded                               | Harbor Tokens from ships you saved, or the cargo and the boss of one you lost                                    | A mini-boss that flies between the beacons; a three-stage boss the event calls, whose shield Wind breaks                                    |
| Smugglers' Cove             | None; players set their own chains of kegs whenever they like                                                            | The coast's last part: an informant, then two bosses, each with a paper that names the next                                                                                                                  | Two: walk a man out who can't bear three blasts, and fifteen kills with kegs                                          | Fused Kegs to use all over the act, one piece from the boss's material; no tokens                                | A boss whose own trick can be turned on him; a three-stage boss who has to be beaten or fled within a minute at the end                     |
| The Shipgraveyard           | None; players sink the ships, whenever they like                                                                         | None                                                                                                                                                                                                         | One: carry five trunks off sinking ships, one at a time                                                               | Goods from a hold that you only keep if you're off in time, a minute's sale, two single pieces                   | A mini-boss who pulls people to him and puts half the room under water                                                                      |
| The Drowned Isle            | None; players take the cannons whenever they like                                                                        | Over the isle, the temple and the throne, 5 parts: a cannon's kills, broken dirges, clean fonts, a camp to read, and the boss                                                                                | One: find three unmarked things where the monsters stop and stare                                                     | A cannon's kills, a shell that keeps monsters from calling others, one piece from the boss's material            | A mini-boss who silences, and calls two guards at half HP                                                                                   |
| The Drowned Temple          | None; players start the dirge and clean the fonts whenever they like                                                     | The same                                                                                                                                                                                                     | Two: four bells in order, with more singers at each, and all six fonts clean at once for a minute                     | More damage for silencing singers, places to heal, a drink from the boss's font, a handbell and a title; no shop | Two mini-bosses: one that stuns and leads the map's own trick at half HP, and one that heals from the whole map, pulls people in and spits out helpers |
| The Tyrant's Throne | None; the tide runs a round of 4 minutes, and the boss takes it over while he fights | The same            | One: beat the boss without standing in his high tides for long | A map that stays dry for 5 minutes after the boss, a cache behind the throne, and boots that water doesn't slow; no shop | One MVP: four stages held at HP marks, three dry stones to share and use up in turn, and a last stage that gets worse every 10 seconds |
| Glassrain Flats             | None; players move the light whenever they like                                                                          | One over all three maps, 4 steps: read panes by moving the light, catch lightning on purpose, listen to the boss unseen, and lead him over three slabs without having to beat him                            | None of its own (the Glassfall has three over its maps: a gather, a trick with spires and a search)         | More EXP where the light ends; no tokens, no shop and no crafting                                                | A mini-boss, and a boss that only comes up in the light                                                           |
| Glasstorm Wastes            | None; the lightning never stops                                                                                          | The same                                                                                                                                                                                                     | The same                                                                                                    | Faster kills with spires; no tokens, no shop and no crafting                                                     | A mini-boss that draws the lightning, and an ambush after 40 spires                                               |
| The Sealed Tomb             | None; the king walks for 6 minutes after every 8 in bed                                                                  | The same                                                                                                                                                                                                     | The same                                                                                                    | A mirror menu for good at the quest's end, and gear                                                              | A boss that hunts the players, warded until led over three slabs; no mini-boss                                    |
| Rotmire Mangrove            | None; the rot never stops, and players choose where to hold it                                                           | One over all three maps, a boat whose three parts come in any order: wood cut out of rotten trees, a sail carried ahead of the tide, and a song to work out; it ends with a choice of what to tell its owner | None of its own (the Tidefall has three over its maps: a gather, a sabotage at low tide and a search)       | Better EXP and drops where the rot is; no tokens, no shop and no crafting                                        | A mini-boss, and a boss that comes when ten rings rot, and is tougher and pays better the more of them there are  |
| Stormtide Coast             | None; the tide turns by the clock                                                                                        | The same                                                                                                                                                                                                     | The same                                                                                                    | Five wrecks to search each low tide; no tokens, no shop and no crafting                                          | A mini-boss at low tide, and a boss at high tide only                                                             |
| The Coral Sanctum           | None; players ring the bells whenever they have rested                                                                   | The same                                                                                                                                                                                                     | The same                                                                                                    | A ferry between nine landings at the quest's end, and gear                                                       | A boss with a gaze that players step out of, or stop with the song; no mini-boss                                  |
| Wakeful Heath               | None; the dead get up on their own, and players choose how many times to let them                                        | One over all five maps: a trail of paper strips, 40 souls carried at once, six kills in slow time, a debt paid in one of three ways, and the boss; it ends with a choice of who keeps the list               | One: six pyres to light from one flame, which burns out                                                     | Better EXP and drops from every life a monster is allowed; pennies for ending it                                 | A boss with five lives, each worth less than the last, until it is laid to rest                                   |
| Burdened Fields             | None; players carry souls for as long as they dare                                                                       | The same                                                                                                                                                                                                     | None                                                                                                        | A load to bank at three places for EXP and pennies, worth more the bigger it is; pennies trade with the Ferryman | A boss only a heavy load calls, who steals it back                                                                |
| Listening Shore             | None; players call more monsters by not stopping                                                                         | The same                                                                                                                                                                                                     | One: four clues to an order                                                                                 | EXP and drops that grow with a chain of kills; pennies when it ends                                              | A boss that a chain of 100 calls, and that only a chain opens                                                     |
| Pale Crypt F1               | None; players choose what to sign and when to go north                                                                   | The same                                                                                                                                                                                                     | One: a gather of what the floor drops                                                                       | A penny or more every 10 kills for each bargain held; pennies trade with the Ferryman                            | A boss who comes for three bargains, and at half HP offers a chest to leave or a harder fight for twice the drops |
| Pale Crypt F2               | None; whoever is there keeps the scales, or doesn't                                                                      | The same                                                                                                                                                                                                     | None                                                                                                        | Pennies for every ten in both pans while they are level                                                          | A boss that even pans call down, and that uneven ones shield; she tips them herself                               |
| Windscar Adrift             | A race a player starts                                                                                                   | One over all of Skyfall, six parts: four clues and a question, then a choice of sides made by an escort, which the ending will remember                                                                      | One: five letters and five replies over one-way flights                                                     | Nine medals over three courses, with prizes at three, six and nine                                               | A chase from island to island                                                                                     |
| Cloudbreak Coil             | An escort a player starts                                                                                                | The same                                                                                                                                                                                                     | One: a dish from what both armies drop, served to both captains                                             | Each army's own crafting materials, for whoever carries the other's banner                                       | A duel, one against one, in three rounds                                                                          |
| Rimeholt Asunder            | None of its own: the sliding is the map                                                                                  | The same, part three: three seals broken by sliding monsters into them                                                                                                                                       | One: three ingots pushed home over ice                                                                      | A splinter the sliding leaves, twelve to an area stone                                                           | A tug of war along a ledge, over water                                                                            |
| Allfather's Vault F1        | Feats, one for each hall's rule, at any time                                                                             | The same, part four: beat the boss after it has taken two relics                                                                                                                                             | One: which of twelve relics are copies, from six facts kept in the log                                      | A stone or two for each feat, a choice of three for all six, then one a day                                      | Takes on the rules of the halls players leave open to it                                                          |
| Allfather's Vault F2        | A standing choice: obey an order or defy it                                                                              | The same, parts five and six: one order each way, then the chair. The side chosen on Cloudbreak Coil comes to help                                                                                           | One, unmarked: five old ravens, each with a few words of one sentence                                       | Rune materials for orders. The story's end pays a perk for each side                                             | Gives orders of its own, and from half HP some are false                                                          |
| The Unlit Forge             | A craft relay a player starts, against the clock                                                                         | One over the whole Forge's Heart, six parts, of which the first two are in: three boards and a question, then a walk down the line unseen                                                                    | One: a hoist repaired in three stages, each part from another kind of play                                  | A recipe book: twelve orders to find, each paying the account once a day                                         | Finished during the fight, by deliveries players can stop                                                         |
| The Restless Hall           | A truce a player calls, at most once an hour                                                                             | The same, parts three and four: which of four beds was hers, from what is in them and three facts, then the boss                                                                                             | Two: five of eight names to give to empty places, and a run with six cups that hits spill                   | A guest's trade, one material for another, and stories in three parts                                            | Five at once, who fight the way a party does and share one reward                                                 |
| The Forge's Heart           | None; players set the pace themselves, one stroke at a time                                                              | The same, parts five and six: tell her the truth or keep it from her, for good, then hold a doorway for nine strokes, then the boss                                                                          | One, unmarked: a trail of five cold patches, each seen only once the last is found                          | The story pays a perk for each answer; a trail that takes the valves to follow                                   | Can be struck down with its own anvil, the same for every class, or fought                                        |
| The Loose Roots             | None                                                                                                                     | The Unmade's, of which the first part is in: three roots to tie, and what they are tied to                                                                                                                   | Two: a lesson that counts eight kills of each kind, and an egg to carry to one of four places, ten knocks at most | Gear stones for the story; what hatches lives in the hub and gives gravel once a day; the hub itself grows with each quest | Hardens every 15 seconds against whichever hurts it more, and the ground around its nest or its own young undo it |
| The Two Vales               | None | The same, parts two and three: what four things that should not be there mean, then three sentences with a half in each vale | One: twelve things that are only in one of the two, unmarked, with a hint for the corner | Six crossings an account opens for good, each paid for with the other vale's material; a stall in the hub that trades with nobody at it; a hat | A body in each vale; every strike lands twice, and dodging both leaves it soft |
| The Raising Ground          | A race: take the stones off those who carry them and bring them to your own tower, first to twelve | The same, part four: six orders to obey, or not, for a job with the crew, then the other half of their plan | One: three questions with two answers each, and five things that can come of them | What an account answered stands in the hub, and a gate; a hat; stones for the boss's string | Builds a horn and a kiln to be broken in the fight; what players built beside him undoes his hardening |
| First Drafts                | None: the drafts run on kills, and the boss on kills and Mondays | The same, part five: five notes that can only be read once the creatures around them are good enough, then what they say | One: a worm to carry, who has to see four drafts of his own kind up close, in order | Pages that copy a card you own, or trade for stones; ink and a letter-writer in the hub | Comes back on its next draft for everybody, with one more move each time, and starts over on Mondays |
| The Gnawed Heart | None: the floor is bitten wherever players walk | The same, its last part: ask two men what they want, decide for them, beat the MVP, then talk to what's left of it. Two endings change who lives in the hub | One: a creature to feed, by what each wrong guess says about the right one | A tooth for a hat or stones; bulbs that heal; people who move into the hub | An MVP that eats its arena by quarters; players grow it back, and it hurts itself on what they grew |
| The Standing Sea | None | Two: a lesson that asks for three stopped at once and five that fall to their own pile, then the Standstill's first part: three things that hang where they should not, and a lamp that is not stopped | One: five letters in bottles, unmarked, each of which says where the next one hangs | A lamp on the hub's pier; a hat; a boss's drop for gear stones; a dish for piles | A charge nobody outruns, which only somebody standing still in the way ends; what hits the boss then counts three times as much, and he stamps when he goes on |
| Tarry | None | Two: work out what six stopped people are about to do, and see it happen, then four of them in a row; and a chain of ten, for the people who live there | None | Paper lanterns along the hub's pier; a hat; seconds made out of dust; a boss's drop for gear stones; a dish against marked attacks | A lantern tree that is dark until a chain gets to eight. It shrugs off most hits, but for ten seconds after something the townspeople do gets it, and at two marks the whole town is ready again |
| The Splash | Everything that hits you hits the same spot again | Two: put six things that stopped in the air in the order they happened, from what each of them has not done yet, and let ten monsters fall to an echo; and a cow to bring down, with steps out of what the monsters drop | None | A hen on the hub's pier; the cow, who lives in the last map now; a hat; a boss's drop for gear stones; a dish that makes hits land again anywhere | A toad who jumps on people, and at two marks of his HP lands on every one of those spots again, in order. Then he is out of breath |
| The Backwater | Gold costs HP and gives SP back; silver does the reverse | Two: lead somebody who is too old to remember to both silver pools, and it gets younger and remembers; and move five people out of the way in a copy of the town of the player's own, each one place at a time, where they push and turn each other. A seed to bring to an exact age in the two waters | None | The one you led, now small, on the hub's pier; a flower next to the mother of the girl in the town; a hat; a boss's drop for gear stones; a dish that ages what you hit first anywhere | A child who has to be caught at tag before it can be hurt, then a grown-up, then old. Silver takes an age off it once, and it is soft until it has it back. Musical chairs |
| The Last Second | None: the hours strike by kills | The Standstill's last part: three things to find on the dial, which say who stopped it and why, then the MVP. Then a choice, for good, about where a child will be, and the second goes on, in a copy of the town of the player's own | None | Every time the MVP falls, a second passes in the town for everybody, a slate in the hub has one more word of what somebody is saying there, and she has something new to tell or to write; a hat; the boss's drop for gear stones; a dish that takes back a death once | An MVP on a clock face: its hand hits the hour it points at, it strikes the inside or the outside, and at each season it takes ten seconds of the fight back unless that season's pillar is broken |
| The Long Desk | None | Two: a lesson that asks for three in one ring, a god beaten alone and one beaten in front of its followers, then the Vacancy's first part: three proud gods want something each and won't say what, and what their followers let slip tells which of seven things to carry to whom | One: a biscuit to carry across the map on foot while everything that sees it comes along for a bite, harmless unless it's hit | A framed form in the hub's west corner; a hat; a boss's drop for gear stones, more of them for a bigger crowd; a dish that spoils healing | A candidate who walks around the whole map and gathers followers until somebody stops him: half damage with a crowd, more with nobody, and his applause is as loud as the crowd is big |
| Folio | An auction in zeny that a player starts by a bell, once an hour, against four gods who each bid by a habit that can be used | The Vacancy's second part: a button's four keepers, one after the other, each telling where it went next. Three of them need somebody in the right hat before they can write it down, worn by the player or by a monster they've hired, and the last wants nobody else there at all | One, with three ways out for the same thanks: a fine to pay, to argue down with what the notices say, or to dodge by getting a book onto a pile that no clerk may be looking at | A hat; a boss's drop for gear stones, one more for each hat she's lost; a dish that calls monsters over; thunderbolts and a longer hat from the auction | A clerk who calls one of four windows, first by its number and then only by how far it is from the last one. Her three hats come off on the way down, and are anybody's for six seconds |
| Underfoot | None | The Vacancy's third part: a button that somebody very big lost. It's one of fourteen things in the dust, each looked at and carried one at a time to a finder who tells what it isn't, and from down there it looks like a table | Two: one thread around nine pins and back, that can't cross itself and only just reaches, drawn on the floor as it's laid; and a sock that left on purpose, which nobody will say outright, with a kind lie as good as the truth | A candle in the hub; a hat; a boss's drop for gear stones, one more for each third of the fight in which she's caught nobody; a thread for the bag that works anywhere; a dish that makes threads longer; the band's zeny | A knot of wool who throws lines that only a needle cuts, reels in whoever's too slow and comes down on them, and winds herself up in a thread with her own bunnies on it, so hitting them is what hurts her |
| The Bottom Drawer | None | The Vacancy's fourth part: five wills in the Allfather's name, and a blotter with the ends of his last lines on it, the wrong way around. A last page is laid against it, and what doesn't fit says why | One: who's who in a family picture, from what's written on the backs of five others. Nobody says who's been cut out | A letterbox in the hub; a hat; a boss's drop for gear stones, one more for each third of the fight in which the debts stayed hers; a will that works anywhere; a dish for whoever inherits | An executor who reads out what's left to whoever's standing where: a shield, a sword, her health or her debts. What nobody claims she keeps, and the debts are the one thing to leave her |
| The Inkwell | None | The Vacancy's fifth and last parts: promises to four of seven sisters, some of whom want opposite things, so whoever hasn't listened to all of them promises the wrong ones. A promise can be taken back. Then a choice for good, at the pen | None | A page in the hub that every account has a line on, and that the site shows; Toggle's letters or what she says, one a day for a week; a hat; a boss's drop for gear stones, more of them for the right order; a motion that works anywhere; a dish for whoever brings one | Seven sisters, one at a time, in an order the player picks: whoever falls leaves her rule and what she does to the two beside her, and today's is always the last |
| Evenfall | None | The Last Anvil's first two parts: three things to do with a shadow and a blow, and then a man whom nobody in the village knows by that name. What they do know, and what their shadows add, says how to get him out of the shade. What to call him is the player's choice, and he remembers | One: three children to catch by the rule they made up themselves, on their shadow | A signpost and a lamp in the hub; a hat; a boss's drop for gear stones, one more for each half of the fight in which he didn't get what he wanted; an evening in a jar that works anywhere; a dish for whoever stands under a blow; the first Ancient uniques | A shadow on the green that turns with the wind and pecks at whoever's on its beak's side, and then the bird itself, who wants the player's. In the shade he can't find it, and turns his back |
| The Hammermill | None | The Last Anvil's third part: a shift, with three pieces of iron that each need the right hammers in the right order, and then six lines out of an order book to work out what it's all for. Nothing can be spoiled, and a wrong guess says what speaks against it | One: five things to look at, for who takes a cup of flour from every sack | A loaf on the lane's bench in the hub; a hat; a boss's drop for gear stones, one more from each sister for a rule of her own; a pail of running water that works anywhere; a dish against being held or pulled | Two that walk around a stone with a bar between them, and each has to be down within 20 seconds of the other. The bar keeps those on the stone moving, and thrown stones those off it, which Strike the sisters as well |
| The World Root | None: a floor lasts until the root has been fed three times | One, to open it: three floors down with the root, for a well digger who wants to know which way down is | None | A sure way to raise a unique's rank; one letter at every landing from whoever is down there; first times at 10, 25, 50, 75 and 100 | Bosses without their tricks: feeding the root is the trick, and at the Other End somebody else feeds theirs |
| The act instances (five) | None: each run draws one objective (hold, carry, light in order, hunt, close a rift, break totems, champions, last stand or escort) | None | None | A chest that pays by the objective's length, with three bonus rolls a day | A boss that calls help at 70% and 40% and speeds up below 25% |
| The Fall of Glast Heim (instance) | None: four halls in any order after the first, each its own kind of rescue, then a run out from under a falling roof | None | None | Relics for armor on which the same four help | Moves to read, with help from whoever was saved and a new foe at each fifth of its HP for whoever wasn't |
| The Tomb of Remorse (instance) | None: six rooms to clear, then three spots to hold for 15 seconds each, then five candles to light in an order the stones tell and every run draws anew | None | None | Relics for a cape that makes a duel out of any fight with one monster | Two moves to read, and two more helpers at the start, 70% and 40%, each with one rule that ends when it falls |
| Everyone in Their Places (instance) | None: three waves, and before each one as much time as the players want to put people in other places | None | None | Relics for an accessory that brings three of the same people along, by turns | Musical chairs: whoever takes the chair he is after leaves him without one, for double damage |
| Five of You (instance) | None: a minute at a time, as many as the run has room for, and the last one again until it wins | None | None | Relics for a garment that makes five of its wearer for five seconds of every minute | Nothing hurts him until two keys are held at once, then he takes more for every body around him and swings at one side, then the other |
| Thanatos Tower (instance) | None: clear a floor and go up, and nothing waits on a clock | None | None | Relics for shoes that hit harder with each new kind of monster killed | Takes up what each floor did, one at a time. A statue on one of five arms takes it from him and brings him there for double damage, and near the end whatever still stands comes back at once |
| House Rules (instance) | None: a turn at a time, and only the call for a cheat has seconds on it | None | None | Relics for an accessory that throws two dice for its wearer every ten seconds of a fight | A die shows which of six fields is safe while it calls out another, and twice it bets on odd or even |
| Thor Military Base (instance) | None: four jobs without a clock, a mistake is a short fight, and the second job sets off the alarm | None | None | Relics for shoes that give their wearer an order every 12 seconds of a fight | Soldiers who fall in his room are stripes, and the players spend them at his microphone: his own shells on him, eight seconds of rest, or everybody sent home. He has what they left standing, and wants his microphone back at half his HP |
| The Proving Hall (instance) | None: two doors open after each trial, and the player walks through one | None | Roll Call: win one trial | Straw to trade, a chest after ten trials, and eight Favors that can turn up in the Labyrinth from then on | No boss: eight kinds of trials, as heavy as the player, and each one won makes the next 10% heavier |
| The West Chamber            | None; the player wakes the fight when ready                                                                              | Reforged, the change to a fourth class: say yes when asked, beat yourself, then three questions with no wrong answer                                                                                         | None                                                                                                        | The fourth class itself, and a line on the character's page                                                      | Fights with the player's own skills, but no hit of its own takes more than a twentieth of their HP                |
| Gathering Garden            | None; it's the account's own instance, and plants grow whether anybody is there or not                                   | The Under-Gardener, five parts that open it: deliver seeds, grow a crop, read a clue, arrange four plants, choose who keeps a book                                                                           | None                                                                                                        | The materials the account chooses, into a chest of its own; compost gives ordinary drops a use                   | None                                                                                                              |
| Training Grounds            | None; it's the party's or character's own instance                                                                       | The Wooden Guard: test a dummy, change its element, and test it again                                                                                                                                        | None                                                                                                        | Elemental Converters, once                                                                                       | None                                                                                                              |

## Checklist for every new map

**Identity**

- [ ] The map has a one-sentence pitch that no other map shares.
- [ ] It has one signature mechanic not in the registry.
- [ ] It skips or changes at least two default slots (event, rewards, bosses, elite, story, side quests).
- [ ] Its pace differs from the maps on either side of it.
- [ ] No name pattern is reused that the act has already spent.
- [ ] Its quests use at least three shapes, its story quest is at most half hunt or gather, and its side quests don't
  share a shape.
- [ ] Its event shape, story-quest structure and reward loop each appear on at most two maps in the act, and not on a
  neighboring map.

**Rules**

- [ ] 1-2 map-wide types at 40+, and zoned types tuned to their monster and space, with a respawn range on every zone.
- [ ] Total spawns fit the map's size (half again more in a third-class band), and the map never feels empty.
- [ ] At most one ranged type, and no ranged summons or event monsters.
- [ ] Every big attack has a warning, and two monsters use Guided Attack.
- [ ] Every card is farmable on this map or another one, and no monster was moved into another existing map.
- [ ] The roster doesn't read as one classic map, and no sprite is one another monster already uses.
- [ ] No low-count rare spawns outside bosses.
- [ ] Loot per hour is within about 10% of the old map or a similar-level neighbor.
- [ ] NPCs follow the placement rules, placed from the minimap.
- [ ] Every quest objective on the map is marked on the minimap until it's done.
- [ ] No mistake, death or logout takes back a quest step that's done.
- [ ] A minimap of our own has a red dot on every visible warp, as official ones have (deploy/test_camps.py).
- [ ] The way never leads through something that looks solid, such as a ship's side: a plank goes over it (#325).
- [ ] A town, a camp or an MVP's own room has the `nobranch` flag with its others (deploy/test_branches.py).
- [ ] Drops, names and quests pass the audits, and the Wiki has the map's walkthrough.
- [ ] The Variety and Format registries have a new row for this map, and its one-time quests count for its Chronicler
  star.
