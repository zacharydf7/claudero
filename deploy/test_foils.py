"""Run with: python -m unittest discover -s deploy -p "test_*.py" """
import importlib.util
import re
import unittest
from collections import Counter
from pathlib import Path

_spec = importlib.util.spec_from_file_location('foils_build', Path(__file__).resolve().parent / 'foils' / 'build.py')
foils = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(foils)


class FoilTests(unittest.TestCase):
    def test_scale_script_should_raise_by_a_fifth_and_at_least_one_when_given_amounts(self):
        script, changes = foils.scale_script('bonus bDef,8; bonus bVit,2; bonus2 bSubEle,Ele_Neutral,40;')
        self.assertEqual(script, 'bonus bDef,9; bonus bVit,3; bonus2 bSubEle,Ele_Neutral,48;')
        self.assertEqual(changes, [(8, 9, 1, False), (2, 3, 1, False), (40, 48, 1, False)])

    def test_scale_script_should_keep_drawbacks_and_ceilings_when_given_them(self):
        # ATK -25 is a drawback; cast time -10% is a benefit, so it falls further; full resistance and all of a
        # target's MDEF ignored stay.
        script = ('bonus bBaseAtk,-25; bonus bCastrate,-10; bonus2 bResEff,Eff_Freeze,10000; '
                  'bonus2 bIgnoreMdefClassRate,Class_Normal,100; bonus2 bResEff,Eff_Stun,9000;')
        self.assertEqual(foils.scale_script(script)[0],
                         'bonus bBaseAtk,-25; bonus bCastrate,-12; bonus2 bResEff,Eff_Freeze,10000; '
                         'bonus2 bIgnoreMdefClassRate,Class_Normal,100; bonus2 bResEff,Eff_Stun,10000;')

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
        entry = ('[4786] = {\n\t\tidentifiedDisplayName = "Withered Willow Card",\n\t\tidentifiedDescriptionName = '
                 '{ "VIT +2", "^2E8B57Witchwalker set: AGI +2^000000", "Weight:^009900 1^000000" },\n\t}')
        foil = foils.foil_entry(entry, 4786, 74786, [(2, 3, 1, False)])
        self.assertIn('[74786] = {', foil)
        self.assertIn('"Foil Withered Willow Card"', foil)
        self.assertIn('{ "VIT +3", "^2E8B57Witchwalker set: AGI +2^000000", "Weight:^009900 1^000000" }', foil)

    def test_foil_offset_should_match_the_map_server_when_given_mob_cpp(self):
        code = (foils.ROOT / 'src/map/mob.cpp').read_text(encoding='utf-8')
        ranges = re.search(r'ranges\[\] = \{(.*?)\};', code)[1]
        self.assertEqual([tuple(int(n) for n in m) for m in re.findall(r'\{ (\d+), (\d+), (\d+) \}', ranges)],
                         [(ids.start, ids.stop - 1, offset) for ids, offset in foils.FOIL_OFFSET])

    def test_foil_descriptions_should_show_the_scripts_chances_and_raised_amounts_when_given_every_foil(self):
        items, aegis = foils.hunt_build.item_table()
        info = foils.ITEM_INFO.read_bytes().decode('cp949')
        official = foils.translation_files(foils.ROOT / 'deploy/generated/translation')[
            'SystemEN/LuaFiles514/itemInfo.lua'].decode('cp949')
        description = r'\bidentifiedDescriptionName = \{(.*?)\}'
        number = r'(?<![\w.])[+-]?(\d+(?:\.\d+)?)%?(?![\w.])'
        for card in foils.obtainable(items, aegis):
            script, changes = foils.scale_script(items[card].get('Script', ''))
            entry = re.search(r'\n\t\[%d\] = \{(.*?)\n\t\}' % foils.foil_id(card), info, re.S)[1]
            text = re.search(description, entry, re.S)[1]
            # A number changes in the text no more often than bonuses with that number were raised, so an amount
            # the foil keeps isn't shown raised.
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
            for chance in re.findall(r'(\d+(?:\.\d+)?)% chance', text):
                self.assertIn(chance, numbers, items[card]['Name'])

    def test_written_files_should_match_the_cards_when_called(self):
        items, aegis = foils.hunt_build.item_table()
        cards = foils.obtainable(items, aegis)
        stale = 'the foil cards are stale: run python deploy/foils/build.py'
        self.assertIn(foils.item_db_block(items, cards), foils.ITEM_DB.read_text(encoding='utf-8'), stale)
        info = foils.ITEM_INFO.read_bytes().decode('cp949')
        official = foils.translation_files(foils.ROOT / 'deploy/generated/translation')[
            'SystemEN/LuaFiles514/itemInfo.lua'].decode('cp949')
        self.assertIn(foils.item_info_block(info, official, items, cards), info, stale)
        illust = foils.ILLUST.read_bytes().decode('cp949')
        self.assertTrue(all('\r\n%d#' % foils.foil_id(card) in illust for card in cards), stale)


if __name__ == '__main__':
    unittest.main()
