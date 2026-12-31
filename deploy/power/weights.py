"""Power per point of each item bonus, for deploy/power/build.py (#45 on the request board).

They're tuned so gear that fits a character's level adds about as much power as the level itself (base level x 10),
which is why an area recommends 20 power per level at the midpoint of its level range (npc/custom/acts.txt).
"""
# bonus <type>,<value>: power per point (flags with no value count as one point). Negative weights for bonuses where
# lower is better (cast time, delay). Names are matched without case, as item scripts write them both ways (bMaxHPrate,
# bMaxHPRate).
BONUS = {
    'bStr': 5, 'bAgi': 5, 'bVit': 5, 'bInt': 5, 'bDex': 5, 'bLuk': 3, 'bAllStats': 28,
    'bBaseAtk': 1, 'bAtk': 1, 'bAtkRate': 5, 'bMatk': 1, 'bMatkRate': 5,
    # Renewal (#172): a point of DEF cuts damage by about a fifth of what it did before renewal, MDEF a little less
    # than before, and ASPD and cast time bonuses give less as a character gets faster.
    'bDef': 1.6, 'bMdef': 3.5, 'bDefRate': 2, 'bDef2Rate': 1,
    'bMaxHP': 0.05, 'bMaxHPrate': 4, 'bMaxSP': 0.1, 'bMaxSPrate': 2,
    'bHit': 1, 'bHitRate': 1, 'bFlee': 1.5, 'bFlee2': 4, 'bCritical': 2, 'bCritAtkRate': 2, 'bCriticalLong': 2,
    'bAspd': 15, 'bAspdRate': 4, 'bCastrate': -3, 'bVariableCastrate': -3, 'bDelayRate': -3, 'bSpeedRate': 2,
    'bSpeedAddRate': 2, 'bLongAtkRate': 4, 'bShortAtkRate': 4, 'bLongAtkDef': 2, 'bNearAtkDef': 2, 'bMagicAtkDef': 2,
    'bHealPower': 2, 'bHealPower2': 1, 'bHPrecovRate': 0.3, 'bSPrecovRate': 0.3, 'bUseSPrate': -1,
    'bSplashRange': 20, 'bNoKnockback': 10, 'bNoCastCancel': 30, 'bNoGemStone': 10, 'bNoMagicDamage': 5,
    'bShortWeaponDamageReturn': 1, 'bLongWeaponDamageReturn': 1, 'bMagicDamageReturn': 1, 'bAbsorbDmgMaxHP2': 10,
    'bHPGainValue': 0.5, 'bSPGainValue': 1, 'bMagicHPGainValue': 0.5, 'bMagicSPGainValue': 1,
    'bLongHPGainValue': 0.5, 'bLongSPGainValue': 1, 'bHPDrainValue': 1, 'bSPDrainValue': 2,
    'bHPLeech': 10, 'bAtkRange': 10, 'bIntravision': 5, 'bDoubleRate': 2, 'bPerfectHitRate': 1, 'bNoRegen': -20,
    'bBreakArmorRate': 0.01, 'bBreakWeaponRate': 0.01, 'bNoSizeFix': 40, 'bNoWalkDelay': 10,
    # The fourth classes' traits (#183): a trait point is worth about two stat points, P.ATK and S.MATK about a percent
    # of damage, RES and MRES a little.
    'bPow': 10, 'bSta': 10, 'bWis': 10, 'bSpl': 10, 'bCon': 10, 'bCrt': 10, 'bPAtk': 5, 'bSMatk': 5, 'bRes': 1,
    'bMRes': 1,
    # A mythic's formula change (MYTHICS.md) counts as much as one mechanic (DEFAULT_MECHANIC).
    'bBreakerWill': 20, 'bUnboundSpirit': 20, 'bHundredBeads': 20, 'bFistOfFury': 20,
    'bNextRow': 7, 'bBloodPrice': 10, 'bCrescendo': 4,
    # Gatling Fever without its slower walk and lower flee (the Hailstorm Gatling).
    'bSteadyFever': 10,
    # Tier 6 rules: both Walks' trails, traps that go off twice (one mechanic each), and a refused stun, by its seconds.
    'bSplitTrail': 20, 'bTrapEncore': 20, 'bOrderRefused': 10,
    # Out of monsters' sight after this many seconds without an attack (the Silver Cloche): about one mechanic.
    'bUnnoticed': 4,
    # Going back instead of dying, so many times an hour (the Pallet Jewel): one mechanic at 20.
    'bGoBack': 1,
    # Percent more damage for each of up to five followers a small god has, and for each of up to ten monsters around
    # (the Platform Shoes): one mechanic at 3.
    'bFollowedRate': 5, 'bCrowdRate': 7,
    # The jobs of Folio's hats, by their bits: all three (the Registrar's Three Hats) are one mechanic.
    'bHats': 3,
    # The percent of a hit that whatever's nearest to the target takes as well: one mechanic at 30 (Strings Attached). And
    # percent more damage to monsters on a thread.
    'bTieNearest': 0.7, 'bTiedRate': 1,
    # The percent more damage to the race that was killed last, and half as much less from it, for 20 seconds: a crowd of
    # one kind keeps it going, a mixed one doesn't.
    'bLearns': 1.2,
    # The percent more damage to whatever still has all of its HP: only the first of the hits that a kill takes, and more of
    # it the sooner things fall.
    'bFirstBlow': .35,
    # The percent more damage from where a monster isn't looking. It turns to whoever it fights, so alone it takes a pinned
    # one, a summon or a trap, or whatever's after somebody else.
    'bFromBehind': .35,
    # The percent more damage to monsters that are Struck, which takes a Hallmarked one's blow, or one of the mill's hammers
    'bStruckRate': .5,
    # The first hit on each monster that's Struck is critical: one hit of the several that a kill takes
    'bStruckCrits': 20,
    # The hardest of every ten hits lands again: twice as hard, that's about a fifth more damage
    'bSecondLook': .5,
    # The percent more damage to whatever stands in one of the lights its wearer leaves behind: about half of the time
    'bLanterns': 2.5,
    # The percent of the hardest hit that everything nearby takes that wasn't hit. It's worth nothing to somebody who hits
    # all of it anyway, and a lot to somebody who hits one at a time.
    'bEvenShare': 1.5,
    # The percent of what monsters do to its wearer that waits, and that a kill takes away: about half of it never lands
    'bPutOff': 1.5,
    # The percent more damage for each level of Mastery, of which a player has about two of whatever they hunt
    'bByHeart': 10,
    # The percent more damage to whatever hasn't hurt its wearer lately: about half of what they fight
    'bUnhurt': 2.5,
    # No combat value: unbreakable or unstrippable gear, weight, healing items, stealing, job changes and respawning.
    'bUnbreakableWeapon': 0, 'bUnbreakableArmor': 0, 'bUnbreakableHelm': 0, 'bUnbreakableGarment': 0,
    'bUnbreakableShield': 0, 'bUnbreakableShoes': 0, 'bUnstripable': 0, 'bUnstripableWeapon': 0,
    'bUnstripableHelm': 0, 'bUnstripableShield': 0, 'bAddMaxWeight': 0, 'bAddItemHealRate': 0,
    'bAddItemSPHealRate': 0, 'bAddStealRate': 0, 'bClassChange': 0, 'bRestartFullRecover': 0,
}
# bonus2 <type>,<target>,<value>: power per point, by target where it matters.
BONUS2 = {
    # RC_Player_Human repeats RC_DemiHuman for players, whose race it is, so it counts nothing here.
    'bAddRace': {'RC_All': 5, 'RC_Player_Human': 0, '*': 1.5},
    'bSubRace': {'RC_All': 4, 'RC_Player_Human': 0, '*': 1.2},
    'bAddEle': {'Ele_All': 5, '*': 1.5}, 'bSubEle': {'Ele_All': 4, 'Ele_Neutral': 3, '*': 1.2},
    'bAddSize': {'Size_All': 5, '*': 2}, 'bSubSize': {'Size_All': 4, '*': 1.5},
    'bAddClass': {'Class_All': 5, 'Class_Boss': 2.5, 'Class_Normal': 3}, 'bSubClass': {'Class_All': 4, '*': 2},
    'bMagicAddRace': {'RC_All': 5, '*': 1.5}, 'bMagicAddEle': {'*': 1.5},
    'bIgnoreDefRaceRate': {'RC_All': 3, 'RC_Player_Human': 0, '*': 1}, 'bIgnoreMdefRaceRate': {'RC_All': 3, '*': 1},
    'bIgnoreMdefClassRate': {'*': 1.5}, 'bCriticalAddRace': {'*': 1},
    # One skill's damage, healing or cast time: a bonus of the median size (50%) counts as much as one mechanic.
    'bSkillAtk': {'*': 0.4}, 'bSkillHeal': {'*': 0.4}, 'bCastrate': {'*': -0.4},
    # How much longer one skill's effect or summon lasts: doubled, it saves a cast every few minutes.
    'bSkillTime': {'*': 0.05},
    # bonus2 bHPDrainRate,<chance>,<percent>: the chance reads as the target, so only the percent is scored.
    'bHPDrainRate': {'*': 0.3},
    'bSPDrainRate': {'*': 0.3},
    # Status chances are out of 10000 (100 = 1%); these are power per point of chance.
    'bAddEff': {'*': 0.01}, 'bAddEffWhenHit': {'*': 0.008}, 'bResEff': {'*': 0.005},
    'bAddDamageClass': {'*': 0.01}, 'bAddEff2': {'*': 0.005}, 'bComaRace': {'*': 0.05}, 'bComaClass': {'*': 0.05},
    'bSPDrainValue': {'*': 2}, 'bHPLossRate': {'*': 0}, 'bSPLossRate': {'*': 0}, 'bSPVanishRate': {'*': 0.01},
    'bAddItemHealRate': {'*': 0}, 'bAddItemSPHealRate': {'*': 0}, 'bAddItemGroupHealRate': {'*': 0},
    'bSPGainRace': {'*': 1}, 'bSPDrainValueRace': {'*': 1},
    'bAddDefMonster': {'*': 0.5}, 'bAddRace2': {'*': 1}, 'bSubRace2': {'*': 1}, 'bIgnoreDefClassRate': {'*': 1.5},
    'bHPDrainValue': {'*': 1},
    'bMagicAtkEle': {'*': 1.5}, 'bMagicAddSize': {'*': 2}, 'bMagicAddClass': {'*': 2}, 'bDropAddRace': {'*': 0},
    # Regeneration over time: the last value is the interval in milliseconds, not an amount.
    'bHPRegenRate': {'*': 0}, 'bSPRegenRate': {'*': 0}, 'bRegenPercentHP': {'*': 0}, 'bRegenPercentSP': {'*': 0},
    # No combat value: experience, drops and zeny.
    'bExpAddRace': {'*': 0}, 'bExpAddClass': {'*': 0}, 'bAddMonsterDropItemGroup': {'*': 0},
    'bAddMonsterDropItem': {'*': 0}, 'bGetZenyNum': {'*': 0},
}
# Each statement the weights can't score (autospells, autobonuses, conditional bonuses) counts this much.
DEFAULT_MECHANIC = 20
# Random options whose value isn't a bonus's points, per point: HP and SP drain (chance x 10 at a fixed amount), the
# autospells (chance x 10 at a fixed skill level), the status resistances (a percent, which the script multiplies by
# 100 for bResEff's out-of-10000 scale) and HP on each kill (three bonuses, one for each kind of attack, of which a
# kill uses one).
OPTION_PER_POINT = {173: 1, 174: 1, 117: 0.5, 118: 0.5, 119: 0.5, 120: 0.5, 121: 0.5, 122: 0.5, 123: 0.5, 124: 0.5,
                    213: 0.5, 233: 3, 234: 3, 235: 3, 236: 3}
# The skill bonus options (#183, deploy/skill_affixes) that item scripts count as mechanics instead: power per percent,
# as for a skill's damage, but half for SP cost. Delay and cooldown options cut a percent of the skill's base time.
SKILL_OPTION = {'bVariableCastrate': -0.4, 'bFixedCastrate': -0.4, 'bSkillDelay': -0.4, 'bSkillCooldown': -0.4,
                'bSkillUseSPrate': 0.2}
