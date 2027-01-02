"""Writes the foil and elite cards (board #158), copies of cards with their bonuses raised:
- A foil, about a fifth stronger, for each card players can get. A card that drops, from a monster or from the loot
  scripts that hand out cards, has a 2% chance to be its foil instead (src/map/mob.cpp's mob_foil_card and the
  foilcard script command).
- An elite card, about two fifths stronger, for each regular card: one a monster in the bestiary that isn't a boss or
  an MVP drops. An elite's or a rare spawn's kill drops it 1% of the time (mob.cpp's mob_dead, with mob_card_copy).

A copy's ID is its card's plus its kind's offset, by the card's ID range, so the engine and scripts can work one out
from the other. Each copy names its card as its Original, so it counts as the card in card sets (pc_checkcombo) and in
scripts that look the card up through originalitem. This writes:
- db/import/item_db.yml: the copies, each kind between its markers, each a copy of its card's entry with the script's
  amounts raised (scale_script) and its kind's pillar when it drops;
- client-patch/SystemEN/itemInfo_C.lua: their client entries in tbl_custom, copied from the card's with "Foil" or
  "Elite" in front of the name and the description's amounts raised the same way;
- client-patch/data/num2cardillustnametable.txt and cardprefixnametable.txt: each copy with its card's art and the
  prefix it gives gear.
Then it runs deploy/power/build.py, so each copy's power follows its raised script.

Raising an amount: a bonus's amount, when refining would raise it (script_refine_scaled in src/map/script.cpp) and
it's a benefit rather than a drawback, becomes the kind's percent of itself (120 for a foil, 140 for an elite card)
rounded down, and at least 1 more for a foil and 2 more for an elite card, so an elite card's amount is above the
foil's unless both reach a ceiling. A chance to cause a status, cast a skill, drain or drop an item is raised the same
way, but never past twice the card's or past certain. A drain's share rises with its chance, like any amount.
Immunities, skill levels, conditions and amounts worked out as you play stay as they are.

Run it from anywhere after changing a card's entry or which cards drop: python deploy/foils/build.py
"""
import importlib.util
import re
import runpy
import sys
from pathlib import Path
from typing import NamedTuple

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'deploy'))
from translation import translation_files  # noqa: E402


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


hunt_build = _module('hunt_build', 'deploy/hunt/build.py')
bestiary_build = _module('bestiary_build', 'deploy/bestiary/build.py')
crafting_build = _module('crafting_build', 'deploy/crafting/build.py')
sockets_build = _module('sockets_build', 'deploy/sockets/build.py')
album_bonuses = crafting_build.album_bonuses

ITEM_DB = ROOT / 'db/import/item_db.yml'
ITEM_INFO = ROOT / 'client-patch/SystemEN/itemInfo_C.lua'
ILLUST = ROOT / 'client-patch/data/num2cardillustnametable.txt'
PREFIX = ROOT / 'client-patch/data/cardprefixnametable.txt'
MOB_DBS = ('db/re/mob_db.yml', 'db/import/mob_db.yml')
BESTIARY = ROOT / 'npc/custom/bestiary_spawns.txt'
MOST = 200	# the most a chance can reach, in percent of the card's


class Kind(NamedTuple):
    """A kind of copy: its name, what it adds to a card's ID in each of the card ID ranges (the album's, F_CardBit in
    npc/custom/album.txt, and src/map/mob.cpp's mob_card_copy), the percent its amounts rise to, its drop pillar, and
    what its items' blocks are about. An amount rises by at least <least>."""
    name: str
    offset: tuple
    scale: int
    least: int
    pillar: str
    about: str

    def id(self, card):
        for ids, offset in self.offset:
            if card in ids:
                return card + offset
        return None

    def markers(self):
        """The start and end markers of its blocks in item_db.yml and in itemInfo_C.lua."""
        lower = self.name.lower()
        return ('\n  # %s cards: ' % self.name, '\n  # End of %s cards.\n' % lower,
                '\t-- %s cards, written by deploy/foils/build.py.\r\n' % self.name, '\t-- End of %s cards.\r\n' % lower)


FOIL = Kind('Foil', ((range(4001, 5000), 70000), (range(63001, 64000), 10000), (range(27001, 28000), 873000),
                     (range(300001, 301000), 602000), (range(64201, 64700), 840000)), 120, 1, 'GREEN_PILLAR',
            'each card players can get, with its bonuses about a fifth stronger')
ELITE = Kind('Elite', ((range(4001, 5000), 80000), (range(63001, 64000), 20000), (range(27001, 28000), 874000),
                       (range(300001, 301000), 603000), (range(64201, 64700), 841000)), 140, 2, 'RED_PILLAR',
             'each regular card, with its bonuses about two fifths stronger, from elites')
# Chances, by bonus and argument count: the index of the chance among the arguments after the bonus's name.
CHANCES = {('bAddEff', 2): 1, ('bAddEff', 3): 1, ('bAddEff2', 2): 1, ('bAddEff2', 3): 1, ('bAddEffWhenHit', 2): 1,
           ('bAddEffWhenHit', 3): 1, ('bAddEffWhenHit', 4): 1, ('bAddEffOnSkill', 3): 2, ('bAddEffOnSkill', 4): 2,
           ('bAutoSpell', 3): 2, ('bAutoSpell', 4): 2, ('bAutoSpell', 5): 2, ('bAutoSpellWhenHit', 3): 2,
           ('bAutoSpellWhenHit', 4): 2,
           ('bAutoSpellWhenHit', 5): 2, ('bAutoSpellOnSkill', 4): 3, ('bAutoSpellOnSkill', 5): 3,
           ('bAddMonsterDropItem', 2): 1, ('bAddMonsterDropItem', 3): 2, ('bAddMonsterDropItemGroup', 2): 1,
           ('bHPDrainRate', 2): 0, ('bSPDrainRate', 2): 0, ('bDoubleRate', 1): 0, ('bClassChange', 1): 0,
           ('bMagicDamageReturn', 1): 0}
# How descriptions show a chance: bAddEff's in hundredths of a percent, autospells' and drains' in tenths, double
# attack's and spell reflection's in percent, drop chances in hundredths.
CHANCE_DIVISOR = {'bAutoSpell': 10, 'bAutoSpellWhenHit': 10, 'bAutoSpellOnSkill': 10, 'bHPDrainRate': 10,
                  'bSPDrainRate': 10, 'bDoubleRate': 1, 'bMagicDamageReturn': 1}
# The bonuses whose amount has a ceiling, full resistance or all of a target's DEF or MDEF ignored: an amount at its
# ceiling stays, and one below it rises no further.
FULL = {'bResEff': 10000, 'bSubEle': 100, 'bIgnoreDefRaceRate': 100, 'bIgnoreMdefRaceRate': 100,
        'bIgnoreDefClassRate': 100, 'bIgnoreMdefClassRate': 100}
# These stay as the card has them, in the copy's description too: a longer cast is a drawback. bCastrate rises like any
# other amount.
CAST = re.compile(r'\bb(?:Variable|Fixed)Castrate\b')
BONUS = re.compile(r'\bbonus([2-5]?) (b\w+),([^;]*);')
AUTOBONUS = re.compile(r'\b(autobonus[23]?) "((?:[^"\\]|\\.)*)",([^;]*);')


def split_args(text):
    """<text>'s comma-separated arguments, leaving commas inside quotes and parentheses alone."""
    args, depth, quoted, start = [], 0, False, 0
    for i, c in enumerate(text):
        if c == '"':
            quoted = not quoted
        elif not quoted and c in '([':
            depth += 1
        elif not quoted and c in ')]':
            depth -= 1
        elif not quoted and not depth and c == ',':
            args.append(text[start:i])
            start = i + 1
    return args + [text[start:]]


def raised(value, scale, least, most=None):
    """<value> raised to <scale> percent, rounded toward zero, at least <least> further from zero, and no further
    than <most>."""
    size = max(abs(value) * scale // 100, abs(value) + least)
    if most is not None:
        size = min(size, most)
    return size if value > 0 else -size


class Scaler:
    """Raises the amounts of a card's script (scale), keeping each change (old, new, divisor, whether it's a chance) for
    its description."""

    def __init__(self, kind):
        self.one, self.two, self.two_first = crafting_build.refine_scaled_types()
        self.kind = kind
        self.changes = []

    def amount_index(self, count, name, args):
        """The index of the amount refining would raise among <args>, or None."""
        if not count:
            return 0 if name in self.one else None
        if count == '2':
            return 0 if name in self.two_first else len(args) - 1 if name in self.two else None
        return None

    def bonus(self, m):
        count, name, args = m[1], m[2], split_args(m[3])
        if CAST.match(name):
            return m[0]
        kind = album_bonuses.KIND.get((name, bool(count)))
        better_negative = kind is not None and kind[6]
        index = CHANCES.get((name, len(args)))
        if index is not None:
            # A chance rises to at most twice the card's, and stays once it's certain (100%).
            divisor = CHANCE_DIVISOR.get(name, 100)
            raised_any = self.raise_arg(args, index, divisor, True, MOST, 100 * divisor, better_negative)
            # A chance's bonus with an amount refining raises too (a drain's share) raises that as well.
            share = self.amount_index(count, name, args)
            if share not in (None, index):
                raised_any = self.raise_arg(args, share, 1, False, None, None, better_negative) or raised_any
        else:
            index = self.amount_index(count, name, args)
            raised_any = index is not None and self.raise_arg(args, index, kind[3] if kind else 1, False, None,
                                                              FULL.get(name), better_negative)
        return 'bonus%s %s,%s;' % (count, name, ','.join(args)) if raised_any else m[0]

    def raise_arg(self, args, index, divisor, chance, most, full, better_negative):
        """Raises args[<index>] in place unless it's a drawback or at its <full> ceiling, to no more than <most> percent
        of it; whether it rose."""
        # A fixed amount with more added as you play ("5+getrefine()", "-5-getrefine()") raises its fixed part.
        literal = re.match(r'-?\d+(?=\s*(?:[+-]|$))', args[index].strip())
        if literal is None:
            return False
        value = int(literal[0])
        if value == 0 or (value < 0) != better_negative or (full is not None and value >= full):
            return False
        new = raised(value, self.kind.scale, self.kind.least, None if most is None else most * abs(value) // 100)
        if full is not None:
            new = min(new, full)
        self.changes.append((value, new, divisor, chance))
        args[index] = args[index].replace(literal[0], str(new), 1)
        return True

    def autobonus(self, m):
        args = split_args(m[3])
        self.raise_arg(args, 0, 10, True, MOST, 1000, False)
        return '%s "%s",%s;' % (m[1], self.scale(m[2]), ','.join(args))

    def scale(self, script):
        # An autobonus's script is raised with it (autobonus), so the bonuses outside them are raised apart.
        out, at = [], 0
        for m in AUTOBONUS.finditer(script):
            out += [BONUS.sub(self.bonus, script[at:m.start()]), self.autobonus(m)]
            at = m.end()
        return ''.join(out) + BONUS.sub(self.bonus, script[at:])


def scale_script(script, kind=FOIL):
    """(<script> with its amounts raised as <kind> raises them, [(old, new, divisor, whether it's a chance)] for each
    one raised)."""
    scaler = Scaler(kind)
    return scaler.scale(script), scaler.changes


def shown(value, divisor):
    """<value> as a description shows it: divided by <divisor>, with one decimal when it doesn't divide evenly."""
    return str(abs(value) // divisor) if value % divisor == 0 else '%g' % round(abs(value) / divisor, 1)


def scale_text(line, changes):
    """A description line with each amount it shows of a raised bonus raised too: signed, as a percent, or as HP or
    SP gained ("Gain 50 HP"). A chance shown ("10% chance", "0.5% of the time") takes a raised chance's new value, any
    other amount a raised amount's, so a card's ATK +10 doesn't raise its 10% chance. A number two raised bonuses of
    the same kind would show differently stops the build, to be worded by hand."""
    news = {True: {}, False: {}}
    for old, new, divisor, chance in changes:
        news[chance].setdefault(shown(old, divisor), set()).add(shown(new, divisor))

    def swap(m):
        rest = line[m.end():]
        if not (m[1] or m[3] or re.match(r' [HS]P\b', rest)):
            return m[0]
        found = news[bool(m[3]) and re.match(r' (chance|of the time)\b', rest) is not None].get(m[2], ())
        if len(found) > 1:
            raise ValueError('%s in %s could become any of %s' % (m[2], line, ', '.join(sorted(found))))
        return m[1] + next(iter(found)) + m[3] if found else m[0]
    return re.sub(r'(?<![\w.])([+-]?)(\d+(?:\.\d+)?)(%?)(?!\w|\.\d)', swap, line)


# Description lines a copy keeps as they are: a card set's bonus (item_combos.yml's, which a copy shares: green, or the
# lines to the next divider after SET) and the lines about the card itself.
KEEP = re.compile(r'"(\^2E8B57|Class:|Compound on:|Weight:|Jobs:|(\^0000FF)?Refine Level)')
SET = re.compile(r'"When equipped with (?!.*class weapon)')


def foil_entry(entry, card, foil, changes, kind=FOIL, script=''):
    """The client entry for <foil>, a copy of <kind>, copied from its <card>'s <entry>. <script>: the card's."""
    still = CAST.search(script)
    entry = re.sub(r'^\[%d\]' % card, '[%d]' % foil, entry)
    entry = re.sub(r'(identifiedDisplayName|unidentifiedDisplayName) = "', r'\1 = "%s ' % kind.name, entry)

    def lines(m):
        in_set = False

        def line(q):
            nonlocal in_set
            in_set = bool(SET.match(q[0])) or in_set and not q[0].startswith('"___')
            kept = in_set or KEEP.match(q[0]) or still and 'Casting Time' in q[0]
            return q[0] if kept else scale_text(q[0], changes)
        return re.sub(r'"(?:[^"\\]|\\.)*"', line, m[0])
    return re.sub(r'DescriptionName = \{.*?\}', lines, entry, flags=re.S)


def obtainable(items, aegis):
    """The cards players can get: those a monster drops."""
    cards = set()
    for path in MOB_DBS:
        for mob in hunt_build.load(path):
            for drop in mob.get('Drops', []) + mob.get('MvpDrops', []):
                card = aegis.get(drop['Item'])
                if card is not None and items[card].get('Type') == 'Card':
                    cards.add(card)
    return sorted(card for card in cards if FOIL.id(card) is not None)


def regular(items, aegis):
    """The regular cards: those a monster in the bestiary that isn't a boss or an MVP drops."""
    mobs = bestiary_build.monsters()
    cards = set()
    for mob_id in bestiary_build.table(BESTIARY.read_text(encoding='utf-8'), 'BestMobs'):
        mob = mobs[mob_id]
        if bestiary_build.is_boss(mob):
            continue
        for drop in mob.get('Drops', []):
            card = aegis.get(drop['Item'])
            if card is not None and items[card].get('Type') == 'Card':
                cards.add(card)
    return sorted(card for card in cards if ELITE.id(card) is not None)


def copies(items, aegis):
    """Each kind of copy, with the cards it copies."""
    return (FOIL, obtainable(items, aegis)), (ELITE, regular(items, aegis))


def item_db_block(items, cards, kind):
    out = ['', '  # %s cards: %s (board #158).' % (kind.name, kind.about),
           '  # Written by deploy/foils/build.py; their client entries are in tbl_custom in itemInfo_C.lua.']
    for card in cards:
        item = items[card]
        copy = {'Id': kind.id(card), 'AegisName': kind.name + '_' + item['AegisName'],
                'Name': kind.name + ' ' + item['Name'], 'Original': item['AegisName']}
        for key, value in item.items():
            if key in copy or key == 'AliasName':
                continue
            if key == 'Script':
                value = scale_script(value, kind)[0]
            if key in ('Script', 'EquipScript', 'UnEquipScript'):
                value = sockets_build.Literal(value)
            copy[key] = value
        copy['Flags'] = {**item.get('Flags', {}), 'DropEffect': kind.pillar}
        dumped = yaml.safe_dump([copy], sort_keys=False, allow_unicode=True, width=1000)
        out += ['  ' + line for line in dumped.rstrip('\n').split('\n')]
    return '\n'.join(out) + kind.markers()[1]


def item_info_block(info, official, items, cards, kind):
    out = [kind.markers()[2]]
    for card in cards:
        source = info if re.search(r'\n\t?\[%d\] = \{' % card, info) else official
        script = items[card].get('Script', '')
        entry = foil_entry(sockets_build.client_entry(source, card), card, kind.id(card), scale_script(script, kind)[1],
                           kind, script)
        out.append('\t' + entry.replace('\n', '\r\n') + '\r\n')
    return ''.join(out) + kind.markers()[3]


def card_table(path, copies):
    """<path>'s card table with each copy given its card's line. copies: [(copy, card)]."""
    lines = path.read_bytes().decode('cp949').split('\r\n')
    ids = {copy for copy, _ in copies}
    by_id = {}
    for line in lines:
        m = re.match(r'(\d+)#', line)
        if m:
            by_id[int(m[1])] = line
    kept = [line for line in lines if not (re.match(r'(\d+)#', line) and int(line.split('#')[0]) in ids)]
    while kept and kept[-1] == '':
        kept.pop()
    kept += [str(copy) + by_id[card][by_id[card].index('#'):] for copy, card in copies if card in by_id]
    path.write_bytes(('\r\n'.join(kept) + '\r\n').encode('cp949'))


def main():
    items, aegis = hunt_build.item_table()
    kinds = copies(items, aegis)
    official = translation_files(ROOT / 'deploy/generated/translation')['SystemEN/LuaFiles514/itemInfo.lua']

    text = ITEM_DB.read_text(encoding='utf-8')
    for kind, cards in kinds:
        start, end = kind.markers()[:2]
        text = sockets_build.put_block(text, start, end, item_db_block(items, cards, kind), len(text.rstrip('\n')))
    ITEM_DB.write_text(text, encoding='utf-8', newline='')

    info = ITEM_INFO.read_bytes().decode('cp949')
    for kind, cards in kinds:
        start, end = kind.markers()[2:]
        block = item_info_block(info, official.decode('cp949', 'replace'), items, cards, kind)
        info = sockets_build.put_block(info, start, end, block, info.index('}\r\n\r\n-- Table for Official Overrides'))
    ITEM_INFO.write_bytes(info.encode('cp949'))

    for path in (ILLUST, PREFIX):
        card_table(path, [(kind.id(card), card) for kind, cards in kinds for card in cards])
    for kind, cards in kinds:
        raised_count = sum(1 for card in cards if scale_script(items[card].get('Script', ''), kind)[1])
        print('%d %s cards written, %d with raised bonuses' % (len(cards), kind.name.lower(), raised_count))
    runpy.run_path(str(ROOT / 'deploy/power/build.py'), run_name='__main__')


if __name__ == '__main__':
    main()
