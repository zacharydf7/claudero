# Progression

The execution plan for character progression, itemization and instance rewards, approved by the owners on 2026-12-18.
Every known design question is settled here, and the goals and rules below settle new ones. The owner's job is to
playtest at each gate and judge the feel. The implementer's job is to build each phase until its acceptance criteria
pass. The research behind it (current state, other games, alternatives) is in the owners' research doc; where the two
differ, this file wins.

- **The owner** plays each gate's build on the test server for 30 to 60 minutes and reports how it felt (Playtest
  guide). A playtest finding beats any number in this plan.
- **The implementer** (any working session) follows the decisions as written. A new question is settled with the
  decision rules under Design goals, and the choice goes in the release note as a line starting "Decision:". The owner
  can overturn any decision later with a board item. Nobody waits for an answer.
- **Escalation** is rare and listed at the end: only when a goal would change, a phase grows a size, or gates keep
  failing.
- **Other work:** the #191 band content keeps going. Phases 0 and 1 change nothing players see, so they run alongside
  it.

## Design goals

Eight goals, ranked. When two conflict, the higher one wins. Each has a measure, so "is it done" is a check, not an
opinion.

| # | Goal | What it means | Measured by |
| --- | --- | --- | --- |
| 1 | Solo with investment | Each band's content can be soloed by an invested build, is easier in a duo or trio, and never needs more than three players. | The power window (Definitions) holds for every class in every band that has content for it |
| 2 | Progress every session | An hour of play always leaves something permanent that adds power: a refine step, currency toward a priced item, a Paragon point, an album or bestiary bonus. Bad luck is bounded. | Pace simulation: at least one power-bearing gain per median hour; every chase item reachable on its sure path in at most twice the median time |
| 3 | Loot stays exciting | A drop can still be an upgrade. Uniques change how a skill plays, and rolled gear still matters beside them. | Every band's drops include possible upgrades for the invested build; every unique has an effect beyond plain numbers |
| 4 | Gear grows with you | Items refine to +20 and re-forge into the next band. Investment carries forward. | Refine level, cards and fusions survive re-forging; no band forces a reset |
| 5 | Power has a ceiling | Every damage layer that gear feeds has a published cap for each band, set from measurements. | The game clamps a capped build at every cap; caps live in data |
| 6 | The portal explains and acts | The website is the companion app: it explains every system, shows the player where they stand, and runs repeatable actions so players skip in-game dialogs. | Every system has a guide, a state page and portal actions for its repeatable steps |
| 7 | Our own identity | Custom systems come first. Official Renewal systems are used only where they serve these goals. | No new system copies an official one wholesale |
| 8 | A small team can keep it | Reusable systems over one-off scripts, numbers in data files, tests for every rule. | Each phase adds tests; a tuning change is a data change |

**While only the two owners play,** nothing in the game needs preserving. Items, characters and numbers may be changed,
removed or reset whenever that gives a cleaner design, and no compensation is owed; the release note lists what
changed. When the first outside player is about to join, a goal 0 goes above all the others: no item is taken away,
and every value cut comes with compensation and a week's notice.

### Settling new questions

Apply these in order. The first rule that picks a winner decides.

1. **The higher goal wins.** Example: a cap that would stop invested builds soloing a band moves up (goal 1 beats
   goal 5).
2. **The playtest wins over the spreadsheet.** If the owner's playtest says it feels slow, it is slow, whatever the
   simulation says.
3. **Tune monsters before players.** If a band misses its power window, change the band's monsters or rewards first,
   and caps or gear last.
4. **Effects over raw numbers.** Between two ways to add power, take the one that changes how the game plays.
5. **Every chase item gets a sure path.** If a chase item (Definitions) is luck-only, add a currency or counter that
   reaches it in at most about 40 hours of play. Random field drops are exempt; they are the bonus excitement.
6. **Clean over compatible.** While only the owners play, rebuild, convert or reset instead of writing migration code.
7. **Extend before adding.** Grow an existing system (the Artisan, the Refiner, Fortune, the album) before building a
   new NPC or currency.
8. **Data over code.** Put the number in a data file the tests read, so tuning never needs a script change.
9. **Reversible over irreversible.** When two options are close, ship the one that is easier to roll back.
10. **Follow the repo's existing pattern** for anything this plan doesn't describe: the generator, NPC layout or test
    that a similar feature already uses.
11. **Unknown number: take the middle of the stated range,** ship it to the test server, and let the measurement move
    it.

If the rules still tie, pick one, ship it, and write it up as a "Decision:" line in the release note.

## Definitions

Goals 2, 3 and 6 are measured against three benchmark builds, one set for each class in each band.

- **Band:** one leveling area with its own monster level range. Each act (1 to 5) is a band. So is each third-class
  area: Emberfall, the Glassfall, the Tidefall and every later one.
- **Fresh build:** a character entering the band, wearing the previous band's invested gear and nothing from this band.
- **Invested build:** what the pace simulation gives a median player after about 20 hours in the band, using every
  system. That means median rolls; the best unique that exists for its main skill (none if there isn't one yet); weapon
  and armor at the highest level the band's own Tempering Stones reach (+6 in Acts 1 and 2, as Act 1's last monsters
  drop the plain stone, +8 in Act 3, +9 in Act 4 and +10 from Act 5 on), or the level carried over by re-forging if
  higher; the band's farmable card sets; and the expected Paragon and account layer.
- **Capped build:** every layer at the band's cap. This is the ceiling, not a target.
- **Chase item:** an item the invested build counts on (the unique for a class's main skill), an instance exclusive, or
  a mythic. Random field drops aren't chase items.
- **Power:** measured in the calculator as damage per second (DPS) against the ordinary monsters of the band's
  reference map, weighted by how many of each spawn, and effective HP (EHP) against their attacks. It counts the buffs
  the character casts on itself and can keep up alone (portal/src/calc/buffs.ts lists them). Caps, the account layer
  and the power score all use these units.
- **Session:** 60 minutes playing the band's content.

### The power window

Every band is tuned so all four columns hold for every class. These are starting targets. Phase 1 measures them, and
rule 3 (tune monsters first) applies when a band misses. Kill time has two targets. Monster HP is tuned so that the
band's middle class, the median across classes, meets the first. The second is a limit no class may go over.

| Measure | Fresh, solo | Fresh, duo | Invested, solo | Capped, solo |
| --- | --- | --- | --- | --- |
| Ordinary field monster, middle class | Killed in 3 seconds or less | Killed in 2 seconds or less | Killed in 1 to 2 seconds | One-shots allowed |
| Ordinary field monster, any class | Killed in 9 seconds or less | Killed in 6 seconds or less | Killed in 6 seconds or less | One-shots allowed |
| Field monster damage taken, per hit | 25% of max HP or less | 25% or less | 15% or less | No target |
| Band instance, full clear | May fail; not expected | 25 minutes or less | 20 minutes or less, 2 deaths or fewer | Boss fight lasts at least 90 seconds |
| Band field boss | Not expected | 10 minutes or less | 5 minutes or less | Fight lasts at least 60 seconds |

Kill times for ordinary field monsters count only the seconds spent attacking, not finding the next monster. They
replaced a target in actions (2 to 3 for an invested build), which didn't compare classes fairly: a fast skill needs
many light actions and a slow one a few heavy ones.

Caps are set per band, so the Capped column holds in every band, and the top end never forces a band to be tuned for its
strongest player. A class and band with no content for it yet (no unique for its main skill, say) is checked once that
content exists. Ranged and support classes meet the same targets with their own playstyle; a support class may count its
summons, homunculus or mercenary.

## Decisions

Every open question from the research is answered below. Each answer stands until a playtest or a measurement
contradicts it, and then the decision rules pick the change.

### Power and caps

- **Wipes are allowed.** While only the owners play, characters and items may be reset or rebuilt whenever that gives
  a cleaner design. The release note lists what was reset.
- **Numbers move freely.** "Never nerf" is retired until outside players join (Design goals).
- **Caps are set per band, by a rule:** each band's cap for a layer is 1.5 times its invested build's value for that
  layer, rounded to the nearest 5%. Caps live in a data file with one row per band, chosen by the character's level, and
  stay fixed for a release. Until phase 1 has numbers, the test server uses race 60%, size 40%, element 40%, Boss 30%
  and skill damage 100% for each skill. Melee and ranged reduction stays at 40% (#185). Critical damage is an exception
  to the rule and stays at 60%: only the Priest builds on it, with plain attacks, and following the rule would raise
  every class's cap to about 250%. P.ATK and S.MATK from gear are another: 40 each in every band, what a +20 level 5
  weapon already gives. Points from traits don't count toward it.
- **The account layer adds instead of multiplying.** Its combat part stops at 20% of the invested build's DPS and EHP
  for the band. If fresh characters miss the fresh-duo target, it rises, up to 33%. Past the cap, account progress pays
  in EXP, Item Find and conveniences.
- **Daily bonuses:** act-instance rolls stay per character, so leveling an alt keeps its bonus (ENDGAME.md decision
  6). Waystone rolls and the Memory Instance bonus chests draw on account Fortune charges, which rise from 4 to 6 a day
  and bank a week (42).
- **The "ATK %" affix becomes bAtkRate,** the Renewal-correct bonus.
- **The power score understands layers:** it scores an item by its effect on the benchmark build's DPS and EHP in the
  calculator, not by a flat sum.

### Refining

- **All equipment refines to +20 at our Refiner** and on the portal. The official refiners and enchant-grade NPCs stay
  unreachable.
- **Nothing ever breaks.** From +5, a failure drops one level instead, never below +4. A Warding Seal keeps the level
  on a failure at any level, so Seals keep their use. Each failure raises the next attempt's chance until a success
  resets it.
- **Costs come from the band:** each band's materials and zeny pay for refines, so every band and instance keeps a
  lasting sink.
- **Uniques and mythics:** +10% of their own lines per level up to +10, as today, then +5% per level from +11 to +20,
  or 2.5 times at +20. The random rolls on Act uniques scale only up to +10.
- **Milestones:** at +15 an endgame unique's effect improves one step, as its template defines. At +20 it opens a
  second fusion slot, and the crafting classes' uniques (#322) also gain an effect of their own. Every item glows at
  +20. Phase 3 ships the glow; the +15 and +20 unique steps come with the templates in phase 4.
- **Other gear** gets Renewal's own per-level refine bonuses. Rolled affixes never scale with refining.

### Uniques and mythics

- **Two kinds of unique.** Act uniques (drop level below 99) stay as they are, three random rolls included: they are
  progression through the acts. Endgame uniques (99 and up) use the new structure: fixed lines for their slot and tier,
  an effect that changes how a skill plays, and fusion slots instead of rolls.
- **Fusion:** an endgame unique has one fusion slot, and a second at +20. Fusing consumes a rolled item of the same slot
  and copies one of its affixes, capped by the unique's tier budget. Fused affixes don't scale with refining.
- **Moving a bonus (#229):** gear that rolls its own bonuses can trade one of them for a rolled item's in the same way,
  one moved bonus per item, for zeny and Shard Dust.
- **Existing copies** of uniques that change are converted by the simplest script that works, or replaced (rule 6).
- **The 25 skill uniques that drop at level 99 stay** as Act 5 capstones for second-class skills.
- **The 14 that drop at level 100 or above are rebuilt** as wave 1 uniques for third-class skills, keeping their names
  and looks where they fit.
- **Older skills that Renewal still uses carry on:** if phase 1 ranks a first- or second-class skill among a third
  class's top three, its Act uniques may be re-forged past 99. The rest stop at 99.
- **New endgame skill uniques, in waves:** wave 1 has three for each of the 13 core third classes, one for each of the
  class's top three skills in the phase 1 calculator, so 39 in all (the 14 rebuilt ones among them). They drop where
  each class's endgame starts and re-forge into later bands. Wave 2 covers Kagerou and Oboro (who share three),
  Rebellion, Star Emperor and Soul Reaper, and wave 3 the Super Novice and the Summoner. The fourth classes get theirs
  with the first band they can enter, since they start at level 200. Tier 6 (Empyrean, from level 170) starts with one
  for each third and expanded class, mostly for a skill its Tier 5 ones don't support, and the Forge's Heart adds a
  second (from level 185). When a tier gets a second wave, its roll doubles from the level that wave starts at, and a
  third wave triples it, so the earlier ones keep dropping as often. Tier 7 (Unwritten, from level 200) starts with one
  for each fourth and expanded class, and two for those with two weapons or two ways to play; most tie two of its
  fourth-class skills together, some through AP. The Standstill adds as many again (from level 215), for a second way to
  play, and the Vacancy a third (from level 235). Every one changes how its skill plays (goal 3). A unique's own damage
  bonus for a skill stays under the band's cap even at +15, where it's 2.25 times as large, so every refine level
  counts: at most 180% at level 185. A weak skill that needs more gets extra strikes or a shorter cooldown.
- **A unique or set piece fits every class that could use it and can hold it** (#293, which replaces #204's rule). One tied
  to particular skills (those it strengthens or reacts to when the wearer uses them, or if its script names none, the ones
  it was made for) is of use to the classes that learn one of them, and to those that can wear another item, card or set,
  in another slot, that grants one with a weapon the skill works with. Anything else is of use to everyone. Plagiarism and
  Reproduce don't count. A weapon needs a class with the client's picture for it, and gun classes can't use shields.
  Novices, the Super Novice's own endgame uniques and the homunculus items are left out. deploy/uniques/audit.py works the
  classes out on every build, and UNIQUE-AUDIT.md has the first audit's changes and what it rejected.
- **An item never closes to a class it's open to** without the owners' approval, even when the rule wouldn't open it today.
- **Uniques that connect classes:** an enabler grants one skill at level 3 to 5, never a mastery, in a slot anyone can
  use, and has at least two uniques that strengthen the skill. A payoff in such a slot strengthens a skill an enabler
  grants. Each has a source of its own, on a different map from the others. The game shows a synergy only once a character
  wears both halves; the full list is a spoiler on the Wiki.
- **The sure path for skill uniques:** each can also be bought with Marks at its band camp and on the portal, priced at
  about 40 hours of band play.
- **Mythics are rebuilt for Renewal after wave 1:** each targets 1.5 times the best unique build its class can wear
  otherwise with its usual skill, averaged over the third-class bands. Third and fourth classes may wear them, and new
  mythics target their skills. Phase 0 ports the two signatures that are switched off under Renewal.

### Gear growth

- **Gear steps:** tiers stay as DESIGN.md sets them (tier 5 from level 100, tier 6 from 170). Each band is one step: the
  acts are tiers 1 to 4, and each later band is a step inside tier 5 or 6, with slightly higher base stats and affix
  ranges than the one before. Uniques alone have a tier 7, from level 200, which starts at Selvage's step. A character's
  level still caps the step its gear uses (#183).
- **Re-forging:** the Artisan, and the portal, move an item up one step at a time, up to the highest band the character
  has opened. It works on rolled gear, Masterworks and endgame uniques, and on Act uniques only under the older-skills
  rule above. It costs that band's Tempering Stone, and half where the account already owns a higher-band item for the
  slot.
- **What carries over:** refine level, cards and fusions. Affixes keep their place in the new step's range, so a roll at
  80% stays at 80%.
- **How an item stores its step** is the implementer's choice, as long as the criteria pass and the client and portal
  show it.

### Selected official gear

Official Renewal gear comes in only as selected pieces, retuned to this plan's caps and earned our way, never as whole
families. Shadow gear is the first.

- **Shadow gear is the alternative to charms.** Both use the same six slots, so wearing one gives up the other. Charms
  stay the random option: rolled bonuses, with a lucky roll to chase. Shadow gear is the predictable one: fixed
  bonuses that grow with refining, and a set bonus.
- **Sets are two or three pieces,** so there's always room for charms beside them, unique charms included.
- **Charms don't refine.** They carry only rolled bonuses, which never scale with refining, so they're the exception to
  "all equipment refines to +20".
- **Shadow gear counts toward the same caps** as other gear. Ignoring DEF or MDEF, which many official sets do, gets a
  cap for each band like any other layer before a set that uses it ships.
- **It's found by playing.** Pieces drop from a third-class band's elites and bosses, and more often from the final
  boss of an instance whose monsters match the band's levels. The median player finds a full set in about 20 hours of
  band play.
- **Marks are the sure path:** every piece is also sold for Marks at its band camp and on the portal. Buying a full set
  takes about 40 hours of band play, so Marks fill in the piece that won't drop.
- **Pieces that boost one skill wait for the pilot.** If its gate passes, they follow for the slowest classes first.

### Instances and currencies

- **Marks are the pity system.** They build up over time and fill the gap when a piece won't drop; they're never the
  main way to get gear. Skill uniques and selected official gear each have at least two ways to be found in play, such
  as field monsters and an instance, with Marks beside them. Instance exclusives keep their relics as pity instead.
- **Marks are a steady stream, not a flood.** Every hour of play pays some, enough for a small purchase every session or
  two and a chase item about every 40 hours. What a player would want to buy in that time costs at least twice what
  they earn, so each purchase is a choice. Income counts every source, one-time rewards (album, bestiary, Codex)
  included. When Marks pile up, cut what pays them first and add sinks second; raise prices last.
- **Every Memory Instance gets a relic exchange** at its guide. Bangungot Hospital goes first, as the #193 pilot.
- **Relics are tradable, and every relic exchanges to Shard Dust** at a fixed loss.
- **Each instance has at most one exclusive unique.** It drops at 2% from the final boss and can always be bought with
  relics. Price it so the median player affords it after about 15 hours in that instance.
- **A run may be short, but it pays for the time it takes.** Once the day's bonus runs are used up, a run's EXP, zeny,
  materials and gear are worth 1 to 2 times the same minutes of hunting in its band. Minutes come from the clear times
  the server logs, for characters of the run's level, never from an estimate.
- **No lockouts:** entry is unlimited and every clear pays relics. The boss's bonus chest costs one Fortune charge.
- **Bangungot's completion reward** pays on the first clear only, so relic prices hold.
- **Each instance's guide stands at the camp of the band** that matches its monster levels. Nidhoggur's Nest and the
  Dragon's Hoard both stay.
- **New Marks sinks:** paid Paragon respecs and band stones for bands already cleared.
- **Candy Canes:** Santa's shop in December, and a Shard Dust exchange the rest of the year.

### Upgrade materials

Upgrade materials are the items spent to improve gear: Tempering Stones and band stones, refine materials, Warding
Seals, relics and fusion inputs. Each drop should feel valuable, so none drops like candy; and because progress needs
many of them, none may become a bottleneck either.

- **Rare drops, many sources.** A material drops a few times an hour, never dozens. Volume comes from breadth instead:
  each material has at least three sources (field monsters, elites and bosses, an instance or Venture, an exchange for
  Shard Dust or Marks), and at least one of them is sure (an exchange or a guaranteed boss or quest reward).
- **Supply follows demand, by a rule:** the pace simulation compares each material's median income per hour with what
  the pace targets consume (for example, +10 to +15 in about 10 hours). Income lands between 1 and 1.5 times the need.
  Below 1 is a bottleneck; above 1.5, the drop stops feeling special.
- **When a material drops too often, make it rarer and worth more:** cut the rate and lower how many each step needs,
  rather than keeping a flood of small ones.
- **Drops are noticed and explained:** a material drop stands out in game (an announcement or a color), and the portal
  lists its sources, rates and expected income per hour.
- **Surplus has an exit:** spare materials convert to Shard Dust, so a lucky streak is never wasted.

### Data and process

- **Live data:** phase 1 may read a nightly dump on the PC, never live queries on the server. The dump keeps only game
  data (characters, classes, levels, inventories, storage, account bonuses), with no logins, passwords, emails or IP
  addresses. It is stored outside the repo in a gitignored path and never published.
- **Release notes** list anything removed, reset or rebuilt. No compensation is owed while only the owners play.
- **#193 order:** the Bangungot pilot starts once the #191 act second parts are done, or earlier alongside phase 2 if
  #191 stalls.

### Portal

- **The portal is the main place for planning and repeatable actions.** In-game NPCs stay for everything, but a player
  should never need a dialog for a step they repeat.
- **Actions use the existing request queue:** the portal adds a web_request row and npc/custom/webrequests.txt applies
  it in game, as refining, crafting and Paragon already do. The portal never writes game tables directly.
- **One calculator, in the portal:** the damage calculator and pace simulation are TypeScript modules in portal/src,
  tested in portal/test, run from the portal's command line for reports, and shown to players as a build check page.
  The tests, the tools and the players all use the same numbers.
- **Every system ships with three portal parts:** a guide in portal/src/guides, a page showing the player's state, and
  actions for its repeatable steps.
- **Odds are shown, not hidden:** refine chances and the failure counter, relic balances and prices, drop chances for
  exclusives, and an estimate of hours to each priced item.

## Roadmap

Eleven phases. Measure first, then the foundation, then systems that grow gear, then content on top. Each phase ships
when its boxes are ticked and the owner has played its gate. Sizes are relative: S is days, M is a week or two, L is
several weeks.

What each phase needs first:

- Phase 0 needs nothing and runs any time. Phase 1 needs only the test server from phase 0.
- Phase 2 needs phase 1's numbers and phase 0's fixes.
- Phase 2a (the danger pass) needs phase 2 and comes right after it.
- Phase 2b (the Bangungot pilot) needs phase 1's pace simulation and the #191 act second parts.
- Phase 3 needs phase 2. Phase 4 needs phase 3. Phase 5 needs phase 4.
- Phase 3b (the shadow gear pilot) needs phase 3, and nothing waits for it.
- Phase 6 needs phase 2b and phase 5.
- Phase 7 needs phase 4 and then runs alongside the rest.

### Phase 0: fixes (S)

Builds: small fixes that need no design.

- [x] A test server runs on the PC from the GitHub-built image, throttled like the dry load, loads the dump, and has a
  script that makes benchmark characters
- [x] No NPC, warp or item reaches the official refiners or enchant-grade NPCs (a test greps the scripts)
- [x] The two mythic signatures switched off under Renewal work on Renewal, with a test for each
- [x] Bangungot's completion reward pays on the first clear (quest 9223 no longer set on entry)
- [x] ENDGAME.md, INSTANCES.md and MYTHICS.md match the code

Playtest: none.

### Phase 1: measure (M)

Builds: the damage calculator, a portal module that follows battle.cpp's Renewal layers; fresh, invested and capped
builds for every class in every band; the pace simulation; a report on the owners' characters from the dump; and the
portal's build check page, which shows a character's DPS and EHP by layer against its band's window.

- [x] On the test server, the calculator matches in-game damage within 5%: the average of 20 or more hits on a fixed
  dummy, for at least 10 cases covering physical, magic, crits and skills
- [x] Each layer's real maximum today is reported, with the characters that reach it
- [x] Caps are computed by the cap rule, one row per band, and written to a data file
- [x] Each third class's top three skills are listed
- [x] The pace simulation reports median and unlucky (90th percentile) times for every chase item
- [x] Each upgrade material's sources, drop rates and median income per hour are listed, with its ratio to what the
  pace targets consume
- [x] The build check page works for every class
- [x] A one-page summary for the owner

Playtest: the owner plays an invested benchmark character in one band for 30 minutes. Does the window's speed feel
right?

### Phase 2: foundation (M)

Builds: per-band layer caps enforced in the game's source, the additive account layer, the Fortune changes, the ATK %
conversion, the layer-aware power score, and upgrade material drop rates retuned to the supply rule. On the portal:
each character's layers against their caps, Fortune charges with what they can buy, and each material's sources and
income.

- [x] On the test server, a capped build's damage is clamped at each cap, and a test checks it in game, not only in the
  calculator
- [x] Every invested benchmark that has content in its band sits inside the power window. The benchmarks wear no
  uniques, and four are over 6 seconds without one: Priest in Acts 2, 4 and 5, and Sage in Act 5. The best unique
  each can wear brings them to between 3.4 and 5.1 seconds. Act 1's middle class, at 0.9 seconds, stays under the
  window: the HP to slow it to a second would put the Acolyte past 6.
- [x] Every upgrade material's income is 1 to 1.5 times its need, from at least three sources, one of them sure
- [x] The release note lists every number that changed

Playtest: the owner plays their own main before and after on the test server. Current content still soloable?
Anything that felt good now gone?

### Phase 2a: danger pass (S)

One or two monsters almost never hit a character with high Flee. Later on, everyone else is already in danger: by the
calculator, the plain swings of five monsters left alive kill a band's middle class in about 25 seconds in Act 3, 12 in
Act 4, 8 in Act 5 and 3 in the Tidefall. So the pass must reach the first without adding to the second.

Builds: Guided Attack, a normal swing that Flee can't dodge, on two to four of the commonest melee monsters of each
field map. It replaces a swing, so it does little to characters who already get hit, and it reaches 3 cells, so casters
can still keep their distance. It never disables. Monsters wait 5 seconds between them, and up to 12 on maps where the
middle class would otherwise die too soon. Monster HIT stays as it is, because it would hurt everyone who gets hit
today. The starter map, Greenwood Road (levels 1 to 12), is left out.

Then the monsters' attack skills, which the power window never counted. An elemental attack at level 3 deals three
swings' damage, and the hardest attack, Brandish Spear, took up to all of a class's max HP. Their levels come down until
each hit meets the window's 15% for every invested class, and hits that land together take 25% at most. An attack that
can't fit at level 1 goes. They are rare (mostly 3% to 10% of a monster's turns), so this removes sudden deaths without
making a map much safer. Bosses and rare spawns are left out, and so is the Smugglers' Mine, which only blows up 2
seconds after it's hurt.

- [x] Every field map but the starter has two to four common melee monsters with Guided Attack, at least 5 seconds
  apart, and a test checks every map
- [x] On the test server it lands on a character with 5,000 extra Flee for a normal swing's damage, also from monsters
  the character never attacks, and a monster without it lands almost nothing
- [x] On every map, five monsters left alive need at least 15 seconds to kill the middle class, or at most 8% less time
  than without the pass, and a test checks it
- [x] Every attack skill of the field maps' ordinary monsters meets those limits, and a test checks them all
- [x] On the test server, eight kinds of attack skill match the calculator within 5%

Playtest: the owner hunts on one mid-level map and in the Tidefall, there also with the Warlock. Did I need healing
items? Did a large pack worry me? Did any death feel unfair? Was the Warlock no harder to play than before?

### Phase 2b: Bangungot relic pilot (S)

Builds: the relic exchange at Bangungot's guide (Bayani Boots, the tattoo, a Hatter hat, the Shard Dust exit),
unlimited entry, the bonus chest on a Fortune charge, and the exchange on the portal with relic balances, prices and
hours to each item.

- [x] Every relic has a Shard Dust exit
- [x] The pace simulation takes each kind of run's length from logged clear times instead of its 15-minute guess, and
  Venture boss drops are retuned where a shorter run makes them too common
- [x] The pace simulation puts the median player at the exchange's top item within about 15 hours
- [x] Clear times and spending are logged for review

Playtest: the owner runs Bangungot three times. Does each clear feel worth it? Is the next purchase in sight?

### Phase 3: refining to +20 (M)

Builds: the +11 to +20 track at our Refiner and on the portal, no breaking at any level, the rising success chance,
band material costs, and the +20 glow. The portal shows each attempt's chance and the failure counter. Also a Marks
pass, before later phases set prices in Marks: the pace simulation counts every source and sink, then payouts and prices
move until the Marks rule under Instances and currencies holds. The portal lists what pays Marks and about how much an
hour.

- [x] No code path breaks an item, and a Warding Seal keeps the level on any failure
- [x] A unique's lines scale +10% per level to +10, then +5% per level to +20, and tests check the scale
- [x] Pace: the median player takes one item from +10 to +15 in about 10 hours of band play, and to +20 in about 30
  more
- [x] On the test server, a +20 capped build is still clamped at the caps
- [x] In every band, the median player's Marks income from all sources covers a small purchase every session or two and
  a chase item in about 40 hours, and what they'd want to buy costs at least twice that income

Playtest: the owner refines one item from +10 on the test server. Is each attempt tense but fair? Does +15 feel like an
event?

### Phase 3b: shadow gear pilot (S)

Builds: four small shadow gear sets for third classes (physical, magic, tank and support), chosen from the official
ones and retuned; their drops from elites, bosses and instances; refining them at our Refiner and on the portal; their
Marks prices at the band camps and on the portal; a cap on ignoring DEF and MDEF if a set uses it; and a portal guide
that compares them with charms and lists where each piece comes from.

- [x] In the calculator, a full set at +10 has 90% to 110% of the DPS or EHP of the same number of well-rolled charms,
  whichever its role is, for the middle one of the classes it's for, and 70% to 130% for any of them
- [ ] Every benchmark still sits inside the power window with the better of the two
- [x] On the test server, a capped build wearing a +20 set is still clamped at the caps
- [ ] Every piece drops in the field and in an instance, and has a Marks price. The pace simulation puts a full set at
  about 20 hours from drops and about 40 from Marks alone

Playtest: the owner plays a third class with a set, then with charms. Was choosing between them a real decision?

### Phase 4: uniques (L)

Builds: endgame unique templates; fusion at the Artisan and on the portal; the +15 and +20 refine milestones; the 14
rebuilt uniques and the rest of wave 1 (39 third-class skill uniques); their Marks exchange at band camps and on the
portal; Bangungot's exclusive unique; and a portal unique browser with each unique's effect, lines and price. Existing
copies are converted or replaced.

- [x] Each of the 13 core third classes has three skill uniques at 99 and up, each also sold for Marks
- [x] Every unique has an effect beyond plain numbers
- [x] Every unique's power score falls inside its tier's range
- [x] No character or storage row points at an item ID that no longer exists (a test scans the dump)

Playtest: the owner plays a third class with a wave 1 unique. Does it change how the skill plays, or only how hard it
hits?

### Phase 5: re-forging (L)

Builds: band Tempering Stones, re-forging at the Artisan and on the portal with a cost preview, the high-water
discount, and a gear step for each band past tier 4. Masterworks go first.

- [x] Refine, cards and fusions survive a re-forge, and a test checks it
- [x] Affixes keep their place in the new step's range
- [ ] The client and the portal show an item's band (the portal does; the client's badge needs a look in the game)
- [x] Pace: a fresh build re-forged one band reaches the fresh-duo target. One class needs a unique as well: the
  Sorcerer takes 7.2 seconds in the Tidefall without one and 4.5 with the Miasma Censer, and 7.7 and 4.4 in Soulfall,
  whose dead resist its poison, so Soulfall's first quest gives a Sorcerer one. Re-forged gear also killed too fast in
  Emberfall Hollow and the Glasstorm Wastes, so their monsters have 20% and 50% more HP.

Playtest: the owner re-forges a favorite item into the next band. Does keeping it feel better than replacing it?

### Phase 6: instance economies (M)

Builds: relic exchanges at the other five Memory Instances, their exclusive uniques, the guides moved to their band
camps, Old Glast Heim's own custom upgrade ladder in place of the official enchant NPCs, the new Marks and Candy Cane
sinks, and every exchange on the portal.

- [x] Every currency has at least one repeatable sink (deploy/test_currencies.py lists each currency and its sinks)
- [ ] Each exclusive unique has a relic price on the 15-hour rule. The prices are in, but every instance's run counts as
  14.5 minutes, the one clear logged so far: tick this once each has three clears of its own
- [x] Every portal leads to one fixed place

Playtest: the owner spends an evening in Memory Instances. Is there a reason to run each one?

### Phase 7: mythics and later waves (L, ongoing)

Builds: mythics rebuilt for Renewal, wave 2 for the expanded classes, wave 3 for the Super Novice and the Summoner, and
new bands' uniques and stones as each band opens, the fourth classes' among them.

- [x] Each mythic lands at about 1.5 times its class's best unique build in the calculator
- [x] Wave 2: Kagerou and Oboro, Rebellion, Star Emperor and Soul Reaper have their uniques, which only they can wear
- [x] Wave 3: the Super Novice and the Summoner have theirs, and Foxtail staves drop, so a Summoner has a weapon
- [ ] Every class has skill uniques in every band it can enter

Playtest: one per wave, on the newest class covered.

## Standing criteria for every release

These apply to every release in every phase, beside that phase's own boxes. Most are tests the release script runs, so
nobody has to remember them.

**Players**

- The release note lists anything removed, reset or rebuilt. Once outside players join, nothing they own is removed,
  and every value cut comes with compensation.
- Fetch quests count Kafra storage; menu options contain no colons; player text is in American English.
- One release note per push, tagged by item number, with a "Decision:" line for each choice made under the decision
  rules.

**Balance**

- On the test server, the game clamps a capped build at every cap, and in the calculator every invested build stays
  inside its band's power window.
- Each new item's power score falls inside its tier's range.
- Every chase item (Definitions) has a sure path whose price is at most twice the median time to get it.
- Every currency has at least one repeatable sink.
- Every upgrade material, including new ones, meets the supply rule: income 1 to 1.5 times its need, at least three
  sources, one of them sure.

**Portal**

- Every player-facing system has a portal guide and a state page, and each repeatable step has a portal action through
  the web_request queue.
- Guides read their numbers from the same data files as the game where they can, so they never drift. Portal tests
  pass.

**Engineering**

- All deploy tests pass, and each new rule comes with a test.
- New numbers live in data files the tests read, not inside scripts.
- Scripts pass the dry load on the PC; nothing compiles on the live server.
- Live restarts follow the batching rule: about hourly while players are online, urgent fixes at once.
- DESIGN.md, ENDGAME.md and the other design docs match the code by the end of the phase.

## Playtest guide

The owner judges feel; the implementer turns that feel into numbers. Every gate uses the same six questions, so
results compare across phases.

**Setup.** For each gate, the implementer makes test-server characters with a script: the class and band the gate
names, at the fresh, invested or capped benchmark as the phase asks. The owner can also bring their own character over
from a dump.

**The six questions**, each answered in a word or a line:

1. **Progress:** did I gain something permanent this session? What?
2. **Solo:** could I do it alone? How close did it feel: easy, tense or impossible?
3. **Excitement:** did any drop or roll make me stop and look?
4. **Choice:** did I make a real decision, or was there one obvious answer?
5. **Chore:** did anything feel like a chore I'd skip if I could?
6. **Portal:** could I do the repeatable steps on the website, and did its guide answer my questions?

**Reporting.** One board post per gate with the six answers and anything else that stood out. A post doesn't need
numbers or a proposed fix.

**What happens next.** The implementer maps each answer to a lever: progress to drop rates, refine costs or relic
prices; solo to monster tuning first, then caps; excitement to drop tables and affix ranges; choice and chore to the
design of that system. The change ships to the test server, and the same character replays the gate. The solo question
is asked of the benchmark the gate names, so a fresh build failing where the window allows it doesn't count. A gate
passes when no answer is "impossible" or names a chore.

## Escalation and scope

Ask the owner only in these cases. Everything else is settled by the decision rules and recorded in the release note.

- **A goal would have to change:** for example, no tuning lets invested builds solo a band inside its caps.
- **A phase grows a size:** S becomes M, or M becomes L.
- **Two gates in a row fail** on the same question after tuning.
- **The first outside player is about to join:** goal 0 switches on, so list everything not yet ready for it.

Wipes and resets need no sign-off; post them on the board a day ahead. When asking, give the owner a recommendation and
a deadline. If there's no answer after a day, proceed on the recommendation.

**Out of scope for this plan:** PvP and War of Emperium balance, the Cash Shop, new classes, official Renewal enchant
systems, official Renewal gear beyond the selected pieces (Selected official gear), and events (they keep their own
rules: custom monsters and rewards, no official loot). A change in any of these that touches progression still meets the
standing criteria.
