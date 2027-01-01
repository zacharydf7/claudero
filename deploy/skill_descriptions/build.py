"""Writes client-patch/data/luafiles514/lua files/skillinfoz/skilldescript.lub: the translation's skill descriptions
(from the client's new.grf), with the damage of the skills below changed to what this server deals. The rest of the
file is the translation's. portal/test/skillDescriptions.test.ts checks the skills the damage calculator has, whose
formulas come from calculateSkillRatio in src/map/skills. It doesn't check skills the calculator lacks under their own
name, second mastery multipliers, or numbers without a label.

The numbers are the ones before base level and stats raise them, as in the descriptions we don't change.

It needs the game client: python deploy/skill_descriptions/build.py [client folder, default c:/Games/ClaudeRO]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from grf import ClientGrf  # noqa: E402

NAME = 'data\\luafiles514\\lua files\\skillinfoz\\skilldescript.lub'
OUT = ROOT / 'client-patch' / NAME.replace('\\', '/')
LEVEL = re.compile(r'\[Lv \d+\]')
# The 450 of "450%", "^777777450%" (a color code first) and "450+(Mastery Lv x5)%".
DAMAGE_NUMBER = re.compile(r'(?:(?<=\^.{6})|(?<![\d^]))\d+(?=\s*\+(?!\d)|%)')

# skill: the damage numbers of each level's text in order, as (base, per level); any after those stay as they are.
DAMAGE = {
    'MO_COMBOFINISH': [(550, 50)],
    'WZ_HEAVENDRIVE': [(125, 0)],
    'CR_HOLYCROSS': [(100, 35), (100, 70)],
    'RG_BACKSTAP': [(300, 40), (200, 20)],
    'PA_SHIELDCHAIN': [(200, 200)],
    'SL_STIN': [(100, 10)],
    'SL_STUN': [(100, 5)],
    'NJ_TATAMIGAESHI': [(200, 20)],
    'NJ_HYOUSYOURAKU': [(100, 50)],
    'GS_SPREADATTACK': [(100, 30)],
    'WL_CRIMSONROCK': [(700, 600)],
    'BA_DISSONANCE': [(110, 50)],
    'NC_BOOSTKNUCKLE': [(0, 260)],
    'SC_FATALMENACE': [(100, 120)],
    'SC_TRIANGLESHOT': [(0, 230)],
    'LG_EXEEDBREAK': [(0, 150)],
    'SR_DRAGONCOMBO': [(200, 80)],
    'SR_EARTHSHAKER': [(0, 400)],
    'SR_FALLENEMPIRE': [(100, 300)],
    'SR_RAMPAGEBLASTER': [(1000, 350), (1500, 550)],
    'RL_FIREDANCE': [(200, 100)],
    'SJ_NEWMOONKICK': [(700, 100)],
    'SP_CURSEEXPLOSION': [(400, 100), (1200, 300)],
    'SP_SWHOO': [(1100, 200)],
    'DK_SERVANT_W_PHANTOM': [(200, 300)],
    'DK_HACKANDSLASHER': [(500, 1000)],
    'DK_MADNESS_CRUSHER': [(1750, 4350)],
    'DK_DRAGONIC_AURA': [(100, 3650), (100, 3800)],
    'DK_DRAGONIC_BREATH': [(250, 400)],
    'DK_DRAGONIC_PIERCE': [(900, 730), (1100, 780)],
    'AG_STRANTUM_TREMOR': [(100, 730)],
    'IQ_FIRST_BRAND': [(0, 1200)],
    'IQ_SECOND_JUDGEMENT': [(2000, 500)],
    'IQ_THIRD_CONSECRATION': [(0, 1200)],
    'IG_JUDGEMENT_CROSS': [(0, 1950), (0, 2100)],
    'CD_EFFLIGO': [(0, 1800), (0, 2000)],
    'CD_PNEUMATICUS_PROCELLA': [(150, 2100), (200, 2250)],
    'BO_EXPLOSIVE_POWDER': [(500, 650), (500, 750)],
    'BO_MAYHEMIC_THORNS': [(200, 340), (400, 340)],
    'BO_DUST_EXPLOSION': [(500, 620), (550, 830)],
    'TR_ROSEBLOSSOM': [(200, 2000), (250, 2800)],
    'ABC_ABYSS_STRIKE': [(0, 2650), (0, 2850)],
    'ABC_CHASING_SHOT': [(1500, 700), (1500, 950)],
    'ABC_ABYSS_FLAME': [(0, 500), (0, 820)],
    'CD_ARBITRIUM': [(0, 950)],
    'CD_PETITIO': [(0, 1200)],
    'SKE_NOON_BLAST': [(1500, 1250)],
    'SKE_MIDNIGHT_KICK': [(800, 1500), (1750, 1750)],
    'SKE_TWINKLING_GALAXY': [(250, 600)],
    'SKE_STAR_CANNON': [(150, 650)],
    'SH_HOWLING_OF_CHUL_HO': [(600, 1050), (700, 1150)],
    'HN_SHIELD_CHAIN_RUSH': [(600, 1300)],
    'HN_GROUND_GRAVITATION': [(3000, 1500), (800, 700)],
    'SS_RAIDENPOU': [(600, 1100)],
    'MH_STAHL_HORN': [(1000, 300)],
    'MH_XENO_SLASHER': [(0, 450)],
    'MH_LAVA_SLIDE': [(0, 450)],
    'MH_MAGMA_FLOW': [(0, 800)],
    'MH_BLAST_FORGE': [(0, 450)],
}

# skill: what each level adds to the "x5" in "ATK 1500+(Mastery Lv x5)%", in order.
MASTERY = {
    'CD_ARBITRIUM': [35],
    'SKE_STAR_BURST': [3],
    'SS_SEKIENHOU': [70],
}

# skill: the hits that each deal the damage given, as (base, per level), where the description leaves them out.
HITS = {
    'WZ_HEAVENDRIVE': (0, 1),
    'CR_ACIDDEMONSTRATION': (0, 1),
    'LK_SPIRALPIERCE': (5, 0),
    'PA_PRESSURE': (3, 0),
    'RK_SONICWAVE': (3, 0),
    'GC_DARKCROW': (3, 0),
    'LG_HESPERUSLIT': (3, 0),
    'LG_OVERBRAND': (3, 0),
    'WM_METALICSOUND': (2, 0),
    'GN_CART_TORNADO': (3, 0),
    'GN_CRAZYWEED': (2, 0),
    'GN_SPORE_EXPLOSION': (2, 0),
    'SJ_PROMINENCEKICK': (2, 0),
    'SU_CN_METEOR': (2, 1),
    'IQ_SECOND_JUDGEMENT': (3, 0),
    'IG_RADIANT_SPEAR': (2, 0),
    'CD_ARBITRIUM': (2, 0),
    'MT_RUSH_STRIKE': (7, 0),
    'EM_PSYCHIC_STREAM': (5, 0),
    'TR_RHYTHMICAL_WAVE': (5, 0),
}

# skill: (pattern, what to write instead), wherever it is in the skill's description.
WORDING = {
    # status.cpp adds 500 a level instead of 200, and Gym Passes go past level 10 (#343).
    'ALL_INCCARRY': [
        (r'(?<=\+)\d+', lambda weight: str(int(weight[0]) * 5 // 2)),
        (r'(\s*)"\[Lv 10\][^"]*"', r'\g<0>,\1"^777777Past Lv 10, every two Gym Passes add one more level",'
                                r'\1"(+500), up to Lv 20.^000000"')],
    # Its explosion is a skill of its own in the data, which nothing casts.
    'CD_ARBITRIUM': [
        (r'Then the light explodes to inflict additional",\s*"\^009999Holy\^777777 elemental magic damage to the",'
         r'\s*"target and nearby enemies', 'It also hits enemies'),
        (r'\)%/",\s*"\d+\+\([^)]*\)%\(Explosion\)', ')%')],
    'CD_FRAMEN': [(r'Lv x25%', 'Lv x25)%')],
    'DK_DRAGONIC_AURA': [('%%', '%')],
    # A two-handed sword gets the one-handed damage.
    'CR_HOLYCROSS': [('Two-Handed Weapons', 'Two-Handed Spears'), ('One-Handed Weapons', 'Other Weapons')],
    'DK_SERVANT_W_PHANTOM': [('%(?=, Deep)', '% per Weapon Aura')],
    'GC_CROSSRIPPERSLASHER': [(r'\^77777(?=ATK)', '^777777')],  # the color code eats the A
    'GN_CRAZYWEED': [(r'\d+(?= Vines)', lambda vines: str(int(vines[0]) - 2))],
    'LG_EXEEDBREAK': [
        ('ATK ', 'ATK +'),
        (r'(\s*)"\^CC6600Movement', '\\1"Your ^CC6600Job Level^777777 and your weapon\'s ^CC6600Weight^777777",'
                                    r'\1"and level add more.",\1"^CC6600Movement')],
    'HN_SPIRAL_PIERCE_MAX': [(r'(",\s*"\(.*?\)) xDamage Factor\)%', r'\1)% xDamage Factor')],
    'MH_BLAST_FORGE': [(r"twice every second that ignores the target's physical defense on the ground", 'every second')],
    'RL_SLUGSHOT': [
        (r'(\s*)"Knock back', '\\1"The damage factor depends on the target\'s size.",'
                               r'\1"(Small: x2 / Medium: x3 / Large: x4)",\1"Knock back'),
        (r'(ATK .*?\)),', r'\1 xDamage Factor,')],
    # The higher damage doesn't need Cloaking Exceed here.
    'SHC_SHADOW_STAB': [(r'\d+%/(\d+%)\(\^0000FFCloaking Exceed\^777777\)', r'\1')],
    # Only its stun depends on the size, and Soul Energy multiplies all of Exorcism's damage.
    'SL_STUN': [('monsters are damaged by', 'monsters are stunned by')],
    'SOA_EXORCISM_OF_MALICIOUS_SOUL': [(r'(\d+)\+\((\(.*?\)) x(.*?)\)%', r'(\1+\2)% x\3')],
    'SJ_PROMINENCEKICK': [(r'Inflicts additional 100% physical damage",\s*"on enemies', 'Hits all enemies')],
    'WL_CHAINLIGHTNING': [('MATK 600,', 'MATK 600%,')],
    'WL_DRAINLIFE': [('MATK 400,', 'MATK 400%,')],
}

SKILLS = dict.fromkeys([*DAMAGE, *MASTERY, *HITS, *WORDING])


def replace(skill, pattern, new, text, count=0):
    text, found = re.subn(pattern, new, text, count=count)
    if not found:
        raise ValueError(f'{skill}: "{pattern}" is not in its description')
    return text


def reword(skill, text):
    """`text`, the lines of the skill's description, with its level numbers and wording changed."""
    text, *levels = re.split(r'(?=\[Lv \d+\])', text)
    for level, part in enumerate(levels, 1):
        # < and > keep a number just written from being taken for the next one.
        for base, per_level in DAMAGE.get(skill, []):
            part = replace(skill, DAMAGE_NUMBER, f'<{base + per_level * level}>', part, 1)
        for per_level in MASTERY.get(skill, []):
            part = replace(skill, r'x\d+(?=\))', f'x<{per_level * level}>', part, 1)
        if skill in HITS:
            hits = HITS[skill][0] + HITS[skill][1] * level
            part = replace(skill, r'\^777777', rf'\g<0>{hits} {"Hit" if hits == 1 else "Hits"} of ', part, 1)
        text += re.sub(r'<(\d+)>', r'\1', LEVEL.sub(f'[Lv {level}]', part) if skill in DAMAGE else part)
    for old, new in WORDING.get(skill, []):
        text = replace(skill, old, new, text)
    return text


def build(text):
    for skill in SKILLS:
        text, count = re.subn(r'(\[SKID\.%s\]\s*=\s*\{)(.*?)(\n\s*\})' % skill,
                              lambda found: found[1] + reword(skill, found[2]) + found[3], text, flags=re.S)
        if count != 1:
            raise ValueError(f'{skill}: {count} descriptions')
    return text


def main():
    client = Path(sys.argv[1] if len(sys.argv) > 1 else 'c:/Games/ClaudeRO')
    original = ClientGrf(client / 'new.grf').read(NAME)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(build(original.decode('cp949')).encode('cp949'))
    print(f'Changed {len(SKILLS)} skill descriptions.')


if __name__ == '__main__':
    main()
