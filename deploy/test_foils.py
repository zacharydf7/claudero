"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import re
import unittest
from collections import Counter
from pathlib import Path

_spec = importlib.util.spec_from_file_location('foils_build', Path(__file__).resolve().parent / 'foils' / 'build.py')
foils = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(foils)


class HiddenRollTests(unittest.TestCase):
    def setUp(self):
        script = (foils.ROOT / 'npc/custom/bestiary.txt').read_text(encoding='utf-8')
        number = lambda name: int(re.search(r'\$@%s = (\d+);' % name, script)[1])
        last = lambda name: int(re.search(r'setarray \$@%s, ([\d, ]+);' % name, script)[1].split(', ')[-1])
        self.needed = {name: last(name) * number('SureFoil') // 100
                       for name in ('BestTier', 'BestHalfTier', 'BestQuarterTier', 'BestBossTier', 'BestEventTier')} | {'elite': number('SureElite')}
        steps, up, down = map(int, re.search(
            r'\.@i < (\d+); \.@i\+\+\)\n\t\t\$@SureRise\[\.@i\] = \$@SureRise\[\.@i - 1\] \* (\d+) / (\d+);',
            script).groups())
        rise = [number(r'SureRise\[0\]')]
        while len(rise) < steps:
            rise.append(rise[-1] * up // down)
        rolled = re.search(r'\.@count < \.@need && rand\(1000000\) >= (.+)\)\n', script)[1]
        rolled = rolled.replace('$@SureRise', 'rise').replace('.@', '').replace('/', '//')
        self.odds = lambda count, need: eval(rolled, {'rise': rise, 'count': count, 'need': need})

    def test_hidden_roll_should_start_low_and_never_fall_when_given_every_count(self):
        for name, need in self.needed.items():
            with self.subTest(name=name):
                odds = [self.odds(count, need) for count in range(1, need)]
                self.assertEqual(odds[0], 1000000 // (2 * need))
                self.assertEqual(odds, sorted(odds))
                self.assertGreater(odds[-1], 100 * odds[0])

    def test_hidden_roll_should_give_the_card_about_two_fifths_of_the_way_on_average_when_given_every_count(self):
        for name, need in self.needed.items():
            with self.subTest(name=name):
                average, left = 0, 1
                for count in range(1, need + 1):
                    average += left
                    left *= 1 - self.odds(count, need) / 1000000 if count < need else 0
                self.assertAlmostEqual(average / need, 0.41, delta=0.01)


class FoilTests(unittest.TestCase):
    def test_scale_script_should_raise_by_a_fifth_and_at_least_one_when_given_amounts(self):
        script, changes = foils.scale_script('bonus bDef,8; bonus bVit,2; bonus2 bSubEle,Ele_Neutral,40;')
        self.assertEqual(script, 'bonus bDef,9; bonus bVit,3; bonus2 bSubEle,Ele_Neutral,48;')
        self.assertEqual(changes, [(8, 9, 1, False), (2, 3, 1, False), (40, 48, 1, False)])

    def test_scale_script_should_raise_by_two_fifths_and_at_least_two_when_given_the_elite_kind(self):
        self.assertEqual(foils.scale_script('bonus bDef,10; bonus bVit,2; bonus2 bAddEff,Eff_Stun,300;', foils.ELITE)[0],
                         'bonus bDef,14; bonus bVit,4; bonus2 bAddEff,Eff_Stun,420;')

    def test_scale_script_should_raise_each_elite_amount_above_the_foils_when_given_every_regular_card(self):
        items, aegis = foils.hunt_build.item_table()
        for card in foils.regular(items, aegis):
            script = items[card].get('Script', '')
            for (_, foil, *_), (_, elite, *_) in zip(foils.scale_script(script, foils.FOIL)[1],
                                                     foils.scale_script(script, foils.ELITE)[1]):
                self.assertGreater(abs(elite), abs(foil), items[card]['Name'])

    def test_regular_should_leave_out_boss_and_mvp_cards_when_given_the_item_database(self):
        cards = foils.regular(*foils.hunt_build.item_table())
        # The Poring Card is a normal monster's; Baphomet's and Mistress's are an MVP's, the Angeling Card a boss's.
        self.assertIn(4001, cards)
        self.assertFalse({4147, 4132, 4054} & set(cards))

    def test_scale_script_should_keep_drawbacks_and_ceilings_when_given_them(self):
        # ATK -25 is a drawback; cast time -10% is a benefit, so it falls further; full resistance and all of a
        # target's MDEF ignored stay.
        script = ('bonus bBaseAtk,-25; bonus bCastrate,-10; bonus2 bResEff,Eff_Freeze,10000; '
                  'bonus2 bIgnoreMdefClassRate,Class_Normal,100; bonus2 bResEff,Eff_Stun,9000;')
        self.assertEqual(foils.scale_script(script)[0],
                         'bonus bBaseAtk,-25; bonus bCastrate,-12; bonus2 bResEff,Eff_Freeze,10000; '
                         'bonus2 bIgnoreMdefClassRate,Class_Normal,100; bonus2 bResEff,Eff_Stun,10000;')

    def test_foil_entry_should_leave_the_cast_time_alone_when_given_a_card_that_lengthens_it(self):
        script = '.@r = getrefine(); bonus bVariableCastrate,5-.@r; bonus bHealPower,5; bonus2 bAddSize,Size_All,1;'
        entry = ('[27382] = {\n\tidentifiedDescriptionName = { "Increases Variable Casting Time by 5%.", '
                 '"Decreases Variable Casting Time by 1%.", "Increases healing by 5%.", "Increases damage by 1%." }\n}')
        copy, changes = foils.scale_script(script, foils.ELITE)
        self.assertIn('bonus bVariableCastrate,5-.@r;', copy)
        self.assertEqual(re.findall(r'by (\d)%', foils.foil_entry(entry, 27382, 903382, changes, foils.ELITE, script)),
                         ['5', '1', '7', '3'])

    def test_scale_script_should_raise_chances_and_autobonus_scripts_when_given_procs(self):
        script = ('bonus4 bAutoSpellWhenHit,"CR_AUTOGUARD",10,100,0; bonus2 bAddEffWhenHit,Eff_Stone,1500; '
                  'autobonus "{ bonus bAspdRate,25; }",50,5000,BF_WEAPON,"{ specialeffect2 EF_TWOHANDQUICKEN; }";')
        self.assertEqual(foils.scale_script(script)[0],
                         'bonus4 bAutoSpellWhenHit,"CR_AUTOGUARD",10,120,0; bonus2 bAddEffWhenHit,Eff_Stone,1800; '
                         'autobonus "{ bonus bAspdRate,30; }",60,5000,BF_WEAPON,"{ specialeffect2 EF_TWOHANDQUICKEN; }";')
        # A chance never passes twice the card's: 1 would be 2 at the +1 minimum, which is the most it gets.
        self.assertEqual(foils.scale_script('bonus2 bAddEff,Eff_Stun,1;')[0], 'bonus2 bAddEff,Eff_Stun,2;')
        # A drain's chance and share rise; a certain drop stays certain.
        self.assertEqual(foils.scale_script('bonus2 bHPDrainRate,100,24; bonus bDoubleRate,10; bonus bClassChange,300; '
                                            'bonus2 bAddMonsterDropItemGroup,IG_Recovery,10000;'),
                         ('bonus2 bHPDrainRate,120,28; bonus bDoubleRate,12; bonus bClassChange,360; '
                          'bonus2 bAddMonsterDropItemGroup,IG_Recovery,10000;',
                          [(100, 120, 10, True), (24, 28, 1, False), (10, 12, 1, True), (300, 360, 100, True)]))

    def test_scale_script_should_raise_only_the_fixed_part_when_given_an_amount_worked_out_in_play(self):
        self.assertEqual(foils.scale_script('bonus bStr,5+getrefine(); bonus bStr,readparam(bInt)/10; '
                                            'bonus bCastrate,-5-getrefine();')[0],
                         'bonus bStr,6+getrefine(); bonus bStr,readparam(bInt)/10; bonus bCastrate,-6-getrefine();')

    def test_scale_text_should_raise_the_amounts_shown_when_given_a_description_line(self):
        changes = [(100, 120, 10, True), (5, 6, 1, False), (200, 240, 1, False), (50, 60, 100, True)]
        self.assertEqual(foils.scale_text('When hit, 10% chance to cast Auto Guard level 10 on yourself', changes),
                         'When hit, 12% chance to cast Auto Guard level 10 on yourself')
        self.assertEqual(foils.scale_text('Max HP +5%', changes), 'Max HP +6%')
        self.assertEqual(foils.scale_text('Recover 200 HP every 5 seconds', changes), 'Recover 240 HP every 5 seconds')
        self.assertEqual(foils.scale_text('Monsters drop an Old Blue Box 0.5% of the time', changes),
                         'Monsters drop an Old Blue Box 0.6% of the time')

    def test_scale_text_should_raise_each_number_by_its_kind_when_given_a_chance_and_an_amount_alike(self):
        # AGI 3 to 4 and a 3% autospell chance to 3.6%; ATK 10 to 12 beside a 10% chance that wasn't raised.
        changes = [(3, 4, 1, False), (30, 36, 10, True), (10, 12, 1, False)]
        self.assertEqual(foils.scale_text('AGI +3', changes), 'AGI +4')
        self.assertEqual(foils.scale_text('3% chance to cast Fire Bolt', changes), '3.6% chance to cast Fire Bolt')
        self.assertEqual(foils.scale_text('ATK +10, and a 10% chance to attack twice', changes),
                         'ATK +12, and a 10% chance to attack twice')

    def test_scale_text_should_stop_when_given_a_number_two_raised_amounts_show_differently(self):
        with self.assertRaises(ValueError):
            foils.scale_text('MATK +3', [(3, 4, 1, False), (300, 360, 100, False)])

    def test_foil_entry_should_rename_and_keep_set_lines_when_given_a_card_entry(self):
        entry = ('[63786] = {\n\t\tidentifiedDisplayName = "Withered Willow Card",\n\t\tidentifiedDescriptionName = '
                 '{ "VIT +2", "^2E8B57Witchwalker set: AGI +2^000000", "Weight:^009900 1^000000" },\n\t}')
        foil = foils.foil_entry(entry, 63786, 73786, [(2, 3, 1, False)])
        self.assertIn('[73786] = {', foil)
        self.assertIn('"Foil Withered Willow Card"', foil)
        self.assertIn('{ "VIT +3", "^2E8B57Witchwalker set: AGI +2^000000", "Weight:^009900 1^000000" }', foil)

    def test_offsets_should_match_the_map_server_and_the_scripts_when_given_mob_cpp_and_the_album_scripts(self):
        code = (foils.ROOT / 'src/map/mob.cpp').read_text(encoding='utf-8')
        ranges = re.search(r'ranges\[\] = \{(.*?)\};', code, re.S)[1]
        self.assertEqual([tuple(int(n) for n in m) for m in re.findall(r'\{ (\d+), (\d+), (\d+), (\d+) \}', ranges)],
                         [(ids.start, ids.stop - 1, offset, elite) for (ids, offset), (_, elite)
                          in zip(foils.FOIL.offset, foils.ELITE.offset)])
        album = (foils.ROOT / 'npc/custom/album.txt').read_text(encoding='utf-8')
        self.assertEqual(re.search(r'setarray \$@AlbEliteOffset, ([\d, ]+);', album)[1],
                         ', '.join(str(offset) for _, offset in foils.ELITE.offset))
        bounties = (foils.ROOT / 'npc/custom/card_bounties.txt').read_text(encoding='utf-8')
        self.assertEqual(re.search(r'setarray \$@CBFoilOffset, ([\d, ]+);', bounties)[1],
                         ', '.join(str(offset) for _, offset in foils.FOIL.offset))

    def test_originals_should_come_before_their_copies_when_the_server_reads_the_item_file(self):
        text = foils.ITEM_DB.read_text(encoding='utf-8')
        here = {m[1]: m.start() for m in re.finditer(r'\n    AegisName: (\S+)', text)}
        copies = [(m[1], m.start()) for m in re.finditer(r'\n    Original: (\S+)', text)]
        self.assertGreater(len(copies), 3000)
        self.assertEqual([name for name, at in copies if here.get(name, 0) > at], [])

    def test_copy_descriptions_should_show_the_scripts_chances_and_raised_amounts_when_given_every_copy(self):
        items, aegis = foils.hunt_build.item_table()
        info = foils.ITEM_INFO.read_bytes().decode('cp949')
        official = foils.translation_files(foils.ROOT / 'deploy/generated/translation')[
            'SystemEN/LuaFiles514/itemInfo.lua'].decode('cp949', 'replace')
        description = r'\bidentifiedDescriptionName = \{(.*?)\}'
        number = r'(?<![\w.])[+-]?(\d+(?:\.\d+)?)%?(?!\w|\.\d)'
        # This server's own cards: the translation's text leaves numbers out of some official ones and gives others'
        # once for several bonuses.
        for kind, card in [(kind, card) for kind, cards in foils.copies(items, aegis) for card in cards
                           if 63000 < card < 65000]:
            script, changes = foils.scale_script(items[card].get('Script', ''), kind)
            self.assertTrue(changes, '%s is no better than its original' % items[card]['Name'])
            entry = re.search(r'\n\t\[%d\] = \{(.*?)\n\t\}' % kind.id(card), info, re.S)[1]
            text = re.search(description, entry, re.S)[1]
            # A number changes in the text no more often than bonuses with that number were raised, so an amount
            # the copy keeps isn't shown raised.
            source = info if re.search(r'\n\t?\[%d\] = \{' % card, info) else official
            card_text = re.search(description, foils.sockets_build.client_entry(source, card), re.S)[1]
            swaps = Counter((old, new) for card_line, line in zip(card_text.split('\n'), text.split('\n'))
                            for old, new in zip(re.findall(number, card_line), re.findall(number, line)) if old != new)
            raised_ones = Counter((foils.shown(old, divisor), foils.shown(new, divisor))
                                  for old, new, divisor, chance in changes)
            self.assertLessEqual(swaps, raised_ones, items[card]['Name'])
            shown = set(re.findall(r'\d+(?:\.\d+)?', text))
            unshown = [new for old, new, divisor, chance in changes if foils.shown(new, divisor) not in shown]
            self.assertEqual(unshown, [], items[card]['Name'])
            numbers = {foils.shown(int(n), divisor) for n in re.findall(r'(?<![\w.])\d+', script)
                       for divisor in (1, 10, 100)}
            # The bonus of the card's set isn't in its script, and is the same for every copy.
            for chance in re.findall(r'(\d+(?:\.\d+)?)% chance', re.sub(r'"\^2E8B57.*?"', '', text)):
                self.assertIn(chance, numbers, items[card]['Name'])

    def test_every_elite_card_should_have_a_monster_to_drop_it_when_given_the_spawns(self):
        # A monster that can be an elite, or a rare spawn, which drops its elite card itself (mob_dead in mob.cpp).
        build = foils.bestiary_build
        items, aegis = foils.hunt_build.item_table()
        mobs = build.monsters()
        script = foils.BESTIARY.read_text(encoding='utf-8')
        listed = set(build.table(script, 'BestMobs'))
        rare = {int(mob) for mob in re.findall(r'\$@BestRare\[(\d+)\]', script)}
        # Only our scripts' spawns: nobody can reach the official ones.
        spawns = [(int(spawn[2]), '\tmonster\t' in line)
                  for path in build.loaded_files('npc/re/scripts_main.conf', set()) if path.startswith('npc/custom/')
                  for line in (build.ROOT / path).read_text(encoding='utf-8', errors='replace').splitlines()
                  if (spawn := build.SPAWN.match(line))]
        cards = lambda monsters: {aegis.get(drop['Item']) for mob in listed & monsters if not build.is_boss(mobs[mob])
                                  for drop in mobs[mob].get('Drops', [])} & set(foils.regular(items, aegis))
        without = cards({mob for mob, _ in spawns}) - cards({mob for mob, can_be_elite in spawns if can_be_elite} | rare)
        self.assertEqual([items[card]['Name'] for card in without], [])
        self.assertRegex((foils.ROOT / 'src/map/mob.cpp').read_text(encoding='utf-8'),
                         r'md->elite == MOBELITE_LEADER \|\| mob_is_rare\(md->mob_id\)')

    def test_written_files_should_match_the_cards_when_called(self):
        items, aegis = foils.hunt_build.item_table()
        stale = 'the foil and elite cards are stale: run python deploy/foils/build.py'
        db = foils.ITEM_DB.read_text(encoding='utf-8')
        info = foils.ITEM_INFO.read_bytes().decode('cp949')
        official = foils.translation_files(foils.ROOT / 'deploy/generated/translation')[
            'SystemEN/LuaFiles514/itemInfo.lua'].decode('cp949', 'replace')
        illust = foils.ILLUST.read_bytes().decode('cp949')
        for kind, cards in foils.copies(items, aegis):
            self.assertIn(foils.item_db_block(items, cards, kind), db, stale)
            self.assertIn(foils.item_info_block(info, official, items, cards, kind), info, stale)
            self.assertTrue(all('\r\n%d#' % kind.id(card) in illust for card in cards), stale)


if __name__ == '__main__':
    unittest.main()
