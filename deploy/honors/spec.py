"""The Honors (ENDGAME.md, section 5): account-wide bonuses earned by endgame feats, for characters at Paragon.
deploy/honors/build.py writes them into npc/custom/honors_data.txt; npc/custom/honors.txt grants and applies them.

An account keeps the Honors it has earned by ID (#Honor[<id>]), never their bonuses, so changing an Honor here changes
it for everyone at the next restart. Each Honor names a feat from FEATS, and an account that has already done a feat
gets the Honor at its next login.

Each Honor has:
- id: from 1 up, never reused;
- name, and text: its bonus as the player reads it;
- feat: a key of FEATS;
- script: its bonus, run in OnPCStatCalcEvent on a character at Paragon;
- retired: True to take it out of the game while keeping its ID and every account's record of it, so setting it
  back to False restores it. Retire an Honor this way rather than removing or renumbering it.
"""
from dataclasses import dataclass

# How many Honors a character slots. Slots come with the second Honor's phase (ENDGAME.md, section 19); until then
# every earned Honor applies, so there must be no more Honors than this.
SLOTS = 12
# The most slots a character can reach, and the power (deploy/power/build.py) the strongest Honors that fill them may
# add: half of a full Paragon board, whose 50 points score about 438 for a third class (deploy/test_paragon.py).
MAX_SLOTS = 12
BUDGET = 219

# Each feat: the condition, on the attached account's variables, that says it's done, and how the player earns it.
FEATS = {
    'dread_guardian': ('#WayGuardian > 0', 'Kill the Dread guardian, Dreadmare, in a Tier 5 Waystone run '
                           "(the Star Atlas offers the fight once you've cleared Tier 5)"),
    'hell_guardian': ('#WayHellGuardian > 0', 'Kill the Hell guardian, Hellmaw, in a Tier 10 Waystone run '
                      "(the Star Atlas offers the fight once you've cleared Tier 10)"),
    'inferno_guardian': ('#WayInfernoGuardian > 0', 'Kill the Inferno guardian, Pyrehowl, in a Tier 15 Waystone run '
                         "(the Star Atlas offers the fight once you've cleared Tier 15)"),
    'havoc_guardian': ('#WayHavocGuardian > 0', 'Kill the Havoc guardian, Skyrender, in a Tier 20 Waystone run '
                       "(the Star Atlas offers the fight once you've cleared Tier 20)"),
    'strife_guardian': ('#WayStrifeGuardian > 0', 'Kill the Strife guardian, Ironmaul, in a Tier 25 Waystone run '
                        "(the Star Atlas offers the fight once you've cleared Tier 25)"),
    'revision_guardian': ('#WayRevisionGuardian > 0', 'Kill the Revision guardian, Redline, in a Tier 30 Waystone run '
                          "(the Star Atlas offers the fight once you've cleared Tier 30)"),
    'limbo_guardian': ('#WayLimboGuardian > 0', 'Kill the Limbo guardian, Stalemate, in a Tier 35 Waystone run '
                       "(the Star Atlas offers the fight once you've cleared Tier 35)"),
    'oblivion_guardian': ('#WayOblivionGuardian > 0', 'Kill the Oblivion guardian, Nobody in Particular, in a Tier 40 '
                          "Waystone run (the Star Atlas offers the fight once you've cleared Tier 40)"),
    'ragnarok_guardian': ('#WayRagnarokGuardian > 0', 'Kill the Ragnarok guardian, The Other Side, in a Tier 45 Waystone '
                          "run (the Star Atlas offers the fight once you've cleared Tier 45)"),
    'root_25': ('#RootBest >= 25', 'Finish floor 25 of the World Root (Dagny in Selvage shows you the way down)'),
    'root_50': ('#RootBest >= 50', 'Finish floor 50 of the World Root (Dagny in Selvage shows you the way down)'),
    'hall_course': ('#HallCourses > 0', 'Win ten trials in one run of the Proving Hall (Goll in Selvage lets you in)'),
}


@dataclass
class Honor:
    id: int
    name: str
    text: str
    feat: str
    script: str
    retired: bool = False


HONORS = [
    Honor(1, "Dread's Bane", 'Damage and magic damage against Boss monsters +5%', 'dread_guardian',
          'bonus2 bAddClass,Class_Boss,5; bonus2 bMagicAddClass,Class_Boss,5;'),
    Honor(2, "Hell's Ward", 'Damage taken from Boss monsters -5%', 'hell_guardian', 'bonus2 bSubClass,Class_Boss,5;'),
    Honor(3, "Inferno's Heart", 'Max HP and Max SP +5%', 'inferno_guardian', 'bonus bMaxHPrate,5; bonus bMaxSPrate,5;'),
    Honor(4, "Havoc's Stride", "Movement speed +5%, on top of your gear's", 'havoc_guardian', 'bonus bSpeedAddRate,5;'),
    Honor(5, "Strife's Rhythm", 'After-cast delay -4%', 'strife_guardian', 'bonus bDelayrate,-4;'),
    Honor(6, "Revision's Eye", 'P.ATK and S.MATK +3', 'revision_guardian', 'bonus bPAtk,3; bonus bSMatk,3;'),
    Honor(7, "Root's Comfort", 'HP recovered from skills and healing items +10%', 'root_25',
          'bonus bHealPower2,10; bonus bAddItemHealRate,10;'),
    Honor(8, "Lantern's Company", 'Damage taken from normal monsters -5%', 'root_50',
          'bonus2 bSubClass,Class_Normal,5;'),
    Honor(9, "Limbo's Tempo", 'ASPD +3% and Variable Cast Time -3%', 'limbo_guardian',
          'bonus bAspdRate,3; bonus bVariableCastrate,-3;'),
    Honor(10, "Goll's Good Word", 'Damage and magic damage against normal monsters +4%', 'hall_course',
          'bonus2 bAddClass,Class_Normal,4; bonus2 bMagicAddClass,Class_Normal,4;'),
    Honor(11, "Oblivion's Waiver", 'SP cost of skills -4%', 'oblivion_guardian', 'bonus bUseSPrate,-4;'),
    Honor(12, "Ragnarok's Aftermath", 'Damage to Struck monsters +5%', 'ragnarok_guardian', 'bonus bStruckRate,5;'),
]
