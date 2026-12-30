"""Writes npc/custom/album_bonuses.txt, each album card's own small bonus (board #53): a tenth of what the card does
when socketed, rounded up to the smallest step so no card gives nothing. Every character on the account gets the
bonuses of every card in the album, added up by kind (album.txt, F_AlbRecount). Spare copies rank a card up (#60):
rank 2 gives two tenths and rank 3 three, then a foil copy takes it to rank 4 and four tenths, and an elite copy to
rank 5 and five tenths (#158). Each rank gives at least a step more than the rank before but never more than the card
does in a socket, and a close match (below) grows by its own size with each rank.

What can't shrink gets a close match instead: an auto-cast gives a little magic damage of its skill's element (or a
little damage with a weapon skill, or a bonus that fits a buff), an armor element change a little resistance to that
element, a timed proc (autobonus) the smallest step of each bonus it grants, a drop or zeny bonus Item Find, and HP or
SP drain a little HP or SP on each kill. A card's drawbacks don't carry over. Conditions (refine, stats, class) are
ignored, and a scaled value counts a stat as 100, the job level as 50, the base level as 99 and the refine as 0.

build.py calls write() after it works out the album's cards.
"""
import math
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'npc/custom/album_bonuses.txt'

# Display names for the constants card scripts use.
ELEMENTS = {'Ele_Neutral': 'Neutral', 'Ele_Water': 'Water', 'Ele_Earth': 'Earth', 'Ele_Fire': 'Fire',
            'Ele_Wind': 'Wind', 'Ele_Poison': 'Poison', 'Ele_Holy': 'Holy', 'Ele_Dark': 'Dark', 'Ele_Ghost': 'Ghost',
            'Ele_Undead': 'Undead', 'Ele_All': 'every'}
RACES = {'RC_Formless': 'Formless', 'RC_Undead': 'Undead', 'RC_Brute': 'Brutes', 'RC_Plant': 'Plants',
         'RC_Insect': 'Insects', 'RC_Fish': 'Fish', 'RC_Demon': 'Demons', 'RC_DemiHuman': 'Demi-Humans',
         'RC_Angel': 'Angels', 'RC_Dragon': 'Dragons', 'RC_Player': 'players', 'RC_Player_Human': 'human players',
         'RC_Player_Doram': 'Doram players', 'RC_Boss': 'bosses',
         'RC_NonBoss': 'normal monsters', 'RC_All': 'every race', 'RC2_Goblin': 'Goblins', 'RC2_Golem': 'Golems',
         'RC2_Kobold': 'Kobolds', 'RC2_Orc': 'Orcs'}
SIZES = {'Size_Small': 'small monsters', 'Size_Medium': 'medium monsters', 'Size_Large': 'large monsters',
         'Size_All': 'monsters of every size'}
CLASSES = {'Class_Normal': 'normal monsters', 'Class_Boss': 'bosses', 'Class_All': 'all monsters'}
EFFECTS = {'Eff_Stone': 'Stone', 'Eff_Freeze': 'Freeze', 'Eff_Stun': 'Stun', 'Eff_Sleep': 'Sleep',
           'Eff_Poison': 'Poison', 'Eff_Curse': 'Curse', 'Eff_Silence': 'Silence', 'Eff_Confusion': 'Confusion',
           'Eff_Blind': 'Blind', 'Eff_Bleeding': 'Bleeding'}

# Every kind of bonus a card can give in the album, in the order the Card bonuses page lists them: its type, its
# argument's names (None for a plain bonus, 'skill' for a skill name), its text ({} takes the argument's name), the
# display divisor (100 for chances in hundredths of a percent), its unit, whether a positive value means less (a
# reduction, shown with a minus sign), whether the bonus is better negative, and its capped group (GROUPS).
# Item Find is the album's own kind, added in loot.txt through F_AlbumFind.
KINDS = [
    ('bStr', None, 'STR', 1, '', False, False, None), ('bAgi', None, 'AGI', 1, '', False, False, None),
    ('bVit', None, 'VIT', 1, '', False, False, None), ('bInt', None, 'INT', 1, '', False, False, None),
    ('bDex', None, 'DEX', 1, '', False, False, None), ('bLuk', None, 'LUK', 1, '', False, False, None),
    ('bAllStats', None, 'All stats', 1, '', False, False, None),
    ('bMaxHP', None, 'Max HP', 1, '', False, False, None), ('bMaxHPrate', None, 'Max HP', 1, '%', False, False, None),
    ('bMaxSP', None, 'Max SP', 1, '', False, False, None), ('bMaxSPrate', None, 'Max SP', 1, '%', False, False, None),
    ('bHPrecovRate', None, 'HP recovery', 1, '%', False, False, None),
    ('bSPrecovRate', None, 'SP recovery', 1, '%', False, False, None),
    ('bBaseAtk', None, 'ATK', 1, '', False, False, None), ('bAtkRate', None, 'ATK', 1, '%', False, False, None),
    ('bMatk', None, 'MATK', 1, '', False, False, None), ('bMatkRate', None, 'MATK', 1, '%', False, False, None),
    ('bHit', None, 'HIT', 1, '', False, False, None),
    ('bCritical', None, 'Critical', 1, '', False, False, None),
    ('bCriticalLong', None, 'Critical with ranged attacks', 1, '', False, False, None),
    ('bCritAtkRate', None, 'Critical damage', 1, '%', False, False, None),
    ('bAspdRate', None, 'ASPD', 1, '%', False, False, None),
    ('bDoubleAddRate', None, 'Double attack chance', 1, '%', False, False, None),
    ('bShortAtkRate', None, 'Melee damage', 1, '%', False, False, None),
    ('bLongAtkRate', None, 'Ranged damage', 1, '%', False, False, None),
    ('bCastrate', None, 'Cast time', 1, '%', False, True, None),
    ('bDelayrate', None, 'Cast delay', 1, '%', False, True, None),
    ('bUseSPrate', None, 'SP cost of skills', 1, '%', False, True, None),
    ('bDef', None, 'DEF', 1, '', False, False, None), ('bMdef', None, 'MDEF', 1, '', False, False, None),
    ('bFlee', None, 'FLEE', 1, '', False, False, None), ('bFlee2', None, 'Perfect Dodge', 1, '', False, False, 'dodge'),
    ('bNearAtkDef', None, 'Damage from melee attacks', 1, '%', True, False, None),
    ('bLongAtkDef', None, 'Damage from ranged attacks', 1, '%', True, False, None),
    ('bNoMagicDamage', None, 'Magic damage taken', 1, '%', True, False, None),
    ('bShortWeaponDamageReturn', None, 'Melee damage reflected', 1, '%', False, False, None),
    ('bMagicDamageReturn', None, 'Chance to reflect spells', 1, '%', False, False, None),
    ('bSpeedAddRate', None, 'Movement speed', 1, '%', False, False, 'speed'),
    ('bAddMaxWeight', None, 'Weight limit', 10, '', False, False, None),
    ('bHealPower', None, 'Healing done', 1, '%', False, False, None),
    ('bAddItemHealRate', None, 'HP from healing items', 1, '%', False, False, None),
    ('bAddItemSPHealRate', None, 'SP from healing items', 1, '%', False, False, None),
    ('bHPGainValue', None, 'HP on each melee kill', 1, '', False, False, None),
    ('bLongHPGainValue', None, 'HP on each ranged kill', 1, '', False, False, None),
    ('bMagicHPGainValue', None, 'HP on each magic kill', 1, '', False, False, None),
    ('bSPGainValue', None, 'SP on each melee kill', 1, '', False, False, None),
    ('bLongSPGainValue', None, 'SP on each ranged kill', 1, '', False, False, None),
    ('bMagicSPGainValue', None, 'SP on each magic kill', 1, '', False, False, None),
    ('bAddRace', RACES, 'Physical damage against {}', 1, '%', False, False, None),
    ('bMagicAddRace', RACES, 'Magic damage against {}', 1, '%', False, False, None),
    ('bSubRace', RACES, 'Damage from {}', 1, '%', True, False, None),
    ('bAddEle', ELEMENTS, 'Physical damage against the {} element', 1, '%', False, False, None),
    ('bMagicAtkEle', ELEMENTS, '{} magic damage', 1, '%', False, False, None),
    ('bSubEle', ELEMENTS, 'Damage from the {} element', 1, '%', True, False, None),
    ('bAddSize', SIZES, 'Physical damage against {}', 1, '%', False, False, None),
    ('bSubSize', SIZES, 'Damage from {}', 1, '%', True, False, None),
    ('bAddClass', CLASSES, 'Physical damage against {}', 1, '%', False, False, None),
    ('bSubClass', CLASSES, 'Damage from {}', 1, '%', True, False, None),
    ('bIgnoreDefRaceRate', RACES, 'DEF of {} ignored', 1, '%', False, False, None),
    ('bIgnoreMdefClassRate', CLASSES, 'MDEF of {} ignored', 1, '%', False, False, None),
    ('bResEff', EFFECTS, '{} resistance', 100, '%', False, False, None),
    ('bAddEff', EFFECTS, 'Chance to cause {}', 100, '%', False, False, None),
    ('bAddEffWhenHit', EFFECTS, 'Chance to cause {} when hit', 100, '%', False, False, None),
    ('bSkillAtk', 'skill', '{} damage', 1, '%', False, False, None),
    ('bSkillHeal', 'skill', '{} healing', 1, '%', False, False, None),
    ('bCastrate', 'skill', '{} cast time', 1, '%', False, True, None),
    ('bExpAddRace', RACES, 'EXP from {}', 1, '%', False, False, 'exp'),
    ('ItemFind', None, 'Item Find', 1, '%', False, False, 'drops'),
]
GROUPS = {'exp': 1, 'drops': 2, 'dodge': 3, 'speed': 4}
# KINDS by type and whether it takes an argument: bCastrate is both.
KIND = {(kind[0], kind[1] is not None): kind for kind in KINDS}
ORDER = {key: i for i, key in enumerate(KIND)}

# Bonuses that don't stack across items (the highest wins), counted as their stacking kind instead.
STACKING = {'bDoubleRate': 'bDoubleAddRate', 'bSpeedRate': 'bSpeedAddRate'}
# Renewal bonuses that count as the nearest kind above.
RENEWAL = {'bAspd': 'bAspdRate', 'bVariableCastrate': 'bCastrate', 'bFixedCastrate': 'bCastrate'}
# Flags, which can't shrink, and the close match each gives instead.
FLAGS = {'bNoKnockback': ('bDef', None, 1), 'bUnbreakableArmor': ('bDef', None, 1),
         'bUnbreakableWeapon': ('bBaseAtk', None, 5), 'bNoGemStone': ('bUseSPrate', None, -1),
         'bNoSizeFix': ('bAddSize', 'Size_All', 1), 'bNoCastCancel': ('bCastrate', None, -1),
         'bNoWalkDelay': ('bFlee', None, 1), 'bRestartFullRecover': ('bMaxHPrate', None, 1),
         'bSplashRange': ('bAtkRate', None, 1), 'bIntravision': ('bHit', None, 1),
         'bHPDrainValue': ('bHPGainValue', None, 10)}
# Timed recovery, which counts as a little HP or SP recovery.
REGEN = {'bHPRegenRate': 'bHPrecovRate', 'bRegenPercentHP': 'bHPrecovRate', 'bSPRegenRate': 'bSPrecovRate',
         'bRegenPercentSP': 'bSPrecovRate'}
# Auto-cast skills with no element to borrow: the close match for each, scaled like the others by the cast chance.
AUTOSPELL = {'AC_CONCENTRATION': ('bHit', None), 'AL_BLESSING': ('bDex', None), 'AL_CRUCIS': ('bAddRace', 'RC_Demon'),
             'AL_DECAGI': ('bHit', None), 'AL_INCAGI': ('bAgi', None), 'AL_PNEUMA': ('bLongAtkDef', None),
             'AS_CLOAKING': ('bFlee', None), 'BA_FROSTJOKER': ('bAddEff', 'Eff_Freeze'),
             'CR_AUTOGUARD': ('bNearAtkDef', None), 'DC_WINKCHARM': ('bAddEff', 'Eff_Confusion'),
             'NPC_EARTHQUAKE': ('bMatkRate', None), 'PR_GLORIA': ('bLuk', None), 'PR_IMPOSITIO': ('bBaseAtk', None),
             'PR_KYRIE': ('bMaxHPrate', None), 'PR_LEXAETERNA': ('bCritAtkRate', None),
             'PR_LEXDIVINA': ('bAddEff', 'Eff_Silence'), 'RG_STRIPARMOR': ('bBaseAtk', None),
             'RG_STRIPWEAPON': ('bDef', None), 'SA_DISPELL': ('bMatkRate', None), 'SA_LANDPROTECTOR': ('bMdef', None),
             'SA_SPELLBREAKER': ('bMdef', None), 'SM_ENDURE': ('bDef', None), 'AL_HEAL': ('bHealPower', None)}
# Granted skills, which count only for a card that gives nothing else.
GRANTED = {'AL_HEAL': ('bHealPower', None, 1), 'MC_DISCOUNT': ('ItemFind', None, 1)}


def load(path):
    return yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))['Body'] or []


def number(text):
    """A numeric argument's value, with the refine counted as 0, a stat as 100, the job level as 50 and the base level
    as 99. A script variable or function call counts as 0."""
    expr = re.sub(r'getrefine\(\)', '0', text)
    expr = re.sub(r'readparam\(\w+\)', '100', expr)
    expr = re.sub(r'\bJobLevel\b', '50', expr)
    expr = re.sub(r'\bBaseLevel\b', '99', expr)
    expr = re.sub(r'\b[a-z]\w*\([^()]*\)|\.@\w+(?:\[[^\]]*\])?', '0', expr)
    if not re.fullmatch(r'[\d\s+\-*/()]+', expr):
        # A condition's last number is what the card gives without it.
        return int(([0] + re.findall(r'\d+', expr))[-1])
    return int(eval(expr.replace('/', '//')))   # integer arithmetic, as in a script


def tenth(value, rank=1):
    """<rank> tenths of a value, rounded away from 0 to the smallest step: at least <rank> steps, but never more than
    the value itself."""
    return int(math.copysign(min(abs(value), max(math.ceil(rank * abs(value) / 10), rank)), value))


class Card:
    """One card's album bonuses, by (type, argument). Within a card a kind keeps its best value, so the branches of an
    if and its else don't add up."""

    def __init__(self, skills, rank):
        self.skills = skills
        self.rank = rank
        self.bonuses = {}

    def add(self, type_, arg, value):
        better_low = KIND[(type_, arg is not None)][6]
        if value == 0 or (value < 0) != better_low:
            return   # a drawback
        key = (type_, arg)
        old = self.bonuses.get(key)
        self.bonuses[key] = value if old is None else (min(old, value) if better_low else max(old, value))

    def fixed(self, type_, arg, value):
        """Adds a close match, which grows by its own size with each rank."""
        self.add(type_, arg, value * self.rank)

    def autospell(self, skill, rate):
        step = max(1, math.ceil(rate / 100))   # a 5% cast chance (50) gives 1
        info = self.skills.get(skill)
        if skill in AUTOSPELL:
            type_, arg = AUTOSPELL[skill]
            self.fixed(type_, arg, rate if type_ == 'bAddEff' else step)
        elif info and info.get('Type') == 'Magic' and info.get('Element') not in (None, 'Weapon', 'Endowed'):
            self.fixed('bMagicAtkEle', 'Ele_' + info['Element'], step)
        elif info and info.get('Type') == 'Weapon':
            self.fixed('bSkillAtk', skill, step)
        else:
            self.fixed('bAtkRate', None, step)   # no element or weapon skill to borrow from


def parse(script, skills, rank=1):
    """A card's album bonuses at an album rank (1 to 5) from its item script."""
    card = Card(skills, rank)
    script = re.sub(r'//[^\n]*|/\*.*?\*/', '', script, flags=re.S)
    for inner in re.findall(r'autobonus\d?\s+"\{(.*?)\}"', script, flags=re.S):
        for type_, args in re.findall(r'\bbonus\s+(\w+)\s*,\s*([^;]*);', inner):
            type_ = STACKING.get(type_, type_)
            if (type_, False) in KIND:
                card.fixed(type_, None, int(math.copysign(1, number(args))))
    script = re.sub(r'autobonus\d?\s+"\{.*?\}"[^;]*;', '', script, flags=re.S)
    granted = re.findall(r'\bskill\s+"(\w+)"', script)
    for form, type_, rest in re.findall(r'\b(bonus\d?)\s+(\w+)\s*(?:,\s*([^;]*))?;', script):
        args = [a.strip().strip('"') for a in rest.split(',')] if rest else []
        type_ = STACKING.get(type_, RENEWAL.get(type_, type_))
        if type_ in FLAGS:
            card.fixed(*FLAGS[type_])
        elif type_ in REGEN:
            card.fixed(REGEN[type_], None, 2)
        elif form == 'bonus' and type_ == 'bIgnoreDefClass':
            card.fixed('bAddClass', args[0], 3)
        elif form == 'bonus' and (type_, False) in KIND:
            card.add(type_, None, tenth(number(args[0]), rank))
        elif form == 'bonus2' and type_ in ('bAddMonsterDropItem', 'bAddMonsterDropItemGroup', 'bGetZenyNum'):
            card.fixed('ItemFind', None, 1)
        elif form == 'bonus2' and type_ in ('bHPDrainRate', 'bSPDrainRate'):
            card.fixed('bHPGainValue' if type_ == 'bHPDrainRate' else 'bSPGainValue', None,
                       10 if type_ == 'bHPDrainRate' else 1)
        elif form == 'bonus2' and (type_, True) in KIND:
            card.add(type_, args[0], tenth(number(args[1]), rank))
        elif form == 'bonus' and type_ == 'bDefEle':
            card.fixed('bSubEle', args[0], 5)
        elif form == 'bonus3' and type_ == 'bAddEff':
            if 'ATF_SELF' not in args[2]:
                card.add('bAddEff', args[0], tenth(number(args[1]), rank))
        elif form in ('bonus3', 'bonus4', 'bonus5') and type_.startswith('bAutoSpell'):
            card.autospell(args[0], number(args[2]))
    if not card.bonuses:
        for skill in granted:
            if skill in GRANTED:
                card.fixed(*GRANTED[skill])
    if not card.bonuses:
        # Some of renewal's bonuses have no close match, so a card with nothing else gives a little Max HP.
        card.fixed('bMaxHPrate', None, 1)
    return card.bonuses


def write(card_ids):
    items = {}
    for db in ('db/re/item_db_etc.yml', 'db/import/item_db.yml'):
        for item in load(db):
            items.setdefault(item['Id'], {}).update(item)
    skills = {s['Name']: s for s in load('db/re/skill_db.yml')}
    cards = {}
    for card in sorted(card_ids):
        script = items[card].get('Script') or ''
        bonuses = parse(script, skills)
        ranked = [parse(script, skills, rank) for rank in (2, 3, 4, 5)]
        cards[card] = {key: (value, *(r[key] for r in ranked)) for key, value in bonuses.items()}
    used = sorted({key for bonuses in cards.values() for key in bonuses},
                  key=lambda k: (ORDER[(k[0], k[1] is not None)], k[1] or ''))
    index = {key: i for i, key in enumerate(used)}
    lines = ['//===== Album card bonuses ==================================',
             '//= Written by deploy/album/build.py (bonuses.py): what each album card gives everyone on its',
             "//= account at album ranks 1 to 5: a tenth of the card's own effect or a close match (#53), and more at",
             "//= the higher ranks (#60, #158). Don't edit it; rerun the script after the item database changes.",
             '//============================================================', '',
             '-\tscript\tAlbum Bonuses\t-1,{', '\tend;', '', 'OnInit:',
             "\t// A thousand calls take more loop jumps than one script run allows.", '\tfreeloop(1);',
             '\t// Each kind: how it applies (0 Item Find, 1 bonus, 2 bonus2), its type and argument, its display',
             '\t// divisor, whether it shows as a reduction, its capped group (1 EXP, 2 drops, 3 Perfect Dodge,',
             '\t// 4 movement speed), its text and its unit.']
    for (type_, arg), i in index.items():
        kind = KIND[(type_, arg is not None)]
        names = kind[1]
        if names == 'skill':
            skill = skills[arg]
            text, arg_text = kind[2].format(skill['Description'].removesuffix(' Melee')), str(skill['Id'])
        else:
            text, arg_text = kind[2].format(names.get(arg, arg.split('_', 1)[1])) if names else kind[2], arg or '0'
        form = 0 if type_ == 'ItemFind' else 2 if arg is not None else 1
        lines.append('\tcallsub S_Kind, %d, %s, %s, %d, %d, %d, "%s", "%s";'
                     % (form, '0' if form == 0 else type_, arg_text, kind[3], kind[5], GROUPS.get(kind[7], 0), text,
                        kind[4]))
    lines.append('\t// Each card: its kinds and their values at ranks 1 to 5.')
    for card, bonuses in cards.items():
        values = ', '.join('%d, %d, %d, %d, %d, %d' % ((index[key],) + ranks) for key, ranks in bonuses.items())
        lines.append('\tcallsub S_Card, %d, %s;\t// %s' % (card, values, items[card]['Name']))
    lines += ['\tend;', '',
              '// getarg: how it applies, its type, its argument, its display divisor, whether it shows as a',
              '// reduction, its group, its text and its unit.',
              'S_Kind:',
              '\t.@k = $@AlbBonKinds;',
              '\t$@AlbBonForm[.@k] = getarg(0);',
              '\t$@AlbBonType[.@k] = getarg(1);',
              '\t$@AlbBonArg[.@k] = getarg(2);',
              '\t$@AlbBonDiv[.@k] = getarg(3);',
              '\t$@AlbBonLess[.@k] = getarg(4);',
              '\t$@AlbBonGroup[.@k] = getarg(5);',
              '\t$@AlbBonText$[.@k] = getarg(6);',
              '\t$@AlbBonUnit$[.@k] = getarg(7);',
              '\t$@AlbBonKinds = .@k + 1;',
              '\treturn;', '',
              '// getarg: the card, then each kind and its values at ranks 1 to 5.',
              'S_Card:',
              '\t.@c = getarg(0);',
              '\t$@AlbBonFirst[.@c] = $@AlbBonN;',
              '\tfor (.@i = 1; .@i < getargcount(); .@i += 6) {',
              '\t\t$@AlbBonK[$@AlbBonN] = getarg(.@i);',
              '\t\t$@AlbBonV[$@AlbBonN] = getarg(.@i + 1);',
              '\t\t$@AlbBonV2[$@AlbBonN] = getarg(.@i + 2);',
              '\t\t$@AlbBonV3[$@AlbBonN] = getarg(.@i + 3);',
              '\t\t$@AlbBonV4[$@AlbBonN] = getarg(.@i + 4);',
              '\t\t$@AlbBonV5[$@AlbBonN] = getarg(.@i + 5);',
              '\t\t$@AlbBonN++;',
              '\t}',
              '\t$@AlbBonCount[.@c] = (getargcount() - 1) / 6;',
              '\treturn;',
              '}', '']
    OUT.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print('%d card bonuses of %d kinds written' % (len(cards), len(index)))
