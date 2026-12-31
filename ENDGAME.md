# Endgame

A design proposal for what comes after level 99, written from the endgame brainstorming brief (December 2026). Phases 0
and 1 are built (section 19), and so is the Labyrinth. PROGRESSION.md's plan comes first wherever the two differ, and
its phases are numbered separately. This document reviews what the server had when it was written, takes a position on
each idea in the brief (keep, change, merge, defer or drop), and ends with a phased roadmap and a first milestone. Names
are placeholders unless they already exist in the game. Section 21 maps each of the brief's 24 questions to the section
that answers it, and section 22 lists the decisions the owners still need to make.

## 1. The short version

- **Identity.** The endgame is a hunt the player chooses. A character at Paragon (section 4) picks a goal (an item, a
  card, a boss, a depth, a record), the game says where to find it, and every run toward it also adds to progress that
  never resets. It's built for one to three players: no raids, ladders, seasons, lockouts or chores.
- **One engine, many modes.** Most of the brief's instance ideas are objectives and modifiers on one instance
  framework, grown out of the act instances (instances.txt). Building a separate system for each mode would cost
  more than two owners can keep up, and the modes would compete with each other.
- **One device.** The Star Atlas in the Market Square already shows every map's stars. It becomes the map device that
  opens Waystone runs on copies of the act maps and on maps of their own.
- **Paragon** gives each character its own levels past 99 (points on a five-path board): 50 for a third class and 88 for
  a fourth. It's capped so gear stays the largest source of power.
- **Honors** are new account-wide combat bonuses that work only on a character at Paragon. The account earns them
  through endgame feats, each character slots a few, and a small capped Renown bonus grows with the number earned.
  They're data, built to be retuned often. The account bonuses we already have stay as they are.
- **The Codex** gives each unique account-wide ranks fed by duplicate copies. It folds item awakening, superior
  versions and the reliquary into one system, so a duplicate drop is never wasted.
- **Fortune and the Ledger** replace dailies and weeklies: banked first-clear charges and one weekly track that any
  endgame activity fills. Nothing expires in a single day.
- **First milestone:** Paragon levels 1 to 50, the Star Atlas opening Waystone tiers 1 to 5 on about a dozen maps,
  Fortune charges, power recommendations for each tier, and one guardian boss at tier 5.

## 2. What we already have

When this was written, the server already had most of an endgame's parts. They just weren't tied to anything a level 99
character did. Phase 1 began tying them together.

| Existing system | What it already does | Endgame role |
|---|---|---|
| Act instances (instances.txt) | Five private instances, nine objectives, party scaling, a chest, daily bonus rolls, mini-map marks | The base of the instance framework: its objectives, chest and party scaling are reused, made general |
| Memory Rifts (rifts.txt) | Copies of 346 official maps with their spawns and MVPs; weekly rotation | A ready pool of map layouts and MVPs for Waystones and the Sanctum, and the daily Hot Zone |
| Act maps | About 60 custom maps already in the client patch, each with its own uniques, cards and rare monster | Waystone maps whose own uniques come with them, which gives target farming from the start |
| Map Stars (stars.txt) and the Star Atlas | Account stars per map, drop bonuses, chests and keys, hunting streaks | The map device, and the start of the farming specialization tree (the Atlas tree) |
| Power (#45, #69), area_power.txt, @power | Attack and defense power for each character, a recommended power for each area | Recommendations for Waystone tiers, bosses and depths, used for advice and never as gates |
| Elites and their modifiers (AFFIXES.md) | One to three modifiers with minions; Possessed elites in the Haunted Woods | Waystone and difficulty modifiers, and empowered MVPs |
| Uniques, tiers, bad-luck protection | Five tiers of uniques (Tier 5 only from level 100 and special sources), hand-written sources, own-power scoring | The main chase; the Codex builds on them |
| Mythics (MYTHICS.md) | Four built, no drop source yet | The rarest drop, with pinnacle bosses as their source |
| Crafting: shards, Essences, Catalysts | Add, reroll, corrupt and steer bonuses | Also craft Waystones; catalysts steer which monsters fill a run |
| Legacy (legacy.txt) | Account level fed by every character, small bonuses to 100 and larger ones to 300 | Takes Paragon levels as Legacy XP, so it stays the one account level |
| Class mastery, Collections, Bestiary, Album, Armory | Account bonuses at every level | Stay as they are; endgame feeds them new entries and records |
| Card luck (mob.cpp) | Each missed card raises its chance up to three times | Already the safeguard against bad luck on cards, so card fragments aren't needed |
| Mercenaries (#61) | Three hireable mercenaries | Combat companions later, built from them |
| Marks, Shard Dust, keys | Existing currencies | The endgame's currencies; no new currency is needed |
| Portal | Board, updates, accounts, characters, the item and monster database, the hunt planner, Ascendancy, records, the build check | The interface the game client can't give us: item sources, records, history |

The main gap was that a level 99 character had nothing left to grow: its EXP was thrown away, the act instances topped
out at Act 5's level, and nothing asked for a mythic's power. Third and fourth classes (#171), Paragon and Waystones
have filled part of it. Nothing asks for a mythic's power yet.

## 3. Identity and the core loop

### Identity

EvermoreRO's endgame should feel like Diablo 2's endless hunt, with modern target farming and none of the MMO
obligations. Three tests decide whether a feature fits:

1. **Does it give a solo player a reason to log in today?** A feature that needs other players online, a market or
   a schedule fails this test.
2. **Does it point at a goal the player chose?** Random rewards are good, but the player should choose where to look
   for them.
3. **Does it reuse what's built?** RO's own maps, monsters, MVPs and cards, and the systems in section 2. New maps
   and art are the most expensive thing we can make, and the client limits what new interface we can add.

### The loop

A session at 99 looks like this:

1. **Pick a goal.** The player opens the portal's hunt planner or @endgame and picks a target. A unique, a card, a
   boss, the next Waystone tier, the next guardian or a World Root depth.
2. **Pick the activity that serves it.** Every target names one or two places where it's most likely, such as a
   map's Waystone, a Sanctum sigil, a monster family steered with a catalyst, or a depth milestone.
3. **Run it.** Every run pays four things at once: EXP, Ledger points, materials and drops (gear, cards,
   Waystones and sigil fragments). A run that misses the target has still moved the player forward.
4. **Spend.** At the Artisan, the Codex, the Paragon board and the Atlas tree, the run's materials and points turn
   into lasting progress.
5. **Notice something new.** A rare encounter, an Omen this week, an Ancient unique, a Gilded Poring with a vault, a
   new honor within reach. These give tomorrow's goal.

Every reward feeds at least two loops: a Waystone run gives EXP (character), Ledger points (week), Map Star
progress (account), materials (Artisan) and more Waystones (the device itself).

## 4. Character power after 99

### Paragon rather than a higher level cap

This was the argument before Renewal. Since #171, third classes reach level 200 and fourth classes 275, and Paragon runs
beside those levels rather than in place of them. The engine allows a level cap up to 275 for each job (MAX_LEVEL is 275
in src/map/map.hpp), so a raised cap for transcendent jobs was possible. It looked like the wrong choice:

- Stats stopped at 99 for transcendent classes (max_trans_parameter), so levels past 99 would have handed out stat
  points that couldn't be spent.
- Every act monster topped out at level 99 (db/import/mob_db.yml), and the area powers, gear tiers and unique tiers were
  set by level. A higher cap meant new bands of monster levels, which Emberfall and the areas after it now are.
- It would split the game into "99" and "true max", and the act content would stop being the place a player finishes.

Paragon starts at base level 99 and grows by one for every two base levels after it.

### Who it's for

Since renewal (#171), a character gets Paragon at base level 99 on a class that levels past 99: a third or fourth class,
or a Kagerou, Oboro, Rebellion or Summoner (F_ParagonReady in npc/custom/paragon.txt). Honors use the same rule, and
class mastery's rank 3 also needs base level 150. Before renewal it was base 99 on a transcendent second class, or base
99 at the highest job level for the five classes that can't be reborn.

### Paragon levels

Since #171, Paragon levels come from base levels: one for every two past 99. Since #184 the cap is 88, at base level
275 on a fourth class; every other class stops at base level 200, so at 50. Players see Paragon as Ascendancy since
#184 (@ascendancy, and @paragon still works); the scripts and this document keep the old name.
The game raises the level at login, base level up and job change (F_ParagonSettle). Before renewal they came from
Paragon XP, which the engine banked from base EXP at the level cap, with rested XP and an alt catch-up on top; that
was retired with #171. Levels already earned that way stay, and count once the character is at Paragon.

### The board

An RO client can't draw a talent tree, so the board has to work in NPC menus and on the portal. Five paths, each 41 to
55 points deep:

- **Might:** physical attack, STR, size damage, critical damage.
- **Sorcery:** magic attack, INT, cast time, magic damage.
- **Precision:** HIT, critical chance, ranged damage, DEX, ASPD.
- **Bulwark:** Max HP, DEF and MDEF, damage taken from races and elements, status resistance.
- **Flow:** SP, SP cost, after-cast delay, regen, movement speed, potion healing.

Each point is a fixed step (since #184, +1 to a stat, +5 ATK, +150 Max HP, +2% or +3% to a damage type, and so
on), applied in OnPCStatCalcEvent the way class mastery applies its bonuses. Each path has five nodes, every point in
a node adds the same step, and the board holds 235 points, more than the 88 a fourth class can spend, so no
character takes everything. Flow's bonuses are SP, SP cost, after-cast delay, SP regen and HP from healing items
(movement speed doesn't add to speed buffs in this engine). Bulwark has damage taken from every element, while race
reductions and status resistance wait for later.

**Keystones** (built with #237). Spending 10, 20 and 35 points in a path offers one of two keystones in that path, each
a rule that changes how the character plays, such as "a critical hit gives back 1% of your SP". The paths are only 41
to 55 points deep, so the 50 points first planned for the last choice couldn't work. A character can hold three
keystones in all, from any path, which keeps them a decision. Swapping is free, and a reset lets go of them.
- **Where they are:** names, texts and thresholds in paragon.txt, the rules in src/map/keystone.cpp. The character's
  ParagonKeys holds one bit for each, in the order of e_keystone, and the stat event gives bKeystone for each bit.
- **Budget:** the aim is 15 to 30 power units each over a whole fight, and 90 for any three. At 5 units for 1% damage,
  most give more than that while they apply (Settled Score's 15% is 75), so the aim rests on how often they do, which
  nobody has measured yet.
- **The account cap:** percent damage in a stat event falls under the 20% account cap, so the damage rules act in
  battle_calc_attack instead and multiply the rest.
- **Lowered to fit the budget:** Loaded Dice adds the critical bonus twice on one critical hit in five (planned: on a
  second roll of the critical chance), Change of Hands and Empty Vessel take 15% off the after-cast delay (25% and
  30%), and Full Vessel adds 8% damage (10%).

**Class keystones.** At two levels still to be set (this section was written for a track of 200, and Paragon now stops
at 88) the character chooses one class keystone from two or three made for its class. This is where the brief's
ascendancies go (section 12). A Champion picks Spirit Sage, Godhand or War Monk as a single defining passive, not as a
second tree.

**Respec** is free for now ($@ParagonFees in paragon.txt is 0). With fees on, the first five on a character are free,
and each one after costs 50 Marks plus 25 for each already paid for that week. Changing strategy should always be cheap.

### After the last point

Not built, and moot while Paragon comes from base levels, which stop. The idea was that past the last point, levels keep
coming but give no more points. Each one pays a Paragon cache (materials, Shard Dust and a chance at a sigil fragment),
Legacy XP, and every 25 levels a title tier shown in @paragon and on the portal. That's the brief's "finite track
followed by smaller repeatable bonuses", with the repeating part kept to materials and recognition rather than power.
Infinite power with diminishing returns still adds up, and it rewards hours played over good play. A finite track
doesn't.

### Account link

Paragon stays per character, so each new character has its own climb. It connects to the account in three ways:
each Paragon level pays Legacy XP, and some Honors (section 5) need several characters
at a Paragon level.

### Power budget

- **A third class's 50 points** should add about as much power as one strong Tier 5 unique, and a fourth class's
  88 points at most half again as much (#184). By deploy/power/build.py the best 50 for a weapon or spell build
  score about 438 (Heartfire Plate, a strong Tier 5 unique, scores 466) and the best 88 about 646;
  deploy/test_paragon.py checks both.
- **Bonuses that add.** Paragon's % damage, Max HP and reduction bonuses add up with every other account bonus into one
  multiplier, up to the band's cap (AccountDamage and AccountToughness in db/layer_caps.yml), so they never multiply
  each other or a gear layer. Keystones are the exception (above).

### Character power level

The brief's Character Power Level mostly exists already: attack and defense power (#45, #69), the recommended power
for each area and @power. The plan is to extend it rather than replace it:

- **Keep two numbers.** The later acts' rifts already need far more defense than attack. A single number would hide
  why a character dies, while two numbers tell the player what to fix.
- **Count everything.** Paragon, Honors, the Codex and the account bonuses (mastery, album) count in the power
  score, so the recommendations stay right as those grow. Built for today's bonuses (phase 0): power already read
  every lasting bonus to stats, and now it also counts damage dealt and melee damage taken bonuses that hold against
  any monster, such as the Bestiary's mastery bonus. Bonuses against one race,
  element, size or monster, or only against bosses, still don't count.
- **Recommend; never gate.** Every Waystone tier, Sanctum boss, guardian and World Root depth shows a recommended
  attack and defense power, and the entrance NPC says plainly if the character is far below it ("Your defense is
  well below what tier 4 expects"). Nothing is locked by power. Built for Waystones (phase 1): the Star Atlas shows
  the recommended attack and defense for a Waystone from the bag (also while working it) and the plain power of each
  tier it sells, and the Waykeeper repeats it in the run's brief, with the character's own and a warning naming each
  side below 80% of it. A run's monsters are raised to a typical area of its level, so each side starts at that
  level's power (2040 at Tier 1, 80 more a tier); Hardened and Armored raise the attack needed, and Savage
  and Hasty the defense, along the power curve.
- **No scaling to power.** Monster strength doesn't follow the character's power (section 6). The one exception is
  the Proving Hall's ease setting.
- **Record it.** Each character's power is saved once a day, and the portal draws its history. It's cheap to build,
  and it shows the progress the endgame is about.

## 5. Account-wide power

### What stays as it is

Legacy, class mastery, Collections, the Bestiary, the album, Map Stars and the Armory already give
every character on the account bonuses at every level, as DESIGN.md intends ("the rewards add to play rather than
gate it"). Moving those behind level 99 now would take power away from characters players already have, so they
stay as they are. New account combat power, though, should all go to the gated layer below.

### Honors

An Honor is a named account-wide bonus earned by an endgame feat. It works only on a character at Paragon (section 4).

- **Sources.** Each guardian killed; each pinnacle boss; Waystone tier 5, 10 and 15 cleared; World Root depths 25, 50,
  100 and 150; the Proving Hall's first course; every MVP slain in the Sanctum; 50 and 100 Codex entries at rank
  5; three and six characters at Paragon 50; and class Honors for the first guardian killed with each transcendent
  class. The class Honors are the brief's "endgame content on different classes", and they make a new 99 exciting in a
  concrete way.
- **Slots.** A character slots three Honors, four at 15 earned and five at 30. It swaps them for free at the Honor
  Keeper (or a portal page that sets a variable the game reads). Choosing bounds the stacking. That's the brief's
  "selectable system", and it turns account progress into build choices ("my Champion slots the Demon-slayer Honor
  for the Baphomet pair").
- **Values.** Each Honor is a small, specific bonus of about 3 to 5% on one thing, often aimed at something (damage
  to Demons, resistance to Water, Max HP, cast time, Item Find in Waystones). Five slotted Honors should add up to
  about half of full Paragon.
- **Renown.** Every Honor earned also counts toward Renown, a small bonus that's always on for characters with
  Paragon: +1% damage and Max HP for every 10 Honors, up to +5%. An Honor the character hasn't slotted still adds
  a little, so every feat pays something.
- **Conveniences** apply to every character at any level, because they don't make leveling trivial: storage tabs, a
  cheaper Kafra teleport, a bigger Fortune bank, a free daily Waystone of the highest
  tier cleared. Each pinnacle boss gives a convenience Honor alongside its combat Honor.

### Built to be retuned

Honors will need tuning for as long as the endgame grows, so changing one should be a data edit, not a code change:

- **One table.** Every Honor is one entry in a single data file, in the style of deploy/uniques/spec.py: its ID,
  name, description, the feat that earns it, its kind (combat or convenience) and its bonus script. A build step
  writes the game script and the portal's list from it, so the NPC, @honors and the portal never disagree.
- **Settings in one place.** Slot counts and the Honors needed for each extra slot, Renown's step and cap, and the
  combat budget are named settings at the top of that file.
- **Earned by ID.** An account stores which Honors it has earned by ID, never their bonuses. Changing an Honor's
  value, name or text changes it for everyone at the next restart, and nobody loses one they've earned.
- **Feats as hooks.** A feat is a named event the content raises ("guardian killed", "depth reached"). Adding an
  Honor is one table entry naming an event that already exists, and moving one to another feat is a one-word change.
- **Paid backward.** When a new Honor is added for a feat an account has already done (the framework records feats
  and best results), the account gets it at its next login, as Legacy's backfill pays progress made before it
  existed.
- **Retiring safely.** Removing an Honor takes it out of every slot and refunds the slot. Its earned record stays, so
  restoring it later brings it back.
- **Checked by tests.** A test sums the strongest Honors that fit the slots, plus Renown's cap, and fails when the
  total passes the combat budget, as test_uniques.py does for unique tiers.
- **Built (phase 1): the first Honor.** deploy/honors/spec.py holds the table, the slot settings and the budget;
  deploy/honors/build.py writes npc/custom/honors_data.txt, and npc/custom/honors.txt grants Honors when their feat
  is done (and at login, for feats done before), applies them on characters at Paragon and lists them with @honors.
  Dread's Bane (damage and magic damage against Boss monsters +5%) comes from killing the Dread guardian.
  Until slots are built, every earned Honor applies, and a test keeps the table within the starting three. Renown
  and conveniences wait for more Honors.

### Why this doesn't let a new 99 skip the endgame

A new 99 on a seasoned account gets its five best Honors at once, but no Paragon points and none
of its own gear. By the budgets above, that's about a third of a veteran's power from outside gear. It's enough to
start at a higher Waystone tier than the account's first 99 did, and nowhere near enough to skip gear.

## 6. Difficulty

### The normal world never scales

The act maps, rifts and fields stay at their own levels forever. Coming back to the Rotwood Den at 99 and clearing
it at a run is a reward in itself, and the brief asks to keep it. Difficulty is something a player chooses to enter.
It's never a setting that follows them around.

### Nine bands, numbered tiers

Five named difficulties (Normal, Dread, Hell, Inferno, Ascendant) would mean five versions of everything to balance.
Instead, difficulty is a Waystone tier from 1 to 45, grouped in nine named bands, with the World Root's depths and the
pinnacle bosses' Torment levels as open-ended difficulty above them:

| Band | Tiers | Unlocked by | What changes beyond bigger numbers |
|---|---|---|---|
| Dread | 1-5 | Beating Act 5 with a character that has Paragon | More elites; monsters from several families mixed; corrupted monster variants (a Dread Poring) that reuse existing sprites |
| Hell | 6-10 | Killing the Dread guardian | Elites with three or more modifiers; packs whose element resists one damage type (never fully immune; see below); MVPs as map bosses; monsters that cast |
| Inferno | 11-15 | Killing the Hell guardian | Afflictions on the whole map (no natural regen, cursed ground, darkness that cuts sight); champion packs with an MVP's skills; Ancient uniques drop more |
| Havoc | 16-20 | Killing the Inferno guardian | Gusts that push everyone; elites whose death pulls the pack together (#236) |
| Strife | 21-25 | Killing the Havoc guardian | Monsters yoked in pairs: kill one and the other breaks loose, kill both in time and they pay twice (#237) |
| Revision | 26-30 | Killing the Strife guardian | Packs that are drafts: clear one and those nobody has touched come back tougher and worth more, up to a fair copy (#276) |
| Limbo | 31-35 | Killing the Revision guardian | The Standstill's five areas, each with its own trick; one of each three monsters is Early, and those around it stop when it dies, take their pile of hits at once and pay twice (#308) |
| Oblivion | 36-40 | Killing the Limbo guardian | The Vacancy's five areas, each with its own trick; one of each three monsters is Acting, and when it dies those around it run for its place: the first one there has it, and pays more, unless a player takes it (#312) |
| Ragnarok | 41-45 | Killing the Oblivion guardian | The Last Anvil's five areas, each with its own trick; one of each three monsters is Hallmarked, and they're rivals: one whose blow is led onto another takes half its HP, and that one pays twice as much again (#313) |

The unlocks are account-wide, so an alt with Paragon can start at the account's highest band. Each band raises
monster level, HP, attack and defense by fixed steps per tier (written to each spawned monster with setunitdata, as
the act instances' bosses already are), and the bands change how fights play, not only their numbers.

### Immunity rule

RO's elements make immunity a build-killer: a Fire 4 pack shrugs off a Fire-only wizard entirely. So:

- **No total immunities.** No objective a player must complete needs killing something immune to one element or
  damage type. Element resistance on packs stops at 50%.
- **Full immunity is optional.** It may appear only on packs a player can skip, and Hell's Waystone modifiers say
  when a run has them.
- **It pays.** Modifiers that resist an element add to the run's reward, so a build that can handle them is paid for
  it.

### The Hot Zone: shared open-world endgame

Permanent Dread and Hell copies of open maps would need client files for every copy, and they'd split a small
population across many maps. The Memory Rift maps already exist as copies. Each day one rift map becomes the **Hot
Zone**: its monsters are lifted to endgame strength, with more EXP and drops and a chest that its own kills fill.
It's announced at midnight and shown in @endgame. This needs a server change, a multiplier for monster strength on
the map, which is the "custom map setting" already in DESIGN.md's Dread and Hell idea. It gives friends a shared
place to meet without anyone having to schedule it.

### Scaling rules

- **Fixed for progress.** Waystone tiers, World Root depths, guardians and pinnacles use fixed difficulty, so they
  stay a fair test.
- **Players choose the difficulty.** Picking a tier, adding modifiers with shards, corrupting a sigil, or picking a
  pinnacle's Torment level.
- **Adapts only in the Proving Hall,** which offers Relaxed, Standard, Hard and Extreme relative to the character's
  power. It's the one place meant for testing builds rather than proving progress.
- **Parties scale health, not damage.** As the act instances already do, each player beyond the first adds 50% to
  monster counts and boss HP, up to six players. Monster damage doesn't change with party size, so a weaker friend
  isn't killed faster because a stronger one joined.
- **Set at the start.** A run keeps its difficulty from the moment it begins (the act instances already set party
  scaling when a run starts).

## 7. Instances

### One framework

The act instances already have most of what's needed: a guide, objectives, mini-map marks, party scaling, a chest for
each player, a daily bonus and a safe way out. Phase 0 turns instances.txt's F_DeepSetup into a general framework that
any mode can use. This part is built (phase 0): in instances.txt a run is defined by instance variables, its objective
pool among them, each objective is a function the guide calls with an action, and the chest reads the run's tier and
daily bonus key. The five act instances run on it unchanged. Phase 1 added placing objectives on any map: an NPC that a
script duplicates at runtime doesn't belong to the instance, so each Waystone map has its own instance copy with the
objective NPCs on it, moved to random cells with movenpc when a run starts.

The framework:

- **A run** is a map (any act map or rift map), a monster pool, a tier, an objective, up to four modifiers, an optional
  boss and a reward profile.
- **Objectives are plug-ins.** Built: Hold the Line, Relic Hunt, the Braziers, the Boss, the Rift, the Totems, the
  Champions (the Commanders below), the Last Stand, the Escort and, in Ventures, Nests. Rescue, Ritual and Purge are
  still to come. The ones this design added:
  - **Rift:** a kill bar fills and calls a guardian.
  - **Nests:** destroy spawners before they flood the map.
  - **Commanders:** hunt three roaming elites.
  - **Rescue:** free captives who then fight beside you briefly.
  - **Ritual:** guard a circle while it charges.
  - **Purge:** destroy corruption sources while monsters keep coming.
- **Modifiers** are data. Each one is a spawn change, a monster buff, a map flag or an afflicting status, plus the
  reward it adds.
- **Records** for each mode go to a table the portal reads: best tier, fastest clear, deepest depth, by class and
  party size.

Every mode below is mostly a set of choices for this framework, which is the only way the catalog can be large
without being expensive.

### Waystones and the Star Atlas (the spine)

- **What they are.** A Waystone is an item for one tier, with its map and modifiers stored in its random options:
  the slots gear affixes already use. The client shows the modifiers from the option names table, which already
  has custom names. So 15 item IDs cover every map, tier and modifier.
- **Consumable.** The Atlas uses up a Waystone for each run.
- **Where they come from,** each source with its own role:
  - **The world is the entry source.** Monsters on Act 5's maps and in Act 4's, Act 5's and Soulfall's rifts sometimes
    drop tiers 1 to 3, and those of level 105 and up anywhere one of about their own level, elites and bosses far more
    often than the rest. Vault Waystones are a rare world drop.
  - **Runs are the main source.** A run pays back about one Waystone on average, and its boss drops one a tier
    higher about one time in three. The Ledger and Fortune caches add more.
  - **The shop is a safety net** (next item), priced so buying is a fallback after a bad streak, not the usual way.
- **The device.** The Star Atlas in the Market Square takes a Waystone and opens the run for the player or their party.
- **Never locked out.** The Atlas always opens a plain tier 1 for free. It sells a plain Waystone of any unlocked
  tier for Marks. With no trading, a player who runs out of Waystones must still be able to play.
- **Maps.** At first, the Act 4 and Act 5 maps plus six iconic rift maps (Glast Heim, Payon Dungeon, the Clock Tower,
  the Pyramids, Sunken Ship and Geffen Dungeon). Every act map and the rest of the rift maps can follow over time. A
  map's Waystone keeps that map's own uniques and drops them three times as often, and the account's Map Star drop bonus
  for the map should apply there too (not built yet).
- **Crafting with existing shards.** As on gear: an Awakening or Growth Shard adds a modifier, Turmoil rerolls
  them, Radiant rerolls their values, and Corruption corrupts the Waystone (two strong modifiers, one helpful and one
  harmful, or a tier up or down). A catalyst steers the run's monsters to its race or element. That one rule turns
  the catalysts into card target farming with no new item.
- **Lures.** Elites sometimes drop a Lure that names their monster. A Lure added to a Waystone puts that monster in
  the run in numbers, which helps hunt a particular card.
- **Vault Waystones.** Rare Waystones whose run is a treasure room with a theme (gear, cards, materials, zeny,
  charms, uniques, sigils). These are the brief's Treasure Vaults, at almost no extra cost.
- **Timed runs.** A Rift-objective Waystone with the Timed modifier pays more the faster it's cleared and keeps a
  record. These are the brief's Timed Rifts, as one choice among others rather than a mode that pushes everyone to
  build for speed.
- **Built (phase 1, tiers 1 to 5).** npc/custom/waystones.txt, with the maps' places and monsters written by
  deploy/waystones.py. The twelve maps are copies of Act 4's Gallows Heath, Ashen Cathedral and Damned City, of Act 5's
  Cloudbreak Ridge, Rimeholt and Allfather's Temple (the areas' own maps since #306), and six classic dungeons on maps
  of our own since #306: Glast Heim Churchyard, Payon Cave, Clock Tower, Pyramid, Sunken Ship and Geffen Dungeon. Each
  has its area's or its old floor's monsters and its boss (an MVP where the floor has one). Monsters are raised to level
  98 + 4 per tier with HIT and FLEE raised in proportion, and HP and attack that follow the power curve. The map's boss
  has between 300,000 and 1.2 million HP at level 99, raised to the tier (F_WayBoss): the maps' own bosses go from
  40,000 HP to an MVP's 1.2 million at level 68, which made a Tier 2 Osiris's 3 million. Before modifiers, the band's
  guardian has at least as much HP as any boss under it. The eight modifiers are Swarming, Hardened, Savage, Hasty,
  Evasive, Armored, Accurate and Timed: an Elite modifier would need the engine, which rolls elites only for a map's own
  spawns, so Accurate (more HIT) took its place. Timed works with any objective, and its record waits for the portal's
  records. World drops are 1 in 1,000 for ordinary monsters, 1 in 40 for elites, 1 in 10 for bosses and 1 in 4 for MVPs.
  The Map Star drop bonus doesn't reach the runs yet.
- **Built (phase 2): the Hell band, tiers 6 to 10.** Opened by killing the Dread guardian (F_WayMax), at level 98 + 4
  per tier as below. One monster in ten is an elite with three modifiers: a custom UMOB_ELITE setter runs the engine's
  own elite roll on a script spawn. A third of the run's kinds of monster, picked when it starts, resist one of Fire,
  Water, Wind or Earth by half (custom UMOB_RESISTELE and UMOB_RESISTRATE, applied in battle_attr_fix and capped at
  50%, F_WayResist), and the resistance counts as one more modifier in the chest's EXP. Every 2 seconds each player has a one in
  four chance that a monster within 9 cells casts a bolt of its element at them (F_WayCast). An MVP rules each map
  (F_WayHell): the map's own, or for a map without one an official MVP of about the same level and HP
  (deploy/waystones.py, HELL_BOSSES). Bosses can't be elites, so they have no modifiers of their own. The Hell
  guardian comes next.
- **Built (phase 3, #205): the Inferno band, tiers 11 to 15.** Opened by killing the Hell guardian, at level 142 to 158,
  which is Soulfall's range. It keeps the Hell traits. F_WayInferno picks one of three afflictions for the run and one
  of four MVP skills, which any elite near a player casts at the ground (F_WayCast), so a champion pack is an elite with
  an MVP's skill and the pack it came in. Its ordinary monsters get 2.5 times the curve's HP and 1.9 times its ATK,
  since third-class gear outgrows a curve drawn from the acts: the middle class kills one in about 1.4 seconds fresh and
  1.1 invested at Tier 11, and 1.7 and 1.2 at Tier 15. Its bosses get the HP but not the ATK. Ancient uniques aren't
  built, so the band pays in Tempering Stones and the maps' own uniques instead. Its guardian is in section 8.
- **Built (phase 1): Waystone crafting.** The Star Atlas works a Waystone from the bag, since no one can wear one and
  the Artisan works only worn gear. Awakening Shards (two for each tier), a Growth Shard and an Ascension Shard add
  the first, second, and third or fourth modifier; Turmoil rerolls the modifiers and Radiant their values. A catalyst
  takes a modifier's slot and adds half as many monsters again of its race or element (the strongest regular
  monsters of that kind with a card, from deploy/waystones.py) to the map's own, so they're about a third of each
  pack, and to the first three waves. Corruption is final and gives the chest two more finds; it also raises the
  tier (30%), lowers it (15%), or pushes two harmful modifiers to half again their highest roll (35%) instead of a
  helpful and a harmful one, since the modifiers have no helpful kind. Lures wait: an item for each monster is too
  many items, and an option can only name a monster by number.

### The Sanctum (bosses on demand)

Its first version is the Reckoning Ring (npc/custom/reckoning.txt, #205): any third-class boss the account has killed,
for twice its gravestone's materials, with up to three vows that raise its uniques' chance. It has no Sigils, no phases
and no gauntlets, and it doesn't call back the official MVPs. The rest of this section is still only a plan.

A boss arena instance (a few arena maps from the rifts or WoE castles), opened with a **Sigil**.

- **Sigils.** A Sigil of a given MVP is crafted from five Sigil Fragments plus one official item that monsters on
  that MVP's map drop. Fragments drop from Waystone bosses, elites at Hell and above, the Ledger and Paragon caches.
  The official item, and so the hunting on that map, keeps the classic maps and their monsters worth visiting.
- **Repeatable.** No lockout: five Sigils mean five fights.
- **Empowered.** A Corruption Shard on a Sigil makes it Empowered: the MVP gets elite modifiers and phases (section
  8) and better drops, including the MVP's card at a better rate, with card luck still counting.
- **Gauntlets.** A gauntlet Sigil chains three MVPs of one region with limited recovery between them. These are the
  brief's Boss Gauntlets.
- **Natural spawns still pay.** The first natural kill of each MVP each day gives a Fortune-style bonus roll and a
  fragment.

### The World Root (the endless descent)

Built with #276 (npc/custom/world_root.txt), on maps of its own. A root is still growing down past every land, and a
fourth class who has finished Outward goes down with it from Selvage.

- **Floors.** A floor is a stretch of cave with the root's tip in it. What dies within 7 cells of the tip feeds it, and
  once it's had enough it grows around the next bend, three to a floor. Where to fight is the question. Every fifth
  floor is a boss from the lands above that the fed root grabs, and every 25th is the Other End, a gardener whose own
  root grabs the players.
- **Grounds.** Ten floors each, four in turn, with one thing that happens there: a knock from below, jars, a ceiling that
  washes everything to the tip, or a second that sticks to a spot and stops what's in it. From floor 31 on there are two
  at once, from 61 three, and from 101 all four. A later region adds its ground, as the Standstill did (#308).
- **It tests strength, not speed.** No timer. A party shares three lanterns, each death puts one out, and the last one
  ends the run. That ends tanking forever without turning the mode into a race.
- **Checkpoints.** A landing after every boss. Every second one is where the account can start from then on, and at the
  others a player can hang one of the run's lit lanterns to make it one, and go on with one fewer.
- **Windfalls.** The Pomanders: six things that only work down there, three at most to a player.
- **Rewards.** Every boss's chest has Deepwood Knots, which take a spare copy's place when a unique's rank goes up. The
  first time at floors 10, 25, 50, 75 and 100 pays a costume, two Honors, a title and another costume.
- **Strength.** Floor 1 is level 200 and every two floors add one, on the Waystones' curve and at their EXP. After floor
  100, where the curve ends, HP and attack go on.
- **Records.** Each character's deepest floor by party size, in the site's Journal once its quest is done.

### The Proving Hall (the crucible)

Built with #308 (npc/custom/proving_hall.txt), on a map of its own: the Einherjar's practice hall, for one fourth class of
level 215 or higher. Drillmaster Goll lets them in from Selvage.

- **Everything weighs what the player weighs.** A run starts on the scales: 12 seconds against one straw man and 12 against
  eight. Every trial is built from those two numbers, and what the straw men do from the player's defense. So gear decides
  nothing, and the hall tests the player and the build.
- **Trials.** Eight of them on four floors, each with its own rule: a crowd, one that throws itself down, walkers to stop,
  rows to get through, four at once, a flag, buckets and an order to remember. Two doors open at a time, and the player
  takes one.
- **Heavier each time.** The player picks where to start, at 60, 100, 130 or 170% of their weight, and each trial won makes
  the next one 10% heavier. Three candles, one for each trial lost. Nothing won is taken back.
- **Favors** after every trial, the Labyrinth's (FAVORS.md). Each trial has a feat, which makes its Favor a Greater one, and
  the first time adds a god's own Favor to the account's pool, there and in the Labyrinth.
- **Records.** One measure for every class: the heaviest trial won, in percent of the player's own weight.
- **Rewards.** Straw from every trial, which Goll trades for the band's stones and shards, and a chest after the tenth. A
  unique for every class, and an Honor for the first course. Runes and class keystones can move in later.
- **No weekly rulesets.** Nothing in it waits for a clock, and picking doors already makes every run different.

### Later modes

- **The Labyrinth (roguelite).** Moved into INSTANCES.md's phase B as the first endgame Venture (#93). Its Favors are
  built there first, and the Proving Hall reuses them. It's built (npc/custom/labyrinth.txt). It keeps this sketch's
  door choices, cursed bargains and Resolve, a meter that drains when the player is hit (borrowed from Path of Exile's
  Sanctum) instead of lives.
- **Sieges.** Copies of War of Emperium castles. Attack a castle held by a monster
  army, breaking barricades and guardian stones (WoE objects the engine already has) to reach its lord, or hold the
  Emperium against waves. This is very RO and almost free in maps.
- **The Mirror.** rAthena's clone command copies a character into a monster with its skills. A Sanctum special where
  the player fights their own echo would scale to their gear with no tuning. It needs testing, since clones can be
  odd.
- **Class trials.** As separate instances, these are too costly for 18 classes and their builds. Instead, they become
  trials in the Proving Hall if a class needs one, and their rewards (titles, cosmetics, a class keystone respec) go
  there.

### How much variety this gives

There are about 60 act maps and 346 rift maps, ten objectives so far, a dozen modifier families, catalyst and Lure
steering, nine bands and forty-five tiers. That's thousands of different runs from one framework, and no new map file or
sprite. Variety comes from mixing parts, not from building each mode by hand.

## 8. Bosses: the pinnacle ladder

| Rung | What it is | Where | Reward identity |
|---|---|---|---|
| MVP | Official MVPs at their spawns and in the rifts | Rifts, the Hot Zone | Their cards and drops, fragments, a daily bonus roll |
| Empowered MVP | An MVP with elite modifiers and two phases | Sanctum (corrupted Sigil), Hell Waystones | Better card odds, Sigil Fragments, Ancient uniques |
| Uber pair | Two linked MVPs at once, such as Baphomet with Dark Lord, Osiris with Pharaoh, or Randgris with a Valkyrie Queen echo | Sanctum, with an Uber Sigil made from empowered kills' trophies | Chase uniques found only there, Honors |
| Guardian | A custom boss at the end of each band | Waystone tier 5, 10 and 15 | Unlocks the next band; an Honor; mythic chances |
| Pinnacle | Four or five custom bosses built on the act villains' return through the rifts | A key assembled from several Uber trophies (Diablo 2's keys) | Mythics with an affinity for each boss, legendary charms, convenience Honors |
| Torment | Each pinnacle again at Torment 1 to 10 | Chosen when the key is used | More of everything, records, titles; the aspirational goal |

The Torment levels are the aspirational top rung. A difficulty dial on bosses that already exist costs far less
than inventing an "ultimate" boss, and it never runs out.

**Mechanics that work in RO**, all with existing tools:

- Summoned guardians at health thresholds (the instance bosses already call monsters at 70% and 40%).
- Destructible totems that shield the boss while they stand.
- Phases that change element, written with setunitdata at thresholds.
- Ground telegraphs: an effect on cells, then damage there after a delay.
- Healing crystals.
- Safe zones that the script checks by position.
- Enrage: faster attacks, as the instance bosses already speed up below 25%.
- Clones.
- SP-draining auras.
- Optional side objectives that weaken the boss.

**Built (phase 1): the Dread guardian.** Dreadmare (db/import/mob_db.yml, on the Nightmare Terror's sprite) is faced at
the Star Atlas with a Tier 5 Waystone once the account has cleared Tier 5, so the Waystone's map and modifiers apply
(F_WayGuardian in npc/custom/waystones.txt). It calls the run's monsters at 75%, raises four Dread Shards at 50% that
mend it until broken (the healing crystals above), and enrages at 25%. Its chest doubles the EXP once a day for each
account and always gives a Tier 5 Waystone, and each share records the kill for the account (#WayGuardian, with the
classes that made it in #WayGuardianJob$ for the class Honors) and earns the first Honor. It drops its own card. Mythic
chances and opening Hell come with phase 2.

**Built (phase 2): the Hell guardian.** Hellmaw (on Beelzebub's sprite) is faced the same way with a Tier 10 Waystone
once the account has cleared Tier 10. It shares the Dread guardian's timeline with a different fight: its meteors take 3
seconds to cast, so the cast circle is the ground telegraph; it turns from Fire to Ghost at 75% and to Wind at 25% (the
element phases above, none of them immune to anything); and at 50% it lights four Hellfire Braziers that cut the damage
it takes to a tenth while any burns (the destructible totems above). Its kills are counted in #WayHellGuardian (classes
in
#WayHellGuardianJob$) and earn the second Honor, Hell's Ward. It drops its own card, and its death opens the
Inferno band.

**Built (phase 3, #205): the Inferno guardian.** Pyrehowl (on Muspellskoll's sprite) answers a Tier 15 Waystone. The
fight is about where it stands: its heat explodes every 20 seconds, then every 10, unless a player leads it over one of
four Frost Wells, which also opens it to double damage for 6 seconds (F_WayHeat). At half its HP two of the wells dry
up. The explosion takes 40% of a player's HP and warns first, so missing a well hurts but never kills on its own. Kills
are counted in #WayInfernoGuardian and earn the third Honor, Inferno's Heart. It drops its own card.

**Built (#236): the Havoc guardian.** Skyrender (on the Lost Dragon's sprite) answers a Tier 20 Waystone. It raises
nothing, and there's nothing to break: it dives along a line marked 2 seconds ahead for 35% of a player's HP, and a dive
that ends at a wall leaves it stuck for 6 seconds at double damage (F_WayDive). So the fight is about where the player
stands before the mark. From half its HP it dives twice, crosswise. Kills are counted in #WayHavocGuardian and earn the
fourth Honor, Havoc's Stride. It drops its own card.

**Built (#237): the Strife guardian.** Ironmaul (on Majoruros's sprite) answers a Tier 25 Waystone. It throws its hammer
at a mark 2 seconds ahead for 45% of a player's HP, and then has to walk over and fetch it, unarmed and taking 50% more
damage (F_WayHammer). How long that takes depends on where the player stood when it was marked, so the fight rewards
backing off in time. From half its HP it throws twice, at two marks. Kills are counted in #WayStrifeGuardian and earn
the fifth Honor, Strife's Rhythm. It drops its own card.

**Built (#276): the Revision guardian.** Redline (on Charleston 3's sprite) answers a Tier 30 Waystone. Every 16 seconds
it stands still and gives an order: come close, get back, don't move, or go somewhere else (F_WayOrder). 4 seconds later
it looks. Failing costs 35% of a player's HP, and if everybody obeyed it takes 50% more damage for 6 seconds, so the
fight is about dropping what you're doing. From half its HP it changes its mind after 2 seconds. Kills are counted in
#WayRevisionGuardian and earn the sixth Honor, Revision's Eye. It drops its own card.

**Built (#308): the Limbo guardian.** Stalemate (on the Golem's sprite) answers a Tier 35 Waystone, on a map of its own,
the Long Game, whose middle is a chessboard of 64 squares. Every 16 seconds it stands still and becomes a rook, a bishop
or a knight, and the squares that piece can take from its own are marked (F_WayBoard). 4 seconds later whoever is on one
loses 35% of their HP, and it lands on one of them and stops: for 3 seconds, or for 6 if it took nobody. What hits it
then lands all at once afterward. From half its HP it can be a queen, and below a quarter it moves every 12 seconds. Kills
are counted in #WayLimboGuardian and earn the ninth Honor, Limbo's Tempo. It drops its own card.

**Built (#312): the Oblivion guardian.** Nobody in Particular (on T_W_O's sprite) answers a Tier 40 Waystone, on a map
of its own, the Blank Page, a sheet of paper with nine fields. Every 16 seconds it stands still and marks a field, under
one of the players when it can (F_WayBlank). 4 seconds later the field is blank: whoever is on it loses 35% of their HP,
and standing there costs 4% a second from then on. A name lies in the middle of each blank field. Standing on it for 2
seconds brings the field back, and the guardian takes 50% more damage for 6 seconds. So the fight is about when to go
where it hurts, and a second player can do that while the first one fights. From half its HP it forgets two fields at a
time, though never the last one, and below a quarter it does it every 12 seconds. Kills are counted in
#WayOblivionGuardian and earn the eleventh Honor, Oblivion's Waiver. It drops its own card.

**Built (#313): the Ragnarok guardian.** The Other Side (on PESKA's sprite) answers a Tier 45 Waystone, on a map of its
own, the Last Field. It's the only one who turned up for the last battle, and it's glad of the company. The field has
eight lanes, by twos. Its riders come down three of them, or one of each two from half its HP, 4 seconds after the lanes
are marked (F_WayPitch), and whoever's in the way loses 35% of their HP. They don't look whose side anybody's on, so the
fight is about leaving the guardian in a lane and being out of it yourself: it loses 3% of its HP and is Struck for 8
seconds. From half its HP the riders come back through the lanes they left out. Kills are counted in
#WayRagnarokGuardian and earn the twelfth Honor, Ragnarok's Aftermath. It drops its own card.

**Built (#313): As Meant, the pinnacles.** Harbard finishes the acts' five villains the way he meant them, and
each waits behind a drawing in Morrow (npc/custom/as_meant.txt). The key is three Drawing Pins, from everything around:
the Last Anvil's bosses, the last guardians, the Reckoning Ring with a vow kept, and Memory Instances once a day each. A
drawing stays up until it's beaten, so losing costs time and nothing else. Torment became ten **heats**: 8% HP and 5%
damage each, and one of fourteen rules that the players pick from three, so what makes the tenth heat hard is their own
doing. They're the one place where the odds of an Ancient rise with the difficulty, from one in 20 to one in four. Each
villain leaves a unique of its own, 2% of the time and for sure after 40 wins, or 20 at the tenth heat. They have no
attacks of their own: each fight is one idea.

- **The Lady** walks a round through her garden, and only the light behind her is safe.
- **The Sun King** can only be hurt in the hour that's lit, and so can the players. Off his dial they lose HP.
- **The Tyrant** holds back a wave from four boats. The harder he's hit, the sooner he slips, and whoever stands in the
  waves' way then buys everybody time to hurt him.
- **The Pale King** reads names off his list. If everybody he calls comes into the light, and nobody's in it who
  shouldn't be, he looks up.
- **The Queen** asks which of her three attacks they'd like. The harder the answer, the longer she's open afterward.

Beating all five gives a title, and so does each of them at heat 5 and at heat 10. Whoever has been beaten lives in Morrow
and does something for the account: a way back to where they left off, day or night, a daily crate of Tempering Stones, a
list of the monsters they've never beaten, and practice at any heat and rules, for nothing.

**What to avoid,** as the brief says: unavoidable instant kills, long invulnerable phases, permanent crowd control,
and anything only a party can do. A fight should be doable solo with the right build and the recommended power.

**Mythic sources.** MYTHICS.md asks for one shared mythic roll per kill and launches in groups. Under that rule, the
guardians and pinnacles carry the roll, and each pinnacle has an affinity: when the roll hits, half the time it
gives that boss's affinity mythics. A Champion can then aim for Tenfold Fury by choosing which pinnacle to farm,
with no guarantee.

## 9. Daily and weekly bonuses

The rule: bonuses add to play, never demand it, and are never lost to one missed day.

- **Fortune.** The account gains six Fortune charges a day and banks up to 42, a week's worth. The first chest of a
  Waystone, Sanctum boss, depth checkpoint or Proving Hall cash-out uses a charge when one is left. A charged chest
  doubles its draws, doubles its Ledger points and offers a targeted cache (section 10). The Atlas has a toggle to save
  charges for harder runs. This covers daily first-clear bonuses, letting players choose which activities get them, and
  banking them, in one system, without a checklist. The act instances keep their own three daily bonus rolls as they
  are: they serve leveling characters.
- **The Ledger.** One weekly track of 1,000 points with five milestones (150, 300, 500, 750 and 1,000).
  - **Points** come from any endgame activity: Waystones by tier, Sanctum kills, depth floors, Proving Hall cycles,
    natural MVPs, elites, the Hot Zone. A player fills it by doing what they like.
  - **Rewards:** targeted caches, Sigil Fragments, Waystones, Vault Waystones at the top, an EXP tome, and a
    cosmetic every fourth full week.
  - **Size:** about four hours of play fills it.
  - **Catch-up:** half of a week's unfilled points carry into the next week, for one week only.
  - **Display:** the client's own quest window can show the track's progress, since rAthena quests can count
    objectives.
- **Omens.** Each Monday (the rifts already turn over then), the week gets three Omens: a featured Waystone modifier
  that adds 50% to rewards when a run has it, a featured MVP whose fragments drop twice as often, and a featured
  monster race that gives 25% more EXP. An Omen is a reason to try something different, not a requirement.
- **The Hot Zone,** daily, as in section 6.
- **Built (phase 1): Fortune for Waystones.** npc/custom/fortune.txt. Charges are counted per UTC day, and each player's
  share of a Waystone or Empowered Venture chest uses one. The cache offers weapon, armor, accessory, charm, a card of
  the run's monsters, or rare shards; gear for one class isn't a separate choice, since every piece it gives fits the
  player's job. Ledger points join when the Ledger exists, and later activities use the same charges.

After the bonuses are spent, everything stays fully farmable at the normal rate. Bonuses never decide whether a
player can play, only how much extra they get today.

## 10. Target farming

Ordered from the most certain to the most random. Each step narrows the search without guaranteeing the drop:

1. **Know where to look.** Hand-written uniques already have fixed sources (Rimeholt's eight, the Forge's five, and so
   on). The portal gets a hunt planner: pick any unique, card or set item to see where it drops, its tier, the
   recommended power there, and which Waystone, catalyst or Sigil helps. An in-game command shows the same thing in
   short. This helps today's players even before the endgame exists. Built for today's sources (phase 0): the portal's
   item pages and @hunt (deploy/hunt/build.py writes their data) show each item's tier, the level range or monsters it
   drops from with their real drop rates, and the easiest maps for it with their recommended power. Ventures' bosses are
   in it too. Waystones and catalysts are built but not in it yet, and Sigils join when they exist.
2. **Go there harder.** A map's Waystone triples that map's own uniques, and the account's Map Stars bonus for the map
   should apply inside it (not built yet).
3. **Steer the monsters.** A catalyst on a Waystone sets its race or element. A Lure adds one monster in numbers.
   Card luck and Bestiary mastery already add to card chances, so card hunting needs no fragments.
4. **Steer the category.** Targeted caches (from Fortune and the Ledger) let the player choose a category: weapon,
   armor, accessory, charm, card, materials, or gear for one class. What's inside is still random. Waystone modifiers
   such as Armory (more weapons) do the same within a run.
5. **Track one unique.** The Codex lets the account track one unique at a time. When a unique of that item's tier
   and slot drops, the tracked one is three times as likely to be the pick. That works on top of the existing
   bad-luck protection for tiers.
6. **Summon the boss.** Sigils turn MVP hunting into a choice instead of a wait for a respawn timer.
7. **Aim for a mythic.** Pinnacle affinity makes one mythic the likely one, never a certain one.

What stays random: the rolls, which unique within the steered pool, cards (luck only adds to their chance), and
Ancient uniques and mythics. A tracked target should take dozens of hours, not hundreds, and still feel like a find
when it drops.

## 11. Rewards and currencies

Every activity has a reward identity. No important reward comes only from one place:

| Activity | Known for | Also gives |
|---|---|---|
| World and rift farming, the Hot Zone | General gear, cards, act materials, EXP | Waystones, mostly from elites and bosses |
| Waystones | High-tier random gear, a map's own uniques, steered cards | Fragments, EXP, more Waystones |
| Sanctum | A chosen MVP's card and uniques | Ancient uniques, Uber trophies |
| Uber pairs and pinnacles | Chase uniques, mythics, legendary charms | Honors, cosmetics |
| World Root | Codex awakening materials, Radiant Shards, depth Honors | Gear that grows with depth |
| Proving Hall | The gods' Favors, a unique for every class, later runes and class keystone respecs | EXP, shards |
| Fortune and the Ledger | Targeted caches, fragments, Vault Waystones | EXP |
| Paragon | Character power, then caches and titles | Legacy XP |

**No new currency.** The endgame runs on Marks, Shard Dust, the shards, catalysts and keys. Its new items are
Waystones (15 IDs), Sigil Fragments and Sigils, Lures and Pomanders, and Fortune, the Ledger and Paragon are
counters, not money. Marks get the sinks they'll need: Waystone purchases, respecs and Codex ranks.

**Four kinds of reward, all kept:**

- **Predictable:** Paragon, Ledger milestones, depth milestones, Honors.
- **Semi-predictable:** materials, fragments, caches.
- **Random:** uniques, rolls, cards.
- **Exceptionally rare:** mythics, Ancient uniques, legendary charms, Vault Waystones, pinnacle keys.

## 12. Gear and build progression

### The Codex (awakening, superior copies and the reliquary in one)


The brief proposes item awakening, superior and ancient variants, and a reliquary as separate systems. PROGRESSION.md's
plan for uniques comes first, and this has to fit it. All three want the same thing: duplicates of a unique should keep
their value, and progress should belong to the item's identity rather than one copy. One system does that:

- **What it is.** Every unique has an account-wide Codex entry with ranks 0 to 5. The Collections log already
  records the first copy found, and the Codex goes further.
- **Ranking up.** Sacrificing a copy (any rolls) plus Shard Dust raises the entry one rank.
- **Rank 1, Learned:** the unique's mechanic can go in the **Reliquary**, which has three slots on each character:
  one mechanic from a weapon, one from an armor piece and one from an accessory. That's DESIGN.md's Kanai's Cube
  idea. A slotted mechanic is the unique's own effect without its stats or rolls. Mythics never go in, and neither
  do the uniques whose effect transforms a skill (flagged in spec.py), which keeps their identity.
- **Ranks 2 to 4, Superior:** new drops of the item roll in the top two-thirds, half and third of their ranges, and rank
  3 needs a new perk, since a Radiant Shard already rerolls any unique's rolled bonuses at the Artisan, never lower.
- **Rank 5, Awakened:** the item gains an awakened line. For build-defining uniques, it's an alternate or added
  signature designed by hand. For the rest, it raises the top of every range by 10%. The awakened line is added to
  every copy the account owns, so swapping to a better-rolled copy loses nothing.
- **Built first (#205): plain ranks.** Every unique has ranks at the Collector and on the portal
  (npc/custom/collections.txt). A rank up to 5 takes a spare copy and 20 Shard Dust for each of the unique's tier and
  rank, and adds 2% to its own bonuses in pc_refine_scale. It works the same for rolled and fixed uniques, so the rank
  effects above and the Reliquary are left for later. Since #340 there's no last rank: each one past 5 takes a copy more
  than the one before and adds half as much (see Ranks in DESIGN.md).
- **Paid by the World Root (built).** Its Deepwood Knots take the spare copy's place, 3 for each of a unique's tier and
  rank. Copies still work for every rank: needing the World Root for the fifth would have taken that away.

### Ancient uniques

One in about twenty uniques that drop in Hell or Inferno rolls Ancient: its rolls go up to 20% above the normal
maximum, and it has a free bonus slot that takes an Essence. An ordinary copy still makes the build work, while an
Ancient copy is the long-term upgrade. Ancients sit outside the tier power caps by design, so the power tests flag
them as Ancient rather than as errors.

### Cards

The album keeps one copy of each card. Duplicates can then rank that entry: ranks 2 and 3 raise the card's album bonus
from a tenth of its socket effect to two- and three-tenths, with the album's existing caps still applying. This gives
every duplicate card a lasting use and costs only data. This part is built, ahead of phase 3 (#60): the Album Keeper
raises cards to rank 3 with spares, 4 with a foil and 5 with an elite copy, trades three spares from one set for a
regular card of that set, and salvages spares into Shard Dust.

### Mythics

MYTHICS.md defines them, rebuilt for Renewal in PROGRESSION.md's phase 7: rare, build-changing, about 1.5 times the best
unique build, with pinnacle sources and affinities. The brief's "mythic versions of uniques" would blur that line and are
dropped.

### Runes and Your Page

Built with the Vacancy (#312, npc/custom/your_page.txt). A fourth class has a page of its own, which holds:

- **One of two keystones made for its class.** Ascendancy's keystones change any class's play, and these change how one
  class's own skills work. Both of a class's are worth about the same, so the choice is about play.
- **Two runes,** with no equipment slot and applied in OnPCStatCalcEvent. They're the Labyrinth's Favors at about half
  their strength, each for one kind of blow or skill. Four are open from the start, and the other eight are earned in the
  Proving Hall with the feats of the gods whose Favors they are.

### Ascendancies become class keystones

A separate specialization system would overlap class mastery's perks, full training, the uniques that transform skills,
the mythics and the runes. The fantasy fits in one choice: Paragon's two class keystones (section 4). That's 36
keystones for two choices per class in the first pass, each a single bonus script, rather than 18 small trees.

### Skill mastery: dropped as a power system

Mastery for each skill would overlap the Armory, the Bestiary and Paragon, and it invites exactly the "grind every
skill" problem the brief warns about. If anything is kept, it's cosmetic titles for skill feats, recorded by the
framework at no cost.

### Every build gets a home

Each kind of build has content it does best, and the Ledger takes points from all of it:

- **Single-target builds** (Asura Strike, Soul Destroyer, Finger Offensive) do best in the Sanctum and against
  pinnacles.
- **Area and clear builds** (Storm Gust, Meteor Storm, Magnus Exorcismus, Arrow Vulcan) do best in Timed Waystones
  and the Hot Zone.
- **Sturdy and sustain builds** (Paladin, Battle Priest, Berserk) do best in the World Root and Sieges.
- **Burst and combo builds** (Champion combos, Sonic Blow) do best in the Proving Hall.
- **Support builds** do best in parties and with companions (section 13). Their Honors and keystones make support a
  solo option too.

Hell's immunity rule and the optional immune packs mean no element build is locked out of anything required.

## 13. Solo and small groups

- **Everything essential works solo.** Solo players get the same rewards, and parties scale only health and counts.
  A party member gets their own chest and the existing 105% Legacy-style bonus, so playing together is a small plus,
  not a requirement.
- **No trading needed.** Target farming (section 10), shared storage, the Codex's account-wide ranks, and items that
  stay tradeable between the account's own characters (mythics are tradeable already).
- **Companions (later).** A lasting companion fights beside the character as a mercenary (the Hire Master's Guardian,
  Hunter and Cleric types, #61) that gains levels and perks of its own. One at a time. It
  doesn't count toward party scaling. It gives weaker solo classes (support Priests, Bards and Dancers) a partner
  without anyone having to log in.
- **Small-group touches.** Records split by party size. Shared Sigils (one player's Sigil opens the fight for the
  party, with a chest for each). Mentor protection (a character far below the run's recommended defense takes less
  damage there). Fortune is per account, so friends don't use up each other's.

## 14. Events, collections and challenge characters

- **Encounters.** The #44 encounter system already planned (shrines, cursed chests, mimics, kill streaks, session
  summaries, hunt chains) is the endgame's source of surprises. Its endgame additions:
  - **Gilded Poring:** a fleeing treasure monster that drops a Vault Waystone if caught before it escapes.
  - **Nemesis:** the monster that last killed a character in Dread or harder returns, named, in its later
    Waystones, gaining a modifier for each further kill and paying more when finally beaten.
  - **Rare boss clues** that lead to a Sigil.
- **Breaches, the events.** Elites at Hell and above sometimes drop a Breach Stone. Using one on any field opens a
  themed breach (Blood Moon, Elemental Convergence, Wild Hunt, Abyssal Breach, Fallen Crusade): waves, commanders,
  corruption sources, then the event's boss. Progress on each event's front is kept for the account, so five closed
  Blood Moon breaches unlock its boss Sigil. Breaches are announced so friends can join, but they never need anyone
  else or a schedule.
- **Collections and records.** The portal keeps records and power history. Collections stay noncombat apart
  from what they already give.
- **Challenge characters (later).** Oaths taken at creation: Hardcore (death ends the oath, but not the character),
  Self-found (no storage or trading) and Traditional (official gear only). Rewards are cosmetic: titles, statues,
  hats from the Hatter. Self-found needs engine blocks on storage and trading. These come after everything else.

## 15. Progression stages and pace

These targets assume about ten hours a week. They were set for a Paragon track of 200 and need new levels now that it
stops at 88:

| Stage | Marks of the stage | Roughly |
|---|---|---|
| Entry | First Paragon level, Dread open, first Waystones, Honors switched on | Week 1 |
| Established | Paragon 50, a working build, Waystone tier 5, the Dread guardian, first Sigils | Weeks 2 to 6 |
| Advanced | Hell band, Empowered MVPs, Codex ranks, depth 50, Paragon 100 and a class keystone | Months 2 to 4 |
| Pinnacle | Inferno, Uber pairs, first pinnacle kill, Ancient uniques, depth 100 | Months 4 to 8 |
| Aspirational | Torment levels, mythics, depth records, Codex rank 5s, Paragon 200 and beyond, more classes at 99 | Open-ended |

That's several hundred hours before the aspirational stage, and the aspirational stage itself never ends: Torment,
depth, records, more classes and rare drops.

## 16. Technical limits that shape the design

- **Stats stop** at 99 for transcendent classes and 130 for third and fourth classes (conf/battle/player.conf). Bonus
  stats can go past it, so Paragon and Honors give bonuses, never base stats.
- **Base level and EXP.** Paragon comes from base levels since #171, so it needs no hook on EXP.
- **Number size.** The engine works out damage in 64 bits, but monster HP and many script commands use 32-bit
  values, and getunitdata returns a signed int. Boss HP has to stay under about two billion. So the design favors
  bonuses that add within a category over new multiplying layers, and it plans for top damage in the low millions per
  hit, not billions. Mythics multiply on purpose, and that's why the bosses built for them get mechanics rather than
  only HP.
- **Hit counts and packets.** Many hits per skill (Tenfold Fury already throws 10) multiply damage packets. Runes and
  Favors that repeat skills need a ceiling, such as an echo that can't echo.
- **ASPD stops at 195** for every job (max_aspd and the like), and variable cast time reaches zero when DEX x 2 + INT is
  530, while fixed cast time stays. Bonuses that would push past these limits are worth nothing, so Paragon nodes and
  Favors shouldn't stack them blindly. The power score should stop counting at the same limits.
- **Statuses.** A new status effect needs engine code, and the client shows only icons it already has. bonus_script
  covers temporary bonuses without either, which is why Favors use it.
- **The client's interface.** We can't add new windows. NPC menus (their options don't wrap, as rifts.txt notes),
  @commands, item descriptions, random option names, the client's quest window, and the portal for anything rich. Titles
  over a character's head need an achievement and an entry in the client patch, as Twice-Born has. The client's
  achievement window is worth testing for Honors, since rAthena has achievements built in.
- **Map slots.** MAX_MAP_PER_SERVER is 2,500 (raised from 1,500 for the rifts), and about 1,600 maps load today.
  Each running instance copies its maps, so with a small population a few hundred slots are plenty. Runs should still
  close promptly when they're finished, and modes should use one map per run.
- **Client files.** A permanent new map needs files in the client patch, while an instance of an existing map
  doesn't. That's why difficulty lives in instances and the Hot Zone rather than in new permanent copies.
- **Kill hooks.** Legacy, the Bestiary, Map Stars, the Armory and loot already run on every kill. Paragon, the Ledger
  and Lures shouldn't each add another script hook. They should share one, or run in the engine. The shared hook is
  built (phase 0, npc/custom/killhook.txt): it reads the kill and the party on the map once and calls each system's
  function. Map Stars, the Bestiary (and Legacy with it), bounties, the act bosses, Act 1's bow,
  mastery perks and the Memory Instances' first clears run through it, among others. Loot, the uniques, the Armory and
  the Haunted Woods keep their own OnNPCKillEvent, since their kill code reads tables and state kept in their own NPCs.
- **Stat recalculation.** OnPCStatCalcEvent runs on every recalculation. Paragon, Honors, the Reliquary and runes
  should keep their data compact (a few variables, not loops over arrays) or move into the engine when they grow.
- **Monster scaling.** setunitdata already sets a spawned monster's HP, attack, defense, speed and element, so
  instance scaling needs no engine change. Only the Hot Zone's multiplier on a shared map does.
- **Drop bonuses.** The map server already reads @DropBonus for official drops (mob_getdroprate), so difficulty and
  Omen drop bonuses can use it.

## 17. What to cut, merge or defer

| Idea in the brief | Verdict | Why |
|---|---|---|
| A raised level cap | Done with Renewal (#171) | Third classes reach 200 and fourth 275; Paragon runs beside them (section 4) |
| Five named difficulty tiers | Merge into named bands plus tiers | Fewer versions to balance; Torment and depth cover the top end |
| Permanent Dread and Hell copies of maps | Replace with instances and the Hot Zone | Client files for every copy; it splits a small population |
| Timed Rifts as a mode | Merge into Waystones | A Timed Rift objective is enough; a separate mode would push everyone toward speed builds |
| Treasure Vaults as a system | Merge into Waystones | Vault Waystones |
| Boss Gauntlets as a system | Merge into the Sanctum | Gauntlet Sigils |
| Class trials as instances | Replace with trials in the Proving Hall | 18 classes of one-use content |
| Ascendancies | Fold into Paragon class keystones | Overlaps mastery, training, uniques and runes |
| Skill mastery | Drop (cosmetic titles at most) | Grind for its own sake; overlaps the Armory and the Bestiary |
| Legendary relics | Merge into the Reliquary and unique charms | Both already do it |
| Item awakening, superior variants, the reliquary | Merge into the Codex | One system for "duplicates matter" |
| Mythic versions of uniques | Drop | Blurs mythics |
| Corrupted uniques | Built | A Corruption Shard works on uniques (crafting.txt) |
| Card fragments | Drop | Card luck already guards against bad luck |
| A separate item wishlist | Merge into the hunt planner and Codex tracking | The same need, two places it's already met |
| A Character Power Level system | Extend what's built | Power already exists; it gets more inputs and uses |
| Every account bonus gated at 99 | Gate new ones only | Taking existing bonuses away from characters breaks a promise in DESIGN.md |
| A currency for each activity | Drop | Marks, Shard Dust, shards and keys cover it |
| Daily quests | Replace with Fortune, the Ledger and Omens | No checklist |
| Seasons and ladders | Drop (as DESIGN.md already says) | Two-player population |
| Skill runes | Keep, later | High value, high engine cost |
| The Labyrinth, Sieges, the Mirror | Keep; the Labyrinth and Sieges as Ventures (INSTANCES.md) | Good fits once the framework and Favors exist |
| Challenge characters | Keep, last | Cheap rewards, but Self-found needs engine work |

## 18. Ideas from other games

- **Last Epoch's Monolith:** show a run's reward before it starts. The Atlas shows each Waystone's reward focus,
  and the Labyrinth shows its rooms' rewards.
- **Grim Dawn's devotion constellations:** the model for Paragon keystones, small trees that end in a proc.
- **Diablo 3's legendary gems,** which level by Greater Rift depth: Codex rank 5 is paid by World Root depth.
- **Path of Exile's Bestiary:** Lures, which bring one monster into a run.
- **Path of Exile's Sanctum:** Resolve instead of lives, in the Labyrinth.
- **Final Fantasy XIV's deep dungeons:** Pomanders in the World Root.
- **Shadow of Mordor's Nemesis system:** the Nemesis encounter.
- **Mythic+ weekly affixes** (World of Warcraft): Omens.
- **Diablo 4's Tormented bosses:** Torment levels on pinnacles.
- **Diablo 2's Uber keys:** pinnacle keys made from Uber trophies.
- **RO itself:**
  - The Endless Tower and Thanatos Tower floors for the World Root.
  - WoE castles and their destructible objects for Sieges.
  - The Biolab's clones, and the clone command, for the Mirror.
  - Official instance maps for Sanctum arenas.
  - The client's quest window for the Ledger.

## 19. Roadmap

Foundational systems come first, and each phase is playable on its own, as DESIGN.md's Direction asks. PROGRESSION.md's
phases are a separate list and come first where the two differ. The roadmap sits alongside the Acts 2 to 5 pass and #44:
it adds to them, and the order between them is the owners' call (section 22).

### Phase 0: groundwork (built)

- Make the act instances' code into the framework (section 7), keeping the five act instances working.
- Add the engine hook that turns EXP at 99 into Paragon XP. Built, then retired with #171.
- Combine the kill hooks.
- Let the power score count account bonuses.
- The portal's hunt planner (useful right away, at every level).

### Phase 1: the Star Atlas (the first milestone, built)

- **Paragon levels 1 to 50** (88 since #184). The five paths, with no keystones at first, and @paragon (@ascendancy since #184).
  Rested XP and Paragon wake were retired with #171.
- **The Star Atlas opens Waystone tiers 1 to 5 (Dread)** on about a dozen maps: Act 4 and Act 5 maps plus the
  six rift maps. It uses the existing four objectives plus Rift, eight modifiers, a map boss, and a chest built from
  the act instances' reward pools raised to the tier. Shards and catalysts work on Waystones.
- **Each map's Waystone carries that map's own uniques** at three times the rate. This is target farming from day
  one.
- **Fortune charges.**
- **Recommended attack and defense power** for each tier, at the Atlas.
- **The Dread guardian** at tier 5. Killing it is recorded and earns the first Honor, so Hell has something to
  unlock when it arrives.
- **Portal pages** for Paragon and best tiers. Built: the portal's Records page (/records) lists the top 50 Paragon
  levels and the top 50 accounts by best Waystone tier and Dread guardian kills, each account under its
  highest-Paragon character's name and never its login. The Ascendancy page shows the signed-in account's characters:
  level, the base level that brings the next one and the points on each board node, whose text deploy/paragon/build.py
  copies from paragon.txt into portal/src/paragon.json.

**Done when** a new 99 can go from the Atlas to tier 5 and the guardian in about two to four weeks of normal play.
Every run should pay EXP, materials and Waystones, and nothing should need a second player.

### Phase 2: bosses and weeks

- The Sanctum with Sigils, Empowered MVPs and gauntlets.
- The Ledger and Omens.
- The Hell band (tiers 6 to 10) with its guardian.
- Path keystones (built with #237).
- Honors switched on, with slots.
- The daily Hot Zone (the strength multiplier for a map).
- The first mythics given sources at the guardians, once enough are made to launch as a group.

### Phase 3: depth and items

- The World Root with checkpoints, lanterns and Pomanders (built with #276).
- The Codex and Reliquary.
- Album duplicate ranks (built early, #60).
- Ancient uniques.
- The Atlas tree (farming specialization; see below).
- The Inferno band.
- Uber pairs.

### Phase 4: builds

- The Proving Hall with Favors (built with #308).
- Class keystones.
- A use for EXP past the last Paragon level, if it's still wanted.
- The first runes.
- Companions.

### Phase 5: the aspirational top

- Pinnacle bosses, keys and Torment.
- Mythic affinities.
- The Mirror. (The Labyrinth and Sieges moved into INSTANCES.md's Ventures, phases B and D.)
- Breaches.
- Challenge characters.

### The Atlas tree (phase 3)

The brief's farming specialization, built on Map Stars. **Built (#236)** in npc/custom/atlas.txt, for the whole account:

- **Points:** one for every 25 Map Stars, one for every two Waystone tiers cleared and one for each band guardian
  beaten, 20 at most for a tree of 30 nodes. So a player chooses a farming style, and giving a node back costs 20 Marks.
- **Six branches of five nodes,** taken in order: Monsters, Cards, Bosses, Treasure, Crafting and Instances. A node
  changes what a run holds, not a percentage: roaming packs and the Alpha, lured kinds and a card thief, a boss in every
  run, a buried chest and couriers, starmetal veins and Essences, relics and Threads. The last three Instances nodes
  work outside the runs.
- **A run follows the tree of whoever opened its Waystone,** and what the tree adds goes in the chest for everyone
  inside. It counts only within five tiers of that account's best clear, so nobody farms Tier 1 with a full tree, and
  never in a free Tier 1 run, whose chests could be emptied over and over, or a guardian's, whose fight stays as it was
  measured.
- **Lures are picked as the run begins,** not items to collect: a node that only opens a new item sink wouldn't change
  what a run holds.
- The nodes are taken at the Star Atlas or on the portal's Atlas tree page.

## 20. The first milestone in more detail

Phase 1 is sized so it can ship and be tuned before anything else depends on it:

- **Engine:** the Paragon EXP hook (from phase 0, retired since), and nothing else. Monster scaling and modifiers use
  setunitdata; drop bonuses use @DropBonus.
- **Items:** five Waystone IDs (tiers 1 to 5), their option names in the client patch, and the guardian's drop. The
  client needs a launcher restart for the new items.
- **Scripts:**
  - the framework's first users: the Atlas, Waystone runs and the guardian
  - Paragon (the board in NPC menus, OnPCStatCalcEvent bonuses)
  - Fortune
  - the power recommendations
- **Monsters:** one custom guardian (a clone of an existing sprite with its own skills and phases), and corrupted
  variants of a few families for Dread (not built).
- **Portal:** a Paragon and records page.
- **Tests:** Paragon's power at 50 checked against the budget through deploy/power; a dry load; a test that a
  Waystone's options give the run its tier and modifiers.

What it leaves out on purpose: Honors beyond the first, the Ledger, the Sanctum, Hell, the Codex and runes. Each of
these needs Waystones and Paragon to be settled first.

## 21. Where each question is answered

1. Endgame identity: sections 1 and 3.
2. The loop after 99: section 3.
3. Existing foundations: section 2.
4. Paragon: section 4.
5. Account-wide power: section 5.
6. Practical instance variety: section 7.
7. Instance ideas beyond the brief: section 7 (Nests, Commanders, Rescue, Ritual, Purge, Sieges, the Mirror,
   Vault Waystones) and section 14 (Breaches).
8. Variety from reuse: section 7, "One framework" and "How much variety this gives".
9. Daily and weekly bonuses: section 9.
10. Target farming: section 10.
11. Character power: section 4, "Character power level".
12. From a new 99 to pinnacle: section 15.
13. Keeping RO maps, monsters, cards and MVPs relevant:
    - Rift maps as Waystone maps and the Hot Zone.
    - Sigils that need official items from MVPs' maps.
    - Official MVPs as Empowered and Uber bosses.
    - Card luck and album duplicate ranks.
    - Corrupted variants of iconic monsters.
14. Character and equipment progression: section 12.
15. Builds across content: section 12, "Every build gets a home", and the immunity rule in section 6.
16. Fixed, adaptive and chosen difficulty: section 6, "Scaling rules".
17. Rewards that work together: sections 3 and 11.
18. Solo and small groups: section 13.
19. Chase items and goals: sections 8, 11 and 12 (mythics, Ancient uniques, Torment, legendary charms, Vault
    Waystones, records).
20. Technical limits: section 16.
21. Redundant or low-value ideas: section 17.
22. Ideas from other games: section 18.
23. Foundational and later systems: section 19 (phases 0 and 1 are the foundation).
24. A phased roadmap: section 19, with the first milestone in section 20.

## 22. Decisions for the owners

Each has a recommendation; silence means going with it.

1. **When does the endgame start relative to the Acts 2 to 5 pass?** Recommended: phase 0 alongside the act work, and
   phase 1 after Act 2's pass finishes. Both are done.
2. **Paragon for classes that can't be reborn** (Gunslinger, Ninja, Super Novice, Star Gladiator, Soul Linker)?
   Recommended: yes, at 99 with the highest job level, as class mastery's rank 3 does. Superseded by #171: Paragon comes
   with the third class at base level 99 and rank 3 at base level 150 (section 4).
3. **Honors chosen or all active?** Decided: the hybrid. Combat Honors are slotted (three to five), Renown adds a
   small capped bonus for the number earned, conveniences are always on, and the whole system is data built to be
   retuned (section 5).
4. **A free tier 1 Waystone forever, and Waystones sold for Marks?** Decided: yes to both, with world drops as the
   entry source and runs as the main one (section 7). No solo player should be locked out of the device.
5. **Names:** the Star Atlas stays. Waystones, the Sanctum, the World Root, the Proving Hall, Honors, the Codex,
   Fortune, the Ledger, Omens and the Hot Zone are placeholders to keep or replace.
6. **Do the act instances' daily bonus rolls stay separate from Fortune?** Recommended: yes. They serve leveling
   characters, and folding them into four charges a day would be a cut.
