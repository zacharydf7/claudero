"""The skill uniques: one or more for every skill a build can grow around, each changing how the skill plays rather
than only how hard it hits. deploy/uniques/build.py writes them into the game; see its docstring for where.

Each Unique has:
- id: from 61104 up, after the hand-written uniques, skipping 61354 (the hand-written Twinfang Charm);
- name, and base: the official item whose stats, sprite, jobs and own bonuses it keeps;
- level: the lowest monster level that drops it, which is also its level requirement. A skill's unique drops from
  around the level the skill can be learned. A Venture's uniques take the top of its level band instead, so the one
  its first clear gives can be worn at once;
- skills: the skills it builds around, for UNIQUES.md;
- flavor: one line of text under its name;
- effects: (description line, item script line) pairs, either of which can be None. In a script line, EVENT calls
  its F_UniqueEvent case (event) and EVENT:<n> calls it with <n> as the second argument;
- rolls: (random option, min, max) for its rolled bonuses (db/import/item_randomopt_db.yml). An endgame unique (level
  100 and up) has none: its bonuses are fixed (fixed()), and it takes fused affixes instead (F_Fuse in crafting.txt);
- step: what an endgame unique's effect becomes at +15, for the description. Its code asks F_UniqueStep;
- top: what it gains at +20 besides its second fused bonus, if anything. Its code asks F_UniqueStep for level 20;
- event: the body of its case in F_UniqueEvent (npc/custom/uniques.txt). An on-skill trigger (autobonus3) sets
  @skilltarget, @skillx and @skilly to where the skill landed: for a cast's first hit, the monster it was cast on or a
  ground skill's cell, and after that each monster hit. An endgame unique's runs once a cast, on that first hit; an
  older one's runs for every monster hit;
  A timed bonus (bonus_script) in it, in kill or in labels grows with the unique (build.py's growing);
- kill: code run when its wearer kills a monster, with the corpse at .@x, .@y on .@map$. Item and zeny drops scale by
  .@drop, the monster's drop rate in percent (lower for a run's packs and the Bestiary's Echoes, #176);
- labels: more labels for the Uniques NPC, for effects that run on a timer;
- starts: True when putting it on has to start such a timer (OnRollEquipped in npc/custom/uniques.txt). One with rolled
  bonuses runs that label anyway;
- exclusive: True for one that drops only from the monsters that list it (db/import/mob_db.yml or a script), never at
  random or from the Cash Shop or the Gambler. Of these a quest gives only what an ordinary monster drops, and only
  among the three that F_QuestChoice (npc/custom/acts.txt) offers;
- look: an official item whose look (sprite and icon) it takes in place of its base's;
- stats: item_db fields that replace its base's, such as {'Attack': 55};
- jobs: None for its base's jobs, or a key of build.py's JOBS, such as 'alchemist' for Alchemists only. A unique tied to
  skills fits only those of its base's jobs that can learn one of them (build.py's own_skills), so it needs none unless
  its base leaves out their class.
"""
from dataclasses import dataclass, field


@dataclass
class Unique:
    id: int
    name: str
    base: int
    level: int
    skills: list
    flavor: str
    effects: list
    rolls: list = field(default_factory=list)
    step: str = ''
    top: str = ''
    event: str = ''
    kill: str = ''
    labels: str = ''
    starts: bool = False
    exclusive: bool = False
    look: int = 0
    stats: dict = field(default_factory=dict)
    jobs: str = None


def lv(skill, least=1):
    """Script for the wearer's level in a skill, at least <least>."""
    return 'max(%d, getskilllv("%s"))' % (least, skill)


def area(skill, level, cells, most, spare='@skilltarget'):
    """Event code casting the skill on up to <most> monsters within <cells> of where the triggering skill hit, besides
    the one it hit. spare=0 counts that one too. Each number can be a script expression."""
    return ('callfunc "F_UniqueAreaCast", "%s", %s,\n\t@skillx, @skilly, %s, %s, %s;'
            % (skill, level, cells, most, spare))


# An endgame unique's fixed bonuses by slot, from PROGRESSION.md's template: the first stat's, the second's, then the
# rest as (description, script).
FIXED = {
    'weapon': (25, 20, ('ATK +120', 'bonus bBaseAtk,120;')),
    'staff': (25, 20, ('MATK +120', 'bonus bMatk,120;')),
    'body': (20, 20, ('Max HP +2000, MDEF +15', 'bonus bMaxHP,2000; bonus bMdef,15;')),
    'shield': (20, 20, ('Max HP +2000, MDEF +15', 'bonus bMaxHP,2000; bonus bMdef,15;')),
    'head': (20, 15, ('Max HP +1500, Max SP +250', 'bonus bMaxHP,1500; bonus bMaxSP,250;')),
    'garment': (20, 15, ('Max HP +1500, FLEE +30', 'bonus bMaxHP,1500; bonus bFlee,30;')),
    'shoes': (20, 15, ('Max HP +2000, movement speed +10%', 'bonus bMaxHP,2000; bonus bSpeedRate,10;')),
    'accessory': (25, 20, ('Max HP +1500', 'bonus bMaxHP,1500;')),
}


# A Tier 6 unique's: 10% over what re-forging a Tier 5 one to Skyfall makes of the above.
FIXED_SKY = {
    'weapon': (33, 26, ('ATK +160', 'bonus bBaseAtk,160;')),
    'staff': (33, 26, ('MATK +160', 'bonus bMatk,160;')),
    'shield': (26, 26, ('Max HP +2600, MDEF +20', 'bonus bMaxHP,2600; bonus bMdef,20;')),
    'head': (26, 20, ('Max HP +2000, Max SP +330', 'bonus bMaxHP,2000; bonus bMaxSP,330;')),
    'garment': (26, 20, ('Max HP +2000, FLEE +40', 'bonus bMaxHP,2000; bonus bFlee,40;')),
    'shoes': (26, 20, ('Max HP +2600, movement speed +10%', 'bonus bMaxHP,2600; bonus bSpeedRate,10;')),
    'accessory': (33, 26, ('Max HP +2000', 'bonus bMaxHP,2000;')),
}


# A Tier 7 unique's: 10% over what re-forging a Tier 6 one to Selvage makes of the above.
FIXED_UNMADE = {
    'weapon': (39, 31, ('ATK +190', 'bonus bBaseAtk,190;')),
    'staff': (39, 31, ('MATK +190', 'bonus bMatk,190;')),
    'head': (31, 24, ('Max HP +2400, Max SP +390', 'bonus bMaxHP,2400; bonus bMaxSP,390;')),
    'garment': (31, 24, ('Max HP +2400, FLEE +48', 'bonus bMaxHP,2400; bonus bFlee,48;')),
    'shoes': (31, 24, ('Max HP +3100, movement speed +10%', 'bonus bMaxHP,3100; bonus bSpeedRate,10;')),
    'accessory': (39, 31, ('Max HP +2400', 'bonus bMaxHP,2400;')),
}


def fixed(slot, first, second, tier=5):
    """An endgame unique's fixed bonuses, as effects: its two stats, then its slot's."""
    a, b, rest = {5: FIXED, 6: FIXED_SKY, 7: FIXED_UNMADE}[tier][slot]
    return [('%s +%d, %s +%d' % (first, a, second, b), 'bonus b%s,%d; bonus b%s,%d;'
             % (first.capitalize(), a, second.capitalize(), b)), rest]


def unmade(slot, first, second, trait):
    """A Tier 7 class unique's fixed bonuses: fixed()'s and the fourth classes' trait its skill grows with."""
    return fixed(slot, first, second, 7) + [('%s +10' % trait, 'bonus b%s,10;' % trait.capitalize())]


def stronger(percent, *skills):
    """Item script lines raising the skills' damage by percent."""
    return ' '.join('bonus2 bSkillAtk,"%s",%d;' % (skill, percent) for skill in skills)


def at_once(*skills):
    """Item script lines taking the skills' whole cast time away."""
    return ' '.join('bonus2 bVariableCastrate,"%s",-100; bonus2 bFixedCastrate,"%s",-100;' % (skill, skill)
                    for skill in skills)


def step(item):
    """Event code setting .@up to 1 when the wearer's copy of the item is at +15 or more, else 0."""
    return '.@up = callfunc("F_UniqueStep", %d);\n' % item


def nested(code):
    return code.replace('\n', '\n\t')


def every(item, n, at15, code, ready=''):
    """Event code running code every nth time, or every at15th from +15. While the script expression ready is false, it
    waits for the next time."""
    count = '%d - %s.@up' % (n, '' if n - at15 == 1 else '%d * ' % (n - at15)) if n != at15 else n
    return step(item) + ('if (++@n%d >= %s%s) {\n\t@n%d = 0;\n\t%s\n}'
                         % (item, count, ready and ' && ' + ready, item, nested(code)))


def ground(item, var, seconds, at15, code):
    """Event code running code at most once every so many seconds, or every at15 seconds from +15."""
    wait = '%d - %d * .@up' % (seconds * 1000, (seconds - at15) * 1000) if seconds != at15 else seconds * 1000
    return step(item) + ('if (gettimetick(0) >= @%s) {\n\t@%s = gettimetick(0) + %s;\n\t%s\n}'
                         % (var, var, wait, nested(code)))


def later(var, label, ms):
    """Event code that runs the label (echo) ms milliseconds later, where the triggering skill landed."""
    return ('getmapxy(@%smap$, .@x, .@y);\n@%sx = @skillx;\n@%sy = @skilly;\ndeltimer "Uniques::%s";\n'
            'addtimer %d, "Uniques::%s";' % (var, var, var, label, ms, label))


def echo(comment, label, item, var, code):
    """The label that later() runs: code, if the wearer is still up, wearing the item and on the same map."""
    return ('''// %s
%s:
	getmapxy(.@map$, .@x, .@y);
	if (!isdead() && isequipped(%d) && .@map$ == @%smap$)
		%s
	end;''' % (comment, label, item, var, code))


def chill(center, cells, most):
    """Event code freezing up to <most> monsters within <cells> of <center>, "<x>, <y>", for 2 seconds."""
    return ('''.@n = callfunc("F_UniqueFoes", %s, %d, %s, 0, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_FREEZE, 2000, 0, 10000, SCSTART_NORATEDEF | SCSTART_NOTICKDEF, .@gid[.@i];''' % (center, cells, most))


BARD_SONGS = ['BA_WHISTLE', 'BA_ASSASSINCROSS', 'BA_POEMBRAGI', 'BA_APPLEIDUN', 'BA_DISSONANCE']
DANCER_DANCES = ['DC_HUMMING', 'DC_DONTFORGETME', 'DC_FORTUNEKISS', 'DC_SERVICEFORYOU', 'DC_UGLYDANCE']
ACID_ZONES = ['BO_ACIDIFIED_ZONE_WATER', 'BO_ACIDIFIED_ZONE_GROUND', 'BO_ACIDIFIED_ZONE_WIND', 'BO_ACIDIFIED_ZONE_FIRE']
# Ensembles a Bard and a Dancer perform together.
ENSEMBLES = ['BD_LULLABY', 'BD_RICHMANKIM', 'BD_ETERNALCHAOS', 'BD_DRUMBATTLEFIELD', 'BD_RINGNIBELUNGEN',
             'BD_ROKISWEIL', 'BD_INTOABYSS', 'BD_SIEGFRIED']

# The Super Novice's borrowed attacks that Jack-of-All Charm chains.
JACK = ['RG_BACKSTAP', 'MC_MAMMONITE', 'CR_HOLYCROSS']

# The fourth classes' skills that a Tier 7 unique takes together: the Arch Mage's four colors, the Elemental Master's
# five storms, the Inquisitor's third blows, the ninjas' cannons, the Sky Emperor's sun and moon, what the Hyper Novice
# has borrowed, the Arch Mage's spells that lie on the ground, the Windhawk's traps, and what a Troubadour or Trouvere
# performs.
QUILL = ['AG_ROCK_DOWN', 'AG_STORM_CANNON', 'AG_CRIMSON_ARROW', 'AG_FROZEN_SLASH']
WET_INK = ['EM_DIAMOND_STORM', 'EM_LIGHTNING_LAND', 'EM_VENOM_SWAMP', 'EM_CONFLAGRATION', 'EM_TERRA_DRIVE']
BRANDED = ['IQ_THIRD_PUNISH', 'IQ_THIRD_FLAME_BOMB', 'IQ_THIRD_CONSECRATION']
CANNONS = ['SS_SEKIENHOU', 'SS_REIKETSUHOU', 'SS_RAIDENPOU', 'SS_KINRYUUHOU']
SKY = ['SKE_NOON_BLAST', 'SKE_SUNSET_BLAST', 'SKE_MIDNIGHT_KICK', 'SKE_DAWN_BREAK']
PAGES = ['HN_DOUBLEBOWLINGBASH', 'HN_SPIRAL_PIERCE_MAX', 'HN_SHIELD_CHAIN_RUSH']
FORECAST = ['HN_METEOR_STORM_BUSTER', 'HN_JUPITEL_THUNDER_STORM', 'HN_JACK_FROST_NOVA', 'HN_HELLS_DRIVE',
            'HN_GROUND_GRAVITATION', 'HN_NAPALM_VULCAN_STRIKE']
SPILLS = ['AG_ALL_BLOOM', 'AG_MYSTERY_ILLUSION', 'AG_VIOLENT_QUAKE', 'AG_STRANTUM_TREMOR', 'AG_FLORAL_FLARE_ROAD',
          'AG_TORNADO_STORM']
PINS = ['WH_DEEPBLINDTRAP', 'WH_SOLIDTRAP', 'WH_SWIFTTRAP', 'WH_FLAMETRAP']
MOTIONS = ['TR_GEF_NOCTURN', 'TR_AIN_RHAPSODY', 'TR_MUSICAL_INTERLUDE', 'TR_JAWAII_SERENADE', 'TR_PRON_MARCH']


def on_skills(skills, which=None):
    """Item script lines calling the unique's event whenever one of the skills is used, with <which> as its argument."""
    return '\n'.join('autobonus3 "{}",1000,1,"%s",EVENT%s;' % (skill, ':%d' % which if which else '') for skill in skills)


def performance(label, item, flag, comment, body):
    """A timer label that runs body every 2 seconds while the wearer of item performs a song, dance or ensemble."""
    return '''// %s
%s:
	if (isdead() || !isequipped(%d) || !getstatus(SC_DANCING)) {
		%s = 0;
		end;
	}
%s	addtimer 2000, "Uniques::%s";
	end;''' % (comment, label, item, flag, ''.join('\t' + line + '\n' for line in body.split('\n')), label)


UNIQUES = [
    # Mage
    Unique(61104, "Emberwarden's Rod", 1601, 15, ['MG_FIREWALL'], 'The tip never quite stops smoldering.', [
        ('Fire Wall cast time -50%', 'bonus2 bCastrate,"MG_FIREWALL",-50;'),
        ('Fire Wall SP cost -30%', 'bonus2 bSkillUseSPrate,"MG_FIREWALL",30;'),
        ('Monsters burned by your Fire Wall have a 10% chance to burst, casting Fire Ball Lv 5 on them',
         'autobonus3 "{}",100,1,"MG_FIREWALL",EVENT;'),
    ], [(6, 5, 10), (14, 4, 8), (170, 6, 9)],
        event='uniquecast "MG_FIREBALL", 5, @skilltarget;'),
    Unique(61105, 'Eye of the Storm', 2232, 20, ['MG_THUNDERSTORM'], 'It is always quiet right under it.', [
        ('Thunderstorm follows you: after you cast it, it strikes around you twice more, a second apart',
         'autobonus3 "{}",1000,1,"MG_THUNDERSTORM",EVENT;'),
        ('Thunderstorm cast time -30%', 'bonus2 bCastrate,"MG_THUNDERSTORM",-30;'),
    ], [(6, 5, 10), (7, 5, 10), (2, 40, 80)],
        event='@stormfollow = 2;\ndeltimer "Uniques::OnStormFollow";\naddtimer 1000, "Uniques::OnStormFollow";',
        labels='''// Eye of the Storm: Thunderstorm strikes around the wearer again, once a second.
OnStormFollow:
	if (isdead() || !isequipped(61105) || @stormfollow <= 0)
		end;
	@stormfollow--;
	getmapxy(.@map$, .@x, .@y);
	uniquecastpos "MG_THUNDERSTORM", %s, .@x, .@y;
	if (@stormfollow > 0)
		addtimer 1000, "Uniques::OnStormFollow";
	end;''' % lv('MG_THUNDERSTORM')),
    Unique(61106, "Gorgon's Earring", 2602, 20, ['MG_STONECURSE'], "Don't look at it too long.", [
        ('Skills need no gemstones', 'bonus bNoGemStone;'),
        ('Stone Curse spreads to every monster within 2 cells of its target',
         'autobonus3 "{}",1000,1,"MG_STONECURSE",EVENT;'),
        ('Magic damage against Earth monsters +15%', 'bonus2 bMagicAddEle,Ele_Earth,15;'),
    ], [(6, 5, 10), (7, 5, 10), (19, 15, 30)],
        event=area('MG_STONECURSE', lv('MG_STONECURSE'), 2, 8)),
    Unique(61107, 'Capacitor Robe', 2332, 20, ['MG_ENERGYCOAT'], "It hums when you're angry.", [
        ('Max SP +10%', 'bonus bMaxSPrate,10;'),
        ('Energy Coat costs no SP', 'bonus2 bSkillUseSPrate,"MG_ENERGYCOAT",100;'),
        ('While Energy Coat is on, attacks against you have a 20% chance to discharge Lightning Bolt Lv 5 at a '
         'nearby monster', 'autobonus2 "{}",200,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(6, 5, 10), (2, 50, 100), (12, 20, 40)],
        event='''if (!getstatus(SC_ENERGYCOAT))
	break;
getmapxy(.@map$, .@x, .@y);
.@target = callfunc("F_UniqueNearbyEnemy", .@map$, .@x, .@y, 7);
if (.@target)
	uniquecast "MG_LIGHTNINGBOLT", 5, .@target;'''),

    # Archer
    Unique(61108, 'Ricochet Bow', 1704, 10, ['AC_CHARGEARROW'], 'Every arrow comes back with a friend.', [
        ('Arrow Repel has no cast time', 'bonus2 bCastrate,"AC_CHARGEARROW",-100;'),
        ('Arrow Repel rains an Arrow Shower where its target lands',
         'autobonus3 "{}",1000,1,"AC_CHARGEARROW",EVENT;'),
        ('When a monster hits you in melee, 10% chance to cast Arrow Repel on it',
         'bonus5 bAutoSpellWhenHit,"AC_CHARGEARROW",1,100,BF_WEAPON|BF_SHORT,1;'),
    ], [(7, 5, 10), (4, 5, 10), (166, 5, 10)],
        event='uniquecastpos "AC_SHOWER", %s, @skillx, @skilly;' % lv('AC_SHOWER', 5)),
    Unique(61109, "Falconer's Focus", 2604, 15, ['AC_CONCENTRATION'], 'Hold your breath. Hold it longer.', [
        ('Improve Concentration costs no SP', 'bonus2 bSkillUseSPrate,"AC_CONCENTRATION",100;'),
        ('Kills renew Improve Concentration', None),
        ('While Improve Concentration is on, attacks have a 10% chance to cast Double Strafe at your level',
         'autobonus "{}",100,1,BF_WEAPON,EVENT;'),
    ], [(7, 5, 10), (4, 5, 10), (18, 10, 20)],
        event='if (getstatus(SC_CONCENTRATE))\n\tuniquecast "AC_DOUBLE", %s;' % lv('AC_DOUBLE'),
        kill='if (getstatus(SC_CONCENTRATE))\n\tuniquecast "AC_CONCENTRATION", getstatus(SC_CONCENTRATE, 1), '
             'getcharid(3);'),

    # Acolyte
    Unique(61110, 'Benediction Bell', 1504, 10, ['AL_BLESSING', 'AL_INCAGI'],
           'It rings once for every prayer answered.', [
        ('Blessing also casts Kyrie Eleison Lv 5 on its target', 'autobonus3 "{}",1000,1,"AL_BLESSING",EVENT:1;'),
        ('Increase AGI also casts Heal at your level on its target', 'autobonus3 "{}",1000,1,"AL_INCAGI",EVENT:2;'),
        ('Blessing and Increase AGI SP cost -50%',
         'bonus2 bSkillUseSPrate,"AL_BLESSING",50;\nbonus2 bSkillUseSPrate,"AL_INCAGI",50;'),
    ], [(6, 5, 10), (5, 5, 10), (168, 8, 16)],
        event='''if (getunittype(@skilltarget) != BL_PC)
	break;
if (getarg(1) == 1)
	uniquecast "PR_KYRIE", 5, @skilltarget;
else
	uniquecast "AL_HEAL", %s, @skilltarget;''' % lv('AL_HEAL')),
    Unique(61111, "Seraph's Vestment", 2325, 15, ['AL_ANGELUS'], 'It sings faintly when the wearer does.', [
        ('Angelus also restores 10% of HP and 5% of SP to you and your party nearby, and gives them Max HP +10% for 60 '
         'seconds', 'autobonus3 "{}",1000,1,"AL_ANGELUS",EVENT;'),
    ], [(5, 5, 10), (9, 5, 10), (6, 5, 10)],
        event='''.@n = callfunc("F_UniqueAllies", 7, .@ally);
for (.@i = 0; .@i < .@n; .@i++) {
	percentheal 10, 5, .@ally[.@i];
	bonus_script "{ bonus bMaxHPrate,10; }", 60, 1|8|1024, 1, EFST_BLANK, .@ally[.@i];
}'''),
    Unique(61112, 'Sloth Censer', 1604, 15, ['AL_DECAGI'], 'Its smoke settles on everything and makes it tired.', [
        ('Decrease AGI has no cast time', 'bonus2 bCastrate,"AL_DECAGI",-100;'),
        ('Decrease AGI also slows every monster within 3 cells of its target',
         'autobonus3 "{}",1000,1,"AL_DECAGI",EVENT;'),
    ], [(6, 5, 10), (7, 5, 10), (12, 20, 40)],
        event=area('AL_DECAGI', lv('AL_DECAGI'), 3, 8)),
    Unique(61113, 'Crucible Rosary', 2608, 30, ['AL_CRUCIS'], 'Hold it up and the dead remember they are dead.', [
        ('Signum Crucis sears: every Undead or Demon monster within 7 cells is struck by Holy Light',
         'autobonus3 "{}",1000,1,"AL_CRUCIS",EVENT;'),
        ('Holy Light damage +50%', 'bonus2 bSkillAtk,"AL_HOLYLIGHT",50;'),
        ('Damage against Undead and Demon monsters +10%',
         'bonus2 bAddRace,RC_Undead,10;\nbonus2 bAddRace,RC_Demon,10;\nbonus2 bMagicAddRace,RC_Undead,10;\n'
         'bonus2 bMagicAddRace,RC_Demon,10;'),
    ], [(6, 7, 14), (8, 7, 14), (168, 12, 24)],
        event='''getmapxy(.@map$, .@x, .@y);
.@n = getareaunits(BL_MOB, .@map$, .@x - 7, .@y - 7, .@x + 7, .@y + 7, .@gid);
for (.@i = 0; .@i < .@n; .@i++) {
	getunitdata .@gid[.@i], .@unit;
	.@race = getmonsterinfo(.@unit[UMOB_CLASS], MOB_RACE);
	if (.@unit[UMOB_HP] > 0 && (.@race == RC_UNDEAD || .@race == RC_DEMON))
		uniquecast "AL_HOLYLIGHT", 1, .@gid[.@i];
}'''),
    Unique(61114, 'Windward Cloak', 2501, 15, ['AL_PNEUMA'], 'Arrows bend around it like water around a stone.', [
        ('When hit by a ranged attack, 15% chance to cast Pneuma on yourself',
         'bonus5 bAutoSpellWhenHit,"AL_PNEUMA",1,150,BF_WEAPON|BF_LONG,0;'),
        ('Pneuma costs no SP', 'bonus2 bSkillUseSPrate,"AL_PNEUMA",100;'),
        ('Ranged physical damage taken -10%', 'bonus bLongAtkDef,10;'),
    ], [(5, 5, 10), (22, 10, 20), (1, 150, 300)]),

    # Thief
    Unique(61115, 'Desert Wind Kerchief', 2211, 10, ['TF_SPRINKLESAND'],
           'Still full of sand from somewhere far away.', [
        ('Enables Sand Attack Lv 1', 'skill "TF_SPRINKLESAND",1;'),
        ('Sand Attack sprays every monster within 2 cells of its target',
         'autobonus3 "{}",1000,1,"TF_SPRINKLESAND",EVENT;'),
        ('Sand Attack always blinds', 'bonus3 bAddEffOnSkill,"TF_SPRINKLESAND",Eff_Blind,10000;'),
        ('Sand Attack damage +100%', 'bonus2 bSkillAtk,"TF_SPRINKLESAND",100;'),
    ], [(4, 5, 10), (7, 5, 10), (24, 4, 8)],
        event=area('TF_SPRINKLESAND', 1, 2, 8)),

    # Knight
    Unique(61116, 'Homing Javelin', 1407, 35, ['KN_SPEARBOOMERANG'],
           'Throw it hard enough and it remembers the way.', [
        ('Spear Boomerang ricochets to up to 2 more monsters within 4 cells of its target',
         'autobonus3 "{}",1000,1,"KN_SPEARBOOMERANG",EVENT;'),
        ('Spear Boomerang SP cost -50%', 'bonus2 bSkillUseSPrate,"KN_SPEARBOOMERANG",50;'),
        ('ATK +5%', 'bonus bAtkRate,5;'),
    ], [(3, 7, 14), (7, 7, 14), (17, 25, 50)],
        event=area('KN_SPEARBOOMERANG', lv('KN_SPEARBOOMERANG'), 4, 2)),
    Unique(61117, 'Riposte Blade', 1126, 35, ['KN_AUTOCOUNTER'], 'It prefers to answer rather than ask.', [
        ('When a monster hits you in melee, 10% chance to cast Counter Attack Lv 5 on yourself',
         'bonus5 bAutoSpellWhenHit,"KN_AUTOCOUNTER",5,100,BF_WEAPON|BF_SHORT,0;'),
        ('Each counter follows through with Bowling Bash at your level (at least Lv 5)',
         'autobonus3 "{}",1000,1,"KN_AUTOCOUNTER",EVENT;'),
        ('Counter Attack costs no SP', 'bonus2 bSkillUseSPrate,"KN_AUTOCOUNTER",100;'),
        ('ATK +2%', 'bonus bAtkRate,2;'),
    ], [(3, 7, 14), (5, 7, 14), (24, 6, 12)],
        event='if (@skilltarget != getcharid(3))\n\tuniquecast "KN_BOWLINGBASH", %s, @skilltarget;'
              % lv('KN_BOWLINGBASH', 5)),
    Unique(61118, 'Ramhorn Lance', 1410, 40, ['KN_CHARGEATK'],
           'It was built for one thing, and that thing is forward.', [
        ('Enables Charge Attack Lv 1', 'skill "KN_CHARGEATK",1;'),
        ('Charge Attack has no cast time', 'bonus2 bCastrate,"KN_CHARGEATK",-100;'),
        ('Charge Attack ends in a Magnum Break Lv 10 where you land', 'autobonus3 "{}",1000,1,"KN_CHARGEATK",EVENT;'),
        ('ATK +4%', 'bonus bAtkRate,4;'),
    ], [(3, 7, 14), (4, 7, 14), (17, 25, 50)],
        event='uniquecast "SM_MAGNUM", 10, getcharid(3);'),

    # Wizard
    Unique(61119, 'Kindler Wand', 1610, 40, ['WZ_FIREPILLAR'],
           'Wherever something dies near it, something else catches.', [
        ('Skills need no gemstones', 'bonus bNoGemStone;'),
        ('Fire Pillar cast time -50%', 'bonus2 bCastrate,"WZ_FIREPILLAR",-50;'),
        ('Monsters you kill have a 30% chance to leave a Fire Pillar where they fall', None),
    ], [(6, 7, 14), (7, 7, 14), (14, 6, 12)],
        kill='if (rand(100) < 30)\n\tuniquecastpos "WZ_FIREPILLAR", %s, .@x, .@y;' % lv('WZ_FIREPILLAR', 5)),
    Unique(61120, 'Sunflare Hat', 2220, 35, ['MG_SIGHT', 'WZ_SIGHTRASHER', 'WZ_SIGHTBLASTER'],
           'It burns brighter the darker it gets.', [
        ('Sightrasher lights Sight again, so it can be cast back to back',
         'autobonus3 "{}",1000,1,"WZ_SIGHTRASHER",EVENT;'),
        ('Sightrasher SP cost -30%', 'bonus2 bSkillUseSPrate,"WZ_SIGHTRASHER",30;'),
        ('Sight Blaster has no cast time', 'bonus2 bCastrate,"WZ_SIGHTBLASTER",-100;'),
        ('When a monster hits you in melee, 10% chance to cast Sightrasher Lv 5',
         'bonus5 bAutoSpellWhenHit,"WZ_SIGHTRASHER",5,100,BF_WEAPON|BF_SHORT,0;'),
    ], [(6, 7, 14), (7, 7, 14), (19, 25, 50)],
        event='uniquecast "MG_SIGHT", 1, getcharid(3);'),
    Unique(61121, "Tidecaller's Staff", 1607, 40, ['WZ_WATERBALL'], "Wherever it's carried, the ground gets damp.", [
        ('Cold Bolt and Frost Diver flood the ground under you (Deluge Lv 5), so Water Ball always has water',
         'autobonus3 "{}",1000,1,"MG_COLDBOLT",EVENT;\nautobonus3 "{}",1000,1,"MG_FROSTDIVER",EVENT;'),
        ('Water Ball has no cast time', 'bonus2 bCastrate,"WZ_WATERBALL",-100;'),
        ('Water magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Water,10;'),
    ], [(6, 7, 14), (14, 6, 12), (222, 14, 28)],
        event='getmapxy(.@map$, .@x, .@y);\nuniquecastpos "SA_DELUGE", 5, .@x, .@y;'),
    Unique(61122, 'Rimeward Hood', 2503, 35, ['WZ_ICEWALL'], 'The cold comes off it in sheets.', [
        ('When a monster hits you in melee, 10% chance to entomb it in an Ice Wall Lv 5',
         'bonus5 bAutoSpellWhenHit,"WZ_ICEWALL",5,100,BF_WEAPON|BF_SHORT,1;'),
        ('Ice Wall costs no SP', 'bonus2 bSkillUseSPrate,"WZ_ICEWALL",100;'),
        ('Damage taken from Water attacks -20%', 'bonus2 bSubEle,Ele_Water,20;'),
    ], [(5, 7, 14), (9, 7, 14), (21, 6, 9)]),
    Unique(61123, 'Winterheart Amulet', 2603, 40, ['WZ_FROSTNOVA'],
           "It's colder at the center than anything has a right to be.", [
        ('Frost Nova has no cast time', 'bonus2 bCastrate,"WZ_FROSTNOVA",-100;'),
        ('When a monster hits you in melee, 10% chance to cast Frost Nova Lv 5',
         'bonus5 bAutoSpellWhenHit,"WZ_FROSTNOVA",5,100,BF_WEAPON|BF_SHORT,0;'),
        ('Magic damage against Water monsters (and frozen ones) +20%', 'bonus2 bMagicAddEle,Ele_Water,20;'),
    ], [(6, 7, 14), (21, 6, 9), (10, 7, 14)]),

    # Hunter
    Unique(61124, "Sapper's Belt", 2627, 35, ['HT_LANDMINE', 'HT_BLASTMINE', 'HT_CLAYMORETRAP', 'HT_FREEZINGTRAP'],
           'Every pocket clicks.', [
        ('Placing a Land Mine, Blast Mine, Claymore Trap or Freezing Trap scatters 2 free Land Mines around it',
         'autobonus3 "{}",1000,1,"HT_LANDMINE",EVENT;\nautobonus3 "{}",1000,1,"HT_BLASTMINE",EVENT;\n'
         'autobonus3 "{}",1000,1,"HT_CLAYMORETRAP",EVENT;\nautobonus3 "{}",1000,1,"HT_FREEZINGTRAP",EVENT;'),
    ], [(7, 7, 14), (6, 7, 14), (4, 7, 14)],
        event='''getmapxy(.@map$, .@x, .@y);
for (.@k = 0; .@k < 2; .@k++) {
	.@mx = @skillx + rand(-2, 2);
	.@my = @skilly + rand(-2, 2);
	if (checkcell(.@map$, .@mx, .@my, cell_chkpass))
		uniquecastpos "HT_LANDMINE", %s, .@mx, .@my;
}''' % lv('HT_LANDMINE', 5)),
    Unique(61125, 'Phantom Quiver', 2605, 35, ['HT_PHANTASMIC'],
           'It is always full, and nobody has ever filled it.', [
        ('Enables Phantasmic Arrow Lv 1', 'skill "HT_PHANTASMIC",1;'),
        ('Phantasmic Arrow splits, also striking up to 2 more monsters within 5 cells of its target',
         'autobonus3 "{}",1000,1,"HT_PHANTASMIC",EVENT;'),
        ('Phantasmic Arrow damage +50%', 'bonus2 bSkillAtk,"HT_PHANTASMIC",50;'),
    ], [(7, 7, 14), (4, 7, 14), (166, 7, 14)],
        event=area('HT_PHANTASMIC', 1, 5, 2)),

    # Priest
    Unique(61126, 'Hymnal of Plenty', 1551, 40, ['PR_MAGNIFICAT', 'PR_GLORIA', 'PR_IMPOSITIO'],
           'Every page is a different blessing, and all of them are for you.', [
        ('Casting Magnificat, Gloria or Impositio Manus also casts the other two at Lv 5 on you',
         'autobonus3 "{}",1000,1,"PR_MAGNIFICAT",EVENT:1;\nautobonus3 "{}",1000,1,"PR_GLORIA",EVENT:2;\n'
         'autobonus3 "{}",1000,1,"PR_IMPOSITIO",EVENT:3;'),
        ('Healing skills +10%', 'bonus bHealPower,10;'),
    ], [(6, 7, 14), (168, 12, 24), (10, 7, 14)],
        event='''if (getarg(1) != 1)
	uniquecast "PR_MAGNIFICAT", 5, getcharid(3);
if (getarg(1) != 2)
	uniquecast "PR_GLORIA", 5, getcharid(3);
if (getarg(1) != 3)
	uniquecast "PR_IMPOSITIO", 5, getcharid(3);'''),
    Unique(61127, 'Seal of Judgment', 2607, 40, ['PR_LEXAETERNA'], 'It writes the sentence before the trial.', [
        ('Lex Aeterna has no cast time and costs 50% less SP',
         'bonus2 bCastrate,"PR_LEXAETERNA",-100;\nbonus2 bSkillUseSPrate,"PR_LEXAETERNA",50;'),
        ('Lex Aeterna also marks every monster within 2 cells of its target',
         'autobonus3 "{}",1000,1,"PR_LEXAETERNA",EVENT;'),
    ], [(6, 7, 14), (7, 7, 14), (170, 8, 12)],
        event=area('PR_LEXAETERNA', 1, 2, 8)),
    Unique(61128, 'Font Mace', 1513, 40, ['PR_ASPERSIO'], "It's always wet, and it always smells of incense.", [
        ('Aspersio also blesses the weapons of your party nearby',
         'autobonus3 "{}",1000,1,"PR_ASPERSIO",EVENT;'),
        ('Kills while Aspersio is on you make it last 10 seconds longer', None),
        ('Damage against Undead and Demon monsters +15%',
         'bonus2 bAddRace,RC_Undead,15;\nbonus2 bAddRace,RC_Demon,15;'),
    ], [(3, 7, 14), (6, 7, 14), (17, 25, 50)],
        event='''.@n = callfunc("F_UniqueAllies", 7, .@ally, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	if (.@gid[.@i] != getcharid(3))
		uniquecast "PR_ASPERSIO", %s, .@gid[.@i];''' % lv('PR_ASPERSIO'),
        kill='if (getstatus(SC_ASPERSIO))\n\tsc_start SC_ASPERSIO, getstatus(SC_ASPERSIO, 5) + 10000, '
             'getstatus(SC_ASPERSIO, 1);'),

    # Blacksmith
    Unique(61129, "Smithlord's Apron", 2329, 35, ['BS_ADRENALINE', 'BS_WEAPONPERFECT', 'BS_OVERTHRUST'],
           "It's been closer to the fire than most things survive.", [
        ('Casting Adrenaline Rush, Weapon Perfection or Power-Thrust also casts the other two at Lv 5',
         'autobonus3 "{}",1000,1,"BS_ADRENALINE",EVENT:1;\nautobonus3 "{}",1000,1,"BS_WEAPONPERFECT",EVENT:2;\n'
         'autobonus3 "{}",1000,1,"BS_OVERTHRUST",EVENT:3;'),
        ('Your weapon never breaks, even under Power-Thrust', 'bonus bUnbreakableWeapon;'),
    ], [(3, 7, 14), (5, 7, 14), (17, 25, 50)],
        event='''if (getarg(1) != 1)
	uniquecast "BS_ADRENALINE", 5, getcharid(3);
if (getarg(1) != 2)
	uniquecast "BS_WEAPONPERFECT", 5, getcharid(3);
if (getarg(1) != 3)
	uniquecast "BS_OVERTHRUST", 5, getcharid(3);'''),

    # Assassin
    Unique(61130, "Plaguebearer's Katar", 1250, 40, ['AS_SPLASHER', 'AS_VENOMDUST'],
           'Every edge sweats something green.', [
        ('Skills need no gemstones', 'bonus bNoGemStone;'),
        ('Venom Splasher also leaves a Venom Dust cloud under its target',
         'autobonus3 "{}",1000,1,"AS_SPLASHER",EVENT;'),
        ('10% chance to poison the target when attacking', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('ATK +4%', 'bonus bAtkRate,4;'),
    ], [(4, 7, 14), (3, 7, 14), (164, 20, 40)],
        event='uniquecastpos "AS_VENOMDUST", %s, @skillx, @skilly;' % lv('AS_VENOMDUST')),

    # Crusader
    Unique(61131, 'Mirrorguard Buckler', 2103, 40, ['CR_REFLECTSHIELD'], 'It hits back harder than it was hit.', [
        ('Shield Reflect costs no SP', 'bonus2 bSkillUseSPrate,"CR_REFLECTSHIELD",100;'),
        ('While Shield Reflect is on, attacks against you have a 15% chance to throw Shield Boomerang at a monster '
         'near you', 'autobonus2 "{}",150,1,BF_WEAPON,EVENT;'),
    ], [(5, 7, 14), (20, 30, 45), (9, 7, 14)],
        event='''if (!getstatus(SC_REFLECTSHIELD))
	break;
getmapxy(.@map$, .@x, .@y);
.@target = callfunc("F_UniqueNearbyEnemy", .@map$, .@x, .@y, 3);
if (.@target)
	uniquecast "CR_SHIELDBOOMERANG", %s, .@target;''' % lv('CR_SHIELDBOOMERANG', 5)),
    Unique(61132, "Zealot's Partizan", 1457, 40, ['CR_SPEARQUICKEN'], 'It moves faster when it believes.', [
        ('While Spear Quicken is on, attacks have a 10% chance to cast Holy Cross at your level',
         'autobonus "{}",100,1,BF_WEAPON,EVENT;'),
        ('Kills while Spear Quicken is on make it last 5 seconds longer', None),
        ('ATK +8%', 'bonus bAtkRate,8;'),
    ], [(3, 7, 14), (4, 7, 14), (17, 25, 50)],
        event='if (getstatus(SC_SPEARQUICKEN))\n\tuniquecast "CR_HOLYCROSS", %s;' % lv('CR_HOLYCROSS'),
        kill='if (getstatus(SC_SPEARQUICKEN))\n\tsc_start SC_SPEARQUICKEN, getstatus(SC_SPEARQUICKEN, 5) + 5000, '
             'getstatus(SC_SPEARQUICKEN, 1);'),
    # Bard
    Unique(61133, 'Hearthsong Violin', 1901, 60, BARD_SONGS, 'Everyone sits a little closer when it plays.', [
        ('While you perform, you and your party nearby recover 3% of HP and 2% of SP every 2 seconds',
         on_skills(BARD_SONGS + ENSEMBLES)),
        ('Unchained Serenade SP cost -30%', 'bonus2 bSkillUseSPrate,"BA_DISSONANCE",30;'),
    ], [(7, 12, 24), (6, 12, 24), (10, 13, 26)],
        event='if (!@hearthsong) {\n\t@hearthsong = 1;\n\taddtimer 2000, "Uniques::OnHearthsong";\n}',
        labels=performance('OnHearthsong', 61133, '@hearthsong', 'Hearthsong Violin: while the wearer performs, they '
                           'and their party nearby recover.', """.@n = callfunc("F_UniqueAllies", 7, .@ally);
for (.@i = 0; .@i < .@n; .@i++)
	percentheal 3, 2, .@ally[.@i];""")),

    # Dancer
    Unique(61134, 'Whirling Ribbon', 1950, 60, DANCER_DANCES, 'It never quite stops moving, even in the bag.', [
        ('While you perform, a monster within 9 cells is struck by Slinging Arrow at your level (at least Lv 5) '
         'every 2 seconds', on_skills(DANCER_DANCES + ENSEMBLES)),
        ('Slinging Arrow damage +30%', 'bonus2 bSkillAtk,"DC_THROWARROW",30;'),
    ], [(4, 12, 24), (7, 12, 24), (166, 13, 26)],
        event='if (!@ribbondance) {\n\t@ribbondance = 1;\n\taddtimer 2000, "Uniques::OnRibbonDance";\n}',
        labels=performance('OnRibbonDance', 61134, '@ribbondance', 'Whirling Ribbon: while the wearer performs, '
                           'Slinging Arrow strikes a monster nearby.', """getmapxy(.@map$, .@x, .@y);
.@target = callfunc("F_UniqueNearbyEnemy", .@map$, .@x, .@y, 9);
if (.@target)
	uniquecast "DC_THROWARROW", %s, .@target;""" % lv('DC_THROWARROW', 5))),

    # Monk
    Unique(61135, 'Thousandfist Wraps', 1805, 40, ['MO_CHAINCOMBO', 'MO_COMBOFINISH'],
           'The knuckles are worn smooth in a pattern of fours.', [
        ('Raging Quadruple Blow summons a spirit sphere (up to 5)',
         'autobonus3 "{}",1000,1,"MO_CHAINCOMBO",EVENT:1;'),
        ('Raging Thrust ends in a Ki Explosion on its target, stunning the monsters around it',
         'autobonus3 "{}",1000,1,"MO_COMBOFINISH",EVENT:2;'),
        ('Raging Thrust SP cost -30%', 'bonus2 bSkillUseSPrate,"MO_COMBOFINISH",30;'),
    ], [(3, 7, 14), (4, 7, 14), (16, 6, 9)],
        event='''if (getarg(1) == 1) {
	if (countspiritball() < 5)
		addspiritball 1, 600000;
} else
	uniquecast "MO_BALKYOUNG", 1, @skilltarget;'''),
    Unique(61136, "Orbcaster's Ring", 2601, 40, ['MO_FINGEROFFENSIVE', 'MO_CALLSPIRITS'],
           'Five dents around the band, one for each sphere.', [
        ('Throw Spirit Sphere also strikes up to 3 more monsters within 3 cells of its target',
         'autobonus3 "{}",1000,1,"MO_FINGEROFFENSIVE",EVENT:1;'),
        ('Summon Spirit Sphere summons two', 'autobonus3 "{}",1000,1,"MO_CALLSPIRITS",EVENT:2;'),
    ], [(3, 7, 14), (7, 7, 14), (17, 25, 50)],
        event='''if (getarg(1) == 1)
	callfunc "F_UniqueAreaCast", "MO_FINGEROFFENSIVE", %s,
		@skillx, @skilly, 3, 3, @skilltarget;
else if (countspiritball() < 5)
	addspiritball 1, 600000;''' % lv('MO_FINGEROFFENSIVE')),

    # Sage
    Unique(61137, 'Tome of Hindsight', 1550, 40, ['SA_AUTOSPELL'], 'It reads ahead and casts what it finds.', [
        ('Hindsight costs no SP', 'bonus2 bSkillUseSPrate,"SA_AUTOSPELL",100;'),
        ('While Hindsight is on, attacks have a 10% chance to cast Fire Bolt, Cold Bolt and Lightning Bolt Lv 5 on '
         'the target at once', 'autobonus "{}",100,1,BF_WEAPON,EVENT;'),
        ('ATK +1%', 'bonus bAtkRate,1;'),
    ], [(6, 7, 14), (4, 7, 14), (14, 6, 12)],
        event='''if (!getstatus(SC_AUTOSPELL))
	break;
uniquecast "MG_FIREBOLT", 5;
uniquecast "MG_COLDBOLT", 5;
uniquecast "MG_LIGHTNINGBOLT", 5;'''),
    Unique(61138, 'Elemental Crucible', 1552, 40, ['SA_FLAMELAUNCHER', 'SA_FROSTWEAPON', 'SA_LIGHTNINGLOADER',
                                                  'SA_SEISMICWEAPON'],
           'Pour anything into it and it comes out angrier.', [
        ('Endow Blaze, Tsunami, Tornado and Quake also endow the weapons of your party nearby',
         'autobonus3 "{}",1000,1,"SA_FLAMELAUNCHER",EVENT:1;\nautobonus3 "{}",1000,1,"SA_FROSTWEAPON",EVENT:2;\n'
         'autobonus3 "{}",1000,1,"SA_LIGHTNINGLOADER",EVENT:3;\nautobonus3 "{}",1000,1,"SA_SEISMICWEAPON",EVENT:4;'),
        ('Damage against monsters of every element +5%', 'bonus2 bAddEle,Ele_All,5;'),
    ], [(6, 7, 14), (7, 7, 14), (12, 30, 60)],
        event='''setarray .@endow$, "", "SA_FLAMELAUNCHER", "SA_FROSTWEAPON", "SA_LIGHTNINGLOADER",
	"SA_SEISMICWEAPON";
.@n = callfunc("F_UniqueAllies", 7, .@ally, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	if (.@gid[.@i] != @skilltarget)
		uniquecast .@endow$[getarg(1)], 5, .@gid[.@i];'''),
    Unique(61139, 'Wayward Almanac', 1554, 45, ['SA_VOLCANO', 'SA_DELUGE', 'SA_VIOLENTGALE'],
           'The weather in it changes when you turn the page.', [
        ('Skills need no gemstones', 'bonus bNoGemStone;'),
        ('Volcano, Deluge and Whirlwind follow you: for 20 seconds after you cast one, it moves under you every 4 '
         'seconds', 'autobonus3 "{}",1000,1,"SA_VOLCANO",EVENT:1;\nautobonus3 "{}",1000,1,"SA_DELUGE",EVENT:2;\n'
                    'autobonus3 "{}",1000,1,"SA_VIOLENTGALE",EVENT:3;'),
    ], [(6, 9, 18), (5, 9, 18), (9, 9, 18)],
        event='''setarray .@zone$, "", "SA_VOLCANO", "SA_DELUGE", "SA_VIOLENTGALE";
@zoneskill$ = .@zone$[getarg(1)];
@zonefollow = 5;
deltimer "Uniques::OnZoneFollow";
addtimer 4000, "Uniques::OnZoneFollow";''',
        labels="""// Wayward Almanac: the wearer's Volcano, Deluge or Whirlwind moves under them.
OnZoneFollow:
	if (isdead() || !isequipped(61139) || @zonefollow <= 0)
		end;
	@zonefollow--;
	getmapxy(.@map$, .@x, .@y);
	uniquecastpos @zoneskill$, max(1, getskilllv(@zoneskill$)), .@x, .@y;
	if (@zonefollow > 0)
		addtimer 4000, "Uniques::OnZoneFollow";
	end;"""),

    # Alchemist
    Unique(61140, 'Greenthumb Axe', 1301, 40, ['AM_CANNIBALIZE', 'AM_POTIONPITCHER'],
           'Something always sprouts where it lands.', [
        ('Kills have a 20% chance to sprout a plant that fights for you for 30 seconds (up to 4): a Mandragora, a '
         'Flora or a Geographer as you level', None),
        ('Aid Potion splashes, also restoring 5% of Max HP to you and your party nearby',
         'autobonus3 "{}",1000,1,"AM_POTIONPITCHER",EVENT;'),
        ('ATK +11%', 'bonus bAtkRate,11;'),
    ], [(3, 7, 14), (6, 7, 14), (11, 30, 60)],
        event='''.@n = callfunc("F_UniqueAllies", 7, .@ally);
for (.@i = 0; .@i < .@n; .@i++)
	percentheal 5, 0, .@ally[.@i];''',
        kill='if (rand(100) < 20)\n\tcallfunc "F_UniqueSummon", "@sprouts", 4,\n\t\t'
             'BaseLevel < 45 ? 1020 : (BaseLevel < 65 ? 1118 : 1368), 30000;'),
    # Uniques.txt's OnRollEquipped starts their loops.
    Unique(61501, "Forager's Harness", 2550, 30, ['AM_CALLHOMUN'],
           'Straps, pouches and a little bell, sized for something not quite an animal.', [
        ('Weight limit +500', 'bonus bAddMaxWeight,5000;'),
        ('Your homunculus forages: every 2 seconds, it picks up the drops within 2 cells of it. It only takes what '
         'you\'re allowed to loot, and turning area loot off with @arealoot stops it too', None),
        ('Your homunculus leaves anything in a beam of light for you, and rings its bell when one of your drops nearby '
         'has a beam', None),
        ('Outside towns, when your bag is 80% full by weight, your homunculus takes a load to storage following your '
         'Quick Stash rules, at most once a minute. It leaves chest keys, and supplies and Restock items no locker '
         'takes', None),
        ('Your homunculus gets hungry half as fast and never starves', None),
        ("Your homunculus's loyalty gains are doubled", None),
    ], [(5, 7, 14), (9, 7, 14), (22, 15, 30)], jobs='alchemist',
        labels='''// Forager's Harness: every 2 seconds the wearer's homunculus picks up loot near it, rings its bell for what has
// come to lie in a beam of light and, when the bag gets heavy outside towns, takes it to storage. Its hunger falls half
// as fast and never to starving, and its loyalty gains count twice.
OnForage:
	@forage = 0;
	if (!isequipped(61501)) {
		@foragehom = 0;
		end;
	}
	@forage = 1;
	addtimer 2000, "Uniques::OnForage";
	// Nothing happens while the homunculus rests, when the engine's hunger stops too.
	if (!homactive() || isdead())
		end;
	.@hom = gethominfo(0);
	// Each gain since the last check is added again. addhomintimacy multiplies by homunculus_friendly_rate, so the
	// gain is divided by it first.
	.@loyalty = gethominfo(3);
	if (@foragehom == .@hom && .@loyalty > @forageloyalty) {
		addhomintimacy (.@loyalty - @forageloyalty) * 100 / getbattleflag("homunculus_friendly_rate");
		.@loyalty = gethominfo(3);
	}
	@foragehom = .@hom;
	@forageloyalty = .@loyalty;
	// The engine takes 1 hunger a minute, and this gives 1 back every 2 minutes. Starving starts at 10.
	.@hunger = gethominfo(4);
	if (gettimetick(2) >= @foragefed) {
		@foragefed = gettimetick(2) + 120;
		.@hunger++;
	}
	.@hunger = max(11, min(.@hunger, 100));
	if (.@hunger != gethominfo(4))
		setunitdata gethominfo(7), UHOM_HUNGER, .@hunger;
	homforage 2;
	.@beam = newestbeam(14);
	if (.@beam > @foragebeam) {
		soundeffect "se_ding1.wav", 0;
		emotion ET_SURPRISE, gethominfo(7);
		@foragebeam = .@beam;
	}
	// Quick Stash waits for the lockers to load, so the courier goes last.
	if (Weight * 5 >= MaxWeight * 4 && gettimetick(2) >= @foragecourier && !getmapflag(strcharinfo(3), MF_TOWN)) {
		@foragecourier = gettimetick(2) + 60;
		.@weight = Weight;
		.@msg$ = callfunc("F_QuickStash", 1);
		if (Weight < .@weight)
			dispbottom "Your homunculus took a load to storage. " + .@msg$;
	}
	end;'''),
    Unique(61502, "Bondkeeper's Locket", 2714, 45, ['AM_CALLHOMUN'], 'Two portraits inside: you, and what you made.', [
        ('INT +3, VIT +3', 'bonus bInt,3; bonus bVit,3;'),
        ('SP recovery +10%', 'bonus bSPrecovRate,10;'),
        ("Bond: while your homunculus is within 14 cells of you, it gets ATK and MATK +15% and DEF +10% (+25% and "
         "+15% once it's Loyal)", None),
        ('Lif casts Healing Hands on you when your HP falls below 40%, at most once every 10 seconds', None),
        ("Amistr keeps Bulwark up on itself and you, at no SP cost, and doubles the Bond's DEF bonus", None),
        ("Filir casts Moonlight on the monster it's fighting every 8 seconds, and Vanilmirth casts Caprice every 6",
         None),
        ('Each casts at the level it has learned. Healing Hands, Moonlight and Caprice cost their usual SP, and '
         'Healing Hands still uses a Condensed Red Potion', None),
        ("Kills have a 10% chance to restore 25% of your homunculus's HP and SP", None),
    ], [(6, 9, 18), (5, 9, 18), (2, 100, 200)], jobs='alchemist',
        kill='if (rand(100) < 10)\n\thomheal 25, 25;',
        labels='''// Bondkeeper's Locket: every 2 seconds, the wearer's living homunculus gets the Bond and its
// kind's signature. It goes up to 14 cells away by itself (client-patch/AI/AI.lua).
OnBond:
	@bond = 0;
	if (!isequipped(61502))
		end;
	@bond = 1;
	addtimer 2000, "Uniques::OnBond";
	.@class = gethominfo(1);
	if (!homactive() || .@class < 6001 || .@class > 6016 || isdead())
		end;
	.@gid = gethominfo(7);
	getunitdata .@gid, .@unit;
	getmapxy(.@map$, .@x, .@y);
	if (distance(.@x, .@y, .@unit[UHOM_X], .@unit[UHOM_Y]) > 14)
		end;
	.@loyal = gethominfo(3) >= 91100;
	// Refining and the Locket's rank raise the Bond as they do its own bonuses (crafting/build.py's SCRIPT_SCALED lists
	// these amounts for the website). With two Lockets worn, the higher refine counts.
	if (originalitem(getequipid(EQI_ACC_L)) == 61502)
		.@refine = getequiprefinerycnt(EQI_ACC_L);
	if (originalitem(getequipid(EQI_ACC_R)) == 61502)
		.@refine = max(.@refine, getequiprefinerycnt(EQI_ACC_R));
	.@scale = callfunc("F_RefineScale", .@refine) * callfunc("F_StepScale", 61502, 0) / 100;
	.@atk = ((.@loyal ? 25 : 15) * .@scale + 50) / 100;
	.@def = ((.@loyal ? 15 : 10) * .@scale + 50) / 100;
	// Lif, Amistr, Filir and Vanilmirth, then each one's evolved form, in turn
	.@kind = (.@class - 6001) % 4;
	if (.@kind == 1) {
		.@def *= 2;
		.@lv = homskilllv("HAMI_DEFENCE");
		if (.@lv) {
			sc_start SC_DEFENCE, 4000, .@lv, 10000, SCSTART_NOAVOID, .@gid;
			sc_start SC_DEFENCE, 4000, .@lv, 10000, SCSTART_NOAVOID;
		}
	}
	sc_start SC_INCATKRATE, 4000, .@atk, 10000, SCSTART_NOAVOID, .@gid;
	sc_start SC_INCMATKRATE, 4000, .@atk, 10000, SCSTART_NOAVOID, .@gid;
	sc_start SC_INCDEFRATE, 4000, .@def, 10000, SCSTART_NOAVOID, .@gid;
	if (.@kind == 0) {
		.@lv = homskilllv("HLIF_HEAL");
		// Healing Hands always targets the homunculus's master, from as far as the Bond reaches.
		if (.@lv && Hp * 5 < MaxHp * 2 && gettimetick(2) >= @bondheal) {
			@bondheal = gettimetick(2) + 10;
			unitskilluseid .@gid, "HLIF_HEAL", .@lv, .@gid, 0, false, 0, true;
		}
	}
	if (.@kind < 2 || gettimetick(2) < @bondcast)
		end;
	.@skill$ = .@kind == 2 ? "HFLI_MOON" : "HVAN_CAPRICE";
	.@lv = homskilllv(.@skill$);
	.@target = .@unit[UHOM_TARGETID];
	// A monster that just died can still be the target, and getunittype logs an error for a unit that's gone. The
	// script engine evaluates both sides of &&, so this comes first.
	if (!.@lv || !unitexists(.@target))
		end;
	if (getunittype(.@target) == BL_MOB) {
		@bondcast = gettimetick(2) + (.@kind == 2 ? 8 : 6);
		unitskilluseid .@gid, .@skill$, .@lv, .@target;
	}
	end;'''),

    # Rogue
    Unique(61141, "Fleecer's Ring", 2611, 40, ['RG_STRIPWEAPON', 'RG_STRIPSHIELD', 'RG_STRIPARMOR', 'RG_STRIPHELM'],
           'It has belonged to a great many people, briefly.', [
        ('Divest skills also divest every monster within 2 cells of the target, and Mug the target',
         'autobonus3 "{}",1000,1,"RG_STRIPWEAPON",EVENT:1;\nautobonus3 "{}",1000,1,"RG_STRIPSHIELD",EVENT:2;\n'
         'autobonus3 "{}",1000,1,"RG_STRIPARMOR",EVENT:3;\nautobonus3 "{}",1000,1,"RG_STRIPHELM",EVENT:4;'),
        ('Your own gear can\'t be divested',
         'bonus bUnstripable; bonus bUnstripableWeapon; bonus bUnstripableShield; bonus bUnstripableHelm;'),
    ], [(7, 7, 14), (4, 7, 14), (243, 65, 130)],
        event='''setarray .@divest$, "", "RG_STRIPWEAPON", "RG_STRIPSHIELD", "RG_STRIPARMOR", "RG_STRIPHELM";
callfunc "F_UniqueAreaCast", .@divest$[getarg(1)], max(1, getskilllv(.@divest$[getarg(1)])),
	@skillx, @skilly, 2, 8, @skilltarget;
uniquecast "RG_STEALCOIN", %s, @skilltarget;''' % lv('RG_STEALCOIN', 5)),
    Unique(61142, "Ambusher's Stiletto", 1216, 40, ['RG_RAID', 'TF_HIDING'], 'Strike, vanish, strike again.', [
        ('Sightless Mind puts you back into Hiding', 'autobonus3 "{}",1000,1,"RG_RAID",EVENT;'),
        ('Sightless Mind SP cost -30%', 'bonus2 bSkillUseSPrate,"RG_RAID",30;'),
        ('ATK +6%', 'bonus bAtkRate,6;'),
    ], [(4, 7, 14), (3, 7, 14), (24, 6, 12)],
        event='if (!getstatus(SC_HIDING))\n\tuniquecast "TF_HIDING", 10, getcharid(3);'),

    # Priest and Assassin skills only sets supported
    Unique(61143, "Exorcist's Staff", 1617, 40, ['PR_TURNUNDEAD'], 'The dead hear it coming.', [
        ('Turn Undead also strikes every monster within 3 cells of its target',
         'autobonus3 "{}",1000,1,"PR_TURNUNDEAD",EVENT;'),
        ('Turn Undead cast time -50%', 'bonus2 bCastrate,"PR_TURNUNDEAD",-50;'),
        ('Magic damage against Undead monsters +15%', 'bonus2 bMagicAddRace,RC_Undead,15;'),
    ], [(6, 7, 14), (8, 7, 14), (168, 12, 24)],
        event=area('PR_TURNUNDEAD', lv('PR_TURNUNDEAD'), 3, 8)),
    Unique(61144, 'Veil of the Unseen', 2505, 40, ['AS_CLOAKING'],
           'You forget it is there, and so does everyone else.', [
        ('Sonic Blow puts you back into Cloaking', 'autobonus3 "{}",1000,1,"AS_SONICBLOW",EVENT:1;'),
        ('When hit below 50% HP, 15% chance to cast Cloaking Lv 10',
         'autobonus2 "{}",150,1,BF_WEAPON|BF_MAGIC,EVENT:2;'),
        ('Cloaking costs no SP', 'bonus2 bSkillUseSPrate,"AS_CLOAKING",100;'),
    ], [(4, 7, 14), (22, 15, 30), (23, 4, 6)],
        event='''if (getarg(1) == 2 && Hp * 2 >= MaxHp)
	break;
if (!getstatus(SC_CLOAKING))
	uniquecast "AS_CLOAKING", 10, getcharid(3);'''),
    # Lord Knight
    Unique(61145, 'Oath of the Frenzied', 1157, 75, ['LK_BERSERK', 'LK_AURABLADE', 'LK_CONCENTRATION'],
           'Swear it once and you never stop swinging.', [
        ('Frenzy also casts Aura Blade Lv 5, Concentration Lv 5 and Twohand Quicken Lv 10 on you',
         'autobonus3 "{}",1000,1,"LK_BERSERK",EVENT:1;'),
        ('While Frenzy is on, attacks have a 10% chance to cast Bowling Bash at your level (at least Lv 5)',
         'autobonus "{}",100,1,BF_WEAPON,EVENT:2;'),
        ('ATK +5%', 'bonus bAtkRate,5;'),
    ], [(3, 12, 24), (5, 12, 24), (17, 60, 120)],
        event='''if (getarg(1) == 1) {
	uniquecast "LK_AURABLADE", 5, getcharid(3);
	uniquecast "LK_CONCENTRATION", 5, getcharid(3);
	uniquecast "KN_TWOHANDQUICKEN", 10, getcharid(3);
} else if (getstatus(SC_BERSERK))
	uniquecast "KN_BOWLINGBASH", %s;''' % lv('KN_BOWLINGBASH', 5)),
    Unique(61146, 'Skullsplitter Halberd', 1463, 75, ['LK_HEADCRUSH', 'LK_JOINTBEAT'],
           'It finds the weak places, then makes more.', [
        ('Traumatic Blow also casts Vital Strike at your level on its target, and Vital Strike casts Traumatic Blow',
         'autobonus3 "{}",1000,1,"LK_HEADCRUSH",EVENT:1;\nautobonus3 "{}",1000,1,"LK_JOINTBEAT",EVENT:2;'),
        ('Traumatic Blow and Vital Strike SP cost -30%',
         'bonus2 bSkillUseSPrate,"LK_HEADCRUSH",30;\nbonus2 bSkillUseSPrate,"LK_JOINTBEAT",30;'),
    ], [(3, 12, 24), (7, 12, 24), (164, 35, 70)],
        event='''if (getarg(1) == 1)
	uniquecast "LK_JOINTBEAT", %s, @skilltarget;
else
	uniquecast "LK_HEADCRUSH", %s, @skilltarget;''' % (lv('LK_JOINTBEAT'), lv('LK_HEADCRUSH'))),

    # High Wizard
    Unique(61147, 'Singularity Wand', 1610, 75, ['HW_GRAVITATION'], 'Everything near it leans in a little.', [
        ('Skills need no gemstones', 'bonus bNoGemStone;'),
        ('Gravitation Field also casts Quagmire Lv 5 and Lord of Vermilion Lv 5 on the same spot',
         'autobonus3 "{}",1000,1,"HW_GRAVITATION",EVENT;'),
    ], [(6, 12, 24), (14, 11, 22), (170, 14, 21)],
        event='uniquecastpos "WZ_QUAGMIRE", 5, @skillx, @skilly;\nuniquecastpos "WZ_VERMILION", 5, @skillx, @skilly;'),
    Unique(61148, "Vulcan's Pendant", 2603, 75, ['HW_NAPALMVULCAN'], 'Warm to the touch, and getting warmer.', [
        ('Napalm Vulcan echoes, also striking up to 3 more monsters within 3 cells of its target',
         'autobonus3 "{}",1000,1,"HW_NAPALMVULCAN",EVENT;'),
        ('Napalm Vulcan cast time -30%', 'bonus2 bCastrate,"HW_NAPALMVULCAN",-30;'),
        ('Ghost magic damage +15%', 'bonus2 bMagicAtkEle,Ele_Ghost,15;'),
        ('All stats +2', 'bonus bAllStats,2;'),
    ], [(6, 12, 24), (19, 60, 120), (10, 13, 26)],
        event=area('HW_NAPALMVULCAN', lv('HW_NAPALMVULCAN'), 3, 3)),
    Unique(61149, "Arcanist's Silks", 2322, 75, ['HW_MAGICPOWER'], 'The embroidery rearranges itself between spells.', [
        ('Every 5th magic hit casts Mystical Amplification Lv 10 on you',
         'autobonus "{}",1000,1,BF_MAGIC,EVENT;'),
        ('Mystical Amplification costs no SP', 'bonus2 bSkillUseSPrate,"HW_MAGICPOWER",100;'),
        ('Max HP +4%', 'bonus bMaxHPrate,4;'),
    ], [(6, 12, 24), (10, 13, 26), (12, 55, 110)],
        event='''@arcanist++;
if (@arcanist >= 5 && !getstatus(SC_MAGICPOWER)) {
	@arcanist = 0;
	uniquecast "HW_MAGICPOWER", 10, getcharid(3);
}'''),

    # Sniper
    Unique(61150, 'Windpiercer', 1714, 75, ['SN_SHARPSHOOTING'], 'The wind goes where it points.', [
        ('Focused Arrow Strike cast time -50%', 'bonus2 bCastrate,"SN_SHARPSHOOTING",-50;'),
        ('Focused Arrow Strike rains an Arrow Shower Lv 10 where it hits (once a second)',
         'autobonus3 "{}",1000,1,"SN_SHARPSHOOTING",EVENT;'),
        ('ATK +2%', 'bonus bAtkRate,2;'),
    ], [(7, 12, 24), (4, 12, 24), (166, 13, 26)],
        event='''if (@windpiercer > gettimetick(0))
	break;
@windpiercer = gettimetick(0) + 1000;
uniquecastpos "AC_SHOWER", 10, @skillx, @skilly;'''),
    Unique(61151, "Talonmaster's Glove", 2604, 75, ['SN_FALCONASSAULT', 'HT_BLITZBEAT'],
           'The falcon lands on it before you call.', [
        ('Blitz Beat has a 25% chance to also cast Falcon Assault at your level (at least Lv 5) on its target',
         'autobonus3 "{}",250,1,"HT_BLITZBEAT",EVENT;'),
        ('Falcon Assault cast time -50%', 'bonus2 bCastrate,"SN_FALCONASSAULT",-50;'),
        ('All stats +1', 'bonus bAllStats,1;'),
    ], [(7, 12, 24), (6, 12, 24), (8, 12, 24)],
        event='uniquecast "SN_FALCONASSAULT", %s, @skilltarget;' % lv('SN_FALCONASSAULT', 5)),

    # Whitesmith
    Unique(61152, "Juggernaut's Axe", 1360, 75, ['WS_CARTTERMINATION', 'WS_CARTBOOST'],
           'It was a cart wheel once, and it still wants to roll.', [
        ('Cart Termination ends in a Hammer Fall Lv 5 around its target',
         'autobonus3 "{}",1000,1,"WS_CARTTERMINATION",EVENT;'),
        ('Kills while Cart Boost is on make it last 10 seconds longer', None),
        ('Your weapon never breaks', 'bonus bUnbreakableWeapon;'),
        ('Cart Revolution damage +50%', 'bonus2 bSkillAtk,"MC_CARTREVOLUTION",50;'),
        ('ATK +9%', 'bonus bAtkRate,9;'),
    ], [(3, 12, 24), (5, 12, 24), (17, 60, 120)],
        event='uniquecastpos "BS_HAMMERFALL", 5, @skillx, @skilly;',
        kill='if (getstatus(SC_CARTBOOST))\n\tsc_start SC_CARTBOOST, getstatus(SC_CARTBOOST, 5) + 10000, 1;'),

    # Assassin Cross
    Unique(61153, 'Soulreaver Katar', 1254, 75, ['ASC_EDP', 'ASC_BREAKER', 'ASC_METEORASSAULT'],
           'What it cuts stays cut.', [
        ('Kills while Enchant Deadly Poison is on make it last 5 seconds longer', None),
        ('Soul Destroyer also strikes up to 2 more monsters within 3 cells of its target',
         'autobonus3 "{}",1000,1,"ASC_BREAKER",EVENT;'),
        ('Meteor Assault cast time -50%', 'bonus2 bCastrate,"ASC_METEORASSAULT",-50;'),
        ('ATK +6%', 'bonus bAtkRate,6;'),
    ], [(4, 12, 24), (3, 12, 24), (164, 35, 70)],
        event=area('ASC_BREAKER', lv('ASC_BREAKER'), 3, 2),
        kill='if (getstatus(SC_EDP))\n\tsc_start SC_EDP, getstatus(SC_EDP, 5) + 5000, getstatus(SC_EDP, 1);'),

    # Paladin
    Unique(61154, "Chainwarden's Mirror", 2107, 75, ['PA_SHIELDCHAIN', 'PA_PRESSURE'], 'It never stops ringing.', [
        ('Shield Chain also strikes up to 2 more monsters within 3 cells of its target',
         'autobonus3 "{}",1000,1,"PA_SHIELDCHAIN",EVENT:1;'),
        ('Gloria Domini also strikes every monster within 2 cells of its target, and costs 30% less SP',
         'autobonus3 "{}",1000,1,"PA_PRESSURE",EVENT:2;\nbonus2 bSkillUseSPrate,"PA_PRESSURE",30;'),
    ], [(5, 12, 24), (20, 50, 80), (9, 12, 24)],
        event='''if (getarg(1) == 1)
	callfunc "F_UniqueAreaCast", "PA_SHIELDCHAIN", %s,
		@skillx, @skilly, 3, 2, @skilltarget;
else
	callfunc "F_UniqueAreaCast", "PA_PRESSURE", %s,
		@skillx, @skilly, 2, 8, @skilltarget;''' % (lv('PA_SHIELDCHAIN'), lv('PA_PRESSURE'))),
    Unique(61155, "Chanter's Plate", 2316, 75, ['PA_GOSPEL'], 'The hymn is hammered into the steel.', [
        ('While you chant Battle Chant, you and your party nearby recover 3% of HP and SP every 2 seconds',
         'autobonus3 "{}",1000,1,"PA_GOSPEL",EVENT;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
    ], [(5, 12, 24), (1, 900, 1800), (20, 50, 80)],
        event='if (!@chanter) {\n\t@chanter = 1;\n\taddtimer 2000, "Uniques::OnChanter";\n}',
        labels='''// Chanter's Plate: while the wearer chants Battle Chant, they and their party nearby recover.
OnChanter:
	if (isdead() || !isequipped(61155) || !getstatus(SC_GOSPEL)) {
		@chanter = 0;
		end;
	}
	.@n = callfunc("F_UniqueAllies", 7, .@ally);
	for (.@i = 0; .@i < .@n; .@i++)
		percentheal 3, 3, .@ally[.@i];
	addtimer 2000, "Uniques::OnChanter";
	end;'''),

    # Professor
    Unique(61156, 'Twinsoul Codex', 1551, 75, ['PF_DOUBLECASTING'], 'Two hands wrote it, not always agreeing.', [
        ('While Double Casting is on, Fire Bolt also casts Cold Bolt, Cold Bolt casts Lightning Bolt and Lightning '
         'Bolt casts Fire Bolt, at your level', 'autobonus3 "{}",1000,1,"MG_FIREBOLT",EVENT:1;\n'
         'autobonus3 "{}",1000,1,"MG_COLDBOLT",EVENT:2;\nautobonus3 "{}",1000,1,"MG_LIGHTNINGBOLT",EVENT:3;'),
        ('Double Casting costs no SP', 'bonus2 bSkillUseSPrate,"PF_DOUBLECASTING",100;'),
    ], [(6, 12, 24), (14, 11, 22), (170, 14, 21)],
        event='''if (!getstatus(SC_DOUBLECAST))
	break;
setarray .@next$, "", "MG_COLDBOLT", "MG_LIGHTNINGBOLT", "MG_FIREBOLT";
uniquecast .@next$[getarg(1)], max(1, getskilllv(.@next$[getarg(1)])), @skilltarget;'''),

    # Clown and Gypsy
    Unique(61157, 'Thimble of a Thousand Arrows', 2619, 75, ['CG_ARROWVULCAN', 'CG_TAROTCARD'],
           'It has never once run out.', [
        ('Arrow Vulcan also strikes up to 2 more monsters within 3 cells of its target',
         'autobonus3 "{}",1000,1,"CG_ARROWVULCAN",EVENT:1;'),
        ('Tarot Card of Fate draws a second card', 'autobonus3 "{}",1000,1,"CG_TAROTCARD",EVENT:2;'),
    ], [(7, 12, 24), (4, 12, 24), (166, 13, 26)],
        event='''if (getarg(1) == 1)
	callfunc "F_UniqueAreaCast", "CG_ARROWVULCAN", %s,
		@skillx, @skilly, 3, 2, @skilltarget;
else
	uniquecast "CG_TAROTCARD", 5, @skilltarget;''' % lv('CG_ARROWVULCAN')),

    # Champion
    Unique(61158, 'Glacier Wraps', 1811, 75, ['CH_TIGERFIST', 'CH_CHAINCRUSH'],
           'They leave frost on whatever they hit.', [
        ('Glacier Fist also roots every monster within 2 cells of its target',
         'autobonus3 "{}",1000,1,"CH_TIGERFIST",EVENT:1;'),
        ('Chain Crush Combo summons a spirit sphere (up to 5)', 'autobonus3 "{}",1000,1,"CH_CHAINCRUSH",EVENT:2;'),
        ('ATK +4%', 'bonus bAtkRate,4;'),
    ], [(3, 12, 24), (4, 12, 24), (16, 10, 15)],
        event='''if (getarg(1) == 1)
	callfunc "F_UniqueAreaCast", "CH_TIGERFIST", %s,
		@skillx, @skilly, 2, 8, @skilltarget;
else if (countspiritball() < 5)
	addspiritball 1, 600000;''' % lv('CH_TIGERFIST')),

    # Creator
    Unique(61159, 'Alembic Axe', 1351, 75, ['CR_ACIDDEMONSTRATION'], 'It hisses where the blade has been.', [
        ('Acid Demonstration splashes, also striking up to 5 more monsters within 3 cells of its target',
         'autobonus3 "{}",1000,1,"CR_ACIDDEMONSTRATION",EVENT;'),
        ('Acid Demonstration damage +30%', 'bonus2 bSkillAtk,"CR_ACIDDEMONSTRATION",30;'),
        ('Damage against Demi-Human monsters +10%', 'bonus2 bAddRace,RC_DemiHuman,10;'),
        ('ATK +10%', 'bonus bAtkRate,10;'),
    ], [(6, 12, 24), (5, 12, 24), (2, 160, 320)],
        event=area('CR_ACIDDEMONSTRATION', lv('CR_ACIDDEMONSTRATION'), 3, 5)),

    # Stalker
    Unique(61160, 'Garb of Stolen Things', 2335, 75, ['ST_FULLSTRIP'], 'None of the pockets match.', [
        ('Divest All also divests every monster within 2 cells of its target',
         'autobonus3 "{}",1000,1,"ST_FULLSTRIP",EVENT;'),
        ('Your own gear can\'t be divested',
         'bonus bUnstripable; bonus bUnstripableWeapon; bonus bUnstripableShield; bonus bUnstripableHelm;'),
        ('Back Stab and Sightless Mind damage +30%', 'bonus2 bSkillAtk,"RG_BACKSTAP",30; bonus2 bSkillAtk,"RG_RAID",30;'),
        ('Max HP +9%', 'bonus bMaxHPrate,9;'),
    ], [(4, 12, 24), (22, 30, 60), (23, 8, 12)],
        event=area('ST_FULLSTRIP', lv('ST_FULLSTRIP'), 2, 8)),
    # Taekwon
    Unique(61161, 'Stormstep Boots', 2405, 15, ['TK_JUMPKICK', 'TK_TURNKICK'],
           'Nobody has ever seen them touch the ground.', [
        ('Flying Kick lands with a Roundhouse Kick at your level (at least Lv 5), knocking back everything around the '
         'target', 'autobonus3 "{}",1000,1,"TK_JUMPKICK",EVENT;'),
        ('Flying Kick SP cost -50%', 'bonus2 bSkillUseSPrate,"TK_JUMPKICK",50;'),
    ], [(4, 5, 10), (3, 5, 10), (22, 10, 20)],
        event='uniquecast "TK_TURNKICK", %s, @skilltarget;' % lv('TK_TURNKICK', 5)),
    Unique(61162, 'Riposte Sash', 2501, 15, ['TK_COUNTER'], 'Tied in a knot that undoes itself when struck.', [
        ('When a monster hits you in melee, 15% chance to answer with Counter Kick at your level (at least Lv 5)',
         'autobonus2 "{}",150,1,BF_WEAPON|BF_SHORT,EVENT;'),
        ('Perfect Dodge +3', 'bonus bFlee2,3;'),
    ], [(4, 5, 10), (5, 5, 10), (1, 150, 300)],
        event='''getmapxy(.@map$, .@x, .@y);
.@target = callfunc("F_UniqueNearbyEnemy", .@map$, .@x, .@y, 2);
if (.@target)
	uniquecast "TK_COUNTER", %s, .@target;''' % lv('TK_COUNTER', 5)),

    # Star Gladiator
    Unique(61163, 'Starforged Mantle', 2505, 45, ['SG_FUSION', 'SG_SUN_WARM', 'SG_MOON_WARM', 'SG_STAR_WARM'],
           'Sun on one side, moon on the other, stars in the lining.', [
        ('Kills while Union of the Sun, Moon and Stars is on make it last 10 seconds longer', None),
        ('Kills while a Warmth is on restore 3% of SP', None),
        ('Max SP +10%', 'bonus bMaxSPrate,10;'),
    ], [(3, 9, 17), (4, 9, 17), (17, 38, 76)],
        kill='''if (getstatus(SC_FUSION))
	sc_start SC_FUSION, getstatus(SC_FUSION, 5) + 10000, getstatus(SC_FUSION, 1);
if (getstatus(SC_WARM))
	percentheal 0, 3;'''),

    # Soul Linker
    Unique(61164, "Spiritbinder's Rod", 1601, 45, ['SL_STIN', 'SL_STUN', 'SL_SMA', 'SL_KAITE', 'SL_KAUPE', 'SL_KAAHI'],
           'Every spirit it has called still answers.', [
        ('Casting Estin, Estun or Esma also casts the other two at your level on the same target',
         'autobonus3 "{}",1000,1,"SL_STIN",EVENT:1;\nautobonus3 "{}",1000,1,"SL_STUN",EVENT:2;\n'
         'autobonus3 "{}",1000,1,"SL_SMA",EVENT:3;'),
        ('Casting Kaite, Kaupe or Kaahi also casts the other two at your level on the same target',
         'autobonus3 "{}",1000,1,"SL_KAITE",EVENT:4;\nautobonus3 "{}",1000,1,"SL_KAUPE",EVENT:5;\n'
         'autobonus3 "{}",1000,1,"SL_KAAHI",EVENT:6;'),
    ], [(6, 9, 18), (14, 8, 16), (10, 10, 20)],
        event='''setarray .@spell$, "", "SL_STIN", "SL_STUN", "SL_SMA", "SL_KAITE", "SL_KAUPE", "SL_KAAHI";
.@first = getarg(1) <= 3 ? 1 : 4;
for (.@k = .@first; .@k < .@first + 3; .@k++)
	if (.@k != getarg(1))
		uniquecast .@spell$[.@k], max(1, getskilllv(.@spell$[.@k])), @skilltarget;'''),

    # Gunslinger
    Unique(61165, 'Hailstorm Gatling', 13157, 45, ['GS_GATLINGFEVER', 'GS_RAPIDSHOWER'], 'It only knows one word.', [
        ('Kills while Gatling Fever is on make it last 15 seconds longer', None),
        ('Gatling Fever no longer slows you down or lowers your FLEE', 'bonus bSteadyFever,1;'),
        ('While Gatling Fever is on, attacks have a 15% chance to cast Rapid Shower at your level (at least Lv 5)',
         'autobonus "{}",150,1,BF_WEAPON,EVENT;'),
        ('ATK +12%', 'bonus bAtkRate,12;'),
    ], [(7, 9, 18), (4, 9, 18), (16, 8, 12)],
        event='if (getstatus(SC_GATLINGFEVER))\n\tuniquecast "GS_RAPIDSHOWER", %s;' % lv('GS_RAPIDSHOWER', 5),
        kill='if (getstatus(SC_GATLINGFEVER))\n\tsc_start SC_GATLINGFEVER, getstatus(SC_GATLINGFEVER, 5) + 15000, '
             'getstatus(SC_GATLINGFEVER, 1);'),
    Unique(61166, 'Scattergun', 13154, 30, ['GS_SPREADATTACK', 'GS_GLITTERING'], 'It pays for its own shells.', [
        ('Kills flip a coin for you (up to 10)', None),
        ('Spread Attack SP cost -30%', 'bonus2 bSkillUseSPrate,"GS_SPREADATTACK",30;'),
        ('Spread Attack damage +30%', 'bonus2 bSkillAtk,"GS_SPREADATTACK",30;'),
        ('ATK +7%', 'bonus bAtkRate,7;'),
    ], [(7, 7, 14), (8, 7, 14), (243, 65, 130)],
        kill='if (countspiritball() < 10)\n\taddspiritball 1, 600000;'),
    Unique(61167, "Desperado's Spurs", 2405, 40, ['GS_DESPERADO'], 'They jingle a moment after you stop moving.', [
        ('Each Desperado hit restores 1% of Max HP (up to 5 times a second)',
         'autobonus3 "{}",1000,1,"GS_DESPERADO",EVENT;'),
        ('Desperado SP cost -20%', 'bonus2 bSkillUseSPrate,"GS_DESPERADO",20;'),
    ], [(7, 7, 14), (4, 7, 14), (22, 15, 30)],
        event='''if (@desperado > gettimetick(0))
	break;
@desperado = gettimetick(0) + 200;
percentheal 1, 0;'''),
    Unique(61168, 'Longshot Rifle', 13151, 30, ['GS_PIERCINGSHOT'], 'What it hits, it hits all the way through.', [
        ('Piercing Shot also strikes up to 2 more monsters within 2 cells of its target',
         'autobonus3 "{}",1000,1,"GS_PIERCINGSHOT",EVENT;'),
        ('Piercing Shot always causes bleeding', 'bonus3 bAddEffOnSkill,"GS_PIERCINGSHOT",Eff_Bleeding,10000;'),
    ], [(7, 7, 14), (8, 7, 14), (166, 7, 14)],
        event=area('GS_PIERCINGSHOT', lv('GS_PIERCINGSHOT'), 2, 2)),

    # Ninja
    Unique(61169, 'Whirling Huuma', 13301, 40, ['NJ_HUUMA'], 'Throw it and step aside.', [
        ('Throw Huuma Shuriken comes back half a second later, striking its target again',
         'autobonus3 "{}",1000,1,"NJ_HUUMA",EVENT;'),
        ('ATK +8%', 'bonus bAtkRate,8;'),
        ("Bleeding chance on attack +9% (10% with the weapon's own 1%)", 'bonus2 bAddEff,Eff_Bleeding,900;'),
    ], [(4, 7, 14), (3, 7, 14), (17, 25, 50)],
        event='@huumatarget = @skilltarget;\ndeltimer "Uniques::OnHuumaReturn";\n'
              'addtimer 500, "Uniques::OnHuumaReturn";',
        labels='''// Whirling Huuma: Throw Huuma Shuriken comes back.
OnHuumaReturn:
	if (!isdead() && isequipped(61169))
		uniquecast "NJ_HUUMA", %s, @huumatarget;
	end;''' % lv('NJ_HUUMA')),
    Unique(61170, 'Shadowveil Mask', 2211, 30, ['NJ_UTSUSEMI', 'NJ_BUNSINJYUTSU'], 'Which face is under it changes.', [
        ('When hit, 8% chance to cast Cicada Skin Shedding Lv 5 on yourself',
         'bonus5 bAutoSpellWhenHit,"NJ_UTSUSEMI",5,80,BF_WEAPON|BF_MAGIC,0;'),
        ('When hit, 8% chance to cast Mirror Image Lv 5 on yourself',
         'bonus5 bAutoSpellWhenHit,"NJ_BUNSINJYUTSU",5,80,BF_WEAPON|BF_MAGIC,0;'),
        ('Cicada Skin Shedding costs no SP', 'bonus2 bSkillUseSPrate,"NJ_UTSUSEMI",100;'),
    ], [(4, 7, 14), (22, 15, 30), (23, 4, 6)]),
    Unique(61171, 'Scroll of Three Storms', 2603, 45, ['NJ_BAKUENRYU', 'NJ_HYOUSYOURAKU', 'NJ_RAIGEKISAI'],
           'Fire calls water, water calls wind, wind calls fire.', [
        ('Raging Fire Dragon, Ice Meteor and Lightning Strike of Destruction each have a 30% chance to cast the next '
         'one at your level: fire, then water, then wind, then fire again',
         'autobonus3 "{}",300,1,"NJ_BAKUENRYU",EVENT:1;\nautobonus3 "{}",300,1,"NJ_HYOUSYOURAKU",EVENT:2;\n'
         'autobonus3 "{}",300,1,"NJ_RAIGEKISAI",EVENT:3;'),
    ], [(6, 9, 18), (14, 8, 16), (2, 100, 200)],
        event='''if (@threestorms > gettimetick(0))
	break;
@threestorms = gettimetick(0) + 1000;
if (getarg(1) == 1)
	uniquecast "NJ_HYOUSYOURAKU", %s, getcharid(3);
else if (getarg(1) == 2)
	uniquecast "NJ_RAIGEKISAI", %s, getcharid(3);
else {
	getmapxy(.@map$, .@x, .@y);
	.@target = callfunc("F_UniqueNearbyEnemy", .@map$, .@x, .@y, 9);
	if (.@target)
		uniquecast "NJ_BAKUENRYU", %s, .@target;
}''' % (lv('NJ_HYOUSYOURAKU'), lv('NJ_RAIGEKISAI'), lv('NJ_BAKUENRYU'))),
    Unique(61172, 'Last Breath Blade', 13010, 40, ['NJ_ISSEN', 'NJ_NEN'],
           'It asks for everything and gives half back.', [
        ('Final Strike restores half of your Max HP right after it lands', 'autobonus3 "{}",1000,1,"NJ_ISSEN",EVENT;'),
        ('Soul costs no SP', 'bonus2 bSkillUseSPrate,"NJ_NEN",100;'),
    ], [(5, 7, 14), (1, 300, 600), (17, 25, 50)],
        event='deltimer "Uniques::OnLastBreath";\naddtimer 100, "Uniques::OnLastBreath";',
        labels='''// Last Breath Blade: Final Strike leaves the wearer at 1 HP, then this heals them.
OnLastBreath:
	if (!isdead())
		percentheal 50, 0;
	end;'''),

    # Act 2's bosses (npc/custom/act2.txt), the only monsters that drop them.
    Unique(61173, "Embalmer's Wrappings", 2503, 40, [], 'Still damp with the oils he kept for his own burial.', [
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('Damage taken from Undead and Demon monsters -15%',
         'bonus2 bSubRace,RC_Undead,15; bonus2 bSubRace,RC_Demon,15;'),
        ('Kills have a 15% chance to raise a Mummy that fights for you for 30 seconds (up to 3)', None),
    ], [(5, 7, 14), (1, 300, 600), (11, 30, 60)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueSummon", "@mummies", 3, 1041, 30000;', exclusive=True),
    Unique(61174, "Hive Regent's Carapace", 2103, 48, [], 'Something still scratches at it from the inside.', [
        ('DEF +3', 'bonus bDef,3;'),
        ('Damage taken from Insect monsters -20%', 'bonus2 bSubRace,RC_Insect,20;'),
        ("When hit, 10% chance to cast Heaven's Drive Lv 5 at the attacker",
         'bonus3 bAutoSpellWhenHit,"WZ_HEAVENDRIVE",5,100;'),
        ('Kills have a 10% chance to hatch a Giant Hornet that fights for you for 20 seconds (up to 2)', None),
    ], [(5, 9, 18), (20, 40, 60), (220, 10, 15)],
        kill='if (rand(100) < 10)\n\tcallfunc "F_UniqueSummon", "@hornets", 2, 1303, 20000;', exclusive=True),
    Unique(61175, "Sun King's Crown", 2235, 56, [], 'It is warm, and it never cools.', [
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Attacks have an 8% chance to cast Meteor Storm Lv 5 at the target', 'bonus3 bAutoSpell,"WZ_METEOR",5,80;'),
        ('Kills have a 20% chance to burst into sunfire, casting Fire Ball Lv 5 on up to 5 monsters nearby', None),
    ], [(13, 8, 16), (14, 8, 16), (242, 14, 21)],
        kill='if (rand(100) < 20)\n\tcallfunc "F_UniqueAreaCast", "MG_FIREBALL", 5, .@x, .@y, 5, 5, killedgid;',
        exclusive=True),

    # The choice at the end of Into the Sun (npc/custom/into_the_sun.txt): the crown, or a piece of it.
    Unique(61629, 'Whispering Crown', 2235, 56, [], "It's not talking to you. It's talking, and you're there.", [
        ('All stats +2', 'bonus bAllStats,2;'),
        ('Damage against bosses +8%', 'bonus2 bAddClass,Class_Boss,8; bonus2 bMagicAddClass,Class_Boss,8;'),
        ('ATK +5%, MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('Once a minute it tells you something. If that\'s where a living boss is, you deal 10% more damage to bosses for '
         'the next minute', None),
    ], [(13, 8, 16), (14, 8, 16), (242, 14, 21)], exclusive=True),
    Unique(61630, 'Shattered Sunstone', 2608, 56, [], 'A piece of a crown. It finally lets people sleep.', [
        ('All stats +2', 'bonus bAllStats,2;'),
        ('Damage against Undead and Demon monsters +5%',
         'bonus2 bAddRace,RC_Undead,5; bonus2 bAddRace,RC_Demon,5; '
         'bonus2 bMagicAddRace,RC_Undead,5; bonus2 bMagicAddRace,RC_Demon,5;'),
        ('ATK +5%, MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('Undead and Demon monsters you kill have a 20% chance to leave a little light: recover 5% of your Max HP', None),
    ], [(5, 9, 18), (1, 550, 1100), (21, 8, 12)],
        kill='.@race = getmonsterinfo(killedrid, MOB_RACE);\n'
             'if (rand(100) < 20 && (.@race == RC_UNDEAD || .@race == RC_DEMON)) {\n'
             '\tspecialeffect2 EF_HEAL2;\n\tpercentheal 5, 0;\n}', exclusive=True),

    # Act 3's bosses (npc/custom/act3.txt and act3_quests.txt), the only monsters that drop them.
    # The Coat, with the Wooden Mail's look.
    Unique(61179, "Rotheart's Bark", 2309, 63, [], 'Sap still weeps from it, and it smells of rain.', [
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('Natural HP recovery +30%', 'bonus bHPrecovRate,30;'),
        ('Damage taken from Plant and Insect monsters -15%',
         'bonus2 bSubRace,RC_Plant,15; bonus2 bSubRace,RC_Insect,15;'),
        ('Kills have a 15% chance to grow a Muscipular that fights for you for 30 seconds (up to 2)', None),
        ('Max HP +4%', 'bonus bMaxHPrate,4;'),
    ], [(5, 12, 24), (1, 900, 1800), (11, 55, 110)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueSummon", "@muscipulars", 2, 1780, 30000;', exclusive=True,
        look=2328),
    Unique(61180, "Ironhide's War Mask", 5098, 61, [], 'Painted fresh before every raid, in colors that never fade.', [
        ('ATK +5%', 'bonus bAtkRate,5;'),
        ('Damage against Demi-Human and Brute monsters +10%',
         'bonus2 bAddRace,RC_DemiHuman,10; bonus2 bMagicAddRace,RC_DemiHuman,10; bonus2 bAddRace,RC_Brute,10; bonus2 '
         'bMagicAddRace,RC_Brute,10;'),
        ('Attacks have an 8% chance to bring on a War Cry for 8 seconds: ATK +10% and ASPD +10%',
         'autobonus "{ bonus bAtkRate,10; bonus bAspdRate,10; }",80,8000,BF_WEAPON,"{ specialeffect2 EF_LOUD; }";'),
        ('Kills have a 10% chance to call an Ironhide Warrior that fights for you for 20 seconds (up to 2)', None),
    ], [(3, 12, 24), (13, 11, 22), (16, 10, 15)],
        kill='if (rand(100) < 10)\n\tcallfunc "F_UniqueSummon", "@wootans", 2, 31013, 20000;', exclusive=True),
    Unique(61181, "Saltbones' Cutlass", 1135, 68, [], 'Years in salt water, and not a speck of rust.', [
        ('Attacks are Water element', 'bonus bAtkEle,Ele_Water;'),
        ('Damage against Brute and Fish monsters +10%', 'bonus2 bAddRace,RC_Brute,10; bonus2 bAddRace,RC_Fish,10;'),
        ('Attacks have a 10% chance to cast Cold Bolt Lv 5 on the target', 'bonus3 bAutoSpell,"MG_COLDBOLT",5,100;'),
        ('ATK +8%, Bash damage +20%', 'bonus bAtkRate,8; bonus2 bSkillAtk,"SM_BASH",20;'),
        ('Kills have a 15% chance to raise a Drowned Pirate that fights for you for 30 seconds (up to 2)', None),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueSummon", "@pirates", 2, 31016, 30000;', exclusive=True),
    Unique(61182, "Drowned Tyrant's Shell", 2101, 72, [], 'Barnacles crust it, and the sea roars inside.', [
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('Damage taken from large monsters -15%', 'bonus2 bSubSize,Size_Large,15;'),
        ('When hit, 10% chance to cast Frost Diver Lv 5 at the attacker',
         'bonus3 bAutoSpellWhenHit,"MG_FROSTDIVER",5,100;'),
        ("Kills have a 20% chance to shake the ground, casting Heaven's Drive Lv 5 on up to 5 monsters nearby", None),
    ], [(9, 12, 24), (20, 50, 80), (220, 13, 20)],
        kill='if (rand(100) < 20)\n\tcallfunc "F_UniqueAreaCast", "WZ_HEAVENDRIVE", 5, .@x, .@y, 5, 5, killedgid;',
        exclusive=True),

    # Act 4's bosses (npc/custom/act4.txt and act4_quests.txt), the only monsters that drop them.
    Unique(61183, "Headless Rider's Mantle", 2505, 76, [], 'It billows in a wind no one else can feel.', [
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('FLEE +10', 'bonus bFlee,10;'),
        ('Damage taken from Undead and Demon monsters -10%',
         'bonus2 bSubRace,RC_Undead,10; bonus2 bSubRace,RC_Demon,10;'),
        ('Kills have a 10% chance to call a Headless Knight that fights for you for 30 seconds (up to 2)', None),
        ('Max HP +1%', 'bonus bMaxHPrate,1;'),
    ], [(4, 12, 24), (22, 30, 60), (220, 13, 20)],
        kill='if (rand(100) < 10)\n\tcallfunc "F_UniqueSummon", "@knights", 2, 31023, 30000;', exclusive=True),
    Unique(61184, "Ash Bishop's Crozier", 1610, 80, [], 'Ash falls from its head, and the pile never grows.', [
        ('MATK +10%', 'bonus bMatkRate,10;'),
        ('Heal effectiveness +15%', 'bonus bHealPower,15;'),
        ('Cast time -10%', 'bonus bCastrate,-10;'),
        ('Kills have a 15% chance to raise an Ember Skull that fights for you for 30 seconds (up to 3)', None),
    ], [(6, 12, 24), (14, 11, 22), (170, 14, 21)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueSummon", "@skulls", 3, 31025, 30000;', exclusive=True),
    Unique(61185, "Emberlord's Heart", 2601, 84, [], 'It beats, slowly, against your finger.', [
        ('ATK +5% and MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('Damage taken from the Fire element -20%', 'bonus2 bSubEle,Ele_Fire,20;'),
        ('Attacks have a 10% chance to cast Fire Bolt Lv 5 on the target', 'bonus3 bAutoSpell,"MG_FIREBOLT",5,100;'),
        ('Kills have a 15% chance to call a Hellhound that fights for you for 30 seconds (up to 2)', None),
        ('All stats +1', 'bonus bAllStats,1;'),
    ], [(13, 11, 22), (14, 11, 22), (164, 35, 70)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueSummon", "@hellhounds", 2, 31027, 30000;', exclusive=True),
    Unique(61186, "Pale King's Reaper", 1466, 86, [], 'Every soul it took is still inside, and they whisper.', [
        ('ATK +8%', 'bonus bAtkRate,8;'),
        ('Damage against Demon and Undead monsters +15%',
         'bonus2 bAddRace,RC_Demon,15; bonus2 bAddRace,RC_Undead,15;'),
        ('Attacks have a 10% chance to drain 5% of their damage as HP', 'bonus2 bHPDrainRate,100,5;'),
        ('Kills have a 20% chance to tear out souls, casting Soul Strike Lv 7 on up to 5 monsters nearby', None),
    ], [(3, 12, 24), (17, 60, 120), (159, 25, 50)],
        kill='if (rand(100) < 20)\n\tcallfunc "F_UniqueAreaCast", "MG_SOULSTRIKE", 7, .@x, .@y, 5, 5, killedgid;',
        exclusive=True),

    # Act 5's bosses (npc/custom/act5.txt and act5_quests.txt), the only monsters that drop them.
    Unique(61187, "Stormwing's Plume", 5018, 89, [], 'The wind follows it, even indoors.', [
        ('ASPD +5%', 'bonus bAspdRate,5;'),
        ('Movement speed +10%', 'bonus bSpeedRate,10;'),
        ('Damage taken from the Wind element -15%', 'bonus2 bSubEle,Ele_Wind,15;'),
        ('Kills have a 20% chance to call down lightning, casting Jupitel Thunder Lv 5 on up to 5 monsters nearby',
         None),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
    ], [(4, 12, 24), (16, 10, 15), (22, 30, 60)],
        kill='if (rand(100) < 20)\n\tcallfunc "F_UniqueAreaCast", "WZ_JUPITEL", 5, .@x, .@y, 5, 5, killedgid;',
        exclusive=True),
    Unique(61188, "Rimefang's Pelt", 2311, 92, [], 'Frost never melts from its fur.', [
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('Damage taken from the Water element -20%', 'bonus2 bSubEle,Ele_Water,20;'),
        ('Immunity to Freeze', 'bonus2 bResEff,Eff_Freeze,10000;'),
        ('Kills have a 15% chance to call a Frost Troll that fights for you for 30 seconds (up to 2)', None),
    ], [(9, 12, 24), (5, 12, 24), (220, 13, 20)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueSummon", "@trolls", 2, 31037, 30000;', exclusive=True),
    Unique(61189, "Elder Wyrm's Scale", 2105, 95, [], 'Older than the mountain it slept under.', [
        ('DEF +5 and MDEF +5', 'bonus bDef,5; bonus bMdef,5;'),
        ('Damage taken from Dragon monsters -15%', 'bonus2 bSubRace,RC_Dragon,15;'),
        ('Damage against Dragon monsters +15%', 'bonus2 bAddRace,RC_Dragon,15; bonus2 bMagicAddRace,RC_Dragon,15;'),
        ('Kills have a 10% chance to call a Roost Drake that fights for you for 30 seconds (up to 2)', None),
    ], [(20, 50, 80), (21, 10, 16), (159, 25, 50)],
        kill='if (rand(100) < 10)\n\tcallfunc "F_UniqueSummon", "@drakes", 2, 31040, 30000;', exclusive=True),
    Unique(61190, "Valkyrie Queen's Brand", 1163, 98, [], 'It chose who fell, and it never chose wrong.', [
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ('Damage against Boss monsters +20%', 'bonus2 bAddClass,Class_Boss,20;'),
        ('Attacks have a 10% chance to cast Bowling Bash Lv 10 on the target',
         'bonus3 bAutoSpell,"KN_BOWLINGBASH",10,100;'),
        ('Kills have a 25% chance to raise an Einherjar Knight that fights for you for 30 seconds (up to 3)', None),
        ('ATK +3%', 'bonus bAtkRate,3;'),
    ], [(3, 12, 24), (13, 11, 22), (164, 35, 70)],
        kill='if (rand(100) < 25)\n\tcallfunc "F_UniqueSummon", "@einherjar", 3, 31046, 30000;', exclusive=True),

    # The Christmas event's boss, Krampus (npc/custom/christmas.txt), the only monster that drops it. Santa Claus also
    # trades it for 15 of Krampus's Horns.
    Unique(61191, "Krampus's Bell", 2636, 45, [], 'Naughty children hear it a moment too late.', [
        ('LUK +3, All stats +3, Max HP +5%', 'bonus bLuk,3; bonus bAllStats,3; bonus bMaxHPrate,5;'),
        ('Damage against Demon and Demi-Human monsters +12%', 'bonus2 bAddRace,RC_Demon,12; '
         'bonus2 bMagicAddRace,RC_Demon,12; bonus2 bAddRace,RC_DemiHuman,12; bonus2 bMagicAddRace,RC_DemiHuman,12;'),
        ('Damage taken from the Water element -15%', 'bonus2 bSubEle,Ele_Water,15;'),
        ('Kills have a 20% chance to ring the bell, casting Frost Diver Lv 10 on up to 5 monsters nearby', None),
    ], [(7, 6, 13), (10, 7, 14), (22, 15, 31)],
        kill='if (rand(100) < 20)\n\tcallfunc "F_UniqueAreaCast", "MG_FROSTDIVER", 10, .@x, .@y, 5, 5, killedgid;',
        exclusive=True, look=10016),
    # The Christmas event's own uniques (npc/custom/christmas.txt): its monsters drop them, the rare monsters and the
    # bosses more often, and Santa Claus gives them for his second and third quests and trades them for candy canes. The
    # Christmas album set's full and complete tiers give the cap and the ring.
    Unique(61242, 'Icicle Shiv', 1219, 44, [], 'It never melts, not even in a warm hand.', [
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ('AGI +3, Critical +5, Critical damage +15%', 'bonus bAgi,3; bonus bCritical,5; bonus bCritAtkRate,15;'),
        ('Attacks have a 10% chance to freeze the target', 'bonus2 bAddEff,Eff_Freeze,1000;'),
        ('Damage against Water monsters (and frozen ones) +20%', 'bonus2 bAddEle,Ele_Water,20;'),
        ('Resistance to Freeze +50%', 'bonus2 bResEff,Eff_Freeze,5000;'),
    ], [(4, 7, 13), (24, 6, 11), (17, 24, 48)], exclusive=True, look=1230),
    Unique(61243, 'Yetiwool Coat', 2311, 44, [], 'Warm enough to sleep in a snowdrift, and the yeti did.', [
        ('VIT +2, Max HP +5%', 'bonus bVit,2; bonus bMaxHPrate,5;'),
        ('Immune to Freeze', 'bonus2 bResEff,Eff_Freeze,10000;'),
        ('When hit, 8% chance to bristle for 5 seconds: DEF +10, and 10% of melee damage taken is reflected',
         'autobonus2 "{ bonus bDef,10; bonus bShortWeaponDamageReturn,10; }",80,5000,BF_WEAPON|BF_MAGIC,'
         '"{ specialeffect2 EF_STEELBODY; }";'),
    ], [(5, 7, 14), (1, 300, 600), (20, 30, 45)], exclusive=True),
    Unique(61244, 'Fireside Shawl', 2504, 40, [], "It smells of woodsmoke and somebody else's cocoa.", [
        ('Damage taken from the Water element -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('Resistance to Freeze +30%', 'bonus2 bResEff,Eff_Freeze,3000;'),
        ('When hit, 8% chance to share its warmth: you and your party nearby recover 3% of Max HP',
         'autobonus2 "{}",80,1,BF_WEAPON|BF_MAGIC,EVENT;'),
        ('Max HP +1%', 'bonus bMaxHPrate,1;'),
    ], [(5, 7, 14), (9, 7, 14), (21, 6, 9)],
        event='''.@n = callfunc("F_UniqueAllies", 7, .@ally);
for (.@i = 0; .@i < .@n; .@i++)
	percentheal 3, 0, .@ally[.@i];''', exclusive=True),
    Unique(61245, 'Sleighrunner Boots', 2403, 42, [], 'Bells on the laces, and they never stop jingling.', [
        ('AGI +3, movement speed +10%, ASPD +3%', 'bonus bAgi,3; bonus bSpeedAddRate,10; bonus bAspdRate,3;'),
        ('FLEE +10, Perfect Dodge +3, Max HP +16%', 'bonus bFlee,10; bonus bFlee2,3; bonus bMaxHPrate,16;'),
        ('Kills have a 15% chance to ring the sleigh bells, casting Increase AGI Lv 10 on you and your party nearby',
         None),
    ], [(4, 5, 10), (22, 11, 22), (23, 3, 4)],
        kill='''if (rand(100) < 15) {
	.@n = callfunc("F_UniqueAllies", 7, .@ally, .@gid);
	for (.@i = 0; .@i < .@n; .@i++)
		uniquecast "AL_INCAGI", 10, .@gid[.@i];
}''', exclusive=True),
    Unique(61246, 'Mistletoe Ring', 2637, 46, [], 'Hold it over two friends and see what happens.', [
        ('ATK +5% and MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('While in a party: ATK +10% and MATK +10% instead',
         'if (getcharid(1)) { bonus bAtkRate,5; bonus bMatkRate,5; }'),
        ('All stats +3, Max HP +8%', 'bonus bAllStats,3; bonus bMaxHPrate,8;'),
        ('Kills have a 15% chance to restore 3% of HP and SP to you and your party nearby', None),
    ], [(8, 9, 18), (2, 100, 200), (22, 22, 44)],
        kill='''if (rand(100) < 15) {
	.@n = callfunc("F_UniqueAllies", 7, .@ally);
	for (.@i = 0; .@i < .@n; .@i++)
		percentheal 3, 3, .@ally[.@i];
}''', exclusive=True),
    # The Hat's stats in the Cookie Hat's look.
    Unique(61247, 'Gingersnap Cap', 2220, 43, [], 'Baked hard enough to stop a sword, and it still smells sweet.', [
        ('DEX +3, DEF +3, MDEF +5', 'bonus bDex,3; bonus bDef,3; bonus bMdef,5;'),
        ('Max HP +13%', 'bonus bMaxHPrate,13;'),
        ('Damage taken from Formless and Demi-Human monsters -10%',
         'bonus2 bSubRace,RC_Formless,10; bonus2 bSubRace,RC_DemiHuman,10;'),
        ('Kills have a 5% chance to bake a Gingerbread Cookie', None),
    ], [(7, 7, 14), (1, 300, 600), (18, 15, 30)],
        kill='if (rand(10000) < 5 * .@drop)\n\tmakeitem 60064, 1, .@map$, .@x, .@y, false, getcharid(0);', exclusive=True,
        look=5260),

    # Act 1's boss, the Moonlit Lady (npc/custom/act1.txt), the only monster that drops it.
    Unique(61178, "Moonlit Lady's Veil", 5214, 32, [], 'Moonlight pools in its folds, even at noon.', [
        ('Max SP +10%', 'bonus bMaxSPrate,10;'),
        ('Damage against Demon and Undead monsters +10%', 'bonus2 bAddRace,RC_Demon,10; bonus2 bAddRace,RC_Undead,10; '
         'bonus2 bMagicAddRace,RC_Demon,10; bonus2 bMagicAddRace,RC_Undead,10;'),
        ('Movement speed +10%', 'bonus bSpeedRate,10;'),
        ('Attacks have an 8% chance to cast Increase AGI Lv 5 on you', 'bonus3 bAutoSpell,"AL_INCAGI",5,80;'),
        ('Kills have a 15% chance to call a Dokebi that fights for you for 20 seconds (up to 2)', None),
    ], [(4, 7, 14), (10, 7, 14), (22, 15, 30)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueSummon", "@dokebis", 2, 1110, 20000;', exclusive=True),
    # Haunted Woods (npc/custom/haunted_woods.txt): the Headless Horseman drops the lantern and the Hollow King the
    # crown, and nothing else drops either.
    Unique(61209, "Horseman's Lantern", 2271, 30, [], 'The flame inside burns cold, and never goes out.', [
        ('AGI +2, FLEE +5', 'bonus bAgi,2; bonus bFlee,5;'),
        ('Damage against Undead and Demon monsters +10%', 'bonus2 bAddRace,RC_Undead,10; bonus2 bAddRace,RC_Demon,10; '
         'bonus2 bMagicAddRace,RC_Undead,10; bonus2 bMagicAddRace,RC_Demon,10;'),
        ('Damage taken from the Shadow element -10%', 'bonus2 bSubEle,Ele_Dark,10;'),
        ('Kills have a 15% chance to cast Fire Bolt Lv 5 on up to 3 monsters nearby', None),
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
    ], [(4, 7, 14), (22, 15, 30), (17, 25, 50)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueAreaCast", "MG_FIREBOLT", 5, .@x, .@y, 5, 3, killedgid;',
        exclusive=True),
    Unique(61210, "Hollow King's Crown", 2235, 38, [], 'It sits heavy, and the woods go quiet around you.', [
        ('All stats +1', 'bonus bAllStats,1;'),
        ('Damage against Undead and Demon monsters +10%', 'bonus2 bAddRace,RC_Undead,10; bonus2 bAddRace,RC_Demon,10; '
         'bonus2 bMagicAddRace,RC_Undead,10; bonus2 bMagicAddRace,RC_Demon,10;'),
        ('Resistance to Curse and Blind +50%', 'bonus2 bResEff,Eff_Curse,5000; bonus2 bResEff,Eff_Blind,5000;'),
        ('When hit, 10% chance to cast Soul Strike Lv 5 on the attacker',
         'bonus3 bAutoSpellWhenHit,"MG_SOULSTRIKE",5,100;'),
    ], [(6, 5, 10), (21, 4, 7), (9, 5, 10)], exclusive=True),
    # The Haunted Woods' monsters drop the next five, and the Woods Hermit (npc/custom/haunted_woods.txt) makes the
    # four after them from the woods' materials and the Hollow King's shards.
    Unique(61211, "Gravedigger's Spade", 1513, 19, [], 'There is always fresh dirt on the blade.', [
        ('STR +2', 'bonus bStr,2;'),
        ('Damage against Undead and Demon monsters +10%', 'bonus2 bAddRace,RC_Undead,10; bonus2 bAddRace,RC_Demon,10;'),
        ('Attacks have a 10% chance to cast Quagmire Lv 5 on the target', 'bonus3 bAutoSpell,"WZ_QUAGMIRE",5,100;'),
        ('Kills have a 10% chance to dig up Grave Moss', None),
    ], [(3, 5, 10), (17, 15, 30), (18, 10, 20)],
        kill='if (rand(10000) < 10 * .@drop)\n\tmakeitem 60028, 1, .@map$, .@x, .@y, false, getcharid(0);', exclusive=True),
    Unique(61212, 'Weeping Veil', 5043, 25, [], 'Damp, always, though no one has seen it rain.', [
        ('INT +2, MDEF +3', 'bonus bInt,2; bonus bMdef,3;'),
        ('Resistance to Curse +30%', 'bonus2 bResEff,Eff_Curse,3000;'),
        ('When hit, 10% chance to cast Frost Diver Lv 5 on the attacker',
         'bonus3 bAutoSpellWhenHit,"MG_FROSTDIVER",5,100;'),
    ], [(6, 5, 10), (10, 5, 10), (21, 4, 7)], exclusive=True),
    Unique(61213, "Jack's Grin", 5113, 23, [], 'It grins wider when no one is looking.', [
        ('LUK +2, Critical +3', 'bonus bLuk,2; bonus bCritical,3;'),
        ('Attacks have a 10% chance to cast Fire Bolt Lv 5 on the target', 'bonus3 bAutoSpell,"MG_FIREBOLT",5,100;'),
        ('Kills have a 10% chance to burst like a lantern, casting Fire Bolt Lv 5 on up to 3 monsters nearby', None),
    ], [(8, 5, 10), (24, 4, 8), (1, 150, 300)],
        kill='if (rand(100) < 10)\n\tcallfunc "F_UniqueAreaCast", "MG_FIREBOLT", 5, .@x, .@y, 5, 3, killedgid;',
        exclusive=True),
    Unique(61214, 'Ghost Wolf Treads', 2404, 22, [], 'They leave no tracks, not even in the snow.', [
        ('AGI +2, FLEE +5', 'bonus bAgi,2; bonus bFlee,5;'),
        ('Movement speed +5%', 'bonus bSpeedAddRate,5;'),
        ('Damage taken from the Ghost element -10%', 'bonus2 bSubEle,Ele_Ghost,10;'),
        ('Kills have a 15% chance to howl for the pack: you and your party nearby get ATK +8% for 6 seconds', None),
    ], [(4, 5, 10), (22, 10, 20), (23, 3, 5)],
        kill='if (rand(100) < 15) {\n\t.@n = callfunc("F_UniqueAllies", 9, .@ally);\n\tfor (.@i = 0; .@i < .@n; '
             '.@i++)\n\t\tbonus_script "{ bonus bAtkRate,8; }", 6, 1|8|1024, 1, EFST_BLANK, .@ally[.@i];\n}',
        exclusive=True),
    Unique(61215, "Night Mare's Horseshoe", 2607, 27, [], 'Still warm, though the mare that threw it was not.', [
        ('AGI +1, DEX +1, ASPD +3%', 'bonus bAgi,1; bonus bDex,1; bonus bAspdRate,3;'),
        ('Attacks have a 10% chance to put the target to sleep', 'bonus2 bAddEff,Eff_Sleep,1000;'),
        ('Kills have a 10% chance to give movement speed +25% for 3 seconds', None),
    ], [(16, 4, 6), (7, 5, 10), (24, 4, 8)],
        kill='if (rand(100) < 10)\n\tbonus_script "{ bonus bSpeedAddRate,25; }", 3, 1|8|1024, 1;', exclusive=True),
    Unique(61216, 'Ghostweave Hood', 2274, 24, [], 'Woven from what the wraiths left behind.', [
        ('Damage taken from Undead monsters -10%', 'bonus2 bSubRace,RC_Undead,10;'),
        ('Resistance to Blind and Curse +30%', 'bonus2 bResEff,Eff_Blind,3000; bonus2 bResEff,Eff_Curse,3000;'),
        ('When hit, 10% chance to fade for 5 seconds: your armor turns Ghost element, so most Neutral attacks barely '
         'touch you', 'autobonus2 "{ bonus bDefEle,Ele_Ghost; }",100,5000,BF_WEAPON|BF_MAGIC;'),
    ], [(4, 5, 10), (22, 10, 20), (21, 4, 7)], exclusive=True),
    Unique(61217, 'Bark Buckler', 2104, 22, [], 'The bark still flinches when struck.', [
        ('VIT +2', 'bonus bVit,2;'),
        ('Damage taken from Undead and Demon monsters -10%', 'bonus2 bSubRace,RC_Undead,10; '
         'bonus2 bSubRace,RC_Demon,10;'),
        ('When hit, 8% chance of Barkskin for 6 seconds: DEF +10',
         'autobonus2 "{ bonus bDef,10; }",80,6000,BF_WEAPON|BF_MAGIC;'),
    ], [(5, 5, 10), (1, 150, 300), (20, 20, 35)], exclusive=True),
    Unique(61218, 'Lantern of the Lost', 2609, 26, [], 'Its light shows the way out, never the way in.', [
        ('INT +2', 'bonus bInt,2;'),
        ('Immunity to Blind', 'bonus2 bResEff,Eff_Blind,10000;'),
        ('Damage against the Undead and Ghost elements +5%', 'bonus2 bAddEle,Ele_Undead,5; '
         'bonus2 bAddEle,Ele_Ghost,5; bonus2 bMagicAddEle,Ele_Undead,5; bonus2 bMagicAddEle,Ele_Ghost,5;'),
        ('Killing an Undead or Ghost element monster frees its spirit to light your way: recover 3% of Max SP, and '
         'movement speed +25% for 4 seconds', None),
    ], [(6, 4, 8), (12, 17, 34), (19, 13, 26)], kill='.@element = getmonsterinfo(killedrid, MOB_ELEMENT);\n'
        'if (.@element == Ele_Undead || .@element == Ele_Ghost) {\n\tpercentheal 0, 3;\n'
        '\tbonus_script "{ bonus bSpeedAddRate,25; }", 4, 1|8|1024, 1;\n}', exclusive=True),
    Unique(61219, 'Hollow Mantle', 2504, 30, [], 'Cut from the Hollow King\'s own shadow.', [
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('Damage taken from Undead and Demon monsters -10%', 'bonus2 bSubRace,RC_Undead,10; '
         'bonus2 bSubRace,RC_Demon,10;'),
        ('Damage taken from the Shadow and Ghost elements -10%', 'bonus2 bSubEle,Ele_Dark,10; '
         'bonus2 bSubEle,Ele_Ghost,10;'),
        ("With the Hollow King's Crown: all stats +2", 'if (isequipped(61210)) bonus bAllStats,2;'),
    ], [(9, 7, 14), (22, 15, 30), (21, 6, 9)], exclusive=True),

    # Greenwood Road and Fallowfield Farms (npc/custom/act1.txt): the farm's beetles and cutpurses and the road's monkeys
    # drop the first three, the Lucky Hares and the Old Tusker one each, and the road's boss, the Briar Matron, the shawl.
    Unique(61220, 'Thornback Shell', 2305, 6, [], 'Still prickly on the inside.', [
        ('DEF +2, VIT +1', 'bonus bDef,2; bonus bVit,1;'),
        ('Damage taken from Insect and Brute monsters -10%',
         'bonus2 bSubRace,RC_Insect,10; bonus2 bSubRace,RC_Brute,10;'),
        ('Reflects 5% of melee damage taken', 'bonus bShortWeaponDamageReturn,5;'),
        ('When hit, 10% chance to bristle for 5 seconds: reflect another 15% of melee damage taken',
         'autobonus2 "{ bonus bShortWeaponDamageReturn,15; }",100,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_REFLECTSHIELD; }";'),
    ], [(5, 5, 10), (1, 150, 300), (20, 20, 35)], exclusive=True),
    Unique(61221, "Cutpurse's Knife", 1201, 8, [], 'Its last owner never paid for it either.', [
        ('DEX +3, AGI +3', 'bonus bDex,3; bonus bAgi,3;'),
        ('Critical +6', 'bonus bCritical,6;'),
        ('Kills have a 40% chance to pocket 2 to 4 zeny per level of the monster', None),
        ('Attacks have an 8% chance to cast Steal Lv 10 on the target', 'bonus3 bAutoSpell,"TF_STEAL",10,80;'),
    ], [(7, 5, 10), (24, 4, 8), (17, 15, 30)],
        kill='if (rand(10000) < 40 * .@drop)\n\tZeny += rand(2, 4) * getmonsterinfo(killedrid, MOB_LV);', exclusive=True),
    Unique(61222, 'Greenwood Bow', 1701, 10, [], 'Strung with Briar Silk, it hums when drawn.', [
        ('DEX +2', 'bonus bDex,2;'),
        ('Damage against Brute and Insect monsters +10%', 'bonus2 bAddRace,RC_Brute,10; bonus2 bAddRace,RC_Insect,10;'),
        ('Attacks have a 10% chance to cast Double Strafe Lv 5 on the target', 'bonus3 bAutoSpell,"AC_DOUBLE",5,200;'),
        ('Kills have a 15% chance to grant Canopy Sight for 6 seconds: ranged physical damage +15%', None),
    ], [(7, 5, 10), (18, 10, 20), (17, 15, 30)],
        kill='if (rand(100) < 15)\n\tbonus_script "{ bonus bLongAtkRate,15; }", 6, 1|8|1024, 1;', exclusive=True),
    Unique(61223, "Lucky Hare's Foot", 2608, 10, [], 'The hare had three more, and is doing fine.', [
        ('LUK +2, Perfect Dodge +2', 'bonus bLuk,2; bonus bFlee2,2;'),
        ('Movement speed +5%', 'bonus bSpeedAddRate,5;'),
        ('When hit, 10% chance to bolt for 3 seconds: movement speed +25% and Perfect Dodge +10',
         'autobonus2 "{ bonus bSpeedRate,25; bonus bFlee2,10; }",100,3000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_INCAGILITY; }";'),
    ], [(8, 5, 10), (23, 3, 5), (24, 4, 8)], exclusive=True),
    # Fallowfield Farms' Rook and Furrow (npc/custom/act1.txt)
    Unique(61569, "Rook's Pepper Pouch", 2611, 11, [], 'Half empty. The other half is in somebody else\'s eyes.', [
        ('DEX +2, LUK +2', 'bonus bDex,2; bonus bLuk,2;'),
        ('Resistance to Blind +50%', 'bonus2 bResEff,Eff_Blind,5000;'),
        ('Attacks have a 10% chance to Blind the target', 'bonus2 bAddEff,Eff_Blind,1000;'),
        ('When hit, 10% chance to throw a pinch and slip away for 5 seconds: FLEE +20',
         'autobonus2 "{ bonus bFlee,20; }",100,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_SMOKE; }";'),
    ], [(7, 5, 10), (24, 4, 8), (17, 15, 30)], exclusive=True),
    Unique(61570, "Furrow's Claw", 1207, 12, [], 'He had nine more, and used them all.', [
        ('STR +2, VIT +1', 'bonus bStr,2; bonus bVit,1;'),
        ('Damage against Brute and Insect monsters +10%', 'bonus2 bAddRace,RC_Brute,10; bonus2 bAddRace,RC_Insect,10;'),
        ('Attacks have a 10% chance to cast Earth Spike Lv 5 on the target', 'bonus3 bAutoSpell,"WZ_EARTHSPIKE",5,100;'),
        ('Kills have a 10% chance to dig up an Iron Ore', None),
    ], [(3, 5, 10), (17, 15, 30), (13, 4, 8)],
        kill='if (rand(10000) < 10 * .@drop)\n\tmakeitem 1002, 1, .@map$, .@x, .@y, false, getcharid(0);', exclusive=True),
    # Mossgate Gardens' Hoarder and Thornmother (npc/custom/act1.txt and mossgate.txt)
    Unique(61571, "Hoarder's Cheek Pouch", 2611, 17, [], 'There is always room for one more.', [
        ('VIT +2, LUK +2', 'bonus bVit,2; bonus bLuk,2;'),
        ('HP recovered from healing items +20%', 'bonus bAddItemHealRate,20;'),
        ('Kills have an 8% chance to turn up a Health Potion', None),
    ], [(1, 150, 300), (5, 5, 10), (244, 20, 30)],
        kill='if (rand(10000) < 8 * .@drop)\n\tmakeitem 60010, 1, .@map$, .@x, .@y, false, getcharid(0);', exclusive=True),
    Unique(61572, "Thornmother's Vine", 1601, 18, [], 'It still leans toward the light.', [
        ('INT +2, VIT +1', 'bonus bInt,2; bonus bVit,1;'),
        ('MATK +5%', 'bonus bMatkRate,5;'),
        ('Kills have a 15% chance to grow a Bloomtrap that fights for you for 30 seconds (up to 2)', None),
    ], [(6, 5, 10), (2, 35, 70), (19, 15, 30)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueSummon", "@bloomtraps", 2, 31138, 30000;', exclusive=True),
    # Adderstone Gulch's Whiteface and Rimecoil (npc/custom/act1.txt and adderstone.txt)
    Unique(61573, "Whiteface's Mantle", 2505, 22, [], 'It was his coat first. He grew it himself.', [
        ('VIT +2, DEF +1', 'bonus bVit,2; bonus bDef,1;'),
        ('Damage taken from Water attacks -15%', 'bonus2 bSubEle,Ele_Water,15;'),
        ('Resistance to Freezing +50%', 'bonus2 bResEff,Eff_Freeze,5000;'),
        ('When hit, 10% chance to cast Frost Nova Lv 5', 'bonus3 bAutoSpellWhenHit,"WZ_FROSTNOVA",5,100;'),
    ], [(5, 5, 10), (22, 10, 20), (1, 150, 300)], exclusive=True),
    Unique(61574, "Rimecoil's Fang", 1207, 23, [], 'Hold it too long and it holds you.', [
        ('AGI +2, STR +1', 'bonus bAgi,2; bonus bStr,1;'),
        ('Damage against Water monsters +15%', 'bonus2 bAddEle,Ele_Water,15;'),
        ('Attacks have a 10% chance to cast Frost Diver Lv 5 on the target', 'bonus3 bAutoSpell,"MG_FROSTDIVER",5,100;'),
        ('Kills have a 15% chance to shed your skin: FLEE +20 for 5 seconds', None),
    ], [(4, 5, 10), (17, 15, 30), (24, 4, 8)],
        kill='if (rand(100) < 15)\n\tbonus_script "{ bonus bFlee,20; }", 5, 1|8|1024, 1;', exclusive=True),
    # Mirefen's Shrineback and Vashk (npc/custom/act1.txt and mirefen.txt)
    Unique(61575, 'Shrine Roof', 2220, 24, [], 'It kept the rain off something small and important. Now it does again.', [
        ('VIT +2, DEF +2', 'bonus bVit,2; bonus bDef,2;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('When hit, 10% chance to cast Heal Lv 5 on yourself', 'bonus3 bAutoSpellWhenHit,"AL_HEAL",5,100;'),
    ], [(5, 5, 10), (1, 150, 300), (20, 20, 35)], exclusive=True),
    Unique(61576, "Vashk's Reach", 1407, 25, [], 'Everyone in the village knew exactly how long it was.', [
        ('STR +3, ATK +10', 'bonus bStr,3; bonus bBaseAtk,10;'),
        ('Damage against Demihuman and Fish monsters +10%',
         'bonus2 bAddRace,RC_DemiHuman,10; bonus2 bAddRace,RC_Fish,10;'),
        ('Attacks have a 10% chance to cast Spear Stab Lv 5 on the target', 'bonus3 bAutoSpell,"KN_SPEARSTAB",5,100;'),
        ('Kills have a 15% chance to beat the drum: ATK +30 for 5 seconds', None),
    ], [(3, 5, 10), (17, 15, 30), (18, 10, 20)],
        kill='if (rand(100) < 15)\n\tbonus_script "{ bonus bBaseAtk,30; }", 5, 1|8|1024, 1;', exclusive=True),
    # The Hangman (npc/custom/hangmans_grove.txt)
    Unique(61577, 'Black Hood', 2501, 28, [], "There's a different face in it every time you look.", [
        ('AGI +2, FLEE +8', 'bonus bAgi,2; bonus bFlee,8;'),
        ('Damage taken from Demihuman and Demon monsters -8%',
         'bonus2 bSubRace,RC_DemiHuman,8; bonus2 bSubRace,RC_Demon,8;'),
        ('When hit, 8% chance to cast Increase AGI Lv 5 on yourself',
         'bonus3 bAutoSpellWhenHit,"AL_INCAGI",5,80;'),
    ], [(4, 5, 10), (1, 150, 300), (20, 20, 35)], exclusive=True),
    Unique(61224, 'Tuskhide Guard', 2101, 14, [], 'The old boar wore it for twenty winters first.', [
        ('VIT +2', 'bonus bVit,2;'),
        ('Damage taken from Brute and Demi-Human monsters -10%',
         'bonus2 bSubRace,RC_Brute,10; bonus2 bSubRace,RC_DemiHuman,10;'),
        ('When hit, 10% chance to Stun the attacker', 'bonus2 bAddEffWhenHit,Eff_Stun,1000;'),
        ('When hit, 8% chance to raise a Tusk Wall for 5 seconds: DEF +15',
         'autobonus2 "{ bonus bDef,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_STEELBODY; }";'),
    ], [(5, 5, 10), (1, 150, 300), (20, 20, 35)], exclusive=True),
    Unique(61225, "Matron's Silk Shawl", 2503, 16, [], 'Spun from the Briar Matron\'s own silk, it still clings.', [
        ('AGI +1, FLEE +5', 'bonus bAgi,1; bonus bFlee,5;'),
        ('Damage taken from the Poison element -15%', 'bonus2 bSubEle,Ele_Poison,15;'),
        ('Resistance to Poison +50%', 'bonus2 bResEff,Eff_Poison,5000;'),
        ('When hit, 10% chance to cast Spider Web on the attacker', 'bonus3 bAutoSpellWhenHit,"PF_SPIDERWEB",1,100;'),
    ], [(22, 10, 20), (21, 4, 7), (9, 5, 10)], exclusive=True),

    # Spore Hollow and Mossgate Gardens (npc/custom/act1.txt): the hollow's Capspores, Shriekroots and Pearl Snails and the
    # gardens' Nutthieves drop one each, the Bloodwing the cloak, and the hollow's boss, the Glowfly Queen, the robe.
    Unique(61226, 'Sporecap Hat', 2220, 12, [], 'It puffs a little whenever you nod.', [
        ('INT +1, Max SP +30', 'bonus bInt,1; bonus bMaxSP,30;'),
        ('Resistance to Sleep and Silence +20%', 'bonus2 bResEff,Eff_Sleep,2000; bonus2 bResEff,Eff_Silence,2000;'),
        ('When hit, 10% chance to put the attacker to sleep', 'bonus2 bAddEffWhenHit,Eff_Sleep,1000;'),
        ('Kills have a 15% chance to release a spore cloud that restores 5% of Max SP', None),
    ], [(2, 35, 70), (6, 5, 10), (21, 4, 7)], kill='if (rand(100) < 15)\n\tpercentheal 0, 5;', exclusive=True),
    Unique(61227, 'Nutcracker', 1501, 13, [], 'Nothing in the hollow has a shell thick enough.', [
        ('STR +1, ATK +5', 'bonus bStr,1; bonus bBaseAtk,5;'),
        ('Damage against Brute and Plant monsters +10%', 'bonus2 bAddRace,RC_Brute,10; bonus2 bAddRace,RC_Plant,10;'),
        ('Attacks have an 8% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,800;'),
        ('Kills have a 20% chance to crack open a nut that restores 5% of Max HP', None),
    ], [(3, 5, 10), (17, 15, 30), (18, 10, 20)], kill='if (rand(100) < 20)\n\tpercentheal 5, 0;', exclusive=True),
    Unique(61228, 'Shriekroot Staff', 1601, 15, [], 'Pulled up by the root, and it still has not stopped screaming.', [
        ('INT +2', 'bonus bInt,2;'),
        ('Cast time -3%', 'bonus bCastrate,-3;'),
        ('Attacks have a 10% chance to Silence the target', 'bonus2 bAddEff,Eff_Silence,1000;'),
        ('Spells have an 8% chance to bring on a Shriek for 5 seconds: cast time -20%',
         'autobonus "{ bonus bCastrate,-20; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_SUFFRAGIUM; }";'),
    ], [(6, 5, 10), (19, 15, 30), (2, 35, 70)], exclusive=True),
    Unique(61229, 'Hollow Pearl', 2603, 16, [], 'Grown slowly in the dark, inside a shell no blade could open.', [
        ('DEF +1, MDEF +3', 'bonus bDef,1; bonus bMdef,3;'),
        ('Damage taken from ranged physical attacks -5%', 'bonus bLongAtkDef,5;'),
        ('When hit, 10% chance to withdraw into your shell for 3 seconds: damage taken -30%, but you cannot move',
         'autobonus2 "{ bonus2 bSubRace,RC_All,30; }",100,3000,BF_WEAPON|BF_MAGIC,'
         '"{ sc_start SC_STOP,3000,0; specialeffect2 EF_GUARD; }";'),
    ], [(5, 5, 10), (8, 5, 10), (244, 20, 30)], exclusive=True),
    Unique(61230, 'Bloodwing Cloak', 2505, 18, [], 'Stitched from a great bat\'s wing, it is never quite dry.', [
        ('AGI +1, FLEE +3', 'bonus bAgi,1; bonus bFlee,3;'),
        ('Attacks have a 10% chance to drain 5% of their damage as HP', 'bonus2 bHPDrainRate,100,5;'),
        ('Damage taken from Brute and Insect monsters -5%', 'bonus2 bSubRace,RC_Brute,5; bonus2 bSubRace,RC_Insect,5;'),
        ('Kills have a 10% chance to bring on a Feeding Frenzy for 5 seconds: ASPD +10%', None),
    ], [(4, 5, 10), (22, 10, 20), (1, 150, 300)],
        kill='if (rand(100) < 10)\n\tbonus_script "{ bonus bAspdRate,10; }", 5, 1|8|1024, 1;', exclusive=True),
    Unique(61231, 'Glowsilk Robe', 2321, 20, [], "Woven from the Glowfly Queen's own threads, it glows at night.", [
        ('INT +2, DEX +1', 'bonus bInt,2; bonus bDex,1;'),
        ('Max SP +10%', 'bonus bMaxSPrate,10;'),
        ('Resistance to Sleep +50%', 'bonus2 bResEff,Eff_Sleep,5000;'),
        ('Spells have a 10% chance to make you glow for 6 seconds: MATK +10%',
         'autobonus "{ bonus bMatkRate,10; }",100,6000,BF_MAGIC,"{ specialeffect2 EF_MAGNIFICAT; }";'),
    ], [(6, 5, 10), (12, 20, 40), (21, 4, 7)], exclusive=True),

    # Rotwood Den (npc/custom/act1.txt): its Brood Soldiers, Dead Delvers and Carrion Flies drop the first three, the
    # Amber Egg Sac and the Delver Foreman one each, and the den's boss, the Brood Queen, drops the carapace.
    Unique(61232, "Soldier's Mandible", 1207, 17, [], 'Snapped from a Brood Soldier, and still sharp enough to bite.', [
        ('STR +1, ATK +5', 'bonus bStr,1; bonus bBaseAtk,5;'),
        ('Damage against Small and Medium monsters +10%',
         'bonus2 bAddSize,Size_Small,10; bonus2 bAddSize,Size_Medium,10;'),
        ('Attacks have a 10% chance to bite through armor for 5 seconds: ignore the DEF of non-boss monsters',
         'autobonus "{ bonus bIgnoreDefClass,Class_Normal; }",100,5000,BF_WEAPON,'
         '"{ specialeffect2 EF_POTION_BERSERK; }";'),
    ], [(3, 5, 10), (17, 15, 30), (24, 4, 8)], exclusive=True),
    Unique(61233, "Delver's Helm", 2226, 18, [], 'Its lamp still lights, though its owner never came out.', [
        ('VIT +1, DEF +1', 'bonus bVit,1; bonus bDef,1;'),
        ('Immune to Blind', 'bonus2 bResEff,Eff_Blind,10000;'),
        ('When hit, 10% chance to flash the lamp and blind the attacker', 'bonus2 bAddEffWhenHit,Eff_Blind,1000;'),
        ('Attacks have an 8% chance to turn up the lamp for 5 seconds: HIT +20 and Critical +5',
         'autobonus "{ bonus bHit,20; bonus bCritical,5; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(5, 5, 10), (1, 150, 300), (20, 20, 35)], exclusive=True),
    Unique(61234, 'Carrion Treads', 2405, 20, [], 'They never walk past a meal.', [
        ('AGI +1, FLEE +3', 'bonus bAgi,1; bonus bFlee,3;'),
        ('Damage taken from the Wind element -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('Kills have a 20% chance to feed: restore 3% of Max HP', None),
        ('Kills have a 10% chance to hide in the swarm for 5 seconds: FLEE +20', None),
    ], [(4, 5, 10), (22, 10, 20), (11, 20, 40)],
        kill='if (rand(100) < 20)\n\tpercentheal 3, 0;\nif (rand(100) < 10)\n\tbonus_script "{ bonus bFlee,20; }", '
             '5, 1|8|1024, 1;', exclusive=True),
    Unique(61235, 'Amber Charm', 2605, 18, [], 'Something inside it is still waiting to hatch.', [
        ('VIT +1, MDEF +2', 'bonus bVit,1; bonus bMdef,2;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('When hit, 8% chance to hatch a Brood Soldier that guards you for 20 seconds (one at a time)',
         'autobonus2 "{}",80,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(5, 5, 10), (9, 5, 10), (21, 4, 7)],
        event='callfunc "F_UniqueSummon", "@amberbrood", 1, 31145, 20000;', exclusive=True),
    Unique(61236, "Foreman's Axe", 1301, 20, [], 'Notched from rock, not from fighting.', [
        ('STR +4, ATK +15', 'bonus bStr,4; bonus bBaseAtk,15;'),
        ('Damage against Undead and Insect monsters +15%',
         'bonus2 bAddRace,RC_Undead,15; bonus2 bAddRace,RC_Insect,15;'),
        ('Kills have a 20% chance to unearth Iron Ore, Coal or Rough Elunium', None),
        ('Attacks have an 8% chance to cast Hammer Fall Lv 5 on the target', 'bonus3 bAutoSpell,"BS_HAMMERFALL",5,80;'),
    ], [(3, 5, 10), (17, 15, 30), (18, 10, 20)],
        kill='if (rand(10000) < 20 * .@drop) {\n\tsetarray .@ore, 1002, 1002, 1003, 1003, 757;\n'
             '\tmakeitem .@ore[rand(5)], 1, .@map$, .@x, .@y, false, getcharid(0);\n}', exclusive=True),
    Unique(61237, "Brood Queen's Carapace", 2314, 22, [], 'The brood still answers to whoever wears it.', [
        ('DEF +2, VIT +2', 'bonus bDef,2; bonus bVit,2;'),
        ('Damage taken from Insect and Brute monsters -10%',
         'bonus2 bSubRace,RC_Insect,10; bonus2 bSubRace,RC_Brute,10;'),
        ('Attacks have an 8% chance to call a Brood Worker that fights for you for 15 seconds (up to 2)',
         'autobonus "{}",80,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(5, 5, 10), (1, 150, 300), (20, 20, 35)],
        event='callfunc "F_UniqueSummon", "@queenbrood", 2, 31143, 15000;', exclusive=True),

    # Wolfrun Hills (npc/custom/act1.txt): the Pack Leader drops the cap, the hills' wolves now and then the bow, the
    # Cairn Golems the buckler, the Crag Condors the mantle, the Poacher Chief the skinner and Old Greyback the hide.
    Unique(61176, "Ulle's Cap", 5123, 25, ['AC_CONCENTRATION'], 'It still smells of pine and wet fur.', [
        ('AGI +1', 'bonus bAgi,1;'),
        ('Damage against Brute and Plant monsters +7%', 'bonus2 bAddRace,RC_Brute,7; bonus2 bAddRace,RC_Plant,7; '
         'bonus2 bMagicAddRace,RC_Brute,7; bonus2 bMagicAddRace,RC_Plant,7;'),
        ('Resistance to Poison and Blind +20%', 'bonus2 bResEff,Eff_Poison,2000; bonus2 bResEff,Eff_Blind,2000;'),
        ('Enables Improve Concentration Lv 1', 'skill "AC_CONCENTRATION",1;'),
        ('While in a party: ATK +6, MATK +6, FLEE +6',
         'if (getcharid(1)) { bonus bBaseAtk,6; bonus bMatk,6; bonus bFlee,6; }'),
        ('Attacks and spells have an 8% chance to bring on a Feral Rush for 6 seconds: ASPD +10%, cast time -10% and '
         'movement speed +15%',
         'autobonus "{ bonus bAspdRate,10; bonus bCastrate,-10; bonus bSpeedRate,15; }",80,6000,BF_WEAPON|BF_MAGIC,'
         '"{ specialeffect2 EF_INCAGILITY; }";'),
        ('Kills restore 20 HP and 3 SP', None),
    ], [(4, 2, 5), (7, 2, 5), (22, 5, 10)],
        kill='heal 20, 3;', exclusive=True),
    # The Great Bow's stats with ATK 55, in the Hunter Bow's look.
    Unique(61177, "Forest Hunter's Recurve", 1707, 15, ['AC_DOUBLE'], 'Strung with wolf gut, and it never slackens.', [
        ('DEX +2, HIT +10', 'bonus bDex,2; bonus bHit,10;'),
        ('Damage against Brute, Plant and Insect monsters +10%',
         'bonus2 bAddRace,RC_Brute,10; bonus2 bAddRace,RC_Plant,10; bonus2 bAddRace,RC_Insect,10;'),
        ('Attacks have a 10% chance to make the target bleed, and a 10% chance to cast Decrease AGI Lv 5 on it',
         'bonus2 bAddEff,Eff_Bleeding,1000; bonus3 bAutoSpell,"AL_DECAGI",5,200;'),
        ("With Ulle's Cap: Double Strafe damage +15% and SP cost -2",
         'if (isequipped(61176)) { bonus2 bSkillAtk,"AC_DOUBLE",15; bonus2 bSkillUseSP,"AC_DOUBLE",2; }'),
    ], [(7, 5, 10), (18, 10, 20), (166, 5, 10)], exclusive=True, look=1718, stats={'Attack': 55}),
    Unique(61238, 'Waymarker Buckler', 2103, 24, [], 'A cairn stone that remembers the way, and the weight.', [
        ('VIT +1, DEF +2', 'bonus bVit,1; bonus bDef,2;'),
        ('Damage taken from ranged attacks -10%', 'bonus bLongAtkDef,10;'),
        ('When hit, 10% chance to harden like stone for 5 seconds: DEF +10',
         'autobonus2 "{ bonus bDef,10; }",100,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_STEELBODY; }";'),
    ], [(5, 5, 10), (20, 20, 35), (1, 150, 300)], exclusive=True),
    Unique(61239, 'Updraft Mantle', 2503, 21, [], 'Stitched from condor plumes, it pulls toward the sky.', [
        ('AGI +1, FLEE +3', 'bonus bAgi,1; bonus bFlee,3;'),
        ('Ranged physical damage +5%', 'bonus bLongAtkRate,5;'),
        ('Attacks have a 10% chance to catch an updraft for 5 seconds: AGI +5 and movement speed +15%',
         'autobonus "{ bonus bAgi,5; bonus bSpeedRate,15; }",100,5000,BF_WEAPON,"{ specialeffect2 EF_INCAGILITY; }";'),
    ], [(4, 5, 10), (22, 10, 20), (166, 5, 10)], exclusive=True),
    Unique(61240, "Poacher's Skinner", 1216, 23, [], 'Its edge is smeared with something that makes you drowsy.', [
        ('DEX +2, ATK +5', 'bonus bDex,2; bonus bBaseAtk,5;'),
        ('Damage against Brute and Insect monsters +10%', 'bonus2 bAddRace,RC_Brute,10; bonus2 bAddRace,RC_Insect,10;'),
        ('Attacks have a 10% chance to put the target to sleep', 'bonus2 bAddEff,Eff_Sleep,1000;'),
        ("Killing a Brute monster has a 20% chance to skin it for an Animal's Skin", None),
    ], [(7, 5, 10), (18, 10, 20), (17, 15, 30)],
        kill='if (getmonsterinfo(killedrid, MOB_RACE) == RC_Brute) {\n\tif (rand(10000) < 20 * .@drop)\n'
             '\t\tmakeitem 919, 1, .@map$, .@x, .@y, false, getcharid(0);\n}', exclusive=True),
    Unique(61241, 'Greyback Hide', 2309, 24, [], 'Scarred by every poacher who came for it.', [
        ('VIT +2, Max HP +200', 'bonus bVit,2; bonus bMaxHP,200;'),
        ('Damage taken from Demi-Human and Brute monsters -10%',
         'bonus2 bSubRace,RC_DemiHuman,10; bonus2 bSubRace,RC_Brute,10;'),
        ('When hit, 10% chance to fly into a fury for 5 seconds: ATK +15%',
         'autobonus2 "{ bonus bAtkRate,15; }",100,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_POTION_BERSERK; }";'),
    ], [(3, 5, 10), (1, 150, 300), (220, 6, 9)], exclusive=True),
    # Moonlit Hollows F2 to F4 (npc/custom/act1.txt): the Tomb Hoppers, Funeral Puppets and Moon Foxes drop the first
    # three, the Deadeye Warden and the Moon Hermit one each, and the crypt's boss, the Crypt Warden, drops the shroud.
    Unique(61248, 'Tomb Seal', 2281, 29, [], 'A paper seal that kept something in its grave. It no longer does.', [
        ('STR +1, VIT +1', 'bonus bStr,1; bonus bVit,1;'),
        ('Damage taken from Undead and Demon monsters -10%',
         'bonus2 bSubRace,RC_Undead,10; bonus2 bSubRace,RC_Demon,10;'),
        ('When hit, 10% chance to Stun the attacker', 'bonus2 bAddEffWhenHit,Eff_Stun,1000;'),
        ('When hit, 8% chance to raise the seal for 5 seconds: DEF +10 and MDEF +10',
         'autobonus2 "{ bonus bDef,10; bonus bMdef,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_KYRIE; }";'),
    ], [(5, 5, 10), (1, 150, 300), (20, 20, 35)], exclusive=True),
    Unique(61249, "Puppeteer's Strings", 2604, 30, ['MG_SOULSTRIKE'], 'Cut from a funeral puppet. They still twitch.', [
        ('INT +1, DEX +1', 'bonus bInt,1; bonus bDex,1;'),
        ('Soul Strike damage +15%', 'bonus2 bSkillAtk,"MG_SOULSTRIKE",15;'),
        ('Magic attacks have a 10% chance to cut cast time by 30% for 5 seconds',
         'autobonus "{ bonus bCastrate,-30; }",100,5000,BF_MAGIC,"{ specialeffect2 EF_SUFFRAGIUM; }";'),
    ], [(6, 7, 14), (2, 60, 120), (21, 6, 9)], exclusive=True),
    Unique(61250, 'Foxfur Wrap', 2503, 33, [], 'Warm as a fire that never needs feeding.', [
        ('AGI +1, FLEE +3', 'bonus bAgi,1; bonus bFlee,3;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('Critical +5', 'bonus bCritical,5;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('When hit, 10% chance to cast Fire Bolt Lv 5 on the attacker',
         'bonus3 bAutoSpellWhenHit,"MG_FIREBOLT",5,100;'),
    ], [(4, 7, 14), (22, 15, 30), (11, 30, 60)], exclusive=True),
    Unique(61251, "Deadeye's Longbow", 1704, 31, [], 'It has not missed in three hundred years.', [
        ('DEX +2, HIT +10', 'bonus bDex,2; bonus bHit,10;'),
        ('Damage against Undead and Demon monsters +10%', 'bonus2 bAddRace,RC_Undead,10; bonus2 bAddRace,RC_Demon,10;'),
        ('Attacks have a 10% chance to Blind the target', 'bonus2 bAddEff,Eff_Blind,1000;'),
        ('ATK +13%', 'bonus bAtkRate,13;'),
        ('Attacks have an 8% chance to take dead aim for 5 seconds: Critical +15 and ranged physical damage +10%',
         'autobonus "{ bonus bCritical,15; bonus bLongAtkRate,10; }",80,5000,BF_WEAPON,'
         '"{ specialeffect2 EF_SIGHT; }";'),
    ], [(7, 7, 14), (18, 15, 30), (166, 7, 14)], exclusive=True, stats={'Attack': 80}),
    Unique(61252, "Moon Hermit's Staff", 1610, 32, [], 'It is heavier at the full moon.', [
        ('INT +2, DEX +1', 'bonus bInt,2; bonus bDex,1;'),
        ('Cast time -5%', 'bonus bCastrate,-5;'),
        ('Magic attacks have a 10% chance to raise MATK by 10% for 5 seconds',
         'autobonus "{ bonus bMatkRate,10; }",100,5000,BF_MAGIC,"{ specialeffect2 EF_ENERGYCOAT; }";'),
    ], [(6, 7, 14), (2, 60, 120), (21, 6, 9)], exclusive=True),
    Unique(61253, "Warden's Shroud", 2325, 34, [], 'The crypt still answers to whoever wears it.', [
        ('VIT +2, MDEF +3', 'bonus bVit,2; bonus bMdef,3;'),
        ('Damage taken from Undead and Demon monsters -10%',
         'bonus2 bSubRace,RC_Undead,10; bonus2 bSubRace,RC_Demon,10;'),
        ('When hit, 8% chance to raise a Chained Mourner that guards you for 20 seconds (one at a time)',
         'autobonus2 "{}",80,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(5, 7, 14), (1, 300, 600), (20, 30, 45)],
        event='callfunc "F_UniqueSummon", "@wardenmourner", 1, 31071, 20000;', exclusive=True),
    # Sunscorch Flats (npc/custom/act2.txt): the Dune Crawlers drop the wraps, the Sunscale Lizards the guard, the
    # Sunback Packleader the mane, the Gilded Scarabs the carapace, and the flats' boss, the Dune Wyrm, drops the mail and
    # the spear, which Caravan Master Odile has made too (sunscorch.txt). The Glass Scorpions, now on the Whistling
    # Spires, drop the katar.
    Unique(61254, 'Dunewalker Wraps', 2403, 33, [], 'Bound the way the desert folk bind theirs, and just as cool.', [
        ('AGI +1, Max HP +200', 'bonus bAgi,1; bonus bMaxHP,200;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('When hit, 10% chance to gain movement speed +25% and FLEE +15 for 5 seconds',
         'autobonus2 "{ bonus bSpeedRate,25; bonus bFlee,15; }",100,5000,BF_WEAPON|BF_MAGIC,'
         '"{ specialeffect2 EF_INCAGILITY; }";'),
        ('Max HP +11%', 'bonus bMaxHPrate,11;'),
    ], [(4, 7, 14), (1, 300, 600), (22, 15, 30)], exclusive=True),
    Unique(61255, 'Sunscale Guard', 2101, 34, [], 'It is still warm, even at night.', [
        ('VIT +1, DEF +2', 'bonus bVit,1; bonus bDef,2;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('When hit, 10% chance to cast Heal Lv 5 on yourself', 'bonus3 bAutoSpellWhenHit,"AL_HEAL",5,100;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
    ], [(5, 7, 14), (20, 30, 45), (1, 300, 600)], exclusive=True),
    Unique(61256, 'Glass Stinger', 1253, 36, [], 'Clear as glass, and the venom shows through.', [
        ('STR +1, Critical +5', 'bonus bStr,1; bonus bCritical,5;'),
        ('Damage against Insect and Brute monsters +10%', 'bonus2 bAddRace,RC_Insect,10; bonus2 bAddRace,RC_Brute,10;'),
        ('Critical damage +10%', 'bonus bCritAtkRate,10;'),
        ('Attacks have a 10% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('ATK +12%', 'bonus bAtkRate,12;'),
        ('Attacks have an 8% chance to splinter like glass for 5 seconds: critical damage +20%',
         'autobonus "{ bonus bCritAtkRate,20; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_TWOHANDQUICKEN; }";'),
    ], [(3, 7, 14), (18, 15, 30), (24, 6, 12)], exclusive=True),
    Unique(61257, "Sunback's Mane", 2503, 39, [], 'Bleached white by forty summers.', [
        ('VIT +2, FLEE +3', 'bonus bVit,2; bonus bFlee,3;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('When hit, 10% chance to howl for 5 seconds: ATK +15%',
         'autobonus2 "{ bonus bAtkRate,15; }",100,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_POTION_BERSERK; }";'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
    ], [(5, 7, 14), (22, 15, 30), (1, 300, 600)], exclusive=True),
    Unique(61258, 'Gilded Carapace', 2607, 38, [], "Rubbing it hasn't made anyone rich. Yet.", [
        ('LUK +3, Critical +3', 'bonus bLuk,3; bonus bCritical,3;'),
        ('Kills have a 20% chance to pocket 3 to 6 zeny per level of the monster', None),
        ('All stats +2', 'bonus bAllStats,2;'),
    ], [(8, 7, 14), (21, 6, 9), (244, 26, 39)],
        kill='if (rand(10000) < 20 * .@drop)\n\tZeny += rand(3, 6) * getmonsterinfo(killedrid, MOB_LV);', exclusive=True),
    Unique(61259, 'Wyrmscale Mail', 2314, 40, [], 'Scales from something that swims through sand.', [
        ('VIT +2, MDEF +3', 'bonus bVit,2; bonus bMdef,3;'),
        ('Damage taken from Earth and Wind attacks -10%', 'bonus2 bSubEle,Ele_Earth,10; bonus2 bSubEle,Ele_Wind,10;'),
        ('When hit, 10% chance to harden its scales for 5 seconds: DEF +20',
         'autobonus2 "{ bonus bDef,20; }",100,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_STEELBODY; }";'),
        ('Max HP +1%', 'bonus bMaxHPrate,1;'),
    ], [(5, 7, 14), (1, 300, 600), (20, 30, 45)], exclusive=True),
    Unique(61612, 'Wyrmtooth Spear', 1407, 38, [], 'Plant it in the sand, and the sand gets out of the way.', [
        ('STR +2, ATK +15', 'bonus bStr,2; bonus bBaseAtk,15;'),
        ('Damage against Insect monsters and Large monsters +10%',
         'bonus2 bAddRace,RC_Insect,10; bonus2 bAddSize,Size_Large,10;'),
        ("Attacks have a 10% chance to cast Heaven's Drive Lv 5 on the target",
         'bonus3 bAutoSpell,"WZ_HEAVENDRIVE",5,100;'),
        ('ATK +12%', 'bonus bAtkRate,12;'),
    ], [(3, 7, 14), (18, 15, 30), (24, 6, 12)], exclusive=True),
    # The Whistling Spires (npc/custom/whistling_spires.txt): Spirewing drops these, and Tarek has them made.
    Unique(61613, 'Spireleap Boots', 2405, 40, [], "You'll land before you've made up your mind to jump.", [
        ('AGI +2, FLEE +8', 'bonus bAgi,2; bonus bFlee,8;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('Killing a monster 5 or more cells away has a 30% chance to speed you up for 5 seconds: movement speed '
         '+25% and Perfect Dodge +10', None),
    ], [(4, 7, 14), (1, 300, 600), (22, 15, 30)],
        kill='getmapxy(.@at$, .@px, .@py);\nif (rand(100) < 30 && distance(.@x, .@y, .@px, .@py) >= 5)\n'
             '\tbonus_script "{ bonus bSpeedAddRate,25; bonus bFlee2,10; }", 5, 1|8|1024, 1;', exclusive=True),
    # The Embalmer's Crypt (npc/custom/act2.txt): the Embalmer's Acolytes drop the biretta, the Jackal Wardens the
    # boots, the Asp Matrons the necklace, the Sun Priests the wand, the Jackal Lord the morning star, the Tomb
    # Guardian the falchion and the Crypt Ghouls the coat. The Embalmer keeps his own, the Embalmer's Wrappings.
    Unique(61260, 'Myrrh-Soaked Biretta', 2216, 35, [], 'It still smells of the embalming room.', [
        ('INT +2, Max SP +5%', 'bonus bInt,2; bonus bMaxSPrate,5;'),
        ('Healing done +5%', 'bonus bHealPower,5;'),
        ('Damage taken from Undead and Demon monsters -10%',
         'bonus2 bSubRace,RC_Undead,10; bonus2 bSubRace,RC_Demon,10;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('Kills have a 15% chance to burn myrrh: you and your party nearby recover 3% of Max HP',
         None),
    ], [(6, 7, 14), (2, 60, 120), (20, 30, 45)],
        kill='if (rand(100) < 15) {\n\t.@n = callfunc("F_UniqueAllies", 7, .@ally);\n\tfor (.@i = 0; .@i < .@n; '
             '.@i++)\n\t\tpercentheal 3, 0, .@ally[.@i];\n}', exclusive=True),
    Unique(61261, 'Jackal-Hide Boots', 2405, 36, [], 'They never make a sound on stone.', [
        ('AGI +2, FLEE +5', 'bonus bAgi,2; bonus bFlee,5;'),
        ('Damage taken from Shadow attacks -10%', 'bonus2 bSubEle,Ele_Dark,10;'),
        ('When hit, 10% chance to gain movement speed +25% for 5 seconds',
         'autobonus2 "{ bonus bSpeedRate,25; }",100,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_INCAGILITY; }";'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
    ], [(4, 7, 14), (22, 15, 30), (1, 300, 600)], exclusive=True),
    Unique(61262, 'Coiled Asp Necklace', 2603, 38, [], 'The asp around it was carved. Probably.', [
        ('VIT +1, INT +1', 'bonus bVit,1; bonus bInt,1;'),
        ('Damage taken from Demon and Undead monsters -10%',
         'bonus2 bSubRace,RC_Demon,10; bonus2 bSubRace,RC_Undead,10;'),
        ('Attacks have a 10% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('All stats +1', 'bonus bAllStats,1;'),
        ('When hit, 8% chance to coil for 5 seconds: FLEE +15 and MDEF +10',
         'autobonus2 "{ bonus bFlee,15; bonus bMdef,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_INCAGILITY; }";'),
    ], [(5, 7, 14), (1, 300, 600), (20, 30, 45)], exclusive=True),
    Unique(61263, "Sun Priest's Wand", 1611, 39, [], 'It glows faintly when no one is holding it.', [
        ('INT +2, MATK +5%', 'bonus bInt,2; bonus bMatkRate,5;'),
        ('Fire magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Fire,10;'),
        ('Magic damage against Undead and Demon monsters +10%',
         'bonus2 bMagicAddRace,RC_Undead,10; bonus2 bMagicAddRace,RC_Demon,10;'),
        ('Spells have an 8% chance to call down sunlight for 5 seconds: Fire magic damage +20%',
         'autobonus "{ bonus2 bMagicAtkEle,Ele_Fire,20; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_MAGNIFICAT; }";'),
    ], [(6, 7, 14), (2, 60, 120), (21, 6, 9)], exclusive=True),
    Unique(61264, "Jackal Lord's Morning Star", 1513, 40, [], 'Its spikes are filed into teeth.', [
        ('STR +2, ATK +15', 'bonus bStr,2; bonus bBaseAtk,15;'),
        ('Damage against Undead and Demon monsters +15%', 'bonus2 bAddRace,RC_Undead,15; bonus2 bAddRace,RC_Demon,15;'),
        ('Attacks have a 10% chance to Blind the target', 'bonus2 bAddEff,Eff_Blind,1000;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ("Attacks have an 8% chance to bring on the Jackal Lord's fury for 5 seconds: ATK +15% and ASPD +10%",
         'autobonus "{ bonus bAtkRate,15; bonus bAspdRate,10; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_POTION_BERSERK; }";'),
    ], [(3, 7, 14), (18, 15, 30), (24, 6, 12)], exclusive=True),
    Unique(61265, "Guardian's Falchion", 1105, 39, [], 'Sworn to a tomb that no longer has a king in it.', [
        ('STR +1, DEX +1, ATK +10', 'bonus bStr,1; bonus bDex,1; bonus bBaseAtk,10;'),
        ('Damage against Fire monsters +10%', 'bonus2 bAddEle,Ele_Fire,10;'),
        ('Attacks have a 10% chance to cast Magnum Break Lv 5', 'bonus3 bAutoSpell,"SM_MAGNUM",5,100;'),
        ('ATK +13%', 'bonus bAtkRate,13;'),
    ], [(3, 7, 14), (18, 15, 30), (24, 6, 12)], exclusive=True),
    Unique(61266, 'Gravecloth Coat', 2311, 40, [], 'It smells of the grave, and it always will.', [
        ('VIT +2, Max HP +5%', 'bonus bVit,2; bonus bMaxHPrate,5;'),
        ('Damage taken from Poison attacks -15%', 'bonus2 bSubEle,Ele_Poison,15;'),
        ('Restores 1% of Max HP every 10 seconds', 'bonus2 bRegenPercentHP,1,10000;'),
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ('Kills have a 15% chance to feed: restore 5% of Max HP',
         None),
    ], [(5, 7, 14), (1, 300, 600), (20, 30, 45)], kill='if (rand(100) < 15)\n\tpercentheal 5, 0;', exclusive=True),
    # Chittering Canyon (npc/custom/act2.txt): the Shellback Beetles drop the buckler, the Cliff Hornets the muffler,
    # the Canyon Striders the shoes, the Ridge Mantises the katar, the Scythe Matriarch the ring, the Chirring Elder
    # the circlet, and the canyon's boss, the Canyon Chimera, drops the manteau, which Nix also makes.
    Unique(61267, 'Shellback Buckler', 2103, 38, [], 'Knock on it. Something inside knocks back.', [
        ('VIT +2, DEF +2', 'bonus bVit,2; bonus bDef,2;'),
        ('Damage taken from Insect monsters -10%', 'bonus2 bSubRace,RC_Insect,10;'),
        ('Reflects 5% of melee damage back to the attacker', 'bonus bShortWeaponDamageReturn,5;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('Kills have a 10% chance to harden the shell for 5 seconds: DEF +15',
         None),
    ], [(5, 7, 14), (1, 300, 600), (20, 30, 45)],
        kill='if (rand(100) < 10)\n\tbonus_script "{ bonus bDef,15; }", 5, 1|8|1024, 1;', exclusive=True),
    Unique(61268, 'Hornet-Wing Muffler', 2503, 39, [], 'It hums when the wind picks up.', [
        ('AGI +2, FLEE +5', 'bonus bAgi,2; bonus bFlee,5;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('Attacks have a 10% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('Max HP +9%', 'bonus bMaxHPrate,9;'),
        ('Kills have a 10% chance to dart for 5 seconds: ASPD +10% and FLEE +10',
         None),
    ], [(4, 7, 14), (22, 15, 30), (1, 300, 600)],
        kill='if (rand(100) < 10)\n\tbonus_script "{ bonus bAspdRate,10; bonus bFlee,10; }", 5, 1|8|1024, 1;',
        exclusive=True),
    Unique(61269, "Strider's Shoes", 2403, 40, [], 'Worn down at the heel by a thousand miles of canyon.', [
        ('AGI +1, VIT +1, Max HP +300', 'bonus bAgi,1; bonus bVit,1; bonus bMaxHP,300;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('Damage taken from Brute and Insect monsters -10%',
         'bonus2 bSubRace,RC_Brute,10; bonus2 bSubRace,RC_Insect,10;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('Kills have a 10% chance to lengthen your stride for 5 seconds: movement speed +25%',
         None),
    ], [(4, 7, 14), (1, 300, 600), (22, 15, 30)],
        kill='if (rand(100) < 10)\n\tbonus_script "{ bonus bSpeedAddRate,25; }", 5, 1|8|1024, 1;', exclusive=True),
    Unique(61270, 'Mantis Claw', 1250, 41, [], 'It was still twitching when they took it.', [
        ('AGI +2, Critical +3', 'bonus bAgi,2; bonus bCritical,3;'),
        ('Damage against Insect and Plant monsters +10%', 'bonus2 bAddRace,RC_Insect,10; bonus2 bAddRace,RC_Plant,10;'),
        ('Critical damage +10%', 'bonus bCritAtkRate,10;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Attacks have an 8% chance to strike in a flurry for 5 seconds: ASPD +15%',
         'autobonus "{ bonus bAspdRate,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_TWOHANDQUICKEN; }";'),
    ], [(4, 7, 14), (18, 15, 30), (24, 6, 12)], exclusive=True),
    Unique(61271, "Matriarch's Carapace Ring", 2601, 42, [], 'Cut from the plate over her heart.', [
        ('STR +1, DEX +1, Critical +5', 'bonus bStr,1; bonus bDex,1; bonus bCritical,5;'),
        ('Damage against Brute and Insect monsters +10%', 'bonus2 bAddRace,RC_Brute,10; bonus2 bAddRace,RC_Insect,10;'),
        ('Critical damage +10%', 'bonus bCritAtkRate,10;'),
        ('Attacks have an 8% chance to ready the scythes for 5 seconds: Critical +15',
         'autobonus "{ bonus bCritical,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_TWOHANDQUICKEN; }";'),
    ], [(3, 7, 14), (18, 15, 30), (24, 6, 12)], exclusive=True),
    Unique(61272, 'Cricket-Song Circlet', 2232, 41, [], 'Put it on and the canyon goes quiet.', [
        ('INT +1, DEX +1, Max SP +5%', 'bonus bInt,1; bonus bDex,1; bonus bMaxSPrate,5;'),
        ('Cast time -5%', 'bonus bCastrate,-5;'),
        ('Immune to Sleep', 'bonus2 bResEff,Eff_Sleep,10000;'),
        ('Kills have a 15% chance to sing: you and your party nearby recover 3% of Max SP',
         None),
    ], [(6, 7, 14), (2, 60, 120), (21, 6, 9)],
        kill='if (rand(100) < 15) {\n\t.@n = callfunc("F_UniqueAllies", 7, .@ally);\n\tfor (.@i = 0; .@i < .@n; '
             '.@i++)\n\t\tpercentheal 0, 3, .@ally[.@i];\n}', exclusive=True),
    Unique(61273, 'Chimera-Mane Manteau', 2505, 44, [], 'Three beasts, one coat, no agreement.', [
        ('STR +2, Max HP +5%', 'bonus bStr,2; bonus bMaxHPrate,5;'),
        ('Damage taken from Fire attacks -15%', 'bonus2 bSubEle,Ele_Fire,15;'),
        ('When hit, 10% chance to gain ATK +10% for 5 seconds',
         'autobonus2 "{ bonus bAtkRate,10; }",100,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_LOUD; }";'),
    ], [(3, 6, 13), (1, 270, 540), (20, 25, 40)], exclusive=True),
    # Nix makes these two (npc/custom/canyon.txt): the sword for Queen of Blades, the cape from the Elder's Chirr-Horns.
    Unique(61614, "Matriarch's Scythe", 1157, 42, [], 'Nix made the handle. The Matriarch grew the rest.', [
        ('STR +2, ATK +15', 'bonus bStr,2; bonus bBaseAtk,15;'),
        ('Damage against Insect and Brute monsters +10%', 'bonus2 bAddRace,RC_Insect,10; bonus2 bAddRace,RC_Brute,10;'),
        ('ATK +12%', 'bonus bAtkRate,12;'),
        ('Attacks have a 10% chance to spread the scythes for 5 seconds: normal attacks also hit everything next to the '
         'target', 'autobonus "{ bonus bSplashRange,1; }",100,5000,BF_WEAPON,"{ specialeffect2 EF_TWOHANDQUICKEN; }";'),
    ], [(3, 7, 14), (18, 15, 30), (24, 6, 12)], exclusive=True),
    Unique(61615, 'Hushcloth Cape', 2505, 41, [], "The last thing you'll hear is nothing.", [
        ('AGI +2, FLEE +10', 'bonus bAgi,2; bonus bFlee,10;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('When hit, 10% chance to slip out of reach for 3 seconds: Perfect Dodge +30',
         'autobonus2 "{ bonus bFlee2,30; }",100,3000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_WINDHIT; }";'),
        ('You make half the noise in Chittering Canyon', None),
    ], [(4, 7, 14), (1, 300, 600), (22, 15, 30)], exclusive=True),
    # The Burrow (npc/custom/act2.txt): the Burrow Rollers drop the guard, the Hive Drones the hood, the Glowback
    # Beetles the goggles, the Chitin Thieves the damascus, the Hive Soldiers the pike, the Crimson Moth the robe, and
    # the Broodmaw drops the clip. The Hive Regent has its Carapace.
    Unique(61274, 'Rolled-Shell Guard', 2101, 43, [], 'Curl up behind it and wait for the noise to stop.', [
        ('VIT +2, DEF +3', 'bonus bVit,2; bonus bDef,3;'),
        ('Damage taken from Insect monsters -10%', 'bonus2 bSubRace,RC_Insect,10;'),
        ('Damage taken from ranged physical attacks -5%', 'bonus bLongAtkDef,5;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('Kills have a 10% chance to curl up for 5 seconds: damage taken from ranged physical attacks -20%',
         None),
    ], [(5, 7, 14), (1, 300, 600), (20, 30, 45)],
        kill='if (rand(100) < 10)\n\tbonus_script "{ bonus bLongAtkDef,20; }", 5, 1|8|1024, 1;', exclusive=True),
    Unique(61275, 'Drone-Wing Hood', 2501, 43, [], 'The wings still buzz when you run.', [
        ('AGI +2, ASPD +3%', 'bonus bAgi,2; bonus bAspdRate,3;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('HIT +10', 'bonus bHit,10;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('Attacks have an 8% chance to beat its wings for 5 seconds: ASPD +10% and HIT +15',
         'autobonus "{ bonus bAspdRate,10; bonus bHit,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_INCAGILITY; }";'),
    ], [(4, 7, 14), (18, 15, 30), (1, 300, 600)], exclusive=True),
    Unique(61276, 'Glowback Goggles', 2203, 45, [], 'Everything looks a little greener through them.', [
        ('INT +2, DEX +1', 'bonus bInt,2; bonus bDex,1;'),
        ('Immune to Blind', 'bonus2 bResEff,Eff_Blind,10000;'),
        ('Fire magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Fire,10;'),
        ('MATK +8%', 'bonus bMatkRate,8;'),
        ('When hit, 10% chance to flash and blind the attacker',
         'bonus2 bAddEffWhenHit,Eff_Blind,1000;'),
        ('Magic attacks have an 8% chance to glow for 5 seconds: SP cost -25%',
         'autobonus "{ bonus bUseSPrate,-25; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_MAGNIFICAT; }";'),
    ], [(6, 9, 18), (2, 100, 200), (21, 8, 12)], exclusive=True, look=2224),
    Unique(61277, "Thief's Chitin Damascus", 1222, 45, [], 'Light enough to steal, sharp enough to keep.', [
        ('AGI +2, LUK +2', 'bonus bAgi,2; bonus bLuk,2;'),
        ('Damage against Insect and Brute monsters +10%', 'bonus2 bAddRace,RC_Insect,10; bonus2 bAddRace,RC_Brute,10;'),
        ('Attacks have a 10% chance to Blind the target', 'bonus2 bAddEff,Eff_Blind,1000;'),
        ('ATK +20%', 'bonus bAtkRate,20;'),
        ('Attacks have an 8% chance to cast Envenom Lv 5 on the target',
         'bonus3 bAutoSpell,"TF_POISON",5,80;'),
    ], [(4, 9, 18), (18, 22, 44), (24, 8, 16)], exclusive=True),
    Unique(61278, "Hive Soldier's Pike", 1407, 46, [], 'Forged in a furnace no one has found.', [
        ('STR +2, ATK +15', 'bonus bStr,2; bonus bBaseAtk,15;'),
        ('Damage against Earth monsters +10%', 'bonus2 bAddEle,Ele_Earth,10;'),
        ('Attacks have a 10% chance to cast Pierce Lv 5 on the target', 'bonus3 bAutoSpell,"KN_PIERCE",5,100;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
    ], [(3, 9, 18), (18, 22, 44), (24, 8, 16)], exclusive=True),
    Unique(61279, "Crimson Moth's Robe", 2321, 45, [], 'Shake it out and red dust settles on everything.', [
        ('INT +2, MDEF +5', 'bonus bInt,2; bonus bMdef,5;'),
        ('Damage taken from Wind attacks -15%', 'bonus2 bSubEle,Ele_Wind,15;'),
        ('Immune to Sleep', 'bonus2 bResEff,Eff_Sleep,10000;'),
        ('When hit, 10% chance to shed scales that put the attacker to sleep',
         'bonus2 bAddEffWhenHit,Eff_Sleep,1000;'),
        ('Magic attacks have an 8% chance to flutter for 5 seconds: FLEE +20 and cast time -10%',
         'autobonus "{ bonus bFlee,20; bonus bCastrate,-10; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_INCAGILITY; }";'),
    ], [(6, 9, 18), (2, 100, 200), (21, 8, 12)], exclusive=True),
    Unique(61280, 'Broodmaw Fang Clip', 2607, 47, [], 'It was a tooth. It still might be.', [
        ('VIT +2, Max HP +5%', 'bonus bVit,2; bonus bMaxHPrate,5;'),
        ('Damage taken from Poison attacks -15%', 'bonus2 bSubEle,Ele_Poison,15;'),
        ('Attacks have a 10% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Attacks have an 8% chance to drain 3% of their damage as HP',
         'bonus2 bHPDrainRate,80,3;'),
    ], [(5, 8, 16), (1, 495, 990), (20, 35, 55)], exclusive=True),
    # Skitter's reward for Shiny Things (npc/custom/burrow.txt).
    Unique(61616, "Skitter's Lucky Mandible", 2607, 47, [], "It isn't Skitter's own. Skitter was very clear about that.", [
        ('LUK +3, HIT +10', 'bonus bLuk,3; bonus bHit,10;'),
        ('Damage taken from Insect monsters -10%', 'bonus2 bSubRace,RC_Insect,10;'),
        ('Critical +5', 'bonus bCritical,5;'),
        ('Kills have a 10% chance to find something shiny: 100 to 500 zeny', None),
    ], [(7, 9, 18), (4, 9, 18), (18, 22, 44)],
        kill='if (rand(10000) < 10 * .@drop)\n\tZeny += rand(100, 500);', exclusive=True),
    # The Windswept Wastes (npc/custom/act2.txt, wastes.txt): the Gale Hounds drop the collar, the
    # Thornwhip Vines the bow, the Sky Drakes the muffler, Galefang the ring, the Tempest Drake the coat, and
    # the Gale Serpent drops the crown.
    Unique(61281, 'Viperskin Boots', 2403, 41, [], 'They still shed every spring.', [
        ('AGI +2, FLEE +5', 'bonus bAgi,2; bonus bFlee,5;'),
        ('Damage taken from Poison attacks -10%', 'bonus2 bSubEle,Ele_Poison,10;'),
        ('Attacks have a 10% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('Max HP +14%', 'bonus bMaxHPrate,14;'),
        ('When hit, 8% chance to slip away for 5 seconds: FLEE +20',
         'autobonus2 "{ bonus bFlee,20; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_INCAGILITY; }";'),
    ], [(4, 7, 14), (22, 15, 30), (1, 300, 600)], exclusive=True),
    Unique(61282, 'Gale Hound Collar', 2603, 42, [], 'Whoever named it Good Boy never met it.', [
        ('AGI +1, DEX +2', 'bonus bAgi,1; bonus bDex,2;'),
        ('Damage against Brute and Insect monsters +5%', 'bonus2 bAddRace,RC_Brute,5; bonus2 bAddRace,RC_Insect,5;'),
        ('ASPD +3%', 'bonus bAspdRate,3;'),
        ('All stats +1', 'bonus bAllStats,1;'),
        ('Attacks have an 8% chance to run with the gale for 5 seconds: ASPD +10% and movement speed +15%',
         'autobonus "{ bonus bAspdRate,10; bonus bSpeedRate,15; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_INCAGILITY; }";'),
    ], [(7, 7, 14), (18, 15, 30), (24, 6, 12)], exclusive=True),
    Unique(61283, 'Thornwood Bow', 1701, 44, [], 'Strung with a vine that is still growing.', [
        ('DEX +2, ATK +10', 'bonus bDex,2; bonus bBaseAtk,10;'),
        ('Ranged physical damage +5%', 'bonus bLongAtkRate,5;'),
        ('Damage against Wind monsters +10%', 'bonus2 bAddEle,Ele_Wind,10;'),
        ('ATK +12%', 'bonus bAtkRate,12;'),
        ('Attacks have a 10% chance to make the target bleed',
         'bonus2 bAddEff,Eff_Bleeding,1000;'),
        ('Attacks have a 10% chance to cast Arrow Shower Lv 5 on the target',
         'bonus3 bAutoSpell,"AC_SHOWER",5,200;'),
    ], [(7, 7, 14), (166, 7, 14), (24, 6, 12)], exclusive=True),
    Unique(61284, 'Skyscale Muffler', 2503, 45, [], 'It flaps on its own, even when the air is still.', [
        ('AGI +2, FLEE +5', 'bonus bAgi,2; bonus bFlee,5;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('Damage taken from Dragon monsters -10%', 'bonus2 bSubRace,RC_Dragon,10;'),
        ('Max HP +9%', 'bonus bMaxHPrate,9;'),
        ('Kills have a 10% chance to take wing for 5 seconds: FLEE +20 and movement speed +15%',
         None),
    ], [(4, 8, 15), (22, 19, 37), (21, 7, 10)],
        kill='if (rand(100) < 10)\n\tbonus_script "{ bonus bFlee,20; bonus bSpeedAddRate,15; }", 5, 1|8|1024, 1;',
        exclusive=True),
    Unique(61285, 'Galefang Ring', 2601, 44, [], 'Set with a fang that whistles when you swing.', [
        ('STR +2, AGI +2', 'bonus bStr,2; bonus bAgi,2;'),
        ('Damage against Brute and Dragon monsters +10%', 'bonus2 bAddRace,RC_Brute,10; bonus2 bAddRace,RC_Dragon,10;'),
        ('Attacks have a 10% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,1000;'),
        ('All stats +1', 'bonus bAllStats,1;'),
        ('Attacks have an 8% chance to bare its fangs for 5 seconds: ATK +10% and Critical +10',
         'autobonus "{ bonus bAtkRate,10; bonus bCritical,10; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_POTION_BERSERK; }";'),
    ], [(4, 7, 14), (1, 300, 600), (24, 6, 12)], exclusive=True),
    Unique(61286, 'Tempest Scale Coat', 2309, 46, [], 'Every scale hums before a storm.', [
        ('VIT +2, MDEF +3', 'bonus bVit,2; bonus bMdef,3;'),
        ('Damage taken from Wind attacks -15%', 'bonus2 bSubEle,Ele_Wind,15;'),
        ('When hit, 10% chance to cast Lightning Bolt Lv 5 at the attacker',
         'bonus3 bAutoSpellWhenHit,"MG_LIGHTNINGBOLT",5,100;'),
        ('Max HP +13%', 'bonus bMaxHPrate,13;'),
    ], [(5, 9, 18), (1, 550, 1100), (20, 40, 60)], exclusive=True),
    Unique(61287, "Gale Serpent's Crown", 2235, 47, [], 'It coils tighter when the wind picks up.', [
        ('INT +2, DEX +2', 'bonus bInt,2; bonus bDex,2;'),
        ('Wind magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Wind,10;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('Max HP +13%', 'bonus bMaxHPrate,13;'),
        ('Spells have an 8% chance to ride the gale for 5 seconds: Wind magic damage +20%',
         'autobonus "{ bonus2 bMagicAtkEle,Ele_Wind,20; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_ENERGYCOAT; }";'),
    ], [(6, 9, 18), (2, 100, 200), (21, 8, 12)], exclusive=True),
    # Captain Zenna's: the cape for Feathers in the Storm, and the bow from the Gale Serpent's scales (wastes.txt).
    Unique(61617, 'Stormsail Cape', 2505, 46, [], 'The wind has to ask first.', [
        ('AGI +2, FLEE +8', 'bonus bAgi,2; bonus bFlee,8;'),
        ('Damage taken from Wind attacks -15%', 'bonus2 bSubEle,Ele_Wind,15;'),
        ('When hit, 10% chance to catch the wind for 5 seconds: movement speed +25%',
         'autobonus2 "{ bonus bSpeedRate,25; }",100,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_INCAGILITY; }";'),
        ('Gusts on the Windswept Wastes push you 1 cell less', None),
    ], [(4, 9, 18), (22, 22, 44), (21, 8, 12)], exclusive=True),
    Unique(61618, 'Windscale Bow', 1704, 47, [], 'Let go of the string, and it breathes out.', [
        ('AGI +2, ATK +10', 'bonus bAgi,2; bonus bBaseAtk,10;'),
        ('Ranged physical damage +5%', 'bonus bLongAtkRate,5;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ('Double Strafe blows the target 2 cells away', 'bonus2 bAddSkillBlow,"AC_DOUBLE",2;'),
        ('Kills have a 20% chance to put the wind behind your arrows for 5 seconds: ranged physical damage +15% and '
         'movement speed +25%', None),
    ], [(4, 9, 18), (166, 10, 20), (24, 8, 16)],
        kill='if (rand(100) < 20)\n\tbonus_script "{ bonus bLongAtkRate,15; bonus bSpeedRate,25; }", 5, 1|8|1024, 1;',
        exclusive=True),
    # The Mirage Oasis (npc/custom/act2.txt, mirage_oasis.txt): the Shore Crabs drop the buckler, the Mirage
    # Motes the earring, the Date Thieves the hood, the Grand Toad the hide, and the Oasis
    # Leviathan drops the trident.
    Unique(61288, 'Toadskin Sandals', 2401, 45, [], 'They squelch with every step, even in the desert.', [
        ('VIT +2, Max HP +200', 'bonus bVit,2; bonus bMaxHP,200;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('Damage taken from Poison attacks -10%', 'bonus2 bSubEle,Ele_Poison,10;'),
        ('Max HP +14%', 'bonus bMaxHPrate,14;'),
        ('Kills have a 10% chance to cast Decrease AGI Lv 5 on up to 3 monsters nearby',
         None),
    ], [(5, 8, 16), (1, 495, 990), (22, 20, 40)],
        kill='if (rand(100) < 10)\n\tcallfunc "F_UniqueAreaCast", "AL_DECAGI", 5, .@x, .@y, 5, 3, killedgid;',
        exclusive=True),
    Unique(61289, 'Crabshell Buckler', 2103, 46, [], 'It pinches anyone who grabs it by the wrong edge.', [
        ('DEF +2, VIT +1', 'bonus bDef,2; bonus bVit,1;'),
        ('Damage taken from Fish monsters -10%', 'bonus2 bSubRace,RC_Fish,10;'),
        ('Damage taken from ranged physical attacks -5%', 'bonus bLongAtkDef,5;'),
        ('Max HP +9%', 'bonus bMaxHPrate,9;'),
        ('Kills have a 10% chance to raise its claws for 5 seconds: reflect 10% of melee damage taken',
         None),
    ], [(5, 7, 14), (1, 440, 880), (20, 30, 50)],
        kill='if (rand(100) < 10)\n\tbonus_script "{ bonus bShortWeaponDamageReturn,10; }", 5, 1|8|1024, 1;',
        exclusive=True),
    Unique(61290, 'Mirage Earring', 2602, 46, [], 'You keep seeing it in the mirror after you take it off.', [
        ('INT +2, DEX +1', 'bonus bInt,2; bonus bDex,1;'),
        ('Water magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Water,10;'),
        ('Max SP +5%', 'bonus bMaxSPrate,5;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('When hit, 8% chance to become a mirage for 3 seconds: Perfect Dodge +20',
         'autobonus2 "{ bonus bFlee2,20; }",80,3000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_INCAGILITY; }";'),
    ], [(6, 9, 18), (2, 100, 200), (170, 11, 17)], exclusive=True),
    Unique(61291, "Date Thief's Hood", 2501, 47, [], 'It smells of dates, and none of them were paid for.', [
        ('LUK +2, Perfect Dodge +2', 'bonus bLuk,2; bonus bFlee2,2;'),
        ('AGI +2, Critical +3', 'bonus bAgi,2; bonus bCritical,3;'),
        ('Attacks have a 10% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,1000;'),
        ('Max HP +12%', 'bonus bMaxHPrate,12;'),
        ('Kills have a 20% chance to pocket 2 to 4 zeny per level of the monster',
         None),
    ], [(8, 9, 18), (22, 22, 44), (24, 8, 16)],
        kill='if (rand(10000) < 20 * .@drop)\n\tZeny += rand(2, 4) * getmonsterinfo(killedrid, MOB_LV);', exclusive=True),
    Unique(61292, 'Miasma Mask', 2203, 48, [], 'Breathe through it and the swamp smells sweet.', [
        ('INT +1, VIT +1', 'bonus bInt,1; bonus bVit,1;'),
        ('Damage taken from Poison attacks -10%', 'bonus2 bSubEle,Ele_Poison,10;'),
        ('Attacks have a 10% chance to Blind the target', 'bonus2 bAddEff,Eff_Blind,1000;'),
        ('Max HP +23%', 'bonus bMaxHPrate,23;'),
        ('When hit, 10% chance to release miasma that poisons the attacker',
         'bonus2 bAddEffWhenHit,Eff_Poison,1000;'),
        ('Kills have a 10% chance to spread the miasma, casting Envenom Lv 5 on up to 3 monsters nearby',
         None),
    ], [(5, 9, 18), (1, 550, 1100), (21, 8, 12)],
        kill='if (rand(100) < 10)\n\tcallfunc "F_UniqueAreaCast", "TF_POISON", 5, .@x, .@y, 5, 3, killedgid;',
        exclusive=True, look=5005),
    Unique(61293, 'Bullfrog Hide', 2305, 47, [], 'It is wet to the touch, and it always will be.', [
        ('VIT +2, MDEF +3', 'bonus bVit,2; bonus bMdef,3;'),
        ('Damage taken from Water attacks -15%', 'bonus2 bSubEle,Ele_Water,15;'),
        ('Attacks have a 10% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('Max HP +18%', 'bonus bMaxHPrate,18;'),
        ('Kills have a 10% chance to croak, casting Frost Diver Lv 5 on up to 3 monsters nearby',
         None),
    ], [(5, 9, 18), (1, 550, 1100), (21, 8, 12)],
        kill='if (rand(100) < 10)\n\tcallfunc "F_UniqueAreaCast", "MG_FROSTDIVER", 5, .@x, .@y, 5, 3, killedgid;',
        exclusive=True),
    Unique(61294, "Leviathan's Trident", 1460, 49, [], 'It was a fin bone once. The Leviathan wants it back.', [
        ('STR +2, ATK +15', 'bonus bStr,2; bonus bBaseAtk,15;'),
        ('Damage against Fish and Insect monsters +10%', 'bonus2 bAddRace,RC_Fish,10; bonus2 bAddRace,RC_Insect,10;'),
        ('Attacks have a 10% chance to cast Frost Diver Lv 5 on the target',
         'bonus3 bAutoSpell,"MG_FROSTDIVER",5,100;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
    ], [(3, 9, 18), (18, 22, 44), (24, 8, 16)], exclusive=True),
    # Vex Calloway's stake in A Friendly Rivalry, Captain Rourke's for Bait and Patience, and what he makes from the
    # pieces the oasis's bosses drop (mirage_oasis.txt).
    Unique(61619, "Vex's Lucky Compass", 2607, 45, [], 'It has never once pointed north.', [
        ('LUK +3, Perfect Dodge +3', 'bonus bLuk,3; bonus bFlee2,3;'),
        ('Critical +5', 'bonus bCritical,5;'),
        ('Damage against bosses +5%', 'bonus2 bAddClass,Class_Boss,5; bonus2 bMagicAddClass,Class_Boss,5;'),
        ('Kills have a 15% chance to point the way for 8 seconds: movement speed +25% and Critical +15', None),
    ], [(8, 9, 18), (22, 22, 44), (24, 8, 16)],
        kill='if (rand(100) < 15)\n\tbonus_script "{ bonus bSpeedRate,25; bonus bCritical,15; }", 8, 1|8|1024, 1;',
        exclusive=True),
    Unique(61620, "Rourke's Harpoon", 1457, 49, [], 'It was in the Leviathan for thirty years, and neither of them got over it.', [
        ('STR +2, HIT +15', 'bonus bStr,2; bonus bHit,15;'),
        ('Damage against Fish monsters +15%', 'bonus2 bAddRace,RC_Fish,15;'),
        ('Pierce damage +15%', 'bonus2 bSkillAtk,"KN_PIERCE",15;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ('Attacks have a 10% chance to make the target bleed', 'bonus2 bAddEff,Eff_Bleeding,1000;'),
    ], [(3, 9, 18), (18, 22, 44), (24, 8, 16)], exclusive=True),
    Unique(61621, 'Sawtooth Blade', 1126, 50, [], "It doesn't cut so much as chew.", [
        ('STR +2, Critical +5', 'bonus bStr,2; bonus bCritical,5;'),
        ('Attacks have a 10% chance to make the target bleed', 'bonus2 bAddEff,Eff_Bleeding,1000;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ('Attacks have a 10% chance to bite down for 5 seconds: ASPD +15% and Critical +15',
         'autobonus "{ bonus bAspdRate,15; bonus bCritical,15; }",100,5000,BF_WEAPON,"{ specialeffect2 EF_POTION_BERSERK; }";'),
    ], [(3, 9, 18), (18, 22, 44), (24, 8, 16)], exclusive=True),
    Unique(61622, 'Leviathan Shield', 2103, 49, [], 'The lake breaks on it.', [
        ('VIT +2, DEF +2', 'bonus bVit,2; bonus bDef,2;'),
        ('Damage taken from Water attacks -20%', 'bonus2 bSubEle,Ele_Water,20;'),
        ('When hit, 10% chance to break over the attacker like a wave, casting Frost Diver Lv 5',
         'bonus3 bAutoSpellWhenHit,"MG_FROSTDIVER",5,100;'),
    ], [(5, 9, 18), (1, 550, 1100), (20, 30, 50)], exclusive=True),
    Unique(61623, 'Grand Toad Pouch', 2604, 47, [], 'You can fit your whole arm in, and something licks it.', [
        ('VIT +2, weight limit +500', 'bonus bVit,2; bonus bAddMaxWeight,5000;'),
        ('HP recovered from healing items +20%', 'bonus bAddItemHealRate,20;'),
        ('Max HP +4%', 'bonus bMaxHPrate,4;'),
        ('Kills have a 3% chance to find a Large Health Potion in it', None),
    ], [(5, 9, 18), (1, 550, 1100), (22, 22, 44)],
        kill='if (rand(10000) < 3 * .@drop)\n\tgetitem 60012, 1;', exclusive=True),
    # The Bitter Wells (npc/custom/bitter_wells.txt): Deepdrinker drops it, and Yusra makes it from its pearls.
    Unique(61624, "Deepdrinker's Gall", 2604, 48, [], "It drank poison all its life, and grew fond of it.", [
        ('VIT +2, resistance to Poison +50%', 'bonus bVit,2; bonus2 bResEff,Eff_Poison,5000;'),
        ('Damage taken from Poison and Water attacks -10%', 'bonus2 bSubEle,Ele_Poison,10; bonus2 bSubEle,Ele_Water,10;'),
        ('When hit, 10% chance to turn the pain around: recover 3% of your Max HP a second for 5 seconds',
         'autobonus2 "{ bonus2 bRegenPercentHP,3,1000; }",100,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_HEAL2; }";'),
    ], [(5, 9, 18), (1, 550, 1100), (22, 22, 44)], exclusive=True),
    # The Valley of Kings (npc/custom/act2.txt): the Tomb Legionnaires drop the gloves, the Bone Archers the bow, the
    # Obelisk Golems the brooch, the Tomb Chargers of the Kings' Road the shoes, the Tomb Champion the flamberge, the Tomb
    # Hierophant the rod, and Pharaoh's Shade drops the diadem.
    Unique(61295, 'Gravebone Gloves', 2604, 47, [], "Every knuckle in them was someone else's.", [
        ('STR +2, Max HP +150', 'bonus bStr,2; bonus bMaxHP,150;'),
        ('Damage against Undead and Demon monsters +10%', 'bonus2 bAddRace,RC_Undead,10; bonus2 bAddRace,RC_Demon,10;'),
        ('Attacks have a 10% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,1000;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Attacks have an 8% chance to take a grave grip for 5 seconds: ATK +10%',
         'autobonus "{ bonus bAtkRate,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_POTION_BERSERK; }";'),
    ], [(3, 9, 18), (1, 550, 1100), (18, 22, 44)], exclusive=True),
    Unique(61296, 'Bonestring Bow', 1704, 48, [], 'The string was a tendon once. Best not to ask whose.', [
        ('DEX +2, ATK +10', 'bonus bDex,2; bonus bBaseAtk,10;'),
        ('Ranged physical damage +5%', 'bonus bLongAtkRate,5;'),
        ('Damage against Undead and Demon monsters +10%', 'bonus2 bAddRace,RC_Undead,10; bonus2 bAddRace,RC_Demon,10;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ('Attacks have a 10% chance to Curse the target',
         'bonus2 bAddEff,Eff_Curse,1000;'),
        ('Attacks have an 8% chance to take bone-steady aim for 5 seconds: ranged physical damage +15%',
         'autobonus "{ bonus bLongAtkRate,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(7, 9, 18), (166, 10, 20), (24, 8, 16)], exclusive=True),
    Unique(61297, 'Obelisk Brooch', 2605, 49, [], 'Carved with a name nobody can read anymore.', [
        ('VIT +2, DEF +1', 'bonus bVit,2; bonus bDef,1;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('Damage taken from Undead monsters -5%', 'bonus2 bSubRace,RC_Undead,5;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Kills have a 10% chance to cast Stone Curse Lv 5 on up to 3 monsters nearby',
         None),
    ], [(5, 9, 18), (1, 550, 1100), (20, 40, 60)],
        kill='if (rand(100) < 10)\n\tcallfunc "F_UniqueAreaCast", "MG_STONECURSE", 5, .@x, .@y, 5, 3, killedgid;',
        exclusive=True),
    Unique(61298, "Charger's Horseshoes", 2403, 50, [], 'They leave scorch marks on cold stone.', [
        ('AGI +2, Max HP +200', 'bonus bAgi,2; bonus bMaxHP,200;'),
        ('Damage taken from Dark attacks -10%', 'bonus2 bSubEle,Ele_Dark,10;'),
        ('Resistance to Sleep +50%', 'bonus2 bResEff,Eff_Sleep,5000;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('Kills have a 15% chance to break into a charge for 5 seconds: movement speed +25% and FLEE +15',
         None),
    ], [(4, 8, 16), (22, 20, 40), (1, 495, 990)],
        kill='if (rand(100) < 15)\n\tbonus_script "{ bonus bSpeedAddRate,25; bonus bFlee,15; }", 5, 1|8|1024, 1;',
        exclusive=True),
    Unique(61299, "Champion's Flamberge", 1129, 50, [], 'It won a hundred duels and lost only once.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('Damage against Undead and Demon monsters +15%', 'bonus2 bAddRace,RC_Undead,15; bonus2 bAddRace,RC_Demon,15;'),
        ('When hit, 10% chance to Stun the attacker', 'bonus2 bAddEffWhenHit,Eff_Stun,1000;'),
        ('ATK +16%', 'bonus bAtkRate,16;'),
        ('Attacks have an 8% chance to cast Bash Lv 5 on the target',
         'bonus3 bAutoSpell,"SM_BASH",5,80;'),
    ], [(3, 9, 18), (18, 22, 44), (24, 8, 16)], exclusive=True),
    Unique(61300, "Hierophant's Rod", 1601, 51, [], 'Its prayers were answered, just not by anything holy.', [
        ('INT +3, Max SP +100', 'bonus bInt,3; bonus bMaxSP,100;'),
        ('Ghost magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Ghost,10;'),
        ('Magic attacks have a 10% chance to Curse the target', 'bonus3 bAddEff,Eff_Curse,1000,ATF_MAGIC;'),
        ('Magic attacks have an 8% chance to raise MATK by 10% for 5 seconds',
         'autobonus "{ bonus bMatkRate,10; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_ENERGYCOAT; }";'),
    ], [(6, 9, 18), (2, 100, 200), (170, 11, 17)], exclusive=True),
    Unique(61301, "Pharaoh's Diadem", 2234, 52, [], 'The face beneath it is calm. The eyes are not.', [
        ('INT +2, VIT +2', 'bonus bInt,2; bonus bVit,2;'),
        ('Damage taken from Dark attacks -10%', 'bonus2 bSubEle,Ele_Dark,10;'),
        ('Damage taken from Demi-Human and Undead monsters -10%',
         'bonus2 bSubRace,RC_DemiHuman,10; bonus2 bSubRace,RC_Undead,10;'),
        ('Max HP +15%', 'bonus bMaxHPrate,15;'),
        ('When hit, 10% chance to Curse the attacker',
         'bonus2 bAddEffWhenHit,Eff_Curse,1000;'),
        ("Kills have a 10% chance to unleash the tomb's wrath, casting Napalm Beat Lv 5 on up to 3 monsters nearby",
         None),
    ], [(6, 9, 18), (1, 550, 1100), (21, 8, 12)],
        kill='if (rand(100) < 10)\n\tcallfunc "F_UniqueAreaCast", "MG_NAPALMBEAT", 5, .@x, .@y, 5, 3, killedgid;',
        exclusive=True),
    # The Tomb Hierophant's standard is Inspector Farrow's, for Broken Formation (npc/custom/valley_of_kings.txt).
    Unique(61625, "Hierophant's Standard", 2103, 51, [], "It means the same as it always did: don't stand alone.", [
        ('VIT +2, DEF +2', 'bonus bVit,2; bonus bDef,2;'),
        ('Damage taken from Undead monsters -10%', 'bonus2 bSubRace,RC_Undead,10;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('When hit while a party member, pet, homunculus or mercenary is within 2 cells: damage taken -10% for 3 seconds',
         'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(5, 7, 14), (1, 440, 880), (20, 30, 50)],
        event='.@close = callfunc("F_UniqueAllies", 2, .@ally) > 1;\n'
              'getmapxy .@map$, .@x, .@y, BL_PC;\n'
              'setarray .@kind, BL_PET, BL_HOM, BL_MER;\n'
              'for (.@i = 0; .@i < 3; .@i++)\n'
              '\tif (!getmapxy(.@m$, .@ax, .@ay, .@kind[.@i]) && .@m$ == .@map$ && distance(.@x, .@y, .@ax, .@ay) <= 2)\n'
              '\t\t.@close = true;\n'
              'if (.@close)\n\tbonus_script "{ bonus2 bSubRace,RC_All,10; }", 3, 1|8|1024, 1;',
        exclusive=True),
    # The Kings' Road (npc/custom/kings_road.txt): the Last Vizier drops it, and Sabri carves it from his seals.
    Unique(61626, 'The Last Word', 1601, 50, [], 'He gave every order in the kingdom, and none of them was his.', [
        ('INT +2, DEX +2', 'bonus bInt,2; bonus bDex,2;'),
        ('Damage against Undead and Demon monsters +6%',
         'bonus2 bAddRace,RC_Undead,6; bonus2 bMagicAddRace,RC_Undead,6; bonus2 bAddRace,RC_Demon,6; '
         'bonus2 bMagicAddRace,RC_Demon,6;'),
        ('After 2 seconds of attacking from the same spot: ATK and MATK +12% for 3 seconds. Attacking from a different '
         'spot starts the count over',
         'autobonus "{}",1000,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(6, 9, 18), (8, 9, 18), (170, 11, 17)],
        event='getmapxy .@map$, .@x, .@y, BL_PC;\n'
              'if (@lastword$ != .@map$ + .@x + "," + .@y) {\n'
              '\t@lastword$ = .@map$ + .@x + "," + .@y;\n'
              '\t@lastwordat = gettimetick(0);\n'
              '\tend;\n'
              '}\n'
              'if (gettimetick(0) - @lastwordat >= 2000)\n'
              '\tbonus_script "{ bonus bAtkRate,12; bonus bMatkRate,12; }", 3, 1|8|1024, 1;',
        exclusive=True),
    # The Sun King's Descent (npc/custom/act2.txt): the Cinder Scorpions drop the katar, the Furnace Hounds the boots,
    # the Sun Djinns the earring, the Ash Drakes the guard, the Molten Salamander the muffler, and Cinderhorn drops
    # the lance.
    Unique(61302, 'Cinder Stinger', 1254, 49, [], 'The tip still glows when it tastes blood.', [
        ('AGI +2, ATK +10', 'bonus bAgi,2; bonus bBaseAtk,10;'),
        ('Damage against Fire monsters +10%', 'bonus2 bAddEle,Ele_Fire,10;'),
        ('Attacks have a 10% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('ATK +19%', 'bonus bAtkRate,19;'),
        ('Attacks have a 10% chance to cast Fire Bolt Lv 5 on the target',
         'bonus3 bAutoSpell,"MG_FIREBOLT",5,100;'),
    ], [(4, 9, 18), (24, 8, 16), (18, 22, 44)], exclusive=True),
    Unique(61303, 'Hound-Hide Boots', 2405, 50, [], 'Warm on the inside, always, whatever the weather.', [
        ('AGI +2, Max HP +200', 'bonus bAgi,2; bonus bMaxHP,200;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('FLEE +5', 'bonus bFlee,5;'),
        ('Max HP +15%', 'bonus bMaxHPrate,15;'),
        ('Kills have a 15% chance to run hot for 6 seconds: ATK +10%',
         None),
    ], [(4, 8, 16), (22, 20, 40), (1, 495, 990)],
        kill='if (rand(100) < 15)\n\tbonus_script "{ bonus bAtkRate,10; }", 6, 1|8|1024, 1;', exclusive=True),
    Unique(61304, "Djinn's Earring", 2602, 51, [], 'A small voice in it offers three wishes, then laughs.', [
        ('INT +1, Max SP +80', 'bonus bInt,1; bonus bMaxSP,80;'),
        ('Fire magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Fire,10;'),
        ('Magic attacks have a 10% chance to Blind the target', 'bonus3 bAddEff,Eff_Blind,1000,ATF_MAGIC;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Magic attacks have an 8% chance to grant a wish for 5 seconds: cast time -20% and Fire magic damage +10%',
         'autobonus "{ bonus bCastrate,-20; bonus2 bMagicAtkEle,Ele_Fire,10; }",80,5000,BF_MAGIC,"{ specialeffect2 '
         'EF_SUFFRAGIUM; }";'),
    ], [(6, 9, 18), (2, 100, 200), (170, 11, 17)], exclusive=True),
    Unique(61305, 'Ashscale Guard', 2101, 52, [], 'Soot never washes off it, and fire never catches.', [
        ('VIT +2, DEF +2', 'bonus bVit,2; bonus bDef,2;'),
        ('Damage taken from Fire attacks -15%', 'bonus2 bSubEle,Ele_Fire,15;'),
        ('Damage taken from Dragon monsters -10%', 'bonus2 bSubRace,RC_Dragon,10;'),
        ('Max HP +7%', 'bonus bMaxHPrate,7;'),
        ('Kills have a 10% chance to shed ash for 5 seconds: damage taken -15%',
         None),
    ], [(5, 7, 14), (1, 440, 880), (20, 30, 50)],
        kill='if (rand(100) < 10)\n\tbonus_script "{ bonus2 bSubRace,RC_All,15; }", 5, 1|8|1024, 1;', exclusive=True),
    Unique(61306, 'Salamander Muffler', 2503, 53, [], 'It curls around your neck like something alive and pleased.', [
        ('Max HP +5%, MDEF +3', 'bonus bMaxHPrate,5; bonus bMdef,3;'),
        ('Damage taken from Fire attacks -20%', 'bonus2 bSubEle,Ele_Fire,20;'),
        ('When hit, 10% chance to cast Fire Bolt Lv 5 on the attacker',
         'bonus3 bAutoSpellWhenHit,"MG_FIREBOLT",5,100;'),
        ('Max HP +1%', 'bonus bMaxHPrate,1;'),
    ], [(1, 550, 1100), (21, 8, 12), (22, 22, 44)], exclusive=True),
    Unique(61307, 'Wyrmfang Lance', 1410, 54, [], 'Hammered from a fang that was still hot.', [
        ('STR +3, ATK +20', 'bonus bStr,3; bonus bBaseAtk,20;'),
        ('Damage against Dragon and Brute monsters +15%', 'bonus2 bAddRace,RC_Dragon,15; bonus2 bAddRace,RC_Brute,15;'),
        ('Attacks have a 10% chance to cast Fire Bolt Lv 5 on the target', 'bonus3 bAutoSpell,"MG_FIREBOLT",5,100;'),
        ('ATK +12%', 'bonus bAtkRate,12;'),
    ], [(3, 9, 18), (18, 22, 44), (24, 8, 16)], exclusive=True),
    # Bashir's (npc/custom/descent.txt): the gloves are for Tools of the Trade, and he makes the boots.
    Unique(61627, "Robber's Fireproof Gloves", 2604, 49, [], 'Fireproof to the wrist. The rest of the robber was not.', [
        ('DEX +2, Max HP +100', 'bonus bDex,2; bonus bMaxHP,100;'),
        ('Damage taken from Fire attacks -12%', 'bonus2 bSubEle,Ele_Fire,12;'),
        ('ATK +3%, MATK +3%', 'bonus bAtkRate,3; bonus bMatkRate,3;'),
        ('When hit, 10% chance to keep a steady hand for 5 seconds: ATK and MATK +8%',
         'autobonus2 "{ bonus bAtkRate,8; bonus bMatkRate,8; }",100,5000,BF_WEAPON|BF_MAGIC;'),
    ], [(5, 9, 18), (1, 550, 1100), (21, 8, 12)], exclusive=True),
    Unique(61628, 'Lava-Walker Boots', 2405, 53, [], "The soles are the Salamander's. It never needed them.", [
        ('AGI +2, VIT +2', 'bonus bAgi,2; bonus bVit,2;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ("Lava and burning ground don't hurt you in Act 2", None),
        ('Max HP +13%', 'bonus bMaxHPrate,13;'),
        ('When hit, 10% chance to step lightly for 4 seconds: movement speed +25% and FLEE +15',
         'autobonus2 "{ bonus bSpeedAddRate,25; bonus bFlee,15; }",100,4000,BF_WEAPON|BF_MAGIC;'),
    ], [(4, 8, 16), (22, 20, 40), (1, 495, 990)], exclusive=True),
    # The Sun King's Sanctum (npc/custom/act2.txt): the Sun Courtiers drop the ribbon, the Gilded Sentinels the mail,
    # the Royal Mummies the beads, and the Gilded Mimics drop the knuckles. The Sun King keeps its crown.
    Unique(61308, "Courtier's Ribbon", 2208, 54, [], 'Tied in a knot no living hand at court remembers how to undo.', [
        ('INT +2, Max SP +5%', 'bonus bInt,2; bonus bMaxSPrate,5;'),
        ('Fire magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Fire,10;'),
        ('Magic attacks have a 10% chance to put the target to Sleep', 'bonus3 bAddEff,Eff_Sleep,1000,ATF_MAGIC;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('Magic attacks have an 8% chance to charm the court for 5 seconds: cast time -20%',
         'autobonus "{ bonus bCastrate,-20; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_SUFFRAGIUM; }";'),
    ], [(6, 9, 18), (2, 100, 200), (170, 11, 17)], exclusive=True),
    Unique(61309, "Sentinel's Gilded Mail", 2314, 55, [], 'The gold is only leaf. The iron under it is not.', [
        ('VIT +2, DEF +2', 'bonus bVit,2; bonus bDef,2;'),
        ('Damage taken from Demi-Human monsters and players -10%',
         'bonus2 bSubRace,RC_DemiHuman,10; bonus2 bSubRace,RC_Player_Human,10;'),
        ('When hit, 10% chance to Stun the attacker', 'bonus2 bAddEffWhenHit,Eff_Stun,1000;'),
        ('Max HP +18%', 'bonus bMaxHPrate,18;'),
        ('Kills have a 10% chance to stand guard for 5 seconds: DEF +15 and MDEF +10',
         None),
    ], [(5, 9, 18), (1, 550, 1100), (20, 40, 60)],
        kill='if (rand(100) < 10)\n\tbonus_script "{ bonus bDef,15; bonus bMdef,10; }", 5, 1|8|1024, 1;',
        exclusive=True),
    Unique(61310, 'Royal Funeral Beads', 2608, 56, [], 'Counted once for every year of the reign, and once more.', [
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('Damage taken from Undead and Demon monsters -10%',
         'bonus2 bSubRace,RC_Undead,10; bonus2 bSubRace,RC_Demon,10;'),
        ('Immune to Curse', 'bonus2 bResEff,Eff_Curse,10000;'),
        ('All stats +1', 'bonus bAllStats,1;'),
        ('Kills have a 10% chance to free a soul: restore 5% of Max HP and Max SP',
         None),
    ], [(1, 550, 1100), (21, 8, 12), (5, 9, 18)], kill='if (rand(100) < 10)\n\tpercentheal 5, 5;', exclusive=True),
    Unique(61311, 'Snapjaw Knuckles', 1807, 54, [], 'They bite down harder than they hit, and they hit hard.', [
        ('LUK +3, ATK +15', 'bonus bLuk,3; bonus bBaseAtk,15;'),
        ('Critical +8', 'bonus bCritical,8;'),
        ('Damage against Formless and Demon monsters +10%',
         'bonus2 bAddRace,RC_Formless,10; bonus2 bAddRace,RC_Demon,10;'),
        ('ATK +16%', 'bonus bAtkRate,16;'),
        ('Kills have a 1% chance to cough up an Old Blue Box',
         None),
    ], [(8, 9, 18), (24, 8, 16), (17, 40, 80)],
        kill='if (rand(10000) < .@drop)\n\tmakeitem 603, 1, .@map$, .@x, .@y, false, getcharid(0);', exclusive=True),
    # Strangler's Path (npc/custom/act3.txt): the Vine Iguanas drop the boots, the Leafcat Stalkers the stiletto, the
    # Quillbacks the bow, the Canopy Beetles the buckler, the Thornroses the ring, the Mandrake Shriekers the necklace
    # and the Bramble Bears drop the manteau.
    Unique(61312, 'Vinescale Boots', 2405, 60, [], 'Green when you put them on, and greener every week.', [
        ('AGI +2, Max HP +300', 'bonus bAgi,2; bonus bMaxHP,300;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('Damage taken from Brute and Plant monsters -10%',
         'bonus2 bSubRace,RC_Brute,10; bonus2 bSubRace,RC_Plant,10;'),
        ('Max HP +12%', 'bonus bMaxHPrate,12;'),
        ('When hit, 8% chance to grow vines for 5 seconds: DEF +10 and Max HP +10%',
         'autobonus2 "{ bonus bDef,10; bonus bMaxHPrate,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_GUARD; '
         '}";'),
    ], [(4, 12, 24), (22, 30, 60), (1, 900, 1800)], exclusive=True),
    Unique(61313, "Stalker's Stiletto", 1218, 57, [], 'You never hear it coming. Neither did the last owner.', [
        ('AGI +2, ATK +15', 'bonus bAgi,2; bonus bBaseAtk,15;'),
        ('Critical +8', 'bonus bCritical,8;'),
        ('Damage against Brute and Plant monsters +15%', 'bonus2 bAddRace,RC_Brute,15; bonus2 bAddRace,RC_Plant,15;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Attacks have an 8% chance to pounce for 5 seconds: Critical +10 and critical damage +15%',
         'autobonus "{ bonus bCritical,10; bonus bCritAtkRate,15; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_INCAGILITY; }";'),
    ], [(4, 9, 18), (24, 8, 16), (17, 40, 80)], exclusive=True),
    Unique(61314, 'Quillshot Bow', 1709, 58, [], 'Every arrow it looses comes out barbed.', [
        ('DEX +3, ATK +15', 'bonus bDex,3; bonus bBaseAtk,15;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Attacks have a 10% chance to make the target bleed', 'bonus2 bAddEff,Eff_Bleeding,1000;'),
        ('ATK +12%', 'bonus bAtkRate,12;'),
        ('Attacks have a 10% chance to cast Arrow Vulcan Lv 5 on the target',
         'bonus3 bAutoSpell,"CG_ARROWVULCAN",5,200;'),
    ], [(7, 9, 18), (166, 10, 20), (24, 8, 16)], exclusive=True, stats={'Attack': 120}),
    Unique(61315, 'Carapace Buckler', 2103, 60, [], 'Arrows ring off it like rain on a tin roof.', [
        ('VIT +2, DEF +2', 'bonus bVit,2; bonus bDef,2;'),
        ('Damage taken from Insect and Brute monsters -15%',
         'bonus2 bSubRace,RC_Insect,15; bonus2 bSubRace,RC_Brute,15;'),
        ('Damage taken from ranged physical attacks -10%', 'bonus bLongAtkDef,10;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('When hit, 10% chance to cast Endure Lv 5',
         'bonus3 bAutoSpellWhenHit,"SM_ENDURE",5,100;'),
    ], [(5, 12, 24), (1, 900, 1800), (20, 50, 80)], exclusive=True),
    Unique(61316, 'Thornrose Ring', 2612, 60, [], 'It pricks whoever tries to take it off you.', [
        ('DEX +3, LUK +2', 'bonus bDex,3; bonus bLuk,2;'),
        ('Critical +5', 'bonus bCritical,5;'),
        ('Attacks have a 10% chance to make the target bleed', 'bonus2 bAddEff,Eff_Bleeding,1000;'),
        ('Damage against Brute and Plant monsters +10%', 'bonus2 bAddRace,RC_Brute,10; bonus2 bAddRace,RC_Plant,10;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Attacks have an 8% chance to bloom for 5 seconds: critical damage +15% and HIT +15',
         'autobonus "{ bonus bCritAtkRate,15; bonus bHit,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_GLORIA; }";'),
    ], [(7, 12, 24), (8, 12, 24), (1, 900, 1800)], exclusive=True),
    Unique(61317, 'Shrieking Root Necklace', 2603, 59, [], 'Wear it under your collar, or it will wake the camp.', [
        ('INT +2, Max SP +100', 'bonus bInt,2; bonus bMaxSP,100;'),
        ('Earth magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Earth,10;'),
        ('Magic attacks have a 10% chance to Silence the target', 'bonus3 bAddEff,Eff_Silence,1000,ATF_MAGIC;'),
        ('All stats +2', 'bonus bAllStats,2;'),
        ('Magic attacks have an 8% chance to shriek for 5 seconds: Earth magic damage +20%',
         'autobonus "{ bonus2 bMagicAtkEle,Ele_Earth,20; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_LOUD; }";'),
    ], [(6, 9, 18), (2, 100, 200), (170, 11, 17)], exclusive=True),
    Unique(61318, 'Bramblehide Manteau', 2505, 60, [], 'The thorns grew through the hide, and the bear never minded.', [
        ('Max HP +6%, DEF +1', 'bonus bMaxHPrate,6; bonus bDef,1;'),
        ('Damage taken from Neutral attacks -5%', 'bonus2 bSubEle,Ele_Neutral,5;'),
        ('When hit, 10% chance to Stun the attacker', 'bonus2 bAddEffWhenHit,Eff_Stun,1000;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('When hit, 10% chance to make the attacker bleed',
         'bonus2 bAddEffWhenHit,Eff_Bleeding,1000;'),
    ], [(1, 900, 1800), (21, 10, 16), (5, 12, 24)], exclusive=True),
    # Strangler's Path's people and bosses (npc/custom/strangler.txt): Ofa and the hunter's journal give the first two, and
    # Briarhide and the Green Shadow drop the others, which Porter Ambrose makes too.
    Unique(61656, "Ofa's Earplugs", 2262, 57, [], 'Wax, wool, and a little of the root itself. WHAT?', [
        ('VIT +2, INT +2', 'bonus bVit,2; bonus bInt,2;'),
        ('Resistance to Silence +50%', 'bonus2 bResEff,Eff_Silence,5000;'),
        ('Max SP +5%', 'bonus bMaxSPrate,5;'),
        ("A Mandrake Shrieker you wake on Strangler's Path calls nobody", None),
    ], [(1, 900, 1800), (2, 100, 200), (21, 10, 16)], exclusive=True, look=2602, stats={'View': 0}),
    Unique(61657, "Hunter's Recurve", 1714, 57, [], 'He walked quietly, and he read. It was very nearly enough.', [
        ('DEX +3, AGI +2', 'bonus bDex,3; bonus bAgi,2;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Damage against bosses +10%', 'bonus2 bAddClass,Class_Boss,10;'),
        ('ATK +8%', 'bonus bAtkRate,8;'),
        ("Attacks have a 10% chance to read the target's tracks for 5 seconds: Critical +15 and ranged physical damage "
         '+8%',
         'autobonus "{ bonus bCritical,15; bonus bLongAtkRate,8; }",100,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_CONCENTRATION; }";'),
    ], [(7, 9, 18), (166, 10, 20), (24, 8, 16)], exclusive=True, stats={'Attack': 120}),
    Unique(61658, 'Thornhide Mantle', 2505, 61, [], 'Take it off carefully. Take it off somebody else very carefully.', [
        ('Max HP +8%, DEF +2', 'bonus bMaxHPrate,8; bonus bDef,2;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('Reflects 10% of melee damage taken', 'bonus bShortWeaponDamageReturn,10;'),
        ('When hit, 10% chance to shake for 5 seconds: reflect another 30% of melee damage taken',
         'autobonus2 "{ bonus bShortWeaponDamageReturn,30; }",100,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_REFLECTSHIELD; }";'),
    ], [(1, 900, 1800), (21, 10, 16), (5, 12, 24)], exclusive=True),
    Unique(61659, 'Shadowfang Claws', 1252, 62, [], 'They only make a sound on the way out.', [
        ('AGI +3, STR +2', 'bonus bAgi,3; bonus bStr,2;'),
        ('Critical +10', 'bonus bCritical,10;'),
        ('ATK +18%', 'bonus bAtkRate,18;'),
        ('Attacks have a 10% chance to make the target bleed', 'bonus2 bAddEff,Eff_Bleeding,1000;'),
        ('Attacks have an 8% chance to leap for 5 seconds: Critical +15 and critical damage +20%',
         'autobonus "{ bonus bCritical,15; bonus bCritAtkRate,20; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_INCAGILITY; }";'),
    ], [(4, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True),
    # Briarking Hob drops it in the Briarwood (npc/custom/briarwood.txt), and Ranger Linnet makes it.
    Unique(61660, "Briarking's Circlet", 2220, 63, [], 'Heavy is the head. Also, it itches.', [
        ('VIT +3, STR +1', 'bonus bVit,3; bonus bStr,1;'),
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ('Reflects 6% of melee damage taken', 'bonus bShortWeaponDamageReturn,6;'),
        ('When hit, 10% chance to bristle for 5 seconds: heal 1% of Max HP a second and reflect another 15% of melee '
         'damage taken',
         'autobonus2 "{ bonus2 bHPRegenRate,MaxHp/100,1000; bonus bShortWeaponDamageReturn,15; }",100,5000,'
         'BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_HEAL; }";'),
    ], [(1, 900, 1800), (21, 10, 16), (5, 12, 24)], exclusive=True, look=18804),
    # The Rootdeep (npc/custom/act3.txt): the Root Weevils drop the sandals, the Rootborers the fist, the Rot Nymphs
    # the robe, the Lost Diggers the gloves, the Root Gnomes the cap, the Elder Rootworm the trident,
    # and the Grave Collector drops the mask. The Rotheart keeps its bark.
    Unique(61319, 'Weevil-Shell Sandals', 2401, 60, [], 'They click on stone like something with too many legs.', [
        ('VIT +3, Max HP +500', 'bonus bVit,3; bonus bMaxHP,500;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('Damage taken from Insect and Brute monsters -10%',
         'bonus2 bSubRace,RC_Insect,10; bonus2 bSubRace,RC_Brute,10;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('When hit, 8% chance to toughen the carapace for 5 seconds: damage taken from Insect and Brute monsters -15%',
         'autobonus2 "{ bonus2 bSubRace,RC_Insect,15; bonus2 bSubRace,RC_Brute,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ '
         'specialeffect2 EF_GUARD; }";'),
    ], [(5, 12, 24), (22, 30, 60), (1, 900, 1800)], exclusive=True),
    Unique(61320, 'Borer Fist', 1807, 59, [], 'It turns a full circle every time it lands.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('Damage against Earth monsters +15%', 'bonus2 bAddEle,Ele_Earth,15;'),
        ('Critical +5', 'bonus bCritical,5;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ('Attacks have an 8% chance to dig in for 5 seconds: ATK +10% and damage against Earth monsters +20%',
         'autobonus "{ bonus bAtkRate,10; bonus2 bAddEle,Ele_Earth,20; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_TWOHANDQUICKEN; }";'),
    ], [(3, 9, 18), (18, 22, 44), (24, 8, 16)], exclusive=True, stats={'Attack': 130}),
    Unique(61321, "Nymph's Moldering Robe", 2321, 61, [], 'It smells of old flowers, and nobody dares say so.', [
        ('INT +2, Max SP +5%', 'bonus bInt,2; bonus bMaxSPrate,5;'),
        ('Damage taken from Dark attacks -15%', 'bonus2 bSubEle,Ele_Dark,15;'),
        ('Magic attacks have a 10% chance to put the target to Sleep', 'bonus3 bAddEff,Eff_Sleep,1000,ATF_MAGIC;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('When hit, 8% chance to release spores for 5 seconds: MDEF +15 and damage taken from Dark attacks -15%',
         'autobonus2 "{ bonus bMdef,15; bonus2 bSubEle,Ele_Dark,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_GUARD; }";'),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)], exclusive=True),
    Unique(61322, "Digger's Work Gloves", 2604, 62, [], 'Worn through at the fingertips, from the inside.', [
        ('STR +2, VIT +2', 'bonus bStr,2; bonus bVit,2;'),
        ('Damage against Undead and Demon monsters +15%', 'bonus2 bAddRace,RC_Undead,15; bonus2 bAddRace,RC_Demon,15;'),
        ('Damage taken from Undead and Demon monsters -15%',
         'bonus2 bSubRace,RC_Undead,15; bonus2 bSubRace,RC_Demon,15;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Kills have a 5% chance to dig up an Elunium or an Oridecon',
         None),
    ], [(3, 12, 24), (5, 12, 24), (1, 900, 1800)],
        kill='if (rand(10000) < 5 * .@drop)\n\tmakeitem rand(2) ? 985 : 984, 1, .@map$, .@x, .@y, false, getcharid(0);',
        exclusive=True),
    Unique(61323, "Gnome's Pointed Cap", 2211, 62, [], 'The point always leans toward buried things.', [
        ('INT +2, DEX +2', 'bonus bInt,2; bonus bDex,2;'),
        ('Cast time -5%', 'bonus bCastrate,-5;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('Max HP +17%', 'bonus bMaxHPrate,17;'),
        ("Magic attacks have an 8% chance to find a gnome's knack for 5 seconds: DEX +10",
         'autobonus "{ bonus bDex,10; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_GLORIA; }";'),
    ], [(6, 12, 24), (7, 12, 24), (170, 14, 21)], exclusive=True),
    Unique(61324, "Rootworm's Trident", 1460, 63, [], 'Three tines, and something still writhes on each.', [
        ('STR +3, ATK +20', 'bonus bStr,3; bonus bBaseAtk,20;'),
        ('Damage against Plant and Brute monsters +15%', 'bonus2 bAddRace,RC_Plant,15; bonus2 bAddRace,RC_Brute,15;'),
        ('Attacks have a 10% chance to cast Earth Spike Lv 5 on the target',
         'bonus3 bAutoSpell,"WZ_EARTHSPIKE",5,100;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
    ], [(3, 12, 24), (18, 30, 60), (24, 11, 22)], exclusive=True),
    Unique(61325, "Collector's Gas Mask", 5087, 64, [], 'What it filters out, it keeps.', [
        ('VIT +3, MDEF +5', 'bonus bVit,3; bonus bMdef,5;'),
        ('Resistance to Poison and Curse +50%', 'bonus2 bResEff,Eff_Poison,5000; bonus2 bResEff,Eff_Curse,5000;'),
        ('Damage taken from Undead and Demon monsters -15%',
         'bonus2 bSubRace,RC_Undead,15; bonus2 bSubRace,RC_Demon,15;'),
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ('When hit, 10% chance to choke the attacker with fumes, Confusing them',
         'bonus2 bAddEffWhenHit,Eff_Confusion,1000;'),
    ], [(5, 12, 24), (21, 10, 16), (1, 900, 1800)], exclusive=True, look=5005),
    # The Rootdeep's people and bosses (npc/custom/rootdeep.txt): the bosses drop the boots, the clasp and the staff, which
    # Foreman Hadley makes too, and the last three are quest rewards. What the lamp and the charm do is in rootdeep.txt.
    Unique(61661, 'Rootworm Boots', 2401, 63, [], 'They want to go down. You get used to steering.', [
        ('AGI +2, VIT +2', 'bonus bAgi,2; bonus bVit,2;'),
        ('Max HP +7%', 'bonus bMaxHPrate,7;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('Movement speed +5%', 'bonus bSpeedRate,5;'),
        ('When hit, 8% chance to go to ground for 5 seconds: FLEE +25 and damage taken from Earth attacks -15%',
         'autobonus2 "{ bonus bFlee,25; bonus2 bSubEle,Ele_Earth,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_GUARD; }";'),
    ], [(1, 900, 1800), (4, 12, 24), (21, 10, 16)], exclusive=True),
    Unique(61662, "Collector's Clasp", 2605, 64, [], 'It fastens anything to anybody.', [
        ('STR +2, INT +2', 'bonus bStr,2; bonus bInt,2;'),
        ('Damage against Undead and Demi-Human monsters +12%',
         'bonus2 bAddRace,RC_Undead,12; bonus2 bAddRace,RC_DemiHuman,12; bonus2 bMagicAddRace,RC_Undead,12; '
         'bonus2 bMagicAddRace,RC_DemiHuman,12;'),
        ('All stats +2', 'bonus bAllStats,2;'),
        ('Attacks have an 8% chance to take something for yourself for 5 seconds: ATK +8% and MATK +8%',
         'autobonus "{ bonus bAtkRate,8; bonus bMatkRate,8; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_GLORIA; }";'),
    ], [(1, 900, 1800), (3, 12, 24), (6, 12, 24)], exclusive=True),
    Unique(61663, 'Heartwood Staff', 1610, 66, [], 'Hold it to your ear. Now try to stop listening.', [
        ('INT +4, VIT +2', 'bonus bInt,4; bonus bVit,2;'),
        ('MATK +12%', 'bonus bMatkRate,12;'),
        ('Earth and Poison magic damage +15%', 'bonus2 bMagicAtkEle,Ele_Earth,15; bonus2 bMagicAtkEle,Ele_Poison,15;'),
        ('Magic attacks have a 10% chance to catch the heart\'s rhythm for 5 seconds: MATK +12% and cast time -10%',
         'autobonus "{ bonus bMatkRate,12; bonus bCastrate,-10; }",100,5000,BF_MAGIC,"{ specialeffect2 EF_ENERGYCOAT; '
         '}";'),
    ], [(6, 12, 24), (2, 160, 320), (170, 14, 21)], exclusive=True),
    Unique(61664, "Bettany's Survey Lamp", 2607, 58, [], 'Property of Survey. Return to Survey.', [
        ('DEX +3, LUK +2', 'bonus bDex,3; bonus bLuk,2;'),
        ('Resistance to Blind +50%', 'bonus2 bResEff,Eff_Blind,5000;'),
        ('All stats +2', 'bonus bAllStats,2;'),
        ('The holes of Rootborers you kill in the Rootdeep stay open twice as long', None),
    ], [(7, 9, 18), (1, 900, 1800), (8, 9, 18)], exclusive=True),
    Unique(61665, "Hadley's Mining Pick", 1301, 60, [], 'Nine years, one handle, four heads.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('Damage against Earth monsters +20%', 'bonus2 bAddEle,Ele_Earth,20;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ("Attacks have an 8% chance to find the seam for 5 seconds: ignore 25% of monsters' DEF",
         'autobonus "{ bonus2 bIgnoreDefRaceRate,RC_All,25; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_TWOHANDQUICKEN; '
         '}";'),
    ], [(3, 12, 24), (17, 60, 120), (18, 30, 60)], exclusive=True, stats={'Attack': 130}),
    Unique(61666, 'Pulseward Charm', 2603, 64, [], 'It flinches so you don\'t have to.', [
        ('VIT +3, Max HP +5%', 'bonus bVit,3; bonus bMaxHPrate,5;'),
        ('HP recovery from skills and healing items +5%', 'bonus bHealPower2,5; bonus bAddItemHealRate,5;'),
        ('All stats +2', 'bonus bAllStats,2;'),
        ('Damage taken from Plant monsters -10%', 'bonus2 bSubRace,RC_Plant,10;'),
        ("Once a minute, one of the Rotheart's beats in the Rootdeep passes you by", None),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    # What the Deep Jungle's two sides give and make (npc/custom/deep_jungle.txt): quest rewards from Gaffer Gorl and Nulla,
    # what each of them makes for a friend, and what Warboss Grukk and Chief Ironhide drop as well.
    Unique(61667, 'Totem Breaker', 1513, 60, [], 'Somebody put a ribbon on it.', [
        ('STR +2, VIT +2', 'bonus bStr,2; bonus bVit,2;'),
        ('Damage against Formless and Plant monsters +10%',
         'bonus2 bAddRace,RC_Formless,10; bonus2 bAddRace,RC_Plant,10;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ("Hitting a monster that can't move: ATK +20% for 3 seconds", 'autobonus "{}",1000,1,BF_WEAPON,EVENT;'),
    ], [(3, 12, 24), (17, 60, 120), (18, 30, 60)],
        event='if (getunittype(@hittarget) != BL_MOB)\n'
              '\tend;\n'
              'getunitdata @hittarget, .@unit;\n'
              'if (!(.@unit[UMOB_MODE] & MD_CANMOVE))\n'
              '\tbonus_script "{ bonus bAtkRate,20; }", 3, 1|8|1024, 1;',
        exclusive=True),
    Unique(61668, "Grove Warden's Charm", 2607, 60, [], 'A splinter of the first tree they cut. It still has a name.', [
        ('VIT +2, INT +2', 'bonus bVit,2; bonus bInt,2;'),
        ('Damage taken from Earth monsters -15%', 'bonus2 bSubDefEle,Ele_Earth,15;'),
        ('Damage taken from Plant monsters -10%', 'bonus2 bSubRace,RC_Plant,10;'),
        ('Kills heal 2% of Max HP', None),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], kill='percentheal 2, 0;', exclusive=True),
    Unique(61669, "Nulla's Truce Mask", 2203, 62, [], "It's the same face on both sides. That's the joke.", [
        ('AGI +2, DEX +2', 'bonus bAgi,2; bonus bDex,2;'),
        ('ATK +4%, MATK +4%', 'bonus bAtkRate,4; bonus bMatkRate,4;'),
        ('Damage taken from Demi-Human monsters -8%', 'bonus2 bSubRace,RC_DemiHuman,8;'),
        ('When hit, 8% chance to call a truce for 4 seconds: damage taken from monsters -20%',
         'autobonus2 "{ bonus2 bSubClass,Class_Normal,20; bonus2 bSubClass,Class_Boss,20; }",80,4000,'
         'BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_BLESSING; }";'),
    ], [(4, 12, 24), (7, 12, 24), (22, 30, 60)], exclusive=True, look=2291),
    Unique(61670, "Gorl's Cleaver", 1361, 62, [], 'For lumber. He was very clear about that.', [
        ('STR +4', 'bonus bStr,4;'),
        ('Damage against Plant and Brute monsters +15%', 'bonus2 bAddRace,RC_Plant,15; bonus2 bAddRace,RC_Brute,15;'),
        ('ATK +17%', 'bonus bAtkRate,17;'),
        ("Attacks have an 8% chance to put your back into it for 5 seconds: ATK +10% and ignore 20% of monsters' DEF",
         'autobonus "{ bonus bAtkRate,10; bonus2 bIgnoreDefRaceRate,RC_All,20; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_TWOHANDQUICKEN; }";'),
    ], [(3, 12, 24), (17, 60, 120), (18, 30, 60)], exclusive=True),
    Unique(61671, "Grukk's Headsplitter", 1301, 62, [], 'Three axes, one handle. Gorl says this one will hold.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('Damage against Demi-Human monsters +15%', 'bonus2 bAddRace,RC_DemiHuman,15;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Attacks have an 8% chance to spin you like a millstone for 5 seconds: ATK +8%, and attacks hit everything '
         'within 1 cell of the target',
         'autobonus "{ bonus bAtkRate,8; bonus bSplashRange,1; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SPINEDBODY; '
         '}";'),
    ], [(3, 12, 24), (5, 12, 24), (24, 11, 22)], exclusive=True, stats={'Attack': 130}),
    Unique(61672, "Ironhide's Crest", 2220, 63, [], "He'll make another. He likes making them.", [
        ('STR +2, INT +2', 'bonus bStr,2; bonus bInt,2;'),
        ('ATK +5%, MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('Max HP +4%', 'bonus bMaxHPrate,4;'),
        ('When hit, 10% chance to take up the war chant for 5 seconds: heal 1% of Max HP a second, ATK +5% and MATK +5%',
         'autobonus2 "{ bonus2 bHPRegenRate,MaxHp/100,1000; bonus bAtkRate,5; bonus bMatkRate,5; }",100,5000,'
         'BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_LOUD; }";'),
    ], [(1, 900, 1800), (3, 12, 24), (6, 12, 24)], exclusive=True, look=18660),
    # The cloak is Squire Dalla's thanks for Leave the Eggs in the Spider Grotto (npc/custom/grotto.txt). Venomhide drops the
    # greaves and the Grandweaver the bow, and Eskil makes both.
    Unique(61678, "Dalla's Silk Cloak", 2503, 62, [], 'She scraped it off her boots. She is very sorry about the smell.', [
        ('AGI +3, INT +2', 'bonus bAgi,3; bonus bInt,2;'),
        ('FLEE +10, SP recovery +10%', 'bonus bFlee,10; bonus bSPrecovRate,10;'),
        ('Movement speed +8%, except for 5 seconds after something hits you',
         'bonus bSpeedAddRate,8; autobonus2 "{ bonus bSpeedAddRate,-8; }",1000,5000,BF_WEAPON|BF_MAGIC;'),
    ], [(4, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61679, 'Nestbane Greaves', 2405, 62, [], 'Eleven days in a wall, and this is what he thought about.', [
        ('VIT +2, STR +2', 'bonus bVit,2; bonus bStr,2;'),
        ('Damage against Insect monsters +8%', 'bonus2 bAddRace,RC_Insect,8; bonus2 bMagicAddRace,RC_Insect,8;'),
        ('Damage taken from Insect monsters -8%', 'bonus2 bSubRace,RC_Insect,8;'),
        ('Max HP +4%', 'bonus bMaxHPrate,4;'),
        ('Killing an Insect monster restores 2% of Max HP', None),
    ], [(1, 900, 1800), (5, 12, 24), (3, 12, 24)],
        kill='if (getmonsterinfo(killedrid, MOB_RACE) == RC_Insect)\n\tpercentheal 2, 0;', exclusive=True),
    Unique(61680, "Grandweaver's Bow", 1714, 66, [], 'The string is hers. It still pulls toward home.', [
        ('DEX +4', 'bonus bDex,4;'),
        ('Long-range damage +14%', 'bonus bLongAtkRate,14;'),
        ('Damage against Insect and Brute monsters +8%', 'bonus2 bAddRace,RC_Insect,8; bonus2 bAddRace,RC_Brute,8;'),
        ('Every fifth hit holds the target in place for 1 second', 'autobonus "{}",1000,1,BF_WEAPON,EVENT;'),
    ], [(6, 12, 24), (17, 60, 120), (18, 30, 60)],
        event='if (getunittype(@hittarget) != BL_MOB)\n'
              '\tend;\n'
              'if (++@weavershots < 5)\n'
              '\tend;\n'
              '@weavershots = 0;\n'
              'sc_start SC_STOP, 1000, 1, 10000, SCSTART_NONE, @hittarget;', exclusive=True),
    # The garland is Willa's thanks for The Dryad's Grove in the Overgrown Ruins (npc/custom/ruins.txt), and the seal is
    # Sister Ione's for Statues That Breathe. The Mossbound Idol drops the mantle, which Sister Ione also makes, and Raider
    # Captain Sella the bearing, which Corin also makes.
    Unique(61681, "Willa's Garland", 5303, 63, [], "It's still growing. Don't stand in the dirt.", [
        ('INT +3, DEX +2', 'bonus bInt,3; bonus bDex,2;'),
        ('Max SP +8%', 'bonus bMaxSPrate,8;'),
        ('When hit, 10% chance to put the attacker to Sleep', 'bonus2 bAddEffWhenHit,Eff_Sleep,1000;'),
    ], [(6, 12, 24), (4, 12, 24), (22, 30, 60)], exclusive=True),
    Unique(61682, "Temple Guardian's Seal", 2621, 63, [], 'It means that one of them is always looking out for you.', [
        ('VIT +3, DEF +4', 'bonus bVit,3; bonus bDef,4;'),
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ('When you are hit, a stone guardian steps in for 10 seconds and absorbs physical damage: up to 10 hits or 30% of '
         'your Max HP, whichever comes first. At most once every 60 seconds', 'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], [(1, 900, 1800), (5, 12, 24), (21, 10, 16)],
        event='if (gettimetick(2) < @guardianready || getstatus(SC_KYRIE))\n'
              '\tend;\n'
              '@guardianready = gettimetick(2) + 60;\n'
              'sc_start SC_KYRIE, 10000, 10;\n'
              'specialeffect2 EF_STONECURSE;', exclusive=True),
    Unique(61683, 'Templeborn Mantle', 2505, 66, [], 'The first new one in twenty years. Stand up straight.', [
        ('VIT +3, INT +3', 'bonus bVit,3; bonus bInt,3;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('Damage taken from Earth and Water attacks -10%', 'bonus2 bSubEle,Ele_Earth,10; bonus2 bSubEle,Ele_Water,10;'),
        ('When hit, 8% chance to turn to stone inside: DEF and MDEF +25% for 6 seconds',
         'autobonus2 "{ bonus bDefRate,25; bonus bMdefRate,25; }",80,6000,BF_WEAPON|BF_MAGIC;'),
    ], [(1, 900, 1800), (5, 12, 24), (21, 10, 16)], exclusive=True),
    Unique(61684, "Sella's Bearing", 2607, 64, [], "It doesn't point north.", [
        ('AGI +3, DEX +3', 'bonus bAgi,3; bonus bDex,3;'),
        ('Damage against Demihuman monsters +8%', 'bonus2 bAddRace,RC_DemiHuman,8; bonus2 bMagicAddRace,RC_DemiHuman,8;'),
        ('Killing a Demihuman monster turns the needle to the next one: Critical +25 and movement speed +15% for 5 seconds',
         None),
    ], [(4, 12, 24), (6, 12, 24), (17, 60, 120)],
        kill='if (getmonsterinfo(killedrid, MOB_RACE) == RC_DemiHuman)\n'
             '\tbonus_script "{ bonus bCritical,25; bonus bSpeedAddRate,15; }", 5, 1|8|1024, 1;', exclusive=True),
    # The coat is Harbormaster Oyelaran's, for Harbor Tokens (npc/custom/wreckers_coast.txt), and the gloves are Shell-picker
    # Nan's thanks for What the Tide Leaves. The Lampwing drops the hook, which Nan also makes, and the Keel Widow the staff,
    # which Oyelaran also makes.
    Unique(61687, 'Harbor Watch Coat', 2309, 63, [], 'Smells of tar, tobacco and forty years of the same view.', [
        ('VIT +3, AGI +2', 'bonus bVit,3; bonus bAgi,2;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('Damage taken from Water and Wind attacks -10%', 'bonus2 bSubEle,Ele_Water,10; bonus2 bSubEle,Ele_Wind,10;'),
        ("Nothing on the Wreckers' Coast can pull you toward it", None),
    ], [(1, 900, 1800), (5, 12, 24), (21, 10, 16)], exclusive=True),
    Unique(61688, "Tidepicker's Gloves", 2604, 62, [], 'Two pairs of gloves, and only the one set of hands.', [
        ('VIT +2, DEX +2', 'bonus bVit,2; bonus bDex,2;'),
        ('Damage against Fish monsters +8%', 'bonus2 bAddRace,RC_Fish,8; bonus2 bMagicAddRace,RC_Fish,8;'),
        ('Damage taken from Fish monsters -10%', 'bonus2 bSubRace,RC_Fish,10;'),
        ('Killing a Fish monster restores 2% of Max HP and 1% of Max SP', None),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)],
        kill='if (getmonsterinfo(killedrid, MOB_RACE) == RC_Fish)\n\tpercentheal 2, 1;', exclusive=True),
    Unique(61689, "Wrecker's Hook", 1219, 66, [], 'They want it back.', [
        ('STR +2, AGI +3', 'bonus bStr,2; bonus bAgi,3;'),
        ('Damage against Demi-Human and Fish monsters +10%',
         'bonus2 bAddRace,RC_DemiHuman,10; bonus2 bAddRace,RC_Fish,10;'),
        ('ATK +12%', 'bonus bAtkRate,12;'),
        ('Attacks have an 8% chance to swing the rope for 5 seconds: ATK +8%, Critical +20 and attack speed +10%',
         'autobonus "{ bonus bAtkRate,8; bonus bCritical,20; bonus bAspdRate,10; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_TWOHANDQUICKEN; }";'),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True),
    Unique(61690, 'Keelsong', 1610, 67, [], 'You would have to like the way it sings.', [
        ('INT +5', 'bonus bInt,5;'),
        ('MATK +12%', 'bonus bMatkRate,12;'),
        ('Water and Wind magic damage +15%', 'bonus2 bMagicAtkEle,Ele_Water,15; bonus2 bMagicAtkEle,Ele_Wind,15;'),
        ('Magic attacks have a 10% chance to raise the song for 5 seconds: Water and Wind magic damage +15% and cast time '
         '-10%', 'autobonus "{ bonus2 bMagicAtkEle,Ele_Water,15; bonus2 bMagicAtkEle,Ele_Wind,15; bonus bCastrate,-10; }",'
         '100,5000,BF_MAGIC,"{ specialeffect2 EF_ENERGYCOAT; }";'),
    ], [(6, 12, 24), (2, 160, 320), (170, 14, 21)], exclusive=True),
    # The shell is Pilgrim Teodor's thanks for The Road Home on the Drowned Isle (npc/custom/drowned_isle.txt). The
    # Hymnbreaker drops the mace, and Sister Maren makes it.
    Unique(61695, "Pilgrim's Shell", 2608, 66, [], 'Hold it to your ear. That humming is them.', [
        ('INT +3, VIT +2', 'bonus bInt,3; bonus bVit,2;'),
        ('Max HP +4%, Max SP +4%', 'bonus bMaxHPrate,4; bonus bMaxSPrate,4;'),
        ('Damage taken from Undead monsters -6%', 'bonus2 bSubRace,RC_Undead,6;'),
        ("Tyrant's Hounds, Smuggler Lookouts, Drowned Abbesses and Coven Witches can't call others after you", None),
    ], [(1, 900, 1800), (6, 12, 24), (22, 30, 60)], exclusive=True),
    Unique(61696, 'Hymnbreaker', 1522, 68, [], 'It hits the same note every time.', [
        ('STR +4, INT +3', 'bonus bStr,4; bonus bInt,3;'),
        ('ATK +10%, MATK +8%', 'bonus bAtkRate,10; bonus bMatkRate,8;'),
        ('Damage against Undead monsters +12%', 'bonus2 bAddRace,RC_Undead,12; bonus2 bMagicAddRace,RC_Undead,12;'),
        ('Attacks have an 8% chance to break the hymn around you: Napalm Vulcan, level 5',
         'bonus3 bAutoSpell,"HW_NAPALMVULCAN",5,80;'),
    ], [(3, 12, 24), (17, 60, 120), (6, 12, 24)], exclusive=True),
    # Old Marit's thanks for Ring Them Again in the Drowned Temple (npc/custom/drowned_temple.txt)
    Unique(61697, "Marit's Handbell", 2101, 67, [], 'Sixty-one years, and never late.', [
        ('INT +3, VIT +3', 'bonus bInt,3; bonus bVit,3;'),
        ('ATK +5%, MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('Damage taken from Undead monsters -8%', 'bonus2 bSubRace,RC_Undead,8;'),
        ('Clear Notes in the Drowned Temple last twice as long', None),
    ], [(1, 900, 1800), (6, 12, 24), (22, 30, 60)], exclusive=True),
    # Sister Maren's thanks for Above the Tide in the Tyrant's Throne (npc/custom/tyrants_throne.txt)
    Unique(61698, 'Tidewalker Boots', 2405, 69, [], 'Made for a priest who never wore them.', [
        ('AGI +3, VIT +3', 'bonus bAgi,3; bonus bVit,3;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ("Floods, tides and an elite's seawater don't slow you in Act 3", None),
    ], [(1, 900, 1800), (6, 12, 24), (22, 30, 60)], exclusive=True),
    # The Wreckmonger drops the sword in the Shipgraveyard (npc/custom/shipgraveyard.txt), and Skipper Nance makes it. The
    # lifeline is her thanks for What She Carried.
    Unique(61693, 'The Haggler', 1119, 67, [], 'It never pays the asking price.', [
        ('STR +3, LUK +4', 'bonus bStr,3; bonus bLuk,4;'),
        ('ATK +10%', 'bonus bAtkRate,10;'),
        ('Damage against Undead monsters +10%', 'bonus2 bAddRace,RC_Undead,10;'),
        ('Attacks have an 8% chance to drive a hard bargain for 5 seconds: ATK +10%, Critical +15 and attack speed +10%',
         'autobonus "{ bonus bAtkRate,10; bonus bCritical,15; bonus bAspdRate,10; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_COIN; }";'),
    ], [(3, 12, 24), (24, 11, 22), (243, 100, 200)], exclusive=True),
    Unique(61694, "Nance's Lifeline", 2621, 65, [], 'It only had to hold once.', [
        ('VIT +3, DEX +1', 'bonus bVit,3; bonus bDex,1;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('Damage taken from Water attacks -8%', 'bonus2 bSubEle,Ele_Water,8;'),
        ('Once a day, you keep what you took when a ship goes down with you in the Shipgraveyard', None),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    # The sash is Brannock's thanks for Powder Monkey in Smugglers' Cove (npc/custom/cove.txt), and Quartermaster Rusk drops
    # it. Captain Saltbones drops the tricorn, which Jory also makes.
    Unique(61691, "Smuggler's Sash", 2503, 65, [], 'Six layers of wool, soaked in something you should not ask about.', [
        ('VIT +2, AGI +2', 'bonus bVit,2; bonus bAgi,2;'),
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ('Damage taken from Fire attacks -12%', 'bonus2 bSubEle,Ele_Fire,12;'),
        ("Blasts in Smugglers' Cove hurt you 30% less", None),
    ], [(1, 900, 1800), (5, 12, 24), (21, 10, 16)], exclusive=True),
    Unique(61692, "Saltbones' Tricorn", 5019, 68, [], 'It has been to the bottom more often than most ships.', [
        ('STR +3, VIT +2', 'bonus bStr,3; bonus bVit,2;'),
        ('ATK +8%', 'bonus bAtkRate,8;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('Attacks have an 8% chance to run out the guns for 5 seconds: ATK +12% and Critical +15',
         'autobonus "{ bonus bAtkRate,12; bonus bCritical,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_LOUD; }";'),
    ], [(3, 12, 24), (18, 30, 60), (24, 11, 22)], exclusive=True),
    # The Late Librarian drops the lantern in the Sunken Archive (npc/custom/archive.txt), and Thessaly makes it. The psalm is
    # her thanks for Lost Psalms.
    Unique(61685, "Librarian's Lantern", 2109, 66, [], 'It only shines on what you were about to say.', [
        ('INT +4, MDEF +4', 'bonus bInt,4; bonus bMdef,4;'),
        ('MATK +8%', 'bonus bMatkRate,8;'),
        ('Cast time -5%', 'bonus bCastrate,-5;'),
        ('You find words in the Sunken Archive 50% more often', None),
    ], [(6, 12, 24), (2, 160, 320), (22, 30, 60)], exclusive=True),
    Unique(61686, 'Psalm of Still Water', 2626, 64, [], 'Still is the sea at the turn of the night.', [
        ('INT +3, VIT +2', 'bonus bInt,3; bonus bVit,2;'),
        ('Healing done +5%', 'bonus bHealPower,5;'),
        ('Resistance to Silence +50%', 'bonus2 bResEff,Eff_Silence,5000;'),
        ('When hit, 8% chance to cast Heal Lv 5 on yourself', 'bonus3 bAutoSpellWhenHit,"AL_HEAL",5,80;'),
    ], [(6, 12, 24), (1, 900, 1800), (22, 30, 60)], exclusive=True),
    # The Cocooned Knight drops the sword in the Webwood (npc/custom/webwood.txt), and Squire Dalla makes it. Corso sews the
    # shawl, and the torch is Dalla's thanks for Burn It All.
    Unique(61675, "Aldric's Oath", 1129, 66, [], 'Never turn your back on a crowd. Never turn your back at all.', [
        ('STR +3, VIT +3', 'bonus bStr,3; bonus bVit,3;'),
        ('ATK +12%', 'bonus bAtkRate,12;'),
        ('Damage taken from monsters -5%', 'bonus2 bSubClass,Class_Normal,5; bonus2 bSubClass,Class_Boss,5;'),
        ('Physical hits on a monster: ATK +3% for 3 seconds for each monster within 4 cells of you, up to +18%',
         'autobonus "{}",1000,1,BF_WEAPON,EVENT;'),
    ], [(3, 12, 24), (17, 60, 120), (5, 12, 24)],
        event='if (getunittype(@hittarget) != BL_MOB)\n'
              '\tend;\n'
              'getmapxy .@map$, .@x, .@y, BL_PC;\n'
              '.@was = @oathcrowd;\n'
              '@oathcrowd = min(18, 3 * callfunc("F_UniqueFoes", .@x, .@y, 4, 6, 0, .@gid));\n'
              'bonus_script "{ bonus bAtkRate,@oathcrowd; }", 3, 1|8|1024, 1;\n'
              'if (@oathcrowd != .@was)\n'
              '\trecalculatestat;\t// the same script again doesn\'t',
        exclusive=True, stats={'Attack': 140}),
    Unique(61676, 'Silkwarden Shawl', 2503, 62, [], 'It was spun for somebody else. Several somebodies.', [
        ('AGI +2, VIT +2', 'bonus bAgi,2; bonus bVit,2;'),
        ('Max HP +7%', 'bonus bMaxHPrate,7;'),
        ('Damage taken from Poison attacks -15%', 'bonus2 bSubEle,Ele_Poison,15;'),
        ("The Webwood's webs don't slow you", None),
    ], [(1, 900, 1800), (5, 12, 24), (21, 10, 16)], exclusive=True),
    Unique(61677, "Aldric's Torch", 2607, 62, [], 'For luck. Not to be lit by squires.', [
        ('STR +2, INT +2', 'bonus bStr,2; bonus bInt,2;'),
        ('ATK +4%, Fire magic damage +10%', 'bonus bAtkRate,4; bonus2 bMagicAtkEle,Ele_Fire,10;'),
        ('Physical attacks have an 8% chance to cast Fire Bolt level 5', 'bonus3 bAutoSpell,"MG_FIREBOLT",5,80;'),
        ("Your hits burn the Webwood's webs, as Fire does", 'autobonus "{}",1000,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(3, 12, 24), (6, 12, 24), (1, 900, 1800)], event='callfunc "F_AldricsTorch";', exclusive=True),
    # The Mire Hag drops the staff in the Sinkmire (npc/custom/sinkmire.txt), and Benno makes it. The boots are his thanks for
    # What the Mud Took.
    Unique(61673, 'Mirestaff', 1610, 67, [], 'Stir it into anything. Then don\'t drink it.', [
        ('INT +4, DEX +2', 'bonus bInt,4; bonus bDex,2;'),
        ('MATK +12%', 'bonus bMatkRate,12;'),
        ('Poison and Water magic damage +15%', 'bonus2 bMagicAtkEle,Ele_Poison,15; bonus2 bMagicAtkEle,Ele_Water,15;'),
        ("Magic hits on a monster that can't move: MATK +20% for 3 seconds", 'autobonus "{}",1000,1,BF_MAGIC,EVENT;'),
    ], [(6, 12, 24), (2, 160, 320), (170, 14, 21)],
        event='if (getunittype(@hittarget) != BL_MOB)\n'
              '\tend;\n'
              'getunitdata @hittarget, .@unit;\n'
              'if (!(.@unit[UMOB_MODE] & MD_CANMOVE))\n'
              '\tbonus_script "{ bonus bMatkRate,20; }", 3, 1|8|1024, 1;',
        exclusive=True),
    Unique(61674, 'Mudstompers', 2401, 62, [], 'Flat as plates, and nearly as elegant.', [
        ('VIT +2, DEX +2', 'bonus bVit,2; bonus bDex,2;'),
        ('Max HP +7%', 'bonus bMaxHPrate,7;'),
        ('Damage taken from Water and Poison attacks -8%', 'bonus2 bSubEle,Ele_Water,8; bonus2 bSubEle,Ele_Poison,8;'),
        ('Movement speed +5%', 'bonus bSpeedRate,5;'),
        ('The mud of the Sinkmire takes twice as long to slow you down', None),
    ], [(1, 900, 1800), (5, 12, 24), (21, 10, 16)], exclusive=True),
    # The Deep Jungle (npc/custom/act3.txt): the Ironhide Warriors drop the axe, the Ironhide Hunters the crossbow, the
    # Canopy Apes the belt, the Jungle Vipers the gladius, the Vine Orcs the morning star, and the War Totems
    # the war paint. Chief Ironhide keeps his mask. The Mudback Bears drop the coat in the Sinkmire.
    Unique(61326, 'Ironhide War Axe', 1361, 61, [], 'Notched once for every raid, and there is no room left.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('Damage against Demi-Human monsters, Brute monsters and players +10%',
         'bonus2 bAddRace,RC_DemiHuman,10; bonus2 bAddRace,RC_Brute,10; bonus2 bAddRace,RC_Player_Human,10;'),
        ('HIT +10', 'bonus bHit,10;'),
        ('ATK +18%', 'bonus bAtkRate,18;'),
        ("Attacks have an 8% chance to split armor for 5 seconds: ignore 25% of monsters' DEF",
         'autobonus "{ bonus2 bIgnoreDefRaceRate,RC_All,25; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_TWOHANDQUICKEN; '
         '}";'),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True),
    Unique(61327, 'Ironhide Hunting Crossbow', 1711, 60, [], 'Strung with vine, and it has never once snapped.', [
        ('DEX +3, AGI +1', 'bonus bDex,3; bonus bAgi,1;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Damage against Brute and Demi-Human monsters +10%',
         'bonus2 bAddRace,RC_Brute,10; bonus2 bAddRace,RC_DemiHuman,10;'),
        ('ATK +17%', 'bonus bAtkRate,17;'),
        ('Attacks have an 8% chance to call the hunt for 5 seconds: ATK +10% and movement speed +15%',
         'autobonus "{ bonus bAtkRate,10; bonus bSpeedAddRate,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; '
         '}";'),
    ], [(7, 12, 24), (18, 30, 60), (24, 11, 22)], exclusive=True, stats={'Attack': 125}),
    Unique(61328, 'Ape-Tail Belt', 2627, 60, [], 'It still curls around things when nobody is looking.', [
        ('AGI +3, FLEE +10', 'bonus bAgi,3; bonus bFlee,10;'),
        ('Critical +5', 'bonus bCritical,5;'),
        ('Damage against Brute and Demi-Human monsters +10%',
         'bonus2 bAddRace,RC_Brute,10; bonus2 bAddRace,RC_DemiHuman,10;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Attacks have an 8% chance to swing by the tail for 5 seconds: Perfect Dodge +10 and ASPD +10%',
         'autobonus "{ bonus bFlee2,10; bonus bAspdRate,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_INCAGILITY; }";'),
    ], [(4, 12, 24), (22, 30, 60), (24, 11, 22)], exclusive=True),
    Unique(61329, 'Viperfang Gladius', 1219, 60, [], 'The blade sweats when it is drawn.', [
        ('AGI +3, DEX +3', 'bonus bAgi,3; bonus bDex,3;'),
        ('Attacks have a 10% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('Damage against Brute and Demi-Human monsters +15%',
         'bonus2 bAddRace,RC_Brute,15; bonus2 bAddRace,RC_DemiHuman,15;'),
        ('ATK +18%', 'bonus bAtkRate,18;'),
        ('Attacks have an 8% chance to strike again and again for 5 seconds: ASPD +10% and a 30% chance to Poison the '
         'target',
         'autobonus "{ bonus2 bAddEff,Eff_Poison,3000; bonus bAspdRate,10; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_INCAGILITY; }";'),
    ], [(4, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True),
    Unique(61330, 'Vinebound Morning Star', 1513, 61, [], 'The vines grew into the iron, and they are still growing.', [
        ('STR +2, VIT +2', 'bonus bStr,2; bonus bVit,2;'),
        ('Damage against Earth monsters +10%', 'bonus2 bAddEle,Ele_Earth,10;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('ATK +18%', 'bonus bAtkRate,18;'),
        ('Attacks have a 10% chance to cast Lex Aeterna on the target',
         'bonus3 bAutoSpell,"PR_LEXAETERNA",1,100;'),
    ], [(3, 12, 24), (5, 12, 24), (17, 60, 120)], exclusive=True, stats={'Attack': 130}),
    Unique(61331, 'Mudback Hide Coat', 2310, 62, [], 'Wash it as often as you like. The mud stays.', [
        ('VIT +3, Max HP +6%', 'bonus bVit,3; bonus bMaxHPrate,6;'),
        ('Damage taken from Brute and Demi-Human monsters -10%',
         'bonus2 bSubRace,RC_Brute,10; bonus2 bSubRace,RC_DemiHuman,10;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('Max HP +16%', 'bonus bMaxHPrate,16;'),
        ('When hit, 8% chance to cast Quagmire Lv 5 at the attacker',
         'bonus3 bAutoSpellWhenHit,"WZ_QUAGMIRE",5,80;'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61332, 'Totem War Paint', 5040, 63, [], 'Three stripes for war. Nobody remembers what the fourth was for.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Attacks have a 10% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,1000;'),
        ('Damage against Demi-Human monsters, Brute monsters and players +15%',
         'bonus2 bAddRace,RC_DemiHuman,15; bonus2 bAddRace,RC_Brute,15; bonus2 bAddRace,RC_Player_Human,15;'),
        ('Attacks have an 8% chance to start a war dance for 5 seconds: all stats +5',
         'autobonus "{ bonus bAllStats,5; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_LOUD; }";'),
    ], [(3, 12, 24), (17, 60, 120), (18, 30, 60)], exclusive=True),
    # The Webwood (npc/custom/act3.txt): the Silk Moths drop the cap, the Blood Gnats the dagger, the Webwood
    # Weavers the muffler, the Webwood Centipedes the katar, the Webbed Treants the guard, the Lichenback Tortoises
    # the mail, and the Silk Matriarchs drop the bow.
    Unique(61333, 'Silkmoth Cap', 2220, 61, [], 'It sheds a little dust every time you nod off.', [
        ('INT +3, MDEF +3', 'bonus bInt,3; bonus bMdef,3;'),
        ('Resistance to Sleep +50%', 'bonus2 bResEff,Eff_Sleep,5000;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('Max HP +16%', 'bonus bMaxHPrate,16;'),
        ('When hit by magic, 10% chance to spin a cocoon for 5 seconds: MDEF +20',
         'autobonus2 "{ bonus bMdef,20; }",100,5000,BF_MAGIC,"{ specialeffect2 EF_GUARD; }";'),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)], exclusive=True),
    Unique(61334, "Gnat's Proboscis", 1213, 61, [], 'Thin as a needle, and it is always thirsty.', [
        ('AGI +3, Critical +5', 'bonus bAgi,3; bonus bCritical,5;'),
        ('Attacks have a 10% chance to drain 5% of their damage as HP', 'bonus2 bHPDrainRate,100,5;'),
        ('Damage against Demi-Human monsters, Insect monsters and players +15%',
         'bonus2 bAddRace,RC_DemiHuman,15; bonus2 bAddRace,RC_Insect,15; bonus2 bAddRace,RC_Player_Human,15;'),
        ('ATK +20%', 'bonus bAtkRate,20;'),
        ('Attacks have an 8% chance to gorge for 5 seconds: ATK +10% and FLEE +15',
         'autobonus "{ bonus bAtkRate,10; bonus bFlee,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_INCAGILITY; }";'),
    ], [(4, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True, stats={'Attack': 110}),
    Unique(61335, "Weaver's Silk Muffler", 2504, 62, [], 'Light as air, and nothing gets through it.', [
        ('AGI +2, FLEE +10', 'bonus bAgi,2; bonus bFlee,10;'),
        ('Damage taken from Poison attacks -15%', 'bonus2 bSubEle,Ele_Poison,15;'),
        ('Damage taken from Insect and Plant monsters -10%',
         'bonus2 bSubRace,RC_Insect,10; bonus2 bSubRace,RC_Plant,10;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('When hit, 10% chance to cast Angelus Lv 5',
         'bonus3 bAutoSpellWhenHit,"AL_ANGELUS",5,100;'),
    ], [(4, 12, 24), (22, 30, 60), (21, 10, 16)], exclusive=True),
    Unique(61336, 'Hundred-Leg Jur', 1251, 62, [], 'Every blade is a leg, and every leg still twitches.', [
        ('AGI +2, STR +2, ATK +10', 'bonus bAgi,2; bonus bStr,2; bonus bBaseAtk,10;'),
        ('Attacks have a 10% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('Damage against Insect and Plant monsters +15%', 'bonus2 bAddRace,RC_Insect,15; bonus2 bAddRace,RC_Plant,15;'),
        ('ATK +18%', 'bonus bAtkRate,18;'),
        ('Attacks have an 8% chance to run on a hundred legs for 5 seconds: ASPD +15% and Critical +10',
         'autobonus "{ bonus bAspdRate,15; bonus bCritical,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_INCAGILITY; '
         '}";'),
    ], [(4, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True),
    Unique(61337, 'Webbed Bark Guard', 2101, 63, [], 'The web holds it together better than the nails did.', [
        ('VIT +2, DEF +3', 'bonus bVit,2; bonus bDef,3;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('Damage taken from ranged physical attacks -5%', 'bonus bLongAtkDef,5;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('When hit, 8% chance to web over for 5 seconds: DEF +10 and damage taken from ranged physical attacks -15%',
         'autobonus2 "{ bonus bDef,10; bonus bLongAtkDef,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (20, 50, 80)], exclusive=True),
    Unique(61338, 'Lichenback Shell Mail', 2314, 63, [], 'Moss grows on it. Give it a year and so will you.', [
        ('VIT +3, Max HP +5%', 'bonus bVit,3; bonus bMaxHPrate,5;'),
        ('Damage taken from Brute and Insect monsters -10%',
         'bonus2 bSubRace,RC_Brute,10; bonus2 bSubRace,RC_Insect,10;'),
        ('Natural HP recovery +20%', 'bonus bHPrecovRate,20;'),
        ('Max HP +19%', 'bonus bMaxHPrate,19;'),
        ('When hit, 8% chance to pull into the shell for 5 seconds: regenerate 200 HP a second',
         'autobonus2 "{ bonus2 bHPRegenRate,200,1000; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_HEAL; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61339, 'Silkstring Bow', 1705, 64, [],
           "Strung with a single thread of a Matriarch's silk. It has never frayed.", [
        ('DEX +3, AGI +2', 'bonus bDex,3; bonus bAgi,2;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Damage against Insect and Plant monsters +10%', 'bonus2 bAddRace,RC_Insect,10; bonus2 bAddRace,RC_Plant,10;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Attacks have a 10% chance to cast Sharp Shooting Lv 5 on the target',
         'bonus3 bAutoSpell,"SN_SHARPSHOOTING",5,200;'),
    ], [(7, 12, 24), (166, 13, 26), (24, 11, 22)], exclusive=True, stats={'Attack': 120}),
    # The Spider Grotto (npc/custom/act3.txt): the Grotto Spiders drop the boots, the Brood Crawlers the pike, the
    # Silkflies the clip, the Grotto Centipedes the knuckles, the Grotto Hornets the sword, the Venom Spores the wand,
    # and the Pitcher Traps drop the robe.
    Unique(61340, 'Grottoweave Boots', 2406, 64, [], 'Soled with spider silk. You never slip, and you never squeak.', [
        ('AGI +2, FLEE +10', 'bonus bAgi,2; bonus bFlee,10;'),
        ('Damage taken from Insect and Demon monsters -10%',
         'bonus2 bSubRace,RC_Insect,10; bonus2 bSubRace,RC_Demon,10;'),
        ('Resistance to Poison +30%', 'bonus2 bResEff,Eff_Poison,3000;'),
        ('Max HP +13%', 'bonus bMaxHPrate,13;'),
        ('When hit, 8% chance to vanish into the web for 3 seconds: FLEE +30',
         'autobonus2 "{ bonus bFlee,30; }",80,3000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_INCAGILITY; }";'),
    ], [(4, 12, 24), (22, 30, 60), (1, 900, 1800)], exclusive=True),
    Unique(61341, 'Broodcrawler Pike', 1404, 63, [], 'It was a leg once. It still twitches toward the dark.', [
        ('STR +3, ATK +10', 'bonus bStr,3; bonus bBaseAtk,10;'),
        ('Damage against Shadow monsters +15%', 'bonus2 bAddEle,Ele_Dark,15;'),
        ('Attacks have a 10% chance to Blind the target', 'bonus2 bAddEff,Eff_Blind,1000;'),
        ('ATK +19%', 'bonus bAtkRate,19;'),
        ('Attacks have a 10% chance to cast Spear Stab Lv 5 on the target',
         'bonus3 bAutoSpell,"KN_SPEARSTAB",5,100;'),
    ], [(3, 12, 24), (17, 60, 120), (18, 30, 60)], exclusive=True, stats={'Attack': 120}),
    Unique(61342, 'Silkfly Wingclip', 2607, 63, [], 'Pin it on and the air seems to make way for you.', [
        ('AGI +2, FLEE +8', 'bonus bAgi,2; bonus bFlee,8;'),
        ('Resistance to Silence +50%', 'bonus2 bResEff,Eff_Silence,5000;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('When hit, 8% chance to flit away for 5 seconds: movement speed +20% and FLEE +10',
         'autobonus2 "{ bonus bSpeedAddRate,20; bonus bFlee,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_INCAGILITY; }";'),
    ], [(4, 12, 24), (22, 30, 60), (2, 160, 320)], exclusive=True),
    Unique(61343, 'Centipede Knuckles', 1803, 64, [], 'A hundred little legs curl over your fingers.', [
        ('STR +2, AGI +2, ATK +10', 'bonus bStr,2; bonus bAgi,2; bonus bBaseAtk,10;'),
        ('Attacks have a 10% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('Damage against Insect and Demon monsters +15%', 'bonus2 bAddRace,RC_Insect,15; bonus2 bAddRace,RC_Demon,15;'),
        ('ATK +18%', 'bonus bAtkRate,18;'),
        ('Attacks have an 8% chance to skitter for 3 seconds: ASPD +20%',
         'autobonus "{ bonus bAspdRate,20; }",80,3000,BF_WEAPON,"{ specialeffect2 EF_INCAGILITY; }";'),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True, stats={'Attack': 110}),
    Unique(61344, 'Hornet-Sting Sword', 1101, 65, [], 'Thin, quick, and it hurts for days afterward.', [
        ('DEX +2, AGI +2', 'bonus bDex,2; bonus bAgi,2;'),
        ('ASPD +5%', 'bonus bAspdRate,5;'),
        ('Attacks have a 10% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('ATK +18%', 'bonus bAtkRate,18;'),
        ('Attacks have an 8% chance to load the sting with venom for 5 seconds: attacks are Poison element and ATK '
         '+10%',
         'autobonus "{ bonus bAtkEle,Ele_Poison; bonus bAtkRate,10; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_TWOHANDQUICKEN; }";'),
    ], [(7, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True, stats={'Attack': 120}),
    Unique(61345, 'Sporecloud Wand', 1611, 64, [], 'Every wave of it leaves a faint, sweet haze.', [
        ('INT +3, DEX +2', 'bonus bInt,3; bonus bDex,2;'),
        ('Resistance to Confusion +50%', 'bonus2 bResEff,Eff_Confusion,5000;'),
        ('Damage taken from Poison attacks -10%', 'bonus2 bSubEle,Ele_Poison,10;'),
        ('Magic attacks have an 8% chance to raise a spore haze for 5 seconds: MATK +12% and cast time -10%',
         'autobonus "{ bonus bMatkRate,12; bonus bCastrate,-10; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_ENERGYCOAT; '
         '}";'),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)], exclusive=True),
    Unique(61346, 'Pitcher-Vine Robe', 2322, 66, [],
           'Woven from the vines of a Pitcher Trap. Insects keep their distance.', [
        ('Max HP +7%, VIT +2', 'bonus bMaxHPrate,7; bonus bVit,2;'),
        ('Damage taken from Insect monsters -15%', 'bonus2 bSubRace,RC_Insect,15;'),
        ('Damage taken from Plant monsters -10%', 'bonus2 bSubRace,RC_Plant,10;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('Kills have a 15% chance to digest the remains: HP recovered from healing items +30% for 30 seconds',
         None),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)],
        kill='if (rand(100) < 15)\n\tbonus_script "{ bonus bAddItemHealRate,30; }", 30, '
             '1|8|1024, 1;',
        exclusive=True),
    # The Overgrown Ruins (npc/custom/act3.txt): the Temple Wardens drop the helm, the Ruin Raiders the hatchet, the
    # Rubble Crawlers the bracer, the Mossy Colossi the shield, the Vine Dryads the whip, the Vine-Choked Statues the
    # brooch, and the Lost Temple Blades drop the katana.
    Unique(61347, "Warden's Temple Helm", 2228, 67, [], 'Its eye slits are packed with moss, and it still sees fine.', [
        ('VIT +3, Max HP +3%', 'bonus bVit,3; bonus bMaxHPrate,3;'),
        ('Resistance to Stun +30%', 'bonus2 bResEff,Eff_Stun,3000;'),
        ('Damage taken from Demon and Formless monsters -10%',
         'bonus2 bSubRace,RC_Demon,10; bonus2 bSubRace,RC_Formless,10;'),
        ('Max HP +17%', 'bonus bMaxHPrate,17;'),
        ('When hit, 8% chance to watch the gate for 5 seconds: DEF +10 and damage taken from Demon and Formless '
         'monsters -15%',
         'autobonus2 "{ bonus bDef,10; bonus2 bSubRace,RC_Demon,15; bonus2 bSubRace,RC_Formless,15; }",80,5000,'
         'BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61348, "Raider's Hatchet", 1301, 65, [], 'Chipped from prying open tombs.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('Attacks have a 10% chance to make the target bleed', 'bonus2 bAddEff,Eff_Bleeding,1000;'),
        ('Damage against Demi-Human and Formless monsters +10%',
         'bonus2 bAddRace,RC_DemiHuman,10; bonus2 bAddRace,RC_Formless,10;'),
        ('ATK +19%', 'bonus bAtkRate,19;'),
        ('Kills have a 10% chance to pry loose a Blue, Red or Yellow Gemstone',
         None),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)],
        kill='if (rand(10000) < 10 * .@drop)\n\tmakeitem 715 + rand(3), 1, .@map$, .@x, .@y, false, getcharid(0);',
        exclusive=True, stats={'Attack': 130}),
    Unique(61349, 'Bedrock Bracer', 2604, 64, [], 'Grit works its way into every joint, and the joints hold.', [
        ('VIT +3, Max HP +5%', 'bonus bVit,3; bonus bMaxHPrate,5;'),
        ('Damage taken from Earth attacks -15%', 'bonus2 bSubEle,Ele_Earth,15;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('When hit, 8% chance to set like stone for 5 seconds: DEF +15 and damage taken from Neutral attacks -10%',
         'autobonus2 "{ bonus bDef,15; bonus2 bSubEle,Ele_Neutral,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61350, 'Colossus Moss Shield', 2105, 68, [], 'A slab of the colossus, moss and all.', [
        ('VIT +3, Max HP +5%', 'bonus bVit,3; bonus bMaxHPrate,5;'),
        ('Damage taken from Formless and Demon monsters -15%',
         'bonus2 bSubRace,RC_Formless,15; bonus2 bSubRace,RC_Demon,15;'),
        ('Max HP +11%', 'bonus bMaxHPrate,11;'),
        ('When hit, 8% chance to stand like stone for 5 seconds: immune to Stun, Freeze and Stone Curse',
         'autobonus2 "{ bonus2 bResEff,Eff_Stun,10000; bonus2 bResEff,Eff_Freeze,10000; bonus2 '
         'bResEff,Eff_Stone,10000; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_STEELBODY; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61351, "Dryad's Vine Whip", 1950, 66, [], 'It hums a little when it cracks, and listeners get sleepy.', [
        ('INT +3, DEX +3', 'bonus bInt,3; bonus bDex,3;'),
        ('Attacks have a 10% chance to put the target to Sleep', 'bonus2 bAddEff,Eff_Sleep,1000;'),
        ('Damage against Earth monsters +10%', 'bonus2 bAddEle,Ele_Earth,10;'),
        ('ATK +20%', 'bonus bAtkRate,20;'),
        ('Attacks have an 8% chance to sway for 5 seconds: INT +6 and DEX +6',
         'autobonus "{ bonus bInt,6; bonus bDex,6; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_GLORIA; }";'),
    ], [(7, 12, 24), (2, 160, 320), (18, 30, 60)], exclusive=True, stats={'Attack': 125}),
    Unique(61352, 'Statue-Eye Brooch', 2605, 64, [],
           "A carved stone eye. It's always looking where you're about to aim.", [
        ('DEX +2, HIT +10', 'bonus bDex,2; bonus bHit,10;'),
        ('Resistance to Blind +50%', 'bonus2 bResEff,Eff_Blind,5000;'),
        ('Damage taken from ranged physical attacks -5%', 'bonus bLongAtkDef,5;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Attacks have an 8% chance to fix a stony gaze for 5 seconds: HIT +30 and ranged physical damage +10%',
         'autobonus "{ bonus bHit,30; bonus bLongAtkRate,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(7, 12, 24), (18, 30, 60), (22, 30, 60)], exclusive=True),
    Unique(61353, 'Lost Temple Katana', 1116, 68, [], 'Its last owner never left the temple. The blade did.', [
        ('AGI +3, Critical +8', 'bonus bAgi,3; bonus bCritical,8;'),
        ('Damage against Demon and Formless monsters +15%',
         'bonus2 bAddRace,RC_Demon,15; bonus2 bAddRace,RC_Formless,15;'),
        ('ASPD +3%', 'bonus bAspdRate,3;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ('Attacks have a 10% chance to cast Holy Cross Lv 5 on the target',
         'bonus3 bAutoSpell,"CR_HOLYCROSS",5,100;'),
    ], [(4, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True, stats={'Attack': 175}),
    # The Wreckers' Coast (npc/custom/act3.txt): the Wrecker Cutthroats drop the knife, the Bull Seals the coat, the
    # Rockpool Stars the sandals, the Barnacle Crawlers the buckler, the Tidewrack Lurkers the hood, the Wreck Gulls
    # the cap, and the Beacon Keepers drop the rod.
    Unique(61355, "Cutthroat's Knife", 1201, 65, [], 'Notched once for every ship it helped to sink.', [
        ('DEX +3, ATK +10', 'bonus bDex,3; bonus bBaseAtk,10;'),
        ('Critical +5', 'bonus bCritical,5;'),
        ('Attacks have a 10% chance to make the target bleed', 'bonus2 bAddEff,Eff_Bleeding,1000;'),
        ('Damage against Demi-Human and Fish monsters +10%',
         'bonus2 bAddRace,RC_DemiHuman,10; bonus2 bAddRace,RC_Fish,10;'),
        ('ATK +18%', 'bonus bAtkRate,18;'),
        ('Attacks have a 10% chance to cast Mug Lv 10 on the target',
         'bonus3 bAutoSpell,"RG_STEALCOIN",10,100;'),
    ], [(7, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True, stats={'Attack': 110}),
    Unique(61356, 'Seal Hide Coat', 2303, 64, [], 'Thick, oily and warm, and the rain runs right off it.', [
        ('VIT +3, Max HP +6%', 'bonus bVit,3; bonus bMaxHPrate,6;'),
        ('Damage taken from Water attacks -15%', 'bonus2 bSubEle,Ele_Water,15;'),
        ('Max HP +18%', 'bonus bMaxHPrate,18;'),
        ('When hit, 8% chance to puff up for 5 seconds: Max HP +15%',
         'autobonus2 "{ bonus bMaxHPrate,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61357, 'Rockpool Sandals', 2401, 63, [],
           'Soled with starfish skin. They grip wet rock like they grew there.', [
        ('AGI +3, FLEE +10', 'bonus bAgi,3; bonus bFlee,10;'),
        ('Resistance to Freeze +50%', 'bonus2 bResEff,Eff_Freeze,5000;'),
        ('Max HP +12%', 'bonus bMaxHPrate,12;'),
        ("When hit, 8% chance to cling to the rock for 5 seconds: DEF +10, and you can't be knocked back",
         'autobonus2 "{ bonus bDef,10; bonus bNoKnockback; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_GUARD; '
         '}";'),
    ], [(4, 12, 24), (22, 30, 60), (1, 900, 1800)], exclusive=True),
    Unique(61358, 'Barnacle Buckler', 2103, 64, [], 'Crusted so thick that blades skid off it.', [
        ('VIT +3, DEF +3', 'bonus bVit,3; bonus bDef,3;'),
        ('Damage taken from Fish and Demi-Human monsters -15%',
         'bonus2 bSubRace,RC_Fish,15; bonus2 bSubRace,RC_DemiHuman,15;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('When hit, 8% chance to cast Shield Charge Lv 5 at the attacker',
         'bonus3 bAutoSpellWhenHit,"CR_SHIELDCHARGE",5,80;'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61359, 'Tidewrack Hood', 2501, 66, [],
           'Woven from kelp. It smells of low tide and keeps out the worst of the sting.', [
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('Resistance to Poison +50%', 'bonus2 bResEff,Eff_Poison,5000;'),
        ('Resistance to Stun +30%', 'bonus2 bResEff,Eff_Stun,3000;'),
        ('Max HP +7%', 'bonus bMaxHPrate,7;'),
        ('When hit, 8% chance to wrap up in kelp for 5 seconds: VIT +8 and MDEF +10',
         'autobonus2 "{ bonus bVit,8; bonus bMdef,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (22, 30, 60)], exclusive=True),
    Unique(61360, 'Gull-Feather Cap', 5016, 63, [], 'Gulls see everything on the beach. So does whoever wears this.', [
        ('DEX +4, HIT +15', 'bonus bDex,4; bonus bHit,15;'),
        ('AGI +2, Critical +3', 'bonus bAgi,2; bonus bCritical,3;'),
        ('Max HP +19%', 'bonus bMaxHPrate,19;'),
        ("Attacks have an 8% chance to give you a gull's eye for 5 seconds: HIT +20 and Critical +10",
         'autobonus "{ bonus bHit,20; bonus bCritical,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(7, 12, 24), (18, 30, 60), (24, 11, 22)], exclusive=True),
    Unique(61361, "Beacon-Keeper's Rod", 1601, 67, [],
           'Its tip still glows the color of a light that promises safe harbor and lies.', [
        ('INT +4, MATK +6%', 'bonus bInt,4; bonus bMatkRate,6;'),
        ('Fire Bolt damage +20%', 'bonus2 bSkillAtk,"MG_FIREBOLT",20;'),
        ('MATK +1%', 'bonus bMatkRate,1;'),
        ('Magic attacks have an 8% chance to light the beacon for 5 seconds: MATK +15%',
         'autobonus "{ bonus bMatkRate,15; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_ENERGYCOAT; }";'),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)], exclusive=True),
    # Smugglers' Cove (npc/custom/act3.txt): the Smuggler Lookouts drop the bow, the Powder Imps the clip, the Cove
    # Otters the muffler, the Bilge Squatters the guard, the Smugglers' Mines the boots, the Grotto Pikes the pike, and the
    # Drowned Smugglers drop the saber.
    Unique(61362, "Lookout's Longbow", 1701, 67, [],
           'It has sighted a hundred revenue cutters, and warned off every one.', [
        ('DEX +3, HIT +10', 'bonus bDex,3; bonus bHit,10;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Attacks have a 10% chance to Blind the target', 'bonus2 bAddEff,Eff_Blind,1000;'),
        ('ATK +18%', 'bonus bAtkRate,18;'),
        ('Attacks have an 8% chance to sight the target for 5 seconds: ranged physical damage +10% and ASPD +10%',
         'autobonus "{ bonus bLongAtkRate,10; bonus bAspdRate,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; '
         '}";'),
    ], [(7, 12, 24), (17, 60, 120), (18, 30, 60)], exclusive=True, stats={'Attack': 120}),
    Unique(61363, 'Powder-Burnt Clip', 2607, 66, [], "Singed black. Whatever the imp was doing, it kept doing it.", [
        ('STR +3, ATK +15, Critical +3', 'bonus bStr,3; bonus bBaseAtk,15; bonus bCritical,3;'),
        ('Attacks have a 10% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,1000;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Attacks have a 10% chance to cast Fire Ball Lv 5 on the target',
         'bonus3 bAutoSpell,"MG_FIREBALL",5,100;'),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True),
    Unique(61364, 'Otterskin Muffler', 2503, 66, [], 'Sleek, warm, and somehow always dry.', [
        ('AGI +3, FLEE +8', 'bonus bAgi,3; bonus bFlee,8;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('ASPD +4%', 'bonus bAspdRate,4;'),
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ('When hit, 8% chance to dive for 5 seconds: movement speed +20% and ASPD +5%',
         'autobonus2 "{ bonus bSpeedAddRate,20; bonus bAspdRate,5; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_INCAGILITY; }";'),
    ], [(4, 12, 24), (22, 30, 60), (1, 900, 1800)], exclusive=True),
    Unique(61365, 'Clamshell Guard', 2101, 66, [], 'Shuts tight on anything that tries to pry it open.', [
        ('VIT +3, DEF +3', 'bonus bVit,3; bonus bDef,3;'),
        ('Resistance to Stun +30%', 'bonus2 bResEff,Eff_Stun,3000;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('Max HP +7%', 'bonus bMaxHPrate,7;'),
        ('When hit, 8% chance to clamp shut for 5 seconds: Max HP +10% and immune to Stun',
         'autobonus2 "{ bonus bMaxHPrate,10; bonus2 bResEff,Eff_Stun,10000; }",80,5000,BF_WEAPON|BF_MAGIC,'
         '"{ specialeffect2 EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61366, 'Mine-Plate Boots', 2405, 67, [],
           "Cast from a dud's casing. Stand firm and let the blast go around you.", [
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ('Damage taken from Fire attacks -15%', 'bonus2 bSubEle,Ele_Fire,15;'),
        ('Damage taken from Formless and Undead monsters -10%',
         'bonus2 bSubRace,RC_Formless,10; bonus2 bSubRace,RC_Undead,10;'),
        ('Max HP +13%', 'bonus bMaxHPrate,13;'),
        ('When hit, 10% chance to cast Fire Wall Lv 5 at the attacker',
         'bonus3 bAutoSpellWhenHit,"MG_FIREWALL",5,100;'),
    ], [(5, 12, 24), (1, 900, 1800), (22, 30, 60)], exclusive=True),
    Unique(61367, 'Pike-Tooth Pike', 1407, 66, [], 'Set with a row of teeth that never stopped wanting to bite.', [
        ('STR +3, ATK +10', 'bonus bStr,3; bonus bBaseAtk,10;'),
        ('Attacks have a 10% chance to make the target bleed', 'bonus2 bAddEff,Eff_Bleeding,1000;'),
        ("Ignores 10% of Demi-Human and Undead monsters' DEF",
         'bonus2 bIgnoreDefRaceRate,RC_DemiHuman,10; bonus2 bIgnoreDefRaceRate,RC_Undead,10;'),
        ('ATK +21%', 'bonus bAtkRate,21;'),
        ('Attacks have a 10% chance to cast Brandish Spear Lv 5',
         'bonus3 bAutoSpell,"KN_BRANDISHSPEAR",5,100;'),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True, stats={'Attack': 125}),
    Unique(61368, "Drowned Smuggler's Saber", 1127, 69, [],
           'It went down with its owner. Neither of them stayed down.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('Attacks have a 10% chance to Curse the target', 'bonus2 bAddEff,Eff_Curse,1000;'),
        ('Damage against Undead and Demi-Human monsters +10%',
         'bonus2 bAddRace,RC_Undead,10; bonus2 bAddRace,RC_DemiHuman,10;'),
        ('Attacks have a 10% chance to drain 5% of their damage as HP', 'bonus2 bHPDrainRate,100,5;'),
        ('ATK +19%', 'bonus bAtkRate,19;'),
        ('Attacks have an 8% chance to cut and run for 5 seconds: movement speed +15% and HIT +15',
         'autobonus "{ bonus bSpeedAddRate,15; bonus bHit,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_INCAGILITY; '
         '}";'),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True),
    # The Drowned Isle (npc/custom/act3.txt): the Drowned Pilgrims drop the robe, the Hymnless Acolytes the censer, the
    # Bonefins the katar, the Saltmarsh Toads the ring, the Brine Whelps the manteau, the Drowned Gunners the firelock,
    # and the Faithless Templars drop the claymore.
    Unique(61369, "Pilgrim's Sodden Robe", 2305, 67, [], 'It has walked the whole sea floor, and it never dried.', [
        ('VIT +3, MDEF +3', 'bonus bVit,3; bonus bMdef,3;'),
        ('Resistance to Curse +30%', 'bonus2 bResEff,Eff_Curse,3000;'),
        ('Damage taken from Undead and Fish monsters -10%',
         'bonus2 bSubRace,RC_Undead,10; bonus2 bSubRace,RC_Fish,10;'),
        ('Max HP +19%', 'bonus bMaxHPrate,19;'),
        ('When hit, 10% chance to cast Blessing Lv 5 on yourself',
         'bonus3 bAutoSpellWhenHit,"AL_BLESSING",5,100;'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61370, 'Hymnless Censer', 1519, 68, [], 'It still swings in time to a hymn nobody sings.', [
        ('INT +3, MATK +23%', 'bonus bInt,3; bonus bMatkRate,23;'),
        ('Magic attacks have a 10% chance to Silence the target', 'bonus3 bAddEff,Eff_Silence,1000,ATF_MAGIC;'),
        ('Magic damage against Undead and Fish monsters +10%',
         'bonus2 bMagicAddRace,RC_Undead,10; bonus2 bMagicAddRace,RC_Fish,10;'),
        ('Magic attacks have an 8% chance to sound a hymnless chime for 5 seconds: Holy magic damage +25%',
         'autobonus "{ bonus2 bMagicAtkEle,Ele_Holy,25; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_MAGNIFICAT; }";'),
    ], [(6, 12, 24), (2, 160, 320), (19, 60, 120)], exclusive=True, stats={'Attack': 120}),
    Unique(61371, 'Bonefin Katar', 1250, 68, [], 'Two fins of bone, and both of them still hungry.', [
        ('AGI +3, ATK +10', 'bonus bAgi,3; bonus bBaseAtk,10;'),
        ('Attacks have a 10% chance to make the target bleed', 'bonus2 bAddEff,Eff_Bleeding,1000;'),
        ('Damage against Fish and Undead monsters +10%', 'bonus2 bAddRace,RC_Fish,10; bonus2 bAddRace,RC_Undead,10;'),
        ('ATK +20%', 'bonus bAtkRate,20;'),
        ('Attacks have an 8% chance to smell blood for 5 seconds: damage against Fish and Undead monsters +20%',
         'autobonus "{ bonus2 bAddRace,RC_Fish,20; bonus2 bAddRace,RC_Undead,20; }",80,5000,BF_WEAPON,'
         '"{ specialeffect2 EF_TWOHANDQUICKEN; }";'),
    ], [(4, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True, stats={'Attack': 135}),
    Unique(61372, 'Toadstone Ring', 2621, 68, [],
           'Cut from the head of an old toad. It sours any poison that comes near.', [
        ('LUK +3, Max HP +4%', 'bonus bLuk,3; bonus bMaxHPrate,4;'),
        ('Resistance to Poison +50%', 'bonus2 bResEff,Eff_Poison,5000;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Kills have a 10% chance to sour the poison: restore 3% of Max HP and Max SP',
         None),
    ], [(8, 12, 24), (1, 900, 1800), (22, 30, 60)], kill='if (rand(100) < 10)\n\tpercentheal 3, 3;', exclusive=True),
    Unique(61373, 'Whelp-Pelt Manteau', 2505, 68, [], 'Rimed white along every seam, however warm the day.', [
        ('AGI +2, FLEE +8', 'bonus bAgi,2; bonus bFlee,8;'),
        ('Resistance to Freeze +30%', 'bonus2 bResEff,Eff_Freeze,3000;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('When hit, 10% chance to Freeze the attacker',
         'bonus2 bAddEffWhenHit,Eff_Freeze,1000;'),
    ], [(4, 12, 24), (22, 30, 60), (1, 900, 1800)], exclusive=True),
    Unique(61374, "Drowned Gunner's Firelock", 13150, 69, [], 'Full of seawater, and it fires anyway.', [
        ('DEX +3, HIT +10', 'bonus bDex,3; bonus bHit,10;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Damage against Undead and Fish monsters +10%', 'bonus2 bAddRace,RC_Undead,10; bonus2 bAddRace,RC_Fish,10;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ('Attacks have an 8% chance to flash the powder for 5 seconds: ATK +15% and HIT +20',
         'autobonus "{ bonus bAtkRate,15; bonus bHit,20; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(7, 12, 24), (17, 60, 120), (18, 30, 60)], exclusive=True, stats={'Attack': 110}),
    Unique(61375, "Oathbreaker's Claymore", 1163, 70, [], 'Its vows rusted away long before its edge did.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('Attacks have a 10% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,1000;'),
        ("Ignores 15% of Undead and Fish monsters' DEF",
         'bonus2 bIgnoreDefRaceRate,RC_Undead,15; bonus2 bIgnoreDefRaceRate,RC_Fish,15;'),
        ('ATK +20%', 'bonus bAtkRate,20;'),
        ('Attacks have an 8% chance to break the oath for 5 seconds: ATK +20% and Critical +10',
         'autobonus "{ bonus bAtkRate,20; bonus bCritical,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_LOUD; }";'),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True, stats={'Attack': 190}),
    # The Drowned Temple (npc/custom/act3.txt): the Drowned Choristers drop the hymnbook, the Bell-Bound Penitents the
    # rosary, the Ossuary Hoppers the sabatons, the Abyssal Deacons the stole and the Reliquary Dolls the stiletto. The
    # Belfry Gremlin drops the clapper and the Font Devourer the buckler.
    Unique(61376, "Chorister's Hymnbook", 1550, 69, [], 'Every page is blotted, and the choir sings from it anyway.', [
        ('INT +3, DEX +2', 'bonus bInt,3; bonus bDex,2;'),
        ('Cast time -5%', 'bonus bCastrate,-5;'),
        ('Magic attacks have a 10% chance to put the target to Sleep', 'bonus3 bAddEff,Eff_Sleep,1000,ATF_MAGIC;'),
        ('MATK +16%', 'bonus bMatkRate,16;'),
        ('Kills have a 15% chance to lead a hymn: you and your party nearby get MATK +10% for 10 seconds',
         None),
    ], [(6, 12, 24), (7, 12, 24), (19, 60, 120)],
        kill='if (rand(100) < 15) {\n\t.@n = callfunc("F_UniqueAllies", 9, .@ally);\n\tfor (.@i = 0; .@i < .@n; '
             '.@i++)\n\t\tbonus_script "{ bonus bMatkRate,10; }", 10, 1|8|1024, 1, EFST_BLANK, .@ally[.@i];\n}',
        exclusive=True, stats={'Attack': 115}),
    Unique(61377, 'Bell-Bound Rosary', 2608, 69, [], 'Each bead is a tiny bell, and none of them ring.', [
        ('VIT +1, MDEF +3', 'bonus bVit,1; bonus bMdef,3;'),
        ('Resistance to Silence and Curse +20%', 'bonus2 bResEff,Eff_Silence,2000; bonus2 bResEff,Eff_Curse,2000;'),
        ('Damage taken from Demon and Undead monsters -10%',
         'bonus2 bSubRace,RC_Demon,10; bonus2 bSubRace,RC_Undead,10;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('When hit, 10% chance to cast Magnificat Lv 5',
         'bonus3 bAutoSpellWhenHit,"PR_MAGNIFICAT",5,100;'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61378, 'Ossuary Sabatons', 2405, 70, [], 'Plated in finger bones, laid neatly in rows.', [
        ('VIT +2, Max HP +5%', 'bonus bVit,2; bonus bMaxHPrate,5;'),
        ('Resistance to Stun +30%', 'bonus2 bResEff,Eff_Stun,3000;'),
        ('Damage taken from Undead and Demon monsters -10%',
         'bonus2 bSubRace,RC_Undead,10; bonus2 bSubRace,RC_Demon,10;'),
        ('Max HP +12%', 'bonus bMaxHPrate,12;'),
        ('Kills have a 15% chance to rattle the bones: Perfect Dodge +10 for 6 seconds',
         None),
    ], [(5, 12, 24), (1, 900, 1800), (22, 30, 60)],
        kill='if (rand(100) < 15)\n\tbonus_script "{ bonus bFlee2,10; }", 6, 1|8|1024, 1;', exclusive=True),
    Unique(61379, 'Abyssal Stole', 2503, 70, [], 'Black as the trench, and just as cold to wear.', [
        ('INT +2, MATK +5%', 'bonus bInt,2; bonus bMatkRate,5;'),
        ('Damage taken from Shadow attacks -10%', 'bonus2 bSubEle,Ele_Dark,10;'),
        ('Damage against Demon and Undead monsters +10%',
         'bonus2 bAddRace,RC_Demon,10; bonus2 bMagicAddRace,RC_Demon,10; bonus2 bAddRace,RC_Undead,10; bonus2 '
         'bMagicAddRace,RC_Undead,10;'),
        ('Max HP +2%', 'bonus bMaxHPrate,2;'),
        ('Magic attacks have an 8% chance to call the abyss for 5 seconds: Ghost magic damage +20%',
         'autobonus "{ bonus2 bMagicAtkEle,Ele_Ghost,20; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_ENERGYCOAT; }";'),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)], exclusive=True),
    Unique(61380, 'Reliquary Stiletto', 1216, 71, [], 'It was kept in a saint\'s reliquary. The saint is missing.', [
        ('DEX +2, LUK +3', 'bonus bDex,2; bonus bLuk,3;'),
        ('Critical +7', 'bonus bCritical,7;'),
        ('Attacks have a 10% chance to Stone Curse the target', 'bonus2 bAddEff,Eff_Stone,1000;'),
        ('ATK +23%', 'bonus bAtkRate,23;'),
        ("Attacks have an 8% chance to shine with the relic's light for 5 seconds: attacks are Holy element",
         'autobonus "{ bonus bAtkEle,Ele_Holy; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_MAGNIFICAT; }";'),
    ], [(7, 12, 24), (8, 12, 24), (24, 11, 22)], exclusive=True, stats={'Attack': 130}),
    Unique(61381, 'Belfry Clapper', 1522, 72, [], 'Torn from the temple bell. The bell has been quiet since.', [
        ('STR +3, ATK +10', 'bonus bStr,3; bonus bBaseAtk,10;'),
        ('Attacks have a 10% chance to Confuse the target', 'bonus2 bAddEff,Eff_Confusion,1000;'),
        ('Damage against Demon and Undead monsters +15%', 'bonus2 bAddRace,RC_Demon,15; bonus2 bAddRace,RC_Undead,15;'),
        ('ATK +17%', 'bonus bAtkRate,17;'),
        ('Attacks have an 8% chance to ring out for 5 seconds: a 20% chance to Stun the target',
         'autobonus "{ bonus2 bAddEff,Eff_Stun,2000; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_LOUD; }";'),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True, stats={'Attack': 145}),
    Unique(61382, 'Font-Stone Buckler', 2103, 72, [], 'Cut from the rim of the font. It is always wet.', [
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ('Damage taken from Water attacks -15%', 'bonus2 bSubEle,Ele_Water,15;'),
        ('Resistance to Poison +50%', 'bonus2 bResEff,Eff_Poison,5000;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('When hit, 8% chance to wash in the font for 5 seconds: immune to Poison, Blind and Silence',
         'autobonus2 "{ bonus2 bResEff,Eff_Poison,10000; bonus2 bResEff,Eff_Blind,10000; bonus2 '
         'bResEff,Eff_Silence,10000; '
         '}",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_HEAL2; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (22, 30, 60)], exclusive=True),
    # The Tyrant's Throne (npc/custom/act3.txt): the Honor Guards drop the katar, the Coral Bulwarks the plate, the
    # Knights of the Deep the broadsword and the Tide Elementals the rod.
    Unique(61383, 'Riptide Katar', 1250, 71, [], 'It strikes twice before the tide has turned once.', [
        ('AGI +2, ASPD +5%', 'bonus bAgi,2; bonus bAspdRate,5;'),
        ('Attacks have an 8% chance to bring on a Riptide for 6 seconds: ASPD +15%',
         'autobonus "{ bonus bAspdRate,15; }",80,6000,BF_WEAPON,"{ specialeffect2 EF_INCAGILITY; }";'),
        ('HIT +10, Perfect Dodge +3', 'bonus bHit,10; bonus bFlee2,3;'),
        ('ATK +12%', 'bonus bAtkRate,12;'),
    ], [(4, 12, 24), (18, 30, 60), (23, 8, 12)], exclusive=True, stats={'Attack': 135}),
    Unique(61384, 'Coral-Grown Plate', 2317, 71, [], 'Coral has grown through every joint, and it still bends.', [
        ('VIT +2, Max HP +5%', 'bonus bVit,2; bonus bMaxHPrate,5;'),
        ('Damage taken from ranged physical attacks -10%', 'bonus bLongAtkDef,10;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('Max HP +17%', 'bonus bMaxHPrate,17;'),
        ('When hit, 10% chance to cast Reflect Shield Lv 5',
         'bonus3 bAutoSpellWhenHit,"CR_REFLECTSHIELD",5,100;'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61385, 'Deepsworn Broadsword', 1160, 72, [], 'Sworn to a king beneath the waves, and it keeps the oath.', [
        ('STR +2, VIT +2', 'bonus bStr,2; bonus bVit,2;'),
        ("Ignores 10% of monsters' DEF", 'bonus2 bIgnoreDefRaceRate,RC_All,10;'),
        ('Damage against Water monsters +10%', 'bonus2 bAddEle,Ele_Water,10;'),
        ('ATK +8%', 'bonus bAtkRate,8;'),
        ('Attacks have a 10% chance to cast Frost Nova Lv 5',
         'bonus3 bAutoSpell,"WZ_FROSTNOVA",5,100;'),
    ], [(3, 12, 24), (17, 60, 120), (5, 12, 24)], exclusive=True, stats={'Attack': 145}),
    Unique(61386, 'Undertow Rod', 1601, 72, [], 'Hold it near water, and the water pulls away.', [
        ('INT +3, MATK +5%', 'bonus bInt,3; bonus bMatkRate,5;'),
        ('Cold Bolt and Frost Diver damage +15%',
         'bonus2 bSkillAtk,"MG_COLDBOLT",15; bonus2 bSkillAtk,"MG_FROSTDIVER",15;'),
        ('Cast time -5%', 'bonus bCastrate,-5;'),
        ('Magic attacks have an 8% chance to pull an undertow for 5 seconds: Water magic damage +20%',
         'autobonus "{ bonus2 bMagicAtkEle,Ele_Water,20; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_ENERGYCOAT; }";'),
    ], [(6, 12, 24), (14, 11, 22), (2, 160, 320)], exclusive=True),
    # Gallows Heath (npc/custom/act4.txt): the Grave Robbers drop the gloves, the Hanged Men the shoes, the Lantern Lads
    # the wand, the Gallows Trees the guard and the Barrow King the greatsword. On Cauldron Moor the Moor Butchers drop
    # the cleaver and the Fen Shrouds the shroud.
    Unique(61387, "Moor Butcher's Cleaver", 1301, 75, [], 'Notched once for every customer.', [
        ('STR +3, ATK +10', 'bonus bStr,3; bonus bBaseAtk,10;'),
        ('Attacks have a 10% chance to make the target bleed', 'bonus2 bAddEff,Eff_Bleeding,1000;'),
        ('Damage against Undead and Demon monsters +15%',
         'bonus2 bAddRace,RC_Undead,15; bonus2 bAddRace,RC_Demon,15;'),
        ('ATK +19%', 'bonus bAtkRate,19;'),
        ('Attacks have an 8% chance to hack and hew for 5 seconds: STR +10 and critical damage +15%',
         'autobonus "{ bonus bStr,10; bonus bCritAtkRate,15; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_POTION_BERSERK; }";'),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True, stats={'Attack': 150}),
    Unique(61388, "Grave Robber's Gloves", 2604, 73, [], 'The fingertips are worn through from digging.', [
        ('DEX +2, LUK +2', 'bonus bDex,2; bonus bLuk,2;'),
        ('Resistance to Poison and Stun +30%', 'bonus2 bResEff,Eff_Poison,3000; bonus2 bResEff,Eff_Stun,3000;'),
        ('Critical +4', 'bonus bCritical,4;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Attacks have an 8% chance to rifle the pockets for 5 seconds: LUK +15 and Critical +5',
         'autobonus "{ bonus bLuk,15; bonus bCritical,5; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(7, 12, 24), (8, 12, 24), (24, 11, 22)], exclusive=True),
    Unique(61389, "Hanged Man's Shoes", 2403, 74, [], 'They never quite touch the ground.', [
        ('AGI +2, FLEE +8', 'bonus bAgi,2; bonus bFlee,8;'),
        ('Resistance to Curse +50%', 'bonus2 bResEff,Eff_Curse,5000;'),
        ('Damage taken from Shadow attacks -10%', 'bonus2 bSubEle,Ele_Dark,10;'),
        ('Max HP +11%', 'bonus bMaxHPrate,11;'),
        ('When hit, 8% chance to swing free for 5 seconds: AGI +10 and Perfect Dodge +5',
         'autobonus2 "{ bonus bAgi,10; bonus bFlee2,5; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_INCAGILITY; '
         '}";'),
    ], [(4, 12, 24), (22, 30, 60), (1, 900, 1800)], exclusive=True),
    Unique(61390, 'Wickstaff', 1610, 73, [], 'The flame at its tip burns black at the heart.', [
        ('INT +2, MATK +5%', 'bonus bInt,2; bonus bMatkRate,5;'),
        ('Fire Bolt and Soul Strike damage +10%',
         'bonus2 bSkillAtk,"MG_FIREBOLT",10; bonus2 bSkillAtk,"MG_SOULSTRIKE",10;'),
        ('Cast time -3%', 'bonus bCastrate,-3;'),
        ('Spells have an 8% chance to burn black for 5 seconds: Fire and Shadow magic damage +15%',
         'autobonus "{ bonus2 bMagicAtkEle,Ele_Fire,15; bonus2 bMagicAtkEle,Ele_Dark,15; }",80,5000,BF_MAGIC,"{ '
         'specialeffect2 EF_ENERGYCOAT; }";'),
    ], [(6, 12, 24), (19, 60, 120), (2, 160, 320)], exclusive=True),
    Unique(61391, 'Gibbet-Wood Guard', 2101, 74, [], 'Hewn from a gallows tree. It still creaks in the wind.', [
        ('VIT +2, Max HP +4%', 'bonus bVit,2; bonus bMaxHPrate,4;'),
        ('Resistance to Curse +30%', 'bonus2 bResEff,Eff_Curse,3000;'),
        ('Damage taken from Undead and Demon monsters -10%',
         'bonus2 bSubRace,RC_Undead,10; bonus2 bSubRace,RC_Demon,10;'),
        ('Max HP +11%', 'bonus bMaxHPrate,11;'),
        ('When hit, 8% chance to creak and hold for 5 seconds: DEF +15 and immune to Curse',
         'autobonus2 "{ bonus bDef,15; bonus2 bResEff,Eff_Curse,10000; }",80,5000,BF_WEAPON|BF_MAGIC,"{ '
         'specialeffect2 EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61392, 'Shroud of the Hanged', 2505, 75, [], 'Cut from the cloth they buried the hanged in.', [
        ('Max HP +7%, FLEE +8', 'bonus bMaxHPrate,7; bonus bFlee,8;'),
        ('Resistance to Curse and Blind +30%', 'bonus2 bResEff,Eff_Curse,3000; bonus2 bResEff,Eff_Blind,3000;'),
        ('Damage taken from Undead and Demon monsters -12%',
         'bonus2 bSubRace,RC_Undead,12; bonus2 bSubRace,RC_Demon,12;'),
        ('Max HP +1%', 'bonus bMaxHPrate,1;'),
        ('When hit, 8% chance to fade for 5 seconds: FLEE +15 and damage taken from Shadow attacks -15%',
         'autobonus2 "{ bonus bFlee,15; bonus2 bSubEle,Ele_Dark,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_INCAGILITY; }";'),
    ], [(1, 900, 1800), (22, 30, 60), (21, 10, 16)], exclusive=True),
    Unique(61393, "Barrow King's Greatsword", 1163, 76, [], 'It was buried with a king, and it did not stay buried.', [
        ('STR +3, VIT +2, ATK +15', 'bonus bStr,3; bonus bVit,2; bonus bBaseAtk,15;'),
        ('Damage against Undead and Demon monsters +20%',
         'bonus2 bAddRace,RC_Undead,20; bonus2 bAddRace,RC_Demon,20;'),
        ('Attacks have a 10% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,1000;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Attacks have an 8% chance for the king to rise for 5 seconds: STR +10 and ATK +10%',
         'autobonus "{ bonus bStr,10; bonus bAtkRate,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_POTION_BERSERK; '
         '}";'),
    ], [(3, 12, 24), (17, 60, 120), (5, 12, 24)], exclusive=True, stats={'Attack': 195}),
    # The Weeping Fields (npc/custom/act4.txt): the Weeping Widows drop the veil, the River Wraiths the pendant, the
    # Grief Willows the mail, the Mire Pilgrims the morning star and the Ladies of Sorrows, at Drowner's Ford, the
    # stiletto. The Barghest drops the fang and the Will-o'-the-Mire the bow.
    Unique(61394, "Widow's Mourning Veil", 2220, 76, [], 'She wore it for a year and a day, and then forever.', [
        ('INT +2, Max SP +5%', 'bonus bInt,2; bonus bMaxSPrate,5;'),
        ('Resistance to Silence and Curse +30%', 'bonus2 bResEff,Eff_Silence,3000; bonus2 bResEff,Eff_Curse,3000;'),
        ('Damage taken from Shadow attacks -10%', 'bonus2 bSubEle,Ele_Dark,10;'),
        ('Max HP +17%', 'bonus bMaxHPrate,17;'),
        ('When hit by magic, 8% chance to mourn for 5 seconds: MDEF +20 and Max SP +10%',
         'autobonus2 "{ bonus bMdef,20; bonus bMaxSPrate,10; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_ENERGYCOAT; }";'),
    ], [(6, 12, 24), (10, 13, 26), (2, 160, 320)], exclusive=True),
    Unique(61395, 'Riverbed Pendant', 2603, 77, [], 'Fished from the river with the hand still holding it.', [
        ('VIT +2, Max HP +4%', 'bonus bVit,2; bonus bMaxHPrate,4;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('Attacks have a 10% chance to drain 5% of their damage as HP', 'bonus2 bHPDrainRate,100,5;'),
        ('All stats +4', 'bonus bAllStats,4;'),
        ('When hit, 8% chance to hold your breath for 5 seconds: Max HP +8% and VIT +8',
         'autobonus2 "{ bonus bMaxHPrate,8; bonus bVit,8; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_STEELBODY; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (24, 11, 22)], exclusive=True),
    Unique(61396, 'Willow-Bark Mail', 2314, 75, [], 'The bark weeps sap whenever its wearer is hurt.', [
        ('VIT +2, Max HP +5%', 'bonus bVit,2; bonus bMaxHPrate,5;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('Resistance to Blind +30%', 'bonus2 bResEff,Eff_Blind,3000;'),
        ('Max HP +18%', 'bonus bMaxHPrate,18;'),
        ('When hit, 8% chance to weep sap for 5 seconds: Max HP +10% and regenerate 100 HP a second',
         'autobonus2 "{ bonus bMaxHPrate,10; bonus2 bHPRegenRate,100,1000; }",80,5000,BF_WEAPON|BF_MAGIC,"{ '
         'specialeffect2 '
         'EF_HEAL2; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61397, "Pilgrim's Morning Star", 1513, 76, [], 'Its spikes were blessed at every shrine on the road.', [
        ('STR +2, INT +2', 'bonus bStr,2; bonus bInt,2;'),
        ('Healing skills +10%', 'bonus bHealPower,10;'),
        ('ATK +8% and MATK +8%', 'bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Resistance to Poison and Stun +30%', 'bonus2 bResEff,Eff_Poison,3000; bonus2 bResEff,Eff_Stun,3000;'),
        ('Attacks have a 10% chance to cast Turn Undead Lv 5 on the target',
         'bonus3 bAutoSpell,"PR_TURNUNDEAD",5,100;'),
    ], [(3, 12, 24), (6, 12, 24), (17, 60, 120)], exclusive=True, stats={'Attack': 150}),
    Unique(61398, 'Sorrowing Stiletto', 1216, 78, [], 'Thin as a whisper, and as quiet going in.', [
        ('AGI +2, DEX +2', 'bonus bAgi,2; bonus bDex,2;'),
        ('Attacks have a 10% chance to Silence the target', 'bonus2 bAddEff,Eff_Silence,1000;'),
        ('Attacks have a 10% chance to drain 5% of their damage as HP', 'bonus2 bHPDrainRate,100,5;'),
        ('ATK +24%', 'bonus bAtkRate,24;'),
        ('Attacks have an 8% chance to whisper for 5 seconds: DEX +10 and critical damage +10%',
         'autobonus "{ bonus bDex,10; bonus bCritAtkRate,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(4, 12, 24), (7, 12, 24), (17, 60, 120)], exclusive=True, stats={'Attack': 120}),
    Unique(61399, 'Barghest Fang', 1250, 77, [], 'Whoever hears the hound howl takes the fang to the grave.', [
        ('AGI +3, Critical +5', 'bonus bAgi,3; bonus bCritical,5;'),
        ('Critical damage +10%', 'bonus bCritAtkRate,10;'),
        ('Damage against Undead and Demon monsters +15%',
         'bonus2 bAddRace,RC_Undead,15; bonus2 bAddRace,RC_Demon,15;'),
        ('ATK +16%', 'bonus bAtkRate,16;'),
        ('Attacks have an 8% chance to howl for 5 seconds: ASPD +10% and critical damage +15%',
         'autobonus "{ bonus bAspdRate,10; bonus bCritAtkRate,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_LOUD; }";'),
    ], [(4, 12, 24), (17, 60, 120), (8, 12, 24)], exclusive=True, stats={'Attack': 170}),
    Unique(61400, 'Mirelight Bow', 1704, 78, [], 'Its arrows trail a pale light that leads them home.', [
        ('DEX +3, ATK +10', 'bonus bDex,3; bonus bBaseAtk,10;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Damage against Undead and Demon monsters +15%',
         'bonus2 bAddRace,RC_Undead,15; bonus2 bAddRace,RC_Demon,15;'),
        ('ATK +13%', 'bonus bAtkRate,13;'),
        ('Attacks have an 8% chance to light the way for 5 seconds: ranged physical damage +10% and damage against '
         'Shadow monsters +20%',
         'autobonus "{ bonus bLongAtkRate,10; bonus2 bAddEle,Ele_Dark,20; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_MAGNIFICAT; }";'),
    ], [(7, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 150}),
    # The Nameless Shore (npc/custom/act4.txt): the Brinewalkers drop the boots, the Shore Ghouls the talons, the
    # Wailing Wives the rod, the Shellback Crawlers the carapace and the Salt Wights the cloak. The Inkmaw drops the
    # bow and Bosun Crake the cutlass. The rod and the bow trade some damage for staying alive.
    Unique(61401, "Drowned Man's Boots", 2403, 78, [], 'Still full of seawater, however long they dry.', [
        ('VIT +2, Max HP +5%', 'bonus bVit,2; bonus bMaxHPrate,5;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('Resistance to Stun +30%', 'bonus2 bResEff,Eff_Stun,3000;'),
        ('Max HP +12%', 'bonus bMaxHPrate,12;'),
        ('When hit, 8% chance to go still as the drowned for 5 seconds: Max HP +10% and damage taken from Water '
         'attacks -20%',
         'autobonus2 "{ bonus bMaxHPrate,10; bonus2 bSubEle,Ele_Water,20; }",80,5000,BF_WEAPON|BF_MAGIC,"{ '
         'specialeffect2 EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (22, 30, 60)], exclusive=True),
    Unique(61402, "Ghoul's Talons", 1801, 77, [], 'Long, yellow and never clean.', [
        ('STR +2, AGI +2, ATK +10', 'bonus bStr,2; bonus bAgi,2; bonus bBaseAtk,10;'),
        ('Attacks have a 10% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('Attacks have a 10% chance to drain 5% of their damage as HP', 'bonus2 bHPDrainRate,100,5;'),
        ('ATK +22%', 'bonus bAtkRate,22;'),
        ('Attacks have an 8% chance to feed for 5 seconds: AGI +8 and ATK +8%',
         'autobonus "{ bonus bAgi,8; bonus bAtkRate,8; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_TWOHANDQUICKEN; }";'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 140}),
    Unique(61403, 'Keening Rod', 1617, 78, [], 'It hums a dirge for every hurt its bearer takes.', [
        ('INT +2, Max HP +8%', 'bonus bInt,2; bonus bMaxHPrate,8;'),
        ('Damage taken from melee attacks -8%', 'bonus bNearAtkDef,8;'),
        ('Resistance to Silence and Sleep +30%', 'bonus2 bResEff,Eff_Silence,3000; bonus2 bResEff,Eff_Sleep,3000;'),
        ('When hit, 8% chance to keen for 5 seconds: damage taken from melee attacks -15% and MDEF +10',
         'autobonus2 "{ bonus bNearAtkDef,15; bonus bMdef,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_GUARD; }";'),
    ], [(6, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61404, "Crawler's Carapace", 2103, 77, [], 'The crawler that wore it first still wants it back.', [
        ('DEF +2, Max HP +4%', 'bonus bDef,2; bonus bMaxHPrate,4;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('Damage taken from Fish and Undead monsters -10%',
         'bonus2 bSubRace,RC_Fish,10; bonus2 bSubRace,RC_Undead,10;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('When hit, 8% chance to hunker down for 5 seconds: DEF +15 and damage taken from Water attacks -10%',
         'autobonus2 "{ bonus bDef,15; bonus2 bSubEle,Ele_Water,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61405, 'Salt-Crusted Cloak', 2503, 79, [], 'It crackles like frost when its wearer moves.', [
        ('Max HP +5%, FLEE +8', 'bonus bMaxHPrate,5; bonus bFlee,8;'),
        ('Resistance to Blind +30%', 'bonus2 bResEff,Eff_Blind,3000;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('Max HP +7%', 'bonus bMaxHPrate,7;'),
        ('When hit, 8% chance to crackle like frost for 5 seconds: FLEE +15 and damage taken from Water attacks -15%',
         'autobonus2 "{ bonus bFlee,15; bonus2 bSubEle,Ele_Water,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_INCAGILITY; }";'),
    ], [(1, 900, 1800), (22, 30, 60), (21, 10, 16)], exclusive=True),
    Unique(61406, 'Inkwake Bow', 1715, 79, [], 'Its shots leave a cloud of ink for its archer to hide behind.', [
        ('DEX +2, Max HP +8%', 'bonus bDex,2; bonus bMaxHPrate,8;'),
        ('Damage taken from ranged physical attacks -10%', 'bonus bLongAtkDef,10;'),
        ('Attacks have a 10% chance to Blind the target', 'bonus2 bAddEff,Eff_Blind,1000;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Attacks have an 8% chance to leave an ink cloud for 5 seconds: FLEE +20 and damage taken from ranged '
         'physical attacks -15%',
         'autobonus "{ bonus bFlee,20; bonus bLongAtkDef,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_INCAGILITY; '
         '}";'),
    ], [(4, 12, 24), (1, 900, 1800), (22, 30, 60)], exclusive=True),
    Unique(61407, "Bosun's Cutlass", 1135, 80, [], 'He kept the crew in line with it, and he still does.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('Damage against Undead and Fish monsters +15%',
         'bonus2 bAddRace,RC_Undead,15; bonus2 bAddRace,RC_Fish,15;'),
        ('Attacks have a 10% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,1000;'),
        ('ATK +10%, Bash damage +20%', 'bonus bAtkRate,10; bonus2 bSkillAtk,"SM_BASH",20;'),
        ('Attacks have an 8% chance to call all hands for 5 seconds: STR +10 and HIT +15',
         'autobonus "{ bonus bStr,10; bonus bHit,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_LOUD; }";'),
    ], [(3, 12, 24), (17, 60, 120), (5, 12, 24)], exclusive=True, stats={'Attack': 190}),
    # The Ashen Cathedral (npc/custom/act4.txt): the Charred Monks drop the wraps, the Cinder Nuns the psalter, the
    # Flagellants the hair shirt, the Soot Gargoyles the cloak and the Relic Keepers the shield. The Pyre Abbot drops
    # the vestment and the Bellwarden the maul.
    Unique(61408, 'Cinderfist Wraps', 1807, 79, [], 'The bandages smolder but never burn through.', [
        ('STR +2, AGI +2, ATK +10', 'bonus bStr,2; bonus bAgi,2; bonus bBaseAtk,10;'),
        ('Triple Attack damage +15%', 'bonus2 bSkillAtk,"MO_TRIPLEATTACK",15;'),
        ('Attacks have a 10% chance to cast Fire Bolt Lv 5 on the target',
         'bonus3 bAutoSpell,"MG_FIREBOLT",5,100;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 145}),
    Unique(61409, 'Ashen Psalter', 1551, 78, [], 'Its pages are ash, and the hymns are still legible.', [
        ('INT +3, Max SP +5%', 'bonus bInt,3; bonus bMaxSPrate,5;'),
        ('Healing skills +10%', 'bonus bHealPower,10;'),
        ('Resistance to Blind and Curse +30%', 'bonus2 bResEff,Eff_Blind,3000; bonus2 bResEff,Eff_Curse,3000;'),
        ('MATK +12%', 'bonus bMatkRate,12;'),
        ('Heal has an 8% chance to chant for 5 seconds: healing skills +15% and cast time -10%',
         'autobonus3 "{ bonus bHealPower,15; bonus bCastrate,-10; }",80,5000,"AL_HEAL","{ specialeffect2 '
         'EF_MAGNIFICAT; }";'),
    ], [(6, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61410, "Penitent's Hair Shirt", 2323, 80, [], 'It itches, and its wearer is glad of it.', [
        ('VIT +2, Max HP +6%', 'bonus bVit,2; bonus bMaxHPrate,6;'),
        ('Damage taken from Undead and Demon monsters -10%',
         'bonus2 bSubRace,RC_Undead,10; bonus2 bSubRace,RC_Demon,10;'),
        ('Natural HP recovery +20%', 'bonus bHPrecovRate,20;'),
        ('Max HP +19%', 'bonus bMaxHPrate,19;'),
        ('When hit, 8% chance to mortify the flesh for 5 seconds: ATK +10% and VIT +10',
         'autobonus2 "{ bonus bAtkRate,10; bonus bVit,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_POTION_BERSERK; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61411, 'Sootwing Cloak', 2503, 80, [], 'Shake it and a little smoke comes out.', [
        ('DEX +2, FLEE +6', 'bonus bDex,2; bonus bFlee,6;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('Ranged physical damage +5%', 'bonus bLongAtkRate,5;'),
        ('Max HP +9%', 'bonus bMaxHPrate,9;'),
        ('When hit, 8% chance to billow smoke for 3 seconds: FLEE +25 and ranged physical damage +10%',
         'autobonus2 "{ bonus bFlee,25; bonus bLongAtkRate,10; }",80,3000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_INCAGILITY; }";'),
    ], [(7, 12, 24), (22, 30, 60), (21, 10, 16)], exclusive=True),
    Unique(61412, 'Reliquary Shield', 2105, 81, [], 'Something holy rattles inside it.', [
        ('DEF +2, Max HP +4%', 'bonus bDef,2; bonus bMaxHPrate,4;'),
        ('Damage taken from Undead and Demon monsters -10%',
         'bonus2 bSubRace,RC_Undead,10; bonus2 bSubRace,RC_Demon,10;'),
        ('Resistance to Curse and Stone Curse +30%', 'bonus2 bResEff,Eff_Curse,3000; bonus2 bResEff,Eff_Stone,3000;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('When hit, 8% chance for the relic to stir for 5 seconds: damage taken from Shadow and Undead attacks -20%',
         'autobonus2 "{ bonus2 bSubEle,Ele_Dark,20; bonus2 bSubEle,Ele_Undead,20; }",80,5000,BF_WEAPON|BF_MAGIC,"{ '
         'specialeffect2 EF_MAGNIFICAT; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61413, "Pyre Abbot's Vestment", 2321, 82, [], 'Warm to the touch, always.', [
        ('INT +2, Max SP +8%', 'bonus bInt,2; bonus bMaxSPrate,8;'),
        ('Fire magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Fire,10;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('Max HP +9%', 'bonus bMaxHPrate,9;'),
        ('When hit, 8% chance to stoke the pyre for 5 seconds: MDEF +15 and damage taken from Fire attacks -20%',
         'autobonus2 "{ bonus bMdef,15; bonus2 bSubEle,Ele_Fire,20; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_GUARD; }";'),
    ], [(6, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61414, "Bellwarden's Maul", 1529, 82, [], 'Every blow rings, and the dead come to hear it.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('Damage against Undead and Demon monsters +12%',
         'bonus2 bAddRace,RC_Undead,12; bonus2 bAddRace,RC_Demon,12;'),
        ('Attacks have a 10% chance to Blind the target', 'bonus2 bAddEff,Eff_Blind,1000;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ('Attacks have a 10% chance to cast Holy Light on the target',
         'bonus3 bAutoSpell,"AL_HOLYLIGHT",1,100;'),
    ], [(3, 12, 24), (17, 60, 120), (5, 12, 24)], exclusive=True, stats={'Attack': 185}),
    # The Damned City (npc/custom/act4.txt): the Damned Sellswords drop the greatblade, the Gate Hounds the collar, the
    # Hell's Jesters the cap and the Ash Duelists the dirk. The Iron Turnkey drops the gauntlets, the Painted
    # Duchess the wand and the Pit Champion the axe.
    Unique(61415, "Sellsword's Greatblade", 1116, 81, [], 'Paid for twice, and it remembers both buyers.', [
        ('STR +2, ATK +12', 'bonus bStr,2; bonus bBaseAtk,12;'),
        ('Damage against Demon and Undead monsters +12%',
         'bonus2 bAddRace,RC_Demon,12; bonus2 bAddRace,RC_Undead,12;'),
        ('Attacks have a 10% chance to make the target bleed', 'bonus2 bAddEff,Eff_Bleeding,1000;'),
        ('ATK +21%', 'bonus bAtkRate,21;'),
        ('Attacks have an 8% chance to earn the fee for 5 seconds: critical damage +20% and ATK +5%',
         'autobonus "{ bonus bCritAtkRate,20; bonus bAtkRate,5; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_POTION_BERSERK; }";'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 200}),
    Unique(61416, "Gatechain Collar", 2601, 80, [], 'The tag reads a name no one should say aloud.', [
        ('AGI +2, Max HP +4%', 'bonus bAgi,2; bonus bMaxHPrate,4;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('ASPD +3%', 'bonus bAspdRate,3;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('When hit, 8% chance to bare its teeth for 5 seconds: ASPD +10% and damage taken from Fire attacks -15%',
         'autobonus2 "{ bonus bAspdRate,10; bonus2 bSubEle,Ele_Fire,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ '
         'specialeffect2 EF_TWOHANDQUICKEN; }";'),
    ], [(4, 12, 24), (1, 900, 1800), (22, 30, 60)], exclusive=True),
    Unique(61417, "Jester's Cap", 5003, 82, [], 'Its bells jingle a beat after its wearer moves.', [
        ('LUK +3, Perfect Dodge +3', 'bonus bLuk,3; bonus bFlee2,3;'),
        ('Resistance to Curse and Confusion +30%',
         'bonus2 bResEff,Eff_Curse,3000; bonus2 bResEff,Eff_Confusion,3000;'),
        ('Critical +5', 'bonus bCritical,5;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('Attacks have an 8% chance to pull a prank for 5 seconds: LUK +15 and Perfect Dodge +10',
         'autobonus "{ bonus bLuk,15; bonus bFlee2,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(8, 12, 24), (22, 30, 60), (21, 10, 16)], exclusive=True),
    Unique(61418, "Ash Duelist's Dirk", 1208, 84, [], 'It has never once been the second to strike.', [
        ('DEX +2, AGI +2, HIT +10', 'bonus bDex,2; bonus bAgi,2; bonus bHit,10;'),
        ('Critical damage +10%', 'bonus bCritAtkRate,10;'),
        ('Damage taken from ranged physical attacks -8%', 'bonus bLongAtkDef,8;'),
        ('ATK +16%', 'bonus bAtkRate,16;'),
        ('Attacks have an 8% chance to riposte for 5 seconds: ASPD +15% and FLEE +15',
         'autobonus "{ bonus bAspdRate,15; bonus bFlee,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_TWOHANDQUICKEN; '
         '}";'),
    ], [(4, 12, 24), (17, 60, 120), (7, 12, 24)], exclusive=True, stats={'Attack': 140}),
    Unique(61419, "Turnkey's Gauntlets", 2604, 83, [], 'The keys on them open nothing anyone wants opened.', [
        ('VIT +2, DEF +1', 'bonus bVit,2; bonus bDef,1;'),
        ('Damage taken from Demon and Undead monsters -10%',
         'bonus2 bSubRace,RC_Demon,10; bonus2 bSubRace,RC_Undead,10;'),
        ('Resistance to Stun +30%', 'bonus2 bResEff,Eff_Stun,3000;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('When hit, 8% chance to bar the door for 5 seconds: DEF +15 and VIT +10',
         'autobonus2 "{ bonus bDef,15; bonus bVit,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61420, "Duchess's Painted Wand", 1604, 84, [], 'Behind it, her smile is always the same.', [
        ('INT +3, Max SP +5%', 'bonus bInt,3; bonus bMaxSPrate,5;'),
        ('Cast time -6%', 'bonus bCastrate,-6;'),
        ('Damage taken from Ghost attacks -10%', 'bonus2 bSubEle,Ele_Ghost,10;'),
        ('MATK +1%', 'bonus bMatkRate,1;'),
        ('Spells have an 8% chance to smile sweetly for 5 seconds: Ghost magic damage +20% and INT +5',
         'autobonus "{ bonus2 bMagicAtkEle,Ele_Ghost,20; bonus bInt,5; }",80,5000,BF_MAGIC,"{ specialeffect2 '
         'EF_ENERGYCOAT; }";'),
    ], [(6, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61421, "Executioner's Axe", 1360, 85, [], 'Heavy enough that it rarely needs a second swing.', [
        ('STR +3, ATK +18', 'bonus bStr,3; bonus bBaseAtk,18;'),
        ('Critical +6, Critical damage +10%', 'bonus bCritical,6; bonus bCritAtkRate,10;'),
        ('Damage against Demon and Undead monsters +10%',
         'bonus2 bAddRace,RC_Demon,10; bonus2 bAddRace,RC_Undead,10;'),
        ('ATK +10%', 'bonus bAtkRate,10;'),
        ('Attacks have an 8% chance to take the head for 5 seconds: critical damage +25% and damage against Large '
         'monsters +10%',
         'autobonus "{ bonus bCritAtkRate,25; bonus2 bAddSize,Size_Large,10; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_POTION_BERSERK; }";'),
    ], [(3, 12, 24), (17, 60, 120), (5, 12, 24)], exclusive=True, stats={'Attack': 215}),
    # The Burning Deep (npc/custom/act4.txt): the Hellfire Mules drop the horseshoes, the Forge Bulls the lance, the
    # Slag Constructs the hauberk and the Magma Sprites the wand. The Slagforged Colossus drops the bulwark and the
    # Slag Wyrm the bow.
    Unique(61422, 'Hellfire Horseshoes', 2405, 80, [], 'They leave little burning prints for a while.', [
        ('AGI +2, FLEE +6', 'bonus bAgi,2; bonus bFlee,6;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('Max HP +13%', 'bonus bMaxHPrate,13;'),
        ('When hit, 10% chance to cast Fire Ball Lv 5 on the attacker',
         'bonus3 bAutoSpellWhenHit,"MG_FIREBALL",5,100;'),
    ], [(4, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61423, 'Bullhorn Lance', 1460, 81, [], 'Ground from a horn that was still attached at the time.', [
        ('STR +2, ATK +12', 'bonus bStr,2; bonus bBaseAtk,12;'),
        ('Damage against Fire monsters +12%', 'bonus2 bAddEle,Ele_Fire,12;'),
        ('Attacks have a 10% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,1000;'),
        ('ATK +20%', 'bonus bAtkRate,20;'),
        ('Attacks have a 10% chance to cast Spear Boomerang Lv 5 on the target',
         'bonus3 bAutoSpell,"KN_SPEARBOOMERANG",5,100;'),
    ], [(3, 12, 24), (17, 60, 120), (5, 12, 24)], exclusive=True, stats={'Attack': 200}),
    Unique(61424, 'Slagplate Hauberk', 2314, 82, [], 'Still warm from the furnace, and it never quite cools.', [
        ('VIT +2, DEF +2', 'bonus bVit,2; bonus bDef,2;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('Damage taken from ranged physical attacks -8%', 'bonus bLongAtkDef,8;'),
        ('Max HP +19%', 'bonus bMaxHPrate,19;'),
        ('When hit, 8% chance to harden for 5 seconds: DEF +15 and damage taken from Fire attacks -15%',
         'autobonus2 "{ bonus bDef,15; bonus2 bSubEle,Ele_Fire,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_STEELBODY; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61425, 'Magmaheart Wand', 1610, 81, [], 'Its core glows brighter the angrier its holder gets.', [
        ('INT +3, Max SP +5%', 'bonus bInt,3; bonus bMaxSPrate,5;'),
        ('Fire magic damage +12%', 'bonus2 bMagicAtkEle,Ele_Fire,12;'),
        ('Cast time -5%', 'bonus bCastrate,-5;'),
        ('Spells have an 8% chance to erupt for 5 seconds: Fire magic damage +20% and MATK +5%',
         'autobonus "{ bonus2 bMagicAtkEle,Ele_Fire,20; bonus bMatkRate,5; }",80,5000,BF_MAGIC,"{ specialeffect2 '
         'EF_ENERGYCOAT; }";'),
    ], [(6, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61426, 'Slagforged Bulwark', 2103, 83, [], 'Hammered out of whatever the Colossus shed.', [
        ('DEF +3, Max HP +6%', 'bonus bDef,3; bonus bMaxHPrate,6;'),
        ('Damage taken from Fire attacks -15%', 'bonus2 bSubEle,Ele_Fire,15;'),
        ('Resistance to Stun +30%', 'bonus2 bResEff,Eff_Stun,3000;'),
        ('Max HP +4%', 'bonus bMaxHPrate,4;'),
        ('When hit, 8% chance to glow red for 5 seconds: Max HP +10% and damage taken from Fire attacks -15%',
         'autobonus2 "{ bonus bMaxHPrate,10; bonus2 bSubEle,Ele_Fire,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ '
         'specialeffect2 EF_STEELBODY; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61427, 'Serpentfire Bow', 1705, 84, [], 'The string hisses when it is drawn.', [
        ('DEX +3, ATK +12', 'bonus bDex,3; bonus bBaseAtk,12;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Attacks have a 10% chance to cast Fire Bolt Lv 5 on the target', 'bonus3 bAutoSpell,"MG_FIREBOLT",5,200;'),
        ('ATK +13%', 'bonus bAtkRate,13;'),
    ], [(7, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 160}),
    # The Pale Throne (npc/custom/act4.txt): the Keening Dowagers drop the brooch, the Throne Guards the saber and the
    # Pallid Shades the mantle. The Pale Chamberlain drops the katar.
    Unique(61428, "Matron's Jet Brooch", 2605, 85, [], 'Pinned over a heart that stopped long ago.', [
        ('INT +2, Max SP +5%', 'bonus bInt,2; bonus bMaxSPrate,5;'),
        ('Damage taken from Shadow attacks -10%', 'bonus2 bSubEle,Ele_Dark,10;'),
        ('Resistance to Silence +30%', 'bonus2 bResEff,Eff_Silence,3000;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('When hit by magic, 8% chance to keep vigil for 5 seconds: MDEF +15 and INT +10',
         'autobonus2 "{ bonus bMdef,15; bonus bInt,10; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_GUARD; '
         '}";'),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)], exclusive=True),
    Unique(61429, "Throne Guard's Saber", 1125, 85, [], 'It still salutes when a king walks by.', [
        ('STR +2, ATK +12', 'bonus bStr,2; bonus bBaseAtk,12;'),
        ('Damage against Undead and Demon monsters +12%',
         'bonus2 bAddRace,RC_Undead,12; bonus2 bAddRace,RC_Demon,12;'),
        ('Attacks have a 10% chance to Silence the target', 'bonus2 bAddEff,Eff_Silence,1000;'),
        ('ATK +21%', 'bonus bAtkRate,21;'),
        ('Attacks have an 8% chance to stand guard for 5 seconds: ATK +10% and DEF +10',
         'autobonus "{ bonus bAtkRate,10; bonus bDef,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_GUARD; }";'),
    ], [(3, 12, 24), (17, 60, 120), (5, 12, 24)], exclusive=True, stats={'Attack': 175}),
    Unique(61430, 'Griefwoven Mantle', 2307, 84, [], 'Woven from sorrow, and heavier on bad days.', [
        ('VIT +2, Max HP +6%', 'bonus bVit,2; bonus bMaxHPrate,6;'),
        ('Damage taken from Ghost attacks -10%', 'bonus2 bSubEle,Ele_Ghost,10;'),
        ('Resistance to Curse +30%', 'bonus2 bResEff,Eff_Curse,3000;'),
        ('Max HP +17%', 'bonus bMaxHPrate,17;'),
        ('When hit, 8% chance to grieve for 5 seconds: damage taken from Undead and Demon monsters -15%',
         'autobonus2 "{ bonus2 bSubRace,RC_Undead,15; bonus2 bSubRace,RC_Demon,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ '
         'specialeffect2 EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61431, "Chamberlain's Katar", 1250, 86, [], 'It opens letters, and throats, with the same care.', [
        ('AGI +2, ATK +15', 'bonus bAgi,2; bonus bBaseAtk,15;'),
        ('Critical +6, Critical damage +10%', 'bonus bCritical,6; bonus bCritAtkRate,10;'),
        ('Attacks have a 10% chance to drain 5% of their damage as HP', 'bonus2 bHPDrainRate,100,5;'),
        ('ATK +18%', 'bonus bAtkRate,18;'),
        ('Attacks have an 8% chance to open the letter for 5 seconds: Critical +10 and AGI +10',
         'autobonus "{ bonus bCritical,10; bonus bAgi,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(4, 12, 24), (17, 60, 120), (8, 12, 24)], exclusive=True, stats={'Attack': 175}),
    # Windscar Heights and Cloudbreak Ridge (npc/custom/act5.txt): the Storm Harpies drop the hood, the Thundergoats the
    # knuckles, the Cliffhoofs the sandals and the Thunderbeaks the fiddle. The Thunderhead Owl drops the monocle and the
    # Squall Strider the axe. The Gale Spirits drop none, since they also roam the Allfather's Temple.
    Unique(61432, 'Harpy-Feather Hood', 2502, 87, [], 'It ruffles in a wind no one else can feel.', [
        ('AGI +2, FLEE +8', 'bonus bAgi,2; bonus bFlee,8;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('Ranged physical damage +5%', 'bonus bLongAtkRate,5;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('When hit, 8% chance to take wing for 5 seconds: FLEE +20 and AGI +10',
         'autobonus2 "{ bonus bFlee,20; bonus bAgi,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_INCAGILITY; '
         '}";'),
    ], [(4, 12, 24), (22, 30, 60), (21, 10, 16)], exclusive=True),
    Unique(61433, 'Ramhorn Knuckles', 1805, 88, [], 'Headbutting was never an option, so these will have to do.', [
        ('STR +2, ATK +12', 'bonus bStr,2; bonus bBaseAtk,12;'),
        ('Damage against Water monsters +12%', 'bonus2 bAddEle,Ele_Water,12;'),
        ('Attacks have a 10% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,1000;'),
        ('ATK +20%', 'bonus bAtkRate,20;'),
        ('Attacks have an 8% chance to lower the horns for 5 seconds: ATK +10% and damage against Brute monsters +15%',
         'autobonus "{ bonus bAtkRate,10; bonus2 bAddRace,RC_Brute,15; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_POTION_BERSERK; }";'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 165}),
    Unique(61434, 'Cliffhoof Sandals', 2401, 89, [], 'Surefooted on any ledge, and smug about it.', [
        ('VIT +2, Max HP +6%', 'bonus bVit,2; bonus bMaxHPrate,6;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('FLEE +6', 'bonus bFlee,6;'),
        ('Max HP +12%', 'bonus bMaxHPrate,12;'),
        ("When hit, 8% chance to find your footing for 5 seconds: FLEE +15, and you can't be knocked back",
         'autobonus2 "{ bonus bNoKnockback; bonus bFlee,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_GUARD; '
         '}";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61435, 'Thunderbeak Fiddle', 1901, 88, [], 'Every note ends in a crack of thunder.', [
        ('DEX +2, INT +2', 'bonus bDex,2; bonus bInt,2;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Attacks have a 20% chance to cast Lightning Bolt Lv 5 on the target',
         'bonus3 bAutoSpell,"MG_LIGHTNINGBOLT",5,200;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
    ], [(7, 12, 24), (17, 60, 120), (6, 12, 24)], exclusive=True, stats={'Attack': 150}),
    Unique(61436, 'Thunderhead Monocle', 2204, 88, [], 'The owl saw everything through it, and so will you.', [
        ('DEX +3, HIT +10', 'bonus bDex,3; bonus bHit,10;'),
        ('Critical +5', 'bonus bCritical,5;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('Max HP +19%', 'bonus bMaxHPrate,19;'),
        ("Attacks have an 8% chance to see with the owl's eye for 5 seconds: DEX +10 and HIT +15",
         'autobonus "{ bonus bDex,10; bonus bHit,15; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(7, 12, 24), (22, 30, 60), (21, 10, 16)], exclusive=True),
    Unique(61437, 'Squallcleaver', 1301, 89, [], 'It howls on the downswing.', [
        ('STR +3, ATK +18', 'bonus bStr,3; bonus bBaseAtk,18;'),
        ('ASPD +5%', 'bonus bAspdRate,5;'),
        ('Attacks are Wind element', 'bonus bAtkEle,Ele_Wind;'),
        ('ATK +13%', 'bonus bAtkRate,13;'),
        ('Attacks have a 10% chance to cast Jupitel Thunder Lv 5 on the target',
         'bonus3 bAutoSpell,"WZ_JUPITEL",5,100;'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 200}),
    # Rimeholt (npc/custom/act5.txt): the Frost Trolls drop the chain, the Hoarfrost Wraiths the shroud, the Rime Giants
    # the coat, the Frost Hags the staff and the Rime Mammoths the trident. The Frostvein Mineral drops the earring, the
    # Rimemane Prowler the jamadhar and the Fimbul Shade the circlet. The Rime Shards drop none, since there are the
    # fewest of them among the regular monsters, and neither do the Snow Maidens, which drop Rimeholt's chase card.
    Unique(61438, 'Troll-Knuckle Chain', 1520, 89, [], 'The troll used it to knock on doors, once.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('Damage against Water monsters (and frozen ones) +12%', 'bonus2 bAddEle,Ele_Water,12;'),
        ('Attacks have a 10% chance to freeze the target', 'bonus2 bAddEff,Eff_Freeze,1000;'),
        ('ATK +19%', 'bonus bAtkRate,19;'),
        ('Attacks have an 8% chance to come knocking for 5 seconds: ATK +10% and damage against Formless and Brute '
         'monsters '
         '+10%',
         'autobonus "{ bonus bAtkRate,10; bonus2 bAddRace,RC_Formless,10; bonus2 bAddRace,RC_Brute,10; '
         '}",80,5000,BF_WEAPON,"{ specialeffect2 EF_POTION_BERSERK; }";'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 170}),
    Unique(61439, 'Hoarfrost Shroud', 2506, 90, [], 'It frosts over whenever someone talks about you.', [
        ('AGI +2, FLEE +10', 'bonus bAgi,2; bonus bFlee,10;'),
        ('Damage taken from Water attacks -12%', 'bonus2 bSubEle,Ele_Water,12;'),
        ('Damage taken from Demon and Formless monsters -8%',
         'bonus2 bSubRace,RC_Demon,8; bonus2 bSubRace,RC_Formless,8;'),
        ('Max HP +9%', 'bonus bMaxHPrate,9;'),
        ('When hit, 8% chance to frost over for 5 seconds: MDEF +15 and damage taken from Water attacks -15%',
         'autobonus2 "{ bonus bMdef,15; bonus2 bSubEle,Ele_Water,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_GUARD; }";'),
    ], [(4, 12, 24), (22, 30, 60), (21, 10, 16)], exclusive=True),
    Unique(61440, 'Rimehide Coat', 2304, 91, [], 'Cut from a giant who never noticed.', [
        ('VIT +3, Max HP +8%', 'bonus bVit,3; bonus bMaxHPrate,8;'),
        ('DEF +3', 'bonus bDef,3;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('Max HP +11%', 'bonus bMaxHPrate,11;'),
        ('When hit, 8% chance to ice over for 5 seconds: DEF +15 and immune to Freeze',
         'autobonus2 "{ bonus bDef,15; bonus2 bResEff,Eff_Freeze,10000; }",80,5000,BF_WEAPON|BF_MAGIC,"{ '
         'specialeffect2 EF_STEELBODY; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61441, 'Hagthorn Staff', 1608, 90, [], 'Stir with it and the pot freezes solid.', [
        ('INT +3, Max SP +5%', 'bonus bInt,3; bonus bMaxSPrate,5;'),
        ('Water magic damage +12%', 'bonus2 bMagicAtkEle,Ele_Water,12;'),
        ('Cast time -5%', 'bonus bCastrate,-5;'),
        ('Spells have an 8% chance to stir the pot for 5 seconds: Water magic damage +20% and cast time -10%',
         'autobonus "{ bonus2 bMagicAtkEle,Ele_Water,20; bonus bCastrate,-10; }",80,5000,BF_MAGIC,"{ specialeffect2 '
         'EF_ENERGYCOAT; }";'),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)], exclusive=True),
    Unique(61442, 'Tuskbreaker Trident', 1461, 91, [], 'Three points, for the mammoth that has everything.', [
        ('STR +2, ATK +15', 'bonus bStr,2; bonus bBaseAtk,15;'),
        ('Damage against Large monsters +10%', 'bonus2 bAddSize,Size_Large,10;'),
        ('Attacks have a 10% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,1000;'),
        ('ATK +19%', 'bonus bAtkRate,19;'),
        ('Attacks have an 8% chance to break a tusk for 5 seconds: damage against Large monsters +15% and ATK +5%',
         'autobonus "{ bonus2 bAddSize,Size_Large,15; bonus bAtkRate,5; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_POTION_BERSERK; }";'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 175}),
    Unique(61443, 'Frostvein Earring', 2622, 90, [], 'A chip of the living vein, still humming.', [
        ('INT +2, DEX +2', 'bonus bInt,2; bonus bDex,2;'),
        ('Cast time -5%', 'bonus bCastrate,-5;'),
        ('Max SP +6%', 'bonus bMaxSPrate,6;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Spells have an 8% chance to hum for 5 seconds: INT +10 and Max SP +10%',
         'autobonus "{ bonus bInt,10; bonus bMaxSPrate,10; }",80,5000,BF_MAGIC,"{ specialeffect2 EF_ENERGYCOAT; }";'),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)], exclusive=True),
    Unique(61444, 'Rimemane Jamadhar', 1255, 91, [], 'Its edges come back from every cut a little colder.', [
        ('AGI +3, Critical +6', 'bonus bAgi,3; bonus bCritical,6;'),
        ('ASPD +5%', 'bonus bAspdRate,5;'),
        ('Attacks have a 10% chance to make the target bleed', 'bonus2 bAddEff,Eff_Bleeding,1000;'),
        ('ATK +17%', 'bonus bAtkRate,17;'),
        ('Attacks have an 8% chance to pounce for 5 seconds: AGI +10 and critical damage +15%',
         'autobonus "{ bonus bAgi,10; bonus bCritAtkRate,15; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_TWOHANDQUICKEN; }";'),
    ], [(4, 12, 24), (17, 60, 120), (7, 12, 24)], exclusive=True, stats={'Attack': 175}),
    Unique(61445, 'Fimbulwinter Circlet', 2232, 93, [], 'Whoever wears it brings the long night with them.', [
        ('INT +3, MDEF +5', 'bonus bInt,3; bonus bMdef,5;'),
        ('Water magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Water,10;'),
        ('Damage taken from Water attacks -15%', 'bonus2 bSubEle,Ele_Water,15;'),
        ('Max HP +12%', 'bonus bMaxHPrate,12;'),
        ('Spells have an 8% chance to bring the long night for 5 seconds: Water magic damage +15% and MATK +5%',
         'autobonus "{ bonus2 bMagicAtkEle,Ele_Water,15; bonus bMatkRate,5; }",80,5000,BF_MAGIC,"{ specialeffect2 '
         'EF_ENERGYCOAT; }";'),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)], exclusive=True),
    # The Wyrm's Roost (npc/custom/act5.txt): the Roost Drakes drop the greatsword, the Venom Wyrms the bow, the Roost
    # Wyrmlings the dirk and the Goldscale Drakes the buckler. The Greenscale Clutchkeeper drops the mantle and the
    # Thrice-Crowned Wyrm the sallet. The Roost Tyrants drop none, since they drop the Roost's chase card.
    Unique(61446, 'Drakeflame Greatsword', 1158, 92, [], 'Still warm from the last breath it caught.', [
        ('STR +3, ATK +18', 'bonus bStr,3; bonus bBaseAtk,18;'),
        ('Damage against Earth monsters +12%', 'bonus2 bAddEle,Ele_Earth,12;'),
        ('Attacks are Fire element', 'bonus bAtkEle,Ele_Fire;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ("Attacks have an 8% chance to catch a dragon's breath for 5 seconds: STR +8 and damage against Earth monsters "
         '+15%',
         'autobonus "{ bonus bStr,8; bonus2 bAddEle,Ele_Earth,15; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_POTION_BERSERK; }";'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 215}),
    Unique(61447, 'Venomscale Bow', 1705, 93, [], 'Strung with sinew that never quite stops dripping.', [
        ('DEX +3, ATK +10', 'bonus bDex,3; bonus bBaseAtk,10;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Attacks have a 10% chance to poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('ATK +17%', 'bonus bAtkRate,17;'),
        ('Attacks have an 8% chance to drip venom for 5 seconds: ranged physical damage +10% and DEX +10',
         'autobonus "{ bonus bLongAtkRate,10; bonus bDex,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(7, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 165}),
    Unique(61448, 'Hatchling-Tooth Dirk', 1211, 91, [], 'A milk tooth, by a dragon\'s measure.', [
        ('AGI +2, Critical +6', 'bonus bAgi,2; bonus bCritical,6;'),
        ('Damage against Dragon monsters +10%', 'bonus2 bAddRace,RC_Dragon,10;'),
        ('ASPD +4%', 'bonus bAspdRate,4;'),
        ('ATK +17%', 'bonus bAtkRate,17;'),
        ('Attacks have an 8% chance to teethe for 5 seconds: damage against Dragon monsters +20% and ASPD +5%',
         'autobonus "{ bonus2 bAddRace,RC_Dragon,20; bonus bAspdRate,5; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_TWOHANDQUICKEN; }";'),
    ], [(4, 12, 24), (17, 60, 120), (7, 12, 24)], exclusive=True, stats={'Attack': 125}),
    Unique(61449, 'Goldscale Buckler', 2104, 93, [], 'Each scale was polished by a drake with nothing else to do.', [
        ('VIT +2, DEF +2', 'bonus bVit,2; bonus bDef,2;'),
        ('Damage taken from Dragon monsters -10%', 'bonus2 bSubRace,RC_Dragon,10;'),
        ('Damage taken from Holy attacks -10%', 'bonus2 bSubEle,Ele_Holy,10;'),
        ('Max HP +11%', 'bonus bMaxHPrate,11;'),
        ('When hit, 8% chance to gleam for 5 seconds: DEF +15 and damage taken from Dragon monsters -15%',
         'autobonus2 "{ bonus bDef,15; bonus2 bSubRace,RC_Dragon,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61450, "Broodmother's Mantle", 2505, 93, [], 'It still tries to tuck you in at night.', [
        ('VIT +2, Max HP +6%', 'bonus bVit,2; bonus bMaxHPrate,6;'),
        ('Damage taken from Earth attacks -12%', 'bonus2 bSubEle,Ele_Earth,12;'),
        ('Damage taken from Dragon monsters -8%', 'bonus2 bSubRace,RC_Dragon,8;'),
        ('Max HP +7%', 'bonus bMaxHPrate,7;'),
        ('When hit, 8% chance to be tucked in for 5 seconds: Max HP +8% and damage taken from Earth attacks -15%',
         'autobonus2 "{ bonus bMaxHPrate,8; bonus2 bSubEle,Ele_Earth,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ '
         'specialeffect2 EF_STEELBODY; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61451, 'Thrice-Crowned Sallet', 2230, 95, [], 'Three heads, and the wyrm still lost to one.', [
        ('STR +2, VIT +2', 'bonus bStr,2; bonus bVit,2;'),
        ('Damage taken from Fire, Water and Wind attacks -6%',
         'bonus2 bSubEle,Ele_Fire,6; bonus2 bSubEle,Ele_Water,6; bonus2 bSubEle,Ele_Wind,6;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('Max HP +13%', 'bonus bMaxHPrate,13;'),
        ('When hit, 8% chance to raise three heads for 5 seconds: STR +5, VIT +5 and DEF +5',
         'autobonus2 "{ bonus bStr,5; bonus bVit,5; bonus bDef,5; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_LOUD; }";'),
    ], [(3, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True, look=2228),
    # The Allfather's Temple (npc/custom/act5.txt): the Einherjar Thralls drop the collar, the Shieldmaidens the shield,
    # the Storm Spirits the robe, the Runeblades the sword and the Temple Heralds the helm. The Valhall Warden drops the
    # gauntlets, the Fallen Valkyrie the lance and the Hlidskjalf Watcher the cape. The Valkyrie Sentinels drop none,
    # since they also guard the Hall of the Slain, and neither do the Gale Spirits, which also roam Windscar Heights. The
    # Greedwolves drop none, since they drop the Temple's chase card.
    Unique(61452, "Thrall's Iron Collar", 2626, 93, [], 'The chain was cut long ago, but the collar stayed.', [
        ('VIT +2, Max HP +6%', 'bonus bVit,2; bonus bMaxHPrate,6;'),
        ('Damage taken from Dark attacks -10%', 'bonus2 bSubEle,Ele_Dark,10;'),
        ('MDEF +3', 'bonus bMdef,3;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('When hit, 8% chance to strain at the chain for 5 seconds: VIT +10 and damage taken from Dark attacks -15%',
         'autobonus2 "{ bonus bVit,10; bonus2 bSubEle,Ele_Dark,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_STEELBODY; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61453, "Shieldmaiden's Rim", 2106, 94, [], 'Dented in every place a blow was meant to land.', [
        ('VIT +2, DEF +3', 'bonus bVit,2; bonus bDef,3;'),
        ('Damage taken from Demon and Angel monsters -10%',
         'bonus2 bSubRace,RC_Demon,10; bonus2 bSubRace,RC_Angel,10;'),
        ('Damage taken from Demi-Human monsters and players -8%', 'bonus2 bSubRace,RC_DemiHuman,8;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('When hit, 8% chance to raise the rim for 5 seconds: DEF +20 and damage taken from melee attacks -10%',
         'autobonus2 "{ bonus bDef,20; bonus bNearAtkDef,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_GUARD; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61454, 'Stormwoven Robe', 2322, 95, [], 'The hem crackles when you walk on carpet.', [
        ('INT +3, Max SP +6%', 'bonus bInt,3; bonus bMaxSPrate,6;'),
        ('Wind magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Wind,10;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('Spells have an 8% chance to crackle for 5 seconds: Wind magic damage +15% and cast time -10%',
         'autobonus "{ bonus2 bMagicAtkEle,Ele_Wind,15; bonus bCastrate,-10; }",80,5000,BF_MAGIC,"{ specialeffect2 '
         'EF_ENERGYCOAT; }";'),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)], exclusive=True),
    # The Saber's stats in the Haedonggum's look: the Haedonggum's own INT +3 doesn't fit a STR sword.
    Unique(61455, 'Runeblade Edge', 1126, 92, [], 'The runes along the fuller spell a word no one will say.', [
        ('STR +2, ATK +15', 'bonus bStr,2; bonus bBaseAtk,15;'),
        ('Damage against Angel and Demon monsters +12%',
         'bonus2 bAddRace,RC_Angel,12; bonus2 bAddRace,RC_Demon,12;'),
        ('Attacks have a 10% chance to Silence the target', 'bonus2 bAddEff,Eff_Silence,1000;'),
        ('ATK +20%', 'bonus bAtkRate,20;'),
        ('Attacks have an 8% chance for the runes to flare for 5 seconds: ATK +10% and damage against Angel and Demon '
         'monsters +10%',
         'autobonus "{ bonus bAtkRate,10; bonus2 bAddRace,RC_Angel,10; bonus2 bAddRace,RC_Demon,10; '
         '}",80,5000,BF_WEAPON,"{ specialeffect2 EF_MAGNIFICAT; }";'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, look=1128,
        stats={'Attack': 170}),
    Unique(61456, "Herald's Plumed Helm", 2229, 94, [], 'Its plume announces you before you arrive.', [
        ('STR +2, DEF +2', 'bonus bStr,2; bonus bDef,2;'),
        ('Damage taken from Angel and Demon monsters -10%',
         'bonus2 bSubRace,RC_Angel,10; bonus2 bSubRace,RC_Demon,10;'),
        ('Max HP +4%', 'bonus bMaxHPrate,4;'),
        ('Max HP +17%', 'bonus bMaxHPrate,17;'),
        ('When hit, 8% chance to announce your arrival for 5 seconds: STR +10 and DEF +10',
         'autobonus2 "{ bonus bStr,10; bonus bDef,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_LOUD; }";'),
    ], [(3, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61457, 'Valhall Gauntlets', 2624, 94, [], 'Worn by the hands that close the doors of the hall.', [
        ('DEX +2, INT +2', 'bonus bDex,2; bonus bInt,2;'),
        ('Heal effectiveness +8%', 'bonus bHealPower,8;'),
        ('Cast time -4%', 'bonus bCastrate,-4;'),
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Heal has an 8% chance to open the hall for 5 seconds: heal effectiveness +15% and SP cost -15%',
         'autobonus3 "{ bonus bHealPower,15; bonus bUseSPrate,-15; }",80,5000,"AL_HEAL","{ specialeffect2 '
         'EF_MAGNIFICAT; }";'),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)], exclusive=True),
    Unique(61458, "Fallen Valkyrie's Lance", 1411, 95, [], 'It still chooses who falls, just not for the Allfather.', [
        ('STR +3, ATK +18', 'bonus bStr,3; bonus bBaseAtk,18;'),
        ('Damage against Angel and Demon monsters +12%',
         'bonus2 bAddRace,RC_Angel,12; bonus2 bAddRace,RC_Demon,12;'),
        ('Attacks are Dark element', 'bonus bAtkEle,Ele_Dark;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ('Attacks have an 8% chance to choose who falls for 5 seconds: ATK +10% and damage against Boss monsters +15%',
         'autobonus "{ bonus bAtkRate,10; bonus2 bAddClass,Class_Boss,15; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_POTION_BERSERK; }";'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 220}),
    Unique(61459, 'Hlidskjalf Raven Cape', 2507, 96, [], 'Two feathers on it always point at what you missed.', [
        ('AGI +2, DEX +2', 'bonus bAgi,2; bonus bDex,2;'),
        ('Ranged physical damage +6%', 'bonus bLongAtkRate,6;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ('When hit, 8% chance for the ravens to warn you for 5 seconds: Perfect Dodge +10 and FLEE +10',
         'autobonus2 "{ bonus bFlee2,10; bonus bFlee,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_INCAGILITY; }";'),
    ], [(7, 12, 24), (22, 30, 60), (21, 10, 16)], exclusive=True),
    # The Einherjar Forge (npc/custom/act5.txt): the Einherjar Assassins drop the katar, the Smiths the mace, the
    # Archers the bow and the Priestesses the robe, and the Einherjar Warlord drops the claymore. The Knights drop none,
    # since they also guard the Hall of the Slain, and neither do the Sorceresses, which drop the Forge's chase card.
    Unique(61460, 'Einherjar Shadowfang', 1253, 96, [], 'Forged for a hand that was already dead.', [
        ('AGI +2, Critical +6', 'bonus bAgi,2; bonus bCritical,6;'),
        ('Damage against Demi-Human and Demon monsters +10%',
         'bonus2 bAddRace,RC_DemiHuman,10; bonus2 bAddRace,RC_Demon,10;'),
        ('Attacks have a 10% chance to poison the target', 'bonus2 bAddEff,Eff_Poison,1000;'),
        ('ATK +20%', 'bonus bAtkRate,20;'),
        ('Attacks have an 8% chance to strike from the shadows for 5 seconds: Critical +15 and damage against '
         'Demi-Human and Demon monsters +10%',
         'autobonus "{ bonus bCritical,15; bonus2 bAddRace,RC_DemiHuman,10; bonus2 bAddRace,RC_Demon,10; '
         '}",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(4, 12, 24), (17, 60, 120), (7, 12, 24)], exclusive=True, stats={'Attack': 160}),
    Unique(61461, 'Heartcoal Maul', 1520, 96, [], 'The coal in its head has burned since the first war.', [
        ('STR +3, ATK +15', 'bonus bStr,3; bonus bBaseAtk,15;'),
        ('Damage against Large monsters +10%', 'bonus2 bAddSize,Size_Large,10;'),
        ('Attacks are Fire element', 'bonus bAtkEle,Ele_Fire;'),
        ('ATK +15%', 'bonus bAtkRate,15;'),
        ('Attacks have an 8% chance to stoke the coal for 5 seconds: STR +10 and damage against Large monsters +10%',
         'autobonus "{ bonus bStr,10; bonus2 bAddSize,Size_Large,10; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_POTION_BERSERK; }";'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 165}),
    Unique(61462, 'Einherjar Arbalest', 1715, 96, [], 'Its string was wound from a Valkyrie\'s hair, or so they say.', [
        ('DEX +3, ATK +10', 'bonus bDex,3; bonus bBaseAtk,10;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Damage against Demon and Demi-Human monsters +10%',
         'bonus2 bAddRace,RC_Demon,10; bonus2 bAddRace,RC_DemiHuman,10;'),
        ('ATK +13%', 'bonus bAtkRate,13;'),
        ('Attacks have an 8% chance to loose a volley for 5 seconds: ranged physical damage +10% and damage against '
         'Demon and Demi-Human monsters +10%',
         'autobonus "{ bonus bLongAtkRate,10; bonus2 bAddRace,RC_Demon,10; bonus2 bAddRace,RC_DemiHuman,10; '
         '}",80,5000,BF_WEAPON,"{ specialeffect2 EF_SIGHT; }";'),
    ], [(7, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 170}),
    Unique(61463, "Priestess's Vigil Robe", 2326, 97, [], 'Woven for those who pray over the fallen all night.', [
        ('INT +2, DEX +2', 'bonus bInt,2; bonus bDex,2;'),
        ('Heal effectiveness +10%', 'bonus bHealPower,10;'),
        ('Damage taken from Dark attacks -10%', 'bonus2 bSubEle,Ele_Dark,10;'),
        ('Max HP +15%', 'bonus bMaxHPrate,15;'),
        ('When hit, 8% chance to pray for 5 seconds: heal effectiveness +15% and MDEF +10',
         'autobonus2 "{ bonus bHealPower,15; bonus bMdef,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_MAGNIFICAT; }";'),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)], exclusive=True),
    Unique(61464, "Warlord's Claymore", 1163, 98, [], 'It has led more charges than its owner has.', [
        ('STR +3, ATK +20', 'bonus bStr,3; bonus bBaseAtk,20;'),
        ('Damage against Demi-Human and Demon monsters +12%',
         'bonus2 bAddRace,RC_DemiHuman,12; bonus2 bAddRace,RC_Demon,12;'),
        ('ASPD +5%', 'bonus bAspdRate,5;'),
        ('ATK +13%', 'bonus bAtkRate,13;'),
        ('Attacks have an 8% chance to lead the charge for 5 seconds: STR +10 and ASPD +10%',
         'autobonus "{ bonus bStr,10; bonus bAspdRate,10; }",80,5000,BF_WEAPON,"{ specialeffect2 EF_LOUD; }";'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 225}),
    # The Poring King's Feast (npc/custom/ventures.txt): the Poring King drops the signet and the brooch.
    Unique(61465, "Poring King's Signet", 2601, 25, [], 'Sticky, warm, and it smells faintly of apples.', [
        ('VIT +1, Max HP +5%', 'bonus bVit,1; bonus bMaxHPrate,5;'),
        ('HP recovered from healing items +20%', 'bonus bAddItemHealRate,20;'),
        ('Attacks have an 8% chance to split off a Poring Kinglet that fights for you for 15 seconds (up to 2)',
         'autobonus "{}",80,1,BF_WEAPON|BF_MAGIC,EVENT;'),
        ('Kills have a 10% chance to gulp down the leftovers: restore 3% of Max HP', None),
    ], [(5, 5, 10), (1, 150, 300), (11, 20, 40)],
        event='callfunc "F_UniqueSummon", "@kinglets", 2, 31432, 15000;',
        kill='if (rand(100) < 10)\n\tpercentheal 3, 0;', exclusive=True),
    Unique(61466, 'Clutch-Shell Brooch', 2605, 25, [], 'A piece of Poring eggshell, still a little gooey.', [
        ('AGI +1, FLEE +5', 'bonus bAgi,1; bonus bFlee,5;'),
        ('Damage taken from Water and Poison attacks -10%',
         'bonus2 bSubEle,Ele_Water,10; bonus2 bSubEle,Ele_Poison,10;'),
        ('Damage against Plant monsters +10%', 'bonus2 bAddRace,RC_Plant,10; bonus2 bMagicAddRace,RC_Plant,10;'),
        ('When hit, 8% chance to harden the shell for 5 seconds: DEF +8 and MDEF +8',
         'autobonus2 "{ bonus bDef,8; bonus bMdef,8; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_STEELBODY; '
         '}";'),
    ], [(4, 5, 10), (1, 150, 300), (22, 4, 7)], exclusive=True),
    # The Forgotten Mines (npc/custom/ventures.txt): the Mine Tyrant drops the lamp, the ring and the shroud.
    Unique(61467, "Deepdelver's Lamp", 2220, 84, [], 'It still burns, and nobody remembers lighting it.', [
        ('VIT +2, DEF +2', 'bonus bVit,2; bonus bDef,2;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('Resistance to Stun +30%', 'bonus2 bResEff,Eff_Stun,3000;'),
        ('Max HP +12%', 'bonus bMaxHPrate,12;'),
        ("When hit, 8% chance to dig in for 5 seconds: DEF +15, and you can't be knocked back",
         'autobonus2 "{ bonus bDef,15; bonus bNoKnockback; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_STEELBODY; }";'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True, look=5031),
    Unique(61468, 'Seamfinder Ring', 2601, 84, [], 'Tap it on the rock, and it rings truer where the ore runs.', [
        ('DEX +2, LUK +2', 'bonus bDex,2; bonus bLuk,2;'),
        ('Damage against Formless monsters +10%',
         'bonus2 bAddRace,RC_Formless,10; bonus2 bMagicAddRace,RC_Formless,10;'),
        ('Critical +5', 'bonus bCritical,5;'),
        ("Attacks have a 10% chance to strike a seam, casting Heaven's Drive Lv 5 on the target",
         'bonus3 bAutoSpell,"WZ_HEAVENDRIVE",5,100;'),
    ], [(8, 12, 24), (22, 30, 60), (21, 10, 16)], exclusive=True),
    Unique(61469, 'Cave-In Shroud', 2503, 84, [], 'Still gray with the dust of the last collapse.', [
        ('AGI +2, FLEE +6', 'bonus bAgi,2; bonus bFlee,6;'),
        ('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;'),
        ('Damage taken from Undead monsters -10%', 'bonus2 bSubRace,RC_Undead,10;'),
        ('Max HP +9%', 'bonus bMaxHPrate,9;'),
        ('Kills have a 15% chance to bring the ceiling down, casting Earth Spike Lv 5 on up to 3 monsters nearby',
         None),
    ], [(4, 12, 24), (22, 30, 60), (21, 10, 16)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueAreaCast", "WZ_EARTHSPIKE", 5, .@x, .@y, 3, 3, killedgid;',
        exclusive=True),
    # The Labyrinth (npc/custom/labyrinth.txt): the Memory Eater drops the coat, the boots and the spindle. Their
    # Labyrinth lines are in its script (F_LabResolve, S_Chest).
    Unique(61472, 'Coat of Many Doors', 2309, 99, [], 'Every pocket opens somewhere else.', [
        ('VIT +4, Max HP +15%', 'bonus bVit,4; bonus bMaxHPrate,15;'),
        ('Damage taken from monsters -8%', 'bonus2 bSubRace,RC_All,8;'),
        ('When hit, 8% chance to slip through a door for 3 seconds: Perfect Dodge +30 and movement speed +25%',
         'autobonus2 "{ bonus bFlee2,30; bonus bSpeedRate,25; }",80,3000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_TELEPORTATION; }";'),
        ('In the Labyrinth, Resolve drains 25% slower', None),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61473, "Wayfinder's Boots", 2405, 99, [], 'They know the way out, and they never tell.', [
        ('AGI +4, FLEE +15, Perfect Dodge +5', 'bonus bAgi,4; bonus bFlee,15; bonus bFlee2,5;'),
        ('Max HP +10%, Max SP +10%', 'bonus bMaxHPrate,10; bonus bMaxSPrate,10;'),
        ('Movement speed +10%', 'bonus bSpeedRate,10;'),
        ('Kills have a 20% chance to find the thread again: restore 4% of Max HP and 3% of Max SP', None),
        ("In the Labyrinth, the floors' chests give 25% more Threads", None),
    ], [(4, 12, 24), (22, 30, 60), (1, 900, 1800)],
        kill='if (rand(100) < 20)\n\tpercentheal 4, 3;', exclusive=True),
    Unique(61474, 'Spindle of Memories', 2602, 99, [], 'Wound tight with things nobody wants to remember.', [
        ('All stats +3', 'bonus bAllStats,3;'),
        ('ATK +8%, MATK +8%', 'bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Damage against Boss monsters +10%',
         'bonus2 bAddClass,Class_Boss,10; bonus2 bMagicAddClass,Class_Boss,10;'),
        ('Kills have a 15% chance to set a memory loose, casting Soul Strike Lv 10 on up to 4 monsters nearby', None),
    ], [(13, 11, 22), (14, 11, 22), (24, 11, 22)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueAreaCast", "MG_SOULSTRIKE", 10, .@x, .@y, 4, 4, killedgid;',
        exclusive=True),
    # The Dragon's Hoard (npc/custom/ventures.txt): Nidhoggur's Shadow drops the mail, the ring and the mantle. Their
    # Hoard lines are in its script (HoardPile).
    Unique(61476, 'Hoardscale Mail', 2399, 99, [], 'Every scale was a coin once.', [
        ('VIT +4, Max HP +12%', 'bonus bVit,4; bonus bMaxHPrate,12;'),
        ('Damage taken from Dragon monsters and Fire attacks -15%',
         'bonus2 bSubRace,RC_Dragon,15; bonus2 bSubEle,Ele_Fire,15;'),
        ('Damage taken from monsters -5%', 'bonus2 bSubRace,RC_All,5;'),
        ('When hit, 8% chance for the scales to harden for 5 seconds: DEF +20 and MDEF +10',
         'autobonus2 "{ bonus bDef,20; bonus bMdef,10; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_STEELBODY; }";'),
        ("In the Dragon's Hoard, treasure you open raises the dragon's Wrath by 1 less", None),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True),
    Unique(61477, 'Wyrmfire Ring', 2610, 99, [], "Warm to the touch, and warmer when you're greedy.", [
        ('STR +4, INT +4, DEX +2', 'bonus bStr,4; bonus bInt,4; bonus bDex,2;'),
        ('ATK +10%, MATK +10%', 'bonus bAtkRate,10; bonus bMatkRate,10;'),
        ('Damage against Dragon monsters +15%',
         'bonus2 bAddRace,RC_Dragon,15; bonus2 bMagicAddRace,RC_Dragon,15;'),
        ('Kills have a 15% chance to breathe dragonfire, casting Fire Bolt Lv 10 on up to 4 monsters nearby', None),
    ], [(13, 11, 22), (14, 11, 22), (24, 11, 22)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueAreaCast", "MG_FIREBOLT", 10, .@x, .@y, 4, 4, killedgid;',
        exclusive=True),
    Unique(61478, 'Shadowwing Mantle', 2553, 99, [], "Cut from the dark under a dragon's wing.", [
        ('AGI +4, FLEE +15', 'bonus bAgi,4; bonus bFlee,15;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('Movement speed +10%', 'bonus bSpeedRate,10;'),
        ('Damage taken from Dragon monsters and Dark attacks -12%',
         'bonus2 bSubRace,RC_Dragon,12; bonus2 bSubEle,Ele_Dark,12;'),
        ('Kills have a 20% chance to cast Increase AGI Lv 10 on yourself', None),
        ("In the Dragon's Hoard, treasure opens in 1 second instead of 3", None),
    ], [(4, 12, 24), (22, 30, 60), (1, 900, 1800)],
        kill='if (rand(100) < 20)\n\tuniquecast "AL_INCAGI", 10, getcharid(3);', exclusive=True),
    # The Tournament of Champions (npc/custom/ventures.txt): each champion, fought in the final, drops its own, built
    # around the skill it fights with.
    Unique(61480, "Caddoc's Pennant", 2505, 99, ['LK_SPIRALPIERCE'],
           'Sir Caddoc never lowered it, not once in forty bouts.', [
        ('STR +6, ATK +10%, Max HP +10%', 'bonus bStr,6; bonus bAtkRate,10; bonus bMaxHPrate,10;'),
        ('Spiral Pierce damage +40%', 'bonus2 bSkillAtk,"LK_SPIRALPIERCE",40;'),
        ('Spiral Pierce after-cast delay -1 second', 'bonus2 bSkillDelay,"LK_SPIRALPIERCE",-1000;'),
        ('Spiral Pierce also strikes up to 2 more monsters within 2 cells of its target',
         'autobonus3 "{}",1000,1,"LK_SPIRALPIERCE",EVENT;'),
    ], [(3, 12, 24), (13, 11, 22), (1, 900, 1800)],
        event=area('LK_SPIRALPIERCE', lv('LK_SPIRALPIERCE'), 2, 2), exclusive=True),
    Unique(61481, "Ysolde's Aegis", 2115, 99, ['CR_GRANDCROSS', 'CR_REFLECTSHIELD'],
           'Struck a thousand times, and it shines brighter for each.', [
        ('VIT +4, Max HP +12%', 'bonus bVit,4; bonus bMaxHPrate,12;'),
        ('Grand Cross damage +40%', 'bonus2 bSkillAtk,"CR_GRANDCROSS",40;'),
        ('Grand Cross cast time -50%', 'bonus2 bCastrate,"CR_GRANDCROSS",-50;'),
        ('Reflects 10% of melee damage taken', 'bonus bShortWeaponDamageReturn,10;'),
        ('Grand Cross restores 3% of your Max HP', 'autobonus3 "{}",1000,1,"CR_GRANDCROSS",EVENT;'),
    ], [(5, 12, 24), (20, 50, 80), (21, 10, 16)],
        event='percentheal 3, 0;', exclusive=True),
    Unique(61482, "Orrin's Stormglass", 2603, 99, ['WZ_STORMGUST', 'WZ_METEOR'],
           'A storm in a bottle, and the bottle is cracked.', [
        ('INT +6, MATK +12%', 'bonus bInt,6; bonus bMatkRate,12;'),
        ('Cast time -10%', 'bonus bCastrate,-10;'),
        ('Storm Gust and Meteor Storm damage +25%',
         'bonus2 bSkillAtk,"WZ_STORMGUST",25; bonus2 bSkillAtk,"WZ_METEOR",25;'),
        ('Storm Gust and Meteor Storm cast time -20%',
         'bonus2 bCastrate,"WZ_STORMGUST",-20; bonus2 bCastrate,"WZ_METEOR",-20;'),
        ('Meteor Storm also casts Lord of Vermilion Lv 5 where it lands (once every 5 seconds)',
         'autobonus3 "{}",1000,1,"WZ_METEOR",EVENT;'),
    ], [(6, 12, 24), (14, 11, 22), (10, 13, 26)],
        event='''if (@stormglass > gettimetick(0))
	break;
@stormglass = gettimetick(0) + 5000;
uniquecastpos "WZ_VERMILION", 5, @skillx, @skilly;''', exclusive=True),
    Unique(61483, "Farshot's Quiver", 2501, 99, ['SN_SHARPSHOOTING'],
           'Wren never missed. Sometimes she hit something else first.', [
        ('DEX +6, ATK +10%', 'bonus bDex,6; bonus bAtkRate,10;'),
        ('Ranged physical damage +10%', 'bonus bLongAtkRate,10;'),
        ('Focused Arrow Strike damage +40%', 'bonus2 bSkillAtk,"SN_SHARPSHOOTING",40;'),
        ('Focused Arrow Strike has a 25% chance to strike its target again at once',
         'autobonus3 "{}",1000,1,"SN_SHARPSHOOTING",EVENT;'),
    ], [(7, 12, 24), (166, 13, 26), (4, 12, 24)],
        event='''if (rand(100) < 25)
	uniquecast "SN_SHARPSHOOTING", %s, @skilltarget;''' % lv('SN_SHARPSHOOTING'), exclusive=True),
    Unique(61484, "Vesper's Shroud", 2503, 99, ['AS_SONICBLOW', 'AS_CLOAKING'],
           'Nobody saw Vesper walk into the ring. Nobody saw him leave.', [
        ('AGI +6, Critical +10, ATK +10%', 'bonus bAgi,6; bonus bCritical,10; bonus bAtkRate,10;'),
        ('Critical damage +15%', 'bonus bCritAtkRate,15;'),
        ('Sonic Blow damage +40%', 'bonus2 bSkillAtk,"AS_SONICBLOW",40;'),
        ('Sonic Blow after-cast delay -1 second', 'bonus2 bSkillDelay,"AS_SONICBLOW",-1000;'),
        ('Kills have a 20% chance to fade into the crowd, casting Cloaking Lv 10 on you', None),
    ], [(4, 12, 24), (164, 35, 70), (22, 30, 60)],
        kill='if (rand(100) < 20)\n\tuniquecast "AS_CLOAKING", 10, getcharid(3);', exclusive=True),
    Unique(61485, "Agathe's Rosary", 2608, 99, ['PR_MAGNUS', 'AL_HEAL'],
           "Mother Agathe counted her prayers on it, and her opponents' falls.", [
        ('INT +6, MATK +10%, Max SP +10%', 'bonus bInt,6; bonus bMatkRate,10; bonus bMaxSPrate,10;'),
        ('Magnus Exorcismus damage +40%', 'bonus2 bSkillAtk,"PR_MAGNUS",40;'),
        ('Magnus Exorcismus cast time -30%', 'bonus2 bCastrate,"PR_MAGNUS",-30;'),
        ('Healing skills +15%', 'bonus bHealPower,15;'),
        ('Heal on yourself also casts Kyrie Eleison Lv 10 on you (once every 10 seconds)',
         'autobonus3 "{}",1000,1,"AL_HEAL",EVENT;'),
    ], [(6, 12, 24), (168, 22, 44), (12, 55, 110)],
        event='''if (@skilltarget != getcharid(3) || @rosary > gettimetick(0))
	break;
@rosary = gettimetick(0) + 10000;
uniquecast "PR_KYRIE", 10, getcharid(3);''', exclusive=True),
    Unique(61486, "Kai's Wraps", 2604, 99, ['MO_EXTREMITYFIST', 'MO_CHAINCOMBO', 'MO_COMBOFINISH'],
           'Brother Kai wrapped his fists the same way before every bout, and lost only once.', [
        ('STR +6, ATK +12%', 'bonus bStr,6; bonus bAtkRate,12;'),
        ('Max SP +15%', 'bonus bMaxSPrate,15;'),
        ('Asura Strike damage +25%', 'bonus2 bSkillAtk,"MO_EXTREMITYFIST",25;'),
        ('Chain Combo and Combo Finish damage +40%',
         'bonus2 bSkillAtk,"MO_CHAINCOMBO",40; bonus2 bSkillAtk,"MO_COMBOFINISH",40;'),
        ('Asura Strike has a 20% chance to call back 5 spirit spheres',
         'autobonus3 "{}",1000,1,"MO_EXTREMITYFIST",EVENT;'),
    ], [(3, 12, 24), (16, 10, 15), (164, 35, 70)],
        event='''if (rand(100) < 20)
	addspiritball 5, 600000;''', exclusive=True),
    Unique(61487, "Sabine's Satchel", 2322, 99, ['CR_ACIDDEMONSTRATION', 'AM_DEMONSTRATION'],
           "Doctor Sabine's notes say there's nothing dangerous in it. It ticks.", [
        ('VIT +4, INT +4, Max HP +10%', 'bonus bVit,4; bonus bInt,4; bonus bMaxHPrate,10;'),
        ('Acid Demonstration damage +40%', 'bonus2 bSkillAtk,"CR_ACIDDEMONSTRATION",40;'),
        ('Acid Demonstration cast time -30%', 'bonus2 bCastrate,"CR_ACIDDEMONSTRATION",-30;'),
        ('Acid Demonstration leaves a Bomb (Demonstration Lv 5) where it hits (once every 3 seconds)',
         'autobonus3 "{}",1000,1,"CR_ACIDDEMONSTRATION",EVENT;'),
    ], [(5, 12, 24), (6, 12, 24), (1, 900, 1800)],
        event='''if (@satchel > gettimetick(0))
	break;
@satchel = gettimetick(0) + 3000;
uniquecastpos "AM_DEMONSTRATION", 5, @skillx, @skilly;''', exclusive=True),
    # The Last Caravan (npc/custom/ventures.txt): Ashur the Sunbrand drops the boots, the mantle and the charm.
    Unique(61489, "Caravaneer's Boots", 2405, 52, [], 'Worn thin by a thousand miles of sand, and still walking.', [
        ('AGI +2, FLEE +8', 'bonus bAgi,2; bonus bFlee,8;'),
        ('Movement speed +10%', 'bonus bSpeedRate,10;'),
        ('Weight limit +500', 'bonus bAddMaxWeight,5000;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('Kills have a 15% chance to catch a tailwind for 5 seconds: movement speed +25% and FLEE +15', None),
    ], [(4, 9, 18), (22, 22, 44), (1, 550, 1100)],
        kill='if (rand(100) < 15)\n\tbonus_script "{ bonus bSpeedRate,25; bonus bFlee,15; }", 5, 1|8|1024, 1;',
        exclusive=True),
    Unique(61490, 'Sunbrand Mantle', 2505, 52, [], "Ashur's colors. The sun is stitched in, and it still burns.", [
        ('Max HP +5%, MDEF +3', 'bonus bMaxHPrate,5; bonus bMdef,3;'),
        ('Damage taken from Fire attacks -15%', 'bonus2 bSubEle,Ele_Fire,15;'),
        ('Damage taken from Demi-Human monsters -10%', 'bonus2 bSubRace,RC_DemiHuman,10;'),
        ('When hit, 8% chance to flare like the sun, casting Fire Ball Lv 5 on the attacker',
         'bonus3 bAutoSpellWhenHit,"MG_FIREBALL",5,80;'),
    ], [(1, 550, 1100), (21, 8, 12), (22, 22, 44)], exclusive=True),
    Unique(61491, 'Camel-Bell Charm', 2605, 52, [], 'It rang at every oasis. Now it rings whenever trouble comes.', [
        ('VIT +2, Max HP +8%', 'bonus bVit,2; bonus bMaxHPrate,8;'),
        ('Weight limit +800', 'bonus bAddMaxWeight,8000;'),
        ('HP recovered from healing items +15%', 'bonus bAddItemHealRate,15;'),
        ('All stats +2', 'bonus bAllStats,2;'),
        ('When hit, 8% chance to ring the bell, casting Quagmire Lv 5 where the attacker stands',
         'bonus3 bAutoSpellWhenHit,"WZ_QUAGMIRE",5,80;'),
    ], [(5, 9, 18), (1, 550, 1100), (11, 40, 80)], exclusive=True),
    # The Sunken Temple (npc/custom/ventures.txt): Bakonawa drops the scales, the shield and the pearl.
    Unique(61493, "Moon-Eater's Scales", 2310, 70, [], 'Shed by the serpent in its sleep. They are still cold.', [
        ('VIT +3, Max HP +10%', 'bonus bVit,3; bonus bMaxHPrate,10;'),
        ('Water property armor', 'bonus bDefEle,Ele_Water;'),
        ('Damage taken from Dragon monsters -10%', 'bonus2 bSubRace,RC_Dragon,10;'),
        ("When hit, 8% chance to breathe out the lake's cold, casting Frost Nova Lv 5",
         'bonus3 bAutoSpellWhenHit,"WZ_FROSTNOVA",5,80;'),
    ], [(1, 900, 1800), (21, 10, 16), (22, 30, 60)], exclusive=True),
    Unique(61494, 'Tidewall Shield', 2105, 70, [], 'Carved from the temple door, with the tide still in the grain.', [
        ('Max HP +5%, MDEF +3', 'bonus bMaxHPrate,5; bonus bMdef,3;'),
        ('Damage taken from Water attacks -20%', 'bonus2 bSubEle,Ele_Water,20;'),
        ('Damage taken from Fish monsters -15%', 'bonus2 bSubRace,RC_Fish,15;'),
        ('When hit, 8% chance to break over the attacker like a wave, casting Frost Diver Lv 10',
         'bonus3 bAutoSpellWhenHit,"MG_FROSTDIVER",10,80;'),
    ], [(1, 900, 1800), (21, 10, 16), (22, 30, 60)], exclusive=True),
    Unique(61495, 'Pearl of the Drowned Moon', 2603, 70, [],
           'Bakonawa swallowed the moon once. This is what it gave back.', [
        ('INT +3, Max SP +10%', 'bonus bInt,3; bonus bMaxSPrate,10;'),
        ('MATK +5%', 'bonus bMatkRate,5;'),
        ('Cast time -5%', 'bonus bCastrate,-5;'),
        ('Magic attacks have an 8% chance to cast Cold Bolt Lv 5 at the target',
         'bonus5 bAutoSpell,"MG_COLDBOLT",5,80,BF_MAGIC,1;'),
    ], [(5, 12, 24), (1, 900, 1800), (11, 55, 110)], exclusive=True),
    # The Fallen Monastery (npc/custom/ventures.txt): the Spirit of the Abbey drops the knuckles, the vestment and the
    # rosary.
    Unique(61497, "First Master's Knuckles", 1810, 99, [],
           "The abbey's first master broke a mountain with them. The mountain is still there, only smaller.", [
        ('STR +5, ATK +15%', 'bonus bStr,5; bonus bAtkRate,15;'),
        ('ASPD +8%', 'bonus bAspdRate,8;'),
        ('Finger Offensive and Asura Strike damage +20%',
         'bonus2 bSkillAtk,"MO_FINGEROFFENSIVE",20; bonus2 bSkillAtk,"MO_EXTREMITYFIST",20;'),
        ('Attacks have a 10% chance to gather a spirit sphere, up to 5',
         'bonus4 bAutoSpell,"MO_CALLSPIRITS",5,100,0;'),
    ], [(3, 12, 24), (16, 10, 15), (24, 11, 22)], exclusive=True, stats={'Attack': 190}),
    Unique(61498, 'Litany Vestment', 2323, 99, [], 'Every prayer of the abbey is stitched into the hem, twice.', [
        ('VIT +4, INT +4, Max HP +10%', 'bonus bVit,4; bonus bInt,4; bonus bMaxHPrate,10;'),
        ('MDEF +5', 'bonus bMdef,5;'),
        ('Damage taken from Demon and Undead monsters -12%',
         'bonus2 bSubRace,RC_Demon,12; bonus2 bSubRace,RC_Undead,12;'),
        ('When hit, 8% chance to cast Kyrie Eleison Lv 10 on yourself',
         'bonus5 bAutoSpellWhenHit,"PR_KYRIE",10,80,BF_WEAPON|BF_MAGIC,0;'),
    ], [(9, 12, 24), (21, 10, 16), (5, 12, 24)], exclusive=True),
    Unique(61499, "Abbot's Rosary", 2608, 99, [], 'Worn smooth by a thousand years of counted prayers.', [
        ('INT +5, Max SP +12%', 'bonus bInt,5; bonus bMaxSPrate,12;'),
        ('Healing skills +20%', 'bonus bHealPower,20;'),
        ('SP recovery +20%', 'bonus bSPrecovRate,20;'),
        ('Heal costs 25% less SP', 'bonus2 bSkillUseSPrate,"AL_HEAL",25;'),
    ], [(6, 12, 24), (168, 22, 44), (12, 55, 110)], exclusive=True),
    # The Ventures' chase uniques, which only an Empowered run's boss leaves behind (F_VenChase in
    # npc/custom/ventures.txt): the Poring King's crown, the Mine Tyrant's pick, the Memory Eater's veil, the Shadow's
    # heart, the Champion's Laurel, Ashur's spear, Bakonawa's fang and the Spirit of the Abbey's bell. Every Labyrinth,
    # Hoard and Tournament run is at a tier, so their bosses can leave theirs in any run.
    Unique(61470, "Poring King's Crown", 2235, 99, [], 'Heavy with jewels, and sticky with everything he ever ate.', [
        ('VIT +4, Max HP +10%', 'bonus bVit,4; bonus bMaxHPrate,10;'),
        ('HP recovered from healing items +30%', 'bonus bAddItemHealRate,30;'),
        ('Kills are a feast: ATK and MATK +2% for 20 seconds, stacking up to 10 times',
         'bonus bAtkRate,2*@charge61470; bonus bMatkRate,2*@charge61470;'),
        ('All stats +2', 'bonus bAllStats,2;'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)],
        kill='callfunc "F_UniqueCharge", 61470, 10, 20, "Feast";', exclusive=True),
    Unique(61471, "Mine Tyrant's Pick", 1301, 99, [],
           'Every tunnel in the Mines was dug with it, and so was every grave.', [
        ('STR +4, ATK +20', 'bonus bStr,4; bonus bBaseAtk,20;'),
        ("Ignores 25% of monsters' DEF", 'bonus2 bIgnoreDefRaceRate,RC_All,25;'),
        ('Damage against Undead and Formless monsters +12%',
         'bonus2 bAddRace,RC_Undead,12; bonus2 bAddRace,RC_Formless,12;'),
        ('Attacks have an 8% chance to cast Hammer Fall Lv 5 on the target', 'bonus3 bAutoSpell,"BS_HAMMERFALL",5,80;'),
        ("Kills have a 10% chance to bring the tunnel down, casting Heaven's Drive Lv 5 on up to 5 monsters nearby",
         None),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)],
        kill='if (rand(100) < 10)\n\tcallfunc "F_UniqueAreaCast", "WZ_HEAVENDRIVE", 5, .@x, .@y, 4, 5, killedgid;',
        exclusive=True, stats={'Attack': 220}),
    Unique(61475, "Memory Eater's Veil", 2505, 99, [], 'It remembers you, long after you forget it.', [
        ('All stats +3, Max HP +12%', 'bonus bAllStats,3; bonus bMaxHPrate,12;'),
        ('Damage against all monsters +8%', 'bonus2 bAddRace,RC_All,8; bonus2 bMagicAddRace,RC_All,8;'),
        ('Kills feed it a memory: damage taken -2% for 20 seconds, stacking up to 8 times',
         'bonus2 bSubRace,RC_All,2*@charge61475;'),
        ('When hit, 8% chance to cast Kyrie Eleison Lv 10 on yourself',
         'bonus5 bAutoSpellWhenHit,"PR_KYRIE",10,80,BF_WEAPON|BF_MAGIC,0;'),
    ], [(9, 12, 24), (22, 30, 60), (21, 10, 16)],
        kill='callfunc "F_UniqueCharge", 61475, 8, 20, "Devour";', exclusive=True),
    Unique(61479, "Nidhoggur's Hoardheart", 2602, 99, [],
           "The dragon's heart was never in its chest. It was in the gold.", [
        ('All stats +3, Max HP +10%', 'bonus bAllStats,3; bonus bMaxHPrate,10;'),
        ('Damage against all monsters +6%', 'bonus2 bAddRace,RC_All,6; bonus2 bMagicAddRace,RC_All,6;'),
        ('Damage taken from Dragon monsters -15%', 'bonus2 bSubRace,RC_Dragon,15;'),
        ('Kills add to your hoard: damage against Boss monsters +3% for 20 seconds, stacking up to 10 times',
         'bonus2 bAddClass,Class_Boss,3*@charge61479; bonus2 bMagicAddClass,Class_Boss,3*@charge61479;'),
    ], [(9, 12, 24), (13, 11, 22), (14, 11, 22)],
        kill='callfunc "F_UniqueCharge", 61479, 10, 20, "Hoard";', exclusive=True),
    Unique(61488, "Champion's Laurel", 2234, 99, [], 'Woven for the last champion standing, and rewoven often.', [
        ('All stats +3, Max HP +8%, Max SP +8%', 'bonus bAllStats,3; bonus bMaxHPrate,8; bonus bMaxSPrate,8;'),
        ('Damage against Demi-Human monsters +12%',
         'bonus2 bAddRace,RC_DemiHuman,12; bonus2 bMagicAddRace,RC_DemiHuman,12;'),
        ('Kills rouse the crowd: damage against all monsters +2% for 20 seconds, stacking up to 10 times',
         'bonus2 bAddRace,RC_All,2*@charge61488; bonus2 bMagicAddRace,RC_All,2*@charge61488;'),
    ], [(9, 12, 24), (13, 11, 22), (14, 11, 22)],
        kill='callfunc "F_UniqueCharge", 61488, 10, 20, "Crowd";', exclusive=True),
    Unique(61492, "Ashur's Sunbrand", 1410, 99, [],
           'It was forged to close the desert road, and it still burns like a torch.', [
        ('STR +4, ATK +20', 'bonus bStr,4; bonus bBaseAtk,20;'),
        ('Fire property attacks', 'bonus bAtkEle,Ele_Fire;'),
        ('Damage against Demi-Human and Earth monsters +12%',
         'bonus2 bAddRace,RC_DemiHuman,12; bonus2 bAddEle,Ele_Earth,12;'),
        ('Attacks have an 8% chance to cast Brandish Spear Lv 10', 'bonus3 bAutoSpell,"KN_BRANDISHSPEAR",10,80;'),
        ('Kills brand the sand: ATK +2% for 20 seconds, stacking up to 10 times', 'bonus bAtkRate,2*@charge61492;'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)],
        kill='callfunc "F_UniqueCharge", 61492, 10, 20, "Brand";', exclusive=True, stats={'Attack': 220}),
    Unique(61496, "Bakonawa's Fang", 1250, 99, [], 'The serpent lost it biting at the moon, and grew another.', [
        ('AGI +4, ATK +20', 'bonus bAgi,4; bonus bBaseAtk,20;'),
        ('Water property attacks', 'bonus bAtkEle,Ele_Water;'),
        ('Damage against Fire and Dragon monsters +12%',
         'bonus2 bAddEle,Ele_Fire,12; bonus2 bAddRace,RC_Dragon,12;'),
        ('Attacks have an 8% chance to cast Sonic Blow Lv 5 on the target', 'bonus3 bAutoSpell,"AS_SONICBLOW",5,80;'),
        ('Kills feed the serpent: ATK +2% for 20 seconds, stacking up to 10 times', 'bonus bAtkRate,2*@charge61496;'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)],
        kill='callfunc "F_UniqueCharge", 61496, 10, 20, "Swallow";', exclusive=True, stats={'Attack': 180}),
    Unique(61500, 'Tolling Bell', 1510, 99, [],
           'The abbey bell, melted down and cast again. It still tolls for someone.', [
        ('STR +5, ATK +15%', 'bonus bStr,5; bonus bAtkRate,15;'),
        ('Damage against Demon and Undead monsters +15%',
         'bonus2 bAddRace,RC_Demon,15; bonus2 bAddRace,RC_Undead,15;'),
        ("Ignores 20% of monsters' DEF", 'bonus2 bIgnoreDefRaceRate,RC_All,20;'),
        ('Attacks have a 15% chance to toll for the target, casting Lex Aeterna on it',
         'bonus3 bAutoSpell,"PR_LEXAETERNA",1,150;'),
        ('Kills toll the bell: ATK +2% for 20 seconds, stacking up to 10 times', 'bonus bAtkRate,2*@charge61500;'),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)],
        kill='callfunc "F_UniqueCharge", 61500, 10, 20, "Toll";', exclusive=True, stats={'Attack': 200}),
    # Wave 1 (PROGRESSION.md, phase 4): three for each core third class, one for each of its top skills. The rare and
    # boss monsters of Emberfall (npc/custom/act1.txt), the Glassfall and the Sealed Tomb (act2.txt) drop them too
    # (db/import/mob_db.yml). Gorgon's Gaze, for the Royal Guard's Shield Press, came later with the Coral Sanctum.
    # Rune Knight
    Unique(61516, "Sealed King's Blade", 1163, 105, ['RK_SONICWAVE'],
           'Sealed in with its king, and just as eager to get out.', fixed('weapon', 'STR', 'AGI') + [
        ('Sonic Wave damage +30%', 'bonus2 bSkillAtk,"RK_SONICWAVE",30;'),
        ('Sonic Wave also strikes up to 2 more monsters within 2 cells of its target', on_skills(['RK_SONICWAVE'])),
    ], step='up to 4 more, within 3 cells', event='.@up = callfunc("F_UniqueStep", 61516);\n'
        + area('RK_SONICWAVE', lv('RK_SONICWAVE'), '2 + .@up', '2 + 2 * .@up')),
    Unique(61515, 'Glasstorm Pike', 1461, 105, ['RK_WINDCUTTER'],
           'A fang of the serpent, sharpened by the storm it lived in.', fixed('weapon', 'STR', 'AGI') + [
        ('Wind Cutter damage +30%', 'bonus2 bSkillAtk,"RK_WINDCUTTER",30;'),
        ('Every 4th Wind Cutter sends a Sonic Wave Lv 5 at up to 3 monsters within 5 cells',
         on_skills(['RK_WINDCUTTER'])),
    ], step='every 3rd', event=every(61515, 4, 3, area('RK_SONICWAVE', 5, 5, 3, spare=0))),
    Unique(61509, 'Heartfire Plate', 2316, 105, ['RK_IGNITIONBREAK'],
           "Forged around the mountain's heart. It still beats.", fixed('body', 'STR', 'VIT') + [
        ('Ignition Break damage +20%', 'bonus2 bSkillAtk,"RK_IGNITIONBREAK",20;'),
        ('Ignition Break cooldown -0.5 seconds', 'bonus2 bSkillCooldown,"RK_IGNITIONBREAK",-500;'),
        ('Ignition Break restores 2% of your Max HP for each monster within 4 cells, up to 10%',
         on_skills(['RK_IGNITIONBREAK'])),
    ], step='up to 20%', event='''getmapxy(.@map$, .@x, .@y);
.@n = callfunc("F_UniqueFoes", .@x, .@y, 4, 5 + 5 * callfunc("F_UniqueStep", 61509), 0, .@gid);
percentheal 2 * .@n, 0;'''),
    # Royal Guard
    Unique(61518, "Dawnbreaker's Vow", 1408, 105, ['LG_HESPERUSLIT'],
           'Sworn at first light, over a spear, by someone who meant it.', fixed('weapon', 'STR', 'VIT') + [
        ('Hesperus Lit damage +20%', 'bonus2 bSkillAtk,"LG_HESPERUSLIT",20;'),
        ('Every 4th Hesperus Lit is followed by Over Brand Lv 5', on_skills(['LG_HESPERUSLIT'])),
    ], step='every 3rd', event=every(61518, 4, 3, 'uniquecast "LG_OVERBRAND", 5, getcharid(3);')),
    Unique(61519, "Banneret's Mantle", 2505, 105, ['LG_OVERBRAND'], 'Where it goes, a line forms behind it.',
           fixed('garment', 'STR', 'VIT') + [
        ('Over Brand after-cast delay -0.5 seconds', 'bonus2 bSkillDelay,"LG_OVERBRAND",-500;'),
        ('Over Brand opens a guard for 3 seconds: Hesperus Lit damage +25% and damage taken from monsters -10%',
         on_skills(['LG_OVERBRAND'])),
    ], step='6 seconds', event='''bonus_script "{ bonus2 bSkillAtk,\\"LG_HESPERUSLIT\\",25; bonus2 bSubRace,RC_All,10; }",
	3 + 3 * callfunc("F_UniqueStep", 61519), 1|8|1024, 1;'''),
    Unique(61504, 'Slagtusk Guard', 2105, 105, ['LG_BANISHINGPOINT'],
           'Boar tusk set in slag. It remembers how to charge.', fixed('shield', 'VIT', 'STR') + [
        ('Banishing Point damage +20%', 'bonus2 bSkillAtk,"LG_BANISHINGPOINT",20;'),
        ('Banishing Point drags up to 4 monsters within 3 cells of its target to you, once every 3 seconds. Bosses '
         'hold their ground', on_skills(['LG_BANISHINGPOINT'])),
    ], step='up to 8 monsters', event='''if (gettimetick(0) >= @slagtusk) {
	@slagtusk = gettimetick(0) + 3000;
	getmapxy(.@map$, .@x, .@y);
	callfunc "F_UniquePull", @skillx, @skilly, 3, 4 + 4 * callfunc("F_UniqueStep", 61504), .@x, .@y;
}'''),
    # The Coral Sanctum (npc/custom/act3.txt): the Gorgon Matriarch's shield, which only she drops.
    Unique(61566, "Gorgon's Gaze", 2108, 105, ['LG_SHIELDPRESS'],
           'A mirror that learned to look back.', fixed('shield', 'VIT', 'STR') + [
        ('Shield Press damage +25%', 'bonus2 bSkillAtk,"LG_SHIELDPRESS",25;'),
        ('Shield Press turns up to 4 other monsters within 3 cells of its target to stone for 4 seconds or until '
         'they are hit, once every 6 seconds. Bosses and the Undead are immune', on_skills(['LG_SHIELDPRESS'])),
    ], step='up to 8 monsters', event='''if (gettimetick(0) >= @gorgon) {
	@gorgon = gettimetick(0) + 6000;
	.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 3, 4 + 4 * callfunc("F_UniqueStep", 61566), 0, .@gid,
		@skilltarget);
	for (.@i = 0; .@i < .@n; .@i++)
		sc_start SC_STONE, 4000, 0, 10000, SCSTART_NORATEDEF | SCSTART_NOTICKDEF, .@gid[.@i];
}''', exclusive=True),
    # Warlock
    Unique(61508, 'Kindled Crown', 2235, 105, ['WL_SOULEXPANSION'],
           'The queen lit it herself, and it never went out.', fixed('head', 'INT', 'DEX') + [
        ('Each Soul Expansion kindles the crown: Soul Expansion cast time -10% for 5 seconds, stacking up to 5 times',
         on_skills(['WL_SOULEXPANSION']) + '\nbonus2 bVariableCastrate,"WL_SOULEXPANSION",-10*@charge61508;'),
        (None, 'if (getrefine() >= 15) bonus2 bSkillAtk,"WL_SOULEXPANSION",2*@charge61508;'),
    ], step='each stack also adds Soul Expansion damage +2%',
        event='callfunc "F_UniqueCharge", 61508, 5, 5, "Kindled";'),
    Unique(61506, 'Cinderdrop Wand', 1610, 105, ['WL_HELLINFERNO'],
           'A drop of the forge, cooled just enough to hold.', fixed('staff', 'INT', 'DEX') + [
        ('Hell Inferno damage +30%', 'bonus2 bSkillAtk,"WL_HELLINFERNO",30;'),
        ('Hell Inferno boils over: 1.5 seconds later it strikes a monster within 2 cells of where it landed',
         on_skills(['WL_HELLINFERNO'])),
    ], step='up to 3 monsters', event=later('cinderdrop', 'OnCinderdrop', 1500),
        labels=echo("Cinderdrop Wand: Hell Inferno's second strike.", 'OnCinderdrop', 61506, 'cinderdrop',
                    'callfunc "F_UniqueAreaCast", "WL_HELLINFERNO", %s, @cinderdropx, @cinderdropy, 2,\n\t\t'
                    '1 + 2 * callfunc("F_UniqueStep", 61506), 0;' % lv('WL_HELLINFERNO'))),
    Unique(61520, 'Rimewalker Slippers', 2404, 105, ['WL_JACKFROST'], 'The frost that follows you home.',
           fixed('shoes', 'INT', 'DEX') + [
        ('Jack Frost damage +20%', 'bonus2 bSkillAtk,"WL_JACKFROST",20;'),
        ('Jack Frost leaves Frosty Misty Lv 5 where it lands, once every 6 seconds', on_skills(['WL_JACKFROST'])),
    ], step='once every 3 seconds',
        event=ground(61520, 'rimewalker', 6, 3, 'uniquecastpos "WL_FROSTMISTY", 5, @skillx, @skilly;')),
    # Sorcerer
    Unique(61521, 'Miasma Censer', 2611, 105, ['SO_CLOUD_KILL'], 'Swing it once. The smoke does the rest.',
           fixed('accessory', 'INT', 'DEX') + [
        ('Cloud Kill damage +150%', 'bonus2 bSkillAtk,"SO_CLOUD_KILL",150;'),
        ('For 10 seconds after you cast Cloud Kill, a monster you kill leaves Cloud Kill Lv 2 where it falls, once '
         'every 3 seconds', on_skills(['SO_CLOUD_KILL'])),
    ], step='Cloud Kill Lv 5', event='@miasma = gettimetick(0) + 10000;',
        kill='''if (gettimetick(0) < @miasma && gettimetick(0) >= @miasmawait) {
	@miasmawait = gettimetick(0) + 3000;
	uniquecastpos "SO_CLOUD_KILL", 2 + 3 * callfunc("F_UniqueStep", 61521), .@x, .@y;
}''', look=2608),
    Unique(61512, 'Glassmaw Shroud', 2503, 105, ['SO_POISON_BUSTER'],
           'Shed by the thing that ate the sand. It still glitters when it moves.', fixed('garment', 'INT', 'DEX') + [
        ('Poison Buster damage +20%', 'bonus2 bSkillAtk,"SO_POISON_BUSTER",20;'),
        ('Poison Buster leaves Cloud Kill Lv 2 under its target, once every 6 seconds',
         on_skills(['SO_POISON_BUSTER'])),
    ], step='Cloud Kill Lv 5', event=ground(61512, 'glassmaw', 6, 6,
                                            'uniquecastpos "SO_CLOUD_KILL", 2 + 3 * .@up, @skillx, @skilly;'),
        look=2505),
    Unique(61513, 'Squall Wisp Rod', 1610, 105, ['SO_PSYCHIC_WAVE'],
           'A wisp of the storm, caught in glass. It hums before it strikes.', fixed('staff', 'INT', 'DEX') + [
        ('Psychic Wave cast time -40%', 'bonus2 bVariableCastrate,"SO_PSYCHIC_WAVE",-40;'),
        ('Psychic Wave draws in up to 6 monsters within 5 cells of it. Bosses hold their ground',
         on_skills(['SO_PSYCHIC_WAVE'])),
    ], step='up to 10 monsters', event='callfunc "F_UniquePull", @skillx, @skilly, 5, '
                                       '6 + 4 * callfunc("F_UniqueStep", 61513), @skillx, @skilly;'),
    # Ranger
    Unique(61514, 'Stormfang Greaves', 2405, 105, ['RA_WUGSTRIKE'],
           "Lined with the old wolf's mane. Your feet never quite touch the ground.", fixed('shoes', 'DEX', 'AGI') + [
        ('Warg Strike damage +20%', 'bonus2 bSkillAtk,"RA_WUGSTRIKE",20;'),
        ('Warg Strike leaps on to 1 more monster within 4 cells of its target', on_skills(['RA_WUGSTRIKE'])),
    ], step='2 more monsters',
        event=area('RA_WUGSTRIKE', lv('RA_WUGSTRIKE'), 4, '1 + callfunc("F_UniqueStep", 61514)')),
    Unique(61522, 'Stillwater Quiver', 2611, 105, ['RA_AIMEDBOLT'],
           'Breathe out. Let the whole world go quiet first.', fixed('accessory', 'DEX', 'AGI') + [
        ('Each Aimed Bolt steadies you: Aimed Bolt cast time -15% and after-cast delay -0.3 seconds for 8 seconds, '
         'stacking up to 4 times. Firing from a different cell starts the count over', on_skills(['RA_AIMEDBOLT'])
         + '\nbonus2 bVariableCastrate,"RA_AIMEDBOLT",-15*@charge61522;'
         + '\nbonus2 bSkillDelay,"RA_AIMEDBOLT",-300*@charge61522;'),
        (None, 'if (getrefine() >= 15) bonus2 bSkillAtk,"RA_AIMEDBOLT",3*@charge61522;'),
    ], step='each stack also adds Aimed Bolt damage +3%', event='''getmapxy(.@map$, .@x, .@y);
if (.@map$ != @stillmap$ || .@x != @stillx || .@y != @stilly)
	@charge61522 = 0;
@stillmap$ = .@map$;
@stillx = .@x;
@stilly = .@y;
callfunc "F_UniqueCharge", 61522, 4, 8, "Still Water";''', look=2627),
    Unique(61507, 'Ashwing Bow', 1705, 105, ['RA_ARROWSTORM', 'RA_AIMEDBOLT'],
           "Strung with a moth's silk that never quite stopped burning.", fixed('weapon', 'DEX', 'AGI') + [
        ('Arrow Storm damage +30%', 'bonus2 bSkillAtk,"RA_ARROWSTORM",30;'),
        ('After Arrow Storm, Aimed Bolt has no cast time for 4 seconds', on_skills(['RA_ARROWSTORM'])),
    ], step='Aimed Bolt damage +25% as well',
        event='''bonus_script "{ bonus2 bVariableCastrate,\\"RA_AIMEDBOLT\\",-100; bonus2 bFixedCastrate,\\"RA_AIMEDBOLT\\",-100; }",
	4, 1|8|1024, 1;
if (callfunc("F_UniqueStep", 61507))
	bonus_script "{ bonus2 bSkillAtk,\\"RA_AIMEDBOLT\\",25; }", 4, 1|8|1024, 1;'''),
    # Minstrel
    Unique(61523, "Wayfarer's Refrain", 1905, 105, ['BA_MUSICALSTRIKE'],
           'Every road has a song, and this one knows them all.', fixed('weapon', 'DEX', 'AGI') + [
        ('Melody Strike damage +30%', 'bonus2 bSkillAtk,"BA_MUSICALSTRIKE",30;'),
        ('Every 4th Melody Strike ends the verse with Great Echo Lv 3 on its target', on_skills(['BA_MUSICALSTRIKE'])),
    ], step='Great Echo Lv 5',
        event=every(61523, 4, 4, 'uniquecastpos "WM_GREAT_ECHO", 3 + 2 * .@up, @skillx, @skilly;')),
    Unique(61524, 'Crown of Answering Halls', 2235, 105, ['WM_GREAT_ECHO'],
           'Sing to it, and something far away sings back.', fixed('head', 'INT', 'DEX') + [
        ('Great Echo damage +20%', 'bonus2 bSkillAtk,"WM_GREAT_ECHO",20;'),
        ('Great Echo is answered: Great Echo Lv 3 sounds where it landed 2 seconds later',
         on_skills(['WM_GREAT_ECHO'])),
    ], step='Great Echo Lv 5', event=later('answering', 'OnAnswering', 2000),
        labels=echo('Crown of Answering Halls: the second Great Echo.', 'OnAnswering', 61524, 'answering',
                    'uniquecastpos "WM_GREAT_ECHO", 3 + 2 * callfunc("F_UniqueStep", 61524), @answeringx, '
                    '@answeringy;')),
    Unique(61525, 'Tremolo Locket', 2611, 105, ['WM_REVERBERATION'],
           'Hold it to your ear and it shakes your teeth.', fixed('accessory', 'INT', 'DEX') + [
        ('For 4 seconds after Reverberation, a monster you kill passes it on to 1 more monster within 4 cells',
         on_skills(['WM_REVERBERATION'])),
    ], step='2 more monsters', event='@tremolo = gettimetick(0) + 4000;',
        kill='''if (gettimetick(0) < @tremolo)
	callfunc "F_UniqueAreaCast", "WM_REVERBERATION", %s, .@x, .@y, 4, 1 + callfunc("F_UniqueStep", 61525),
		killedgid;''' % lv('WM_REVERBERATION')),
    # Wanderer
    Unique(61526, "Serpent's Cadence", 1955, 105, ['DC_THROWARROW'], 'It keeps time, and it keeps moving.',
           fixed('weapon', 'DEX', 'AGI') + [
        ('Slinging Arrow damage +30%', 'bonus2 bSkillAtk,"DC_THROWARROW",30;'),
        ('Each Slinging Arrow adds a step: ASPD +2% and FLEE +6 for 5 seconds, stacking up to 6 times. At 6 steps it '
         'also strikes 1 more monster within 3 cells of its target',
         on_skills(['DC_THROWARROW']) + '\nbonus bAspdRate,2*@charge61526; bonus bFlee,6*@charge61526;'),
    ], step='2 more monsters', event='callfunc "F_UniqueCharge", 61526, 6, 5, "Step";\nif (@charge61526 >= 6)\n\t'
        + area('DC_THROWARROW', lv('DC_THROWARROW'), 3, '1 + callfunc("F_UniqueStep", 61526)')),
    Unique(61527, 'Veil of the Last Encore', 2503, 105, ['WM_GREAT_ECHO'],
           'Worn once by a dancer who would not leave the stage.', fixed('garment', 'INT', 'DEX') + [
        ('Great Echo damage +20%', 'bonus2 bSkillAtk,"WM_GREAT_ECHO",20;'),
        ('Great Echo restores 6% of Max HP and 4% of Max SP to you and party members within 7 cells',
         on_skills(['WM_GREAT_ECHO'])),
    ], step='12% of Max HP', event='''.@heal = 6 + 6 * callfunc("F_UniqueStep", 61527);
.@n = callfunc("F_UniqueAllies", 7, .@ally);
for (.@i = 0; .@i < .@n; .@i++)
	percentheal .@heal, 4, .@ally[.@i];'''),
    Unique(61528, 'Quakestep Slippers', 2404, 105, ['WM_REVERBERATION'],
           'The floor gives up before the dancer does.', fixed('shoes', 'INT', 'DEX') + [
        ('Reverberation damage +20%', 'bonus2 bSkillAtk,"WM_REVERBERATION",20;'),
        ('Reverberation slows up to 5 monsters within 3 cells of its target for 4 seconds. Bosses resist',
         on_skills(['WM_REVERBERATION'])),
    ], step='8 seconds', event='''.@ms = 4000 + 4000 * callfunc("F_UniqueStep", 61528);
.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 3, 5, 1, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_DECREASEAGI, .@ms, 10, 10000, SCSTART_NONE, .@gid[.@i];'''),
    # Arch Bishop
    Unique(61510, 'Sunfire Scarab Brooch', 2611, 105, ['AB_JUDEX'],
           'The scarab rolled the sun across the sand. Now it shines on you.', fixed('accessory', 'INT', 'DEX') + [
        ('Judex damage +20%', 'bonus2 bSkillAtk,"AB_JUDEX",20;'),
        ('Every 4th Judex calls down Adoramus Lv 5 on its target', on_skills(['AB_JUDEX'])),
    ], step='every 3rd', event=every(61510, 4, 3, 'uniquecast "AB_ADORAMUS", 5, @skilltarget;'), look=2605),
    Unique(61529, 'Halo of the Ninth Choir', 2235, 105, ['AB_ADORAMUS'], 'Eight choirs sing. The ninth only listens.',
           fixed('head', 'INT', 'DEX') + [
        ('Your skills need no gemstones', 'bonus bNoGemStone;'),
        ('Adoramus damage +20%', 'bonus2 bSkillAtk,"AB_ADORAMUS",20;'),
        ('Adoramus restores 2% of Max HP to you and party members within 7 cells for each monster within 3 cells of '
         'its target, up to 8%', on_skills(['AB_ADORAMUS'])),
    ], step='up to 16%',
        event='''.@foes = callfunc("F_UniqueFoes", @skillx, @skilly, 3, 4 + 4 * callfunc("F_UniqueStep", 61529), 0, .@gid);
.@n = callfunc("F_UniqueAllies", 7, .@ally);
for (.@i = 0; .@i < .@n; .@i++)
	percentheal 2 * .@foes, 0, .@ally[.@i];''', look=2254),
    Unique(61530, 'Twinlight Gavel', 1510, 105, ['AB_DUPLELIGHT', 'AB_JUDEX'],
           'One light to see by, and one to strike with.', fixed('weapon', 'STR', 'INT') + [
        ('Holy magic damage +20%', 'bonus2 bMagicAtkEle,Ele_Holy,20;'),
        ('While Duple Light is up, normal attacks have a 20% chance to cast Judex Lv 5 on the target',
         'autobonus "{}",200,1,BF_WEAPON|BF_NORMAL,EVENT;'),
    ], step='Judex Lv 10', event='if (getstatus(SC_DUPLELIGHT))\n\tuniquecast "AB_JUDEX", '
                                 '5 + 5 * callfunc("F_UniqueStep", 61530);'),
    # Sura
    Unique(61531, 'Dragonspine Fists', 1811, 105, ['SR_DRAGONCOMBO'],
           'Knuckles cut from a spine that was still moving.', fixed('weapon', 'STR', 'AGI') + [
        ('Dragon Combo damage +20%', 'bonus2 bSkillAtk,"SR_DRAGONCOMBO",20;'),
        ('Every 4th Dragon Combo flows into Sky Net Blow Lv 5', on_skills(['SR_DRAGONCOMBO'])),
    ], step='every 3rd', event=every(61531, 4, 3, 'uniquecast "SR_SKYNETBLOW", 5, getcharid(3);')),
    Unique(61532, 'Thunderhead Beads', 2611, 105, ['SR_RIDEINLIGHTNING'],
           'Count them in a storm. There is always one more.', fixed('accessory', 'STR', 'DEX') + [
        ('Ride In Lightening damage +20%', 'bonus2 bSkillAtk,"SR_RIDEINLIGHTNING",20;'),
        ('Ride In Lightening gathers a spirit sphere for each monster within 3 cells of where it lands, up to 2',
         on_skills(['SR_RIDEINLIGHTNING'])),
    ], step='up to 4',
        event='''.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 3, 2 + 2 * callfunc("F_UniqueStep", 61532), 0, .@gid);
if (.@n)
	addspiritball .@n, 600000;''', look=2608),
    Unique(61533, 'Hellgate Sandals', 2404, 105, ['SR_GATEOFHELL'],
           'Scorched on the way in, and again on the way out.', fixed('shoes', 'STR', 'DEX') + [
        ('Gate of Hell cast time -30%', 'bonus2 bVariableCastrate,"SR_GATEOFHELL",-30;'),
        ('The first kill within 2 seconds of Gate of Hell restores 8% of Max HP and 12% of Max SP',
         on_skills(['SR_GATEOFHELL'])),
    ], step='16% of Max HP and 24% of Max SP', event='@hellgate = gettimetick(0) + 2000;',
        kill='''if (gettimetick(0) < @hellgate) {
	@hellgate = 0;
	.@times = 1 + callfunc("F_UniqueStep", 61533);
	percentheal 8 * .@times, 12 * .@times;
}'''),
    # Mechanic
    Unique(61534, "Foundry's Verdict", 1355, 105, ['NC_POWERSWING'],
           'The hammer asked the question. This is the answer.', fixed('weapon', 'STR', 'DEX') + [
        ('Power Swing damage +20%', 'bonus2 bSkillAtk,"NC_POWERSWING",20;'),
        ('Every 4th Power Swing carries through into Axe Tornado Lv 5', on_skills(['NC_POWERSWING'])),
    ], step='every 3rd', event=every(61534, 4, 3, 'uniquecast "NC_AXETORNADO", 5, getcharid(3);')),
    Unique(61535, 'Piston Harness', 2309, 105, ['NC_BOOSTKNUCKLE'], 'It breathes when you do, only louder.',
           fixed('body', 'DEX', 'VIT') + [
        ('Each Boost Knuckle builds pressure: Boost Knuckle damage +4% for 4 seconds, stacking up to 8 times',
         on_skills(['NC_BOOSTKNUCKLE']) + '\nbonus2 bSkillAtk,"NC_BOOSTKNUCKLE",4*@charge61535;'),
        (None, 'if (getrefine() >= 15) bonus bAspdRate,@charge61535;'),
    ], step='each stack also adds ASPD +1%', event='callfunc "F_UniqueCharge", 61535, 8, 4, "Pressure";', look=2316),
    Unique(61536, "Bombardier's Cowl", 2505, 105, ['NC_ARMSCANNON'],
           'Sewn with extra pockets, none of them fireproof.', fixed('garment', 'STR', 'DEX') + [
        ('Arm Cannon damage +20%', 'bonus2 bSkillAtk,"NC_ARMSCANNON",20;'),
        ('Arm Cannon leaves Magma Eruption Lv 2 where it lands, once every 5 seconds', on_skills(['NC_ARMSCANNON'])),
    ], step='Magma Eruption Lv 5', event=ground(61536, 'bombardier', 5, 5, 'uniquecastpos "NC_MAGMA_ERUPTION", '
                                                '2 + 3 * .@up, @skillx, @skilly;')),
    # Genetic
    Unique(61511, 'Glasshide Bulwark', 2105, 105, ['GN_CART_TORNADO'],
           'Glass grown over hide, thick enough to turn a charge.', fixed('shield', 'VIT', 'STR') + [
        ('Cart Tornado cooldown -0.5 seconds', 'bonus2 bSkillCooldown,"GN_CART_TORNADO",-500;'),
        ('Cart Tornado hardens you for 4 seconds: damage taken from monsters -10%, and you reflect 10% of melee '
         'physical damage taken', on_skills(['GN_CART_TORNADO'])),
    ], step='damage taken from monsters -15%, and you reflect 20%', event='''if (callfunc("F_UniqueStep", 61511))
	bonus_script "{ bonus2 bSubRace,RC_All,15; bonus bShortWeaponDamageReturn,20; }", 4, 1|8|1024, 1;
else
	bonus_script "{ bonus2 bSubRace,RC_All,10; bonus bShortWeaponDamageReturn,10; }", 4, 1|8|1024, 1;''',
        jobs='alchemist'),
    Unique(61537, 'Powderkeg Satchel', 2611, 105, ['GN_CARTCANNON'], 'Do not shake. Do not drop. Do not ask.',
           fixed('accessory', 'STR', 'INT') + [
        ('Cart Cannon damage +20%', 'bonus2 bSkillAtk,"GN_CARTCANNON",20;'),
        ('Every 3rd Cart Cannon also fires at 1 more monster within 5 cells of its target',
         on_skills(['GN_CARTCANNON'])),
    ], step='every 2nd', event=every(61537, 3, 2, area('GN_CARTCANNON', lv('GN_CARTCANNON'), 5, 1)), look=2627),
    Unique(61538, "Briarmother's Wreath", 2235, 105, ['GN_CRAZYWEED'],
           'She wore it to every funeral, and started most of them.', fixed('head', 'INT', 'DEX') + [
        ('Crazy Weed cast time -30%', 'bonus2 bVariableCastrate,"GN_CRAZYWEED",-30;'),
        ('Crazy Weed holds up to 8 monsters within 4 cells of where it lands for 2 seconds. Bosses break free',
         on_skills(['GN_CRAZYWEED'])),
    ], step='4 seconds', event='''.@ms = 2000 + 2000 * callfunc("F_UniqueStep", 61538);
.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 4, 8, 1, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_STOP, .@ms, 1, 10000, SCSTART_NONE, .@gid[.@i];''', look=2207),
    # Guillotine Cross
    Unique(61539, 'Nightglass Talons', 1250, 105, ['GC_CROSSIMPACT'],
           'You see your face in them, and then nothing at all.', fixed('weapon', 'STR', 'AGI') + [
        ('Cross Impact damage +15%', 'bonus2 bSkillAtk,"GC_CROSSIMPACT",15;'),
        ('A kill within 2 seconds of Cross Impact sharpens the next ones for 4 seconds: Cross Impact damage +20%, and '
         'it costs no SP', on_skills(['GC_CROSSIMPACT'])),
    ], step='8 seconds', event='@nightglass = gettimetick(0) + 2000;',
        kill='''if (gettimetick(0) < @nightglass)
	bonus_script "{ bonus2 bSkillAtk,\\"GC_CROSSIMPACT\\",20; bonus2 bSkillUseSPrate,\\"GC_CROSSIMPACT\\",100; }",
		4 + 4 * callfunc("F_UniqueStep", 61539), 1|8|1024, 1;'''),
    Unique(61505, 'Embersilk Shawl', 2505, 105, ['GC_ROLLINGCUTTER', 'GC_CROSSRIPPERSLASHER'],
           "Spun from the Matron's own web. It doesn't burn.", fixed('garment', 'STR', 'AGI') + [
        ('Rolling Cutter damage +30%', 'bonus2 bSkillAtk,"GC_ROLLINGCUTTER",30;'),
        ('Every 5th Rolling Cutter throws Cross Ripper Slasher Lv 5 at up to 3 monsters within 5 cells',
         on_skills(['GC_ROLLINGCUTTER'])),
    ], step='every 3rd', event=every(61505, 5, 3, area('GC_CROSSRIPPERSLASHER', 5, 5, 3, spare=0),
                                     ready='getstatus(SC_ROLLINGCUTTER)')),
    Unique(61540, "Ripper's Stride", 2405, 105, ['GC_CROSSRIPPERSLASHER'],
           'It walks in circles until something is in the middle.', fixed('shoes', 'STR', 'AGI') + [
        ('Cross Ripper Slasher damage +20%', 'bonus2 bSkillAtk,"GC_CROSSRIPPERSLASHER",20;'),
        ('Cross Ripper Slasher adds 1 rotation counter', on_skills(['GC_CROSSRIPPERSLASHER'])),
    ], step='2 rotation counters', event='''// Rolling Cutter's own limits: at most 10 counters, for 10 seconds from the last.
.@counters = getstatus(SC_ROLLINGCUTTER, 1) + 1 + callfunc("F_UniqueStep", 61540);
sc_start SC_ROLLINGCUTTER, 10000, min(.@counters, 10);'''),
    # Shadow Chaser
    Unique(61541, "Trickster's Recurve", 1705, 105, ['SC_TRIANGLESHOT'], 'Three arrows, two targets, one alibi.',
           fixed('weapon', 'DEX', 'AGI') + [
        ('Triangle Shot damage +15%', 'bonus2 bSkillAtk,"SC_TRIANGLESHOT",15;'),
        ('Every 3rd Triangle Shot also strikes up to 2 more monsters within 3 cells of its target',
         on_skills(['SC_TRIANGLESHOT'])),
    ], step='every 2nd', event=every(61541, 3, 2, area('SC_TRIANGLESHOT', lv('SC_TRIANGLESHOT'), 3, 2))),
    Unique(61542, "Menace's Grin", 2235, 105, ['SC_FATALMENACE'], 'The last thing they saw, and they saw it twice.',
           fixed('head', 'STR', 'AGI') + [
        ('Fatal Menace damage +30%', 'bonus2 bSkillAtk,"SC_FATALMENACE",30;'),
        ('Fatal Menace restores 2% of Max HP and gives Perfect Dodge +20 for 3 seconds', on_skills(['SC_FATALMENACE'])),
    ], step='4% of Max HP and Perfect Dodge +40', event='''// It's up all fight long and has no cap, so grown it would dodge nearly everything.
if (callfunc("F_UniqueStep", 61542)) {
	percentheal 4, 0;
	bonus_script "{ norefinescale; bonus bFlee2,40; }", 3, 1|8|1024, 1;
} else {
	percentheal 2, 0;
	bonus_script "{ norefinescale; bonus bFlee2,20; }", 3, 1|8|1024, 1;
}''', look=5019),
    Unique(61503, "Molten Hare's Foot", 2611, 105, ['SC_FEINTBOMB'],
           'Still warm, and lucky for everyone but the hare.', fixed('accessory', 'DEX', 'AGI') + [
        ('Feint Bomb cooldown -2 seconds', 'bonus2 bSkillCooldown,"SC_FEINTBOMB",-2000;'),
        ('Feint Bomb lets you bolt for 4 seconds: movement speed +25%, and Triangle Shot and Fatal Menace damage +20%',
         on_skills(['SC_FEINTBOMB'])),
    ], step='8 seconds', event='''bonus_script "{ bonus bSpeedAddRate,25; bonus2 bSkillAtk,\\"SC_TRIANGLESHOT\\",20; bonus2 bSkillAtk,\\"SC_FATALMENACE\\",20; }",
	4 + 4 * callfunc("F_UniqueStep", 61503), 1|8|1024, 1;''', look=2605),
    # Wave 2 (PROGRESSION.md, phase 7): three for each expanded class, Kagerou and Oboro sharing theirs, one for each of
    # its top skills. The Tidefall's rares and bosses (npc/custom/act3.txt) drop them too (db/import/mob_db.yml).
    # Kagerou and Oboro
    Unique(61548, 'Hundred-Petal Tanto', 13003, 105, ['NJ_KUNAI'],
           'Count the petals as they fall. Nobody ever reaches a hundred.', fixed('weapon', 'STR', 'DEX') + [
        ('Throw Kunai damage +30%', 'bonus2 bSkillAtk,"NJ_KUNAI",30;'),
        ('Every 4th Throw Kunai bursts into Kunai Explosion Lv 5 on its target', on_skills(['NJ_KUNAI'])),
    ], step='every 3rd', event=every(61548, 4, 3, 'uniquecast "KO_BAKURETSU", 5, @skilltarget;'),
        stats={'Attack': 150}),
    Unique(61549, 'Smokepowder Mantle', 2503, 105, ['KO_BAKURETSU'],
           'The smoke clears, and there are more knives than before.', fixed('garment', 'STR', 'DEX') + [
        ('Kunai Explosion damage +20%', 'bonus2 bSkillAtk,"KO_BAKURETSU",20;'),
        ('Kunai Explosion scatters Throw Kunai at up to 3 monsters within 3 cells of its target',
         on_skills(['KO_BAKURETSU'])),
    ], step='up to 5 monsters',
        event=step(61549) + area('NJ_KUNAI', lv('NJ_KUNAI'), 3, '3 + 2 * .@up', spare=0)),
    Unique(61550, 'Thread of Parting', 2611, 105, ['KO_SETSUDAN'], 'It was tied to someone once. Now it only cuts.',
           fixed('accessory', 'STR', 'DEX') + [
        ('Soul Cutter damage +20%', 'bonus2 bSkillAtk,"KO_SETSUDAN",20;'),
        ('Soul Cutter also strikes up to 3 more monsters within 3 cells of its target', on_skills(['KO_SETSUDAN'])),
    ], step='up to 6 more', event=step(61550) + area('KO_SETSUDAN', lv('KO_SETSUDAN'), 3, '3 + 3 * .@up')),
    # Rebellion
    Unique(61551, 'Sundance Repeater', 13119, 105, ['RL_FIREDANCE'],
           'It was made for one last dance. It has danced ever since.', fixed('weapon', 'DEX', 'AGI') + [
        ('Fire Dance damage +30%', 'bonus2 bSkillAtk,"RL_FIREDANCE",30;'),
        ('Every 4th Fire Dance ends with Desperado Lv 5 around you', on_skills(['RL_FIREDANCE'])),
    ], step='every 3rd', event=every(61551, 4, 3, 'uniquecast "GS_DESPERADO", 5, getcharid(3);'),
        stats={'Attack': 150}),
    Unique(61552, 'Last Stand Duster', 2503, 105, ['GS_DESPERADO'], 'Come closer, it says. They always do.',
           fixed('garment', 'DEX', 'AGI') + [
        ('Desperado damage +20%', 'bonus2 bSkillAtk,"GS_DESPERADO",20;'),
        ('Desperado drags up to 6 monsters within 5 cells to you, once every 3 seconds. Bosses hold their ground',
         on_skills(['GS_DESPERADO'])),
    ], step='up to 10 monsters', event='''if (gettimetick(0) >= @laststand) {
	@laststand = gettimetick(0) + 3000;
	getmapxy(.@map$, .@x, .@y);
	callfunc "F_UniquePull", .@x, .@y, 5, 6 + 4 * callfunc("F_UniqueStep", 61552), .@x, .@y;
}'''),
    Unique(61553, 'Fanfire Bandolier', 2611, 105, ['GS_RAPIDSHOWER'],
           'One hand on the trigger, the other on the hammer, and no hands for anything else.',
           fixed('accessory', 'DEX', 'AGI') + [
        ('Each Rapid Shower warms the hammer: Rapid Shower after-cast delay -0.2 seconds for 5 seconds, stacking up to 5 '
         'times', on_skills(['GS_RAPIDSHOWER']) + '\nbonus2 bSkillDelay,"GS_RAPIDSHOWER",-200*@charge61553;'),
        (None, 'if (getrefine() >= 15) bonus2 bSkillAtk,"GS_RAPIDSHOWER",3*@charge61553;'),
    ], step='each stack also adds Rapid Shower damage +3%',
        event='callfunc "F_UniqueCharge", 61553, 5, 5, "Fanfire";'),
    # Star Emperor
    Unique(61554, 'Daybreak Codex', 1551, 105, ['SJ_PROMINENCEKICK'],
           'Every page is the same morning, written down by someone who saw it.', fixed('weapon', 'LUK', 'STR') + [
        ('Prominence Kick damage +30%', 'bonus2 bSkillAtk,"SJ_PROMINENCEKICK",30;'),
        ('Every 4th Prominence Kick is followed by Solar Burst Lv 5 around you', on_skills(['SJ_PROMINENCEKICK'])),
    ], step='every 3rd', event=every(61554, 4, 3, 'uniquecast "SJ_SOLARBURST", 5, getcharid(3);')),
    Unique(61555, 'Moonrise Sandals', 2404, 105, ['SJ_FULLMOONKICK'], 'The moon goes down, and they pull it up again.',
           fixed('shoes', 'LUK', 'STR') + [
        ('Full Moon Kick damage +20%', 'bonus2 bSkillAtk,"SJ_FULLMOONKICK",20;'),
        ("Full Moon Kick puts you back under New Moon Kick's cover, ready for another Full Moon Kick, "
         'once every 6 seconds', on_skills(['SJ_FULLMOONKICK'])),
    ], step='once every 3 seconds',
        event=ground(61555, 'moonrise', 6, 3, 'sc_start SC_NEWMOON, 15000, %s;' % lv('SJ_NEWMOONKICK'))),
    Unique(61556, 'Thousand-Star Sash', 2611, 105, ['SJ_FLASHKICK'], 'Pick a star. It has already picked you.',
           fixed('accessory', 'LUK', 'STR') + [
        ('Flash Kick damage +20%', 'bonus2 bSkillAtk,"SJ_FLASHKICK",20;'),
        ('Flash Kick also strikes and marks up to 2 more monsters within 5 cells of its target',
         on_skills(['SJ_FLASHKICK'])),
    # The server takes the target's mark only after the hit that runs this event, so the others wait for it. At most 5
    # monsters can be marked, so +15 leaves room for one new target.
    ], step='up to 3 more', event='@starsgid = @skilltarget;\n' + later('stars', 'OnThousandStars', 100),
        labels=echo('Thousand-Star Sash: Flash Kick strikes and marks others.', 'OnThousandStars', 61556, 'stars',
                    'callfunc "F_UniqueAreaCast", "SJ_FLASHKICK", %s, @starsx, @starsy, 5,\n\t\t'
                    '2 + callfunc("F_UniqueStep", 61556), @starsgid;' % lv('SJ_FLASHKICK'))),
    # Soul Reaper
    Unique(61557, "Ferryman's Lantern", 1610, 105, ['SP_SPA'], 'Follow the light. Everyone does, in the end.',
           fixed('staff', 'INT', 'DEX') + [
        ('Espa damage +30%', 'bonus2 bSkillAtk,"SP_SPA",30;'),
        ('Every 4th Espa also strikes up to 3 more monsters within 4 cells of its target', on_skills(['SP_SPA'])),
    ], step='every 3rd', event=every(61557, 4, 3, area('SP_SPA', lv('SP_SPA'), 4, 3))),
    Unique(61558, 'Cowl of Restless Souls', 2235, 105, ['SL_SMA', 'SP_SPA'],
           'They whisper all at once, and one of them is always right.', fixed('head', 'INT', 'DEX') + [
        ('Esma damage +20%', 'bonus2 bSkillAtk,"SL_SMA",20;'),
        ('Espa readies Esma for 3 seconds, as Estun does', on_skills(['SP_SPA'])),
    ], step='Esma also has no cast time for those 3 seconds', event='''sc_start SC_SMA, 3000, 10;
if (callfunc("F_UniqueStep", 61558))
	bonus_script "{ bonus2 bVariableCastrate,\\"SL_SMA\\",-100; bonus2 bFixedCastrate,\\"SL_SMA\\",-100; }",
		3, 1|8|1024, 1;'''),
    Unique(61559, "Mourner's Rosary", 2611, 105, ['SP_CURSEEXPLOSION'], 'A bead for every grudge. The string is long.',
           fixed('accessory', 'INT', 'DEX') + [
        ('Curse Explosion damage +20%', 'bonus2 bSkillAtk,"SP_CURSEEXPLOSION",20;'),
        ('Curse Explosion also casts Soul Curse Lv 2 near one of the monsters it hits, with a 50% chance to curse each '
         'monster around it, so the next Curse Explosion hits the cursed ones harder', on_skills(['SP_CURSEEXPLOSION'])),
    # The event runs at the explosion's first hit, so the curse waits until it has hit every monster.
    ], step='Soul Curse Lv 5, with an 80% chance', event=later('mourner', 'OnMourner', 100),
        labels=echo("Mourner's Rosary: the curse Curse Explosion leaves.", 'OnMourner', 61559, 'mourner',
                    'callfunc "F_UniqueAreaCast", "SP_SOULCURSE", 2 + 3 * callfunc("F_UniqueStep", 61559),\n\t\t'
                    '@mournerx, @mournery, 2, 1, 0;')),
    # Wave 3 (PROGRESSION.md, phase 7): three each for the Super Novice and the Summoner, dropped in the Tidefall like
    # wave 2's. The Super Novice's borrow from the classes it never joined, and their bases fit nobody else.
    # Super Novice
    Unique(61560, "Understudy's Knife", 1246, 105, ['RG_BACKSTAP'], "It knows everyone else's lines by heart.",
           fixed('weapon', 'STR', 'AGI') + [
        ('Back Stab damage +30%', 'bonus2 bSkillAtk,"RG_BACKSTAP",30;'),
        ('Every 4th Back Stab is followed by Sonic Blow Lv 10 on its target', on_skills(['RG_BACKSTAP'])),
    ], step='every 3rd', event=every(61560, 4, 3, 'uniquecast "AS_SONICBLOW", 10, @skilltarget;'),
        stats={'Attack': 150}),
    Unique(61561, "Spendthrift's Cap", 5119, 105, ['MC_MAMMONITE'], 'Money is no object. It is ammunition.',
           fixed('head', 'STR', 'AGI') + [
        ('Mammonite damage +20%', 'bonus2 bSkillAtk,"MC_MAMMONITE",20;'),
        ('Mammonite also strikes up to 2 more monsters within 2 cells of its target, for no extra zeny',
         on_skills(['MC_MAMMONITE'])),
    ], step='up to 4 more', event=step(61561) + area('MC_MAMMONITE', lv('MC_MAMMONITE'), 2, '2 + 2 * .@up')),
    Unique(61562, 'Unlikely Vow', 2628, 105, ['CR_HOLYCROSS'], 'Sworn by someone nobody expected to keep it.',
           fixed('accessory', 'STR', 'DEX') + [
        ('Each Holy Cross strengthens the next ones: Holy Cross damage +10% for 5 seconds, stacking up to 5 times',
         on_skills(['CR_HOLYCROSS']) + '\nbonus2 bSkillAtk,"CR_HOLYCROSS",10*@charge61562;'),
        (None, 'if (getrefine() >= 15) bonus2 bSubRace,RC_All,2*@charge61562;'),
    ], step='each stack also cuts damage taken from monsters by 2%',
        event='callfunc "F_UniqueCharge", 61562, 5, 5, "Vow";'),
    # Summoner
    Unique(61563, 'Crowcall Foxtail', 1686, 105, ['SU_PICKYPECK'],
           'Wave it once, and something with a beak takes an interest.', fixed('weapon', 'STR', 'DEX') + [
        ('Picky Peck damage +30%', 'bonus2 bSkillAtk,"SU_PICKYPECK",30;'),
        ('Every 4th Picky Peck sets off Lunatic Carrot Beat Lv 5 on its target', on_skills(['SU_PICKYPECK'])),
    ], step='every 3rd', event=every(61563, 4, 3, 'uniquecast "SU_LUNATICCARROTBEAT", 5, @skilltarget;'),
        stats={'Attack': 150}),
    Unique(61564, 'Carrotpatch Cloak', 2503, 105, ['SU_LUNATICCARROTBEAT'],
           'Something is always burrowing toward it.', fixed('garment', 'STR', 'DEX') + [
        ('Lunatic Carrot Beat cooldown -3 seconds', 'bonus2 bSkillCooldown,"SU_LUNATICCARROTBEAT",-3000;'),
        ('Lunatic Carrot Beat drags up to 6 monsters within 4 cells onto its target. Bosses hold their ground',
         on_skills(['SU_LUNATICCARROTBEAT'])),
    ], step='up to 10 monsters', event='callfunc "F_UniquePull", @skillx, @skilly, 4, '
                                       '6 + 4 * callfunc("F_UniqueStep", 61564), @skillx, @skilly;'),
    Unique(61565, "Clawkeeper's Bell", 2611, 105, ['SU_SCRATCH'], 'The bell is a warning. The claws are not.',
           fixed('accessory', 'STR', 'DEX') + [
        ('Scratch damage +20%', 'bonus2 bSkillAtk,"SU_SCRATCH",20;'),
        ('After Scratch, Picky Peck has no cast time for 5 seconds', on_skills(['SU_SCRATCH'])),
    ], step='8 seconds', event='''bonus_script "{ bonus2 bVariableCastrate,\\"SU_PICKYPECK\\",-100; bonus2 bFixedCastrate,\\"SU_PICKYPECK\\",-100; }",
	5 + 3 * callfunc("F_UniqueStep", 61565), 1|8|1024, 1;'''),
    # Bangungot Hospital (npc/custom/relics.txt): its boss's own trick, the Pillar of Spirit that heals him, for the
    # wearer. The pillar is where the last of eight kills fell, so it rewards holding a spot.
    Unique(61517, "Night Nurse's Lamp", 2611, 105, [], "The ward it lit never did get back to sleep.", [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Max HP +10%, Max SP +10%', 'bonus bMaxHPrate,10; bonus bMaxSPrate,10;'),
        ('Every 8 kills raise your Pillar of Spirit where the last monster fell, for 20 seconds. The mini-map marks it',
         None),
        ('Within 4 cells of your pillar, recover 2% of Max HP and Max SP every second, your casts can\'t be '
         'interrupted, and ATK and MATK +10%',
         'if (@pillarnear) { bonus bNoCastCancel; bonus bAtkRate,10; bonus bMatkRate,10; }'),
    ], step='every 6 kills',
        kill='''if (++@pillarkills >= 8 - 2 * callfunc("F_UniqueStep", 61517)) {
	@pillarkills = 0;
	@pillarx = .@x;
	@pillary = .@y;
	@pillarmap$ = .@map$;
	@pillarend = gettimetick(2) + 20;
	viewpoint 1, .@x, .@y, 60, 0x66CCFF;
	dispbottom "A Pillar of Spirit rises.", 0x66CCFF;
	deltimer "Uniques::OnPillar";
	addtimer 100, "Uniques::OnPillar";
}''',
        labels='''// Night Nurse's Lamp: once a second, whether the wearer stands by the pillar, until it fades.
OnPillar:
	getmapxy(.@map$, .@x, .@y);
	.@up = isequipped(61517) && !isdead() && @pillarend > gettimetick(2) && .@map$ == @pillarmap$;
	.@near = .@up && distance(.@x, .@y, @pillarx, @pillary) <= 4;
	if (.@near != @pillarnear) {
		@pillarnear = .@near;
		recalculatestat;
	}
	if (!.@up) {
		viewpoint 2, 0, 0, 60, 0;
		end;
	}
	if (.@near) {
		percentheal 2, 2;
		specialeffect2 EF_MAPPILLAR2;
	}
	addtimer 1000, "Uniques::OnPillar";
	end;''', exclusive=True),
    # The other Memory Instances' uniques (npc/custom/relics.txt), each on its instance's own trick: Orc's Memory's
    # crowds, the Endless Tower's climb, the Sealed Shrine's seals, Nidhogg's shadow, Old Glast Heim's turned-back
    # time, Buwaya Cave's crocodile, who drags its prey under, the Malangdo Culvert's angry sea god, the Horror Toy
    # Factory's presents and the Isle of Bios's laughing reaper (#205). The Sky Fortress's, the Temple of the Demon
    # God's, the Water Garden's and the Villa of Deception's are with the Tier 6 ones (#236, #237).
    Unique(61543, 'Warband Drape', 2501, 50, [], 'Cut from a banner that never once stood alone.', [
        ('For each monster within 5 cells, ATK and MATK +2% (up to +16%) and damage taken from monsters -1% (up to '
         '-8%). Each monster counts as two at rank 5',
         '.@rate = min(16, 20 * @horde / (10 - min(5, wornrank(61543))));\n'
         'bonus bAtkRate,.@rate; bonus bMatkRate,.@rate;\n'
         'bonus2 bSubRace,RC_All,min(8, 10 * @horde / (10 - min(5, wornrank(61543))));'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
    ], [(9, 9, 18), (1, 550, 1100), (220, 10, 15)],
        labels='''// Warband Drape: once a second, how many monsters stand near the wearer.
OnHorde:
	@hordeon = 0;
	.@n = 0;
	if (isequipped(61543)) {
		@hordeon = 1;
		addtimer 1000, "Uniques::OnHorde";
		if (!isdead()) {
			getmapxy(.@map$, .@x, .@y);
			.@n = callfunc("F_UniqueFoes", .@x, .@y, 5, 8, 0, .@gid);
		}
	}
	if (.@n != @horde) {
		@horde = .@n;
		recalculatestat;
	}
	end;''', exclusive=True, stats={'Defense': 14}),
    Unique(61544, 'Hundredfloor Climbers', 2401, 88, [], 'The soles are worn through on every step but the last.', [
        ('Each kill climbs a floor, and every 10 floors give ATK and MATK +2%. 30 seconds without a kill, or falling in '
         'battle, puts you back on the ground',
         'bonus bAtkRate,2*(@floor/10); bonus bMatkRate,2*(@floor/10);'),
        ('The 100th floor restores all HP and SP and gives ATK and MATK +30% and movement speed +25% for 30 seconds. '
         'Then the climb starts over', None),
        ('Max HP +15%, Max SP +15%', 'bonus bMaxHPrate,15; bonus bMaxSPrate,15;'),
    ], [(22, 30, 60), (16, 10, 15), (220, 13, 20)],
        kill='''@floor++;
@floorend = gettimetick(2) + 30;
if (@floor >= 100) {
	@floor = 0;
	percentheal 100, 100;
	bonus_script "{ bonus bAtkRate,30; bonus bMatkRate,30; bonus bSpeedAddRate,25; }", 30, 1|8|1024, 1;
	specialeffect2 EF_ANGEL;
	showscript "The 100th floor!", getcharid(3);
	recalculatestat;
} else if (@floor % 10 == 0) {
	dispbottom "Floor " + @floor + ".", 0xFFCC66;
	recalculatestat;
}
if (!@flooron) {
	@flooron = 1;
	addtimer 1000, "Uniques::OnFloor";
}''',
        labels='''// Hundredfloor Climbers: the fall back to the ground.
OnFloor:
	if (isequipped(61544) && !isdead() && @floorend > gettimetick(2)) {
		addtimer 1000, "Uniques::OnFloor";
		end;
	}
	@flooron = 0;
	if (@floor >= 10)
		dispbottom "Back to the ground floor.", 0xFFCC66;
	@floor = 0;
	recalculatestat;
	end;''', exclusive=True, stats={'Defense': 18}),
    Unique(61545, "Last Apostle's Seal", 2611, 105, [], 'Twelve were broken. This one only bent.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Attacks have a 10% chance to mark the target for 5 seconds: it takes 30% more damage from everyone, or 15% '
         'more if it\'s a boss',
         'bonus4 bAddEff,SC_RAID,1000,ATF_TARGET|ATF_SHORT|ATF_LONG|ATF_WEAPON|ATF_MAGIC,5000;'),
        ('Attacks have a 10% chance to silence the target for 5 seconds',
         'bonus4 bAddEff,Eff_Silence,1000,ATF_TARGET|ATF_SHORT|ATF_LONG|ATF_WEAPON|ATF_MAGIC,5000;'),
        (None, 'if (getrefine() >= 15) '
               'bonus4 bAddEff,SC_RAID,1000,ATF_TARGET|ATF_SHORT|ATF_LONG|ATF_WEAPON|ATF_MAGIC,5000;'),
    ], step='a 20% chance to mark', exclusive=True, look=2608),
    Unique(61546, 'Shade of the Root-Gnawer', 2501, 105, [], 'It came loose when the nest fell, and it is still hungry.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Max HP +10%, FLEE +30', 'bonus bMaxHPrate,10; bonus bFlee,30;'),
        ('Kills let the shade loose on up to 3 monsters within 3 cells of the corpse. It strikes with Cross of Darkness '
         'Lv 10, or with Soul Strike of Darkness Lv 10 if your base INT is higher than your STR and DEX', None),
    ], step='up to 6 monsters',
        kill='''.@caster = readparam(bInt) > readparam(bStr) && readparam(bInt) > readparam(bDex);
callfunc "F_UniqueAreaCast", .@caster ? "NPC_DARKSTRIKE" : "NPC_DARKCROSS", 10, .@x, .@y, 3, 3 + 3 * callfunc("F_UniqueStep", 61546), killedgid;''',
        exclusive=True),
    Unique(61547, 'Vest of the Borrowed Hour', 2305, 105, [], 'It has been taken off only once, and then it was not.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Max HP +10%, Max SP +10%', 'bonus bMaxHPrate,10; bonus bMaxSPrate,10;'),
        ('When hit below 35% HP, your time turns back: HP and SP return to the most you had in the last 5 seconds, and '
         'for 8 seconds ATK and MATK +20% and cast time -30%. At most once every 60 seconds',
         'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], step='every 40 seconds',
        event='''if (Hp * 100 < MaxHp * 35 && gettimetick(2) >= @hourready && getarraysize(@hourhp)) {
	@hourready = gettimetick(2) + 60 - 20 * callfunc("F_UniqueStep", 61547);
	.@hp = max(@hourhp);
	.@sp = max(@hoursp);
	heal max(0, .@hp - Hp), max(0, .@sp - Sp);
	bonus_script "{ bonus bAtkRate,20; bonus bMatkRate,20; bonus bVariableCastrate,-30; }", 8, 1|8|1024, 1;
	specialeffect2 EF_TELEPORTATION;
	showscript "Not yet!", getcharid(3);
}''',
        labels='''// Vest of the Borrowed Hour: the wearer's HP and SP over the last 5 seconds.
OnHour:
	@houron = 0;
	if (!isequipped(61547) || isdead()) {
		deletearray @hourhp;
		deletearray @hoursp;
	} else {
		@hourhp[@hourat] = Hp;
		@hoursp[@hourat] = Sp;
		@hourat = (@hourat + 1) % 5;
	}
	if (isequipped(61547)) {
		@houron = 1;
		addtimer 1000, "Uniques::OnHour";
	}
	end;''', starts=True, exclusive=True),
    Unique(61567, 'Riverbed Jaw', 2611, 105, [], 'It let go of the last one only because the river had it.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Max HP +10%, 15% less damage from Water attacks', 'bonus bMaxHPrate,10; bonus2 bSubEle,Ele_Water,15;'),
        ('Kills cast Frost Diver Lv 10 on up to 3 monsters within 3 cells of the corpse, dragging them under the cold '
         'water', None),
    ], step='up to 6 monsters',
        kill='callfunc "F_UniqueAreaCast", "MG_FROSTDIVER", 10, .@x, .@y, 3, 3 + 3 * callfunc("F_UniqueStep", 61567), '
             'killedgid;',
        exclusive=True),
    Unique(61568, 'Wrathtide Treads', 2403, 105, [], 'They walked out of the culverts. The sea came with them.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Max HP +10%, movement speed +10%', 'bonus bMaxHPrate,10; bonus bSpeedRate,10;'),
        ("When hit, an 8% chance to cast Storm Gust Lv 5 at the attacker, raising the sea god's wrath around it",
         'bonus3 bAutoSpellWhenHit,"WZ_STORMGUST",5,80 + 80 * (getrefine() >= 15);'),
    ], step='a 16% chance', exclusive=True),
    Unique(61583, "Packer's Smock", 2305, 105, [], 'The pockets are sewn shut. Something in them still rattles.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Every 20 kills, a random present drops out of a pocket: 30% of your HP and SP back, or 15 seconds of either '
         'ATK and MATK +20%, ASPD +15% and after-cast delay -15%, or 20% less damage taken', None),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
    ], step='every 13 kills',
        kill='''if (++@presents >= 20 - 7 * callfunc("F_UniqueStep", 61583)) {
	@presents = 0;
	specialeffect2 EF_MVP;
	switch (rand(4)) {
	case 0:
		percentheal 30, 30;
		showscript "A cookie!", getcharid(3), SELF;
		break;
	case 1:
		bonus_script "{ bonus bAtkRate,20; bonus bMatkRate,20; }", 15, 1|8|1024, 1;
		showscript "A tin soldier!", getcharid(3), SELF;
		break;
	case 2:
		bonus_script "{ bonus bAspdRate,15; bonus bDelayrate,-15; }", 15, 1|8|1024, 1;
		showscript "A spinning top!", getcharid(3), SELF;
		break;
	case 3:
		bonus_script "{ bonus2 bSubRace,RC_All,20; }", 15, 1|8|1024, 1;
		showscript "A stuffed bear!", getcharid(3), SELF;
		break;
	}
}''',
        exclusive=True),
    Unique(61584, 'Hood of the Last Hour', 2235, 105, [], 'Something inside it is always about to laugh.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Every 8 kills, the hood laughs: ATK and MATK +20% for 6 seconds, and monsters within 5 cells are cursed for 10 '
         'seconds, so they crawl and hit softer (not bosses)', None),
        ('Critical damage +15%', 'bonus bCritAtkRate,15;'),
    ], step='ATK and MATK for 9 seconds',
        # The curse ignores LUK, which would shrug most of it off. The buff names MATK first because the engine takes two
        # equal scripts for one buff, and the Packer's Smock's would swallow it.
        kill='''if (++@laughs >= 8) {
	@laughs = 0;
	getmapxy(.@map$, .@hx, .@hy);
	.@n = callfunc("F_UniqueFoes", .@hx, .@hy, 5, 30, 0, .@gid);
	for (.@i = 0; .@i < .@n; .@i++)
		sc_start SC_CURSE, 10000, 1, 10000, SCSTART_NORATEDEF | SCSTART_NOTICKDEF, .@gid[.@i];
	specialeffect2 EF_CURSEATTACK;
	bonus_script "{ bonus bMatkRate,20; bonus bAtkRate,20; }", 6 + 3 * callfunc("F_UniqueStep", 61584), 1|8|1024, 1;
	showscript "Heh heh heh...", getcharid(3), SELF;
}''',
        exclusive=True),
    # Soulfall's bosses, on the Wakeful Heath, in the Burdened Fields, on the Listening Shore and on the Pale Crypt's two
    # floors (npc/custom/act4.txt)
    Unique(61578, 'The Third Rope', 2611, 105, [], 'The first two broke. He was fond of this one.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Max HP +10%, 15% less damage from Undead attacks', 'bonus bMaxHPrate,10; bonus2 bSubEle,Ele_Undead,15;'),
        ('Every 60 kills, the rope is around you for 5 minutes: if you die, you get up again with 70% of your HP '
         '(Kaizel Lv 7)', None),
    ], step='every 40 kills',
        kill='''if (++@rope >= 60 - 20 * callfunc("F_UniqueStep", 61578)) {
	@rope = 0;
	sc_start SC_KAIZEL, 300000, 7;
	specialeffect2 EF_KAIZEL;
	dispbottom "The rope tightens. If you die in the next 5 minutes, you'll get up again.", 0xFFCC66;
}''',
        exclusive=True),
    Unique(61579, "Toll-Taker's Shroud", 2501, 105, [], 'The hem is heavy with everybody he never let go of.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Each kill hangs a soul on the shroud for 20 seconds, stacking up to 10 times: ATK and MATK +1% each',
         'bonus bAtkRate,@charge61579; bonus bMatkRate,@charge61579;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
    ], step='stacks up to 15 times',
        kill='callfunc "F_UniqueCharge", 61579, 10 + 5 * callfunc("F_UniqueStep", 61579), 20, "Souls";', exclusive=True),
    Unique(61580, "Hark's Marching Boots", 2401, 105, [], 'They keep time by themselves. Try not to stop.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Each kill quickens the march for 10 seconds, stacking up to 10 times: ASPD +1% and after-cast delay -1% each',
         'bonus bAspdRate,@charge61580; bonus bDelayrate,-@charge61580;'),
        ('Movement speed +10%', 'bonus bSpeedRate,10;'),
    ], step='lasts 15 seconds',
        kill='callfunc "F_UniqueCharge", 61580, 10, 10 + 5 * callfunc("F_UniqueStep", 61580), "March";', exclusive=True),
    Unique(61581, 'The Fine Print', 2105, 105, [], 'Clause nine says you were never here.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Every 40 kills, a clause comes into force: 20% less damage taken for 30 seconds', None),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
    ], step='every 25 kills',
        kill='''if (++@clause >= 40 - 15 * callfunc("F_UniqueStep", 61581)) {
	@clause = 0;
	bonus_script "{ bonus2 bSubRace,RC_All,20; }", 30, 1|8|1024, 1;
	specialeffect2 EF_GUARD;
	showscript "Clause nine!", getcharid(3), SELF;
}''',
        exclusive=True),
    Unique(61582, 'Tilted Circlet', 2234, 105, [], 'It never sits straight. Neither did she.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Tilts to the other side every 10 kills. Light: ATK and MATK +12%. Heavy: 12% less damage taken',
         'bonus bAtkRate,@tiltby*(@tilt==1); bonus bMatkRate,@tiltby*(@tilt==1); bonus2 bSubRace,RC_All,@tiltby*(@tilt==2);'),
        ('Max SP +15%', 'bonus bMaxSPrate,15;'),
    ], step='ATK and MATK +16%, or 16% less damage taken',
        kill='''if (++@tiltkills % 10 == 0 || !@tilt) {
	@tilt = @tilt == 1 ? 2 : 1;
	@tiltby = 12 + 4 * callfunc("F_UniqueStep", 61582);
	showscript @tilt == 1 ? "Light" : "Heavy", getcharid(3), SELF;
	recalculatestat;
}''',
        exclusive=True),
    # Skyfall's bosses, on Windscar Adrift and Cloudbreak Coil (npc/custom/act5.txt)
    Unique(61585, 'Slipwind Greaves', 2403, 105, [], 'It never once touched the ground. You will, but later.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('Nothing knocks you back', 'bonus bNoKnockback;'),
        ('When you\'re hit, a 10% chance of movement speed +25% and FLEE +40 for 5 seconds',
         'autobonus2 "{}",100,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], step='for 8 seconds',
        event='''bonus_script "{ bonus bSpeedRate,25; bonus bFlee,40; }", 5 + 3 * callfunc("F_UniqueStep", 61585), 1|8|1024, 1;
specialeffect2 EF_INCAGILITY;''', exclusive=True),
    Unique(61586, "Hollowhorn's Answer", 2503, 105, [], 'Everybody asked him the same question. He gave them all this.', [
        ('All stats +8, ATK +8%, MATK +8%', 'bonus bAllStats,8; bonus bAtkRate,8; bonus bMatkRate,8;'),
        ('When you\'re hit, a 10% chance to take 30% less damage from bosses for 5 seconds',
         'autobonus2 "{}",100,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
    ], step='for 8 seconds',
        event='''bonus_script "{ bonus2 bSubClass,Class_Boss,30; }", 5 + 3 * callfunc("F_UniqueStep", 61586), 1|8|1024, 1;
specialeffect2 EF_GUARD;''', exclusive=True),
    # Skyfall's first wave (Tier 6): one for each third and expanded class, for a skill without an endgame unique yet.
    # Nova Explosion was planned for the Star Emperor, but it only works where players fight each other.
    Unique(61587, 'Hundredfold Lance', 1463, 170, ['RK_HUNDREDSPEAR'],
           'It only ever had one point. It makes it a hundred times.', fixed('weapon', 'STR', 'DEX', 6) + [
        ('Hundred Spear damage +40%', 'bonus2 bSkillAtk,"RK_HUNDREDSPEAR",40;'),
        ('A Hundred Spear thrown from at least 5 cells away takes 1 second off the cooldown of the ones after it, for '
         '5 seconds', on_skills(['RK_HUNDREDSPEAR'])),
    ], step='2 seconds off', event='''getmapxy(.@map$, .@x, .@y);
if (distance(.@x, .@y, @skillx, @skilly) >= 5)
	bonus_script "{ bonus2 bSkillCooldown,\\"RK_HUNDREDSPEAR\\","
		+ (-1000 - 1000 * callfunc("F_UniqueStep", 61587)) + "; }", 5, 1|8|1024, 1;'''),
    Unique(61588, 'Bulwark Cannon', 2105, 170, ['LG_CANNONSPEAR'],
           'Somebody asked for a bigger shield, and somebody else asked for a bigger gun.',
           fixed('shield', 'VIT', 'STR', 6) + [
        ('Cannon Spear damage +1% for every 3 VIT, cooldown -0.5 seconds',
         'bonus2 bSkillAtk,"LG_CANNONSPEAR",readparam(bVit)/3; bonus2 bSkillCooldown,"LG_CANNONSPEAR",-500;'),
        ('A Cannon Spear into a crowd, 3 or more monsters within 3 cells of its target, restores 3% of Max HP',
         on_skills(['LG_CANNONSPEAR'])),
    ], step='6% of Max HP', event='''if (callfunc("F_UniqueFoes", @skillx, @skilly, 3, 3, 0, .@gid) >= 3)
	percentheal 3 + 3 * callfunc("F_UniqueStep", 61588), 0;'''),
    Unique(61589, 'Crimson Orrery', 2611, 170, ['WL_CRIMSONROCK'],
           'Two little worlds go around it. They used to be bigger.', fixed('accessory', 'INT', 'DEX', 6) + [
        ('Crimson Rock cooldown -2.5 seconds', 'bonus2 bSkillCooldown,"WL_CRIMSONROCK",-2500;'),
        ('Crimson Rock sets 2 stones circling you for 10 seconds. When you kill a monster, one stone comes down '
         'on another monster within 3 cells of it as Crimson Rock Lv 5', on_skills(['WL_CRIMSONROCK'])),
    ], step='3 stones', event='@orrery = 2 + callfunc("F_UniqueStep", 61589);\n@orreryend = gettimetick(0) + 10000;',
        kill='''if (@orrery && gettimetick(0) < @orreryend) {
	if (callfunc("F_UniqueAreaCast", "WL_CRIMSONROCK", 5, .@x, .@y, 3, 1, killedgid))
		@orrery--;
}''', look=2602),
    Unique(61590, 'Skysplitter Codex', 1551, 170, ['SO_VARETYR_SPEAR'],
           'The last chapter is a scorch mark.', fixed('staff', 'INT', 'DEX', 6) + [
        ('Varetyr Spear cooldown -2.5 seconds', 'bonus2 bSkillCooldown,"SO_VARETYR_SPEAR",-2500;'),
        ('Every 2nd Varetyr Spear calls another down on the monster with the most HP left within 7 cells of its target',
         on_skills(['SO_VARETYR_SPEAR'])),
    ], step='every Varetyr Spear', event=every(61590, 2, 1, '''.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 7, 20, 0,
	.@gid, @skilltarget);
for (.@i = 0; .@i < .@n; .@i++) {
	getunitdata .@gid[.@i], .@unit;
	if (.@unit[UMOB_HP] > .@most) {
		.@most = .@unit[UMOB_HP];
		.@pick = .@gid[.@i];
	}
}
if (.@pick)
	uniquecast "SO_VARETYR_SPEAR", %s, .@pick;''' % lv('SO_VARETYR_SPEAR'))),
    Unique(61591, 'Falling Feather Quiver', 2611, 170, ['RA_CLUSTERBOMB'],
           'It drifts down so slowly that nobody thinks to move.', fixed('accessory', 'DEX', 'INT', 6) + [
        ('Cluster Bomb damage +40%', 'bonus2 bSkillAtk,"RA_CLUSTERBOMB",40;'),
        ('Every 3rd monster you kill drops a Cluster Bomb where it fell', None),
    ], step='every 2nd', kill='''if (++@feather >= 3 - callfunc("F_UniqueStep", 61591)) {
	@feather = 0;
	uniquecastpos "RA_CLUSTERBOMB", %s, .@x, .@y;
}''' % lv('RA_CLUSTERBOMB'), look=2627),
    Unique(61592, 'Rainfall Mandolin', 1905, 170, ['WM_SEVERE_RAINSTORM'],
           'It was left out in the rain, and it learned the tune.', fixed('weapon', 'DEX', 'AGI', 6) + [
        ('Severe Rainstorm damage +40%', 'bonus2 bSkillAtk,"WM_SEVERE_RAINSTORM",40;'),
        ('The rain follows you: 3.5 seconds after you call a Severe Rainstorm, Severe Rainstorm Lv 2 falls around you',
         on_skills(['WM_SEVERE_RAINSTORM'])),
    ], step='Severe Rainstorm Lv 5', event='deltimer "Uniques::OnRainfall";\naddtimer 3500, "Uniques::OnRainfall";',
        labels='''// Rainfall Mandolin: the rain falls again, where the wearer is by then.
OnRainfall:
	if (!isdead() && isequipped(61592)) {
		getmapxy(.@map$, .@x, .@y);
		uniquecastpos "WM_SEVERE_RAINSTORM", 2 + 3 * callfunc("F_UniqueStep", 61592), .@x, .@y;
	}
	end;'''),
    Unique(61593, 'Hailstorm Ribbon', 1955, 170, ['WM_SEVERE_RAINSTORM'],
           'It cracks, and the weather takes it personally.', fixed('weapon', 'DEX', 'AGI', 6) + [
        ('Severe Rainstorm damage +60%', 'bonus2 bSkillAtk,"WM_SEVERE_RAINSTORM",60;'),
        ('Severe Rainstorm ends in hail: as the rain stops, up to 4 monsters within 4 cells of where it fell freeze '
         'for 2 seconds or until they are hit, once every 6 seconds. Bosses and the Undead are immune',
         on_skills(['WM_SEVERE_RAINSTORM'])),
    ], step='up to 8 monsters', event='if (gettimetick(0) >= @hailstorm) {\n\t@hailstorm = gettimetick(0) + 6000;\n\t'
        + nested(later('hail', 'OnHail', 4000)) + '\n}',
        labels=echo("Hailstorm Ribbon: the hail comes once the rain's last hit has landed, since a hit breaks the ice.",
                    'OnHail', 61593, 'hail',
                    '{\n\t\t' + nested(nested(chill('@hailx, @haily', 4,
                    '4 + 4 * callfunc("F_UniqueStep", 61593)'))) + '\n\t}')),
    Unique(61594, 'Ninefold Rosary', 2611, 170, ['PR_MAGNUS'],
           'Say it nine times. By the seventh, something is listening.', fixed('accessory', 'INT', 'DEX', 6) + [
        ('Magnus Exorcismus damage +100%, cooldown -3 seconds',
         'bonus2 bSkillAtk,"PR_MAGNUS",100; bonus2 bSkillCooldown,"PR_MAGNUS",-3000;'),
        ('For 9 seconds after Magnus Exorcismus, Judex and Adoramus damage +30%', on_skills(['PR_MAGNUS'])),
    ], step='+45%', event='''.@up = 30 + 15 * callfunc("F_UniqueStep", 61594);
bonus_script "{ bonus2 bSkillAtk,\\"AB_JUDEX\\"," + .@up + "; bonus2 bSkillAtk,\\"AB_ADORAMUS\\"," + .@up + "; }",
	9, 1|8|1024, 1;''',
        look=2608),
    Unique(61595, 'Hundred-Fist Wraps', 1811, 170, ['SR_RAMPAGEBLASTER'],
           'Wound a hundred times around. Unwound once.', fixed('weapon', 'STR', 'AGI', 6) + [
        ('Rampage Blaster cooldown -7 seconds', 'bonus2 bSkillCooldown,"SR_RAMPAGEBLASTER",-7000;'),
        ('Each Rampage Blaster makes the next ones hit harder: damage +30% for 7 seconds, stacking up to 4 times',
         on_skills(['SR_RAMPAGEBLASTER']) + '\nbonus2 bSkillAtk,"SR_RAMPAGEBLASTER",30*@charge61595;'),
        (None, 'if (getrefine() >= 15) bonus bAspdRate,3*@charge61595;'),
    ], step='each stack also gives ASPD +3%', event='callfunc "F_UniqueCharge", 61595, 4, 7, "Hundred Fists";'),
    Unique(61596, 'Whirlwind Cleaver', 1355, 170, ['NC_AXETORNADO'],
           'You can put it down. You just have to wait for it to stop.', fixed('weapon', 'STR', 'DEX', 6) + [
        ('Axe Tornado damage +40%', 'bonus2 bSkillAtk,"NC_AXETORNADO",40;'),
        ('Axe Tornado comes around again: 1 second later, Axe Tornado Lv 2 strikes around you, wherever you are by '
         'then',
         on_skills(['NC_AXETORNADO'])),
    ], step='Axe Tornado Lv 5', event='deltimer "Uniques::OnWhirlwind";\naddtimer 1000, "Uniques::OnWhirlwind";',
        labels='''// Whirlwind Cleaver: Axe Tornado comes around again.
OnWhirlwind:
	if (!isdead() && isequipped(61596))
		uniquecast "NC_AXETORNADO", 2 + 3 * callfunc("F_UniqueStep", 61596), getcharid(3);
	end;'''),
    Unique(61597, 'Puffball Satchel', 2611, 170, ['GN_SPORE_EXPLOSION'],
           'Do not squeeze. It has been waiting for somebody to squeeze.', fixed('accessory', 'STR', 'INT', 6) + [
        ('Spore Explosion damage +30%, cooldown -2 seconds',
         'bonus2 bSkillAtk,"GN_SPORE_EXPLOSION",30; bonus2 bSkillCooldown,"GN_SPORE_EXPLOSION",-2000;'),
        ('Spore Explosion grows Thorn Trap Lv 5 under its target, once every 6 seconds',
         on_skills(['GN_SPORE_EXPLOSION'])),
    ], step='once every 3 seconds', event=ground(61597, 'puffball', 6, 3,
                                                 'uniquecastpos "GN_THORNS_TRAP", 5, @skillx, @skilly;'), look=2627),
    Unique(61598, 'Riposte Katar', 1250, 170, ['GC_COUNTERSLASH'],
           'It never goes first. It never has to.', fixed('weapon', 'STR', 'AGI', 6) + [
        ('Counter Slash damage +40%', 'bonus2 bSkillAtk,"GC_COUNTERSLASH",40;'),
        ('When you\'re hit, a 20% chance to answer with Counter Slash, without blocking first',
         'autobonus2 "{}",200,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
        (None, 'if (getrefine() >= 15) autobonus2 "{}",100,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], step='30% chance', event='uniquecast "GC_COUNTERSLASH", %s, getcharid(3);' % lv('GC_COUNTERSLASH')),
    Unique(61599, 'Gossamer Hook', 1219, 170, ['SC_AUTOSHADOWSPELL'],
           'Too thin to see, and it has caught better than you.', fixed('weapon', 'STR', 'INT', 6) + [
        ('While Auto Shadow Spell is up, your normal attacks have another 15% chance to cast its spell on the target',
         'autobonus "{}",150,1,BF_WEAPON|BF_NORMAL,EVENT;'),
        (None, 'if (getrefine() >= 15) autobonus "{}",100,1,BF_WEAPON|BF_NORMAL,EVENT;'),
    ], step='25% chance', event='''.@spell = getstatus(SC__AUTOSHADOWSPELL, 1);
if (.@spell)
	uniquecast .@spell, getstatus(SC__AUTOSHADOWSPELL, 2);'''),
    Unique(61600, 'Crossed Moons', 2611, 170, ['KO_JYUMONJIKIRI'],
           'Two of them, on one chain. They only line up once in a while.', fixed('accessory', 'STR', 'AGI', 6) + [
        ('Cross Slash damage +60%, cooldown -1.5 seconds',
         'bonus2 bSkillAtk,"KO_JYUMONJIKIRI",60; bonus2 bSkillCooldown,"KO_JYUMONJIKIRI",-1500;'),
        ("Cross Slash's mark spreads to up to 2 more monsters within 3 cells of its target. A marked monster takes "
         'twice the hits from your next Cross Slash', on_skills(['KO_JYUMONJIKIRI'])),
    ], step='up to 4 more', event='''.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 3,
	2 + 2 * callfunc("F_UniqueStep", 61600), 0, .@gid, @skilltarget);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_JYUMONJIKIRI, 3000, 10, 10000, SCSTART_NOAVOID, .@gid[.@i];'''),
    Unique(61601, 'Scattered Petals', 13302, 170, ['KO_HUUMARANKA'],
           'They never land where they were thrown.', fixed('weapon', 'STR', 'DEX', 6) + [
        ('Swirling Petal damage +20%, cooldown -1 second',
         'bonus2 bSkillAtk,"KO_HUUMARANKA",20; bonus2 bSkillCooldown,"KO_HUUMARANKA",-1000;'),
        ('Swirling Petal drifts on: Swirling Petal Lv 3 opens on a monster 4 to 7 cells from its target',
         on_skills(['KO_HUUMARANKA'])),
    ], step='Swirling Petal Lv 7', event='''.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 7, 20, 0, .@gid,
	@skilltarget);
for (.@i = 0; .@i < .@n; .@i++) {
	getunitdata .@gid[.@i], .@unit;
	if (distance(@skillx, @skilly, .@unit[UMOB_X], .@unit[UMOB_Y]) >= 4) {
		uniquecast "KO_HUUMARANKA", 3 + 4 * callfunc("F_UniqueStep", 61601), .@gid[.@i];
		break;
	}
}'''),
    Unique(61602, 'Returning Barrels', 13157, 170, ['RL_R_TRIP'],
           'Everything it sends away comes back angrier.', fixed('weapon', 'DEX', 'AGI', 6) + [
        ('Round Trip damage +40%', 'bonus2 bSkillAtk,"RL_R_TRIP",40;'),
        ('Half a second after Round Trip, up to 8 monsters within 7 cells are pulled back to you. Bosses hold their '
         'ground', on_skills(['RL_R_TRIP'])),
    ], step='up to 12 monsters', event='deltimer "Uniques::OnBarrels";\naddtimer 500, "Uniques::OnBarrels";',
        labels='''// Returning Barrels: what Round Trip pushed away comes back.
OnBarrels:
	if (!isdead() && isequipped(61602)) {
		getmapxy(.@map$, .@x, .@y);
		callfunc "F_UniquePull", .@x, .@y, 7, 8 + 4 * callfunc("F_UniqueStep", 61602), .@x, .@y;
	}
	end;'''),
    Unique(61603, 'Supernova Almanac', 1551, 170, ['SJ_SOLARBURST'],
           'Every star in it has a date. Some of the dates have passed.', fixed('weapon', 'LUK', 'STR', 6) + [
        ('Each Solar Burst swells the next: damage +15% for 8 seconds, stacking up to 3 times. The one after that goes '
         'supernova: it bursts twice, and the count starts over',
         on_skills(['SJ_SOLARBURST']) + '\nbonus2 bSkillAtk,"SJ_SOLARBURST",15*@charge61603;'),
    ], step='it bursts three times', event='''if (@charge61603 < 3)
	callfunc "F_UniqueCharge", 61603, 3, 8, "Supernova";
else {
	.@bursts = 1 + callfunc("F_UniqueStep", 61603);
	for (.@i = 0; .@i < .@bursts; .@i++)
		uniquecast "SJ_SOLARBURST", %s, getcharid(3);
	@charge61603 = 0;
	recalculatestat;
}''' % lv('SJ_SOLARBURST')),
    Unique(61604, 'Lantern of the Unsent', 2611, 170, ['SP_SWHOO'],
           'Letters that were never mailed burn with a very steady light.', fixed('accessory', 'INT', 'DEX', 6) + [
        ('Eswhoo damage +30%, cooldown -1 second',
         'bonus2 bSkillAtk,"SP_SWHOO",30; bonus2 bSkillCooldown,"SP_SWHOO",-1000;'),
        ('Eswhoo readies the next one for 5 seconds, as Espa does', on_skills(['SP_SWHOO'])),
    ], step='every 3rd also strikes its target again for no souls',
        event='''if (callfunc("F_UniqueStep", 61604) && ++@unsent >= 3) {
	@unsent = 0;
	uniquecast "SP_SWHOO", %s, @skilltarget;
}
// after the free one, which uses it up
sc_start SC_USE_SKILL_SP_SPA, 5000, 1;''' % lv('SP_SWHOO')),
    # A Super Novice can't learn Bowling Bash, so this lends it.
    Unique(61605, 'Jack-of-All Charm', 2628, 170, JACK,
           'Master of none, and none of them saw it coming.', fixed('accessory', 'STR', 'AGI', 6) + [
        ('Back Stab, Mammonite and Holy Cross each make the other two 20% stronger for 6 seconds',
         '\n'.join('autobonus3 "{ %s }",1000,6000,"%s",EVENT:%d;' % (' '.join(
             'bonus2 bSkillAtk,\\"%s\\",20;' % other for other in JACK if other != skill), skill, i)
             for i, skill in enumerate(JACK))),
        ('Use all three within 6 seconds and Bowling Bash Lv 10 follows on the last one\'s target', None),
    ], step='twice', event='''.@now = gettimetick(0);
@jack[getarg(1)] = .@now + 6000;
if (@jack[0] > .@now && @jack[1] > .@now && @jack[2] > .@now) {
	deletearray @jack;
	.@casts = 1 + callfunc("F_UniqueStep", 61605);
	for (.@i = 0; .@i < .@casts; .@i++)
		uniquecast "KN_BOWLINGBASH", 10, @skilltarget;
}'''),
    Unique(61606, 'Comet-Tail Collar', 2611, 170, ['SU_CN_METEOR'],
           'The bell on it rings before you hear it.', fixed('accessory', 'INT', 'DEX', 6) + [
        ('Catnip Meteor damage +160%, cooldown -3 seconds',
         'bonus2 bSkillAtk,"SU_CN_METEOR",160; bonus2 bSkillCooldown,"SU_CN_METEOR",-3000;'),
        ('Catnip Meteor ends with a big one: 3 seconds later, Comet Lv 2 lands where you called it, once every 10 '
         'seconds', on_skills(['SU_CN_METEOR'])),
    ], step='Comet Lv 5', event='if (gettimetick(0) >= @comettail) {\n\t@comettail = gettimetick(0) + 10000;\n\t'
        + nested(later('comet', 'OnComet', 3000)) + '\n}',
        labels=echo('Comet-Tail Collar: the last one.', 'OnComet', 61606, 'comet',
                    'uniquecastpos "WL_COMET", 2 + 3 * callfunc("F_UniqueStep", 61606), @cometx, @comety;')),
    # Skyfall's bosses carry their own (npc/custom/act5.txt).
    Unique(61607, "The Guest's Shoulder", 2503, 170, [], 'He lent it to be polite. He never asked for it back.', [
        ('All stats +11, ATK +11%, MATK +11%', 'bonus bAllStats,11; bonus bAtkRate,11; bonus bMatkRate,11;'),
        ('Immune to Freeze', 'bonus2 bResEff,Eff_Freeze,10000;'),
        ("When you're hit, a 10% chance to freeze up to 3 monsters within 3 cells for 2 seconds or until they are hit. "
         'Bosses and the Undead are immune', 'autobonus2 "{}",100,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], step='up to 6 monsters', event='getmapxy(.@map$, .@x, .@y);\n'
        + chill('.@x, .@y', 3, '3 + 3 * callfunc("F_UniqueStep", 61607)'), exclusive=True),
    Unique(61608, 'Borrowed Aegis', 2115, 170, [],
           'It has held a spear, a ring, a hammer and a cloak. None of them stayed.', [
        ('All stats +11, ATK +11%, MATK +11%', 'bonus bAllStats,11; bonus bAtkRate,11; bonus bMatkRate,11;'),
        ('Your attack skills have an 8% chance to lend you one of four arms for 10 seconds: the spear (ATK and MATK '
         '+12%), the ring (critical and magic damage +12%), the hammer (ASPD +12%, after-cast delay -12%) or the cloak '
         '(damage taken from monsters -12%)', 'autobonus "{}",80,1,BF_WEAPON|BF_MAGIC|BF_SKILL,EVENT;'),
    ], step='15 seconds', event='''setarray .@arm$, "bonus bAtkRate,12; bonus bMatkRate,12;",
	"bonus bCritAtkRate,12; bonus2 bMagicAddRace,RC_All,12;", "bonus bAspdRate,12; bonus bDelayrate,-12;",
	"bonus2 bSubRace,RC_All,12;";
setarray .@name$, "The spear!", "The ring!", "The hammer!", "The cloak!";
.@i = rand(4);
bonus_script "{ " + .@arm$[.@i] + " }", 10 + 5 * callfunc("F_UniqueStep", 61608), 1|8|1024, 1;
showscript .@name$[.@i], getcharid(3), SELF;''', exclusive=True),
    Unique(61609, 'The Empty Crown', 2235, 170, [], 'It fits. That should worry you.', [
        ('All stats +11, ATK +11%, MATK +11%', 'bonus bAllStats,11; bonus bAtkRate,11; bonus bMatkRate,11;'),
        ("When you're hit, an 8% chance to bring up to 5 monsters within 3 cells to their knees, stunned for 2 seconds. "
         'Bosses are immune', 'autobonus2 "{}",80,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], step='3 seconds', event='''getmapxy(.@map$, .@x, .@y);
.@ms = 2000 + 1000 * callfunc("F_UniqueStep", 61609);
.@n = callfunc("F_UniqueFoes", .@x, .@y, 3, 5, 0, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_STUN, .@ms, 0, 10000, SCSTART_NORATEDEF | SCSTART_NOTICKDEF, .@gid[.@i];''', exclusive=True),
    # The Sky Fortress's golem walks in fire and lightning, and the god of the Temple took everything he had from others
    # (npc/custom/relics.txt).
    Unique(61610, 'Stormcoal Sabatons', 2401, 170, [], 'Four sets of footprints, all his, all still smoking.', [
        ('All stats +11, ATK +11%, MATK +11%', 'bonus bAllStats,11; bonus bAtkRate,11; bonus bMatkRate,11;'),
        ('Every 15 kills, you walk in fire and lightning for 8 seconds: Bomb Lv 5 and Thunderstorm Lv 10 take turns '
         'striking where you stand, once a second', None),
        ('Movement speed +10%', 'bonus bSpeedRate,10;'),
    ], step='12 seconds', kill='''if (++@stormkills >= 15) {
	@stormkills = 0;
	@stormsteps = 8 + 4 * callfunc("F_UniqueStep", 61610);
	deltimer "Uniques::OnStormcoal";
	addtimer 100, "Uniques::OnStormcoal";
}''',
        labels='''// Stormcoal Sabatons: once a second, fire and lightning in turn where the wearer stands.
OnStormcoal:
	if (!isequipped(61610) || isdead())
		end;
	getmapxy(.@map$, .@x, .@y);
	if (@stormsteps & 1)
		uniquecastpos "MG_THUNDERSTORM", 10, .@x, .@y;
	else
		uniquecastpos "AM_DEMONSTRATION", 5, .@x, .@y;
	if (--@stormsteps)
		addtimer 1000, "Uniques::OnStormcoal";
	end;''', exclusive=True, look=2405),
    Unique(61611, 'Mantle of the Unnamed', 2501, 170, [], 'It was made for a god. It is still waiting for one.', [
        ('All stats +11, ATK +11%, MATK +11%', 'bonus bAllStats,11; bonus bAtkRate,11; bonus bMatkRate,11;'),
        ('When you kill a monster, the nearest other one within 7 cells loses 25% of its max HP, but this can\'t '
         "kill it. Bosses and monsters that can't move are immune", None),
    ], step='35%', kill='''.@near = callfunc("F_UniqueNearest", .@x, .@y, 7, 1, killedgid);
if (.@near) {
	getunitdata .@near, .@foe;
	.@hp = .@foe[UMOB_HP] - .@foe[UMOB_MAXHP] / 100 * (25 + 10 * callfunc("F_UniqueStep", 61611));
	setunitdata .@near, UMOB_HP, max(1, .@hp);
}''', exclusive=True, look=2505),
    # Skyfall's second wave (Tier 6), from the Forge's monsters: one more for each third and expanded class. Two were
    # planned for other skills: Improvised Song only takes songs away, and the Book of Creating Star only works where
    # players fight each other.
    Unique(61631, 'Twice-Breathed Spear', 1410, 185, ['RK_DRAGONBREATH', 'RK_DRAGONBREATH_WATER'],
           'One end for the dragon that liked fire. One for the dragon that did not.', fixed('weapon', 'STR', 'VIT', 6) + [
        ('Dragon Breath and Dragon Breath - Water damage +60%',
         'bonus2 bSkillAtk,"RK_DRAGONBREATH",60; bonus2 bSkillAtk,"RK_DRAGONBREATH_WATER",60;'),
        ('Each breath draws the other in: using one makes the other 50% stronger for 4 seconds',
         'autobonus3 "{}",1000,1,"RK_DRAGONBREATH",EVENT:1;\nautobonus3 "{}",1000,1,"RK_DRAGONBREATH_WATER",EVENT:2;'),
    ], step='75% stronger', event='''.@skill$ = getarg(1) == 1 ? "RK_DRAGONBREATH_WATER" : "RK_DRAGONBREATH";
bonus_script "{ bonus2 bSkillAtk,\\"" + .@skill$ + "\\"," + (50 + 25 * callfunc("F_UniqueStep", 61631)) + "; }",
	4, 1|8|1024, 1;'''),
    Unique(61632, 'Faultline Shield', 2105, 185, ['LG_EARTHDRIVE'],
           'The crack goes all the way through. Then it keeps going.', fixed('shield', 'VIT', 'STR', 6) + [
        ('Earth Drive damage +120%, cooldown -1 second',
         'bonus2 bSkillAtk,"LG_EARTHDRIVE",120; bonus2 bSkillCooldown,"LG_EARTHDRIVE",-1000;'),
        ('After Earth Drive, the next physical hit you take within 8 seconds does nothing', on_skills(['LG_EARTHDRIVE'])),
    ], step='the next 2 hits',
        # A Kyrie Eleison that no hit is strong enough to break, only their number. At Lv 10, it replaces a priest's.
        event='''sc_start4 SC_KYRIE, 8000, 10, 1000000000, 1 + callfunc("F_UniqueStep", 61632), 0, 10000,
	SCSTART_NOAVOID | SCSTART_LOADED;'''),
    Unique(61633, 'Wandering Comet', 2403, 185, ['WL_COMET'],
           'It has somewhere to be, and it is not waiting for you to finish.', fixed('shoes', 'INT', 'DEX', 6) + [
        ('You can walk while casting (Free Cast Lv 5)', 'skill "SA_FREECAST",5;'),
        ('Comet damage +180%, cooldown -12 seconds',
         'bonus2 bSkillAtk,"WL_COMET",180; bonus2 bSkillCooldown,"WL_COMET",-12000;'),
        (None, 'if (getrefine() >= 15) skill "SA_FREECAST",10;'),
    ], step='Free Cast Lv 10'),
    Unique(61634, 'Crossroad Grimoire', 1550, 185, ['SO_FIREWALK', 'SO_ELECTRICWALK'],
           'Two roads, and it took both.', fixed('staff', 'INT', 'DEX', 6) + [
        ('Fire Walk and Electric Walk damage +180%',
         'bonus2 bSkillAtk,"SO_FIREWALK",180; bonus2 bSkillAtk,"SO_ELECTRICWALK",180;'),
        ("Fire Walk and Electric Walk each leave the other's trail too", 'bonus bSplitTrail,1;'),
        (None, 'if (getrefine() >= 15) { bonus2 bMagicAtkEle,Ele_Fire,15; bonus2 bMagicAtkEle,Ele_Wind,15; }'),
    ], step='Fire and Wind magic damage +15%'),
    Unique(61635, 'Twice-Set Snare', 2611, 185, ['RA_FIRINGTRAP', 'RA_ICEBOUNDTRAP'],
           'Fool me once.', fixed('accessory', 'DEX', 'INT', 6) + [
        ('Firing Trap and Icebound Trap damage +180%',
         'bonus2 bSkillAtk,"RA_FIRINGTRAP",180; bonus2 bSkillAtk,"RA_ICEBOUNDTRAP",180;'),
        ('After your Firing Trap or Icebound Trap goes off, it stays armed for 3 seconds and can go off again',
         'bonus bTrapEncore,1;'),
        (None, 'if (getrefine() >= 15) bonus bTrapEncore,1;'),
    ], step='can go off two more times', look=2627),
    Unique(61636, 'Hushed Strings', 1907, 185, ['WM_METALICSOUND'],
           'Everybody who heard it says they only closed their eyes for a moment.', fixed('weapon', 'INT', 'DEX', 6) + [
        ('Metallic Sound damage +180%, cooldown -2 seconds',
         'bonus2 bSkillAtk,"WM_METALICSOUND",180; bonus2 bSkillCooldown,"WM_METALICSOUND",-2000;'),
        ('Metallic Sound sings up to 2 other monsters within 3 cells of its target to sleep, for 4 seconds or until they '
         'are hit. Bosses are immune', on_skills(['WM_METALICSOUND'])),
    ], step='up to 4 others', event='''.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 3,
	2 + 2 * callfunc("F_UniqueStep", 61636), 0, .@gid, @skilltarget);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_SLEEP, 4000, 0, 10000, SCSTART_NORATEDEF | SCSTART_NOTICKDEF, .@gid[.@i];'''),
    Unique(61637, 'Two-Tune Whip', 1957, 185, ['WM_METALICSOUND'],
           'It knows a high one and a low one, and never the same one twice.', fixed('weapon', 'INT', 'DEX', 6) + [
        ('Metallic Sound damage +180%, cooldown -2 seconds',
         'bonus2 bSkillAtk,"WM_METALICSOUND",180; bonus2 bSkillCooldown,"WM_METALICSOUND",-2000;'),
        ('Metallic Sound takes turns between two tunes. The high one also strikes up to 2 more monsters within 3 cells '
         'of its target, and the low one restores 4% of Max SP', on_skills(['WM_METALICSOUND'])),
    ], step='4 more monsters, 8% of Max SP', event=step(61637) + '''@twotune = !@twotune;
if (@twotune)
	%s
else
	percentheal 0, 4 + 4 * .@up;''' % nested(area('WM_METALICSOUND', lv('WM_METALICSOUND'), 3, '2 + 2 * .@up'))),
    Unique(61638, 'Burning Mercy', 1601, 185, ['AB_CHEAL', 'AB_JUDEX'],
           'It is the same light. It depends on where you stand.', fixed('staff', 'INT', 'DEX', 6) + [
        ('Coluceo Heal cast time -50%', 'bonus2 bCastrate,"AB_CHEAL",-50;'),
        ('Coluceo Heal also calls Judex Lv 5 down on up to 4 monsters within 7 cells of you, once every 4 seconds',
         on_skills(['AB_CHEAL'])),
    ], step='Judex Lv 10', event=ground(61638, 'burningmercy', 4, 4, '''getmapxy(.@map$, .@x, .@y);
callfunc "F_UniqueAreaCast", "AB_JUDEX", 5 + 5 * .@up, .@x, .@y, 7, 4, 0;''')),
    Unique(61639, 'Hungry Tiger Claw', 1806, 185, ['SR_TIGERCANNON'],
           'It eats first. Then it lets you have some.', fixed('weapon', 'STR', 'VIT', 6) + [
        ('Tiger Cannon damage +60%', 'bonus2 bSkillAtk,"SR_TIGERCANNON",60;'),
        ('Tiger Cannon restores 2% of Max HP for each monster it strikes, up to 10%', on_skills(['SR_TIGERCANNON'])),
    ], step='3% for each, up to 15%', event=step(61639) + '''getmapxy(.@map$, .@x, .@y);
.@n = callfunc("F_UniqueFoes", .@x, .@y, %s >= 6 ? 3 : 2, 5, 0, .@gid, @skilltarget);
if (getunittype(@skilltarget) == BL_MOB)
	.@n++;	// the first one, which may be dead already
percentheal min(5, .@n + 0) * (2 + .@up), 0;''' % lv('SR_TIGERCANNON')),
    Unique(61640, 'Frostbitten Piston', 1516, 185, ['NC_COLDSLOWER'],
           'It has been frozen so long that it thinks that is how pistons are.', fixed('weapon', 'STR', 'DEX', 6) + [
        ('Cold Slower damage +150%', 'bonus2 bSkillAtk,"NC_COLDSLOWER",150;'),
        ('For 5 seconds after Cold Slower, each monster you kill freezes up to 2 others within 3 cells of it, for 2 '
         'seconds or until they are hit. Bosses and the Undead are immune', on_skills(['NC_COLDSLOWER'])),
    ], step='up to 4 others', event='@piston = gettimetick(0) + 5000;', kill='''if (gettimetick(0) < @piston) {
	%s
}''' % nested(chill('.@x, .@y', 3, '2 + 2 * callfunc("F_UniqueStep", 61640)'))),
    Unique(61641, "Gardener's Gate", 2505, 185, ['GN_WALLOFTHORN'],
           'Mind the roses.', fixed('garment', 'STR', 'INT', 6) + [
        ('Wall of Thorns cast time -50%', 'bonus2 bCastrate,"GN_WALLOFTHORN",-50;'),
        ('Wall of Thorns shuts monsters in: up to 8 within 4 cells are pulled to its middle, and Crazy Weed Lv 5 grows '
         'there, once every 8 seconds. Bosses hold their ground', on_skills(['GN_WALLOFTHORN'])),
    ], step='Crazy Weed Lv 10', event=ground(61641, 'gardengate', 8, 8,
        '''callfunc "F_UniquePull", @skillx, @skilly, 4, 8, @skillx, @skilly;
uniquecastpos "GN_CRAZYWEED", 5 + 5 * .@up, @skillx, @skilly;''')),
    Unique(61642, 'Restless Claw', 1252, 185, ['GC_DARKCROW'],
           'The mark is not on them. The mark is on whoever is next.', fixed('weapon', 'STR', 'AGI', 6) + [
        ('Dark Claw cooldown -25 seconds', 'bonus2 bSkillCooldown,"GC_DARKCROW",-25000;'),
        ("When you kill a monster with your Dark Claw's mark, the mark leaps to the nearest other one within 7 cells of "
         'it, for the time it had left', on_skills(['GC_DARKCROW'])),
    ], step='the time it had left plus 3 seconds',
        event='@clawgid = @skilltarget;\n@clawend = gettimetick(0) + 20000;',
        kill='''.@left = @clawend - gettimetick(0);
if (killedgid == @clawgid && .@left > 0) {
	@clawgid = callfunc("F_UniqueNearest", .@x, .@y, 7, 0, killedgid);
	if (@clawgid) {
		.@left += 3000 * callfunc("F_UniqueStep", 61642);
		@clawend = gettimetick(0) + .@left;
		sc_start SC_DARKCROW, .@left, %s, 10000, SCSTART_NOAVOID, @clawgid;
	}
}''' % lv('GC_DARKCROW')),
    Unique(61643, 'Quarrelsome Brush', 2611, 185, ['SC_CHAOSPANIC'],
           'Paint a line down the middle of anything, and see how long the peace lasts.',
           fixed('accessory', 'STR', 'INT', 6) + [
        ('Chaos Panic cast time -50%, and half its after-cast delay',
         'bonus2 bCastrate,"SC_CHAOSPANIC",-50; bonus2 bSkillDelay,"SC_CHAOSPANIC",-1000;'),
        ('Up to 8 monsters within 6 cells of where you paint Chaos Panic turn on each other for 5 seconds. Bosses keep '
         'their heads', on_skills(['SC_CHAOSPANIC'])),
    ], step='for 9 seconds', event='''if (getarraysize(@quarrel))
	callfunc "F_UniqueTruce";
.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 6, 8, 1, .@gid);
if (.@n < 2)
	break;
for (.@i = 0; .@i < .@n; .@i++) {
	setunitdata .@gid[.@i], UMOB_SIDE, 101 + .@i;
	@quarrel[.@i] = .@gid[.@i];
}
for (.@i = 0; .@i < .@n; .@i++)
	unitattack .@gid[.@i], .@gid[(.@i + 1) % .@n];
deltimer "Uniques::OnTruce";
addtimer 5000 + 4000 * callfunc("F_UniqueStep", 61643), "Uniques::OnTruce";''',
        labels='''// Quarrelsome Brush: the monsters it set on each other remember whose side they're on.
OnPCLogoutEvent:
OnTruce:
	callfunc "F_UniqueTruce";
	end;''', look=2602),
    Unique(61644, 'Moneyed Hand', 2611, 185, ['KO_MUCHANAGE'],
           'Easy come. Easy go. Easy come.', fixed('accessory', 'DEX', 'LUK', 6) + [
        ('Rapid Throw damage +180%, cooldown -5 seconds',
         'bonus2 bSkillAtk,"KO_MUCHANAGE",180; bonus2 bSkillCooldown,"KO_MUCHANAGE",-5000;'),
        ('Rapid Throw lands two more times for free, and gives back 10% of its zeny for each monster where it lands, up '
         'to 50%', on_skills(['KO_MUCHANAGE'])),
    ], step='20% for each, up to 80%', event=step(61644) + '''.@lv = @skilllevel;	// what the throw cost
.@n = callfunc("F_UniqueFoes", @skillx, @skilly, .@lv >= 10 ? 2 : 1, 5, 0, .@gid);
if (.@n)
	Zeny += .@lv * 10000 * min(50 + 30 * .@up, .@n * (10 + 10 * .@up)) / 100;
for (.@i = 0; .@i < 2; .@i++)
	uniquecastpos "KO_MUCHANAGE", .@lv, @skillx, @skilly;''', look=2604),
    Unique(61645, 'Pincushion Fan', 13302, 185, ['KO_HAPPOKUNAI', 'KO_BAKURETSU'],
           'Folded, it is a fan. Open, it is an apology.', fixed('weapon', 'STR', 'DEX', 6) + [
        ('Kunai Splash damage +180%', 'bonus2 bSkillAtk,"KO_HAPPOKUNAI",180;'),
        ('Kunai Splash leaves kunai in the monsters it hits for 10 seconds. Your next Kunai Explosion also sets off '
         'Kunai Explosion Lv 5 on up to 3 of them',
         'autobonus3 "{}",1000,1,"KO_HAPPOKUNAI",EVENT:1;\nautobonus3 "{}",1000,1,"KO_BAKURETSU",EVENT:2;'),
    ], step='up to 5 of them', event='''if (getarg(1) == 1) {
	getmapxy(.@map$, .@x, .@y);
	deletearray @pins;
	@pinned = callfunc("F_UniqueFoes", .@x, .@y, %s >= 5 ? 5 : 4, 20, 0, @pins);
	@pinend = gettimetick(0) + 10000;
} else if (gettimetick(0) < @pinend) {
	@pinend = 0;
	.@most = 3 + 2 * callfunc("F_UniqueStep", 61645);
	for (.@i = 0; .@i < @pinned && .@most; .@i++) {
		.@gid = @pins[.@i];
		if (.@gid != @skilltarget && unitexists(.@gid)) {
			uniquecast "KO_BAKURETSU", 5, .@gid;
			.@most--;
		}
	}
}''' % lv('KO_HAPPOKUNAI')),
    Unique(61646, 'Quiet Word', 13154, 185, ['RL_BANISHING_BUSTER'],
           'It only ever needed the one.', fixed('weapon', 'DEX', 'AGI', 6) + [
        ('Banishing Buster damage +80%', 'bonus2 bSkillAtk,"RL_BANISHING_BUSTER",80;'),
        ("Banishing Buster's target can't use skills for 5 seconds, or 2 seconds if it's a boss",
         on_skills(['RL_BANISHING_BUSTER'])),
    ], step='8 seconds, or 3 for a boss', event=step(61646) + '''getunitdata @skilltarget, .@unit;
sc_start SC_SILENCE, .@unit[UMOB_MODE] & MD_STATUSIMMUNE ? 2000 + 1000 * .@up : 5000 + 3000 * .@up, 1, 10000,
	SCSTART_NOAVOID | SCSTART_NOTICKDEF | SCSTART_NORATEDEF, @skilltarget;'''),
    Unique(61647, "New Moon's Ledger", 1550, 185, ['SJ_NEWMOONKICK', 'SJ_FULLMOONKICK'],
           'What the dark borrows, it pays back with interest.', fixed('weapon', 'LUK', 'STR', 6) + [
        ('New Moon Kick damage +100%', 'bonus2 bSkillAtk,"SJ_NEWMOONKICK",100;'),
        ('Each New Moon Kick makes your Full Moon Kicks 40% stronger for 5 seconds', on_skills(['SJ_NEWMOONKICK'])),
    ], step='60% stronger', event='''bonus_script "{ bonus2 bSkillAtk,\\"SJ_FULLMOONKICK\\","
	+ (40 + 20 * callfunc("F_UniqueStep", 61647)) + "; }", 5, 1|8|1024, 1;'''),
    Unique(61648, 'Last Candle', 2220, 185, ['SP_SHA'],
           'When it goes out, it takes the room with it.', fixed('head', 'INT', 'DEX', 6) + [
        ('Esha damage +180%, Eswhoo damage +20%',
         'bonus2 bSkillAtk,"SP_SHA",180; bonus2 bSkillAtk,"SP_SWHOO",20;'),
        ('Esha burns every soul you have left, and casts Eswhoo Lv 5 for each, up to 3 times', on_skills(['SP_SHA'])),
    ], step='Eswhoo Lv 10', event='''.@souls = getstatus(SC_SOULENERGY, 1);
// Without Soul Collect, the end of the status takes only one soul.
for (.@i = 0; .@i < .@souls; .@i++)
	sc_end SC_SOULENERGY;
for (.@i = 0; .@i < min(3, .@souls + 0); .@i++)
	uniquecast "SP_SWHOO", 5 + 5 * callfunc("F_UniqueStep", 61648), @skilltarget;'''),
    Unique(61649, 'Honest Stick', 1601, 185, ['HW_MAGICCRASHER'],
           "It's a stick. It has never claimed to be anything else.", fixed('staff', 'INT', 'STR', 6) + [
        ('Stave Crasher damage +180%', 'bonus2 bSkillAtk,"HW_MAGICCRASHER",180;'),
        # Not Storm Gust, which would blow the monsters away from the stick.
        ('Every 3rd Stave Crasher brings a spell down on its target: Meteor Storm Lv 5 and Lord of Vermilion Lv 5 take '
         'turns', on_skills(['HW_MAGICCRASHER'])),
    ], step='both at Lv 10', event='''if (++@honest >= 3) {
	@honest = 0;
	@honestspell = !@honestspell;
	uniquecastpos @honestspell ? "WZ_METEOR" : "WZ_VERMILION", 5 + 5 * callfunc("F_UniqueStep", 61649), @skillx,
		@skilly;
}''', jobs='supernovice'),
    Unique(61650, "Picky Eater's Fork", 1685, 185, ['SU_SV_STEMSPEAR'],
           'It sends back anything that is not exactly right.', fixed('staff', 'INT', 'DEX', 6) + [
        ('Silvervine Stem Spear damage +180%', 'bonus2 bSkillAtk,"SU_SV_STEMSPEAR",180;'),
        ('Silvervine Stem Spear is followed by another in the element its target likes least, once every 2 seconds',
         on_skills(['SU_SV_STEMSPEAR'])),
    ], step='once every second',
        # The skill's level is its element: earth, fire, water, wind, ghost. By the target's: neutral, water, earth, fire,
        # wind, poison, holy, dark, ghost, undead.
        event=ground(61650, 'fork', 2, 1, '''getunitdata @skilltarget, .@unit;
setarray .@worst, 2, 4, 2, 3, 1, 2, 2, 2, 5, 2;
uniquecast "SU_SV_STEMSPEAR", .@worst[max(0, .@unit[UMOB_ELETYPE] + 0)], @skilltarget;''')),
    # The Forge's bosses carry their own (npc/custom/unlit_forge.txt, npc/custom/forges_heart.txt).
    Unique(61651, 'The Missing Part', 2403, 185, [], "Nobody at the Forge could say what it was for. It's for walking away.", [
        ('All stats +11, ATK +11%, MATK +11%', 'bonus bAllStats,11; bonus bAtkRate,11; bonus bMatkRate,11;'),
        ('Your attacks have a 10% chance to knock a part off a monster for 5 seconds. First its blade (ATK -25%), then '
         'its plate (DEF -15%, VIT -40%), then its lungs (it walks half as fast), and around again',
         'autobonus "{}",100,1,BF_WEAPON|BF_MAGIC,EVENT;'),
        ('Movement speed +10%', 'bonus bSpeedRate,10;'),
    ], step='for 8 seconds', event='''if (getunittype(@hittarget) != BL_MOB)
	break;
.@ms = 5000 + 3000 * callfunc("F_UniqueStep", 61651);
setarray .@what$, "Off comes the blade!", "Off comes the plate!", "Off come the lungs!";
switch (@missingpart) {
case 0:
	sc_start SC_STRIPWEAPON, .@ms, 1, 10000, SCSTART_NOAVOID, @hittarget;
	break;
case 1:
	sc_start SC_STRIPSHIELD, .@ms, 1, 10000, SCSTART_NOAVOID, @hittarget;
	sc_start SC_STRIPARMOR, .@ms, 1, 10000, SCSTART_NOAVOID, @hittarget;
	break;
case 2:
	sc_start SC_SLOWDOWN, .@ms, 100, 10000, SCSTART_NOAVOID, @hittarget;
	break;
}
showscript .@what$[@missingpart], @hittarget, AREA;
@missingpart = (@missingpart + 1) % 3;''', exclusive=True, look=2405),
    Unique(61652, 'Seat of Five', 2503, 185, [], 'There is a place on it for each of them, and one of those is yours.', [
        ('All stats +11, ATK +11%, MATK +11%', 'bonus bAllStats,11; bonus bAtkRate,11; bonus bMatkRate,11;'),
        ('Use five different skills within 12 seconds, and your next one has no cast time, SP cost or after-cast delay',
         'autobonus3 "{}",1000,1,0,EVENT;'),
        (None, 'if (@seatready) { bonus bVariableCastrate,-100; bonus bFixedCastrate,-100; bonus bDelayrate,-100; '
               'bonus bUseSPrate,-100; }'),
    ], step='your next two', event='''if (@seatready) {
	if (--@seatready == 0)
		recalculatestat;
	break;
}
.@now = gettimetick(0);
.@at = inarray(@seatskill, @skillused);
if (.@at < 0)
	.@at = getarraysize(@seatskill);
@seatskill[.@at] = @skillused;
@seattime[.@at] = .@now + 12000;
for (.@i = 0; .@i < getarraysize(@seatskill); .@i++)
	.@fresh += @seattime[.@i] > .@now;
if (.@fresh >= 5) {
	deletearray @seatskill;
	deletearray @seattime;
	@seatready = 1 + callfunc("F_UniqueStep", 61652);
	specialeffect2 EF_BLESSING;
	showscript "All five!", getcharid(3), SELF;
	recalculatestat;
}''', exclusive=True),
    Unique(61653, 'The Order Refused', 2220, 185, [], "He was told to kneel. It's the only part of the story they agree on.", [
        ('All stats +11, ATK +11%, MATK +11%', 'bonus bAllStats,11; bonus bAtkRate,11; bonus bMatkRate,11;'),
        ("Once every 30 seconds, a stun, freeze, stone curse, root or sleep on you fails, and whoever tried it is stunned "
         "for 2 seconds. Bosses can't be stunned this way", 'bonus bOrderRefused,2;'),
        (None, 'if (getrefine() >= 15) bonus bOrderRefused,4;'),
    ], step='stunned for 4 seconds', exclusive=True, look=2229),
    # The Water Garden's butterflies die in the light of their own color (npc/custom/relics.txt).
    Unique(61654, 'Mothlight Brooch', 2611, 185, [], 'They know what it does to them. They come anyway.', [
        ('All stats +11, ATK +11%, MATK +11%', 'bonus bAllStats,11; bonus bAtkRate,11; bonus bMatkRate,11;'),
        ("When you're hit, a 10% chance to leave a light where you stand for 3 seconds, at most once every 8 seconds. Up "
         'to 8 monsters within 5 cells go for it instead of you. Bosses are immune',
         'autobonus2 "{}",100,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], step='5 seconds', event='''if (gettimetick(0) < @mothlight)
	break;
@mothlight = gettimetick(0) + 8000;
getmapxy(.@map$, .@x, .@y);
.@n = callfunc("F_UniqueFoes", .@x, .@y, 5, 8, 1, .@gid);
.@light = summon("Mothlight", 31713, 3000 + 2000 * callfunc("F_UniqueStep", 61654));
for (.@i = 0; .@i < .@n; .@i++)
	unitattack .@gid[.@i], .@light;''', exclusive=True, look=2602),
    # The Villa of Deception's patrols, and its dinner (npc/custom/relics.txt).
    Unique(61655, 'Silver Cloche', 2101, 185, [], 'Whatever is under it, the staff have learned not to ask.', [
        ('All stats +11, ATK +11%, MATK +11%', 'bonus bAllStats,11; bonus bAtkRate,11; bonus bMatkRate,11;'),
        ("Monsters farther than 3 cells away don't notice you until you attack. 5 seconds after you last hit a monster, "
         'this works again. Bosses always notice', 'bonus bUnnoticed,5;'),
        (None, 'if (getrefine() >= 15) bonus bUnnoticed,2;'),
    ], step='2 seconds', exclusive=True, look=2107),
    # The Unmade's (Tier 7): one for each fourth class, around two of the skills it only learns after level 200. Free
    # casts give no AP, so none of them fills the bar by itself.
    Unique(61699, 'Struck-Through Blade', 1163, 200, ['DK_STORMSLASH', 'DK_MADNESS_CRUSHER'],
           'The first two lines were only practice.', unmade('weapon', 'STR', 'VIT', 'POW') + [
        ('Storm Slash damage +60%', stronger(60, 'DK_STORMSLASH')),
        ('Every 3rd Storm Slash brings Madness Crusher down on its target at your level (at least Lv 3)',
         on_skills(['DK_STORMSLASH'])),
    ], step='every 2nd', event=every(61699, 3, 2, 'uniquecast "DK_MADNESS_CRUSHER", %s, @skilltarget;'
                                     % lv('DK_MADNESS_CRUSHER', 3))),
    Unique(61700, 'Full Stop', 1408, 200, ['IG_IMPERIAL_CROSS', 'IG_GRAND_JUDGEMENT'],
           'Nobody has ever gone on after it.', unmade('weapon', 'STR', 'VIT', 'POW') + [
        ('Imperial Cross damage +60%', stronger(60, 'IG_IMPERIAL_CROSS')),
        ('Every 5th Imperial Cross ends in Grand Judgement Lv 5, with its Spear Scar, for no AP',
         on_skills(['IG_IMPERIAL_CROSS'])),
    ], step='Grand Judgement Lv 10', event=every(61700, 5, 5,
                                                 'uniquecast "IG_GRAND_JUDGEMENT", 5 + 5 * .@up, @skilltarget;')),
    Unique(61701, 'Four-Color Quill', 1473, 200, QUILL,
           'It writes in red, green, blue and brown, and sulks if you ask for the same one twice.',
           unmade('staff', 'INT', 'DEX', 'SPL') + [
        ('Rock Down, Storm Cannon, Crimson Arrow and Frozen Slash damage +50%', stronger(50, *QUILL)),
        ('Each of the four casts 50% faster, fixed cast time included, unless it was the last of them you cast',
         '.@faster = getrefine() >= 15 ? -70 : -50;\n' + '\n'.join(
             'if (@quill != %d) { bonus2 bVariableCastrate,"%s",.@faster; bonus2 bFixedCastrate,"%s",.@faster; }\n'
             'autobonus3 "{}",1000,1,"%s",EVENT:%d;' % (i, skill, skill, skill, i) for i, skill in enumerate(QUILL, 1))),
    ], step='70% faster', event='''if (@quill != getarg(1)) {
	@quill = getarg(1);
	recalculatestat;
}'''),
    Unique(61702, 'Halo of Wet Ink', 2235, 200, WET_INK,
           'Mind your sleeves. It gets on everything.', unmade('head', 'INT', 'DEX', 'SPL') + [
        ('Diamond Storm, Lightning Land, Venom Swamp, Conflagration and Terra Drive damage +60%',
         stronger(60, *WET_INK)),
        ('Each of the five also comes down on a monster that is 5 to 9 cells away from where you cast it',
         on_skills(WET_INK)),
    ], step='on 2 monsters', event='''.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 9, 30, 0, .@gid);
.@left = 1 + callfunc("F_UniqueStep", 61702);
for (.@i = 0; .@i < .@n && .@left; .@i++) {
	getunitdata .@gid[.@i], .@foe;
	if (distance(@skillx, @skilly, .@foe[UMOB_X], .@foe[UMOB_Y]) > 4) {
		uniquecastpos @skillused, @skilllevel, .@foe[UMOB_X], .@foe[UMOB_Y];
		.@left--;
	}
}'''),
    Unique(61703, 'Cloak of Falling Quills', 2503, 200, ['WH_HAWKRUSH'],
           'Some of them are still looking for their bird.', unmade('garment', 'DEX', 'AGI', 'CON') + [
        ('Hawk Rush damage +80%', stronger(80, 'WH_HAWKRUSH')),
        ('When you kill a monster within 2 seconds of a Hawk Rush, the hawk goes for another within 7 cells of it, up to '
         'once a second', on_skills(['WH_HAWKRUSH'])),
    ], step='for 2 others', event='@quills = gettimetick(0) + 2000;', kill='''.@now = gettimetick(0);
if (.@now < @quills && .@now >= @quillrest) {
	@quillrest = .@now + 1000;
	callfunc "F_UniqueAreaCast", "WH_HAWKRUSH", %s, .@x, .@y, 7,
		1 + callfunc("F_UniqueStep", 61703), 0;
}''' % lv('WH_HAWKRUSH')),
    Unique(61704, 'Unfinished Sonata', 1907, 200, ['TR_RHYTHMSHOOTING', 'TR_SOUNDBLEND'],
           'The last page is missing. It keeps trying other ones.', unmade('weapon', 'DEX', 'AGI', 'CON') + [
        ('Rhythm Shooting damage +80%', stronger(80, 'TR_RHYTHMSHOOTING')),
        ('Every 3rd Rhythm Shooting leaves Sound Blend Lv 5 on up to 4 monsters within 4 cells of its target',
         on_skills(['TR_RHYTHMSHOOTING'])),
    ], step='up to 8 monsters', event=every(61704, 3, 3, area('TR_SOUNDBLEND', 5, 4, '4 + 4 * .@up', 0))),
    Unique(61705, 'Encore Ribbon', 1957, 200, ['TR_ROSEBLOSSOM', 'TR_RHYTHMSHOOTING'],
           'They threw roses. She threw them back.', unmade('weapon', 'DEX', 'AGI', 'CON') + [
        ('Rose Blossom and Rhythm Shooting damage +80%', stronger(80, 'TR_ROSEBLOSSOM', 'TR_RHYTHMSHOOTING')),
        ('After each Rose Blossom, your next 2 Rhythm Shootings strike twice',
         'autobonus3 "{}",1000,1,"TR_ROSEBLOSSOM",EVENT:1;\nautobonus3 "{}",1000,1,"TR_RHYTHMSHOOTING",EVENT:2;'),
    ], step='your next 3', event='''if (getarg(1) == 1)
	@roses = 2 + callfunc("F_UniqueStep", 61705);
else if (@roses) {
	@roses--;
	uniquecast "TR_RHYTHMSHOOTING", %s, @skilltarget;
}''' % lv('TR_RHYTHMSHOOTING')),
    Unique(61706, 'Footnote Slippers', 2403, 200, ['CD_ARBITRIUM', 'CD_FRAMEN', 'CD_DILECTIO_HEAL'],
           'See below.', unmade('shoes', 'INT', 'DEX', 'SPL') + [
        ('Arbitrium and Framen damage +100%', stronger(100, 'CD_ARBITRIUM', 'CD_FRAMEN')),
        ('Arbitrium and Framen also heal you and the party members within 3 cells of you with Dilectio Heal Lv 5, once '
         'every 4 seconds', on_skills(['CD_ARBITRIUM', 'CD_FRAMEN'])),
    ], step='once every 2 seconds', event=ground(61706, 'footnote', 4, 2,
                                                 'uniquecast "CD_DILECTIO_HEAL", 5, getcharid(3);')),
    Unique(61707, 'Circlet of the First Letter', 2220, 200, BRANDED, 'Everything it touches gets a capital.',
           unmade('head', 'STR', 'VIT', 'POW') + [
        ('Third Punish, Third Flame Bomb and Third Consecration damage +80%', stronger(80, *BRANDED)),
        ('Each of the three leaves the First Brand on up to 5 other monsters within 3 cells of its target, so your next '
         'combo can start at the second blow', on_skills(BRANDED)),
    ], step='the Second Brand, so it can start at the third',
        # After the skill's own strike, which takes the brands off everything within the same 3 cells. Farther out, a First
        # Brand could take the place of a Second one.
        event='@brandgid = @skilltarget;\n' + later('brand', 'OnBrand', 400),
        labels=echo("Circlet of the First Letter: the brands, once the blow has landed.", 'OnBrand', 61707, 'brand', '''{
			.@sc = callfunc("F_UniqueStep", 61707) ? SC_SECOND_BRAND : SC_FIRST_BRAND;
			.@n = callfunc("F_UniqueFoes", @brandx, @brandy, 3, 5, 0, .@gid, @brandgid);
			for (.@i = 0; .@i < .@n; .@i++)
				sc_start .@sc, 10000, 5, 10000, SCSTART_NOAVOID | SCSTART_NOTICKDEF, .@gid[.@i];
		}'''), look=2232),
    Unique(61708, 'Landing Boots', 2405, 200, ['MT_RUSH_STRIKE', 'MT_AXE_STOMP'],
           'They have never once come down quietly.', unmade('shoes', 'STR', 'DEX', 'POW') + [
        ('Rush Strike damage +60%, Axe Stomp damage +120%',
         stronger(60, 'MT_RUSH_STRIKE') + ' ' + stronger(120, 'MT_AXE_STOMP')),
        ('Rush Strike lands with Axe Stomp at your level (at least Lv 3), once every 3 seconds',
         on_skills(['MT_RUSH_STRIKE'])),
    ], step='once a second', event=ground(61708, 'landing', 3, 1, 'uniquecast "MT_AXE_STOMP", %s, getcharid(3);'
                                          % lv('MT_AXE_STOMP', 3))),
    Unique(61709, 'Second Fuse', 2611, 200, ['BO_DUST_EXPLOSION', 'BO_MYSTERY_POWDER'],
           'The first one is so you look the other way.', unmade('accessory', 'STR', 'DEX', 'POW') + [
        ('Dust Explosion damage +120%', stronger(120, 'BO_DUST_EXPLOSION')),
        ('Every 5th Dust Explosion sets off Mystery Powder at your level (at least Lv 3)',
         on_skills(['BO_DUST_EXPLOSION'])),
    ], step='every 4th', event=every(61709, 5, 4, 'uniquecast "BO_MYSTERY_POWDER", %s, @skilltarget;'
                                     % lv('BO_MYSTERY_POWDER', 3)), look=2602),
    # The crafting classes' uniques (#322), each around what its class makes. Its carrier lives on one of its trade's rich
    # spots (trades.txt).
    Unique(61765, 'Walking Hothouse', 2611, 200, [*ACID_ZONES, 'GN_CART_TORNADO', 'GN_CARTCANNON'],
           'Close the lid. They sulk in a draft.', unmade('accessory', 'STR', 'DEX', 'POW') + [
        ('Acidified Zone, Cart Tornado and Cart Cannon damage +60%',
         stronger(60, *ACID_ZONES, 'GN_CART_TORNADO', 'GN_CARTCANNON')),
        ('While Wooden Warrior is out, Cart Tornado and Cart Cannon also have it fire a Cart Cannon at your level at a '
         'monster near you, once every 3 seconds', on_skills(['GN_CART_TORNADO', 'GN_CARTCANNON'], 1)),
        ('While Wooden Fairy is out, Acidified Zones also set off Spore Explosion at your level, once every 5 seconds',
         on_skills(ACID_ZONES, 2)),
        ('While Creeper is out, Acidified Zones also drag in up to 5 monsters within 4 cells, once every 8 seconds. Bosses '
         'hold their ground',
         'if (getrefine() >= 15) { bonus2 bSkillTime,"BO_WOODENWARRIOR",100; bonus2 bSkillTime,"BO_WOODEN_FAIRY",100; '
         'bonus2 bSkillTime,"BO_CREEPER",100; }'),
        (None, on_skills(['BO_HELLTREE'], 3)),
    ], step='all three happen a second sooner, and the plants last twice as long',
       top="Full Bloom. Hell Tree also grows any of the other three plants you've learned, at no cost. For the next 60 "
           'seconds, all three effects can happen every second, and Creeper drags in twice as many',
       event='''.@now = gettimetick(0);
if (getarg(1) == 3) {
	if (!callfunc("F_UniqueStep", 61765, 20))
		break;
	callfunc "F_UniquePlant", "BO_WOODENWARRIOR", SC_BIONIC_WOODENWARRIOR;
	callfunc "F_UniquePlant", "BO_WOODEN_FAIRY", SC_BIONIC_WOODEN_FAIRY;
	callfunc "F_UniquePlant", "BO_CREEPER", SC_BIONIC_CREEPER;
	@bloom = .@now + 60000;
	@hotwarrior = 0;
	@hotfairy = 0;
	@hotcreeper = 0;
	showscript "Full Bloom!", getcharid(3);
	break;
}
.@bloom = @bloom > .@now;
.@sooner = 1000 * callfunc("F_UniqueStep", 61765);
if (getarg(1) == 1) {
	if (!getstatus(SC_BIONIC_WOODENWARRIOR) || .@now < @hotwarrior)
		break;
	getmapxy(.@map$, .@x, .@y);
	.@foe = callfunc("F_UniqueNearest", .@x, .@y, 9, 0, 0);
	if (!.@foe)
		break;
	@hotwarrior = .@now + (.@bloom ? 1000 : 3000 - .@sooner);
	uniquecast "GN_CARTCANNON", %s, .@foe;
	break;
}
if (getstatus(SC_BIONIC_CREEPER) && .@now >= @hotcreeper) {
	@hotcreeper = .@now + (.@bloom ? 1000 : 8000 - .@sooner);
	callfunc "F_UniquePull", @skillx, @skilly, 4, .@bloom ? 10 : 5, @skillx, @skilly;
}
if (getstatus(SC_BIONIC_WOODEN_FAIRY) && .@now >= @hotfairy) {
	@hotfairy = .@now + (.@bloom ? 1000 : 5000 - .@sooner);
	uniquecast "GN_SPORE_EXPLOSION", %s, @skilltarget;
}''' % (lv('GN_CARTCANNON'), lv('GN_SPORE_EXPLOSION')), look=28380),
    Unique(61710, 'Blank Nameplate', 2611, 200, ['SHC_SHADOW_STAB', 'SHC_SHADOW_EXCEED'],
           'Nobody has written you down yet.', unmade('accessory', 'STR', 'AGI', 'POW') + [
        ('Shadow Stab damage +40%', stronger(40, 'SHC_SHADOW_STAB')),
        ('When you kill a monster within 2 seconds of a Shadow Stab, you get 5 AP, and Shadow Exceed lasts 3 seconds '
         'longer', on_skills(['SHC_SHADOW_STAB'])),
    ], step='8 AP and 5 seconds', event='@nameplate = gettimetick(0) + 2000;', kill='''if (gettimetick(0) < @nameplate) {
	.@up = callfunc("F_UniqueStep", 61710);
	healap 5 + 3 * .@up;
	.@left = getstatus(SC_SHADOW_EXCEED, 5);
	if (.@left > 0) {
		.@left += 3000 + 2000 * .@up;
		sc_start SC_SHADOW_EXCEED, min(300000, .@left + 0), getstatus(SC_SHADOW_EXCEED, 1);
	}
}''', look=2605),
    Unique(61711, 'Coat of Cut Corners', 2503, 200, ['ABC_DEFT_STAB', 'ABC_FRENZY_SHOT', 'ABC_CHAIN_REACTION_SHOT'],
           'It was finished in an afternoon. It shows.', unmade('garment', 'DEX', 'STR', 'CON') + [
        ('Deft Stab and Frenzy Shot damage +80%', stronger(80, 'ABC_DEFT_STAB', 'ABC_FRENZY_SHOT')),
        ('Every 4th of them goes on as Chain Reaction Shot Lv 5, whatever weapon you hold',
         on_skills(['ABC_DEFT_STAB', 'ABC_FRENZY_SHOT'])),
    ], step='every 3rd', event=every(61711, 4, 3, 'uniquecast "ABC_CHAIN_REACTION_SHOT", 5, @skilltarget;')),
    Unique(61712, 'Second-Draft Sandals', 2401, 200, ['SS_KAGEGISSEN', 'SS_KAGEGARI'],
           'The left one is a copy of the right one. It is a little better.', unmade('shoes', 'STR', 'AGI', 'POW') + [
        ('Shadow Flash damage +50%', stronger(50, 'SS_KAGEGISSEN')),
        ('A moment after each Shadow Flash, your shadow does it again to a monster within 3 cells of where it landed',
         on_skills(['SS_KAGEGISSEN'])),
    ], step='it also leaves a Shadow Hunting there',
        # Sooner than its 500 ms cooldown is up, or the next one would start the timer over.
        event=later('redraft', 'OnRedraft', 400),
        labels=echo('Second-Draft Sandals: the shadow has a go.', 'OnRedraft', 61712, 'redraft', '''{
			.@gid = callfunc("F_UniqueNearest", @redraftx, @redrafty, 3, 0, 0);
			if (.@gid)
				uniquecast "SS_KAGEGISSEN", %s, .@gid;
			if (callfunc("F_UniqueStep", 61712))
				uniquecastpos "SS_KAGEGARI", %s, @redraftx, @redrafty;
		}''' % (lv('SS_KAGEGISSEN'), lv('SS_KAGEGARI', 5)))),
    Unique(61713, 'Dragon in the Margin', 2235, 200, CANNONS + ['SS_ANKOKURYUUAKUMU'],
           'Somebody drew it when they were bored. It has been bored ever since.', unmade('head', 'INT', 'DEX', 'SPL') + [
        ('Red Flame Cannon, Cold Blooded Cannon, Thundering Cannon and Golden Dragon Cannon damage +80%',
         stronger(80, *CANNONS)),
        ('Every 4th of them wakes Dark Dragon - Nightmare around you, for no AP', on_skills(CANNONS)),
    ], step='every 3rd', event=every(61713, 4, 3, 'uniquecast "SS_ANKOKURYUUAKUMU", 1, getcharid(3);'), look=2234),
    Unique(61714, 'Exclamation Point', 13150, 200, ['NW_ONLY_ONE_BULLET'],
           'Said once. Loudly.', unmade('weapon', 'DEX', 'AGI', 'CON') + [
        ('Only One Bullet damage +150%', stronger(150, 'NW_ONLY_ONE_BULLET')),
        ('When you kill a monster within 2 seconds of an Only One Bullet, the skill has no cast time or after-cast '
         'delay for 3 seconds', on_skills(['NW_ONLY_ONE_BULLET'])),
    ], step='for 5 seconds', event='@loud = gettimetick(0) + 2000;', kill='''if (gettimetick(0) < @loud)
	bonus_script "{ bonus2 bVariableCastrate,\\"NW_ONLY_ONE_BULLET\\",-100; "
		+ "bonus2 bFixedCastrate,\\"NW_ONLY_ONE_BULLET\\",-100; bonus2 bSkillDelay,\\"NW_ONLY_ONE_BULLET\\",-500; }",
		3 + 2 * callfunc("F_UniqueStep", 61714), 1|8|1024, 1;'''),
    Unique(61715, 'Crown of Unnamed Stars', 2235, 200, SKY + ['SKE_TWINKLING_GALAXY', 'SKE_STAR_CANNON'],
           'There were more of them than there were names.', unmade('head', 'STR', 'AGI', 'POW') + [
        ('Noon Blast, Sunset Blast, Midnight Kick and Dawn Break damage +80%', stronger(80, *SKY)),
        ('Every 5th of them opens a Twinkling Galaxy Lv 5 around you, and 2 seconds later fires Star Cannon Lv 5 '
         'into it if you are still inside', on_skills(SKY)),
    ], step='every 4th', event=every(61715, 5, 4, '@cannon = gettimetick(0) + 2000;\n'
                                     'uniquecast "SKE_TWINKLING_GALAXY", 5, getcharid(3);\n'
                                     + later('galaxy', 'OnGalaxy', 1900),
                                     # Not before the last Galaxy's cannon, or a fast attacker would keep putting it off.
                                     'gettimetick(0) >= @cannon'),
        # Star Cannon ends the Galaxy it's fired into, so that one gets half of its hits in first.
        labels=echo('Crown of Unnamed Stars: the cannon goes off.', 'OnGalaxy', 61715, 'galaxy',
                    'uniquecast "SKE_STAR_CANNON", 5, getcharid(3);'), look=2229),
    Unique(61716, 'Inkwash Stole', 2503, 200, ['SOA_TALISMAN_OF_BLUE_DRAGON', 'SOA_TALISMAN_OF_WHITE_TIGER'],
           "Blue first. White while it's wet.", unmade('garment', 'INT', 'DEX', 'SPL') + [
        ('Talisman of Blue Dragon damage +100%, and it casts 50% faster, fixed cast time included',
         stronger(100, 'SOA_TALISMAN_OF_BLUE_DRAGON') + ' bonus2 bVariableCastrate,"SOA_TALISMAN_OF_BLUE_DRAGON",-50; '
         'bonus2 bFixedCastrate,"SOA_TALISMAN_OF_BLUE_DRAGON",-50;'),
        ('Talisman of Blue Dragon is followed by Talisman of White Tiger Lv 3 around you, once every 2 seconds',
         on_skills(['SOA_TALISMAN_OF_BLUE_DRAGON'])),
    ], step='Talisman of White Tiger Lv 5', event=ground(
        61716, 'inkwash', 2, 2, 'uniquecast "SOA_TALISMAN_OF_WHITE_TIGER", 3 + 2 * .@up, getcharid(3);')),
    Unique(61717, 'Cloak of Borrowed Pages', 2501, 200, ['HN_MEGA_SONIC_BLOW'] + PAGES,
           'You mean to give them back.', unmade('garment', 'STR', 'AGI', 'POW') + [
        ('Mega Sonic Blow damage +80%', stronger(80, 'HN_MEGA_SONIC_BLOW')),
        ('Every 3rd Mega Sonic Blow reads out another page: Double Bowling Bash, Spiral Pierce Max and Shield Chain Rush '
         'take turns, at Lv 5', on_skills(['HN_MEGA_SONIC_BLOW'])),
    ], step='at Lv 10', event=every(61717, 3, 3, '''setarray .@page$, %s;
uniquecast .@page$[@page], 5 + 5 * .@up, @skilltarget;
@page = (@page + 1) %% 3;''' % ', '.join('"%s"' % skill for skill in PAGES))),
    Unique(61718, 'Tiger-Eared Hood', 2220, 200, ['SH_CHUL_HO_SONIC_CLAW', 'SH_HOWLING_OF_CHUL_HO'],
           'It does the roaring for you.', unmade('head', 'STR', 'AGI', 'POW') + [
        ('Chulho Sonic Claw damage +60%, Howling of Chulho damage +120%',
         stronger(60, 'SH_CHUL_HO_SONIC_CLAW') + ' ' + stronger(120, 'SH_HOWLING_OF_CHUL_HO')),
        ('Every 4th Chulho Sonic Claw, the tiger howls around you: Howling of Chulho Lv 5',
         on_skills(['SH_CHUL_HO_SONIC_CLAW'])),
    ], step='every 3rd', event=every(61718, 4, 3, 'uniquecast "SH_HOWLING_OF_CHUL_HO", 5, getcharid(3);'), look=2224),
    # The Unmade's bosses carry their own.
    Unique(61719, "Stitchbeak's Thimble", 2101, 200, [], 'It has a dent for every needle.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('When a hit leaves you with less than half of your HP, the thread catches: 25% of Max HP comes back over 5 '
         'seconds, once every 20 seconds', 'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
        ('Max HP +3100, MDEF +24', 'bonus bMaxHP,3100; bonus bMdef,24;'),
    ], step='40% of Max HP', event='''if (Hp * 2 < MaxHp && gettimetick(2) >= @thimble) {
	@thimble = gettimetick(2) + 20;
	@stitches = 5;
	addtimer 1000, "Uniques::OnStitch";
	showscript "Stitched up!", getcharid(3), SELF;
}''', labels='''// Stitchbeak's Thimble: a second of its healing. A bRegenPercentHP would start its second over at each hit taken.
OnStitch:
	if (isdead() || !isequipped(61719))
		end;
	percentheal 5 + 3 * callfunc("F_UniqueStep", 61719), 0;
	specialeffect2 EF_HEAL2;
	if (--@stitches > 0)
		addtimer 1000, "Uniques::OnStitch";
	end;''', exclusive=True),
    Unique(61720, 'Cloak of Two Evenings', 2503, 200, [], 'One for each of him.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('Every 6th skill you aim at a monster, your other self uses too, for no SP or AP',
         'autobonus3 "{}",1000,1,0,EVENT;'),
    ], step='every 5th', event='''if (getunittype(@skilltarget) != BL_MOB)
	break;
''' + every(61720, 6, 5, 'uniquecast @skillused, @skilllevel, @skilltarget;'), jobs='all', exclusive=True, look=2501),
    Unique(61721, "Overseer's Whistle", 2611, 200, [], 'Everybody has heard it start. Nobody has ever heard it stop.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('Each kill puts you on overtime: after-cast delay -2% and cast time -2% for 10 seconds, stacking up to 5 times',
         'bonus bDelayrate,-2*@charge61721; bonus bVariableCastrate,-2*@charge61721;'),
    ], step='up to 7 times',
        kill='callfunc "F_UniqueCharge", 61721, 5 + 2 * callfunc("F_UniqueStep", 61721), 10, "Overtime";',
        exclusive=True, look=2603),
    Unique(61722, 'The Fair Copy', 2235, 200, [], 'By now, every line of it is yours.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('Use the same skill again, and it does 8% more damage each time (16% more at rank 5), up to +40%. Another '
         'skill starts a new page',
         'autobonus3 "{}",1000,1,0,EVENT;'),
        (None, 'if (@faircopies) bonus2 bSkillAtk,@fairskill,min(getrefine() >= 15 ? 56 : 40, '
               '80 * @faircopies / (10 - min(5, wornrank(61722))));'),
    ], step='up to +56%', event='''// Blessing yourself isn't writing. A ground skill has no target, and getunittype(0) would be the wearer's type.
if (@skilltarget && getunittype(@skilltarget) == BL_PC)
	break;
if (@skillused != @fairskill) {
	@fairskill = @skillused;
	@faircopies = 0;
}
if (@faircopies * 10 < (5 + 2 * callfunc("F_UniqueStep", 61722)) * (10 - min(5, wornrank(61722)))) {
	@faircopies++;	// this use's damage is already worked out, so it's the next one that gains
	if (@faircopies > 1)
		showscript "Draft " + @faircopies, getcharid(3), SELF;
	recalculatestat;
}''', jobs='all', exclusive=True, look=2234),
    Unique(61723, 'The Last Bite', 2611, 200, [], 'There is always room for it.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('What you hit is swallowed whole once it has less than 10% of its HP left. Bosses are too big',
         'autobonus "{}",1000,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], step='15% of its HP', event='''if (getunittype(@hittarget) != BL_MOB)
	break;
getunitdata @hittarget, .@foe;
if (.@foe[UMOB_HP] > 0 && !.@foe[UMOB_DMGIMMUNE] && !(.@foe[UMOB_MODE] & MD_STATUSIMMUNE)
	&& .@foe[UMOB_HP] < .@foe[UMOB_MAXHP] / 100 * (10 + 5 * callfunc("F_UniqueStep", 61723)))
	unitdamage @hittarget, .@foe[UMOB_HP];''', exclusive=True, look=2607),
    # The Fall of Glast Heim's four help as they do in its last fight (npc/custom/glast_fall.txt).
    Unique(61724, 'Livery of the Four', 2305, 200, [], "Everybody who wore it that night was supposed to be serving supper.", [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ("Every 8th skill you aim at a monster, one of the four helps you, in turn. Sister Agneta heals 15% of your Max "
         "HP. Tam's bell stuns up to 8 monsters within 4 cells for 2 seconds, but not bosses. The White Knight gives you ATK "
         "and MATK +20% for 5 seconds. Khalitzburg shields you, and you take 25% less damage for 5 seconds",
         'autobonus3 "{}",1000,1,0,EVENT;'),
    ], step='every 6th', event='''if (!@skilltarget || getunittype(@skilltarget) != BL_MOB)
	break;
''' + every(61724, 8, 6, '''switch (@livery++ % 4) {
case 0:
	percentheal 15, 0;
	specialeffect2 EF_HEAL2;
	showscript "Sister Agneta : Hold still.", getcharid(3), SELF;
	break;
case 1:
	getmapxy(.@map$, .@x, .@y);
	.@n = callfunc("F_UniqueFoes", .@x, .@y, 4, 8, 1, .@gid);
	for (.@i = 0; .@i < .@n; .@i++)
		sc_start SC_STUN, 2000, 1, 10000, SCSTART_NOAVOID | SCSTART_NOTICKDEF, .@gid[.@i];
	specialeffect2 EF_SONICBLOWHIT;
	showscript "Tam : Supper!", getcharid(3), SELF;
	break;
case 2:
	bonus_script "{ bonus bAtkRate,20; bonus bMatkRate,20; }", 5, 1|8|1024, 1;
	specialeffect2 EF_CONCENTRATION;
	showscript "White Knight : With me!", getcharid(3), SELF;
	break;
case 3:
	bonus_script "{ bonus2 bSubRace,RC_All,25; }", 5, 1|8|1024, 1;
	specialeffect2 EF_GUARD;
	showscript "Khalitzburg : Behind me.", getcharid(3), SELF;
}'''), jobs='all', exclusive=True),
    # The Tomb of Remorse's.
    Unique(61737, 'The Cape He Forgot', 2505, 200, [], 'Everything else he took off on purpose.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('When you aim a skill at a monster and no other is within 9 cells of you, it becomes a duel for 5 seconds: ATK and '
         'MATK +15%, after-cast delay -15%, and damage taken from monsters -20%', 'autobonus3 "{}",1000,1,0,EVENT;'),
    ], step='with up to one other near you', event='''if (!@skilltarget || getunittype(@skilltarget) != BL_MOB)
	break;
getmapxy(.@map$, .@x, .@y);
if (callfunc("F_UniqueFoes", .@x, .@y, 9, 3, 0, .@gid, @skilltarget) > callfunc("F_UniqueStep", 61737))
	break;
if (gettimetick(2) >= @duel)
	specialeffect2 EF_CONCENTRATION;
@duel = gettimetick(2) + 5;
bonus_script "{ bonus bAtkRate,15; bonus bMatkRate,15; bonus bDelayrate,-15; bonus2 bSubRace,RC_All,20; }", 5, 1|8|1024, 1;''',
        jobs='all', exclusive=True),
    # The World Root's Other End (npc/custom/world_root.txt).
    Unique(61738, 'Taproot Lantern', 2611, 200, [], 'Set it down for long enough, and it takes.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('While you stay within 8 cells of one spot, every 12th kill brings up a root at your feet. It stuns up to 12 monsters '
         'within 5 cells for 2 seconds, but not bosses, and gives you ATK and MATK +20% for 6 seconds', None),
    ], step='every 9th', kill='''getmapxy(.@tap$, .@tx, .@ty);
if (@tapmap$ != .@tap$ || distance(.@tx, .@ty, @tapx, @tapy) > 8) {
	@tapmap$ = .@tap$;
	@tapx = .@tx;
	@tapy = .@ty;
	@n61738 = 0;
}
''' + every(61738, 12, 9, '''.@n = callfunc("F_UniqueFoes", .@tx, .@ty, 5, 12, 1, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_STUN, 2000, 1, 10000, SCSTART_NOAVOID | SCSTART_NOTICKDEF, .@gid[.@i];
specialeffect2 EF_EARTHHIT;
showscript "It took!", getcharid(3), SELF;
bonus_script "{ bonus bAtkRate,20; bonus bMatkRate,20; }", 6, 1|8|1024, 1;'''), exclusive=True, look=2976),
    # Everyone in Their Places', from the Latecomer (npc/custom/lantern_rise.txt).
    Unique(61764, 'Plus One', 2611, 215, [], 'Bring somebody. They bring somebody.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('Every 12th kill brings somebody from Tarry along for a second, by turns: the Net-caster pulls up to 12 monsters '
         'within 8 cells to you and holds them for 3 seconds, the Crane Hand drops a crate that takes 35% of the Max HP of '
         'every monster within 5 cells, and the Band stops everything within 9 cells for 4 seconds. Bosses only lose 1% to '
         'the crate, and nothing holds or stops them', None),
    ], step='every 9th', kill=every(61764, 12, 9, """getmapxy(.@map$, .@x, .@y);
switch (@plus++ % 3) {
case 0:
	.@n = callfunc("F_UniqueFoes", .@x, .@y, 8, 12, 1, .@gid);
	for (.@i = 0; .@i < .@n; .@i++)
		unitslide .@gid[.@i], .@x + rand(-1, 1), .@y + rand(-1, 1);
	callfunc "F_StopAround", .@map$, .@x, .@y, 1, 3000;
	specialeffect2 EF_BUBBLE;
	showscript "Net-caster : ...HUP!", getcharid(3), AREA;
	break;
case 1:
	.@at = $@SecondAt;	// only Tarry's own people open the Grand Finale
	callfunc "F_SecondHits", .@map$, .@x, .@y, 5, 35;
	$@SecondAt = .@at;
	specialeffect2 EF_CRASHEARTH;
	showscript "Crane Hand : ...TCHOO!", getcharid(3), AREA;
	break;
case 2:
	callfunc "F_StopAround", .@map$, .@x, .@y, 9, 4000;
	specialeffect2 EF_WM_FRIGG_SONG;
	showscript "The Band plays one chord, all of them.", getcharid(3), AREA;
}"""), jobs='all', exclusive=True, look=2745),
    # Five of You's, from Overtime (npc/custom/five_of_you.txt).
    Unique(61766, 'Crew of One', 2505, 215, [], 'Five signatures on the shift sheet. One handwriting.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('For 5 seconds of every minute, there are five of you: each skill you aim at a monster also goes off on up to 4 more '
         'monsters within 7 cells of it, for no SP or AP. With fewer around, the casts left over hit the one you aimed at',
         'autobonus3 "{}",1000,1,0,EVENT;'),
        ('Max HP +2400, FLEE +48', 'bonus bMaxHP,2400; bonus bFlee,48;'),
    ], step='for 8 seconds', event='''if (getunittype(@skilltarget) != BL_MOB)
	break;
.@now = gettimetick(0);
if (.@now >= @crewnext) {
	@crewnext = .@now + 60000;
	@crewend = .@now + 5000 + 3000 * callfunc("F_UniqueStep", 61766);
	specialeffect2 EF_BUNSINJYUTSU2;
	showscript "There are five of you.", getcharid(3), AREA;
}
if (.@now >= @crewend)
	break;
for (.@n = callfunc("F_UniqueAreaCast", @skillused, @skilllevel, @skillx, @skilly, 7, 4, @skilltarget); .@n < 4; .@n++)
	uniquecast @skillused, @skilllevel, @skilltarget;''', jobs='all', exclusive=True, look=2527),
    # Thanatos Tower's, from the Broken Memory of Thanatos (npc/custom/thanatos_tower.txt).
    Unique(61767, 'All Those Stairs', 2405, 215, [], 'He carried them all down. You only have to go up.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('Each new kind of monster you kill makes you do 5% more damage (10% more at rank 5), up to +25%. You forget '
         'them all after 20 seconds without a kill', None),
        (None, 'if (@charge61767) { .@n = min(25, 50 * @charge61767 / (10 - min(5, wornrank(61767)))); '
               'bonus2 bAddClass,Class_All,.@n; bonus2 bMagicAddClass,Class_All,.@n; }'),
        ('Max HP +3100, movement speed +10%', 'bonus bMaxHP,3100; bonus bSpeedRate,10;'),
    ], step='after 45 seconds', kill='''.@keep = 20 + 25 * callfunc("F_UniqueStep", 61767);
if (!@charge61767)
	deletearray @stairkind;
if (inarray(@stairkind, killedrid) < 0 && getarraysize(@stairkind) * 10 < 5 * (10 - min(5, wornrank(61767)))) {
	@stairkind[getarraysize(@stairkind)] = killedrid;
	callfunc "F_UniqueCharge", 61767, 5, .@keep, "Kinds";
} else
	@chargeend61767 = gettimetick(0) + .@keep * 1000;''', jobs='all', exclusive=True, look=2418),
    # The Proving Hall's (npc/custom/proving_hall.txt), from the course's chest or Goll, for straw.
    Unique(61768, "Somebody's Favor", 2611, 215, [], "It isn't signed. They never sign them.", [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('Every 20th kill, one of the gods does you a favor for 15 seconds. Odin: you do 25% more damage. Thor: each kill also '
         'takes 10% of the Max HP of every monster within 3 cells, or 1% from a boss. Freyja: you get back 4% of your Max HP '
         'every second. Tyr: you take 30% less damage. Loki: after-cast delay -30%, variable cast time -50%', None),
        (None, 'if (@charge61768) { if (@somegod == 0) { bonus2 bAddClass,Class_All,25; bonus2 bMagicAddClass,Class_All,25; } '
               'if (@somegod == 2) { bonus2 bRegenPercentHP,4,1000; } if (@somegod == 3) { bonus2 bSubClass,Class_All,30; } '
               'if (@somegod == 4) { bonus bDelayrate,-30; bonus bVariableCastrate,-50; } }'),
    ], step='for 25 seconds', kill='''if (@charge61768 && @somegod == 1)
	callfunc "F_MobBlast", .@unit[UMOB_X], .@unit[UMOB_Y], 3, 10, 5, 1, "Somebody's Favor";
''' + every(61768, 20, 20, '''@somegod = rand(5);
@charge61768 = 0;
callfunc "F_UniqueCharge", 61768, 1, 15 + 10 * callfunc("F_UniqueStep", 61768), "";
setarray .@god$, "Odin", "Thor", "Freyja", "Tyr", "Loki";
specialeffect2 EF_ANGEL;
showscript .@god$[@somegod] + " owes you one.", getcharid(3), AREA;'''), jobs='all', exclusive=True, look=2744),
    # The Standstill's fourth-class uniques (#308): a second way to play for each class.
    Unique(61739, 'Bated Breath', 2503, 215, ['DK_DRAGONIC_BREATH'], 'Held since the evening it stopped.',
           unmade('garment', 'STR', 'VIT', 'POW') + [
        ('Dragonic Breath damage +80%', stronger(80, 'DK_DRAGONIC_BREATH')),
        ("When you haven't used Dragonic Breath for 3 seconds, the next one comes out three times",
         on_skills(['DK_DRAGONIC_BREATH'])),
    ], step='after 2 seconds', event='''.@held = gettimetick(0) - @breath >= 3000 - 1000 * callfunc("F_UniqueStep", 61739);
@breath = gettimetick(0);
if (.@held) {
	uniquecast "DK_DRAGONIC_BREATH", %s, @skilltarget;
	uniquecast "DK_DRAGONIC_BREATH", %s, @skilltarget;
}''' % (lv('DK_DRAGONIC_BREATH'), lv('DK_DRAGONIC_BREATH')), look=2527),
    Unique(61740, 'Rain Check', 2220, 215, ['IG_CROSS_RAIN'], 'Good for one more storm.',
           unmade('head', 'INT', 'DEX', 'SPL') + [
        ('Cross Rain damage +80%', stronger(80, 'IG_CROSS_RAIN')),
        ('Each Cross Rain also falls where your last one did, if that spot is at least 5 cells from the new one and '
         'within 14 cells of you', on_skills(['IG_CROSS_RAIN'])),
    ], step='where your last two did', event='''getmapxy(.@map$, .@x, .@y);
if (@rainmap$ != .@map$) {
	deletearray @rainx;
	@rainmap$ = .@map$;
}
for (.@i = 0; .@i <= callfunc("F_UniqueStep", 61740); .@i++) {
	if (@rainx[.@i] && distance(@rainx[.@i], @rainy[.@i], @skillx, @skilly) >= 5
		&& distance(@rainx[.@i], @rainy[.@i], .@x, .@y) <= 14)
		uniquecastpos "IG_CROSS_RAIN", %s, @rainx[.@i], @rainy[.@i];
}
@rainx[1] = @rainx[0];
@rainy[1] = @rainy[0];
@rainx[0] = @skillx;
@rainy[0] = @skilly;''' % lv('IG_CROSS_RAIN'), look=5316),
    Unique(61741, 'Snow Globe', 2611, 215, ['AG_CRYSTAL_IMPACT', 'AG_DESTRUCTIVE_HURRICANE'],
           'Shake it, and everybody in there holds still.', unmade('accessory', 'INT', 'DEX', 'SPL') + [
        ('Crystal Impact and Destructive Hurricane damage +80%',
         stronger(80, 'AG_CRYSTAL_IMPACT', 'AG_DESTRUCTIVE_HURRICANE')),
        ('Every 3rd of them stops the monsters within 6 cells of you for 2 seconds, as the Standstill does: what you do to '
         "them in the meantime lands all at once, and they can't be stopped again for 8 seconds. Bosses keep going",
         on_skills(['AG_CRYSTAL_IMPACT', 'AG_DESTRUCTIVE_HURRICANE'])),
    ], step='every 2nd', event=every(61741, 3, 2, '''getmapxy(.@map$, .@x, .@y);
specialeffect2 EF_FROSTDIVER2;
callfunc "F_StopAround", .@map$, .@x, .@y, 6, 2000;'''), look=2860),
    Unique(61742, 'Spare Season', 1473, 215, ['EM_ELEMENTAL_BUSTER'], "It comes after winter, if you've been good.",
           unmade('staff', 'INT', 'DEX', 'SPL') + [
        ('Elemental Buster damage +60%', stronger(60, 'EM_ELEMENTAL_BUSTER')),
        ('Each Elemental Buster gives you back 8 of its 15 AP', on_skills(['EM_ELEMENTAL_BUSTER'])),
    ], step='12 AP', event='healap 8 + 4 * callfunc("F_UniqueStep", 61742);'),
    Unique(61743, 'Draft from the Door', 1718, 215, ['WH_CRESCIVE_BOLT', 'WH_GALESTORM'],
           'Somebody left it open. The wind has been getting in ever since.', unmade('weapon', 'DEX', 'AGI', 'CON') + [
        ('Crescive Bolt damage +60%', stronger(60, 'WH_CRESCIVE_BOLT')),
        ('Every 4th Crescive Bolt lets in a Gale Storm around its target at your level (at least Lv 3)',
         on_skills(['WH_CRESCIVE_BOLT'])),
    ], step='every 3rd', event=every(61743, 4, 3, 'uniquecast "WH_GALESTORM", %s, @skilltarget;' % lv('WH_GALESTORM', 3))),
    Unique(61744, 'Refrain', 2220, 215, ['TR_RHYTHMICAL_WAVE'], 'You know this part.',
           unmade('head', 'INT', 'DEX', 'SPL') + [
        ('Rhythmical Wave damage +80%', stronger(80, 'TR_RHYTHMICAL_WAVE')),
        ('A second after each Rhythmical Wave, it comes back to a monster within 3 cells of where it landed',
         on_skills(['TR_RHYTHMICAL_WAVE'])),
    ], step='to 2 of them',
        # Sooner than it can be used again (a second of after-cast delay), or the next one would start the timer over.
        event=later('refrain', 'OnRefrain', 900),
        labels=echo('Refrain: once more.', 'OnRefrain', 61744, 'refrain',
                    '''callfunc "F_UniqueAreaCast", "TR_RHYTHMICAL_WAVE", %s, @refrainx, @refrainy, 3,
			1 + callfunc("F_UniqueStep", 61744), 0;''' % lv('TR_RHYTHMICAL_WAVE')), look=5151),
    Unique(61745, 'Last-Dance Slippers', 2403, 215, ['TR_METALIC_FURY', 'TR_RHYTHMICAL_WAVE'],
           'They always know one more.', unmade('shoes', 'INT', 'DEX', 'SPL') + [
        ('Metallic Fury damage +80%', stronger(80, 'TR_METALIC_FURY')),
        ('Every 5th Metallic Fury ends in a Rhythmical Wave on its target at your level (at least Lv 3)',
         on_skills(['TR_METALIC_FURY'])),
    ], step='every 4th', event=every(61745, 5, 4, 'uniquecast "TR_RHYTHMICAL_WAVE", %s, @skilltarget;'
                                     % lv('TR_RHYTHMICAL_WAVE', 3)), look=2465),
    Unique(61746, 'Vesper Bell', 1522, 215, ['CD_PETITIO', 'CD_EFFLIGO'], 'It was just about to ring.',
           unmade('weapon', 'STR', 'AGI', 'POW') + [
        ('Petitio damage +80%', stronger(80, 'CD_PETITIO')),
        ('Every 6th Petitio rings out: Effligo Lv 5 on up to 3 monsters within 3 cells of its target, for no AP',
         on_skills(['CD_PETITIO'])),
    ], step='every 5th', event=every(61746, 6, 5, area('CD_EFFLIGO', 5, 3, 3, 0))),
    Unique(61747, 'Slow Match', 1801, 215, ['IQ_EXPOSION_BLASTER', 'IQ_OLEUM_SANCTUM'], 'Count to one.',
           unmade('weapon', 'STR', 'AGI', 'POW') + [
        ('Explosion Blaster damage +80%', stronger(80, 'IQ_EXPOSION_BLASTER')),
        ('A second after each Oleum Sanctum, an Explosion Blaster at your level (at least Lv 3) goes off around you and '
         'lights the oil', on_skills(['IQ_OLEUM_SANCTUM'])),
    ], step='it goes off twice', event=later('match', 'OnMatch', 1000),
        labels=echo('Slow Match: it has burned down.', 'OnMatch', 61747, 'match', '''{
			uniquecast "IQ_EXPOSION_BLASTER", %s, getcharid(3);
			if (callfunc("F_UniqueStep", 61747))
				uniquecast "IQ_EXPOSION_BLASTER", %s, getcharid(3);
		}''' % (lv('IQ_EXPOSION_BLASTER', 3), lv('IQ_EXPOSION_BLASTER', 3)))),
    Unique(61748, 'Needle in the Red', 2611, 215, ['MT_SPARK_BLASTER', 'MT_TRIPLE_LASER', 'MT_ENERGY_CANNONADE'],
           "The needle stopped. You didn't.", unmade('accessory', 'STR', 'DEX', 'POW') + [
        ('Spark Blaster and Triple Laser damage +60%', stronger(60, 'MT_SPARK_BLASTER', 'MT_TRIPLE_LASER')),
        ('Each of them heats your Mado for 10 seconds, and makes both do 5% more damage, up to +40%. The next one after '
         'that sets off Energy Cannonade at your level (at least Lv 3) and cools you down',
         'if (@charge61748) { bonus2 bSkillAtk,"MT_SPARK_BLASTER",5*@charge61748; '
         'bonus2 bSkillAtk,"MT_TRIPLE_LASER",5*@charge61748; }\n' + on_skills(['MT_SPARK_BLASTER', 'MT_TRIPLE_LASER'])),
    ], step='only down to +20%', event='''if (@charge61748 < 8) {
	callfunc "F_UniqueCharge", 61748, 8, 10, "Heat";
	break;
}
@charge61748 = 4 * callfunc("F_UniqueStep", 61748);
recalculatestat;
uniquecast "MT_ENERGY_CANNONADE", %s, @skilltarget;''' % lv('MT_ENERGY_CANNONADE', 3), look=2717),
    Unique(61749, 'Overnight Creeper', 2503, 215, ['BO_MAYHEMIC_THORNS'],
           'It was a cutting. Then somebody gave it a second.', unmade('garment', 'STR', 'DEX', 'POW') + [
        ('Mayhemic Thorns damage +80%', stronger(80, 'BO_MAYHEMIC_THORNS')),
        ('Two seconds after a Mayhemic Thorns, it spreads: Mayhemic Thorns Lv 5 on up to 2 monsters within 7 cells of '
         'where it landed, once every 2 seconds', on_skills(['BO_MAYHEMIC_THORNS'])),
    ], step='up to 3 monsters', event=ground(61749, 'creeper', 2, 2, later('creep', 'OnCreep', 1900)),
        labels=echo('Overnight Creeper: it has spread.', 'OnCreep', 61749, 'creep',
                    '''callfunc "F_UniqueAreaCast", "BO_MAYHEMIC_THORNS", 5, @creepx, @creepy, 7,
			2 + callfunc("F_UniqueStep", 61749), 0;'''), look=2535),
    Unique(61750, 'Two Minutes to Midnight', 1252, 215, ['SHC_SAVAGE_IMPACT'], 'Plenty of time.',
           unmade('weapon', 'STR', 'AGI', 'POW') + [
        ('Savage Impact damage +60%', stronger(60, 'SHC_SAVAGE_IMPACT')),
        ('When you aim Savage Impact at a different monster than last time, it strikes twice',
         on_skills(['SHC_SAVAGE_IMPACT'])),
    ], step='three times', event='''if (@skilltarget == @midnight)
	break;
@midnight = @skilltarget;
uniquecast "SHC_SAVAGE_IMPACT", %s, @skilltarget;
if (callfunc("F_UniqueStep", 61750))
	uniquecast "SHC_SAVAGE_IMPACT", %s, @skilltarget;''' % (lv('SHC_SAVAGE_IMPACT'), lv('SHC_SAVAGE_IMPACT'))),
    Unique(61751, 'Hole in a Pocket', 2611, 215, ['ABC_ABYSS_SQUARE', 'ABC_ABYSS_FLAME'],
           "Don't put your keys in it.", unmade('accessory', 'INT', 'DEX', 'SPL') + [
        ('Abyss Square and Abyss Flame damage +60%', stronger(60, 'ABC_ABYSS_SQUARE', 'ABC_ABYSS_FLAME')),
        ('For 10 seconds after an Abyss Square, every 3rd Abyss Flame opens another Abyss Square, at Lv 5, under '
         'its target', 'autobonus3 "{}",1000,1,"ABC_ABYSS_SQUARE",EVENT:1;\nautobonus3 "{}",1000,1,"ABC_ABYSS_FLAME",EVENT:2;'),
    ], step='every 2nd', event='''if (getarg(1) == 1) {
	@pocket = gettimetick(0) + 10000;
	break;
}
if (gettimetick(0) >= @pocket)
	break;
''' + every(61751, 3, 2, 'uniquecastpos "ABC_ABYSS_SQUARE", 5, @skillx, @skilly;'), look=2853),
    Unique(61752, 'Paper Huuma', 13302, 215, ['SS_FUUMAKOUCHIKU', 'SS_FUUMASHOUAKU'],
           'Folded from a festival program. It still flies.', unmade('weapon', 'STR', 'AGI', 'POW') + [
        ('Huuma Shuriken - Construct damage +40%, Huuma Shuriken - Grasp damage +60%',
         stronger(40, 'SS_FUUMAKOUCHIKU') + ' ' + stronger(60, 'SS_FUUMASHOUAKU')),
        ('Each Huuma Shuriken - Construct leaves a Huuma Shuriken - Grasp Lv 5 spinning where it lands, for the next '
         'Construct to set off, unless 2 are already out', on_skills(['SS_FUUMAKOUCHIKU'])),
    ], step='Lv 10',
        # After the throw, which sets off every Grasp in its way.
        event=later('huuma', 'OnHuuma', 200),
        labels=echo('Paper Huuma: the one it leaves behind.', 'OnHuuma', 61752, 'huuma',
                    'uniquecastpos "SS_FUUMASHOUAKU", 5 + 5 * callfunc("F_UniqueStep", 61752), @huumax, @huumay;'), look=13313),
    Unique(61753, 'Eclipse Fan', 2611, 215, ['SS_ANTENPOU'], 'Open it slowly.',
           unmade('accessory', 'INT', 'DEX', 'SPL') + [
        ('Darkening Cannon damage +100%', stronger(100, 'SS_ANTENPOU')),
        ('Every 3rd Darkening Cannon leaves a Mirage of you beside a monster within 7 cells. Like the Mirages you '
         'summon yourself, it repeats your Darkening Cannons, and you can still have only 3 out', on_skills(['SS_ANTENPOU'])),
    ], step='every 2nd', event=every(61753, 3, 2, '''getmapxy(.@map$, .@x, .@y);
.@n = callfunc("F_UniqueFoes", .@x, .@y, 7, 12, 0, .@gid);
if (.@n) {
	getunitdata .@gid[rand(.@n)], .@foe;
	uniquecastpos "SS_SHINKIROU", 1, .@foe[UMOB_X], .@foe[UMOB_Y];
}'''), look=28440),
    Unique(61754, 'Bandolier of Duds', 2611, 215, ['NW_BASIC_GRENADE'], "They aren't broken. They're waiting.",
           unmade('accessory', 'DEX', 'AGI', 'CON') + [
        ('Basic Grenade damage +40%', stronger(40, 'NW_BASIC_GRENADE')),
        ('Every 6th Basic Grenade also goes off where each of the 5 before it fell', on_skills(['NW_BASIC_GRENADE'])),
    ], step='every 4th', event='''if (@dudmap$ != strcharinfo(3)) {
	deletearray @dudx;
	@dudmap$ = strcharinfo(3);
}
''' + every(61754, 6, 4, '''for (.@i = 0; .@i < 5; .@i++) {
	if (@dudx[.@i])
		uniquecastpos "NW_BASIC_GRENADE", %s, @dudx[.@i], @dudy[.@i];
}''' % lv('NW_BASIC_GRENADE')) + '''
@dudx[@dud] = @skillx;
@dudy[@dud] = @skilly;
@dud = (@dud + 1) % 5;''', look=2627),
    Unique(61755, 'Shooting-Star Cuffs', 2405, 215, ['SKE_STAR_LIGHT_KICK', 'SKE_SKY_SUN', 'SKE_SKY_MOON'],
           'Make a wish. Then get out of the way.', unmade('shoes', 'STR', 'AGI', 'POW') + [
        ('Star Light Kick damage +80%', stronger(80, 'SKE_STAR_LIGHT_KICK')),
        ('Star Light Kick lands with the sun and the moon by turns: Sky Sun Lv 5 around you or Sky Moon Lv 5 on its '
         'target, once every 2 seconds', on_skills(['SKE_STAR_LIGHT_KICK'])),
    ], step='once a second', event=ground(61755, 'cuffs', 2, 1, '''@cuffmoon = !@cuffmoon;
if (@cuffmoon)
	uniquecast "SKE_SKY_SUN", 5, getcharid(3);
else
	uniquecast "SKE_SKY_MOON", 5, @skilltarget;'''), look=2440),
    Unique(61756, 'Four-Cornered Brush', 1473, 215,
           ['SOA_TALISMAN_OF_FOUR_BEARING_GOD', 'SOA_CIRCLE_OF_DIRECTIONS_AND_ELEMENTALS'], 'North was the hard one.',
           unmade('staff', 'INT', 'DEX', 'SPL') + [
        ('Talisman of Four Bearing God damage +100%', stronger(100, 'SOA_TALISMAN_OF_FOUR_BEARING_GOD')),
        ('Every 4th Talisman of Four Bearing God closes the circle: Circle of Directions and Elementals on its target at '
         'your level (at least Lv 3), for no AP', on_skills(['SOA_TALISMAN_OF_FOUR_BEARING_GOD'])),
    ], step='every 3rd', event=every(61756, 4, 3, 'uniquecast "SOA_CIRCLE_OF_DIRECTIONS_AND_ELEMENTALS", %s, @skilltarget;'
                                     % lv('SOA_CIRCLE_OF_DIRECTIONS_AND_ELEMENTALS', 3))),
    Unique(61757, 'Borrowed Weather', 2220, 215, FORECAST, "It's due back on Tuesday.",
           unmade('head', 'INT', 'DEX', 'SPL') + [
        ("Meteor Storm Buster, Jupitel Thunderstorm, Jack Frost Nova, Hell's Drive, Ground Gravitation and Napalm Vulcan "
         'Strike damage +50%', stronger(50, *FORECAST)),
        ('Every 2nd of them brings more weather where it lands: Meteor Storm Buster, Jupitel Thunderstorm, Jack Frost Nova '
         'and Napalm Vulcan Strike take turns, at Lv 5', on_skills(FORECAST)),
    ], step='at Lv 10', event=every(61757, 2, 2, '''setarray .@sky$, "HN_METEOR_STORM_BUSTER", "HN_JUPITEL_THUNDER_STORM",
	"HN_JACK_FROST_NOVA", "HN_NAPALM_VULCAN_STRIKE";
.@level = 5 + 5 * .@up;
if (@weather % 2) {
	.@gid = callfunc("F_UniqueNearest", @skillx, @skilly, 5, 0, 0);
	if (.@gid)
		uniquecast .@sky$[@weather], .@level, .@gid;
} else
	uniquecastpos .@sky$[@weather], .@level, @skillx, @skilly;
@weather = (@weather + 1) % 4;'''), look=19520),
    Unique(61758, 'Third Antler', 2503, 215, ['SH_HYUN_ROK_CANNON'], 'It grew in overnight, and it points at things.',
           unmade('garment', 'INT', 'DEX', 'SPL') + [
        ('Hyunrok Cannon damage +80%', stronger(80, 'SH_HYUN_ROK_CANNON')),
        ('Each Hyunrok Cannon also goes off at up to 2 more monsters within 7 cells of its target, at Lv 5',
         on_skills(['SH_HYUN_ROK_CANNON'])),
    ], step='up to 3 more', event=step(61758) + area('SH_HYUN_ROK_CANNON', 5, 7, '2 + .@up'), look=2528),
    # The Standstill's bosses carry their own.
    Unique(61759, 'Breakwater', 2105, 215, [], 'The wave can come whenever it likes.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ("Stand still for 2 seconds, and you hold your ground: you take 20% less damage from monsters, and can't be knocked "
         'back. When you walk on, the wave breaks: up to 12 monsters within 5 cells of you are stunned for 2 seconds, but '
         'not bosses, once every 8 seconds', 'if (@firm) { bonus2 bSubRace,RC_All,20; bonus bNoKnockback; }'),
        ('Max HP +3100, MDEF +24', 'bonus bMaxHP,3100; bonus bMdef,24;'),
    ], step='after 1 second', labels='''// Breakwater: twice a second, whether its wearer has moved.
OnBreakwater:
	@breakwater = 0;
	if (!isequipped(61759)) {
		@still = 0;
		@firm = 0;
		end;
	}
	getmapxy(.@map$, .@x, .@y);
	.@here$ = .@map$ + "," + .@x + "," + .@y;
	if (.@here$ == @stillat$ && !isdead()) {
		@still++;
		if (!@firm && @still >= 4 - 2 * callfunc("F_UniqueStep", 61759)) {
			@firm = 1;
			specialeffect2 EF_GUARD;
			recalculatestat;
		}
	} else {
		if (@firm) {
			@firm = 0;
			recalculatestat;
			if (gettimetick(2) >= @wave && !isdead()) {
				@wave = gettimetick(2) + 8;
				.@n = callfunc("F_UniqueFoes", .@x, .@y, 5, 12, 1, .@gid);
				for (.@i = 0; .@i < .@n; .@i++)
					sc_start SC_STUN, 2000, 1, 10000, SCSTART_NOAVOID | SCSTART_NOTICKDEF, .@gid[.@i];
				specialeffect2 EF_WATERBALL2;
			}
		}
		@still = 0;
		@stillat$ = .@here$;
	}
	@breakwater = 1;
	addtimer 500, "Uniques::OnBreakwater";
	end;''', starts=True, exclusive=True, look=2163),
    Unique(61760, 'Master of Ceremonies', 2220, 215, [], 'Stand well back, please.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('Every 25th kill is a finale: the last skill you aimed at a monster goes off on up to 8 monsters within 9 cells of '
         'you, for no SP or AP', 'autobonus3 "{}",1000,1,0,EVENT;'),
    ], step='every 18th', event='''if (@skilltarget && getunittype(@skilltarget) == BL_MOB) {
	@encore = @skillused;
	@encorelv = @skilllevel;
}''', kill='''if (@encore && ++@n61760 >= 25 - 7 * callfunc("F_UniqueStep", 61760)) {
	@n61760 = 0;
	getmapxy(.@map$, .@ox, .@oy);
	callfunc "F_UniqueAreaCast", @encore, @encorelv, .@ox, .@oy, 9, 8, 0;
	specialeffect2 EF_POKJUK;
	showscript "The grand finale!", getcharid(3), AREA;
}''', jobs='all', exclusive=True, look=5045),
    Unique(61761, 'The Other Shoe', 2405, 215, [], 'Wait for it.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('Every 8 seconds, the next skill you aim at a monster or at the ground lands on the same spot twice more, 2 and 4 '
         'seconds later, for no SP or AP', 'autobonus3 "{}",1000,1,0,EVENT;'),
        ('Max HP +3100, movement speed +10%', 'bonus bMaxHP,3100; bonus bSpeedRate,10;'),
    ], step='every 5 seconds', event='''// Not the ground skills that move their caster (Snap, Shadow Leap, Fallen Angel, Lope, Melt Away), open a menu (Warp
// Portal, Magic Decoy) or summon something (Flora, Marine Sphere, Plant Cultivation, Silver Sniper).
setarray .@skip, 264, 529, 2564, 5023, 5476, 27, 2282, 232, 233, 491, 2281;
if (inarray(.@skip, @skillused) >= 0)
	break;
if (!@skillground && getunittype(@skilltarget) != BL_MOB)	// without a target, that's the wearer's own type
	break;
''' + ground(61761, 'shoe', 8, 5, '''@shoeskill = @skillused;
@shoelv = @skilllevel;
@shoeground = @skillground;
@shoeleft = 2;
''' + later('shoe', 'OnShoe', 2000)), labels=echo('The Other Shoe: it drops.', 'OnShoe', 61761, 'shoe', '''{
			.@gid = callfunc("F_UniqueNearest", @shoex, @shoey, 3, 0, 0);
			if (@shoeground)
				uniquecastpos @shoeskill, @shoelv, @shoex, @shoey;
			else if (.@gid) {
				// A dash hits from where it lands, but the wearer stays where they are now.
				uniquecast @shoeskill, @shoelv, .@gid;
				getmapxy(.@map$, .@dashx, .@dashy);
				if (.@dashx != .@x || .@dashy != .@y)
					unitslide getcharid(3), .@x, .@y;
			}
			if (--@shoeleft)
				addtimer 2000, "Uniques::OnShoe";
		}'''), jobs='all', exclusive=True, look=2409),
    Unique(61762, 'Hand-Me-Down', 2305, 215, [], "You'll grow into it.", [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('You grow into a fight: for every 3 seconds you keep hitting the same monster, or 1.5 at rank 5, you do 4% '
         "more damage, up to +20%. If you don't hit it for 5 seconds, you start over",
         'autobonus "{}",1000,1,BF_WEAPON|BF_MAGIC,EVENT;'),
        (None, 'if (@charge61762) { bonus2 bAddClass,Class_All,4*@charge61762; '
               'bonus2 bMagicAddClass,Class_All,4*@charge61762; }'),
        ('Max HP +3100, MDEF +24', 'bonus bMaxHP,3100; bonus bMdef,24;'),
    ], step='for every 2 seconds, or 1 at rank 5', event='''.@now = gettimetick(0);
.@wait = (3000 - 1000 * callfunc("F_UniqueStep", 61762)) * (10 - min(5, wornrank(61762))) / 10;
if (.@now >= @chargeend61762) {
	@grown = @hittarget;
	@grownext = .@now + .@wait;
	if (@charge61762) {
		@charge61762 = 0;
		recalculatestat;
	}
} else if (@hittarget != @grown)
	break;
@chargeend61762 = .@now + 5000;
if (.@now >= @grownext) {
	@grownext = .@now + .@wait;
	callfunc "F_UniqueCharge", 61762, 5, 5, "Growing";
}''', exclusive=True),
    Unique(61763, 'Pallet Jewel', 2611, 215, [], 'It lets every second through, one at a time. It can hold one back for you.', [
        ('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;'),
        ('A hit that would kill you puts you back where you were 5 seconds ago instead, with the HP you had then, once '
         'every 3 minutes', 'bonus bGoBack,20 + 10 * (getrefine() >= 15);'),
    ], step='every 2 minutes', exclusive=True, look=32262),
    # And so do the Vacancy's (#312).
    Unique(61769, 'Platform Shoes', 2405, 235, [], 'Everything he promised is in there.', [
        ('All stats +14, ATK +14%, MATK +14%', 'bonus bAllStats,14; bonus bAtkRate,14; bonus bMatkRate,14;'),
        ('You do 3% more damage for each monster within 5 cells of you, or 6% at rank 5, up to +30%. Each rank past 5 '
         'adds 1% to that limit',
         'bonus2 bCrowdRate,10 - min(5, wornrank(61769)),(getrefine() >= 15 ? 40 : 30) + max(0, wornrank(61769) - 5);'),
        ('Max HP +3300, movement speed +10%', 'bonus bMaxHP,3300; bonus bSpeedRate,10;'),
    ], step='4%, up to +40%', jobs='all', exclusive=True, look=2445),
    Unique(61770, "Registrar's Three Hats", 5108, 235, [], 'One on top of another. They still have her initials '
           'in them.', [
        ('All stats +14, ATK +14%, MATK +14%', 'bonus bAllStats,14; bonus bAtkRate,14; bonus bMatkRate,14;'),
        ('You have all three jobs. Every 3 seconds you get back 3% of your Max HP, you take 10% less damage, and every '
         "5 seconds you call over a monster that isn't busy: it takes 20% more damage for 5 seconds",
         'bonus bHats,HAT_ALL;'),
        ('Max HP +3300, after-cast delay -8%', 'bonus bMaxHP,3300; bonus bDelayrate,(getrefine() >= 15 ? -14 : -8);'),
    ], step='after-cast delay -14%', jobs='all', exclusive=True, look=5371),
    Unique(61771, 'Strings Attached', 2611, 235, [], "There's always somebody on the other end.", [
        ('All stats +14, ATK +14%, MATK +14%', 'bonus bAllStats,14; bonus bAtkRate,14; bonus bMatkRate,14;'),
        ("What you hit is tied to the nearest other monster within 5 cells for 5 seconds, and each of the two takes 30% "
         "of every hit on the other. Bosses can't be tied", 'bonus bTieNearest,(getrefine() >= 15 ? 40 : 30);'),
        ('Max HP +3300, attack speed +10%', 'bonus bMaxHP,3300; bonus bAspdRate,10;'),
    ], step='40%', jobs='all', exclusive=True),
    Unique(61772, 'Black Sheep', 2505, 235, [], "Every family has one.", [
        ('All stats +14, ATK +14%, MATK +14%', 'bonus bAllStats,14; bonus bAtkRate,14; bonus bMatkRate,14;'),
        ('For 20 seconds after you kill a monster, you deal 25% more damage to monsters of its race, and take 12% '
         'less from them', 'bonus bLearns,(getrefine() >= 15 ? 35 : 25);'),
        ('Max HP +3300, after-cast delay -10%', 'bonus bMaxHP,3300; bonus bDelayRate,-10;'),
    ], step='35% more damage and 17% less taken', jobs='all', exclusive=True),
    Unique(61773, 'Sunday Best', 2320, 235, [], 'The one you only wear once a week. Today will do.', [
        ('All stats +14, ATK +14%, MATK +14%', 'bonus bAllStats,14; bonus bAtkRate,14; bonus bMatkRate,14;'),
        ("The seven sisters' blessings. Today's is three times as big:", 'callfunc "F_DaysBlessing",(getrefine() >= 15 ? 4 : 3);'),
        ('Monday: Max HP +3%, Max SP +3%', None),
        ('Tuesday: RES +10, MRES +10', None),
        ('Wednesday: cast time -3%, after-cast delay -3%', None),
        ('Thursday: ATK +3%, MATK +3%', None),
        ('Friday: healing given +5%, healing received +5%', None),
        ('Saturday: damage taken from melee and ranged attacks -2%', None),
        ('Sunday: critical rate +3, critical damage +3%', None),
        ('Max HP +3300', 'bonus bMaxHP,3300;'),
    ], step="today's is four times as big", jobs='all', exclusive=True),
    # The Vacancy's fourth-class uniques (#312): a third way to play for each class.
    Unique(61774, 'Blood Relation', 2611, 235, ['DK_HACKANDSLASHER'], 'It runs in the family.',
           unmade('accessory', 'STR', 'VIT', 'POW') + [
        ('Hack and Slasher damage +100%', stronger(100, 'DK_HACKANDSLASHER')),
        ('While you have more than half of your HP, Hack and Slasher costs 4% of your Max HP and strikes 3 times. At '
         'half or less, it strikes once and gives you 8% back', on_skills(['DK_HACKANDSLASHER'])),
    ], step='12% back', event='''if (Hp * 2 <= MaxHp) {
	percentheal 8 + 4 * callfunc("F_UniqueStep", 61774), 0;
	break;
}
percentheal -4, 0;
uniquecast "DK_HACKANDSLASHER", %s, @skilltarget;
uniquecast "DK_HACKANDSLASHER", %s, @skilltarget;''' % (lv('DK_HACKANDSLASHER'), lv('DK_HACKANDSLASHER')), look=2760),
    Unique(61775, 'Rug Pull', 2405, 235, ['IG_OVERSLASH', 'IG_SHIELD_SHOOTING'],
           'Everybody was standing on it at the time.', unmade('shoes', 'STR', 'VIT', 'POW') + [
        ('Overslash and Shield Shooting damage +60%', stronger(60, 'IG_OVERSLASH', 'IG_SHIELD_SHOOTING')),
        ('Shield Shooting drags up to 12 monsters within 4 cells of its target to you. Bosses hold '
         'their ground', 'autobonus3 "{}",1000,1,"IG_SHIELD_SHOOTING",EVENT:1;'),
        ('For 4 seconds after a Shield Shooting, your Overslashes strike twice',
         'autobonus3 "{}",1000,1,"IG_OVERSLASH",EVENT:2;'),
    ], step='for 5 seconds', event='''if (getarg(1) == 2) {
	if (gettimetick(0) < @rug)
		uniquecast "IG_OVERSLASH", %s, @skilltarget;
	break;
}
@rug = gettimetick(0) + 4000 + 1000 * callfunc("F_UniqueStep", 61775);
getmapxy(.@map$, .@x, .@y);
.@tox = .@x + (@skillx > .@x) - (@skillx < .@x);
.@toy = .@y + (@skilly > .@y) - (@skilly < .@y);
if (!checkcell(.@map$, .@tox, .@toy, cell_chkpass)) {
	.@tox = .@x;
	.@toy = .@y;
}
callfunc "F_UniquePull", @skillx, @skilly, 4, 12, .@tox, .@toy;''' % lv('IG_OVERSLASH'), look=2435),
    Unique(61776, 'Blotting Paper', 2503, 235, SPILLS, 'It takes up whatever was spilled.',
           unmade('garment', 'INT', 'DEX', 'SPL') + [
        ('All Bloom, Mystery Illusion, Violent Quake, Strantum Tremor, Floral Flare Road and Tornado Storm damage +40%',
         stronger(40, *SPILLS)),
        ('Cast one of them within 4 cells of a different one you cast in the last 5 seconds, and the two run together: '
         'once a second for 4 seconds, up to 12 monsters within 6 cells are dragged to the middle. Bosses hold their '
         'ground',
         on_skills(SPILLS)),
    ], step='for 6 seconds', event='''.@now = gettimetick(0);
getmapxy(.@map$, .@x, .@y);
.@meets = @spillmap$ == .@map$ && .@now < @spillend && @spill != @skillused
	&& distance(@spillx, @spilly, @skillx, @skilly) <= 4;
if (.@meets) {
	@blotx = (@spillx + @skillx) / 2;
	@bloty = (@spilly + @skilly) / 2;
	if (!checkcell(.@map$, @blotx, @bloty, cell_chkpass)) {
		@blotx = @skillx;
		@bloty = @skilly;
	}
	@blot = 4 + 2 * callfunc("F_UniqueStep", 61776);
	deltimer "Uniques::OnBlot";
	addtimer 500, "Uniques::OnBlot";
}
@spillmap$ = .@map$;
@spill = @skillused;
@spillend = .@now + 5000;
@spillx = @skillx;
@spilly = @skilly;''', labels='''// Blotting Paper: what two spells have caught between them is drawn to the middle.
OnBlot:
	getmapxy(.@map$, .@x, .@y);
	if (isdead() || !isequipped(61776) || .@map$ != @spillmap$)
		end;
	callfunc "F_UniquePull", @blotx, @bloty, 6, 12, @blotx, @bloty;
	if (--@blot > 0)
		addtimer 1000, "Uniques::OnBlot";
	end;''', look=2508),
    Unique(61777, 'Dropped Stitch', 2503, 235, ['EM_PSYCHIC_STREAM'], "It's been running ever since.",
           unmade('garment', 'INT', 'DEX', 'SPL') + [
        ('Psychic Stream damage +40%', stronger(40, 'EM_PSYCHIC_STREAM')),
        ("Psychic Stream doesn't stop at its target: you go on to the nearest other monster within 7 cells, and then "
         "to one more, with a free Psychic Stream for each", on_skills(['EM_PSYCHIC_STREAM'])),
    ], step='and then to 2 more', event='''deletearray @stitched;
@stitched[0] = @skilltarget;
@stitch = 2 + callfunc("F_UniqueStep", 61777);
getmapxy(@stitchmap$, .@x, .@y);
deltimer "Uniques::OnLadder";
addtimer 400, "Uniques::OnLadder";''', labels='''// Dropped Stitch: on to the nearest monster it hasn't been through.
OnLadder:
	getmapxy(.@map$, .@x, .@y);
	if (isdead() || !isequipped(61777) || .@map$ != @stitchmap$)
		end;
	.@next = callfunc("F_UniqueNearest", .@x, .@y, 7, 0, 0, @stitched);
	if (!.@next)
		end;
	@stitched[getarraysize(@stitched)] = .@next;
	uniquecast "EM_PSYCHIC_STREAM", %s, .@next;
	if (--@stitch > 0)
		addtimer 400, "Uniques::OnLadder";
	end;''' % lv('EM_PSYCHIC_STREAM'), look=2569),
    Unique(61778, 'Thumbtacks', 2611, 235, PINS, 'Everything in its place, point up.',
           unmade('accessory', 'DEX', 'AGI', 'CON') + [
        ('Deep Blind Trap, Solid Trap, Swift Trap and Flame Trap damage +40%', stronger(40, *PINS)),
        ("Each of them brings along the other kinds you've set in the last 20 seconds: they're set on the same spot, "
         'for free', '\n'.join(on_skills([trap], n) for n, trap in enumerate(PINS, 1))),
    ], step='in the last 30 seconds', event='''.@now = gettimetick(0);
if (@pinmap$ != strcharinfo(3)) {
	deletearray @pin;
	@pinmap$ = strcharinfo(3);
}
@pin[getarg(1)] = .@now + 20000 + 10000 * callfunc("F_UniqueStep", 61778);
setarray .@trap$[1], %s;
for (.@i = 1; .@i <= 4; .@i++) {
	if (.@i != getarg(1) && @pin[.@i] > .@now)
		uniquecastpos .@trap$[.@i], max(1, getskilllv(.@trap$[.@i])), @skillx, @skilly;
}''' % ', '.join('"%s"' % trap for trap in PINS), look=2625),
    Unique(61779, 'Show of Hands', 2611, 235, MOTIONS, 'All in favor?', unmade('accessory', 'DEX', 'AGI', 'CON') + [
        ('Geffenia Nocturn, Ain Rhapsody, Musical Interlude, Jawaii Serenade and Pron March have no cast time',
         at_once(*MOTIONS)),
        ('Each different one of them you perform within 40 seconds is a vote. The 3rd carries the motion: you and your '
         'party within 9 cells deal 15% more damage for 30 seconds and get 30 AP', on_skills(MOTIONS)),
    ], step='45 AP', event='''.@now = gettimetick(2);
if (.@now >= @motionend) {
	deletearray @votes;
	@motionend = .@now + 40;
}
if (inarray(@votes, @skillused) >= 0)
	break;
@votes[getarraysize(@votes)] = @skillused;
if (getarraysize(@votes) < 3) {
	showscript getarraysize(@votes) + " in favor", getcharid(3), SELF;
	break;
}
@motionend = 0;
showscript "Carried.", getcharid(3), AREA;
.@ap = 30 + 15 * callfunc("F_UniqueStep", 61779);
.@n = callfunc("F_UniqueAllies", 9, .@ally, .@gid);
for (.@i = 0; .@i < .@n; .@i++) {
	specialeffect2 EF_BLESSING, AREA, rid2name(.@gid[.@i]);
	healap .@ap, .@ally[.@i];
	bonus_script "{ bonus2 bAddClass,Class_All,15; bonus2 bMagicAddClass,Class_All,15; }", 30, 1|8|1024, 1, EFST_BLANK,
		.@ally[.@i];
}''', look=28314),
    Unique(61780, 'Whispering Campaign', 2503, 235, ['WM_REVERBERATION', 'TR_SOUNDBLEND', 'TR_METALIC_FURY'],
           "You didn't hear it from them.", unmade('garment', 'INT', 'DEX', 'SPL') + [
        ('Reverberation damage +100%', stronger(100, 'WM_REVERBERATION')),
        ('Sound Blend also marks up to 3 others within 4 cells of its target',
         'autobonus3 "{}",1000,1,"TR_SOUNDBLEND",EVENT:1;'),
        ('The next Reverberation makes them talk: 3 times in quick succession, Metallic Fury Lv 5 goes off on a marked '
         'monster within 9 cells of you', 'autobonus3 "{}",1000,1,"WM_REVERBERATION",EVENT:2;'),
    ], step='4 times', event='''if (getarg(1) == 2) {
	if (@rumor && gettimetick(0) < @rumorend) {
		@rumors = 3 + callfunc("F_UniqueStep", 61780);
		deltimer "Uniques::OnRumor";
		addtimer 300, "Uniques::OnRumor";
	}
	@rumor = 0;
	break;
}
@rumor = 1;
// As long as the marks last, 10 to 20 seconds.
@rumorend = gettimetick(0) + 5000 * ((@skilllevel + 3) / 2);
deletearray @marked;
@marked[0] = @skilltarget;
.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 4, 3, 0, .@gid, @skilltarget);
for (.@i = 0; .@i < .@n; .@i++) {
	uniquecast "TR_SOUNDBLEND", @skilllevel, .@gid[.@i];
	@marked[.@i + 1] = .@gid[.@i];
}''', labels='''// Whispering Campaign: one of those it reached passes it on.
OnRumor:
	getmapxy(.@map$, .@x, .@y);
	if (isdead() || !isequipped(61780))
		end;
	for (.@i = 0; .@i < getarraysize(@marked); .@i++) {
		if (!unitexists(@marked[.@i]))
			continue;
		getunitdata @marked[.@i], .@foe;
		if (.@foe[UMOB_HP] > 0 && distance(.@x, .@y, .@foe[UMOB_X], .@foe[UMOB_Y]) <= 9)
			.@gid[getarraysize(.@gid)] = @marked[.@i];
	}
	if (!getarraysize(.@gid))
		end;
	.@next = .@gid[rand(getarraysize(.@gid))];
	uniquecast "TR_METALIC_FURY", 5, .@next;
	if (--@rumors > 0)
		addtimer 300, "Uniques::OnRumor";
	end;''', look=2555),
    Unique(61781, 'Pressed Flower', 2220, 235, ['CD_DIVINUS_FLOS', 'CD_PNEUMATICUS_PROCELLA'],
           'It was a whole garden before somebody shut the book.', unmade('head', 'INT', 'DEX', 'SPL') + [
        ('Divinus Flos and Pneumaticus Procella damage +60%',
         stronger(60, 'CD_DIVINUS_FLOS', 'CD_PNEUMATICUS_PROCELLA')),
        ('Pneumaticus Procella keeps every Divinus Flos you cast into it, up to 5. When the storm blows itself out, or '
         'you cast a new one, they all come down again, one after the other, each on a monster in it',
         on_skills(['CD_PNEUMATICUS_PROCELLA'], 1) + '\n' + on_skills(['CD_DIVINUS_FLOS'], 2)),
    ], step='up to 7', event='''getmapxy(.@map$, .@x, .@y);
if (getarg(1) == 1) {
	@pressmap$ = .@map$;
	@pressx = @skillx;
	@pressy = @skilly;
	@pressend = gettimetick(0) + 12000;
	deltimer "Uniques::OnPressed";
	addtimer 1, "Uniques::OnPressed";	// what the last storm still holds
	addtimer 12000, "Uniques::OnPressed";
	break;
}
if (gettimetick(0) >= @pressend || .@map$ != @pressmap$ || distance(@pressx, @pressy, @skillx, @skilly) > 5)
	break;
if (@pressed < 5 + 2 * callfunc("F_UniqueStep", 61781)) {
	@pressed++;
	showscript "Pressed " + @pressed, getcharid(3), SELF;
}''', labels='''// Pressed Flower: what the storm held comes down, one by one.
OnPressed:
	@petals += @pressed;
	@pressed = 0;
	deltimer "Uniques::OnPetal";
OnPetal:
	getmapxy(.@map$, .@x, .@y);
	if (isdead() || !isequipped(61781) || .@map$ != @pressmap$)
		@petals = 0;
	if (@petals <= 0)
		end;
	@petals--;
	.@n = callfunc("F_UniqueFoes", @pressx, @pressy, 5, 20, 0, .@gid);
	if (.@n) {
		.@under = .@gid[rand(.@n)];
		uniquecast "CD_DIVINUS_FLOS", %s, .@under;
	}
	addtimer 250, "Uniques::OnPetal";
	end;''' % lv('CD_DIVINUS_FLOS'), look=5061),
    Unique(61782, 'Filibuster', 2403, 235, ['IQ_BLAZING_FLAME_BLAST', 'IQ_MASSIVE_F_BLASTER'],
           'Made for standing and talking.', unmade('shoes', 'STR', 'AGI', 'POW') + [
        ('Blazing Flame Blast and Massive Flame Blaster damage +80%',
         stronger(80, 'IQ_BLAZING_FLAME_BLAST', 'IQ_MASSIVE_F_BLASTER')),
        ("When you've used 5 Blazing Flame Blasts, or stop for 3 seconds before that, Massive Flame Blaster goes off "
         'around you once for each of them, for no AP', on_skills(['IQ_BLAZING_FLAME_BLAST'])),
    ], step='and once more', event='''@speech++;
showscript "Point " + @speech, getcharid(3), SELF;
deltimer "Uniques::OnSpeech";
addtimer @speech < 5 ? 3000 : 1, "Uniques::OnSpeech";''', labels='''// Filibuster: it has made its points.
OnSpeech:
	.@points = @speech + callfunc("F_UniqueStep", 61782);
	@speech = 0;
	if (isdead() || !isequipped(61782))
		end;
	for (.@i = 0; .@i < .@points; .@i++)
		uniquecast "IQ_MASSIVE_F_BLASTER", %s, getcharid(3);
	end;''' % lv('IQ_MASSIVE_F_BLASTER', 5), look=2425),
    Unique(61783, "Grandfather's Pendulum", 1360, 235, ['MT_POWERFUL_SWING', 'MT_MIGHTY_SMASH'],
           "It came off the clock in the hall. The clock hasn't noticed.", unmade('weapon', 'STR', 'AGI', 'POW') + [
        ('Powerful Swing and Mighty Smash damage +50% and no after-cast delay',
         stronger(50, 'MT_POWERFUL_SWING', 'MT_MIGHTY_SMASH')
         + ' bonus2 bSkillDelay,"MT_POWERFUL_SWING",-1000; bonus2 bSkillDelay,"MT_MIGHTY_SMASH",-700;'),
        ('Use the two by turns, and each of them strikes twice',
         'autobonus3 "{}",1000,1,"MT_POWERFUL_SWING",EVENT:1;\nautobonus3 "{}",1000,1,"MT_MIGHTY_SMASH",EVENT:2;'),
    ], step='Powerful Swing 3 times', event='''.@back = @swung + getarg(1) == 3;
@swung = getarg(1);
if (!.@back)
	break;
if (getarg(1) == 2) {
	uniquecast "MT_MIGHTY_SMASH", %s, getcharid(3);
	break;
}
for (.@i = callfunc("F_UniqueStep", 61783); .@i >= 0; .@i--)
	uniquecast "MT_POWERFUL_SWING", %s, @skilltarget;''' % (lv('MT_MIGHTY_SMASH'), lv('MT_POWERFUL_SWING'))),
    Unique(61784, 'Swept Under', 2405, 235, ['BO_EXPLOSIVE_POWDER'],
           "It's still there. Everybody knows it's still there.", unmade('shoes', 'STR', 'DEX', 'POW') + [
        ('Explosive Powder damage +60%', stronger(60, 'BO_EXPLOSIVE_POWDER')),
        ('Each Explosive Powder adds to a pile where you used the first one, up to 3. Use it 3 to 14 cells from the '
         'pile, and the pile goes off too, once for each, around the nearest monster within 3 cells of it',
         on_skills(['BO_EXPLOSIVE_POWDER'])),
    ], step='up to 4', event='''getmapxy(.@map$, .@x, .@y);
.@away = distance(@dustx, @dusty, .@x, .@y);
if (.@map$ != @dustmap$ || .@away > 14)
	@dust = 0;	// too far to count
else if (.@away >= 3) {
	for (; @dust > 0; @dust--) {
		.@gid = callfunc("F_UniqueNearest", @dustx, @dusty, 3, 0, 0);
		if (!.@gid)
			break;
		uniquecast "BO_EXPLOSIVE_POWDER", %s, .@gid;
	}
	@dust = 0;
}
if (!@dust) {
	@dustmap$ = .@map$;
	@dustx = .@x;
	@dusty = .@y;
}
if (@dust < 3 + callfunc("F_UniqueStep", 61784))
	@dust++;''' % lv('BO_EXPLOSIVE_POWDER'), look=2414),
    Unique(61785, 'Order of Business', 2220, 235, ['SHC_CROSS_SLASH', 'SHC_IMPACT_CRATER', 'SHC_ETERNAL_SLASH'],
           'Item one, item two, any objections.', unmade('head', 'STR', 'AGI', 'POW') + [
        ('Cross Slash, Impact Crater and Eternal Slash damage +80%',
         stronger(80, 'SHC_CROSS_SLASH', 'SHC_IMPACT_CRATER', 'SHC_ETERNAL_SLASH')),
        ('Use Cross Slash, then Impact Crater, then Eternal Slash, each within 5 seconds of the one '
         'before, and the Eternal Slash strikes 4 times',
         '\n'.join(on_skills([skill], n)
                   for n, skill in enumerate(['SHC_CROSS_SLASH', 'SHC_IMPACT_CRATER', 'SHC_ETERNAL_SLASH'], 1))),
    ], step='5 times', event='''.@item = getarg(1);
.@inorder = .@item == 1 || (.@item == @agenda + 1 && gettimetick(0) < @agendaend);
@agenda = .@inorder ? .@item : 0;
@agendaend = gettimetick(0) + 5000;
if (@agenda == 3) {
	for (.@i = 3 + callfunc("F_UniqueStep", 61785); .@i > 0; .@i--)
		uniquecast "SHC_ETERNAL_SLASH", %s, @skilltarget;
}''' % lv('SHC_ETERNAL_SLASH'), look=18572),
    Unique(61786, "Prodigal's Cuff", 2611, 235, ['ABC_CHASING_BREAK', 'ABC_CHASING_SHOT', 'ABC_HIT_AND_SLIDING'],
           'They always come back. Usually for money.', unmade('accessory', 'STR', 'AGI', 'POW') + [
        ('Chasing Break, Chasing Shot and Hit and Sliding damage +60%',
         stronger(60, 'ABC_CHASING_BREAK', 'ABC_CHASING_SHOT', 'ABC_HIT_AND_SLIDING')),
        ("After a Chasing Break or Chasing Shot you can't stay: Hit and Sliding at your level (at least Lv 3) takes "
         'you out, and the same Chasing Break or Chasing Shot brings you back in',
         on_skills(['ABC_CHASING_BREAK', 'ABC_CHASING_SHOT'])),
    ], step='and it strikes twice', event='''@prodigal = @skilltarget;
@prodigalskill = @skillused;
@prodigallv = @skilllevel;
@prodigalout = 0;
deltimer "Uniques::OnProdigal";
addtimer 150, "Uniques::OnProdigal";''', labels='''// Prodigal's Cuff: out, and in again.
OnProdigal:
	if (isdead() || !isequipped(61786))
		end;
	.@from = @prodigal;
	if (!@prodigalout) {
		@prodigalout = 1;
		uniquecast "ABC_HIT_AND_SLIDING", %s, .@from;
		addtimer 150, "Uniques::OnProdigal";
		end;
	}
	for (.@i = callfunc("F_UniqueStep", 61786); .@i >= 0; .@i--)
		uniquecast @prodigalskill, @prodigallv, .@from;
	end;''' % lv('ABC_HIT_AND_SLIDING', 3), look=2913),
    Unique(61787, 'Letter Opener', 1208, 235, ['SS_KUNAIWAIKYOKU', 'SS_KUNAIKAITEN', 'SS_KUNAIKUSSETSU'],
           'Return to sender.', unmade('weapon', 'STR', 'DEX', 'POW') + [
        ('Kunai - Distortion, Kunai - Rotation and Kunai - Refraction damage +40%',
         stronger(40, 'SS_KUNAIWAIKYOKU', 'SS_KUNAIKAITEN', 'SS_KUNAIKUSSETSU')),
        ('After each Kunai - Refraction, your last 2 Kunai - Distortions are thrown again, to where you threw them, if '
         "that's within 9 cells of you",
         'autobonus3 "{}",1000,1,"SS_KUNAIWAIKYOKU",EVENT:1;\nautobonus3 "{}",1000,1,"SS_KUNAIKUSSETSU",EVENT:2;'),
    ], step='your last 3', event='''getmapxy(.@map$, .@x, .@y);
if (@lettermap$ != .@map$) {
	deletearray @letterx;
	@lettermap$ = .@map$;
}
if (getarg(1) == 1) {
	for (.@i = 2; .@i > 0; .@i--) {
		@letterx[.@i] = @letterx[.@i - 1];
		@lettery[.@i] = @lettery[.@i - 1];
	}
	@letterx[0] = @skillx;
	@lettery[0] = @skilly;
	break;
}
for (.@i = 1 + callfunc("F_UniqueStep", 61787); .@i >= 0; .@i--) {
	if (@letterx[.@i] && distance(@letterx[.@i], @lettery[.@i], .@x, .@y) <= 9)
		uniquecastpos "SS_KUNAIWAIKYOKU", %s, @letterx[.@i], @lettery[.@i];
}''' % lv('SS_KUNAIWAIKYOKU', 5)),
    Unique(61788, 'Dance Card', 2611, 235, ['SS_KAGENOMAI'], 'Every line of it is taken.',
           unmade('accessory', 'STR', 'AGI', 'POW') + [
        ('Shadow Dance damage +50%', stronger(50, 'SS_KAGENOMAI')),
        ("You don't dance alone: each Shadow Dance is also danced around up to 3 party members within 7 cells of you, "
         "or, if there's nobody, around the nearest monster", on_skills(['SS_KAGENOMAI'])),
    ], step='twice', event='''.@n = callfunc("F_UniqueAllies", 7, .@ally, .@gid);
for (.@i = 0; .@i < .@n && getarraysize(.@partner) < 3; .@i++) {
	if (.@gid[.@i] != getcharid(3))
		.@partner[getarraysize(.@partner)] = .@gid[.@i];
}
if (!getarraysize(.@partner)) {
	getmapxy(.@map$, .@x, .@y);
	.@partner[0] = callfunc("F_UniqueNearest", .@x, .@y, 7, 0, 0);
	if (!.@partner[0])
		break;
}
for (.@turn = callfunc("F_UniqueStep", 61788); .@turn >= 0; .@turn--) {
	for (.@i = 0; .@i < getarraysize(.@partner); .@i++)
		uniquecast "SS_KAGENOMAI", %s, .@partner[.@i];
}''' % lv('SS_KAGENOMAI'), look=6933),
    Unique(61789, 'Quiet Zone', 2503, 235, ['NW_MAGAZINE_FOR_ONE', 'NW_THE_VIGILANTE_AT_NIGHT', 'NW_WILD_FIRE'],
           'Strictly enforced.', unmade('garment', 'DEX', 'AGI', 'CON') + [
        ('Magazine for One, The Vigilante at Night and Wild Fire damage +80%',
         stronger(80, 'NW_MAGAZINE_FOR_ONE', 'NW_THE_VIGILANTE_AT_NIGHT', 'NW_WILD_FIRE')),
        ('With a gatling gun or a shotgun, while a monster is within 3 cells of you, they fire twice and knock the '
         'monsters in that range back 3 cells, up to 12 of them. Bosses hold their ground',
         '\n'.join(on_skills([skill], n) for n, skill in enumerate(
             ['NW_MAGAZINE_FOR_ONE', 'NW_THE_VIGILANTE_AT_NIGHT', 'NW_WILD_FIRE'], 1))),
    ], step='within 5 cells', event='''.@gun = getiteminfo(getequipid(EQI_HAND_R), ITEMINFO_SUBTYPE);
if (.@gun != W_GATLING && .@gun != W_SHOTGUN)
	break;
getmapxy(.@map$, .@x, .@y);
.@near = 3 + 2 * callfunc("F_UniqueStep", 61789);
if (!callfunc("F_UniqueNearest", .@x, .@y, .@near, 0, 0))
	break;
if (getarg(1) == 1)
	uniquecast "NW_MAGAZINE_FOR_ONE", @skilllevel, @skilltarget;
else if (getarg(1) == 2)
	uniquecast "NW_THE_VIGILANTE_AT_NIGHT", @skilllevel, getcharid(3);
else
	uniquecastpos "NW_WILD_FIRE", @skilllevel, @skillx, @skilly;
.@n = callfunc("F_UniqueFoes", .@x, .@y, .@near, 12, 1, .@gid);
for (.@i = 0; .@i < .@n; .@i++) {
	getunitdata .@gid[.@i], .@foe;
	.@dx = (.@foe[UMOB_X] > .@x) - (.@foe[UMOB_X] < .@x);
	.@dy = (.@foe[UMOB_Y] > .@y) - (.@foe[UMOB_Y] < .@y);
	if (!.@dx && !.@dy)
		.@dx = 1;
	// As far as nothing is in the way.
	for (.@d = 1; .@d <= 3; .@d++) {
		if (!checkcell(.@map$, .@foe[UMOB_X] + .@d * .@dx, .@foe[UMOB_Y] + .@d * .@dy, cell_chkpass))
			break;
	}
	if (--.@d)
		unitwarp .@gid[.@i], "this", .@foe[UMOB_X] + .@d * .@dx, .@foe[UMOB_Y] + .@d * .@dy;
}''', look=2548),
    Unique(61790, 'Time Sheet', 2505, 235, ['SKE_RISING_SUN', 'SKE_RISING_MOON'],
           'The sun signs out. The moon signs in. Nobody gets a break.', unmade('garment', 'STR', 'AGI', 'POW') + [
        ('Rising Sun and Rising Moon damage +40%', stronger(40, 'SKE_RISING_SUN', 'SKE_RISING_MOON')),
        ('They work whole shifts: a Rising Sun that brings the Sunrise strikes 3 times and takes you straight to '
         'Sunset, and a Rising Moon that brings the Moonrise strikes 3 times and takes you straight to Moonset',
         'autobonus3 "{}",1000,1,"SKE_RISING_SUN",EVENT:1;\nautobonus3 "{}",1000,1,"SKE_RISING_MOON",EVENT:2;'),
    ], step='4 times', event='''// Rising Sun strikes before it moves the sky on, and Rising Moon after.
if (getarg(1) == 1)
	.@first = !getstatus(SC_RISING_SUN) && !getstatus(SC_NOON_SUN) && !getstatus(SC_SUNSET_SUN)
		&& !getstatus(SC_RISING_MOON) && !getstatus(SC_MIDNIGHT_MOON) && !getstatus(SC_SKY_ENCHANT);
else
	.@first = getstatus(SC_RISING_MOON);
if (!.@first)
	break;
for (.@i = 2 + callfunc("F_UniqueStep", 61790); .@i > 0; .@i--) {
	if (getarg(1) == 1)
		uniquecast "SKE_RISING_SUN", %s, @skilltarget;
	else
		uniquecast "SKE_RISING_MOON", %s, getcharid(3);
}''' % (lv('SKE_RISING_SUN'), lv('SKE_RISING_MOON')), look=2590),
    Unique(61791, 'Sole Beneficiary', 2220, 235,
           ['SOA_TALISMAN_OF_RED_PHOENIX', 'SOA_TALISMAN_OF_BLACK_TORTOISE', 'SOA_EXORCISM_OF_MALICIOUS_SOUL'],
           'They all have to go to somebody.', unmade('head', 'INT', 'DEX', 'SPL') + [
        ('Talisman of Red Phoenix, Talisman of Black Tortoise and Exorcism of Malicious Soul damage +80%',
         stronger(80, 'SOA_TALISMAN_OF_RED_PHOENIX', 'SOA_TALISMAN_OF_BLACK_TORTOISE',
                  'SOA_EXORCISM_OF_MALICIOUS_SOUL')),
        ('When you use both talismans, in either order, all of your souls come back to you for the next Exorcism of '
         'Malicious Soul',
         on_skills(['SOA_TALISMAN_OF_RED_PHOENIX'], 1) + '\n' + on_skills(['SOA_TALISMAN_OF_BLACK_TORTOISE'], 2)),
    ], step='when you use either talisman', event='''.@both = @kin + getarg(1) == 3 || callfunc("F_UniqueStep", 61791);
@kin = .@both ? 0 : getarg(1);
if (.@both)
	uniquecast "SOA_SOUL_GATHERING", 5, getcharid(3);''', look=5502),
    Unique(61792, 'Casting Vote', 2401, 235, ['HN_MEGA_SONIC_BLOW', *PAGES, *FORECAST], 'They vote with their feet.',
           unmade('shoes', 'STR', 'INT', 'POW') + [
        ("Mega Sonic Blow, Double Bowling Bash, Spiral Pierce Max, Shield Chain Rush, Meteor Storm Buster, Jupitel "
         "Thunderstorm, Jack Frost Nova, Hell's Drive, Ground Gravitation and Napalm Vulcan Strike damage +40%",
         stronger(40, 'HN_MEGA_SONIC_BLOW', *PAGES, *FORECAST)),
        ('For 5 seconds after one of the four weapon skills, your next spell from the other six has no cast time',
         'if (@ballot) { %s }\n' % at_once(*FORECAST)
         + on_skills(['HN_MEGA_SONIC_BLOW', *PAGES], 1)),
        ('After one of the six spells, your next 3 weapon skills strike twice', on_skills(FORECAST, 2)),
    ], step='your next 4', event='''if (getarg(1) == 2) {
	@votesleft = 3 + callfunc("F_UniqueStep", 61792);
	deltimer "Uniques::OnBallot";
	.@ballot = 0;
} else {
	if (@votesleft > 0) {
		@votesleft--;
		uniquecast @skillused, @skilllevel, @skilltarget;
	}
	deltimer "Uniques::OnBallot";
	addtimer 5000, "Uniques::OnBallot";
	.@ballot = 1;
}
if (.@ballot != @ballot) {
	@ballot = .@ballot;
	recalculatestat;
}''', labels='''// Casting Vote: the spells take their time again.
OnBallot:
	@ballot = 0;
	recalculatestat;
	end;''', look=2423),
    Unique(61793, 'Bottomless Cup', 2611, 235, ['SH_KI_SUL_WATER_SPRAYING', 'SH_HOWLING_OF_CHUL_HO'],
           'Nobody has seen the bottom. Several have looked.', unmade('accessory', 'STR', 'INT', 'POW') + [
        ('Kisul Water Spraying has no cast time and 0.5 seconds less after-cast delay',
         at_once('SH_KI_SUL_WATER_SPRAYING') + ' bonus2 bSkillDelay,"SH_KI_SUL_WATER_SPRAYING",-500;'),
        ('Howling of Chulho damage +100%', stronger(100, 'SH_HOWLING_OF_CHUL_HO')),
        ('Whoever Kisul Water Spraying leaves at full HP spills over, you or a party member within 8 cells: Howling of '
         'Chulho at your level (at least Lv 3) goes off around them',
         on_skills(['SH_KI_SUL_WATER_SPRAYING'])),
    ], step='at 80% of their HP or more', event='''.@full = 100 - 20 * callfunc("F_UniqueStep", 61793);
.@n = callfunc("F_UniqueAllies", 8, .@ally, .@gid);
for (.@i = 0; .@i < .@n; .@i++) {
	if (readparam(Hp, .@ally[.@i]) * 100 >= readparam(MaxHp, .@ally[.@i]) * .@full)
		uniquecast "SH_HOWLING_OF_CHUL_HO", %s, .@gid[.@i];
}''' % lv('SH_HOWLING_OF_CHUL_HO', 3), look=28355),
    # House Rules', from the House (npc/custom/house_rules.txt).
    Unique(61794, 'Loaded Dice', 2611, 235, [], 'Both of them. The other hand is for the hat.', [
        ('All stats +14, ATK +14%, MATK +14%', 'bonus bAllStats,14; bonus bAtkRate,14; bonus bMatkRate,14;'),
        ('Every 10 seconds of a fight, you throw two dice. Until the next throw, each spot on the higher one adds 5% to the '
         'damage you do, and each spot on the lower one takes 2% off the damage done to you. A pair counts twice',
         'autobonus "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
        (None, 'if (@dicehigh) { .@pair = 1 + (@dicehigh == @dicelow); '
               '.@each = 5 + (getrefine() >= 15 ? 1 : 0); '
               'bonus2 bAddClass,Class_All,.@each * .@pair * @dicehigh; '
               'bonus2 bMagicAddClass,Class_All,.@each * .@pair * @dicehigh; '
               'bonus2 bSubClass,Class_All,2 * .@pair * @dicelow; }'),
        ('Max HP +3300', 'bonus bMaxHP,3300;'),
    ], step='6% for each spot on the higher one', event='''.@now = gettimetick(0);
if (.@now < @dicenext)
	break;
@dicenext = .@now + 10000;
.@one = rand(1, 6);
.@other = rand(1, 6);
@dicehigh = max(.@one + 0, .@other + 0);
@dicelow = min(.@one + 0, .@other + 0);
recalculatestat;
specialeffect2 EF_STEAL;
showscript @dicehigh + " and " + @dicelow + (@dicehigh == @dicelow ? "! A pair!" : "."), getcharid(3), AREA;''',
        jobs='all', exclusive=True),
    # Thor Military Base's, from General Muster (npc/custom/thor_base.txt).
    Unique(61795, 'Marching Orders', 2405, 235, [], "Go, they say. They don't say where.", [
        ('All stats +14, ATK +14%, MATK +14%', 'bonus bAllStats,14; bonus bAtkRate,14; bonus bMatkRate,14;'),
        ('Every 12 seconds of a fight you get an order: HALT (stand still for 2 seconds), MARCH (walk 4 cells), FALL IN '
         '(hit something within 3 cells) or, if your weapon or your skills reach that far, FALL OUT (hit something 5 or '
         'more cells away). Carry it out within 5 seconds, and you do 20% more damage for 10 seconds. From the third in a '
         'row on, 30%',
         'autobonus "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
        ('Max HP +3300, movement speed +10%', 'bonus bMaxHP,3300; bonus bSpeedRate,10;'),
    ], step='25%, and 38% from the third on', event='''if (getunittype(@hittarget) != BL_MOB)
	break;
getunitdata @hittarget, .@foe;
getmapxy(.@map$, .@x, .@y);
.@away = distance(.@x, .@y, .@foe[UMOB_X], .@foe[UMOB_Y]);
if (.@away >= 5)
	@marchfar = gettimetick(0) + 60000;	// so FALL OUT can be met
if ((@marchorder == 3 && .@away <= 3) || (@marchorder == 4 && .@away >= 5))
	@marchdone = true;
@marchfight = gettimetick(0) + 5000;
if (!@marchon) {
	@marchon = true;
	addtimer 500, "Uniques::OnMarchingOrder";
}''', labels='''// Marching Orders: the next order, or whether the last one has been carried out.
OnMarchingOrder:
	@marchon = false;
	.@now = gettimetick(0);
	if (!isequipped(61795) || isdead() || .@now >= @marchfight) {
		@marchorder = 0;
		@marchrow = 0;
		end;
	}
	@marchon = true;
	addtimer 500, "Uniques::OnMarchingOrder";
	getmapxy(.@map$, .@x, .@y);
	.@went = distance(.@x, .@y, @marchx, @marchy);
	@marchx = .@x;
	@marchy = .@y;
	if (!@marchorder) {
		if (.@now < @marchnext)
			end;
		.@far = .@now < @marchfar;
		.@weapon = getequipid(EQI_HAND_R);
		if (.@weapon > 0)
			.@far |= getiteminfo(.@weapon, ITEMINFO_RANGE) >= 5;
		@marchorder = rand(1, 3 + .@far);
		@marchnext = .@now + 12000;
		@marchend = .@now + 5000;
		@marchstill = .@now;
		@marchsteps = 0;
		@marchdone = false;
		setarray .@order$[1], "HALT! (Stand still for 2 seconds)", "MARCH! (Walk 4 cells)",
			"FALL IN! (Hit something within 3 cells)", "FALL OUT! (Hit something 5 or more cells away)";
		showscript .@order$[@marchorder], getcharid(3), SELF;
		dispbottom .@order$[@marchorder], 0xFFE070;
		end;
	}
	@marchsteps += .@went;
	if (.@went)
		@marchstill = .@now;
	if ((@marchorder == 1 && .@now - @marchstill >= 2000) || (@marchorder == 2 && @marchsteps >= 4))
		@marchdone = true;
	if (@marchdone) {
		@marchorder = 0;
		@marchrow++;
		.@up = callfunc("F_UniqueStep", 61795);
		.@more = @marchrow < 3 ? 20 + 5 * .@up : 30 + 8 * .@up;
		bonus_script "{ bonus2 bAddClass,Class_All," + .@more + "; bonus2 bMagicAddClass,Class_All," + .@more + "; }",
			10, 1|8|1024, 1;
		specialeffect2 EF_CONCENTRATION;
		showscript "Carried out! " + @marchrow + " in a row.", getcharid(3), SELF;
	} else if (.@now >= @marchend) {
		@marchorder = 0;
		@marchrow = 0;
		showscript "Too late.", getcharid(3), SELF;
	}
	end;''', jobs='all', exclusive=True, look=2411),
    # Evenfall's, from the Weathercock (npc/custom/evenfall.txt). evening.cpp is what bFromBehind does.
    Unique(61796, 'Fair-Weather Friend', 2611, 255, [], "It's always behind you. As long as the sun's out.", [
        ('All stats +15, ATK +15%, MATK +15%', 'bonus bAllStats,15; bonus bAtkRate,15; bonus bMatkRate,15;'),
        ("25% more damage to monsters that aren't facing you. They turn to whoever they fight, unless they're pinned or "
         "stunned", 'bonus bFromBehind,getrefine() >= 15 ? 30 : 25;'),
        ('Max HP +3500', 'bonus bMaxHP,3500;'),
    ], step='30% more', jobs='all', exclusive=True),
    # The Hammermill's, from either of the sisters on the millstone (npc/custom/hammermill.txt). struck.cpp is what Struck
    # and bStruckRate do.
    Unique(61797, 'Work Song', 2220, 255, [], "You can't get it out of your head. Neither could they.", [
        ('All stats +15, ATK +15%, MATK +15%', 'bonus bAllStats,15; bonus bAtkRate,15; bonus bMatkRate,15;'),
        ('When you use three different skills in a row, a hammer comes down where the third one lands, and monsters within '
         '2 cells of it are Struck for 6 seconds, with no RES or MRES. Once every 10 seconds',
         'autobonus3 "{}",1000,1,0,EVENT;'),
        ('15% more damage to Struck monsters', 'bonus bStruckRate,15;'),
        ('Max HP +3500', 'bonus bMaxHP,3500;'),
    ], step='once every 6 seconds', event='''.@now = gettimetick(0);
if (.@now < @hammernext)
	break;
if (.@now >= @verseend || @skillused == @verseone || @skillused == @versetwo) {
	@verseone = @skillused;
	@versetwo = 0;
} else if (!@versetwo)
	@versetwo = @skillused;
else {
	@hammernext = .@now + 10000 - 4000 * callfunc("F_UniqueStep", 61797);
	@verseone = @versetwo = 0;
	.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 2, 20, 0, .@gid);
	for (.@i = 0; .@i < .@n; .@i++) {
		sc_start SC_STRUCK, 6000, 1, 10000, SCSTART_NOAVOID, .@gid[.@i];
		specialeffect EF_EARTHHIT, AREA, .@gid[.@i];
	}
	soundeffect "black_hammerfall.wav", 0;
	showscript "And THREE!", getcharid(3), AREA;
	break;
}
@verseend = .@now + 10000;
showscript @versetwo ? "And two" : "One", getcharid(3), SELF;''', jobs='all', exclusive=True),
    # The Small Country's, from Mouser (npc/custom/small_country.txt)
    Unique(61798, 'Soft Paws', 2415, 255, [], "You can't hear them. That's what they're for.", [
        ('All stats +15, ATK +15%, MATK +15%', 'bonus bAllStats,15; bonus bAtkRate,15; bonus bMatkRate,15;'),
        ('A skill that you use 10 or more cells from where you used the last one is a pounce: monsters within 3 cells of where '
         'it lands are Struck for 6 seconds, with no RES or MRES, and you do 30% more damage for 4 seconds. Once every 5 '
         'seconds', 'autobonus3 "{}",1000,1,0,EVENT;'),
        ('Max HP +3500, movement speed +10%', 'bonus bMaxHP,3500; bonus bSpeedRate,10;'),
    ], step='40% more', event='''.@now = gettimetick(0);
getmapxy(.@map$, .@x, .@y);
.@ran = .@map$ == @pawsmap$ ? distance(.@x, .@y, @pawsx, @pawsy) : 0;
@pawsmap$ = .@map$;
@pawsx = .@x;
@pawsy = .@y;
if (.@ran < 10 || .@now < @pawsnext)
	break;
@pawsnext = .@now + 5000;
.@more = 30 + 10 * callfunc("F_UniqueStep", 61798);
bonus_script "{ bonus2 bAddClass,Class_All," + .@more + "; bonus2 bMagicAddClass,Class_All," + .@more + "; }", 4,
	1|8|1024, 1;
.@n = callfunc("F_UniqueFoes", @skillx, @skilly, 3, 20, 0, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_STRUCK, 6000, 1, 10000, SCSTART_NOAVOID, .@gid[.@i];
specialeffect2 EF_CONCENTRATION;
showscript "Pounce!", getcharid(3), SELF;''', jobs='all', exclusive=True),
    # The hilltop's, from The End (npc/custom/last_anvil.txt)
    Unique(61800, 'Happily Ever After', 2305, 255, [], "It doesn't say what happened next. That's the good part.", [
        ('All stats +15, ATK +15%, MATK +15%', 'bonus bAllStats,15; bonus bAtkRate,15; bonus bMatkRate,15;'),
        ('When you kill the last monster within 9 cells of you, you do 40% more damage and move 25% faster for 10 seconds', None),
        ('Max HP +3500', 'bonus bMaxHP,3500;'),
    ], step='for 15 seconds', kill='''getmapxy(.@here$, .@ownx, .@owny);
if (callfunc("F_UniqueFoes", .@ownx, .@owny, 9, 1, 0, .@left, killedgid) == 0) {
	bonus_script "{ bonus2 bAddClass,Class_All,40; bonus2 bMagicAddClass,Class_All,40; bonus bSpeedRate,25; }",
		10 + 5 * callfunc("F_UniqueStep", 61800), 1|8|1024, 1;
	specialeffect2 EF_ANGELUS;
	showscript "The end.", getcharid(3), SELF;
}''', jobs='all', exclusive=True, look=2338),
    # The Smithy's, from Odds and Ends (npc/custom/smithy.txt). The sets' own scripts count it (QUILT_COUNTS in build.py).
    Unique(61799, 'Crazy Quilt', 2505, 255, [], "There's a piece of everything in it. Some of them are still looking for the "
           "rest.", [
        ('All stats +15, ATK +15%, MATK +15%', 'bonus bAllStats,15; bonus bAtkRate,15; bonus bMatkRate,15;'),
        ('Counts as one more piece of every set you wear a piece of, shadow gear too', None),
        ('5% more damage for every full set you wear', None),
        ('Max HP +3500', 'bonus bMaxHP,3500;'),
    ], step='two more pieces', jobs='all', exclusive=True),
    # A Table for Twelve's, from The Entertainment (npc/custom/supper.txt)
    Unique(61801, 'Napkin Ring', 2611, 255, [], "There's a name in it. It isn't yours, but they'd like you to have it.", [
        ('All stats +15, ATK +15%, MATK +15%', 'bonus bAllStats,15; bonus bAtkRate,15; bonus bMatkRate,15;'),
        ('Every 6 seconds of a fight, the next of four courses comes. The soup gives you back 15% of your HP and SP. The '
         'fish takes 30% off the damage done to you, and the roast adds 50% to the damage you do, until the next one. The '
         'pudding is all three',
         'autobonus "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
        (None, 'if (@napkin == 2 || @napkin == 4) bonus2 bSubClass,Class_All,30; '
               'if (@napkin >= 3) { .@more = getrefine() >= 15 ? 60 : 50; '
               'bonus2 bAddClass,Class_All,.@more; bonus2 bMagicAddClass,Class_All,.@more; }'),
        ('Max HP +3500', 'bonus bMaxHP,3500;'),
    ], step='the roast adds 60%', event='''.@now = gettimetick(0);
if (.@now < @napkinnext)
	break;
// The meal starts over once a fight has been over for a while.
@napkin = .@now < @napkinnext + 10000 ? @napkin % 4 + 1 : 1;
@napkinnext = .@now + 6000;
recalculatestat;
if (@napkin == 1 || @napkin == 4)
	percentheal 15, 15;
setarray .@course$[1], "Soup.", "Fish.", "The roast!", "Pudding!";
specialeffect2 @napkin < 3 ? EF_HEAL : EF_CONCENTRATION;
showscript .@course$[@napkin], getcharid(3), SELF;''', jobs='all', exclusive=True, look=2601),
    # Bagot Laboratory's, from The Remainder (npc/custom/bagot_lab.txt). Its hits come back in src/map/echo.cpp.
    Unique(61802, 'Second Look', 2224, 255, [], "Whatever it was, it's worth looking at again. From farther away.", [
        ('All stats +15, ATK +15%, MATK +15%', 'bonus bAllStats,15; bonus bAtkRate,15; bonus bMatkRate,15;'),
        ('Of every ten hits that you land on monsters, the hardest one lands once more for 200% of its damage, on the '
         'tenth one\'s target and everything next to it', 'bonus bSecondLook,getrefine() >= 15 ? 250 : 200;'),
        ('Max HP +3500', 'bonus bMaxHP,3500;'),
    ], step='250% of its damage', jobs='all', exclusive=True, look=2224),
    # The villains', from their drawings (npc/custom/as_meant.txt). What they do is in src/map/meant.cpp.
    Unique(61803, 'Hall Light', 2611, 255, [], 'Somebody left it on for you.', [
        ('All stats +15, ATK +15%, MATK +15%', 'bonus bAllStats,15; bonus bAtkRate,15; bonus bMatkRate,15;'),
        ('Every 5 steps you leave a light behind you, three of them at most. Monsters that stand in one take 40% more damage '
         'from you', 'bonus bLanterns,getrefine() >= 15 ? 50 : 40;'),
        ('Max HP +3500', 'bonus bMaxHP,3500;'),
    ], step='monsters in a light take 50% more', jobs='all', exclusive=True, look=2976),
    Unique(61804, 'Fair Share', 2235, 255, [], 'Twelve points, and all of them are the same height. He measured.', [
        ('All stats +15, ATK +15%, MATK +15%', 'bonus bAllStats,15; bonus bAtkRate,15; bonus bMatkRate,15;'),
        ('Whenever you hit a monster, the ones within 4 cells of it that were left out take 60% of that damage as well',
         'bonus bEvenShare,getrefine() >= 15 ? 75 : 60;'),
        ('Max HP +3500', 'bonus bMaxHP,3500;'),
    ], step='they take 75% of it', jobs='all', exclusive=True),
    Unique(61805, 'Oilskin', 2505, 255, [], "It doesn't keep the water out. It makes it wait.", [
        ('All stats +15, ATK +15%, MATK +15%', 'bonus bAllStats,15; bonus bAtkRate,15; bonus bMatkRate,15;'),
        ('Half of the damage that monsters do to you is held back for up to 5 seconds, and then all of it lands at once. If '
         "you kill something in that time, what's held back hits the monsters within 5 cells of the corpse instead, 200 times "
         'over', 'bonus bPutOff,getrefine() >= 15 ? 60 : 50;'),
        ('Max HP +3500', 'bonus bMaxHP,3500;'),
    ], step='60% of the damage is held back', jobs='all', exclusive=True),
    Unique(61806, 'Reading Glasses', 2203, 255, [], "You've met before. You know how this one ends.", [
        ('All stats +15, ATK +15%, MATK +15%', 'bonus bAllStats,15; bonus bAtkRate,15; bonus bMatkRate,15;'),
        ('You do 10% more damage to a monster for each level of Mastery you have on it in the bestiary, up to 40% at Mastery IV',
         'bonus bByHeart,getrefine() >= 15 ? 12 : 10;'),
        ('Max HP +3500', 'bonus bMaxHP,3500;'),
    ], step='12% for each level, up to 48%', jobs='all', exclusive=True),
    Unique(61807, 'Door Knocker', 2611, 255, [], 'Three times, and then you wait. It costs nothing.', [
        ('All stats +15, ATK +15%, MATK +15%', 'bonus bAllStats,15; bonus bAtkRate,15; bonus bMatkRate,15;'),
        ("You do 30% more damage to monsters that haven't hurt you in the last 10 seconds",
         'bonus bUnhurt,getrefine() >= 15 ? 38 : 30;'),
        ('Max HP +3500', 'bonus bMaxHP,3500;'),
    ], step='they take 38% more', jobs='all', exclusive=True, look=2976),
    # Gallows Heath (npc/custom/gallows_heath.txt): Sexton Mabry makes the circlet and the axe from what the Barrow King
    # and the Headless Rider always leave, and the ribbon and the shovel are Widow Hatchell's and Lark's thanks.
    Unique(61808, 'Barrow Circlet', 2232, 76, [], "Part of it was a king's. The rest is wire.", [
        ('VIT +3, INT +3', 'bonus bVit,3; bonus bInt,3;'),
        ('ATK +4%, MATK +4%', 'bonus bAtkRate,4; bonus bMatkRate,4;'),
        ('Damage taken from Undead monsters -10%', 'bonus2 bSubRace,RC_Undead,10;'),
        ("When hit, 8% chance for the Barrow King's guard to step in for 5 seconds: DEF +40 and MDEF +15",
         'autobonus2 "{ bonus bDef,40; bonus bMdef,15; }",80,5000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_GUARD; }";'),
    ], [(1, 900, 1800), (2, 160, 320), (21, 10, 16)], exclusive=True),
    Unique(61809, 'Severance', 1361, 77, [], 'Forty years of service, and this is what they gave him.', [
        ('STR +5, VIT +2', 'bonus bStr,5; bonus bVit,2;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Damage against Undead and Demi-Human monsters +12%',
         'bonus2 bAddRace,RC_Undead,12; bonus2 bAddRace,RC_DemiHuman,12;'),
        ('Attacks have an 8% chance to raise the axe for 5 seconds: Critical +25 and critical damage +15%',
         'autobonus "{ bonus bCritical,25; bonus bCritAtkRate,15; }",80,5000,BF_WEAPON,"{ specialeffect2 '
         'EF_TWOHANDQUICKEN; }";'),
    ], [(3, 12, 24), (17, 60, 120), (24, 11, 22)], exclusive=True, look=1369),
    Unique(61810, "Hatchell's Ribbon", 2603, 74, [], 'Washed, for once.', [
        ('DEX +2, VIT +2', 'bonus bDex,2; bonus bVit,2;'),
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ('Damage taken from Undead monsters -8%', 'bonus2 bSubRace,RC_Undead,8;'),
        ("The nooses on Gallows Heath don't catch you", None),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)], exclusive=True, look=2208),
    Unique(61811, "Lark's Shovel", 1513, 74, [], 'For filling in. Mostly.', [
        ('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;'),
        ('ATK +10%, MATK +10%', 'bonus bAtkRate,10; bonus bMatkRate,10;'),
        ('Damage against Undead monsters +12%', 'bonus2 bAddRace,RC_Undead,12; bonus2 bMagicAddRace,RC_Undead,12;'),
        ('Kills have a 20% chance to turn up 3 to 6 zeny per level of the monster', None),
    ], [(3, 12, 24), (6, 12, 24), (17, 60, 120)],
        kill='if (rand(10000) < 20 * .@drop)\n\tZeny += rand(3, 6) * getmonsterinfo(killedrid, MOB_LV);', exclusive=True,
        look=6381),
    # Cauldron Moor (npc/custom/cauldron_moor.txt): Grandam Sourdock drops her ladle.
    Unique(61812, "Sourdock's Ladle", 1513, 77, [], "Don't lick it.", [
        ('STR +4, INT +4', 'bonus bStr,4; bonus bInt,4;'),
        ('ATK +11%, MATK +11%', 'bonus bAtkRate,11; bonus bMatkRate,11;'),
        ("Once a minute, an attack stirs up one of the moor's brews for 20 seconds: movement speed +25% and ASPD +10%, "
         'or damage taken -12%, or 2% of Max HP every 2 seconds',
         'autobonus "{}",1000,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(3, 12, 24), (6, 12, 24), (17, 60, 120)],
        event='''if (gettimetick(2) >= @ladle) {
	@ladle = gettimetick(2) + 60;
	setarray .@brew$, "bonus bSpeedRate,25; bonus bAspdRate,10;", "bonus2 bSubClass,Class_All,12;",
		"bonus2 bRegenPercentHP,2,2000;";
	setarray .@say$, "Red: you're quicker.", "Violet: you're harder to hurt.", "Green: you mend.";
	setarray .@color, 0xFF7060, 0xC080FF, 0x80E080;
	.@k = rand(3);
	bonus_script "{ " + .@brew$[.@k] + " }", 20, 1|8|1024, 1;
	specialeffect2 EF_BUBBLE;
	dispbottom "Sourdock's Ladle stirs. " + .@say$[.@k], .@color[.@k];
}''', exclusive=True, look=737),
    # The Weeping Fields (npc/custom/weeping_fields.txt): Keeper Isaura makes the cloak and the lantern after The Unburied,
    # the nail is Corran's thanks and the shawl Hester's.
    Unique(61813, 'Black Dog Cloak', 2505, 77, [], "It's a good dog. It only looks like that.", [
        ('AGI +3, Max HP +7%', 'bonus bAgi,3; bonus bMaxHPrate,7;'),
        ('Damage taken from Undead and Demon monsters -10%',
         'bonus2 bSubRace,RC_Undead,10; bonus2 bSubRace,RC_Demon,10;'),
        ('When hit, 8% chance that it was only your shadow: damage taken -25% for 4 seconds',
         'autobonus2 "{ bonus2 bSubClass,Class_All,25; }",80,4000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_FOOT3; }";'),
    ], [(1, 900, 1800), (4, 12, 24), (21, 10, 16)], exclusive=True, look=7161),
    Unique(61814, 'Mire-Light Lantern', 2603, 78, [], "Isaura doesn't approve of it.", [
        ('INT +3, DEX +3', 'bonus bInt,3; bonus bDex,3;'),
        ('ATK +7%, MATK +7%', 'bonus bAtkRate,7; bonus bMatkRate,7;'),
        ("Kills have a 30% chance to make it flicker: the nearest monster within 10 cells that isn't fighting comes to you", None),
    ], [(6, 12, 24), (7, 12, 24), (17, 60, 120)], kill='if (rand(100) < 30)\n\tcallfunc "F_LanternCalls";', exclusive=True,
        look=1041),
    Unique(61815, "Corran's Coffin Nail", 2603, 74, [], "Nobody's ever come back out.", [
        ('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;'),
        ('ATK +6%, MATK +6%', 'bonus bAtkRate,6; bonus bMatkRate,6;'),
        ('Attacks have an 8% chance to nail the target to the ground for 2 seconds',
         'autobonus "{}",80,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(3, 12, 24), (6, 12, 24), (17, 60, 120)],
        event='if (getunittype(@hittarget) != BL_MOB)\n'
              '\tend;\n'
              'sc_start SC_STOP, 2000, 1, 10000, SCSTART_NONE, @hittarget;', exclusive=True, look=13069),
    Unique(61816, "Hester's Shawl", 2505, 74, [], "She's been too warm in it for a year.", [
        ('VIT +3, Max HP +6%', 'bonus bVit,3; bonus bMaxHPrate,6;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('When hit below 40% HP, it wraps itself around you for 8 seconds, at most once a minute: damage taken -30%',
         'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)],
        event='''if (gettimetick(2) >= @shawl && Hp * 5 < MaxHp * 2) {
	@shawl = gettimetick(2) + 60;
	bonus_script "{ bonus2 bSubClass,Class_All,30; }", 8, 1|8|1024, 1;
	specialeffect2 EF_GUARD;
}''', exclusive=True, look=2518),
    # The Nameless Shore (npc/custom/nameless_shore.txt): the epitaph is Orla's thanks for Proper Graves and the net Old
    # Ned's. Orla makes the dagger from Inkmaw's beaks and the boathook from the Bosun's whistles.
    Unique(61817, 'The Short Epitaph', 2603, 78, [], 'People will put the whole winter on a stone, if you let them.', [
        ('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;'),
        ('ATK +6%, MATK +6%', 'bonus bAtkRate,6; bonus bMatkRate,6;'),
        ('A kill writes down that kind of monster for 30 seconds: damage against it +15%', None),
    ], [(3, 12, 24), (6, 12, 24), (17, 60, 120)],
        kill='bonus_script "{ bonus2 bAddDamageClass," + killedrid + ",15; bonus2 bAddMagicDamageClass," + killedrid + '
             '",15; }", 30, 1|8|1024, 1;', exclusive=True, look=7333),
    Unique(61818, "Ned's Net", 2505, 78, [], 'Eleven years of knots, and one new one.', [
        ('VIT +3, Max HP +6%', 'bonus bVit,3; bonus bMaxHPrate,6;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('When hit, 8% chance to throw itself: every monster within 3 cells that can walk is caught for 2 seconds',
         'autobonus2 "{}",80,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)],
        event='''getmapxy .@m$, .@x, .@y, BL_PC;
.@n = callfunc("F_UniqueFoes", .@x, .@y, 3, 20, 1, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_STOP, 2000, 1, 10000, SCSTART_NONE, .@gid[.@i];
specialeffect2 EF_BOTTOM_SPIDER;''', exclusive=True, look=1025),
    Unique(61819, 'Inkstained Dagger', 1219, 79, [], "It writes, if you're quick.", [
        ('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;'),
        ('ATK +11%, MATK +11%', 'bonus bAtkRate,11; bonus bMatkRate,11;'),
        ('Once a minute, an attack sprays ink: for 10 seconds, every monster within 4 cells is blinded and you deal 15% '
         'more damage', 'autobonus "{}",1000,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(3, 12, 24), (6, 12, 24), (17, 60, 120)],
        event='''if (gettimetick(2) < @inkdagger)
	end;
@inkdagger = gettimetick(2) + 60;
getmapxy .@m$, .@x, .@y, BL_PC;
.@n = callfunc("F_UniqueFoes", .@x, .@y, 4, 20, 0, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_BLIND, 10000, 1, 10000, SCSTART_NONE, .@gid[.@i];
bonus_script "{ bonus2 bAddClass,Class_All,15; bonus2 bMagicAddClass,Class_All,15; }", 10, 1|8|1024, 1;
specialeffect2 EF_DARKBREATH;''', exclusive=True),
    Unique(61820, "Crake's Boathook", 1407, 80, [], 'He only ever wanted everybody back on board.', [
        ('STR +4, VIT +3', 'bonus bStr,4; bonus bVit,3;'),
        ('ATK +13%', 'bonus bAtkRate,13;'),
        ('Damage against Undead and Fish monsters +10%', 'bonus2 bAddRace,RC_Undead,10; bonus2 bAddRace,RC_Fish,10;'),
        ('Attacks have a 10% chance to haul the farthest monster within 9 cells to your side',
         'autobonus "{}",100,1,BF_WEAPON,EVENT;'),
    ], [(3, 12, 24), (17, 60, 120), (5, 12, 24)],
        event='''getmapxy .@m$, .@x, .@y, BL_PC;
.@n = callfunc("F_UniqueFoes", .@x, .@y, 9, 50, 1, .@gid);
for (.@i = 0; .@i < .@n; .@i++) {
	getunitdata .@gid[.@i], .@foe;
	.@away = distance(.@x, .@y, .@foe[UMOB_X], .@foe[UMOB_Y]);
	if (.@away > .@far) {
		.@far = .@away;
		.@hooked = .@gid[.@i];
	}
}
if (.@far < 3)
	end;
unitslide .@hooked, .@x + rand(-1, 1), .@y + rand(-1, 1);
unitattack .@hooked, getcharid(3);''', exclusive=True, look=1421, stats={'Attack': 170}),
    # Drowner's Ford (npc/custom/drowners_ford.txt): only the Toll-Keeper has it.
    Unique(61821, 'The First Obol', 2603, 80, [], "He never spent it. He was saving it for the way back.", [
        ('Max HP +7%', 'bonus bMaxHPrate,7;'),
        ('ATK +6%, MATK +6%', 'bonus bAtkRate,6; bonus bMatkRate,6;'),
        ('When hit below 40% HP, one Ferry Obol from your bag buys back 30% of your Max HP, at most once every 20 seconds',
         'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
        ("Deep water at Drowner's Ford doesn't slow you or drain your HP", None),
    ], [(3, 12, 24), (6, 12, 24), (17, 60, 120)],
        event='''if (Hp * 5 < MaxHp * 2 && gettimetick(2) >= @firstobol && countitem(60882)) {
	@firstobol = gettimetick(2) + 20;
	delitem 60882, 1;
	percentheal 30, 0;
	specialeffect2 EF_HEAL2;
	showscript "Paid!", getcharid(3);
}''', exclusive=True, look=671),
    # The Ashen Cathedral (npc/custom/ashen_cathedral.txt): the beads are Sister Ilse's thanks for Holy Ground and the
    # box is Brother Tam's. She makes the other three from what the Pyre Abbot, the Bellwarden and the Ash Bishop leave.
    Unique(61822, "Ilse's Prayer Beads", 2603, 78, [], "One for each of them. She's had to start again twice.", [
        ('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;'),
        ('Damage against Undead monsters +8%', 'bonus2 bAddRace,RC_Undead,8; bonus2 bMagicAddRace,RC_Undead,8;'),
        ('When hit, 10% chance to stand on holy ground for 6 seconds: damage taken from Undead and Demon monsters -20%',
         'autobonus2 "{}",100,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)],
        event='''bonus_script "{ bonus2 bSubRace,RC_Undead,20; bonus2 bSubRace,RC_Demon,20; }", 6, 1|8|1024, 1;
specialeffect2 EF_HOLYHIT;''', exclusive=True, look=2608),
    Unique(61823, "Tam's Reliquary Box", 2103, 78, [], "There was a saint in it. He's out now.", [
        ('VIT +3, Max HP +6%', 'bonus bVit,3; bonus bMaxHPrate,6;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('A kill opens the box for 5 seconds: damage +12%', None),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)],
        kill='bonus_script "{ bonus2 bAddClass,Class_All,12; bonus2 bMagicAddClass,Class_All,12; }", 5, 1|8|1024, 1;',
        exclusive=True),
    Unique(61824, 'Rosary of Cinders', 2603, 80, [], "It's still warm. He counted very fast.", [
        ('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;'),
        ('ATK +7%, MATK +7%', 'bonus bAtkRate,7; bonus bMatkRate,7;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('Attacks have a 10% chance to cast Fire Ball level 5 on the target',
         'bonus5 bAutoSpell,"MG_FIREBALL",5,100,BF_WEAPON|BF_MAGIC,1;'),
    ], [(3, 12, 24), (6, 12, 24), (17, 60, 120)], exclusive=True, look=2898),
    Unique(61825, 'Bellbreaker', 1513, 80, [], "It only rang once. It's what's left of that.", [
        ('STR +4, VIT +3', 'bonus bStr,4; bonus bVit,3;'),
        ('ATK +13%', 'bonus bAtkRate,13;'),
        ('Damage against Undead and Demon monsters +10%',
         'bonus2 bAddRace,RC_Undead,10; bonus2 bAddRace,RC_Demon,10;'),
        ('Attacks have an 8% chance to toll: every monster within 4 cells is stunned for 2 seconds',
         'autobonus "{}",80,1,BF_WEAPON,EVENT;'),
    ], [(3, 12, 24), (17, 60, 120), (5, 12, 24)],
        event='''getmapxy .@m$, .@x, .@y, BL_PC;
.@n = callfunc("F_UniqueFoes", .@x, .@y, 4, 20, 0, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_STUN, 2000, 1, 10000, SCSTART_NOAVOID | SCSTART_NOTICKDEF, .@gid[.@i];
specialeffect2 EF_SONICBLOW2;''', exclusive=True, stats={'Attack': 170}),
    Unique(61826, 'Burnt Miter', 2216, 80, [], 'It was white. So was he.', [
        ('INT +4, STR +4', 'bonus bInt,4; bonus bStr,4;'),
        ('Healing skills +10%', 'bonus bHealPower,10;'),
        ('ATK +5%, MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('When hit below 40% HP, the pyre is lit for 10 seconds: damage +20%, at most once a minute',
         'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], [(6, 12, 24), (3, 12, 24), (1, 900, 1800)],
        event='''if (Hp * 5 >= MaxHp * 2 || gettimetick(2) < @burntmitre)
	end;
@burntmitre = gettimetick(2) + 60;
bonus_script "{ bonus2 bAddClass,Class_All,20; bonus2 bMagicAddClass,Class_All,20; }", 10, 1|8|1024, 1;
specialeffect2 EF_FIREPILLARBOMB;''', exclusive=True),
    # The Damned City (npc/custom/damned_gate.txt, damned_court.txt and damned_pit.txt): the quill is Pettigrew's thanks
    # for Lost Paperwork and the bow Fennick's for The Last Dance. Ysolde makes the other three from what the Iron
    # Turnkey, the Painted Duchess and the Pit Champion leave.
    Unique(61827, "Pettigrew's Quill", 2603, 82, [], 'It has written down everybody, and it never once asked why.', [
        ('INT +3, DEX +3', 'bonus bInt,3; bonus bDex,3;'),
        ('ATK +5%, MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('Attacks have a 10% chance to speed up the paperwork for 6 seconds: cast time and delay after skills -20%',
         'autobonus "{ bonus bCastrate,-20; bonus bDelayrate,-20; }",100,6000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
         'EF_SUFFRAGIUM; }";'),
    ], [(6, 12, 24), (5, 12, 24), (21, 10, 16)], exclusive=True, look=2784),
    Unique(61828, "Fennick's Bow", 2603, 82, [], 'The horsehair is new. The tune is very, very old.', [
        ('AGI +3, LUK +3', 'bonus bAgi,3; bonus bLuk,3;'),
        ('Critical +5', 'bonus bCritical,5;'),
        ('Each kill within 15 seconds of the last speeds up the dance: ASPD +2% and delay after skills -2%, stacking '
         'up to 10 times', 'bonus bAspdRate,2*@charge61828; bonus bDelayrate,-2*@charge61828;'),
    ], [(4, 12, 24), (8, 12, 24), (22, 30, 60)],
        kill='callfunc "F_UniqueCharge", 61828, 10, 15, "Dance";', exclusive=True, look=2990),
    Unique(61829, 'Ring of Every Key', 2601, 83, [], 'One of them is for you. He never said which.', [
        ('VIT +4, Max HP +7%', 'bonus bVit,4; bonus bMaxHPrate,7;'),
        ('Damage taken from Demon monsters -10%', 'bonus2 bSubRace,RC_Demon,10;'),
        ('When hit, 10% chance of a lockdown: every monster within 4 cells is held for 3 seconds',
         'autobonus2 "{}",100,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)],
        event='''getmapxy .@m$, .@x, .@y, BL_PC;
.@n = callfunc("F_UniqueFoes", .@x, .@y, 4, 20, 0, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_STOP, 3000, 1, 10000, SCSTART_NOAVOID | SCSTART_NOTICKDEF, .@gid[.@i];
soundeffect "se_chain_1.wav", 0;''', exclusive=True),
    Unique(61830, 'Masquerade Mask', 2281, 84, [], 'Nobody asks who you are. They ask who you came as.', [
        ('INT +3, STR +3', 'bonus bInt,3; bonus bStr,3;'),
        ('Damage taken from Dark and Ghost attacks -8%', 'bonus2 bSubEle,Ele_Dark,8; bonus2 bSubEle,Ele_Ghost,8;'),
        ('Attacks have a 10% chance to change masks for 8 seconds: damage against one element +20%, which is Dark, '
         'Ghost, Fire and Water in turn', 'autobonus "{}",100,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(6, 12, 24), (3, 12, 24), (1, 900, 1800)],
        event='''@masquerade = (@masquerade + 1) % 4;
setarray .@ele$, "Ele_Dark", "Ele_Ghost", "Ele_Fire", "Ele_Water";
setarray .@name$, "Dark", "Ghost", "Fire", "Water";
bonus_script "{ .@e = " + .@ele$[@masquerade] + "; bonus2 bAddEle,.@e,20; bonus2 bMagicAddEle,.@e,20; }", 8, 1|8|1024, 1;
showscript .@name$[@masquerade] + " mask", getcharid(3), SELF;''', exclusive=True, look=18534),
    Unique(61831, "Champion's Greatsword", 1163, 85, [], 'He put it down once, and it was the last thing he did.', [
        ('STR +5, HIT +10', 'bonus bStr,5; bonus bHit,10;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Damage against Demon and Demi-Human monsters +10%',
         'bonus2 bAddRace,RC_Demon,10; bonus2 bAddRace,RC_DemiHuman,10;'),
        ('Kills are won duels: damage +3% for 20 seconds, stacking up to 5 times',
         'bonus2 bAddClass,Class_All,3*@charge61831;'),
    ], [(3, 12, 24), (17, 60, 120), (5, 12, 24)],
        kill='callfunc "F_UniqueCharge", 61831, 5, 20, "Renown";', exclusive=True, stats={'Attack': 220}),
    # The Burning Deep (npc/custom/burning_mine.txt and burning_forge.txt): the pickaxe is Gritt's, for Gritt's Quota,
    # and the tongs are Bram's, for No Fusion. He makes the other three from what the Slagforged Colossus, the Slag Wyrm
    # and the Emberlord leave.
    Unique(61832, "Gritt's Pickaxe", 1301, 80, [], 'He counted every swing of it, and he was never once wrong.', [
        ('STR +4, VIT +3', 'bonus bStr,4; bonus bVit,3;'),
        ('ATK +9%', 'bonus bAtkRate,9;'),
        ('Each kill has a 15% chance to open a seam: for 8 seconds your normal attacks hit everything within 1 cell of '
         'the target, and ATK +8%', None),
    ], [(3, 12, 24), (17, 60, 120), (1, 900, 1800)],
        kill='''if (rand(100) < 15) {
	bonus_script "{ bonus bSplashRange,1; bonus bAtkRate,8; }", 8, 1|8|1024, 1;
	specialeffect2 EF_GROUND_EXPLOSION;
}''', exclusive=True, look=28116),
    Unique(61833, "Bram's Tongs", 2603, 82, [], 'They held the crown while it was poured. They are still warm.', [
        ('DEX +4, INT +3', 'bonus bDex,4; bonus bInt,3;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('Each kill has a 15% chance to get something out of the fire in time: for 8 seconds ATK +8%, MATK +8%, and '
         'skills cost half the SP', None),
    ], [(5, 12, 24), (6, 12, 24), (21, 10, 16)],
        kill='''if (rand(100) < 15) {
	bonus_script "{ bonus bAtkRate,8; bonus bMatkRate,8; bonus bUseSPrate,-50; }", 8, 1|8|1024, 1;
	specialeffect2 EF_FIREHIT2;
}''', exclusive=True, look=1531),
    Unique(61834, 'Colossus Gauntlets', 2601, 83, [], 'They fit whoever puts them on. It takes them a moment.', [
        ('STR +4, Max HP +6%', 'bonus bStr,4; bonus bMaxHPrate,6;'),
        ('ATK +5%', 'bonus bAtkRate,5;'),
        ('When hit, 8% chance to slam the ground: Hammer Fall Lv 5 on the attacker',
         'bonus3 bAutoSpellWhenHit,"BS_HAMMERFALL",5,80;'),
    ], [(3, 12, 24), (5, 12, 24), (1, 900, 1800)], exclusive=True, look=7074),
    Unique(61835, 'Wyrmscale Mantle', 2505, 84, [], 'Nobody told it that it was a cloak, either.', [
        ('AGI +4, Max HP +6%', 'bonus bAgi,4; bonus bMaxHPrate,6;'),
        ('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;'),
        ('When hit, 10% chance to go under: damage taken -25% for 4 seconds',
         'autobonus2 "{ bonus2 bSubSize,Size_All,25; }",100,4000,BF_WEAPON|BF_MAGIC,'
         '"{ specialeffect2 EF_GROUND_EXPLOSION; }";'),
    ], [(4, 12, 24), (1, 900, 1800), (22, 30, 60)], exclusive=True, look=20726),
    Unique(61836, 'Emberforged Hammer', 1516, 85, [], 'It made the chains, and it made the crown. It has no opinion.', [
        ('STR +4, INT +4', 'bonus bStr,4; bonus bInt,4;'),
        ('ATK +10%, MATK +10%', 'bonus bAtkRate,10; bonus bMatkRate,10;'),
        ('Damage against Fire monsters +10%', 'bonus2 bAddEle,Ele_Fire,10; bonus2 bMagicAddEle,Ele_Fire,10;'),
        ('Attacks have a 10% chance to put the hammer back in the fire: damage +12% for 8 seconds',
         'autobonus "{ bonus2 bAddClass,Class_All,12; bonus2 bMagicAddClass,Class_All,12; }",100,8000,'
         'BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_FIREHIT; }";'),
    ], [(3, 12, 24), (6, 12, 24), (17, 60, 120)], exclusive=True, stats={'Attack': 185}, look=590087),
    # The Pale Throne (npc/custom/pale_court.txt): Prince Florian gives the signet for A Prince's Due and the veil for
    # Silence the Keening, and the cracked crown ends The Pale Crown. Sister Ilse makes the staff from what the Pale
    # Chamberlain leaves, and the scepter from what the Pale King does.
    Unique(61837, "Prince's Signet", 2601, 84, [], 'It was his father\'s, and he never grew into it.', [
        ('INT +4, VIT +3', 'bonus bInt,4; bonus bVit,3;'),
        ('ATK +5%, MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('Each kill has a 15% chance to make you stand up straight: for 8 seconds damage +10%, and nothing can stun '
         'you',
         None),
    ], [(5, 12, 24), (6, 12, 24), (1, 900, 1800)],
        kill='''if (rand(100) < 15) {
	bonus_script "{ bonus2 bAddClass,Class_All,10; bonus2 bMagicAddClass,Class_All,10; bonus2 bResEff,Eff_Stun,10000; }", 8, 1|8|1024, 1;
	specialeffect2 EF_BLESSING;
}''', exclusive=True, look=32242),
    Unique(61838, "Dowager's Mourning Veil", 2206, 85, [], 'She put it over him, because he looked cold.', [
        ('INT +4, MDEF +5', 'bonus bInt,4; bonus bMdef,5;'),
        ('Damage taken from Dark attacks -10%', 'bonus2 bSubEle,Ele_Dark,10;'),
        ('Each kill has a 15% chance to make the room go quiet: for 8 seconds MATK +8%, and skills cost half the SP '
         'and take 30% less time to cast', None),
    ], [(6, 12, 24), (2, 160, 320), (21, 10, 16)],
        kill='''if (rand(100) < 15) {
	bonus_script "{ bonus bMatkRate,8; bonus bUseSPrate,-50; bonus bVariableCastrate,-30; }", 8, 1|8|1024, 1;
	specialeffect2 EF_SPHERE;
}''', exclusive=True, look=18994),
    Unique(61839, 'Staff of Office', 1610, 86, [], 'It announced everybody. It has never let anybody in.', [
        ('INT +5', 'bonus bInt,5;'),
        ('MATK +14%', 'bonus bMatkRate,14;'),
        ('Magic damage against Demi-Human and Undead monsters +10%',
         'bonus2 bMagicAddRace,RC_DemiHuman,10; bonus2 bMagicAddRace,RC_Undead,10;'),
        ('Attacks have a 10% chance to call the room to order: for 8 seconds magic damage +12% and 20% less variable '
         'cast time',
         'autobonus "{ bonus2 bMagicAddClass,Class_All,12; bonus bVariableCastrate,-20; }",100,8000,BF_WEAPON|BF_MAGIC,'
         '"{ specialeffect2 EF_SIGHT; }";'),
    ], [(6, 12, 24), (18, 60, 120), (2, 160, 320)], exclusive=True, look=12364),
    Unique(61840, "Pale King's Scepter", 1516, 87, [],
           'He only ever had to lift it. He had forgotten that it was heavy.', [
        ('STR +5, VIT +4', 'bonus bStr,5; bonus bVit,4;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Damage against Undead and Demon monsters +12%', 'bonus2 bAddRace,RC_Undead,12; bonus2 bAddRace,RC_Demon,12;'),
        ('Attacks have an 8% chance to pass judgment: Gloria Domini Lv 5', 'bonus3 bAutoSpell,"PA_PRESSURE",5,80;'),
    ], [(3, 12, 24), (5, 12, 24), (17, 60, 120)], exclusive=True, stats={'Attack': 190}, look=590046),
    Unique(61841, 'Cracked Pale Crown', 2235, 87, [], 'It fits everybody now. That was the whole trouble with it.', [
        ('All stats +3', 'bonus bAllStats,3;'),
        ('Damage against Undead and Dark monsters +5%',
         'bonus2 bAddEle,Ele_Undead,5; bonus2 bAddEle,Ele_Dark,5; bonus2 bMagicAddEle,Ele_Undead,5; bonus2 '
         'bMagicAddEle,Ele_Dark,5;'),
        ('When hit, 10% chance to stay on your feet: for 8 seconds damage +12%, and nothing knocks you back',
         'autobonus2 "{ bonus2 bAddClass,Class_All,12; bonus2 bMagicAddClass,Class_All,12; bonus bNoKnockback; }",'
         '100,8000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_BLESSING; }";'),
    ], [(3, 12, 24), (6, 12, 24), (1, 900, 1800)], exclusive=True, look=7754),
    # The ends of Act 1's stories, one for each area (#345): the Trail Warden, Farmer Hale, Groundskeeper Bryony, the
    # Mycologist, the Mine Clerk, the Ranger Captain, Mountaineer Kessa, Fenwarden Mira and Magistrate Thale give them.
    Unique(61842, "Warden's Walking Boots", 2401, 8, [], 'Broken in over thirty years on the same road.', [
        ('AGI +2, FLEE +5', 'bonus bAgi,2; bonus bFlee,5;'),
        ('Each kill makes you walk 25% faster for 5 seconds', None),
    ], [(4, 5, 10), (1, 150, 300), (22, 10, 20)],
        kill='bonus_script "{ bonus bSpeedAddRate,25; }", 5, 1|8|1024, 1;', exclusive=True, look=2405),
    Unique(61843, "Hale's Good Straw Hat", 2220, 10, [], 'Her other hat is for work.', [
        ('VIT +2, DEX +1', 'bonus bVit,2; bonus bDex,1;'),
        ('Each kill has a 15% chance to turn up something to eat: you and your party nearby recover 6% HP and 4% SP',
         None),
    ], [(1, 150, 300), (5, 5, 10), (244, 20, 30)],
        kill='''if (rand(100) < 15) {
	.@n = callfunc("F_UniqueAllies", 7, .@ally);
	for (.@i = 0; .@i < .@n; .@i++)
		percentheal 6, 4, .@ally[.@i];
}''', exclusive=True, look=5062),
    Unique(61844, "Bryony's Five-Petal Brooch", 2611, 12, [], 'Every one of the five gardens gave it a petal.', [
        ('All stats +1', 'bonus bAllStats,1;'),
        ('Each kill opens a petal for 20 seconds, up to five: ATK +2% and MATK +2% for each',
         'bonus bAtkRate,2*@charge61844; bonus bMatkRate,2*@charge61844;'),
    ], [(8, 5, 10), (24, 4, 8), (18, 10, 20)],
        kill='callfunc "F_UniqueCharge", 61844, 5, 20, "Petals";', exclusive=True, look=2605),
    Unique(61845, "Glowfly Queen's Mantle", 2305, 15, [], 'It is asleep. Mostly.', [
        ('INT +2, MDEF +3', 'bonus bInt,2; bonus bMdef,3;'),
        ('Immune to Sleep', 'bonus2 bResEff,Eff_Sleep,10000;'),
        ('Attacks have an 8% chance to put the target to sleep', 'bonus2 bAddEff,Eff_Sleep,800;'),
    ], [(1, 150, 300), (6, 5, 10), (21, 4, 7)], exclusive=True, look=2307),
    Unique(61846, "Blasting Foreman's Goggles", 2203, 18, [], 'He counted three, and then he looked.', [
        ('DEX +2, HIT +5', 'bonus bDex,2; bonus bHit,5;'),
        ('Each kill has a 12% chance to set off a charge: Earth Spike Lv 5 on up to 4 monsters nearby', None),
    ], [(7, 5, 10), (18, 10, 20), (5, 5, 10)],
        kill='if (rand(100) < 12)\n\tcallfunc "F_UniqueAreaCast", "WZ_EARTHSPIKE", 5, .@x, .@y, 3, 4, killedgid;',
        exclusive=True, look=2224),
    Unique(61847, 'Cloak of the Ninth Wolf', 2501, 22, [], 'The pack counts eight. It always counted eight.', [
        ('AGI +3, ATK +3%, MATK +3%', 'bonus bAgi,3; bonus bAtkRate,3; bonus bMatkRate,3;'),
        ('Each kill has a 15% chance to call a wolf to fight for you for 20 seconds (1 at a time)', None),
    ], [(4, 5, 10), (22, 15, 30), (1, 150, 300)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueSummon", "@ninthwolf", 1, 1013, 20000;', exclusive=True,
        look=2503),
    Unique(61848, "Kessa's Soup Kettle", 2220, 24, [],
           'The only thing in the hut that never froze. Take the soup out first.', [
        ('VIT +3, damage taken from Water attacks -5%', 'bonus bVit,3; bonus2 bSubEle,Ele_Water,5;'),
        ('Immune to Freeze', 'bonus2 bResEff,Eff_Freeze,10000;'),
        ('When hit, 15% chance to freeze the attacker', 'bonus2 bAddEffWhenHit,Eff_Freeze,1500;'),
    ], [(5, 5, 10), (1, 200, 400), (21, 6, 9)], exclusive=True, look=5291),
    Unique(61849, "Runner's Drum", 2613, 26, [], 'Hit it, and everybody remembers somewhere they have to be.', [
        ('AGI +3, INT +2', 'bonus bAgi,3; bonus bInt,2;'),
        ('Every fifth kill beats the drum: for 10 seconds you and your party nearby attack 10% faster and take 15% '
         'less time to cast', None),
    ], [(4, 5, 10), (6, 5, 10), (2, 60, 120)],
        kill='''@runnersdrum = (@runnersdrum + 1) % 5;
if (!@runnersdrum) {
	.@n = callfunc("F_UniqueAllies", 9, .@ally);
	for (.@i = 0; .@i < .@n; .@i++)
		bonus_script "{ bonus bAspdRate,10; bonus bVariableCastrate,-15; }", 10, 1|8|1024, 1, EFST_BLANK, .@ally[.@i];
	showscript "Boom!", getcharid(3);
}''', exclusive=True, look=410000),
    Unique(61850, "Thale's Cast-off Robe", 2501, 28, [], 'It sat in judgment for thirty years. It would rather not.', [
        ('INT +3, Max HP +4%', 'bonus bInt,3; bonus bMaxHPrate,4;'),
        ('When hit below 30% HP, damage taken -30% for 5 seconds, at most once in 30 seconds',
         'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], [(5, 5, 10), (1, 200, 400), (22, 10, 20)],
        event='''if (Hp * 10 < MaxHp * 3 && gettimetick(2) >= @castoff) {
	@castoff = gettimetick(2) + 30;
	bonus_script "{ bonus2 bSubSize,Size_All,30; }", 5, 1|8|1024, 1;
	specialeffect2 EF_GUARD;
	showscript "Not today.", getcharid(3);
}''', exclusive=True, look=2321),
    # Windscar Heights (npc/custom/windscar_people.txt): Tamsin gives the bell for The Feral Herd and Idris the satchel for
    # Eggs in the Storm. Skywarden Orla makes the bow from what the Thunderhead Owl leaves, and the Lodestone Golems drop
    # the maul.
    Unique(61851, "Tamsin's Bell", 2613, 87, [], 'They know the sound, and they know who rang it.', [
        ('AGI +4, DEX +4', 'bonus bAgi,4; bonus bDex,4;'),
        ('ATK +5%, MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('Each kill has a 15% chance to bring one of the herd, which fights for you for 30 seconds, up to 2 at once',
         None),
    ], [(4, 12, 24), (7, 12, 24), (1, 900, 1800)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_UniqueSummon", "@herd", 2, 31035, 30000;', exclusive=True, look=2843),
    Unique(61852, "Idris's Satchel", 2501, 87, [], 'Dry, padded, and never once struck. He checks every day.', [
        ('AGI +3, VIT +3', 'bonus bAgi,3; bonus bVit,3;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('Each kill has a 15% chance to fill you with Static: your next hit within 10 seconds deals twice the damage and '
         'jumps to 4 more monsters', None),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)],
        kill='if (rand(100) < 15)\n\tcallfunc "F_Static", 5;', exclusive=True, look=1001338),
    Unique(61853, 'Pinion Bow', 1714, 88, [], 'It draws itself a little, whenever the sky goes dark.', [
        ('DEX +5', 'bonus bDex,5;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Ranged physical damage +10%', 'bonus bLongAtkRate,10;'),
        ('Attacks have a 16% chance to cast Arrow Shower Lv 10 on the target', 'bonus3 bAutoSpell,"AC_SHOWER",10,160;'),
    ], [(7, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 170}, look=18133),
    Unique(61854, 'Lodestone Maul', 1516, 88, [], 'You do not swing it. You hold on, and it goes.', [
        ('STR +4, VIT +3', 'bonus bStr,4; bonus bVit,3;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Damage against Earth and Wind monsters +10%', 'bonus2 bAddEle,Ele_Earth,10; bonus2 bAddEle,Ele_Wind,10;'),
        ('Each kill has a 20% chance to pull up to 5 monsters within 6 cells to you', None),
    ], [(3, 12, 24), (17, 60, 120), (5, 12, 24)], exclusive=True, stats={'Attack': 185}, look=1385,
        kill='''if (rand(100) < 20) {
	getmapxy .@map$, .@px, .@py, BL_PC;
	callfunc "F_UniquePull", .@px, .@py, 6, 5, .@px, .@py;
	specialeffect2 EF_LIGHTSPHERE;
}'''),
    # Cloudbreak Ridge (npc/custom/cloudbreak_people.txt): Kestrel gives the goggles for Crest and Feather and Mira the
    # charm for Pearl Diver. Hale makes the boots from what the Squall Strider leaves, and the cloak from Stormwing's
    # quills. The Cloud Rays drop the whip.
    Unique(61855, "Kestrel's Goggles", 2203, 88, [], 'One lens for the bird, and one for the second before.', [
        ('DEX +4, LUK +3', 'bonus bDex,4; bonus bLuk,3;'),
        ('ATK +4%, MATK +4%', 'bonus bAtkRate,4; bonus bMatkRate,4;'),
        ('Each kill has a 20% chance to sharpen your eyes for 8 seconds: Critical +30, DEX +15', None),
    ], [(7, 12, 24), (18, 30, 60), (24, 11, 22)],
        kill='''if (rand(100) < 20) {
	bonus_script "{ bonus bCritical,30; bonus bDex,15; }", 8, 1|8|1024, 1;
	specialeffect2 EF_CONCENTRATION;
}''', exclusive=True, look=2224),
    Unique(61856, "Mira's Diving Charm", 2613, 88, [], 'Hold your breath. Count to ten. Nobody is looking.', [
        ('VIT +3, INT +3', 'bonus bVit,3; bonus bInt,3;'),
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ('When hit below 30% HP, cloud closes around you for 5 seconds, at most once a minute: nothing but a boss sees '
         'you from farther than 2 cells, until you hit something',
         'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)],
        event='''if (Hp * 10 < MaxHp * 3 && gettimetick(2) >= @divecharm) {
	@divecharm = gettimetick(2) + 60;
	sc_end SC_FOGGED;
	sc_start SC_FOGGED, 5000, 0, 10000, SCSTART_NOAVOID;
	specialeffect2 EF_BUBBLE;
	showscript "Under!", getcharid(3);
}''', exclusive=True, look=6588),
    Unique(61857, 'Squallrunners', 2401, 89, [], 'The ground hisses a little, a step behind you.', [
        ('AGI +4, STR +2', 'bonus bAgi,4; bonus bStr,2;'),
        ('Movement speed +15%', 'bonus bSpeedRate,15;'),
        ('Kills have a 20% chance to leave a crackling puddle: it casts Lightning Bolt Lv 7 on up to 3 monsters '
         'nearby, and every monster within 3 cells moves at half speed for 4 seconds', None),
    ], [(4, 12, 24), (1, 900, 1800), (22, 30, 60)],
        kill='''if (rand(100) < 20) {
	callfunc "F_UniqueAreaCast", "MG_LIGHTNINGBOLT", 7, .@x, .@y, 3, 3, killedgid;
	.@wet = callfunc("F_UniqueFoes", .@x, .@y, 3, 20, false, .@in, killedgid);
	for (.@w = 0; .@w < .@wet; .@w++)
		sc_start SC_SLOWDOWN, 4000, 100, 10000, SCSTART_NOAVOID, .@in[.@w];
}''', exclusive=True, look=22132),
    Unique(61858, 'Stingtail', 1954, 88, [], 'It lies still until somebody puts a foot down.', [
        ('DEX +4, AGI +3', 'bonus bDex,4; bonus bAgi,3;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Damage against Wind and Fire monsters +10%', 'bonus2 bAddEle,Ele_Wind,10; bonus2 bAddEle,Ele_Fire,10;'),
        ('Attacks have a 16% chance to cast Slinging Arrow Lv 10 on the target',
         'bonus3 bAutoSpell,"DC_THROWARROW",10,160;'),
    ], [(7, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 155}, look=1958),
    Unique(61859, 'The Long Breath', 2501, 89, [], 'It goes out, and it goes out, and then it comes back in.', [
        ('AGI +3, INT +3', 'bonus bAgi,3; bonus bInt,3;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('Damage taken from Wind attacks -10%', 'bonus2 bSubEle,Ele_Wind,10;'),
        ('When you are hit, there is a 10% chance that wings beat around you: up to 5 monsters within 3 cells are '
         'stunned for 2 seconds', 'autobonus2 "{}",100,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(4, 12, 24), (1, 900, 1800), (22, 30, 60)],
        event='''getmapxy .@m$, .@x, .@y, BL_PC;
.@n = callfunc("F_UniqueFoes", .@x, .@y, 3, 5, false, .@near);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_STUN, 2000, 0, 10000, SCSTART_NONE, .@near[.@i];
specialeffect2 EF_WIND;''', exclusive=True, look=2580),
    # The Wyrm's Roost (npc/custom/roost_people.txt): Veyra gives the gloves for Orphans of the Roost and the crownpiece
    # for Crowns for the Scholar, and makes the coat from the Clutchkeeper's plates and the staff from the
    # Thrice-Crowned Wyrm's shards. Latch has the coin for the Elder Wyrm's cold gold. The Skulks drop the revolver, the
    # Coinswarms the book and the Roost Tyrants the shuriken.
    Unique(61860, "Veyra's Nest Gloves", 2613, 91, [], 'Four dragons learned to bite on these.', [
        ('VIT +3, INT +3', 'bonus bVit,3; bonus bInt,3;'),
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ('Each kill has a 10% chance to bring a Roost Wyrmling to your side for 25 seconds (at most 2)', None),
    ], [(5, 12, 24), (1, 900, 1800), (21, 10, 16)],
        kill='''if (rand(100) < 10)
	callfunc "F_UniqueSummon", "@nestlings", 2, 31389, 25000;''', exclusive=True, look=2604),
    Unique(61861, "Veyra's Crownpiece", 2220, 95, [], 'Three heads, and every one of them has an opinion.', [
        ('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;'),
        ('ATK +4%, MATK +4%', 'bonus bAtkRate,4; bonus bMatkRate,4;'),
        ('With each kill the next head has its say for 10 seconds: fire for ATK +8% and MATK +8%, frost for 12% less '
         'damage from monsters, and then the storm for attack speed +15%', None),
    ], [(3, 12, 24), (6, 12, 24), (18, 30, 60)],
        kill='''@crownpiece = (@crownpiece + 1) % 3;
switch (@crownpiece) {
case 1:
	bonus_script "{ bonus bAtkRate,8; bonus bMatkRate,8; }", 10, 1|8|1024, 1;
	specialeffect2 EF_FIREHIT;
	break;
case 2:
	bonus_script "{ bonus2 bSubRace,RC_All,12; }", 10, 1|8|1024, 1;
	specialeffect2 EF_FREEZE;
	break;
default:
	bonus_script "{ bonus bAspdRate,15; }", 10, 1|8|1024, 1;
	specialeffect2 EF_THUNDERSTORM;
}''', exclusive=True, look=2235),
    Unique(61862, 'The Late Visitor', 13105, 91, [], 'Somebody else came for the gold, once. The Skulks kept this.', [
        ('DEX +5', 'bonus bDex,5;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Damage against Dragon monsters +12%', 'bonus2 bAddRace,RC_Dragon,12;'),
        ('Attacks have a 16% chance to cast Rapid Shower Lv 10 on the target',
         'bonus3 bAutoSpell,"GS_RAPIDSHOWER",10,160;'),
    ], [(7, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, stats={'Attack': 110}),
    Unique(61863, 'Ledger of the Hoard', 1551, 94, ['MG_SOULSTRIKE'], 'Every coin is in it. By now, so are you.', [
        ('INT +3, STR +3', 'bonus bInt,3; bonus bStr,3;'),
        ('ATK +12%, MATK +12%', 'bonus bAtkRate,12; bonus bMatkRate,12;'),
        ('Damage against Dragon and Formless monsters +10%',
         'bonus2 bAddRace,RC_Dragon,10; bonus2 bMagicAddRace,RC_Dragon,10; bonus2 bAddRace,RC_Formless,10; '
         'bonus2 bMagicAddRace,RC_Formless,10;'),
        ('Each kill has a 20% chance to collect what the others owe: Soul Strike Lv 10 on up to 4 monsters within 4 '
         'cells', None),
    ], [(6, 12, 24), (17, 60, 120), (3, 12, 24)],
        kill='''if (rand(100) < 20)
	callfunc "F_UniqueAreaCast", "MG_SOULSTRIKE", 10, .@x, .@y, 4, 4, killedgid;''', exclusive=True,
        stats={'Attack': 150}),
    Unique(61864, 'Coilguard', 2305, 93, [], 'It has no buckles. It closes when it has to.', [
        ('VIT +5', 'bonus bVit,5;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('Damage taken from Earth and Poison attacks -10%',
         'bonus2 bSubEle,Ele_Earth,10; bonus2 bSubEle,Ele_Poison,10;'),
        ('When hit below 50% HP, it coils around you for 6 seconds, at most once a minute: 30% less damage from '
         'monsters', 'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], [(5, 12, 24), (1, 900, 1800), (22, 30, 60)],
        event='''if (Hp * 2 < MaxHp && gettimetick(2) >= @coilguard) {
	@coilguard = gettimetick(2) + 60;
	bonus_script "{ bonus2 bSubRace,RC_All,30; }", 6, 1|8|1024, 1;
	specialeffect2 EF_STEELBODY;
	showscript "Coiled!", getcharid(3);
}''', exclusive=True, look=2304),
    Unique(61865, 'Third Opinion', 1610, 95, [], 'You ask it once. It answers three times.', [
        ('INT +5', 'bonus bInt,5;'),
        ('MATK +12%', 'bonus bMatkRate,12;'),
        ('Fire, Water and Wind magic damage +8%', 'bonus2 bMagicAtkEle,Ele_Fire,8; bonus2 bMagicAtkEle,Ele_Water,8; '
         'bonus2 bMagicAtkEle,Ele_Wind,8;'),
        ('Fire Bolt, Cold Bolt and Lightning Bolt Lv 10 each have an 8% chance to answer your spell on its target',
         'bonus5 bAutoSpell,"MG_FIREBOLT",10,80,BF_MAGIC,1; bonus5 bAutoSpell,"MG_COLDBOLT",10,80,BF_MAGIC,1; '
         'bonus5 bAutoSpell,"MG_LIGHTNINGBOLT",10,80,BF_MAGIC,1;'),
    ], [(6, 12, 24), (18, 60, 120), (21, 10, 16)], exclusive=True),
    Unique(61866, "Tyrant's Claw", 13302, 95, [], 'It was thrown once, by something that did not let go first.', [
        ('STR +3, DEX +3', 'bonus bStr,3; bonus bDex,3;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Damage against Large monsters +10%', 'bonus2 bAddSize,Size_Large,10;'),
        ('Each kill has a 20% chance to come down like a foot: up to 5 monsters within 3 cells are stunned for 2 '
         'seconds', None),
    ], [(3, 12, 24), (17, 60, 120), (7, 12, 24)],
        kill='''if (rand(100) < 20) {
	.@under = callfunc("F_UniqueFoes", .@x, .@y, 3, 5, false, .@foot, killedgid);
	for (.@u = 0; .@u < .@under; .@u++)
		sc_start SC_STUN, 2000, 0, 10000, SCSTART_NONE, .@foot[.@u];
}''', exclusive=True, stats={'Attack': 195}),
    Unique(61867, 'The Last Warm Coin', 2611, 95, [], 'He slept on it for nine hundred years. It still remembers.', [
        ('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;'),
        ('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;'),
        ('Each kill warms it: ATK +2% and MATK +2% for 20 seconds, stacking up to 5 times',
         'bonus bAtkRate,2*@charge61867; bonus bMatkRate,2*@charge61867;'),
    ], [(3, 12, 24), (6, 12, 24), (1, 900, 1800)],
        kill='callfunc "F_UniqueCharge", 61867, 5, 20, "Warm";', exclusive=True),
    # Rimeholt (npc/custom/rimeholt_people.txt): Brannoc gives the satchel for Tallow and Tinder and the glass for The
    # Coven's Mirrors, and the Rimesmith the boots for Beneath the Snow. He makes the axe from Rimefang's fangs and the
    # Frostvein's ore, and the mane from the Prowler's pelts and the Shade's wisps. The Rime Shards drop the dagger, the
    # Snow Maidens the lute and the Permafrost Beetles the shield.
    Unique(61868, "Brannoc's Fire-Satchel", 2613, 90, [],
           'It has never gone out. He has never put it down.', [
        ('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;'),
        ('ATK +4%, MATK +4%', 'bonus bAtkRate,4; bonus bMatkRate,4;'),
        ('Each kill has a 20% chance to throw a hot coal: Fire Bolt Lv 7 on up to 3 monsters within 3 cells. In the '
         'cold it gives you 5 Warmth too', None),
    ], [(3, 12, 24), (6, 12, 24), (1, 900, 1800)],
        kill='''if (rand(100) < 20) {
	callfunc "F_UniqueAreaCast", "MG_FIREBOLT", 7, .@x, .@y, 3, 3, killedgid;
	callfunc "F_LoseWarmth", -5;
}''', exclusive=True, look=12024),
    Unique(61869, 'Hag-Glass', 2241, 90, [], 'You see them. They see themselves. Nobody is pleased.', [
        ('INT +3, AGI +3', 'bonus bInt,3; bonus bAgi,3;'),
        ('Magic aimed at you has a 10% chance to go back to whoever cast it', 'bonus bMagicDamageReturn,10;'),
        ('Each kill has a 20% chance to show the others their own faces: up to 5 monsters within 5 cells are blinded '
         'for 5 seconds', None),
    ], [(6, 12, 24), (4, 12, 24), (18, 30, 60)],
        kill='''if (rand(100) < 20) {
	.@looks = callfunc("F_UniqueFoes", .@x, .@y, 5, 5, false, .@in, killedgid);
	for (.@l = 0; .@l < .@looks; .@l++)
		sc_start SC_BLIND, 5000, 0, 10000, SCSTART_NONE, .@in[.@l];
}''', exclusive=True, look=2239),
    Unique(61870, 'Permafrost Boots', 2401, 91, [], 'The ground closes behind you, as if you had never been.', [
        ('VIT +3, AGI +3', 'bonus bVit,3; bonus bAgi,3;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('Each kill has a 20% chance to close the ground over: up to 4 monsters within 3 cells freeze for 2 seconds',
         None),
    ], [(5, 12, 24), (1, 900, 1800), (22, 30, 60)],
        kill='''if (rand(100) < 20) {
	.@stuck = callfunc("F_UniqueFoes", .@x, .@y, 3, 4, false, .@in, killedgid);
	for (.@s = 0; .@s < .@stuck; .@s++)
		sc_start SC_FREEZE, 2000, 1, 10000, SCSTART_NONE, .@in[.@s];
}''', exclusive=True, look=470115),
    Unique(61871, 'First Splinter', 1211, 89, [], 'Before there was a mountain of it, there was this.', [
        ('AGI +3, INT +3', 'bonus bAgi,3; bonus bInt,3;'),
        ('ATK +12%, MATK +12%', 'bonus bAtkRate,12; bonus bMatkRate,12;'),
        ('Damage against Fire and Earth monsters +10%', 'bonus2 bAddEle,Ele_Fire,10; bonus2 bMagicAddEle,Ele_Fire,10; '
         'bonus2 bAddEle,Ele_Earth,10; bonus2 bMagicAddEle,Ele_Earth,10;'),
        ('Attacks have a 12% chance to cast Cold Bolt Lv 7 on the target', 'bonus3 bAutoSpell,"MG_COLDBOLT",7,120;'),
    ], [(4, 12, 24), (6, 12, 24), (17, 60, 120)], exclusive=True, stats={'Attack': 130}),
    Unique(61872, 'Lute of the Long Dark', 1901, 93, [], 'The song has as many verses as the winter has nights.', [
        ('DEX +4, INT +3', 'bonus bDex,4; bonus bInt,3;'),
        ('ATK +13%', 'bonus bAtkRate,13;'),
        ('Damage against Ghost and Water monsters +10%', 'bonus2 bAddEle,Ele_Ghost,10; bonus2 bAddEle,Ele_Water,10;'),
        ('Each kill adds a verse for 20 seconds: DEX +3 and attack speed +2%, stacking up to 5 times',
         'bonus bDex,3*@charge61872; bonus bAspdRate,2*@charge61872;'),
    ], [(7, 12, 24), (17, 60, 120), (4, 12, 24)],
        kill='callfunc "F_UniqueCharge", 61872, 5, 20, "Verses";', exclusive=True, stats={'Attack': 150}, look=1918),
    Unique(61873, 'Permafrost Shell', 2104, 91, [],
           'The beetle had it for a thousand years. It is broken in.', [
        ('VIT +5', 'bonus bVit,5;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('Damage taken from Earth and Water attacks -10%', 'bonus2 bSubEle,Ele_Earth,10; bonus2 bSubEle,Ele_Water,10;'),
        ('When you are hit, there is a 10% chance that the ground comes up around you: Earth Spike Lv 5 on up to 5 '
         'monsters within 3 cells', 'autobonus2 "{}",100,1,BF_WEAPON|BF_MAGIC,EVENT;'),
    ], [(5, 12, 24), (1, 900, 1800), (22, 30, 60)],
        event='''getmapxy .@m$, .@x, .@y, BL_PC;
callfunc "F_UniqueAreaCast", "WZ_EARTHSPIKE", 5, .@x, .@y, 3, 5;''', exclusive=True),
    Unique(61874, 'The Clean Cut', 1361, 95, [],
           'One stroke. The Rimesmith looked at it all night, and this is as close as he got.', [
        ('STR +5', 'bonus bStr,5;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Ignores 15% of the DEF of all monsters', 'bonus2 bIgnoreDefRaceRate,RC_All,15;'),
        ('Each kill has a 20% chance to show you where the next one comes apart, for 6 seconds: Critical +30, and '
         'critical damage +20%', None),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)],
        kill='''if (rand(100) < 20) {
	bonus_script "{ bonus bCritical,30; bonus bCritAtkRate,20; }", 6, 1|8|1024, 1;
	specialeffect2 EF_CONCENTRATION;
	showscript "There.", getcharid(3);
}''', exclusive=True, stats={'Attack': 210}, look=1364),
    Unique(61875, "Long Winter's Mane", 2501, 93, [], 'It stands up by itself, before you know why.', [
        ('AGI +3, VIT +3', 'bonus bAgi,3; bonus bVit,3;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('Damage taken from Water and Ghost attacks -8%', 'bonus2 bSubEle,Ele_Water,8; bonus2 bSubEle,Ele_Ghost,8;'),
        ('When you are hit below half your HP, it bristles, at most once every 40 seconds: for 5 seconds up to 8 '
         'monsters within 5 cells walk at half speed, and your ATK and MATK are 10% higher',
         'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], [(4, 12, 24), (1, 900, 1800), (22, 30, 60)],
        event='''if (Hp * 2 < MaxHp && gettimetick(2) >= @wintermane) {
	@wintermane = gettimetick(2) + 40;
	getmapxy .@m$, .@x, .@y, BL_PC;
	.@n = callfunc("F_UniqueFoes", .@x, .@y, 5, 8, false, .@near);
	for (.@i = 0; .@i < .@n; .@i++)
		sc_start SC_SLOWDOWN, 5000, 100, 10000, SCSTART_NOAVOID, .@near[.@i];
	bonus_script "{ bonus bAtkRate,10; bonus bMatkRate,10; }", 5, 1|8|1024, 1;
	specialeffect2 EF_WIND;
	showscript "Grrr.", getcharid(3);
}''', exclusive=True, look=2528),
    # The Allfather's Temple (npc/custom/temple_people.txt): Sigrun gives the pin for Ravens Return, the bell for Silence
    # the Horns and the mantle for Behind the Shield. She makes the spear from the Fallen Valkyrie's wings and the plate
    # from the Warden's seals, and both take the Watcher's eye-stones. The Valkyrie Sentinels drop the rifle, the
    # Greedwolves the claw and the Memory Ravens the hat.
    Unique(61876, "Sigrun's Raven Pin", 2613, 95, [], 'From when there were two of them, and they knew her name.', [
        ('DEX +3, INT +3', 'bonus bDex,3; bonus bInt,3;'),
        ('ATK +4%, MATK +4%', 'bonus bAtkRate,4; bonus bMatkRate,4;'),
        ('Each kill has a 20% chance to send out both ravens: Blitz Beat Lv 5 on 2 monsters within 9 cells', None),
    ], [(7, 12, 24), (6, 12, 24), (1, 900, 1800)],
        kill='''if (rand(100) < 20)
	callfunc "F_UniqueAreaCast", "HT_BLITZBEAT", 5, .@x, .@y, 9, 2, killedgid;''', exclusive=True, look=2891),
    Unique(61877, "Herald's Bell", 2613, 96, [], 'For the one who never hears the horn. There is always one.', [
        ('INT +3, VIT +3', 'bonus bInt,3; bonus bVit,3;'),
        ('SP cost of skills -8%', 'bonus bUseSPrate,-8;'),
        ('Each kill has a 20% chance to ring for supper: up to 6 monsters within 5 cells are silenced for 5 seconds, and '
         'you recover 3% of your SP', None),
    ], [(6, 12, 24), (5, 12, 24), (1, 900, 1800)],
        kill='''if (rand(100) < 20) {
	.@rings = callfunc("F_UniqueFoes", .@x, .@y, 5, 6, false, .@called, killedgid);
	for (.@c = 0; .@c < .@rings; .@c++)
		sc_start SC_SILENCE, 5000, 1, 10000, SCSTART_NONE, .@called[.@c];
	percentheal 0, 3;
}''', exclusive=True, look=2843),
    Unique(61878, 'Shieldbreaker Mantle', 2501, 96, [], 'Five dents in the hem, one for every shield that was not where it should have been.', [
        ('STR +3, AGI +3', 'bonus bStr,3; bonus bAgi,3;'),
        ('Ignores 8% of the DEF and MDEF of all monsters', 'bonus2 bIgnoreDefRaceRate,RC_All,8; '
         'bonus2 bIgnoreMdefRaceRate,RC_All,8;'),
        ('Each kill has a 20% chance to shake the others\' shields: up to 5 monsters within 4 cells lose 30% of their DEF '
         'for 5 seconds', None),
    ], [(3, 12, 24), (1, 900, 1800), (22, 30, 60)],
        kill='''if (rand(100) < 20) {
	.@shields = callfunc("F_UniqueFoes", .@x, .@y, 4, 5, false, .@in, killedgid);
	for (.@s = 0; .@s < .@shields; .@s++)
		sc_start SC_INCDEFRATE, 5000, -30, 10000, SCSTART_NOAVOID, .@in[.@s];
}''', exclusive=True, look=2581),
    Unique(61879, "Sigrun's Notched Spear", 1408, 97, ['KN_PIERCE'], 'It has cut one chain. She has counted the notches, and there is one too many.', [
        ('STR +5', 'bonus bStr,5;'),
        ('ATK +13%', 'bonus bAtkRate,13;'),
        ('Damage against Large monsters +10%', 'bonus2 bAddSize,Size_Large,10;'),
        ('Each kill cuts a notch for 20 seconds: ATK +2% and Critical +3, stacking up to 5 times',
         'bonus bAtkRate,2*@charge61879; bonus bCritical,3*@charge61879;'),
        ('Attacks have a 12% chance to cast Pierce Lv 7 on the target', 'bonus3 bAutoSpell,"KN_PIERCE",7,120;'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)],
        kill='callfunc "F_UniqueCharge", 61879, 5, 20, "Notches";', exclusive=True, stats={'Attack': 190}, look=1415),
    Unique(61880, 'Oath of the Warden', 2303, 97, [], 'He swore to keep the gate. Nobody ever told him that he could stop.', [
        ('VIT +4, STR +3', 'bonus bVit,4; bonus bStr,3;'),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('Damage taken from Dark and Holy attacks -8%', 'bonus2 bSubEle,Ele_Dark,8; bonus2 bSubEle,Ele_Holy,8;'),
        ('When you are hit below half your HP, two of his guard come to stand by you for 20 seconds, at most once every '
         '60 seconds', 'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], [(5, 12, 24), (1, 900, 1800), (22, 30, 60)],
        event='''if (Hp * 2 < MaxHp && gettimetick(2) >= @wardensoath) {
	@wardensoath = gettimetick(2) + 60;
	for (.@i = 0; .@i < 2; .@i++)
		callfunc "F_UniqueSummon", "@wardensguard", 2, 31042, 20000;
	specialeffect2 EF_GUARD;
	showscript "To the gate!", getcharid(3);
}''', exclusive=True, look=2317),
    Unique(61881, "Sentinel's Long Watch", 13152, 96, [], 'She stood at one window for three hundred years, and she never once looked down.', [
        ('DEX +5', 'bonus bDex,5;'),
        ('ATK +13%', 'bonus bAtkRate,13;'),
        ('Ranged physical damage +8%', 'bonus bLongAtkRate,8;'),
        ('Each kill from 7 or more cells away steadies your eye for 8 seconds: Critical +20, and critical damage +15%',
         None),
    ], [(7, 12, 24), (17, 60, 120), (4, 12, 24)],
        kill='''getmapxy .@at$, .@px, .@py;
if (distance(.@x, .@y, .@px, .@py) >= 7)
	bonus_script "{ bonus bCritical,20; bonus bCritAtkRate,15; }", 8, 1|8|1024, 1;''', exclusive=True,
        stats={'Attack': 190}, look=13163),
    Unique(61882, "Geri's Share", 1811, 97, [], 'The Allfather never ate at his own table. He gave it all to the wolves.', [
        ('STR +4, AGI +3', 'bonus bStr,4; bonus bAgi,3;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Triple Attack damage +25%', 'bonus2 bSkillAtk,"MO_TRIPLEATTACK",25;'),
        ('Each kill feeds you: 3% of your HP. At full HP it\'s a mouthful too many instead: ATK +3% for 15 seconds, '
         'stacking up to 5 times', 'bonus bAtkRate,3*@charge61882;'),
    ], [(3, 12, 24), (17, 60, 120), (4, 12, 24)],
        kill='''if (Hp < MaxHp)
	percentheal 3, 0;
else
	callfunc "F_UniqueCharge", 61882, 5, 15, "Mouthfuls";''', exclusive=True, stats={'Attack': 170}, look=1813),
    Unique(61883, "Memory's Own Hat", 2220, 95, [], 'It remembers everybody who ever wore it. It is not impressed.', [
        ('INT +3, DEX +3', 'bonus bInt,3; bonus bDex,3;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('It remembers what you killed last: damage against monsters of the same race +12%', '''if (@ravenhat) {
	bonus2 bAddRace,@ravenhat - 1,12;
	bonus2 bMagicAddRace,@ravenhat - 1,12;
}'''),
    ], [(6, 12, 24), (1, 900, 1800), (7, 12, 24)],
        kill='''.@kind = getmonsterinfo(killedrid, MOB_RACE) + 1;
if (@ravenhat != .@kind) {
	@ravenhat = .@kind;
	recalculatestat;
}''', exclusive=True, look=5530),
    # The Einherjar Forge and the Hall of the Slain (npc/custom/einherjar_people.txt): Ottar gives the apron for Tempered
    # Steel and the ring for Hexed. What Sigrun gives for the whole story depends on whether she keeps the Hall or nobody
    # does, and she makes the garment from the Warlord's signets and the crown from the Queen's feathers. The Einherjar
    # Knights drop the launcher and the Sorceresses the staff.
    Unique(61884, "Ottar's Apron", 2303, 96, [], 'The only thing in the Forge that was never on fire.', [
        ('STR +3, DEX +3', 'bonus bStr,3; bonus bDex,3;'),
        ('Damage taken from Fire attacks -12%', 'bonus2 bSubEle,Ele_Fire,12;'),
        ('ATK +1% and MATK +1% for every refine level of your weapon, up to 10%',
         '.@tempers = min(10,getequiprefinerycnt(EQI_HAND_R)); bonus bAtkRate,.@tempers; bonus bMatkRate,.@tempers;'),
    ], [(5, 12, 24), (1, 900, 1800), (22, 30, 60)], exclusive=True, look=1001631),
    Unique(61885, 'Hexbreaker Ring', 2613, 96, [], 'It was inside a toad. Nobody asked.', [
        ('INT +3, AGI +3', 'bonus bInt,3; bonus bAgi,3;'),
        ('50% resistance to Silence, Curse and Sleep', 'bonus2 bResEff,Eff_Silence,5000; bonus2 bResEff,Eff_Curse,5000; '
         'bonus2 bResEff,Eff_Sleep,5000;'),
        ('Magic damage that you take has a 12% chance to come back as Soul Strike Lv 7',
         'bonus5 bAutoSpellWhenHit,"MG_SOULSTRIKE",7,120,BF_MAGIC,1;'),
    ], [(6, 12, 24), (4, 12, 24), (1, 900, 1800)], exclusive=True, look=2677),
    Unique(61886, "Doorkeeper's Ring", 2613, 99, [], "Come in, or don't. That is the whole job.", [
        ('ATK +5%, MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('Each kill has a 15% chance that somebody from the Hall comes along for 20 seconds: an Einherjar Knight or an '
         'Assassin (up to 2)', None),
    ], [(3, 12, 24), (6, 12, 24), (1, 900, 1800)],
        kill='''if (rand(100) < 15)
	callfunc "F_UniqueSummon", "@hallguests", 2, rand(31046, 31047), 20000;''', exclusive=True, look=490278),
    Unique(61887, 'The Key Under the Mat', 2613, 99, [], 'Everybody knows where it is. That is the point of it.', [
        ('ATK +5%, MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('ASPD +5%', 'bonus bAspdRate,5;'),
        ('Each kill has a 15% chance to leave the door open for 10 seconds: after-cast delay -25%, SP cost of skills -25%',
         None),
    ], [(4, 12, 24), (7, 12, 24), (1, 900, 1800)],
        kill='''if (rand(100) < 15) {
	bonus_script "{ bonus bDelayrate,-25; bonus bUseSPrate,-25; }", 10, 1|8|1024, 1;
	specialeffect2 EF_BLESSING;
}''', exclusive=True, look=490276),
    Unique(61888, 'The Gap in the Ranks', 2501, 98, [], 'They still leave it open. Nobody has ever told them that they could close up.', [
        ('VIT +4, STR +3', 'bonus bVit,4; bonus bStr,3;'),
        ('Max HP +8%', 'bonus bMaxHPrate,8;'),
        ('When you are hit below 30% of your HP, they march around you: for 4 seconds you take 80% less damage, at most '
         'once every 60 seconds', 'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], [(5, 12, 24), (1, 900, 1800), (22, 30, 60)],
        event='''if (Hp * 10 < MaxHp * 3 && gettimetick(2) >= @gapinranks) {
	@gapinranks = gettimetick(2) + 60;
	bonus_script "{ bonus2 bSubRace,RC_All,80; }", 4, 1|8|1024, 1;
	specialeffect2 EF_GUARD;
	showscript "The gap!", getcharid(3);
}''', exclusive=True, look=20712),
    Unique(61889, "The Chooser's Crown", 2220, 99, [], 'It always knew who was next. It never once knew why.', [
        ('STR +3, INT +3, DEX +3', 'bonus bStr,3; bonus bInt,3; bonus bDex,3;'),
        ('Damage against Boss monsters +8%', 'bonus2 bAddClass,Class_Boss,8; bonus2 bMagicAddClass,Class_Boss,8;'),
        ('Each kill chooses the monster within 9 cells with the most HP: its DEF and MDEF are 42% lower for 6 seconds',
         None),
    ], [(3, 12, 24), (6, 12, 24), (1, 900, 1800)],
        kill='''.@n = callfunc("F_UniqueFoes", .@x, .@y, 9, 12, false, .@lined, killedgid);
for (.@i = 0; .@i < .@n; .@i++) {
	getunitdata .@lined[.@i], .@lin;
	if (.@lin[UMOB_HP] <= .@toughness)
		continue;
	.@toughness = .@lin[UMOB_HP];
	.@toughest = .@lined[.@i];
}
if (.@toughest) {
	sc_start SC_ANALYZE, 6000, 3, 10000, SCSTART_NOAVOID, .@toughest;	// 14% a level
	specialeffect EF_LOCKON, AREA, .@toughest;
}''', exclusive=True, look=5875),
    Unique(61890, 'Slagthrower', 13162, 96, ['GS_SPREADATTACK'], 'It throws what is left over when somebody has been made. There is a lot left over.', [
        ('DEX +5', 'bonus bDex,5;'),
        ('ATK +14%', 'bonus bAtkRate,14;'),
        ('Damage against Medium monsters +10%', 'bonus2 bAddSize,Size_Medium,10;'),
        ('Attacks have a 16% chance to cast Spread Attack Lv 7 on the target', 'bonus3 bAutoSpell,"GS_SPREADATTACK",7,160;'),
    ], [(7, 12, 24), (17, 60, 120), (4, 12, 24)], exclusive=True, look=840005),
    Unique(61891, 'Mind the Circle', 1472, 97, [], 'You draw it with your foot, and then you step out of it. Do not forget the second part.', [
        ('INT +5', 'bonus bInt,5;'),
        ('MATK +14%', 'bonus bMatkRate,14;'),
        ('Ghost magic damage +10%', 'bonus2 bMagicAtkEle,Ele_Ghost,10;'),
        ('Each kill has a 20% chance to draw a circle: up to 6 monsters within 3 cells fall asleep for 4 seconds', None),
    ], [(6, 12, 24), (18, 60, 120), (21, 10, 16)],
        kill='''if (rand(100) < 20) {
	.@inside = callfunc("F_UniqueFoes", .@x, .@y, 3, 6, false, .@circle, killedgid);
	for (.@c = 0; .@c < .@inside; .@c++)
		sc_start SC_SLEEP, 4000, 1, 10000, SCSTART_NONE, .@circle[.@c];
}''', exclusive=True, look=1473),
    # Emberfall (npc/custom/ember_people.txt): Oswin gives the cloak for his hares and the gloves for the Weaver's nests,
    # Perrin the mask for his spores, and Tova the tongs for what was left in the fire too long. She also makes the sword
    # and the Gatling gun out of star-iron.
    Unique(61892, "Oswin's Fire Cloak", 2501, 105, [], "He has another one. He doesn't, but he never goes out.",
           fixed('garment', 'VIT', 'AGI') + [
        ('Damage taken from Fire attacks -20%', 'bonus2 bSubEle,Ele_Fire,20;'),
        ("When you're hit, a 10% chance that it catches fire: for 6 seconds ATK and MATK +15%, and damage taken from Fire "
         'attacks -30%', 'autobonus2 "{}",100,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], step='for 10 seconds',
        event='''bonus_script "{ bonus2 bSubEle,Ele_Fire,30; bonus bAtkRate,15; bonus bMatkRate,15; }",
	6 + 4 * callfunc("F_UniqueStep", 61892), 1|8|1024, 1;
specialeffect2 EF_FIREHIT;''', exclusive=True, look=20735),
    Unique(61893, 'Emberweave Gloves', 2613, 105, [], 'You could pick up a kettle in these. She always did.',
           fixed('accessory', 'DEX', 'INT') + [
        ('ASPD +8%, cast time -8%', 'bonus bAspdRate,8; bonus bVariableCastrate,-8;'),
        ('Each kill has a 20% chance to leave a web: up to 4 monsters within 3 cells are stuck for 4 seconds (not bosses)',
         None),
    ], step='up to 8 within 5 cells',
        kill='''if (rand(100) < 20) {
	.@wider = callfunc("F_UniqueStep", 61893);
	.@caught = callfunc("F_UniqueFoes", .@x, .@y, 3 + 2 * .@wider, 4 + 4 * .@wider, 1, .@web, killedgid);
	for (.@w = 0; .@w < .@caught; .@w++)
		sc_start SC_STOP, 4000, 1, 10000, SCSTART_NONE, .@web[.@w];
}''', exclusive=True, look=2604),
    Unique(61894, "Perrin's Spore Mask", 2241, 105, [], 'It smells of nine days in the dark, and of soup.',
           fixed('head', 'INT', 'VIT') + [
        ("Poison, Sleep, Blind and Silence can't touch you", 'bonus2 bResEff,Eff_Poison,10000; '
         'bonus2 bResEff,Eff_Sleep,10000; bonus2 bResEff,Eff_Blind,10000; bonus2 bResEff,Eff_Silence,10000;'),
        ("When you're hit, a 12% chance to breathe the spores out again: up to 5 monsters within 3 cells fall asleep for 4 "
         'seconds, and you recover 6% of your HP and SP, at most once every 5 seconds',
         'autobonus2 "{}",120,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], step='every 3 seconds', event=ground(61894, 'sporesout', 5, 3, '''percentheal 6, 6;
specialeffect2 EF_SLEEPATTACK;
getmapxy .@map$, .@x, .@y;
.@n = callfunc("F_UniqueFoes", .@x, .@y, 3, 5, 0, .@gid);
for (.@i = 0; .@i < .@n; .@i++)
	sc_start SC_SLEEP, 4000, 1, 10000, SCSTART_NONE, .@gid[.@i];'''), exclusive=True, look=5005),
    Unique(61895, "Tova's Quench Tongs", 2613, 105, [], 'For whatever you should not be holding.',
           fixed('accessory', 'STR', 'INT') + [
        ('Damage against Fire monsters +10%', 'bonus2 bAddEle,Ele_Fire,10; bonus2 bMagicAddEle,Ele_Fire,10;'),
        ('Every 12 kills, you quench your weapon: for 10 seconds ATK and MATK +12%, and 20% of DEF and MDEF is ignored',
         None),
    ], step='every 8 kills',
        kill='''if (++@quenchkills >= 12 - 4 * callfunc("F_UniqueStep", 61895)) {
	@quenchkills = 0;
	bonus_script "{ bonus2 bIgnoreDefRaceRate,RC_All,20; bonus2 bIgnoreMdefRaceRate,RC_All,20; bonus bAtkRate,12; " +
		"bonus bMatkRate,12; }", 10, 1|8|1024, 1;
	specialeffect2 EF_SMOKE;
	showscript "Quenched!", getcharid(3), SELF;
}''', exclusive=True, look=1000827),
    Unique(61896, 'The Straight Edge', 1129, 105, [], 'The only side of it that was ever straight. That is where it broke.',
           fixed('weapon', 'STR', 'DEX') + [
        ('Does full damage against every size', 'bonus bNoSizeFix;'),
        ('Attacks have a 10% chance to break the ground open around you (Ignition Break Lv 5)',
         'autobonus "{}",100,1,BF_WEAPON,EVENT;'),
    ], step='Ignition Break Lv 10',
        event='uniquecast "RK_IGNITIONBREAK", 5 + 5 * callfunc("F_UniqueStep", 61896), getcharid(3);', exclusive=True,
        look=1148),
    Unique(61897, 'Long Breath', 13157, 105, ['RL_FIRE_RAIN'],
           'She built it like a bellows: it breathes in once, and then it breathes out for a very long time.',
           fixed('weapon', 'DEX', 'AGI') + [
        ('Fire Rain damage +30%', 'bonus2 bSkillAtk,"RL_FIRE_RAIN",30;'),
        ('Every 4th Fire Rain ends with Round Trip Lv 5 around you', on_skills(['RL_FIRE_RAIN'])),
    ], step='every 3rd', event=every(61897, 4, 3, 'uniquecast "RL_R_TRIP", 5, getcharid(3);'), exclusive=True,
        look=13158),
    # Gloamhaven Manor (#269): Vane drops the rapier and the shard, Butler Graves the bell and Gnasher the whistle. Isolde
    # leaves one of the three lockets to whoever ends the wedding (npc/custom/gloam_people.txt).
    Unique(61898, "Vane's Rapier", 1126, 48, [], 'He salutes with it first. Afterward he says you moved.', [
        ('CRIT +10', 'bonus bCritical,10;'),
        ('Damage against Demi-Human monsters +10%', 'bonus2 bAddRace,RC_DemiHuman,10;'),
        ('Attacks have a 10% chance that his shadow strikes, too, from behind (Back Stab Lv 5)',
         'autobonus "{}",100,1,BF_WEAPON,EVENT;'),
    ], [(3, 9, 18), (4, 9, 18), (17, 40, 80)], event='uniquecast "RG_BACKSTAP", 5;', exclusive=True, look=1110),
    Unique(61899, 'Shard of the Gloaming Mirror', 2104, 48, [], 'It has an edge where somebody tried to see the rest.', [
        ('Damage taken from Ghost attacks -15%', 'bonus2 bSubEle,Ele_Ghost,15;'),
        ("When you're hit, a 10% chance that it looks back: for 5 seconds damage taken is 10% lower, and melee attackers take "
         '40% of their damage themselves', 'autobonus2 "{}",100,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
        ('The Gloaming Mirror works again after 5 seconds instead of 10', None),
    ], [(5, 7, 14), (20, 30, 45), (9, 7, 14)],
        event='''bonus_script "{ bonus bShortWeaponDamageReturn,40; bonus2 bSubClass,Class_All,10; }", 5, 1|8|1024, 1;
specialeffect2 EF_GUARD;''', exclusive=True, look=2114),
    Unique(61900, 'Midnight Bell', 2613, 44, [], 'Every guest in the house knows it, and nobody has ever been glad to hear it.', [
        ('Cast time -8%', 'bonus bVariableCastrate,-8;'),
        ('Every 12 kills, it strikes midnight: for 8 seconds your skills cost no SP, and cast time is halved', None),
    ], [(6, 7, 14), (7, 7, 14), (14, 6, 12)], kill='''if (++@midnightkills >= 12) {
	@midnightkills = 0;
	bonus_script "{ bonus bUseSPrate,-100; bonus bVariableCastrate,-50; }", 8, 1|8|1024, 1;
	specialeffect2 EF_SONICBLOWHIT;
	showscript "Midnight!", getcharid(3), SELF;
}''', exclusive=True, look=2622),
    Unique(61901, "Houndmaster's Whistle", 2613, 44, [], "You can't hear it. That doesn't mean nobody did.", [
        ('ASPD +5%', 'bonus bAspdRate,5;'),
        ('Damage against Brute monsters +10%', 'bonus2 bAddRace,RC_Brute,10; bonus2 bMagicAddRace,RC_Brute,10;'),
        ('Each kill has a 12% chance to whistle up a hound that fights for you for 20 seconds, up to 2', None),
    ], [(3, 7, 14), (4, 7, 14), (17, 25, 50)], kill='if (rand(100) < 12)\n\tcallfunc "F_UniqueSummon", "@vanehounds", 2, 1106, 20000;',
        exclusive=True, look=6124),
    Unique(61902, 'Locket of the Wolf', 2611, 45, [], 'His face is in it now. He looks as if somebody had just called him.', [
        ('Ranged damage +8%', 'bonus bLongAtkRate,8;'),
        ("Each kill has a 15% chance that you run like the warden did: for 6 seconds ranged damage +12%, and you walk faster",
         None),
    ], [(3, 9, 18), (4, 9, 18), (17, 40, 80)], kill='''if (rand(100) < 15) {
	bonus_script "{ bonus bLongAtkRate,12; bonus bSpeedRate,25; }", 6, 1|8|1024, 1;
	specialeffect2 EF_WIND;
}''', exclusive=True, look=2714),
    Unique(61903, 'Locket of the Lantern', 2611, 45, [], "A lantern and a moon. It's the whole crest, with nothing broken off.", [
        ('Max HP +6%', 'bonus bMaxHPrate,6;'),
        ("When you're hit, a 12% chance that the house stands by you: for 6 seconds damage taken is 12% lower, and ATK is 8% "
         'higher', 'autobonus2 "{}",120,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], [(3, 9, 18), (5, 9, 18), (17, 40, 80)],
        event='''bonus_script "{ bonus2 bSubClass,Class_All,12; bonus bAtkRate,8; }", 6, 1|8|1024, 1;
specialeffect2 EF_GUARD;''', exclusive=True, look=2714),
    Unique(61904, 'Locket of the Moon', 2611, 45, [], "It was never hers to command. It's yours to carry, though.", [
        ('MATK +5%, healing skills +10%', 'bonus bMatkRate,5; bonus bHealPower,10;'),
        ('Each kill has a 15% chance that the moon comes out: you recover 5% of your SP, and for 6 seconds cast time is 20% '
         'lower', None),
    ], [(6, 9, 18), (7, 9, 18), (14, 8, 16)], kill='''if (rand(100) < 15) {
	percentheal 0, 5;
	bonus_script "{ bonus bVariableCastrate,-20; }", 6, 1|8|1024, 1;
	specialeffect2 EF_LIGHTSPHERE;
}''', exclusive=True, look=2714),
    # Uniques any job can use, two to four for each act's levels.
    Unique(61192, 'Second Wind Sash', 2501, 8, [], 'Tied tight, it reminds you to breathe.', [
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('When hit below 30% HP, restore 25% of your HP, at most once a minute',
         'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], [(1, 150, 300), (5, 5, 10), (21, 4, 7)],
        event='''if (Hp * 10 < MaxHp * 3 && gettimetick(2) >= @sashwind) {
	@sashwind = gettimetick(2) + 60;
	percentheal 25, 0;
	specialeffect2 EF_HEAL2;
	showscript "Second wind!", getcharid(3);
}'''),
    Unique(61193, 'Tinderbox Pouch', 2611, 12, [], 'Whatever falls near it tends to catch.', [
        ('ATK +5% and MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ('Kills have a 25% chance to set the corpse alight, casting Fire Ball Lv 5 on up to 3 monsters nearby', None),
    ], [(8, 5, 10), (24, 4, 8), (244, 20, 30)],
        kill='if (rand(100) < 25)\n\tcallfunc "F_UniqueAreaCast", "MG_FIREBALL", 5, .@x, .@y, 3, 3, killedgid;',
        look=2627),
    Unique(61194, 'Heirloom Signet', 2611, 22, [], 'Every hand that wore it left it a little heavier.', [
        ('All stats +1 for every 20 Legacy levels (up to +5), or for every 10 at rank 5',
         'bonus bAllStats,min(5, #LegacyLv / (20 - 2 * min(5, wornrank(61194))));'),
        ('Legacy XP from kills +25%', None),
    ], [(1, 150, 300), (2, 35, 70), (242, 10, 15)]),
    Unique(61195, "Naturalist's Spectacles", 2203, 28, [], 'Ground to see the small things that matter.', [
        ('Damage +1% for every 20 monsters mastered in your bestiary (up to +15%), or for every 15 at rank 5',
         '.@n = min(15, getarraysize(#BestMastered) / (20 - min(5, wornrank(61195))));\n'
         'bonus2 bAddRace,RC_All,.@n;\n'
         'bonus2 bMagicAddRace,RC_All,.@n;'),
        ('Your kills count twice toward the bestiary, and 2.5 times at rank 5', None),
    ], [(7, 5, 10), (18, 10, 20), (244, 20, 30)]),
    Unique(61196, 'Wardstone Ring', 2613, 35, [], 'The stone is cold, and the cold keeps things out.', [
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('When hit, 8% chance to cast Kyrie Eleison Lv 5 on yourself',
         'bonus5 bAutoSpellWhenHit,"PR_KYRIE",5,80,BF_WEAPON|BF_MAGIC,0;'),
    ], [(5, 7, 14), (9, 7, 14), (21, 6, 9)]),
    Unique(61197, "Soulbinder's Shroud", 2501, 42, [], 'What dies near it does not get to leave.', [
        ('MDEF +3', 'bonus bMdef,3;'),
        ('Kills have a 25% chance to raise the slain monster to fight for you for 30 seconds (up to 3, not bosses)',
         None),
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
    ], [(6, 7, 14), (2, 60, 120), (22, 15, 30)],
        kill='''if (rand(100) < 25 && (getmonsterinfo(killedrid, MOB_MODE) & $@BossModes) != $@BossModes)
	callfunc "F_UniqueSummon", "@soulbound", 3, killedrid, 30000;''', stats={'Defense': 2}),
    Unique(61198, "Bounty Hunter's Hat", 2220, 48, [], 'The brim has a notch for every one that ran.', [
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
        ('Killing an elite monster or a boss restores 20% HP and 10% SP and gives a Bounty for 30 seconds: '
         'ATK +15%, '
         'MATK +15% and movement speed +10%', None),
        ('Max HP +21%', 'bonus bMaxHPrate,21;'),
    ], [(13, 8, 16), (14, 8, 16), (243, 80, 160)],
        kill='''if (.@unit[UMOB_ELITE] == 1 || ((getmonsterinfo(killedrid, MOB_MODE) & $@BossModes) == $@BossModes)) {
	percentheal 20, 10;
	bonus_script "{ bonus bAtkRate,15; bonus bMatkRate,15; bonus bSpeedRate,10; }", 30, 1|8|1024, 1;
	showscript "Bounty!", getcharid(3);
}''', look=5075, stats={'Defense': 3}),
    Unique(61199, 'Mirrorhide Vest', 2305, 55, [], 'Whatever looks at it too long sees itself.', [
        ('Reflects 15% of melee damage taken', 'bonus bShortWeaponDamageReturn,15;'),
        ('20% chance to reflect targeted spells', 'bonus bMagicDamageReturn,20;'),
        ('Damage taken from Boss monsters -15%', 'bonus2 bSubClass,Class_Boss,15;'),
        ('Max HP +11%', 'bonus bMaxHPrate,11;'),
    ], [(5, 9, 18), (9, 9, 18), (220, 10, 15)], stats={'Defense': 5}),
    Unique(61200, "Apothecary's Bandolier", 2613, 60, [],
           'Every loop holds a bottle, and every bottle a second chance.', [
        ('HP recovered from potions and other healing items +100%', 'bonus bAddItemHealRate,100;'),
        ('SP recovered from potions and other healing items +100%', 'bonus bAddItemSPHealRate,100;'),
        ('When hit below 75% HP, you drink the biggest healing potion in your bag, at most twice a second',
         'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
        ('All stats +4', 'bonus bAllStats,4;'),
    ], [(1, 900, 1800), (11, 55, 110), (12, 55, 110)],
        event='''if (Hp * 100 < MaxHp * 75 && gettimetick(0) >= @quaff) {
	@quaff = gettimetick(0) + 500;
	deltimer "Uniques::OnQuaff";
	addtimer 1, "Uniques::OnQuaff";
}''', labels='''// Apothecary's Bandolier: drinks the biggest healing potion in the bag.
OnQuaff:
	if (isdead() || !isequipped(61200))
		end;
	// Biggest first: White, Condensed White, Large Health, Yellow, Condensed Yellow, Medium Health, Orange, Red,
	// Condensed Red and Health Potions
	setarray .@potions, 504, 547, 60012, 503, 546, 60011, 502, 501, 545, 60010;
	for (.@i = 0; .@i < getarraysize(.@potions); .@i++) {
		if (countitem(.@potions[.@i])) {
			delitem .@potions[.@i], 1;
			consumeitem .@potions[.@i];
			end;
		}
	}
	end;''', look=2627),
    Unique(61201, 'Flowstep Treads', 2401, 65, [], 'Once they start moving, they hate to stop.', [
        ('FLEE +10', 'bonus bFlee,10;'),
        ('Kills give Flow for 8 seconds: ASPD +10%, cast time -15% and FLEE +30', None),
        ('Max HP +17%', 'bonus bMaxHPrate,17;'),
    ], [(4, 12, 24), (22, 30, 60), (23, 8, 12)],
        kill='bonus_script "{ bonus bAspdRate,10; bonus bCastrate,-15; bonus bFlee,30; }", 8, 1|8|1024, 1;',
        stats={'Defense': 3}),
    Unique(61202, "Chainbreaker's Mask", 2237, 68, [], 'Nothing has held its wearer for long.', [
        ('Immunity to Silence, Blind and Curse',
         'bonus2 bResEff,Eff_Silence,10000; bonus2 bResEff,Eff_Blind,10000; bonus2 bResEff,Eff_Curse,10000;'),
        ('When hit, 20% chance to shake off Stun, Poison, Bleeding and Confusion',
         'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
    ], [(21, 10, 16), (9, 12, 24), (10, 13, 26)],
        event='''if (rand(100) < 20) {
	deltimer "Uniques::OnBreakFree";
	addtimer 100, "Uniques::OnBreakFree";
}''', labels='''// Chainbreaker's Mask: ends the ailments 100 ms after the hit, so it also clears any the hit itself
// inflicted.
OnBreakFree:
	if (isdead() || !isequipped(61202)
		|| !(getstatus(SC_STUN) || getstatus(SC_POISON) || getstatus(SC_BLEEDING) || getstatus(SC_CONFUSION)))
		end;
	sc_end SC_STUN;
	sc_end SC_POISON;
	sc_end SC_BLEEDING;
	sc_end SC_CONFUSION;
	showscript "Break free!", getcharid(3);
	end;''', look=2218),
    Unique(61203, "Trophy Hunter's Crest", 2220, 72, [], 'It hungers for one kind of head at a time.', [
        ('ATK +7% and MATK +7%', 'bonus bAtkRate,7; bonus bMatkRate,7;'),
        ('Each kill of the same race in a row gives +2% damage against that race, or +4% at rank 5 (up to +20%); '
         'killing another race starts over',
         '.@n = min(20, 20 * @trophy / (10 - min(5, wornrank(61203))));\n'
         'bonus2 bAddRace,@trophyrace,.@n; bonus2 bMagicAddRace,@trophyrace,.@n;'),
    ], [(3, 12, 24), (6, 12, 24), (244, 40, 60)],
        kill='''.@race = getmonsterinfo(killedrid, MOB_RACE);
.@n = .@race == @trophyrace ? min(10 - min(5, wornrank(61203)), @trophy + 1) : 1;
if (.@race != @trophyrace || .@n != @trophy) {
	@trophyrace = .@race;
	@trophy = .@n;
	showscript "Trophy " + .@n, getcharid(3), SELF;
	recalculatestat;
}''', look=5292, stats={'Defense': 4}),
    Unique(61204, "Conqueror's Standard", 2501, 76, [], 'It has flown over every throne it toppled.', [
        ('Damage against Boss monsters +15%', 'bonus2 bAddClass,Class_Boss,15; bonus2 bMagicAddClass,Class_Boss,15;'),
        ('Damage taken from Boss monsters -10%', 'bonus2 bSubClass,Class_Boss,10;'),
        ('Killing a boss restores all HP and SP and gives Conquest for 30 seconds: ATK +10%, MATK +10% and movement '
         'speed +10%', None),
    ], [(13, 11, 22), (14, 11, 22), (9, 12, 24)],
        kill='''if ((getmonsterinfo(killedrid, MOB_MODE) & $@BossModes) == $@BossModes) {
	percentheal 100, 100;
	bonus_script "{ bonus bAtkRate,10; bonus bMatkRate,10; bonus bSpeedRate,10; }", 30, 1|8|1024, 1;
	specialeffect2 EF_ANGELUS;
	showscript "Conquest!", getcharid(3);
}''', stats={'Defense': 3}),
    Unique(61205, 'Bulwark of the Last Stand', 2305, 80, [], 'Dented everywhere, broken nowhere.', [
        ('Max HP +10%', 'bonus bMaxHPrate,10;'),
        ('When hit below 30% HP, take 40% less damage for 6 seconds, at most once every 30 seconds',
         'autobonus2 "{}",1000,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;'),
        ('Max HP +5%', 'bonus bMaxHPrate,5;'),
    ], [(5, 12, 24), (9, 12, 24), (220, 13, 20)],
        event='''if (Hp * 10 < MaxHp * 3 && gettimetick(2) >= @laststand) {
	@laststand = gettimetick(2) + 30;
	bonus_script "{ bonus2 bSubRace,RC_All,40; }", 6, 1|8|1024, 1;
	specialeffect2 EF_STEELBODY;
	showscript "Last stand!", getcharid(3);
}''', stats={'Defense': 7}),
    Unique(61206, 'Sandals of Serenity', 2401, 85, [], 'Walk softly, and the world waits for you.', [
        ('SP cost -15%', 'bonus bUseSPrate,-15;'),
        ('After-cast delay -10%', 'bonus bDelayrate,-10;'),
        ('Kills have a 10% chance to give Clarity for 5 seconds: skills cost no SP', None),
        ('Max HP +7%', 'bonus bMaxHPrate,7;'),
    ], [(6, 12, 24), (10, 13, 26), (12, 55, 110)],
        kill='''if (rand(100) < 10) {
	bonus_script "{ bonus bUseSPrate,-100; }", 5, 1|8|1024, 1;
	showscript "Clarity!", getcharid(3);
}''', stats={'Defense': 4}),
    Unique(61207, 'Worldrender Sigil', 2611, 90, [], 'Armor, wards, scales: it does not care.', [
        ('ATK +5% and MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;'),
        ("Ignores 15% of monsters' DEF and MDEF",
         'bonus2 bIgnoreDefRaceRate,RC_All,15; bonus2 bIgnoreMdefRaceRate,RC_All,15;'),
        ("Attacks and spells have an 8% chance to give Rend for 5 seconds: ignore all of monsters' DEF and MDEF",
         'autobonus "{ bonus2 bIgnoreDefRaceRate,RC_All,100; bonus2 bIgnoreMdefRaceRate,RC_All,100; }",80,5000,'
         'BF_WEAPON|BF_MAGIC,"{ specialeffect2 EF_POTION_BERSERK; }";'),
    ], [(13, 11, 22), (14, 11, 22), (7, 12, 24)]),
    Unique(61208, "Ascendant's Laurel", 2220, 95, [], 'Worn by those who have nothing left to prove, and prove it.', [
        ('All stats +5', 'bonus bAllStats,5;'),
        ('Experience from monsters +10%', 'bonus2 bExpAddRace,RC_All,10;'),
        ('Kills have a 10% chance to give Ascendance for 10 seconds: ATK +10%, MATK +10%, ASPD +10% and cast time '
         '-10%', None),
    ], [(9, 12, 24), (10, 13, 26), (242, 16, 24)],
        kill='''if (rand(100) < 10) {
	bonus_script "{ bonus bAtkRate,10; bonus bMatkRate,10; bonus bAspdRate,10; bonus bCastrate,-10; }", 10,
		1|8|1024, 1;
	specialeffect2 EF_GLORIA;
}''', look=5185, stats={'Defense': 5}),
    # The class audit's pairs (#293): enablers let anyone use another class's skill at a fixed level, and payoffs strengthen
    # those skills from slots every class has. Each drops from its own monster, on a map of its own.
    Unique(61725, 'Hymnal Locket', 2603, 24, [], 'The page inside is folded so small that only the tune still shows.', [
        ('Enables Heal Lv 3', 'skill "AL_HEAL",3;'),
        ('Heal costs 25% less SP', 'bonus2 bSkillUseSPrate,"AL_HEAL",25;'),
    ], [(5, 5, 10), (2, 35, 70), (12, 20, 40)], exclusive=True),
    Unique(61726, 'Ledger of Coin', 2611, 17, [], 'Every page is a debt. None of them are yours.', [
        ('Enables Mammonite Lv 5', 'skill "MC_MAMMONITE",5;'),
        ('Attacks have an 8% chance to Stun the target', 'bonus2 bAddEff,Eff_Stun,800;'),
    ], [(243, 50, 100), (3, 5, 10), (8, 5, 10)], exclusive=True),
    Unique(61727, "Viper's Tooth Charm", 2501, 23, [], 'It hangs from the collar and points at whoever you dislike.', [
        ('Enables Envenom Lv 5', 'skill "TF_POISON",5;'),
        ('Attacks have an 8% chance to Poison the target', 'bonus2 bAddEff,Eff_Poison,800;'),
    ], [(4, 5, 10), (17, 15, 30), (22, 10, 20)], exclusive=True),
    Unique(61728, "Pilgrim's Sandals", 2401, 27, [], 'They know the way. You only have to keep up.', [
        ('Enables Increase AGI Lv 3, on yourself only', 'skill "AL_INCAGI",3;'),
        ('Movement speed +3%', 'bonus bSpeedAddRate,3;'),
    ], [(4, 5, 10), (5, 5, 10), (11, 20, 40)], exclusive=True),
    Unique(61729, 'Shoulder of the Storm', 2505, 23, [], 'The lining is scorched. The outside has never been warmer.', [
        ('Enables Magnum Break Lv 5', 'skill "SM_MAGNUM",5;'),
        ('Damage taken from Fire attacks -5%', 'bonus2 bSubEle,Ele_Fire,5;'),
    ], [(3, 5, 10), (1, 150, 300), (17, 15, 30)], exclusive=True),
    Unique(61730, 'Kindling Gauntlet', 2604, 29, ['MG_FIREBOLT'], 'Snap your fingers. Then snap them again.', [
        ('Fire Bolt damage +30%', 'bonus2 bSkillAtk,"MG_FIREBOLT",30;'),
        ('Fire Bolt has a 15% chance to strike again',
         'bonus4 bAutoSpellOnSkill,"MG_FIREBOLT","MG_FIREBOLT",%s,150;' % lv('MG_FIREBOLT')),
    ], [(14, 4, 8), (6, 5, 10), (2, 35, 70)], exclusive=True),
    Unique(61731, 'Spark Ring', 2601, 11, ['MG_LIGHTNINGBOLT', 'MG_COLDBOLT'], 'Cold on one side, humming on the other.', [
        ('Lightning Bolt and Cold Bolt damage +20%',
         'bonus2 bSkillAtk,"MG_LIGHTNINGBOLT",20; bonus2 bSkillAtk,"MG_COLDBOLT",20;'),
        ('Lightning Bolt and Cold Bolt each have a 15% chance to call down the other',
         'bonus4 bAutoSpellOnSkill,"MG_LIGHTNINGBOLT","MG_COLDBOLT",%s,150; '
         'bonus4 bAutoSpellOnSkill,"MG_COLDBOLT","MG_LIGHTNINGBOLT",%s,150;' % (lv('MG_COLDBOLT'), lv('MG_LIGHTNINGBOLT'))),
    ], [(170, 6, 10), (6, 5, 10), (19, 15, 30)], exclusive=True),
    Unique(61732, "Mender's Bracer", 2604, 14, ['AL_HEAL'], 'Wrapped by somebody who was in a hurry and still did it well.', [
        ('Heal heals 15% more', 'bonus2 bSkillHeal,"AL_HEAL",15;'),
        ('Heal can be cast again 20% sooner', 'bonus2 bSkillDelay,"AL_HEAL",-200;'),
    ], [(6, 5, 10), (5, 5, 10), (21, 4, 7)], exclusive=True),
    Unique(61733, "Toll-Taker's Clasp", 2607, 40, ['MC_MAMMONITE', 'TF_POISON'], 'The dead pay to pass. So does everybody else.', [
        ('Mammonite and Envenom damage +40%', 'bonus2 bSkillAtk,"MC_MAMMONITE",40; bonus2 bSkillAtk,"TF_POISON",40;'),
        ('Envenom has a 30% chance to also strike with Mammonite',
         'bonus4 bAutoSpellOnSkill,"TF_POISON","MC_MAMMONITE",%s,300;' % lv('MC_MAMMONITE')),
    ], [(3, 7, 14), (8, 7, 14), (18, 15, 30)], exclusive=True),
    Unique(61734, 'Brimstone Treads', 2405, 44, ['SM_MAGNUM', 'TF_POISON'], 'Whatever it stepped in is still burning.', [
        ('Magnum Break and Envenom damage +40%', 'bonus2 bSkillAtk,"SM_MAGNUM",40; bonus2 bSkillAtk,"TF_POISON",40;'),
        ('Magnum Break has a 30% chance to Poison each target', 'bonus3 bAddEffOnSkill,"SM_MAGNUM",Eff_Poison,3000;'),
        ('Envenom has a 25% chance to set off Magnum Break',
         'bonus4 bAutoSpellOnSkill,"TF_POISON","SM_MAGNUM",%s,250;' % lv('SM_MAGNUM')),
    ], [(5, 7, 14), (1, 300, 600), (22, 15, 30)], exclusive=True),
    Unique(61735, 'Crucible Cap', 2226, 46, ['SM_MAGNUM', 'MC_MAMMONITE'], 'Poured from the bottom of the pot, where the coins ended up.', [
        ('Magnum Break and Mammonite damage +40%',
         'bonus2 bSkillAtk,"SM_MAGNUM",40; bonus2 bSkillAtk,"MC_MAMMONITE",40;'),
        ('Mammonite has a 25% chance to set off Magnum Break',
         'bonus4 bAutoSpellOnSkill,"MC_MAMMONITE","SM_MAGNUM",%s,250;' % lv('SM_MAGNUM')),
    ], [(3, 9, 18), (17, 40, 80), (1, 550, 1100)], exclusive=True),
    Unique(61736, "Courier's Whistle", 2607, 43, ['AL_INCAGI'], 'One blow to warn the road, and then you are past it.', [
        ('Casting Increase AGI also gives ASPD +10% and FLEE +20 for 2 minutes',
         'autobonus3 "{ bonus bAspdRate,10; bonus bFlee,20; }",1000,120000,"AL_INCAGI","{ specialeffect2 EF_HASTEUP; }";'),
        ('AGI +5', 'bonus bAgi,5;'),
    ], [(4, 7, 14), (16, 6, 9), (22, 15, 30)], exclusive=True),
]

# The older skills that rank among a third class's top three in the calculator (portal/src/calc/report.ts) and have no
# endgame unique of their own, so the Act uniques built around them may be re-forged past level 99 (PROGRESSION.md,
# Uniques and mythics).
OLDER_SKILLS = ('AC_DOUBLE', 'AS_SONICBLOW', 'PR_MAGNUS')
REFORGED = [u for u in UNIQUES if u.level < 100 and u.skills and u.skills[0] in OLDER_SKILLS]

# Skills that hand-written uniques support from npc/custom/uniques.txt rather than their item scripts.
HAND_WRITTEN = {'MG_SAFETYWALL': ['Ironwood Staff'], 'PR_SANCTUARY': ['Robe of the Pilgrim Saint'],
                'KN_TWOHANDQUICKEN': ['Ruinous Claymore'], 'WZ_METEOR': ['Starlight Pendant'],
                'AS_SONICBLOW': ['Ninefold Katar'], 'AL_HEAL': ['Rosary of Mercy'], 'SM_MAGNUM': ['Pulseheart Charm']}

# The skills a build can grow around, by class, that UNIQUES.md tracks. The third classes' are those
# their endgame uniques support.
TARGETS = {
    'Swordman': ['SM_BASH', 'SM_PROVOKE', 'SM_MAGNUM', 'SM_ENDURE'],
    'Mage': ['MG_NAPALMBEAT', 'MG_SOULSTRIKE', 'MG_COLDBOLT', 'MG_FIREBOLT', 'MG_LIGHTNINGBOLT', 'MG_FROSTDIVER',
             'MG_FIREBALL', 'MG_FIREWALL', 'MG_THUNDERSTORM', 'MG_SAFETYWALL', 'MG_STONECURSE', 'MG_ENERGYCOAT'],
    'Archer': ['AC_DOUBLE', 'AC_SHOWER', 'AC_CHARGEARROW', 'AC_CONCENTRATION'],
    'Acolyte': ['AL_HEAL', 'AL_HOLYLIGHT', 'AL_BLESSING', 'AL_INCAGI', 'AL_DECAGI', 'AL_ANGELUS', 'AL_CRUCIS',
                'AL_PNEUMA'],
    'Merchant': ['MC_MAMMONITE', 'MC_CARTREVOLUTION'],
    'Thief': ['TF_STEAL', 'TF_HIDING', 'TF_POISON', 'TF_BACKSLIDING', 'TF_SPRINKLESAND'],
    'Knight': ['KN_PIERCE', 'KN_BRANDISHSPEAR', 'KN_SPEARSTAB', 'KN_SPEARBOOMERANG', 'KN_BOWLINGBASH',
               'KN_TWOHANDQUICKEN', 'KN_AUTOCOUNTER', 'KN_CHARGEATK'],
    'Wizard': ['WZ_FIREPILLAR', 'WZ_SIGHTRASHER', 'WZ_METEOR', 'WZ_JUPITEL', 'WZ_VERMILION', 'WZ_WATERBALL',
               'WZ_ICEWALL', 'WZ_FROSTNOVA', 'WZ_STORMGUST', 'WZ_EARTHSPIKE', 'WZ_HEAVENDRIVE', 'WZ_QUAGMIRE',
               'WZ_SIGHTBLASTER'],
    'Hunter': ['HT_LANDMINE', 'HT_BLASTMINE', 'HT_CLAYMORETRAP', 'HT_FREEZINGTRAP', 'HT_BLITZBEAT',
               'HT_PHANTASMIC'],
    'Priest': ['PR_SANCTUARY', 'PR_KYRIE', 'PR_MAGNIFICAT', 'PR_GLORIA', 'PR_IMPOSITIO', 'PR_ASPERSIO',
               'PR_LEXAETERNA', 'PR_LEXDIVINA', 'PR_TURNUNDEAD', 'PR_MAGNUS'],
    'Blacksmith': ['BS_HAMMERFALL', 'BS_ADRENALINE', 'BS_WEAPONPERFECT', 'BS_OVERTHRUST'],
    'Assassin': ['AS_CLOAKING', 'AS_SONICBLOW', 'AS_GRIMTOOTH', 'AS_VENOMDUST', 'AS_SPLASHER'],
    'Crusader': ['CR_SHIELDCHARGE', 'CR_SHIELDBOOMERANG', 'CR_REFLECTSHIELD', 'CR_HOLYCROSS', 'CR_GRANDCROSS',
                 'CR_SPEARQUICKEN'],
    'Sage': ['SA_AUTOSPELL', 'SA_FLAMELAUNCHER', 'SA_FROSTWEAPON', 'SA_LIGHTNINGLOADER', 'SA_SEISMICWEAPON',
             'SA_VOLCANO', 'SA_DELUGE', 'SA_VIOLENTGALE'],
    'Bard': ['BA_MUSICALSTRIKE', 'BA_FROSTJOKER', 'BA_DISSONANCE', 'BA_WHISTLE', 'BA_ASSASSINCROSS', 'BA_POEMBRAGI',
             'BA_APPLEIDUN'],
    'Dancer': ['DC_THROWARROW', 'DC_SCREAM', 'DC_UGLYDANCE', 'DC_HUMMING', 'DC_DONTFORGETME', 'DC_FORTUNEKISS',
               'DC_SERVICEFORYOU'],
    'Monk': ['MO_INVESTIGATE', 'MO_FINGEROFFENSIVE', 'MO_EXTREMITYFIST', 'MO_CHAINCOMBO', 'MO_COMBOFINISH',
             'MO_CALLSPIRITS'],
    'Alchemist': ['AM_DEMONSTRATION', 'AM_ACIDTERROR', 'AM_CANNIBALIZE', 'AM_POTIONPITCHER'],
    'Rogue': ['RG_BACKSTAP', 'RG_STEALCOIN', 'RG_RAID', 'RG_STRIPWEAPON', 'RG_STRIPSHIELD', 'RG_STRIPARMOR',
              'RG_STRIPHELM'],
    'Lord_Knight': ['LK_SPIRALPIERCE', 'LK_BERSERK', 'LK_AURABLADE', 'LK_CONCENTRATION', 'LK_HEADCRUSH',
                    'LK_JOINTBEAT'],
    'High_Wizard': ['HW_GRAVITATION', 'HW_NAPALMVULCAN', 'HW_MAGICPOWER'],
    'Sniper': ['SN_SHARPSHOOTING', 'SN_FALCONASSAULT'],
    'High_Priest': ['HP_ASSUMPTIO'],
    'Whitesmith': ['WS_CARTTERMINATION', 'WS_CARTBOOST'],
    'Assassin_Cross': ['ASC_EDP', 'ASC_BREAKER', 'ASC_METEORASSAULT'],
    'Paladin': ['PA_SHIELDCHAIN', 'PA_PRESSURE', 'PA_GOSPEL'],
    'Professor': ['PF_DOUBLECASTING'],
    'Clown_and_Gypsy': ['CG_ARROWVULCAN', 'CG_TAROTCARD'],
    'Champion': ['CH_TIGERFIST', 'CH_CHAINCRUSH'],
    'Creator': ['CR_ACIDDEMONSTRATION'],
    'Stalker': ['ST_FULLSTRIP'],
    'Taekwon': ['TK_STORMKICK', 'TK_DOWNKICK', 'TK_TURNKICK', 'TK_COUNTER', 'TK_JUMPKICK'],
    'Star_Gladiator': ['SG_FUSION', 'SG_SUN_WARM', 'SG_MOON_WARM', 'SG_STAR_WARM'],
    'Soul_Linker': ['SL_STIN', 'SL_STUN', 'SL_SMA', 'SL_KAITE', 'SL_KAUPE', 'SL_KAAHI'],
    'Gunslinger': ['GS_TRACKING', 'GS_DESPERADO', 'GS_RAPIDSHOWER', 'GS_GATLINGFEVER', 'GS_SPREADATTACK',
                   'GS_PIERCINGSHOT'],
    'Ninja': ['NJ_KASUMIKIRI', 'NJ_KOUENKA', 'NJ_HUUMA', 'NJ_BAKUENRYU', 'NJ_HYOUSYOURAKU', 'NJ_RAIGEKISAI',
              'NJ_ISSEN', 'NJ_UTSUSEMI', 'NJ_BUNSINJYUTSU'],
    'Rune_Knight': ['RK_SONICWAVE', 'RK_WINDCUTTER', 'RK_IGNITIONBREAK', 'RK_HUNDREDSPEAR', 'RK_DRAGONBREATH',
                    'RK_DRAGONBREATH_WATER'],
    'Royal_Guard': ['LG_HESPERUSLIT', 'LG_OVERBRAND', 'LG_BANISHINGPOINT', 'LG_CANNONSPEAR', 'LG_EARTHDRIVE'],
    'Warlock': ['WL_SOULEXPANSION', 'WL_HELLINFERNO', 'WL_JACKFROST', 'WL_CRIMSONROCK', 'WL_COMET'],
    'Sorcerer': ['SO_CLOUD_KILL', 'SO_POISON_BUSTER', 'SO_PSYCHIC_WAVE', 'SO_VARETYR_SPEAR', 'SO_FIREWALK',
                 'SO_ELECTRICWALK'],
    'Ranger': ['RA_WUGSTRIKE', 'RA_AIMEDBOLT', 'RA_ARROWSTORM', 'RA_CLUSTERBOMB', 'RA_FIRINGTRAP',
               'RA_ICEBOUNDTRAP'],
    'Minstrel_and_Wanderer': ['BA_MUSICALSTRIKE', 'DC_THROWARROW', 'WM_GREAT_ECHO', 'WM_REVERBERATION',
                              'WM_SEVERE_RAINSTORM', 'WM_METALICSOUND'],
    'Archbishop': ['AB_JUDEX', 'AB_ADORAMUS', 'AB_DUPLELIGHT', 'PR_MAGNUS', 'AB_CHEAL'],
    'Sura': ['SR_DRAGONCOMBO', 'SR_RIDEINLIGHTNING', 'SR_GATEOFHELL', 'SR_RAMPAGEBLASTER', 'SR_TIGERCANNON'],
    'Mechanic': ['NC_POWERSWING', 'NC_BOOSTKNUCKLE', 'NC_ARMSCANNON', 'NC_AXETORNADO', 'NC_COLDSLOWER'],
    'Genetic': ['GN_CART_TORNADO', 'GN_CARTCANNON', 'GN_CRAZYWEED', 'GN_SPORE_EXPLOSION', 'GN_WALLOFTHORN'],
    'Guillotine_Cross': ['GC_CROSSIMPACT', 'GC_ROLLINGCUTTER', 'GC_CROSSRIPPERSLASHER', 'GC_COUNTERSLASH', 'GC_DARKCROW'],
    'Shadow_Chaser': ['SC_TRIANGLESHOT', 'SC_FATALMENACE', 'SC_FEINTBOMB', 'SC_AUTOSHADOWSPELL', 'SC_CHAOSPANIC'],
    'Kagerou_and_Oboro': ['NJ_KUNAI', 'KO_BAKURETSU', 'KO_SETSUDAN', 'KO_JYUMONJIKIRI', 'KO_HUUMARANKA', 'KO_MUCHANAGE',
                          'KO_HAPPOKUNAI'],
    'Rebellion': ['RL_FIREDANCE', 'GS_DESPERADO', 'GS_RAPIDSHOWER', 'RL_R_TRIP', 'RL_BANISHING_BUSTER'],
    'Star_Emperor': ['SJ_PROMINENCEKICK', 'SJ_FULLMOONKICK', 'SJ_FLASHKICK', 'SJ_SOLARBURST', 'SJ_NEWMOONKICK'],
    'Soul_Reaper': ['SP_SPA', 'SL_SMA', 'SP_CURSEEXPLOSION', 'SP_SWHOO', 'SP_SHA'],
    'Super_Novice': ['RG_BACKSTAP', 'MC_MAMMONITE', 'CR_HOLYCROSS', 'HW_MAGICCRASHER'],
    'Summoner': ['SU_PICKYPECK', 'SU_LUNATICCARROTBEAT', 'SU_SCRATCH', 'SU_CN_METEOR', 'SU_SV_STEMSPEAR'],
    'Dragon_Knight': ['DK_STORMSLASH', 'DK_MADNESS_CRUSHER', 'DK_DRAGONIC_BREATH', 'DK_HACKANDSLASHER'],
    'Imperial_Guard': ['IG_IMPERIAL_CROSS', 'IG_GRAND_JUDGEMENT', 'IG_CROSS_RAIN', 'IG_OVERSLASH',
                       'IG_SHIELD_SHOOTING'],
    'Arch_Mage': [*QUILL, 'AG_CRYSTAL_IMPACT', 'AG_DESTRUCTIVE_HURRICANE', *SPILLS],
    'Elemental_Master': [*WET_INK, 'EM_ELEMENTAL_BUSTER', 'EM_PSYCHIC_STREAM'],
    'Windhawk': ['WH_HAWKRUSH', 'WH_CRESCIVE_BOLT', 'WH_GALESTORM', *PINS],
    'Troubadour_and_Trouvere': ['TR_RHYTHMSHOOTING', 'TR_SOUNDBLEND', 'TR_ROSEBLOSSOM', 'TR_RHYTHMICAL_WAVE',
                                'TR_METALIC_FURY', *MOTIONS],
    'Cardinal': ['CD_ARBITRIUM', 'CD_FRAMEN', 'CD_DILECTIO_HEAL', 'CD_PETITIO', 'CD_EFFLIGO', 'CD_DIVINUS_FLOS',
                 'CD_PNEUMATICUS_PROCELLA'],
    'Inquisitor': [*BRANDED, 'IQ_EXPOSION_BLASTER', 'IQ_OLEUM_SANCTUM', 'IQ_BLAZING_FLAME_BLAST',
                   'IQ_MASSIVE_F_BLASTER'],
    'Meister': ['MT_RUSH_STRIKE', 'MT_AXE_STOMP', 'MT_SPARK_BLASTER', 'MT_TRIPLE_LASER', 'MT_ENERGY_CANNONADE',
                'MT_POWERFUL_SWING', 'MT_MIGHTY_SMASH'],
    'Biolo': ['BO_DUST_EXPLOSION', 'BO_MYSTERY_POWDER', 'BO_MAYHEMIC_THORNS', *ACID_ZONES, 'BO_EXPLOSIVE_POWDER'],
    'Shadow_Cross': ['SHC_SHADOW_STAB', 'SHC_SHADOW_EXCEED', 'SHC_SAVAGE_IMPACT', 'SHC_CROSS_SLASH',
                     'SHC_IMPACT_CRATER', 'SHC_ETERNAL_SLASH'],
    'Abyss_Chaser': ['ABC_DEFT_STAB', 'ABC_FRENZY_SHOT', 'ABC_CHAIN_REACTION_SHOT', 'ABC_ABYSS_SQUARE',
                     'ABC_ABYSS_FLAME', 'ABC_CHASING_BREAK', 'ABC_CHASING_SHOT', 'ABC_HIT_AND_SLIDING'],
    'Shinkiro_and_Shiranui': ['SS_KAGEGISSEN', 'SS_KAGEGARI', *CANNONS, 'SS_ANKOKURYUUAKUMU', 'SS_FUUMAKOUCHIKU',
                              'SS_FUUMASHOUAKU', 'SS_ANTENPOU', 'SS_KUNAIWAIKYOKU', 'SS_KUNAIKAITEN',
                              'SS_KUNAIKUSSETSU', 'SS_KAGENOMAI'],
    'Night_Watch': ['NW_ONLY_ONE_BULLET', 'NW_BASIC_GRENADE', 'NW_MAGAZINE_FOR_ONE', 'NW_THE_VIGILANTE_AT_NIGHT',
                    'NW_WILD_FIRE'],
    'Sky_Emperor': [*SKY, 'SKE_TWINKLING_GALAXY', 'SKE_STAR_CANNON', 'SKE_STAR_LIGHT_KICK', 'SKE_SKY_SUN',
                    'SKE_SKY_MOON', 'SKE_RISING_SUN', 'SKE_RISING_MOON'],
    'Soul_Ascetic': ['SOA_TALISMAN_OF_BLUE_DRAGON', 'SOA_TALISMAN_OF_WHITE_TIGER', 'SOA_TALISMAN_OF_FOUR_BEARING_GOD',
                     'SOA_CIRCLE_OF_DIRECTIONS_AND_ELEMENTALS', 'SOA_TALISMAN_OF_RED_PHOENIX',
                     'SOA_TALISMAN_OF_BLACK_TORTOISE', 'SOA_EXORCISM_OF_MALICIOUS_SOUL'],
    'Hyper_Novice': ['HN_MEGA_SONIC_BLOW', *PAGES, *FORECAST],
    'Spirit_Handler': ['SH_CHUL_HO_SONIC_CLAW', 'SH_HOWLING_OF_CHUL_HO', 'SH_HYUN_ROK_CANNON',
                       'SH_KI_SUL_WATER_SPRAYING'],
}


@dataclass
class Piece:
    """A set piece: its id (62022 up), name, base item, flavor line, own (description line, script line) bonuses and the
    item whose sprite and icon it takes, its base by default."""
    id: int
    name: str
    base: int
    flavor: str
    effects: list
    look: int = 0


@dataclass
class Set:
    """A set: its pieces and, by how many are worn, its (description line, script line) bonuses, either of which can
    be None. It drops from monsters of its level up, unless it's crafted: then an NPC makes it. jobs is None for its
    bases' jobs, 'all' for every job or 'nonovice' for every job but Novice and Super Novice. kill runs when a
    wearer of the full set kills a monster; event and labels are as for a Unique, with EVENT calling the case of the
    set's first piece."""
    name: str
    level: int
    pieces: list
    bonuses: dict
    jobs: str = None
    kill: str = ''
    event: str = ''
    labels: str = ''
    crafted: bool = False


# The shadow sets' shared bonuses, for each piece (SETS).
WARCRY = [('Max HP +100 for each refine level', 'bonus bMaxHP,100*getrefine();'),
          ('ATK +1% for each refine level', 'bonus bAtkRate,getrefine();'),
          ('Melee and ranged physical damage +1% for each refine level',
           'bonus bShortAtkRate,getrefine(); bonus bLongAtkRate,getrefine();')]
SPELLWEAVE = [('Max HP +100 for each refine level', 'bonus bMaxHP,100*getrefine();'),
              ('Cast time -2% for each refine level', 'bonus bVariableCastrate,-2*getrefine();'),
              ('After-cast delay -1% for each refine level', 'bonus bDelayrate,-getrefine();'),
              ('MATK +1% and INT +2 for each refine level', 'bonus bMatkRate,getrefine(); bonus bInt,2*getrefine();'),
              ('MATK +4 for each refine level', 'bonus bMatk,4*getrefine();')]
BASTION = [('Max HP +200 for each refine level', 'bonus bMaxHP,200*getrefine();'),
           ('Max HP +1% for each refine level', 'bonus bMaxHPrate,getrefine();')]
MENDING = [('Max HP +200 for each refine level', 'bonus bMaxHP,200*getrefine();'),
           ('Max HP +1% for each refine level', 'bonus bMaxHPrate,getrefine();'),
           ('Healing skills +1% for each refine level', 'bonus bHealPower,getrefine();')]


SETS = [
    Set("Brawler's Kit", 1, [
        Piece(62022, "Brawler's Bandana", 2211, 'Tied tight enough to keep the blood out of your eyes.',
              [('ATK +10', 'bonus bBaseAtk,10;')]),
        Piece(62023, "Brawler's Shirt", 2301, 'Patched more times than it was washed.',
              [('Max HP +100', 'bonus bMaxHP,100;')]),
        Piece(62024, "Brawler's Sandals", 2401, 'Good for kicking, better for running.',
              [('AGI +2', 'bonus bAgi,2;')]),
    ], {
        2: [('ATK +5%, Max HP +5%', 'bonus bAtkRate,5; bonus bMaxHPrate,5;')],
        3: [('8% chance to cast Magnum Break Lv 5 when attacking', 'bonus3 bAutoSpell,"SM_MAGNUM",5,80;'),
            ('Kills restore 3% HP', None)],
    }, jobs='all', kill='percentheal 3, 0;'),
    Set("Apprentice's Regalia", 1, [
        Piece(62025, "Apprentice's Hat", 2220, 'A size too big, to grow into.',
              [('INT +2', 'bonus bInt,2;')]),
        Piece(62026, "Apprentice's Hood", 2501, 'Singed at the hem from the first lesson.',
              [('Max SP +40', 'bonus bMaxSP,40;')]),
        Piece(62027, "Apprentice's Sandals", 2401, 'Worn thin pacing the library.',
              [('DEX +2', 'bonus bDex,2;')]),
    ], {
        2: [('MATK +5%, SP recovery +15%', 'bonus bMatkRate,5; bonus bSPrecovRate,15;')],
        3: [('Cast time -10%', 'bonus bCastrate,-10;'),
            ('Magic attacks have a 10% chance to cast Soul Strike Lv 3 at the target',
             'bonus5 bAutoSpell,"MG_SOULSTRIKE",3,100,BF_MAGIC,1;'),
            ('Kills restore 3% SP', None)],
    }, jobs='all', kill='percentheal 0, 3;'),
    Set("Pathfinder's Gear", 20, [
        Piece(62028, "Pathfinder's Cap", 2226, 'The brim is cut to keep the sun off the sights.',
              [('DEX +2', 'bonus bDex,2;')]),
        Piece(62029, "Pathfinder's Jacket", 2303, 'Every pocket holds something that was useful once.',
              [('FLEE +5', 'bonus bFlee,5;')]),
        Piece(62030, "Pathfinder's Boots", 2405, 'They know the way back even when you don\'t.',
              [('AGI +2', 'bonus bAgi,2;')]),
    ], {
        2: [('ASPD +5%, HIT +10', 'bonus bAspdRate,5; bonus bHit,10;')],
        3: [('Movement speed +10%', 'bonus bSpeedAddRate,10;'),
            ('Kills have a 25% chance to give Momentum: ranged physical damage +15% and ASPD +10% for 5 seconds',
             None)],
    }, kill='''if (rand(100) < 25) {
	bonus_script "{ bonus bLongAtkRate,15; bonus bAspdRate,10; }", 5, 1|8|1024, 1;
	specialeffect2 EF_HASTEUP;
}'''),
    # The Burrow's two sets (npc/custom/burrow.txt): Skitter makes the first for those who spared the hive's young, and
    # the second for those who burned them.
    Set('Hive Warden', 48, [
        Piece(62059, "Hive Warden's Mail", 2314, 'Overlapping plates, each one polished by somebody else.',
              [('Max HP +5%', 'bonus bMaxHPrate,5;')]),
        Piece(62060, "Hive Warden's Mantle", 2503, 'It hums when the hive does.',
              [('MDEF +5', 'bonus bMdef,5;')]),
        Piece(62061, "Hive Warden's Greaves", 2403, 'Heavy, and they never once stick in the wax.',
              [('VIT +3', 'bonus bVit,3;')]),
    ], {
        2: [('Max HP +5%, DEF +20', 'bonus bMaxHPrate,5; bonus bDef,20;')],
        3: [('When hit while no more than one monster is after you, damage taken from monsters -15% for 5 seconds',
             'autobonus2 "{}",1000,4000,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;')],
    }, jobs='nonovice', crafted=True, event='''getmapxy(.@map$, .@x, .@y);
.@n = getareaunits(BL_MOB, .@map$, .@x - 14, .@y - 14, .@x + 14, .@y + 14, .@gids);
for (.@i = 0; .@i < .@n; .@i++) {
	getunitdata .@gids[.@i], .@mob;
	.@after += .@mob[UMOB_TARGETID] == getcharid(3);
}
if (.@after <= 1)
	bonus_script "{ bonus2 bSubClass,Class_All,15; }", 5, 1|8|1024, 1;'''),
    Set('Hivebreaker', 48, [
        Piece(62062, "Hivebreaker's Coat", 2309, 'Lined with wax, so the smoke washes off.',
              [('ATK +10, MATK +10', 'bonus bBaseAtk,10; bonus bMatk,10;')]),
        Piece(62063, "Hivebreaker's Wrap", 2503, 'Wear it over your mouth when the nest goes up.',
              [('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;')]),
        Piece(62064, "Hivebreaker's Boots", 2405, 'The soles have seen things.',
              [('AGI +2, DEX +2', 'bonus bAgi,2; bonus bDex,2;')]),
    ], {
        2: [('ATK +5%, MATK +5%', 'bonus bAtkRate,5; bonus bMatkRate,5;')],
        3: [('Attacks give ATK and MATK +3% for 4 seconds for each monster within 3 cells of you, up to +15%',
             'autobonus "{}",1000,3000,BF_WEAPON|BF_MAGIC,EVENT;')],
    }, jobs='nonovice', crafted=True, event='''getmapxy(.@map$, .@x, .@y);
.@n = getareaunits(BL_MOB, .@map$, .@x - 3, .@y - 3, .@x + 3, .@y + 3, .@gids);
.@up = min(5, .@n) * 3;
if (.@up)
	bonus_script "{ bonus bAtkRate," + .@up + "; bonus bMatkRate," + .@up + "; }", 4, 1|8|1024, 1;'''),
    # Bashir makes it from what the Sun King's Descent drops (npc/custom/descent.txt).
    Set('Sunforged', 50, [
        Piece(62065, 'Sunforged Mail', 2314, 'Riveted by a man who has plenty of time and no eyebrows.',
              [('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;')]),
        Piece(62066, 'Sunforged Mantle', 2503, 'Ash-gray, and it never shows the ash.',
              [('Max HP +4%', 'bonus bMaxHPrate,4;')]),
        Piece(62067, 'Sunforged Greaves', 2403, 'They click on stone. In the Descent, something clicks back.',
              [('STR +2, INT +2', 'bonus bStr,2; bonus bInt,2;')]),
    ], {
        2: [('Damage against Fire monsters +10%', 'bonus2 bAddEle,Ele_Fire,10; bonus2 bMagicAddEle,Ele_Fire,10;')],
        3: [('Damage taken from Fire attacks -10%, ATK +4%, MATK +4%',
             'bonus2 bSubEle,Ele_Fire,10; bonus bAtkRate,4; bonus bMatkRate,4;'),
            ('Kills have a 15% chance to heat the rivets for 6 seconds: ATK and MATK +8%', None)],
    }, jobs='nonovice', crafted=True, kill='''if (rand(100) < 15)
	bonus_script "{ bonus bAtkRate,8; bonus bMatkRate,8; }", 6, 1|8|1024, 1;'''),
    # Porter Ambrose makes it from what Strangler's Path drops and its Heartblooms' nectar (npc/custom/strangler.txt).
    Set('Strangleroot', 57, [
        Piece(62068, 'Strangleroot Vest', 2309, 'Still growing, but slowly. Trim it now and then.',
              [('Damage taken from Plant monsters -10%', 'bonus2 bSubRace,RC_Plant,10;')]),
        Piece(62069, 'Strangleroot Wrap', 2503, 'It holds on to you a little more than you hold on to it.',
              [('Max HP +4%', 'bonus bMaxHPrate,4;')]),
        Piece(62070, 'Strangleroot Boots', 2405, 'You never trip on a root. They know their own.',
              [('AGI +2, VIT +2', 'bonus bAgi,2; bonus bVit,2;')]),
    ], {
        2: [('Damage taken from Earth attacks -10%', 'bonus2 bSubEle,Ele_Earth,10;')],
        3: [('Damage against Earth monsters +8%', 'bonus2 bAddEle,Ele_Earth,8; bonus2 bMagicAddEle,Ele_Earth,8;')],
    }, jobs='nonovice', crafted=True),
    # Sister Maren makes it on the Drowned Isle from what the four bosses of the Isle, the Temple and the Throne leave
    # (npc/custom/drowned_isle.txt). The Signet waits for the end of her story, The Drowned God.
    Set('Tidebound', 68, [
        Piece(62071, 'Tidebound Mail', 2314, 'Every link is stamped with a name. None of them is yours.',
              [('Max HP +5%', 'bonus bMaxHPrate,5;')]),
        Piece(62072, 'Tidebound Mantle', 2503, 'It moves a little after you do, like something under water.',
              [('Damage taken from Undead monsters -8%', 'bonus2 bSubRace,RC_Undead,8;')]),
        Piece(62073, 'Tidebound Greaves', 2403, 'They leave wet prints, even on sand.',
              [('VIT +3, INT +3', 'bonus bVit,3; bonus bInt,3;')]),
        Piece(62074, 'Tidebound Signet', 2601, 'It signs nothing. Maren made sure of that.',
              [('ATK +15, MATK +15', 'bonus bBaseAtk,15; bonus bMatk,15;')]),
    ], {
        2: [('Damage taken from Water attacks -10%', 'bonus2 bSubEle,Ele_Water,10;')],
        4: [('Damage against Undead monsters +8%', 'bonus2 bAddRace,RC_Undead,8; bonus2 bMagicAddRace,RC_Undead,8;'),
            ("Floods, tides and an elite's seawater slow you half as much in Act 3", None)],
    }, jobs='nonovice', crafted=True),
    # Sexton Mabry makes it from what the Barrow King and the Headless Rider always leave (npc/custom/gallows_heath.txt).
    Set('Headsman', 74, [
        Piece(62078, "Headsman's Hood", 2232, 'The eyeholes are a little too far apart.',
              [('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;')], look=5304),
        Piece(62079, "Headsman's Apron", 2309, 'Washed twice. It used to be white.',
              [('Damage taken from Undead monsters -8%', 'bonus2 bSubRace,RC_Undead,8;')]),
        Piece(62080, "Headsman's Boots", 2405, 'He always wiped them first. He was that sort of man.',
              [('AGI +3, VIT +3', 'bonus bAgi,3; bonus bVit,3;')]),
    ], {
        2: [('Damage taken from Shadow attacks -10%', 'bonus2 bSubEle,Ele_Dark,10;')],
        3: [('Damage against Undead monsters +10%', 'bonus2 bAddRace,RC_Undead,10; bonus2 bMagicAddRace,RC_Undead,10;'),
            ('Kills have a 15% chance to steady your hand for 6 seconds: ATK and MATK +10%', None)],
    }, jobs='nonovice', crafted=True, kill='''if (rand(100) < 15)
	bonus_script "{ bonus bAtkRate,10; bonus bMatkRate,10; }", 6, 1|8|1024, 1;'''),
    # Keeper Isaura makes it from what the Barghest and the Will-o'-the-Mire always leave (npc/custom/weeping_fields.txt).
    Set('Mourner', 75, [
        Piece(62081, "Mourner's Veil", 2232, 'You can see out of it. People forget that.',
              [('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;')], look=18994),
        Piece(62082, "Mourner's Gown", 2309, 'Black goes with everything.',
              [('Damage taken from Water attacks -8%', 'bonus2 bSubEle,Ele_Water,8;')], look=2374),
        Piece(62083, "Mourner's Boots", 2405, 'Made for walking in circles.',
              [('AGI +3, VIT +3', 'bonus bAgi,3; bonus bVit,3;')], look=2425),
    ], {
        2: [('Damage taken from Undead monsters -10%', 'bonus2 bSubRace,RC_Undead,10;')],
        3: [('When hit, 8% chance to turn the blow around for 6 seconds: ATK and MATK +12%',
             'autobonus2 "{ bonus bAtkRate,12; bonus bMatkRate,12; }",80,6000,BF_WEAPON|BF_MAGIC,"{ specialeffect2 '
             'EF_POTION_BERSERK; }";'),
            ("On the Weeping Fields, Sorrow doesn't slow you and Catharsis lasts 45 seconds", None)],
    }, jobs='nonovice', crafted=True),
    # Gravedigger Orla makes it from what Inkmaw and Bosun Crake always leave (npc/custom/nameless_shore.txt). #A4Names
    # has a bit for each of the five names an account knows.
    Set('Shoreline', 77, [
        Piece(62084, "Shoreline Sou'wester", 2232, "The rain can't get in. Nothing can get out, either.",
              [('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;')], look=18645),
        Piece(62085, 'Shoreline Oilcloth', 2309, 'It has floated before, without anybody in it.',
              [('Damage taken from Water attacks -8%', 'bonus2 bSubEle,Ele_Water,8;')], look=15125),
        Piece(62086, 'Shoreline Waders', 2405, "They come up to here. So does the tide.",
              [('AGI +3, VIT +3', 'bonus bAgi,3; bonus bVit,3;')]),
    ], {
        2: [('Damage taken from Undead monsters -10%', 'bonus2 bSubRace,RC_Undead,10;')],
        3: [('ATK +3%, MATK +3%', 'bonus bAtkRate,3; bonus bMatkRate,3;'),
            ('Damage +2% for each name your account has learned on the Nameless Shore',
             '.@k = (#A4Names & 1) + (#A4Names >> 1 & 1) + (#A4Names >> 2 & 1) + (#A4Names >> 3 & 1) + '
             '(#A4Names >> 4 & 1); bonus2 bAddClass,Class_All,2*.@k; bonus2 bMagicAddClass,Class_All,2*.@k;')],
    }, jobs='nonovice', crafted=True),
    # Sister Ilse makes it from what the Ashen Cathedral's three bosses always leave (npc/custom/ashen_cathedral.txt).
    Set('Ashen Vestment', 78, [
        Piece(62087, 'Ashen Cassock', 2325, "It doesn't burn. It's had its turn.",
              [('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;')]),
        Piece(62088, 'Ashen Stole', 2503, 'For hearing confessions in. It has heard a good one lately.',
              [('Damage taken from Fire attacks -8%', 'bonus2 bSubEle,Ele_Fire,8;')], look=2570),
        Piece(62089, 'Ashen Sandals', 2405, 'They leave gray footprints, and then somebody else leaves some next to them.',
              [('AGI +3, VIT +3', 'bonus bAgi,3; bonus bVit,3;')], look=2401),
    ], {
        2: [('Damage taken from Undead monsters -10%', 'bonus2 bSubRace,RC_Undead,10;')],
        3: [('ATK +3%, MATK +3%', 'bonus bAtkRate,3; bonus bMatkRate,3;'),
            ('Damage against Undead monsters +15%', 'bonus2 bAddRace,RC_Undead,15; bonus2 bMagicAddRace,RC_Undead,15;')],
    }, jobs='nonovice', crafted=True),
    # Ysolde makes it from what the Damned City's three bosses always leave (npc/custom/damned_pit.txt).
    Set('Damned Regalia', 82, [
        Piece(62090, 'Damned Doublet', 2322, 'Cut for somebody who meant to be looked at for a very long time.',
              [('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;')]),
        Piece(62091, 'Damned Mantle', 2505, 'It has been to every ball there ever was. There was only the one.',
              [('Damage taken from Dark attacks -8%', 'bonus2 bSubEle,Ele_Dark,8;')], look=2507),
        Piece(62092, 'Damned Dancing Shoes', 2405, 'The soles are worn through, and they would still like to go on.',
              [('AGI +3, VIT +3', 'bonus bAgi,3; bonus bVit,3;')], look=2407),
    ], {
        2: [('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;')],
        3: [('ATK +3%, MATK +3%', 'bonus bAtkRate,3; bonus bMatkRate,3;'),
            ('Damage against Demon monsters +15%', 'bonus2 bAddRace,RC_Demon,15; bonus2 bMagicAddRace,RC_Demon,15;')],
    }, jobs='nonovice', crafted=True),
    # Bram makes it from what the Burning Deep's three bosses always leave (npc/custom/burning_forge.txt).
    Set("Smith's Regalia", 82, [
        Piece(62093, "Smith's Apron", 2322, 'It has been scrubbed so often that it has forgotten what it was for.',
              [('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;')], look=1001631),
        Piece(62094, "Smith's Mantle", 2505, 'Nobody wears one at the anvil. It is for when somebody is watching.',
              [('Damage taken from Fire attacks -8%', 'bonus2 bSubEle,Ele_Fire,8;')], look=20936),
        Piece(62095, "Smith's Boots", 2405, 'Iron all the way through, so that it only hurts once.',
              [('VIT +3, DEX +3', 'bonus bVit,3; bonus bDex,3;')], look=22208),
    ], {
        2: [('Max HP +5%', 'bonus bMaxHPrate,5;')],
        3: [('ATK +3%, MATK +3%', 'bonus bAtkRate,3; bonus bMatkRate,3;'),
            ('Damage against Fire monsters +15%', 'bonus2 bAddEle,Ele_Fire,15; bonus2 bMagicAddEle,Ele_Fire,15;')],
    }, jobs='nonovice', crafted=True),
    # Sister Ilse makes it from what the Pale Throne's two bosses always leave (npc/custom/pale_court.txt).
    Set('Court Mourning', 84, [
        Piece(62096, 'Court Mourning Coat', 2322, 'Forty years of it, and nobody at court has asked who for.',
              [('STR +3, INT +3', 'bonus bStr,3; bonus bInt,3;')], look=7170),
        Piece(62097, 'Court Mourning Shawl', 2505, 'It was altar cloth first. She says that it will not mind.',
              [('Damage taken from Dark attacks -8%', 'bonus2 bSubEle,Ele_Dark,8;')], look=20932),
        Piece(62098, 'Court Mourning Shoes', 2405, 'Soft soles. One did not want to be heard leaving.',
              [('VIT +3, DEX +3', 'bonus bVit,3; bonus bDex,3;')], look=470017),
    ], {
        2: [('Max HP +5%', 'bonus bMaxHPrate,5;')],
        3: [('ATK +3%, MATK +3%', 'bonus bAtkRate,3; bonus bMatkRate,3;'),
            ('Damage against Undead and Demon monsters +12%',
             'bonus2 bAddRace,RC_Undead,12; bonus2 bAddRace,RC_Demon,12; bonus2 bMagicAddRace,RC_Undead,12; bonus2 '
             'bMagicAddRace,RC_Demon,12;')],
    }, jobs='nonovice', crafted=True),
    # Skywarden Orla makes it from what Windscar Heights' monsters leave (npc/custom/windscar_people.txt).
    Set('Skyward', 86, [
        Piece(62301, 'Skyward Jacket', 2322, 'Eleven years of weather, and not a seam has gone.',
              [('AGI +3, INT +3', 'bonus bAgi,3; bonus bInt,3;')], look=2319),
        Piece(62302, 'Skyward Mantle', 2505, 'It fills before you can feel any wind.',
              [('Damage taken from Wind attacks -8%', 'bonus2 bSubEle,Ele_Wind,8;')], look=2580),
        Piece(62303, 'Skyward Boots', 2405, 'The feathers are for show. So she says.',
              [('STR +3, DEX +3', 'bonus bStr,3; bonus bDex,3;')], look=2479),
    ], {
        2: [('Max HP +5%', 'bonus bMaxHPrate,5;')],
        3: [('ATK +3%, MATK +3%', 'bonus bAtkRate,3; bonus bMatkRate,3;'),
            ('Damage against Wind monsters +12%', 'bonus2 bAddEle,Ele_Wind,12; bonus2 bMagicAddEle,Ele_Wind,12;'),
            ('You pick up Static twice as fast under a thundercloud', None)],
    }, jobs='nonovice', crafted=True),
    # Hale makes it from what Cloudbreak Ridge's monsters and its cloud leave (npc/custom/cloudbreak_people.txt).
    Set('Ridgeclimber', 88, [
        Piece(62304, 'Ridgeclimber Coat', 2322, 'Buried four times, and dug up four times.',
              [('VIT +3, INT +3', 'bonus bVit,3; bonus bInt,3;')], look=15378),
        Piece(62305, 'Ridgeclimber Cloak', 2505, 'Snow slides off it. Most things do.',
              [('Damage taken from Water attacks -8%', 'bonus2 bSubEle,Ele_Water,8;')], look=20935),
        Piece(62306, 'Ridgeclimber Boots', 2405, 'Nails in the soles, and not one of them loose.',
              [('AGI +3, DEX +3', 'bonus bAgi,3; bonus bDex,3;')], look=22199),
    ], {
        2: [('Max HP +5%', 'bonus bMaxHPrate,5;')],
        3: [('ATK +3%, MATK +3%', 'bonus bAtkRate,3; bonus bMatkRate,3;'),
            ('Damage against Brute monsters +12%', 'bonus2 bAddRace,RC_Brute,12; bonus2 bMagicAddRace,RC_Brute,12;'),
            ("The cloud on Cloudbreak Ridge doesn't slow you down", None)],
    }, jobs='nonovice', crafted=True),
    # Veyra makes it from what the Roost's monsters leave (npc/custom/roost_people.txt).
    Set('Wyrmhide', 92, [
        Piece(62307, 'Wyrmhide Coat', 2322, 'It was shed, and not skinned. Veyra wants you to know that.',
              [('VIT +3, STR +3', 'bonus bVit,3; bonus bStr,3;')], look=15012),
        Piece(62308, 'Wyrmhide Cloak', 2505, 'The gold slides off it. Nearly all of it.',
              [('Damage taken from Fire attacks -8%', 'bonus2 bSubEle,Ele_Fire,8;')], look=2515),
        Piece(62309, 'Wyrmhide Boots', 2405, 'Soft underneath, so that nothing wakes up.',
              [('DEX +3, INT +3', 'bonus bDex,3; bonus bInt,3;')], look=2423),
    ], {
        2: [('Max HP +5%', 'bonus bMaxHPrate,5;')],
        3: [('ATK +3%, MATK +3%', 'bonus bAtkRate,3; bonus bMatkRate,3;'),
            ('Damage against Dragon monsters +12%', 'bonus2 bAddRace,RC_Dragon,12; bonus2 bMagicAddRace,RC_Dragon,12;'),
            ("The extra damage you take for carrying gold in the Wyrm's Roost is halved", None)],
    }, jobs='nonovice', crafted=True),
    # The Rimesmith makes it from what Rimeholt's monsters leave (npc/custom/act5_side.txt). F_Cold (warmth.txt) asks
    # for the full set.
    Set('Hearthguard', 90, [
        Piece(62310, 'Hearthguard Coat', 2322, 'Tallow on the outside, and a fire on the inside.',
              [('VIT +3, INT +3', 'bonus bVit,3; bonus bInt,3;')], look=450206),
        Piece(62311, 'Hearthguard Hood', 2220, 'Brannoc says that half of you leaves through your head.',
              [('Damage taken from Water attacks -8%', 'bonus2 bSubEle,Ele_Water,8;')], look=18709),
        Piece(62312, 'Hearthguard Boots', 2405, 'They have stood by the same gate for ninety winters.',
              [('STR +3, DEX +3', 'bonus bStr,3; bonus bDex,3;')], look=470116),
    ], {
        2: [('Max HP +5%', 'bonus bMaxHPrate,5;')],
        3: [('ATK +3%, MATK +3%', 'bonus bAtkRate,3; bonus bMatkRate,3;'),
            ('Damage against Water monsters +12%', 'bonus2 bAddEle,Ele_Water,12; bonus2 bMagicAddEle,Ele_Water,12;'),
            ('You lose Warmth half as fast', None)],
    }, jobs='nonovice', crafted=True),
    # Sigrun makes it from what the Temple's monsters leave (npc/custom/temple_people.txt). Its full set is asked for in
    # F_Valor (npc/custom/valor.txt).
    Set('Valhall', 95, [
        Piece(62313, 'Valhall Breastplate', 2322, 'It was made for somebody with wings. There is a lot of room in the back.',
              [('VIT +3, STR +3', 'bonus bVit,3; bonus bStr,3;')], look=2357),
        Piece(62314, 'Valhall Mantle', 2505, 'White, and it stays white. Nobody knows how.',
              [('Damage taken from Dark attacks -8%', 'bonus2 bSubEle,Ele_Dark,8;')], look=2580),
        Piece(62315, 'Valhall Helm', 2220, 'The wings are only for show. You will try anyway.',
              [('INT +3, DEX +3', 'bonus bInt,3; bonus bDex,3;')], look=5171),
    ], {
        2: [('Max HP +6%', 'bonus bMaxHPrate,6;')],
        3: [('ATK +3%, MATK +3%', 'bonus bAtkRate,3; bonus bMatkRate,3;'),
            ('Damage against Angel monsters +12%', 'bonus2 bAddRace,RC_Angel,12; bonus2 bMagicAddRace,RC_Angel,12;'),
            ('Your Valor lasts 2 seconds longer', None)],
    }, jobs='nonovice', crafted=True),
    # Sigrun makes it from what the Forge's monsters leave (npc/custom/einherjar_people.txt). Its full set is asked for at
    # the anvils there.
    Set('Einherjar', 97, [
        Piece(62316, 'Einherjar Breastplate', 2322, 'It has been somebody before. It does not say who.',
              [('VIT +4, STR +3', 'bonus bVit,4; bonus bStr,3;')], look=15071),
        Piece(62317, 'Einherjar Greaves', 2405, 'They know the way to the anvil.',
              [('AGI +3, DEX +3', 'bonus bAgi,3; bonus bDex,3;')], look=2421),
        Piece(62318, 'Einherjar Mantle', 2505, 'The thread came out of a hex. Keep it away from ponds.',
              [('Damage taken from Demon and Demi-Human monsters -6%', 'bonus2 bSubRace,RC_Demon,6; '
                'bonus2 bSubRace,RC_DemiHuman,6;')], look=2524),
    ], {
        2: [('Max HP +6%', 'bonus bMaxHPrate,6;')],
        3: [('ATK +3%, MATK +3%', 'bonus bAtkRate,3; bonus bMatkRate,3;'),
            ('Damage against Demon and Demi-Human monsters +8%', 'bonus2 bAddRace,RC_Demon,8; bonus2 bAddRace,RC_DemiHuman,8; '
             'bonus2 bMagicAddRace,RC_Demon,8; bonus2 bMagicAddRace,RC_DemiHuman,8;'),
            ("The edge that an anvil in the Einherjar Forge puts on your weapon lasts 15 minutes instead of 5", None)],
    }, jobs='nonovice', crafted=True),
    # Oswin makes it from what walks around in the fire on Emberfall Road and in Emberfall Hollow (npc/custom/
    # ember_people.txt), and its full set keeps that fire off.
    Set('Emberworn', 105, [
        Piece(62319, 'Emberworn Coat', 2322, 'It has been on fire so often that it stopped minding.',
              fixed('body', 'STR', 'INT') + [('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;')],
              look=15378),
        Piece(62320, 'Emberworn Boots', 2405, 'Forty years on one road, and the road gave up first.',
              fixed('shoes', 'VIT', 'AGI') + [('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;')],
              look=22199),
        Piece(62321, 'Emberworn Cloak', 2505, 'What grew in the dark does not burn. It only glows.',
              fixed('garment', 'DEX', 'INT') + [('Damage taken from Fire attacks -10%', 'bonus2 bSubEle,Ele_Fire,10;')],
              look=20935),
    ], {
        2: [('Max HP +6%', 'bonus bMaxHPrate,6;')],
        3: [('ATK +8%, MATK +8%', 'bonus bAtkRate,8; bonus bMatkRate,8;'),
            ("Wildfires on Emberfall Road and the walking fire in Emberfall Hollow can't hurt you, and in the Hollow's dark "
             'you see as far as with one more light', None)],
    }, jobs='nonovice', crafted=True),
    # Gloamhaven Manor's sets (npc/custom/gloam_people.txt): Winifred sews the first, Jasper has the second taken in, and
    # Cuthbert makes the third from what Bran left with him.
    Set('Bridal Regalia', 45, [
        Piece(62322, "Isolde's Veil", 2220, 'It was never torn. She took it off herself.',
              [('INT +3', 'bonus bInt,3;')], look=2206),
        Piece(62323, 'Bridal Gown', 2338, 'Somebody sewed the same wish into the hem forty times.',
              [('MATK +4%', 'bonus bMatkRate,4;')]),
        Piece(62324, 'Wilted Bouquet', 2613, 'Nobody caught it.', [('Max SP +8%', 'bonus bMaxSPrate,8;')], look=744),
    ], {
        2: [('MATK +4%, healing skills +5%', 'bonus bMatkRate,4; bonus bHealPower,5;')],
        3: [('Magic attacks have a 10% chance that the vow holds: for 8 seconds cast time -30%, and after-cast delay -15%',
             'autobonus "{}",100,1,BF_MAGIC,EVENT;')],
    }, jobs='nonovice', crafted=True,
        event='bonus_script "{ bonus bVariableCastrate,-30; bonus bDelayrate,-15; }", 8, 1|8|1024, 1;\nspecialeffect2 EF_LIGHTSPHERE;'),
    Set("Groom's Finery", 45, [
        Piece(62325, 'Vane Signet', 2613, 'It opened every door in the county but one.',
              [('CRIT +5', 'bonus bCritical,5;')], look=2610),
        Piece(62326, 'Wedding Tailcoat', 2303, "It's been brushed every evening for a hundred years.",
              [('ATK +4%', 'bonus bAtkRate,4;')], look=2337),
        Piece(62327, 'Polished Shoes', 2403, 'You could see your face in them. Somebody has.',
              [('AGI +3', 'bonus bAgi,3;')]),
    ], {
        2: [('ATK +4%, CRIT +6', 'bonus bAtkRate,4; bonus bCritical,6;')],
        3: [('Critical damage +10%', 'bonus bCritAtkRate,10;'),
            ('Melee attacks have a 10% chance of a lunge: for 6 seconds CRIT +15, and ASPD +10%',
             'autobonus "{}",100,1,BF_WEAPON|BF_SHORT,EVENT;')],
    }, jobs='nonovice', crafted=True,
        event='bonus_script "{ bonus bCritical,15; bonus bAspdRate,10; }", 6, 1|8|1024, 1;\nspecialeffect2 EF_TWOHANDQUICKEN;'),
    Set("Warden's Kit", 45, [
        Piece(62328, "Bran's Cloak", 2503, 'It smells of pine, and of wet dog, and of somebody who came back late.',
              [('DEX +3', 'bonus bDex,3;')]),
        Piece(62329, "Warden's Bracer", 2613, 'The mark of the string is still on it.',
              [('Ranged damage +4%', 'bonus bLongAtkRate,4;')], look=2604),
        Piece(62330, 'Wolfrun Boots', 2403, 'They know the way home. They just never went.',
              [('FLEE +12', 'bonus bFlee,12;')], look=2405),
    ], {
        2: [('Ranged damage +5%, FLEE +10', 'bonus bLongAtkRate,5; bonus bFlee,10;')],
        3: [('Damage against Brute monsters +10%', 'bonus2 bAddRace,RC_Brute,10; bonus2 bMagicAddRace,RC_Brute,10;'),
            ('Ranged attacks have a 10% chance that the pack runs with you: for 6 seconds ranged damage +12%, and you walk faster',
             'autobonus "{}",100,1,BF_WEAPON|BF_LONG,EVENT;')],
    }, jobs='nonovice', crafted=True,
        event='bonus_script "{ bonus bLongAtkRate,12; bonus bSpeedRate,25; }", 6, 1|8|1024, 1;\nspecialeffect2 EF_WIND;'),
    Set('Bloodsworn Regalia', 50, [
        Piece(62031, 'Bloodsworn Helm', 2299, 'The oath is scratched inside, where only the wearer reads it.',
              [('STR +3', 'bonus bStr,3;')]),
        Piece(62032, 'Bloodsworn Mail', 2314, 'Rust-red, and not from rust.',
              [('ATK +20', 'bonus bBaseAtk,20;')]),
        Piece(62033, 'Bloodsworn Mantle', 2503, 'It drinks what spills on it.',
              [('Critical +5', 'bonus bCritical,5;')]),
        Piece(62034, 'Bloodsworn Signet', 2601, 'Pressed into wax, and once into a throat.',
              [('STR +2', 'bonus bStr,2;'), ('Critical damage +10%', 'bonus bCritAtkRate,10;')]),
    ], {
        2: [('ATK +8%', 'bonus bAtkRate,8;')],
        3: [('Critical +10, Critical damage +15%', 'bonus bCritical,10; bonus bCritAtkRate,15;')],
        4: [('Physical attacks have a 10% chance to drain 5% of their damage as HP', 'bonus2 bHPDrainRate,100,5;'),
            ('When hit, 10% chance to give Blood Frenzy: ATK +20% and ASPD +10% for 6 seconds',
             'autobonus2 "{ bonus bAtkRate,20; bonus bAspdRate,10; }",100,6000,BF_WEAPON|BF_MAGIC,'
             '"{ specialeffect2 EF_TWOHANDQUICKEN; }";'),
            ('Kills restore 2% HP', None)],
    }, kill='percentheal 2, 0;'),
    Set('Arcane Conclave', 50, [
        Piece(62035, 'Conclave Circlet', 2232, 'Each stone was a vote, and each vote was cast in fire.',
              [('INT +3', 'bonus bInt,3;')]),
        Piece(62036, 'Conclave Robe', 2322, 'The sleeves are long enough to hide what the hands are doing.',
              [('Max SP +10%', 'bonus bMaxSPrate,10;')]),
        Piece(62037, 'Conclave Mantle', 2504, 'Embroidered with the names of members who left in a hurry.',
              [('MDEF +5', 'bonus bMdef,5;')]),
        Piece(62038, 'Conclave Sigil', 2602, 'It opens doors that have no locks.',
              [('INT +2, DEX +2', 'bonus bInt,2; bonus bDex,2;')]),
    ], {
        2: [('MATK +8%', 'bonus bMatkRate,8;')],
        3: [('Cast time -10%, SP cost -10%', 'bonus bCastrate,-10; bonus bUseSPrate,-10;')],
        4: [('Magic attacks have a 10% chance to give Arcane Surge: MATK +20% and cast time -30% for 5 seconds',
             'autobonus "{ bonus bMatkRate,20; bonus bCastrate,-30; }",100,5000,BF_MAGIC,'
             '"{ specialeffect2 EF_GLORIA; }";')],
    }),
    Set("Dragonslayer's Panoply", 75, [
        Piece(62039, "Dragonslayer's Helm", 2228, 'Its crest is a tooth longer than a sword.',
              [('VIT +3', 'bonus bVit,3;')]),
        Piece(62040, "Dragonslayer's Plate", 2316, 'Scaled with what it killed.',
              [('Max HP +8%', 'bonus bMaxHPrate,8;')]),
        Piece(62041, "Dragonslayer's Manteau", 2505, 'Cut from a wing that no longer flies.',
              [('Neutral damage taken -5%', 'bonus2 bSubEle,Ele_Neutral,5;')]),
        Piece(62042, "Dragonslayer's Greaves", 2411, 'Made to stand where the fire is thickest.',
              [('STR +3', 'bonus bStr,3;')]),
    ], {
        2: [('Damage against dragons +20%, Damage taken from dragons -20%',
             'bonus2 bAddRace,RC_Dragon,20; bonus2 bSubRace,RC_Dragon,20;')],
        3: [('Max HP +15%, ATK +10%', 'bonus bMaxHPrate,15; bonus bAtkRate,10;')],
        4: [("Can't be knocked back", 'bonus bNoKnockback;'),
            ('When hit, 8% chance to cast Bowling Bash Lv 10 at the attacker',
             'bonus5 bAutoSpellWhenHit,"KN_BOWLINGBASH",10,80,BF_WEAPON|BF_MAGIC,1;'),
            ('Kills have a 25% chance to cast Magnum Break Lv 10', None)],
    }, kill='''if (rand(100) < 25)
	uniquecast "SM_MAGNUM", 10, getcharid(3);'''),
    Set("Wraithwalker's Shroud", 75, [
        Piece(62043, "Wraithwalker's Hood", 2501, 'Nobody remembers who wore it last, which is the point.',
              [('FLEE +10', 'bonus bFlee,10;')]),
        Piece(62044, "Wraithwalker's Coat", 2309, 'It casts no shadow, and neither do you.',
              [('AGI +3', 'bonus bAgi,3;')]),
        Piece(62045, "Wraithwalker's Boots", 2405, 'The prints they leave fade before the dust settles.',
              [('Perfect Dodge +3', 'bonus bFlee2,3;')]),
        Piece(62046, "Wraithwalker's Brooch", 2605, 'Cold to the touch, even in summer.',
              [('AGI +2, LUK +3', 'bonus bAgi,2; bonus bLuk,3;')]),
    ], {
        2: [('FLEE +15, Critical +5', 'bonus bFlee,15; bonus bCritical,5;')],
        3: [('ASPD +10%, Perfect Dodge +5', 'bonus bAspdRate,10; bonus bFlee2,5;')],
        4: [('When hit, 10% chance to blink up to 4 cells away and gain FLEE +50 for 3 seconds',
             'autobonus2 "{}",100,1,BF_WEAPON|BF_MAGIC|BF_MISC,EVENT;')],
    }, jobs='nonovice', event='''deltimer "Uniques::OnWraithBlink";
addtimer 1, "Uniques::OnWraithBlink";''', labels='''// Wraithwalker's Shroud: blinks to a free cell nearby.
OnWraithBlink:
	getmapxy(.@map$, .@x, .@y);
	if (isdead() || getmapflag(.@map$, MF_NOTELEPORT) || !isequipped(62043, 62044, 62045, 62046))
		end;
	for (.@i = 0; .@i < 10; .@i++) {
		.@nx = .@x + rand(-4, 4);
		.@ny = .@y + rand(-4, 4);
		if ((.@nx != .@x || .@ny != .@y) && checkcell(.@map$, .@nx, .@ny, cell_chkpass)) {
			specialeffect2 EF_TELEPORTATION;
			unitwarp getcharid(3), .@map$, .@nx, .@ny;
			bonus_script "{ bonus bFlee,50; }", 3, 1|8|1024, 1;
			end;
		}
	}
	end;'''),
    # Shadow gear (PROGRESSION.md, "Selected official gear"): the predictable alternative to charms in the shadow slots.
    # Each piece's bonuses grow with refining, and three slots are left for charms.
    Set('Warcry Shadows', 125, [
        Piece(62047, 'Warcry Shadow Armor', 24679, 'It hums when the fighting starts.', WARCRY),
        Piece(62048, 'Warcry Shadow Shoes', 24680, 'They never step back.', WARCRY),
        Piece(62049, 'Warcry Shadow Earring', 24681, 'It rings with every blow.', WARCRY),
    ], {3: [('ATK +10%, ASPD +15%, After-cast delay -5%',
             'bonus bAtkRate,10; bonus bAspdRate,15; bonus bDelayrate,-5;')]}),
    Set('Spellweave Shadows', 125, [
        Piece(62050, 'Spellweave Shadow Armor', 24747, 'Threads of old spells are sewn into the lining.', SPELLWEAVE),
        Piece(62051, 'Spellweave Shadow Shoes', 24748, 'Each step traces a rune.', SPELLWEAVE),
        Piece(62052, 'Spellweave Shadow Earring', 24749, 'It whispers the next word of the spell.', SPELLWEAVE),
    ], {3: [('MATK +10%, All stats +10', 'bonus bMatkRate,10; bonus bAllStats,10;')]}),
    Set('Bastion Shadows', 125, [
        Piece(62053, 'Bastion Shadow Pendant', 24321, 'Heavy, and it means to be.', BASTION),
        Piece(62054, 'Bastion Shadow Armor', 24337, 'Every dent is a blow someone else didn\'t take.',
              BASTION + [('DEF +5 for each refine level', 'bonus bDef,5*getrefine();')]),
        Piece(62055, 'Bastion Shadow Shoes', 24338, 'Planted, they don\'t move.',
              BASTION + [('MDEF +2 for each refine level', 'bonus bMdef,2*getrefine();')]),
    ], {3: [('Max HP +10%', 'bonus bMaxHPrate,10;')]}),
    Set('Mending Shadows', 125, [
        Piece(62056, 'Mending Shadow Weapon', 24033, 'It was never meant to cut.', [
            ('MATK +10 for each refine level', 'bonus bMatk,10*getrefine();'),
            ('Healing skills +2% for each refine level', 'bonus bHealPower,2*getrefine();'),
            ('Max HP +1% for each refine level', 'bonus bMaxHPrate,getrefine();'),
            ('Damage taken from every element -2% for each refine level', 'bonus2 bSubEle,Ele_All,2*getrefine();')]),
        Piece(62057, 'Mending Shadow Shield', 24366, 'It covers whoever stands behind it.', MENDING + [
            ('Damage taken from melee physical attacks -2% for each refine level', 'bonus bNearAtkDef,2*getrefine();')]),
        Piece(62058, 'Mending Shadow Shoes', 24367, 'They walk toward the wounded.', MENDING + [
            ('Damage taken from ranged physical attacks -2% for each refine level', 'bonus bLongAtkDef,2*getrefine();')]),
    ], {3: [('Healing skills +10%, Max HP +10%, Damage taken from monsters -10%',
             'bonus bHealPower,10; bonus bMaxHPrate,10; bonus2 bSubRace,RC_All,10;')]}),
    # Morrigane's set, from the Illusion of Underwater: its Kraken, Whoppers and Witch have it, and Winkle trades
    # Illusion Stones or Marks for it and adds three bonuses of the wearer's choice to each piece (npc/custom/tale.txt).
    # ATK % and MATK % stop at 40 (db/layer_caps.yml), and one piece refined far enough is near that, so only the Helm
    # has them.
    Set("Morrigane's Story", 219, [
        Piece(62075, "Morrigane's Helm, Retold", 5127, 'The first time it was told, it was a hat.',
              [('All stats +13, ATK +13%, MATK +13%', 'bonus bAllStats,13; bonus bAtkRate,13; bonus bMatkRate,13;')]),
        Piece(62076, "Morrigane's Manteau, Retold", 2519, 'It kept her warm. Then it was wings. Then it was the sea.',
              [('All stats +13, Max HP +2400, FLEE +48', 'bonus bAllStats,13; bonus bMaxHP,2400; bonus bFlee,48;'),
               ('ATK +95, MATK +95', 'bonus bBaseAtk,95; bonus bMatk,95;')]),
        Piece(62077, "Morrigane's Pendant, Retold", 2651, 'For whoever swam the farthest. It was always somebody else.',
              [('All stats +13, Max HP +2400', 'bonus bAllStats,13; bonus bMaxHP,2400;'),
               ('ATK +95, MATK +95', 'bonus bBaseAtk,95; bonus bMatk,95;')]),
    ], {
        2: [('Max HP +10%, after-cast delay -10%', 'bonus bMaxHPrate,10; bonus bDelayrate,-10;')],
        3: [('All damage +20%', 'bonus2 bAddClass,Class_All,20; bonus2 bMagicAddClass,Class_All,20;'),
            ('Each kill makes the story bigger for 10 seconds, stacking up to 12 times: all damage +1% each',
             'bonus2 bAddClass,Class_All,@charge62075; bonus2 bMagicAddClass,Class_All,@charge62075;')],
    }, jobs='all', kill='callfunc "F_UniqueCharge", 62075, 12, 10, "Told";', crafted=True),
]
